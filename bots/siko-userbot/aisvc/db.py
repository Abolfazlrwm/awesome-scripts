"""SQLite persistence (the project's shared sync connection). Counters/limits/state survive restarts."""
import json
import sqlite3
import time
from typing import Dict, Iterable, List, Optional
SCHEMA = """
CREATE TABLE IF NOT EXISTS ai_provider(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, base_url TEXT NOT NULL, api_key TEXT NOT NULL,
  type TEXT NOT NULL DEFAULT 'openai', active INTEGER NOT NULL DEFAULT 1, created INTEGER);
CREATE TABLE IF NOT EXISTS ai_model(
  id INTEGER PRIMARY KEY AUTOINCREMENT, provider_id INTEGER NOT NULL, model_name TEXT NOT NULL,
  UNIQUE(provider_id, model_name));
CREATE INDEX IF NOT EXISTS ix_ai_model_p ON ai_model(provider_id);
CREATE TABLE IF NOT EXISTS ai_default(
  model_id INTEGER PRIMARY KEY, pos INTEGER NOT NULL, is_primary INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS ai_user(
  uid INTEGER PRIMARY KEY, model_id INTEGER, admin_set INTEGER NOT NULL DEFAULT 0,
  fb_notified INTEGER NOT NULL DEFAULT 0, credits INTEGER NOT NULL DEFAULT 0, last_reset TEXT DEFAULT '',
  footer INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS ai_limits(provider_id INTEGER PRIMARY KEY, data TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS ai_usage(
  scope TEXT NOT NULL, day TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, tok INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY(scope, day)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS ai_mem(
  id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER NOT NULL, role TEXT NOT NULL, text TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS ix_ai_mem_u ON ai_mem(uid, id);
CREATE TABLE IF NOT EXISTS ai_sec_chat(
  uid INTEGER NOT NULL, chat_id INTEGER NOT NULL, target_id INTEGER NOT NULL DEFAULT 0, label TEXT DEFAULT '',
  created INTEGER, PRIMARY KEY(uid, chat_id, target_id)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS ai_setting(k TEXT PRIMARY KEY, v TEXT);
"""
MEM_KEEP = 10
_con: Optional[sqlite3.Connection] = None

def use(con: sqlite3.Connection) -> sqlite3.Connection:
    global _con
    _con = con
    con.executescript(SCHEMA)
    return con

def con() -> sqlite3.Connection:
    if _con is None:
        raise RuntimeError("aisvc.db is not bound to a connection (call db.use)")
    return _con

def setting_get(k: str, default=None):
    r = con().execute("SELECT v FROM ai_setting WHERE k=?", (k,)).fetchone()
    return r[0] if r and r[0] is not None else default

