import re
import secrets
import time
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("Asia/Tehran")
except Exception:
    TZ = timezone(timedelta(hours=3, minutes=30))

from . import store
SCALE = 100
MAX_CARDS = 10
OPEN_TTL = 86400
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
FA = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٬,٫", "01234567890123456789,,.")
DEFAULTS = {
    "on": "0", "hour": "100", "gift": "300", "ref": "200", "rate_xp": "3000", "rate_rial": "200000",
    "min": "500", "max": "100000", "presets": "10,30,60,100", "acl": "0", "pend_max": "3", "warn": "2",
    "ph_on": "0", "ph_pre": "",
    "ag_on": "1", "ag_gid": "0", "ag_t_log": "0", "ag_t_buy": "0", "ag_t_new": "0", "ag_t_notif": "0",
    "ag_t_chat": "0", "ag_t_bc": "0", "ag_e_log": "1", "ag_e_new": "1", "ag_e_notif": "1", "ag_e_click": "0",
}
SCHEMA = """
CREATE TABLE IF NOT EXISTS xp_setting(k TEXT PRIMARY KEY, v TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS bu(uid INTEGER PRIMARY KEY, t0 REAL NOT NULL, name TEXT, un TEXT, ref INTEGER, via TEXT,
  dead INTEGER NOT NULL DEFAULT 0, phone TEXT, ph_at REAL, paused INTEGER NOT NULL DEFAULT 0);
CREATE UNIQUE INDEX IF NOT EXISTS ix_bu_phone ON bu(phone) WHERE phone IS NOT NULL;
CREATE TABLE IF NOT EXISTS xp_wallet(uid INTEGER PRIMARY KEY, bal INTEGER NOT NULL DEFAULT 0 CHECK(bal>=0),
  carry INTEGER NOT NULL DEFAULT 0, gift INTEGER NOT NULL DEFAULT 0) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS xp_tx(id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER NOT NULL, d INTEGER NOT NULL,
  kind TEXT NOT NULL, ref TEXT UNIQUE, bal INTEGER NOT NULL, ts REAL NOT NULL, note TEXT);
CREATE INDEX IF NOT EXISTS ix_xp_tx_uid ON xp_tx(uid, id);
CREATE TABLE IF NOT EXISTS xp_use(uid INTEGER NOT NULL, day TEXT NOT NULL, u INTEGER NOT NULL, s INTEGER NOT NULL,
  PRIMARY KEY(uid, day)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS xp_ref(inv INTEGER PRIMARY KEY, by INTEGER NOT NULL, ts REAL NOT NULL, u INTEGER NOT NULL) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS ix_xp_ref_by ON xp_ref(by);
CREATE TABLE IF NOT EXISTS xp_card(id INTEGER PRIMARY KEY AUTOINCREMENT, num TEXT NOT NULL UNIQUE, holder TEXT NOT NULL, bank TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS xp_order(code TEXT PRIMARY KEY, uid INTEGER NOT NULL, xp INTEGER NOT NULL, rials INTEGER NOT NULL,
  st TEXT NOT NULL, t0 REAL NOT NULL, t1 REAL, by INTEGER, photo TEXT, fid TEXT, gm INTEGER, rate TEXT) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS ix_xp_order_uid ON xp_order(uid, t0);
CREATE INDEX IF NOT EXISTS ix_xp_order_st ON xp_order(st, t0);
CREATE UNIQUE INDEX IF NOT EXISTS ix_xp_order_photo ON xp_order(photo) WHERE photo IS NOT NULL;
CREATE TABLE IF NOT EXISTS bc_job(id INTEGER PRIMARY KEY AUTOINCREMENT, src_chat INTEGER NOT NULL, src_msg INTEGER NOT NULL,
  mode TEXT NOT NULL, st TEXT NOT NULL, total INTEGER NOT NULL, sent INTEGER NOT NULL DEFAULT 0, fail INTEGER NOT NULL DEFAULT 0,
  cur INTEGER NOT NULL DEFAULT 0, t0 REAL NOT NULL, t1 REAL, by INTEGER, st_chat INTEGER, st_msg INTEGER);
"""
SET = {}
READY = {"v": False}