def setting_set(k: str, v) -> None:
    con().execute("INSERT INTO ai_setting(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, str(v)))

def setting_int(k: str, default: int = 0) -> int:
    try:
        return int(float(setting_get(k, default)))
    except (TypeError, ValueError):
        return default

_PCOLS = "id,name,base_url,api_key,type,active,created"

def _prov(r) -> dict:
    return {"id": r[0], "name": r[1], "base_url": r[2], "api_key": r[3], "type": r[4], "active": bool(r[5]),
            "created": r[6]}

def provider_add(name: str, base_url: str, api_key_enc: str, ptype: str) -> int:
    cur = con().execute("INSERT INTO ai_provider(name,base_url,api_key,type,active,created) VALUES(?,?,?,?,1,?)",
                        (name, base_url, api_key_enc, ptype, int(time.time())))
    return cur.lastrowid

def provider_get(pid: int) -> Optional[dict]:
    r = con().execute(f"SELECT {_PCOLS} FROM ai_provider WHERE id=?", (pid,)).fetchone()
    return _prov(r) if r else None

def provider_list() -> List[dict]:
    return [_prov(r) for r in con().execute(f"SELECT {_PCOLS} FROM ai_provider ORDER BY id")]

def provider_update(pid: int, **fields) -> None:
    allowed = {"name", "base_url", "api_key", "type", "active"}
    sets = {k: (int(v) if k == "active" else v) for k, v in fields.items() if k in allowed}
    if sets:
        con().execute(f"UPDATE ai_provider SET {', '.join(k + '=?' for k in sets)} WHERE id=?", (*sets.values(), pid))

def provider_delete(pid: int) -> None:
    """Deletes the provider with all its models, default-list entries, limits and usage counters."""
    c = con()
    ids = [r[0] for r in c.execute("SELECT id FROM ai_model WHERE provider_id=?", (pid,))]
    for mid in ids:
        _default_remove_raw(mid)
        c.execute("UPDATE ai_user SET model_id=NULL, admin_set=0 WHERE model_id=?", (mid,))
    c.execute("DELETE FROM ai_model WHERE provider_id=?", (pid,))
    c.execute("DELETE FROM ai_provider WHERE id=?", (pid,))
    c.execute("DELETE FROM ai_limits WHERE provider_id=?", (pid,))
    c.execute("DELETE FROM ai_usage WHERE scope=? OR scope LIKE ?", (f"p:{pid}", f"u:{pid}:%"))
    _default_normalize()

def clean_names(names: Iterable) -> List[str]:
    seen, out = set(), []
    for n in names or []:
        if n is None:
            continue
        s = str(n).strip()
        if s and s not in seen:
            seen.add(s)
            out.append(s)
    return out

def models_add(pid: int, names: Iterable) -> int:
    """Add without duplicates (trimmed, empties dropped). -> number actually inserted."""
    n = 0
    for s in clean_names(names):
        cur = con().execute("INSERT OR IGNORE INTO ai_model(provider_id, model_name) VALUES(?,?)", (pid, s))
        n += cur.rowcount if cur.rowcount > 0 else 0
    return n

def models_replace(pid: int, names: Iterable) -> int:
    """Replace the whole list with `names`. Surviving models keep their ids (so default-list entries and
    user selections that still exist stay valid). -> new model count."""
    c, new = con(), clean_names(names)
    keep = set(new)
    for mid, name in list(c.execute("SELECT id, model_name FROM ai_model WHERE provider_id=?", (pid,))):
        if name not in keep:
            _default_remove_raw(mid)
            c.execute("UPDATE ai_user SET model_id=NULL, admin_set=0 WHERE model_id=?", (mid,))
            c.execute("DELETE FROM ai_model WHERE id=?", (mid,))
    models_add(pid, new)
    _default_normalize()
    return models_count(pid)

def models_count(pid: int) -> int:
    return con().execute("SELECT COUNT(*) FROM ai_model WHERE provider_id=?", (pid,)).fetchone()[0]

def models_list(pid: int, query: str = "") -> List[dict]:
    q = f"%{query.strip().lower()}%" if query and query.strip() else "%"
    rows = con().execute("SELECT id, model_name FROM ai_model WHERE provider_id=? AND lower(model_name) LIKE ? "
                         "ORDER BY id", (pid, q)).fetchall()
    return [{"id": r[0], "provider_id": pid, "model_name": r[1]} for r in rows]

_MJOIN = ("SELECT m.id, m.model_name, p.id, p.name, p.active, p.type, p.base_url, p.api_key "
          "FROM ai_model m JOIN ai_provider p ON p.id=m.provider_id ")

def _mrow(r) -> dict:
    return {"id": r[0], "model_name": r[1], "provider_id": r[2], "provider_name": r[3], "provider_active": bool(r[4]),
            "provider_type": r[5], "base_url": r[6], "api_key": r[7]}

def model_get(mid: int) -> Optional[dict]:
    r = con().execute(_MJOIN + "WHERE m.id=?", (mid,)).fetchone()
    return _mrow(r) if r else None

def first_active_model() -> Optional[dict]:
    r = con().execute(_MJOIN + "WHERE p.active=1 ORDER BY p.id, m.id LIMIT 1").fetchone()
    return _mrow(r) if r else None

def model_label(m: dict, limit: int = 60) -> str:
    s = f"{m['provider_name']} / {m['model_name']}"
    return s if len(s) <= limit else s[:limit - 1] + "…"

def default_list() -> List[dict]:
    rows = con().execute(
        "SELECT m.id, m.model_name, p.id, p.name, p.active, p.type, p.base_url, p.api_key, d.pos, d.is_primary "
        "FROM ai_default d JOIN ai_model m ON m.id=d.model_id JOIN ai_provider p ON p.id=m.provider_id "
        "ORDER BY d.pos").fetchall()
    out = []
    for r in rows:
        d = _mrow(r)
        d["pos"], d["primary"] = r[8], bool(r[9])
        out.append(d)
    return out

def default_has(mid: int) -> bool:
    return con().execute("SELECT 1 FROM ai_default WHERE model_id=?", (mid,)).fetchone() is not None

def default_primary() -> Optional[dict]:
    for d in default_list():
        if d["primary"]:
            return d
    lst = default_list()
    return lst[0] if lst else None

def default_add(mid: int) -> bool:
    if model_get(mid) is None or default_has(mid):
        return False
    pos = con().execute("SELECT COALESCE(MAX(pos),0)+1 FROM ai_default").fetchone()[0]
    con().execute("INSERT INTO ai_default(model_id,pos,is_primary) VALUES(?,?,0)", (mid, pos))
    _default_normalize()
    return True

def _default_remove_raw(mid: int) -> None:
    con().execute("DELETE FROM ai_default WHERE model_id=?", (mid,))

def default_remove(mid: int) -> None:
    _default_remove_raw(mid)
    _default_normalize()

def _default_normalize() -> None:
    """Dense positions 1..n and exactly one primary (the first one if none is flagged)."""
    c = con()
    rows = c.execute("SELECT model_id, is_primary FROM ai_default ORDER BY pos").fetchall()
    prim = next((r[0] for r in rows if r[1]), rows[0][0] if rows else None)
    for i, (mid, _) in enumerate(rows, 1):
        c.execute("UPDATE ai_default SET pos=?, is_primary=? WHERE model_id=?", (i, 1 if mid == prim else 0, mid))

def default_move(mid: int, delta: int) -> None:
    ids = [d["id"] for d in default_list()]
    if mid not in ids:
        return
    i, j = ids.index(mid), max(0, min(len(ids) - 1, ids.index(mid) + delta))
    ids.insert(j, ids.pop(i))
    for pos, m in enumerate(ids, 1):
        con().execute("UPDATE ai_default SET pos=? WHERE model_id=?", (pos, m))

def default_set_primary(mid: int) -> bool:
    if not default_has(mid):
        return False
    con().execute("UPDATE ai_default SET is_primary=CASE WHEN model_id=? THEN 1 ELSE 0 END", (mid,))
    return True

def user_get(uid: int) -> dict:
    """Always returns a row (created with the initial credits on first use)."""
    c = con()
    r = c.execute("SELECT uid, model_id, admin_set, fb_notified, credits, last_reset, footer FROM ai_user WHERE uid=?",
                  (uid,)).fetchone()
    if r is None:
        c.execute("INSERT OR IGNORE INTO ai_user(uid, credits, last_reset) VALUES(?,?,?)",
                  (uid, setting_int("credits_initial", 20), ""))
        r = c.execute("SELECT uid, model_id, admin_set, fb_notified, credits, last_reset, footer FROM ai_user "
                      "WHERE uid=?", (uid,)).fetchone()
    return {"uid": r[0], "model_id": r[1], "admin_set": bool(r[2]), "fb_notified": bool(r[3]), "credits": r[4],
            "last_reset": r[5] or "", "footer": bool(r[6])}

def user_set_model(uid: int, model_id: Optional[int], admin_set: bool = False) -> None:
    user_get(uid)
    con().execute("UPDATE ai_user SET model_id=?, admin_set=?, fb_notified=0 WHERE uid=?",
                  (model_id, int(admin_set and model_id is not None), uid))

def user_mark_notified(uid: int) -> None:
    user_get(uid)
    con().execute("UPDATE ai_user SET fb_notified=1 WHERE uid=?", (uid,))

def user_set_footer(uid: int, on: bool) -> None:
    user_get(uid)
    con().execute("UPDATE ai_user SET footer=? WHERE uid=?", (int(on), uid))

def credits_add(uid: int, n: int) -> int:
    user_get(uid)
    con().execute("UPDATE ai_user SET credits=MAX(0, credits+?) WHERE uid=?", (n, uid))
    return user_get(uid)["credits"]

def credits_charge(uid: int) -> int:
    """Deduct exactly 1, never below zero."""
    user_get(uid)
    con().execute("UPDATE ai_user SET credits=MAX(0, credits-1) WHERE uid=?", (uid,))
    return user_get(uid)["credits"]

def credits_daily_reset(uid: int, day: str, cap: int) -> bool:
    """Give the daily cap exactly once per `day`: the check-and-record is ONE atomic UPDATE."""
    user_get(uid)
    cur = con().execute("UPDATE ai_user SET credits=MAX(credits, ?), last_reset=? WHERE uid=? AND last_reset<>?",
                        (cap, day, uid, day))
    return cur.rowcount > 0

def limits_get(pid: int) -> dict:
    r = con().execute("SELECT data FROM ai_limits WHERE provider_id=?", (pid,)).fetchone()
    try:
        return json.loads(r[0]) if r else {}
    except ValueError:
        return {}

def limits_set(pid: int, data: dict) -> None:
    con().execute("INSERT INTO ai_limits(provider_id,data) VALUES(?,?) ON CONFLICT(provider_id) DO UPDATE SET "
                  "data=excluded.data", (pid, json.dumps(data)))

def usage_get(scope: str, day: str) -> Dict[str, int]:
    r = con().execute("SELECT n, tok FROM ai_usage WHERE scope=? AND day=?", (scope, day)).fetchone()
    return {"n": r[0], "tok": r[1]} if r else {"n": 0, "tok": 0}

def usage_inc(scope: str, day: str, n: int = 0, tok: int = 0) -> None:
    con().execute("INSERT INTO ai_usage(scope,day,n,tok) VALUES(?,?,?,?) ON CONFLICT(scope,day) DO UPDATE SET "
                  "n=n+excluded.n, tok=tok+excluded.tok", (scope, day, n, tok))

def usage_reset(pid: int) -> None:
    con().execute("DELETE FROM ai_usage WHERE scope=? OR scope LIKE ?", (f"p:{pid}", f"u:{pid}:%"))

def usage_prune(keep_day: str) -> None:
    con().execute("DELETE FROM ai_usage WHERE day<?", (keep_day,))

def mem_load(uid: int, n: int = MEM_KEEP) -> List[tuple]:
    rows = con().execute("SELECT role, text FROM (SELECT id, role, text FROM ai_mem WHERE uid=? ORDER BY id DESC "
                         "LIMIT ?) ORDER BY id", (uid, n)).fetchall()
    return [(r[0], r[1]) for r in rows]

def mem_add(uid: int, role: str, text: str) -> None:
    c = con()
    c.execute("INSERT INTO ai_mem(uid, role, text) VALUES(?,?,?)", (uid, role, text))
    c.execute("DELETE FROM ai_mem WHERE uid=? AND id NOT IN (SELECT id FROM ai_mem WHERE uid=? ORDER BY id DESC "
              "LIMIT ?)", (uid, uid, MEM_KEEP))

def mem_clear(uid: int) -> int:
    return con().execute("DELETE FROM ai_mem WHERE uid=?", (uid,)).rowcount

def sec_add(uid: int, chat_id: int, target_id: int = 0, label: str = "") -> None:
    con().execute("INSERT INTO ai_sec_chat(uid,chat_id,target_id,label,created) VALUES(?,?,?,?,?) "
                  "ON CONFLICT(uid,chat_id,target_id) DO UPDATE SET label=excluded.label",
                  (uid, chat_id, target_id, label, int(time.time())))

def sec_remove(uid: int, chat_id: int, target_id: Optional[int] = None) -> int:
    if target_id is None:
        return con().execute("DELETE FROM ai_sec_chat WHERE uid=? AND chat_id=?", (uid, chat_id)).rowcount
    return con().execute("DELETE FROM ai_sec_chat WHERE uid=? AND chat_id=? AND target_id=?",
                         (uid, chat_id, target_id)).rowcount

def sec_list(uid: int) -> List[dict]:
    return [{"chat_id": r[0], "target_id": r[1], "label": r[2] or ""} for r in
            con().execute("SELECT chat_id, target_id, label FROM ai_sec_chat WHERE uid=? ORDER BY created", (uid,))]

def sec_clear(uid: int) -> None:
    con().execute("DELETE FROM ai_sec_chat WHERE uid=?", (uid,))

def purge_user(uid: int) -> None:
    c = con()
    for t in ("ai_user", "ai_mem", "ai_sec_chat"):
        c.execute(f"DELETE FROM {t} WHERE uid=?", (uid,))
    c.execute("DELETE FROM ai_usage WHERE scope LIKE ?", (f"u:%:{uid}",))