def con():
    return store.con()

def init():
    con().executescript(SCHEMA)
    SET.clear()
    SET.update(DEFAULTS)
    for k, v in con().execute("SELECT k, v FROM xp_setting").fetchall():
        if k in DEFAULTS:
            SET[k] = v
    READY["v"] = True

def ensure():
    if not READY["v"]:
        init()

@contextmanager
def txn():
    ensure()
    c = con()
    if c.in_transaction:
        c.execute("ROLLBACK")
    c.execute("BEGIN IMMEDIATE")
    try:
        yield c
    except BaseException:
        c.execute("ROLLBACK")
        raise
    c.execute("COMMIT")

def get(k):
    ensure()
    return SET.get(k, DEFAULTS.get(k, ""))

def iget(k):
    try:
        return int(get(k))
    except ValueError:
        return int(DEFAULTS[k]) if DEFAULTS.get(k, "").lstrip("-").isdigit() else 0

def put(k, v):
    ensure()
    if k not in DEFAULTS:
        return
    v = str(v)
    con().execute("INSERT INTO xp_setting(k, v) VALUES(?, ?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, v))
    SET[k] = v

def on():
    return get("on") == "1"

def parse_units(text, allow_zero=False):
    t = str(text).strip().translate(FA).replace(",", "")
    if not re.fullmatch(r"\d{1,9}(?:\.\d{1,2})?", t):
        return None
    try:
        d = Decimal(t)
    except InvalidOperation:
        return None
    u = int((d * SCALE).to_integral_value())
    if u < 0 or (u == 0 and not allow_zero):
        return None
    return u

def parse_int(text, lo=0, hi=10 ** 12):
    t = str(text).strip().translate(FA).replace(",", "")
    if not re.fullmatch(r"\d{1,13}", t):
        return None
    n = int(t)
    return n if lo <= n <= hi else None

def fmt(u):
    u = int(u)
    sign = "-" if u < 0 else ""
    u = abs(u)
    whole, frac = divmod(u, SCALE)
    s = f"{whole:,}"
    if frac:
        s += "." + f"{frac:02d}".rstrip("0")
    return sign + s

def xp(u):
    return f"{fmt(u)} xp🔮"

def rials(n):
    return f"{int(n):,} ریال"

def price(units):
    rx, rr = iget("rate_xp"), iget("rate_rial")
    if rx <= 0 or rr <= 0 or units <= 0:
        return 0
    return -(-units * rr // rx)

def rate_text():
    return f"{fmt(iget('rate_xp'))} xp🔮 = {rials(iget('rate_rial'))}"

def set_rate(xp_units, rial):
    if xp_units <= 0 or rial <= 0:
        return False
    put("rate_xp", xp_units)
    put("rate_rial", rial)
    return True

def presets():
    out = []
    for t in get("presets").split(","):
        n = parse_int(t, 1, 10 ** 7)
        if n and n * SCALE not in out:
            out.append(n * SCALE)
    return out[:6]

def now():
    return time.time()

def jalali(gy, gm, gd):
    cum = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)
    gy2 = gy + 1 if gm > 2 else gy
    days = 355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400 + gd + cum[gm - 1]
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        return jy, 1 + days // 31, 1 + days % 31
    return jy, 7 + (days - 186) // 30, 1 + (days - 186) % 30

def teh(ts=None):
    d = datetime.fromtimestamp(ts if ts is not None else now(), TZ)
    jy, jm, jd = jalali(d.year, d.month, d.day)
    return f"{jy:04d}/{jm:02d}/{jd:02d} - {d:%H:%M:%S} (تهران)"

def day_key(ts=None):
    return datetime.fromtimestamp(ts if ts is not None else now(), timezone.utc).strftime("%Y-%m-%d")

def _wallet(c, uid):
    c.execute("INSERT OR IGNORE INTO xp_wallet(uid) VALUES(?)", (uid,))
    return c.execute("SELECT bal, carry, gift FROM xp_wallet WHERE uid=?", (uid,)).fetchone()

def balance(uid):
    ensure()
    r = con().execute("SELECT bal FROM xp_wallet WHERE uid=?", (uid,)).fetchone()
    return r[0] if r else 0

def gift_claimed(uid):
    ensure()
    r = con().execute("SELECT gift FROM xp_wallet WHERE uid=?", (uid,)).fetchone()
    return bool(r and r[0])

def _apply(c, uid, delta, kind, ref=None, note=""):
    bal, _, _ = _wallet(c, uid)
    new = bal + delta
    if new < 0:
        return None
    if ref is not None:
        cur = c.execute("INSERT INTO xp_tx(uid, d, kind, ref, bal, ts, note) VALUES(?,?,?,?,?,?,?) ON CONFLICT(ref) DO NOTHING",
                        (uid, delta, kind, ref, new, now(), note))
        if cur.rowcount != 1:
            return None
    else:
        c.execute("INSERT INTO xp_tx(uid, d, kind, bal, ts, note) VALUES(?,?,?,?,?,?)", (uid, delta, kind, new, now(), note))
    c.execute("UPDATE xp_wallet SET bal=? WHERE uid=?", (new, uid))
    return new

def apply(uid, delta, kind, ref=None, note=""):
    with txn() as c:
        return _apply(c, uid, int(delta), kind, ref, note)

def grant_gift(uid):
    with txn() as c:
        _wallet(c, uid)
        cur = c.execute("UPDATE xp_wallet SET gift=1 WHERE uid=? AND gift=0", (uid,))
        if cur.rowcount != 1:
            return None
        amount = iget("gift")
        if amount <= 0:
            return 0
        _apply(c, uid, amount, "gift", f"gift:{uid}", "هدیه‌ی فعال‌سازی")
        return amount

def charge(items):
    ensure()
    rate = iget("hour")
    out = []
    if rate <= 0 or not items:
        return [(u, "free", 0, balance(u)) for u, _ in items]
    day = day_key()
    with txn() as c:
        for uid, secs in items:
            secs = max(0, int(secs))
            bal, carry, _ = _wallet(c, uid)
            num = carry + secs * rate
            cost, carry = divmod(num, 3600)
            spent = min(cost, bal)
            new = bal - spent
            c.execute("UPDATE xp_wallet SET bal=?, carry=? WHERE uid=?", (new, 0 if new == 0 else carry, uid))
            if spent or secs:
                c.execute("INSERT INTO xp_use(uid, day, u, s) VALUES(?,?,?,?) ON CONFLICT(uid, day) DO UPDATE SET u=u+excluded.u, s=s+excluded.s",
                          (uid, day, spent, secs))
            out.append((uid, "empty" if new == 0 else "ok", spent, new))
    return out

def usage_total(uid):
    ensure()
    r = con().execute("SELECT COALESCE(SUM(u),0), COALESCE(SUM(s),0) FROM xp_use WHERE uid=?", (uid,)).fetchone()
    return r[0], r[1]

def history(uid, n=10):
    ensure()
    return con().execute("SELECT d, kind, bal, ts, note FROM xp_tx WHERE uid=? ORDER BY id DESC LIMIT ?", (uid, n)).fetchall()

def prune(days=45):
    ensure()
    con().execute("DELETE FROM xp_use WHERE day < ?", (day_key(now() - days * 86400),))

def user_seen(uid, name, un, ref=None, via=""):
    with txn() as c:
        row = c.execute("SELECT uid, ref FROM bu WHERE uid=?", (uid,)).fetchone()
        if row:
            c.execute("UPDATE bu SET name=?, un=?, dead=0 WHERE uid=?", (name or "", un or "", uid))
            return False, row[1]
        valid = None
        if ref and ref != uid and c.execute("SELECT 1 FROM bu WHERE uid=?", (ref,)).fetchone():
            valid = ref
        c.execute("INSERT INTO bu(uid, t0, name, un, ref, via) VALUES(?,?,?,?,?,?)",
                  (uid, now(), name or "", un or "", valid, via if valid else ""))
        return True, valid

def import_users(rows):
    with txn() as c:
        before = c.total_changes
        c.executemany("INSERT OR IGNORE INTO bu(uid, t0, name, un) VALUES(?,?,?,?)", [(u, now(), n or "", un or "") for u, n, un in rows])
        return c.total_changes - before

def user_get(uid):
    ensure()
    r = con().execute("SELECT uid, t0, name, un, ref, via, dead, phone, ph_at, paused FROM bu WHERE uid=?", (uid,)).fetchone()
    if not r:
        return None
    return dict(zip(("uid", "t0", "name", "un", "ref", "via", "dead", "phone", "ph_at", "paused"), r))

def user_count():
    ensure()
    return con().execute("SELECT COUNT(*) FROM bu").fetchone()[0]

def mark_dead(uid):
    ensure()
    con().execute("UPDATE bu SET dead=1 WHERE uid=?", (uid,))

def phone_set(uid, phone):
    with txn() as c:
        if not c.execute("SELECT 1 FROM bu WHERE uid=?", (uid,)).fetchone():
            c.execute("INSERT INTO bu(uid, t0) VALUES(?, ?)", (uid, now()))
        hit = c.execute("SELECT uid FROM bu WHERE phone=? AND uid<>?", (phone, uid)).fetchone()
        if hit:
            return "dup"
        c.execute("UPDATE bu SET phone=?, ph_at=? WHERE uid=?", (phone, now(), uid))
        return "ok"

def phone_get(uid):
    ensure()
    r = con().execute("SELECT phone FROM bu WHERE uid=?", (uid,)).fetchone()
    return r[0] if r and r[0] else None

def phone_clear_all():
    ensure()
    con().execute("UPDATE bu SET phone=NULL, ph_at=NULL")

def paused(uid):
    ensure()
    r = con().execute("SELECT paused FROM bu WHERE uid=?", (uid,)).fetchone()
    return bool(r and r[0])

def set_paused(uid, v):
    with txn() as c:
        if not c.execute("SELECT 1 FROM bu WHERE uid=?", (uid,)).fetchone():
            c.execute("INSERT INTO bu(uid, t0) VALUES(?, ?)", (uid, now()))
        c.execute("UPDATE bu SET paused=? WHERE uid=?", (1 if v else 0, uid))

def referral_reward(inv, by):
    if inv == by or inv <= 0 or by <= 0:
        return None
    with txn() as c:
        row = c.execute("SELECT ref FROM bu WHERE uid=?", (inv,)).fetchone()
        if not row or row[0] != by:
            return None
        amount = iget("ref")
        cur = c.execute("INSERT OR IGNORE INTO xp_ref(inv, by, ts, u) VALUES(?,?,?,?)", (inv, by, now(), amount))
        if cur.rowcount != 1:
            return None
        if amount <= 0:
            return 0
        new = _apply(c, by, amount, "invite", f"ref:{inv}", f"دعوت کاربر {inv}")
        return amount if new is not None else None

def referral_rewarded(inv):
    ensure()
    return con().execute("SELECT 1 FROM xp_ref WHERE inv=?", (inv,)).fetchone() is not None

def referral_stats(by):
    ensure()
    r = con().execute("SELECT COUNT(*), COALESCE(SUM(u),0) FROM xp_ref WHERE by=?", (by,)).fetchone()
    invited = con().execute("SELECT COUNT(*) FROM bu WHERE ref=?", (by,)).fetchone()[0]
    return invited, r[0], r[1]

def cards():
    ensure()
    return con().execute("SELECT id, num, holder, bank FROM xp_card ORDER BY id").fetchall()

def card_add(num, holder, bank):
    num = str(num).translate(FA).replace(" ", "").replace("-", "")
    if not re.fullmatch(r"\d{16}", num):
        return "bad"
    holder, bank = " ".join(str(holder).split())[:40], " ".join(str(bank).split())[:30]
    if not holder or not bank:
        return "bad"
    with txn() as c:
        if c.execute("SELECT COUNT(*) FROM xp_card").fetchone()[0] >= MAX_CARDS:
            return "full"
        if c.execute("SELECT 1 FROM xp_card WHERE num=?", (num,)).fetchone():
            return "dup"
        c.execute("INSERT INTO xp_card(num, holder, bank) VALUES(?,?,?)", (num, holder, bank))
        return "ok"

def card_del(cid):
    ensure()
    return con().execute("DELETE FROM xp_card WHERE id=?", (cid,)).rowcount == 1

def luhn(num):
    s, alt = 0, False
    for ch in reversed(num):
        d = int(ch)
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        s += d
        alt = not alt
    return s % 10 == 0

ORDER_COLS = ("code", "uid", "xp", "rials", "st", "t0", "t1", "by", "photo", "fid", "gm", "rate")

def order_get(code):
    ensure()
    r = con().execute("SELECT " + ",".join(ORDER_COLS) + " FROM xp_order WHERE code=?", (code,)).fetchone()
    return dict(zip(ORDER_COLS, r)) if r else None

def order_create(uid, units):
    if units < iget("min") or units > iget("max"):
        return "range", None
    total = price(units)
    if total <= 0:
        return "rate", None
    with txn() as c:
        t = now()
        c.execute("UPDATE xp_order SET st='exp', t1=? WHERE uid=? AND st='wait'", (t, uid))
        c.execute("UPDATE xp_order SET st='exp', t1=? WHERE st='wait' AND t0<?", (t, t - OPEN_TTL))
        if c.execute("SELECT COUNT(*) FROM xp_order WHERE uid=? AND st='pend'", (uid,)).fetchone()[0] >= max(1, iget("pend_max")):
            return "many", None
        for _ in range(30):
            code = "XP-" + "".join(secrets.choice(CODE_ALPHABET) for _ in range(8))
            cur = c.execute("INSERT OR IGNORE INTO xp_order(code, uid, xp, rials, st, t0, rate) VALUES(?,?,?,?,?,?,?)",
                            (code, uid, units, total, "wait", t, f"{iget('rate_xp')}:{iget('rate_rial')}"))
            if cur.rowcount == 1:
                return "ok", {"code": code, "uid": uid, "xp": units, "rials": total}
        return "fail", None

def order_wait(uid):
    ensure()
    r = con().execute("SELECT code FROM xp_order WHERE uid=? AND st='wait' AND t0>=? ORDER BY t0 DESC LIMIT 1",
                      (uid, now() - OPEN_TTL)).fetchone()
    return order_get(r[0]) if r else None

def order_cancel(uid, code):
    ensure()
    return con().execute("UPDATE xp_order SET st='exp', t1=? WHERE code=? AND uid=? AND st='wait'", (now(), code, uid)).rowcount == 1

def order_submit(code, uid, photo_uid, file_id):
    with txn() as c:
        row = c.execute("SELECT uid, st, t0 FROM xp_order WHERE code=?", (code,)).fetchone()
        if not row or row[0] != uid:
            return "none"
        if row[1] != "wait" or row[2] < now() - OPEN_TTL:
            return "closed"
        if c.execute("SELECT 1 FROM xp_order WHERE photo=?", (photo_uid,)).fetchone():
            return "dup"
        c.execute("UPDATE xp_order SET st='pend', photo=?, fid=?, t1=? WHERE code=? AND st='wait'", (photo_uid, file_id, now(), code))
        return "ok"

def order_set_msg(code, gm):
    ensure()
    con().execute("UPDATE xp_order SET gm=? WHERE code=?", (gm, code))

def order_decide(code, admin, approve):
    with txn() as c:
        row = c.execute("SELECT uid, xp, st FROM xp_order WHERE code=?", (code,)).fetchone()
        if not row:
            return "none", None
        if row[2] != "pend":
            return "done", row[2]
        cur = c.execute("UPDATE xp_order SET st=?, by=?, t1=? WHERE code=? AND st='pend'",
                        ("ok" if approve else "rej", admin, now(), code))
        if cur.rowcount != 1:
            return "done", None
        if approve:
            new = _apply(c, row[0], row[1], "buy", f"order:{code}", f"خرید {code}")
            if new is None:
                c.execute("UPDATE xp_order SET st='pend', by=NULL WHERE code=?", (code,))
                return "fail", None
            return "ok", new
        return "rej", balance(row[0])

def orders(state, n=8, off=0):
    ensure()
    return con().execute("SELECT code, uid, xp, rials, st, t0 FROM xp_order WHERE st=? ORDER BY t0 DESC LIMIT ? OFFSET ?",
                         (state, n, off)).fetchall()

def order_count(state):
    ensure()
    return con().execute("SELECT COUNT(*) FROM xp_order WHERE st=?", (state,)).fetchone()[0]

def user_orders(uid, n=5):
    ensure()
    return con().execute("SELECT code, xp, rials, st, t0 FROM xp_order WHERE uid=? ORDER BY t0 DESC LIMIT ?", (uid, n)).fetchall()

def bc_active():
    ensure()
    r = con().execute("SELECT id FROM bc_job WHERE st='run' ORDER BY id LIMIT 1").fetchone()
    return r[0] if r else None

BC_COLS = ("id", "src_chat", "src_msg", "mode", "st", "total", "sent", "fail", "cur", "t0", "t1", "by", "st_chat", "st_msg")

def bc_get(jid):
    ensure()
    r = con().execute("SELECT " + ",".join(BC_COLS) + " FROM bc_job WHERE id=?", (jid,)).fetchone()
    return dict(zip(BC_COLS, r)) if r else None

def bc_create(src_chat, src_msg, mode, by):
    with txn() as c:
        if c.execute("SELECT 1 FROM bc_job WHERE st='run'").fetchone():
            return None
        total = c.execute("SELECT COUNT(*) FROM bu WHERE dead=0").fetchone()[0]
        cur = c.execute("INSERT INTO bc_job(src_chat, src_msg, mode, st, total, t0, by) VALUES(?,?,?,?,?,?,?)",
                        (src_chat, src_msg, mode, "run", total, now(), by))
        return cur.lastrowid

def bc_status_msg(jid, chat, msg):
    ensure()
    con().execute("UPDATE bc_job SET st_chat=?, st_msg=? WHERE id=?", (chat, msg, jid))

def bc_batch(jid, n=25):
    j = bc_get(jid)
    if not j or j["st"] != "run":
        return []
    return [r[0] for r in con().execute("SELECT uid FROM bu WHERE uid>? AND dead=0 ORDER BY uid LIMIT ?", (j["cur"], n)).fetchall()]

def bc_progress(jid, cur_uid, sent, fail):
    ensure()
    con().execute("UPDATE bc_job SET cur=?, sent=sent+?, fail=fail+? WHERE id=? AND st='run'", (cur_uid, sent, fail, jid))

def bc_finish(jid, state="done"):
    ensure()
    con().execute("UPDATE bc_job SET st=?, t1=? WHERE id=? AND st='run'", (state, now(), jid))
