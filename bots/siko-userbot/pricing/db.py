"""SQLite access (project's sync sqlite3 connection; times in epoch ms)."""
import sqlite3
SCHEMA = """
CREATE TABLE IF NOT EXISTS price_cache(
  symbol TEXT PRIMARY KEY, price REAL, change_pct REAL, source TEXT, ts INTEGER, confidence INTEGER);
CREATE TABLE IF NOT EXISTS provider_health(
  name TEXT PRIMARY KEY, type TEXT, success_count INTEGER DEFAULT 0, fail_count INTEGER DEFAULT 0,
  avg_latency REAL DEFAULT 0, last_status TEXT, cooldown_until INTEGER DEFAULT 0, updated_at INTEGER);
CREATE TABLE IF NOT EXISTS symbol_map(symbol TEXT PRIMARY KEY, cg_id TEXT, updated_at INTEGER);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
"""
_con = None

def use(con):
    """Bind an existing connection (the project's store.con(), or a test one) and create tables."""
    global _con
    _con = con
    con.executescript(SCHEMA)
    return con

def con():
    global _con
    if _con is None:
        import os
        use(sqlite3.connect(os.getenv("EXT_DB") or "sikoself_ext.db", isolation_level=None,
                            check_same_thread=False))
    return _con

def cache_get(symbol):
    r = con().execute("SELECT symbol,price,change_pct,source,ts,confidence FROM price_cache WHERE symbol=?",
                      (symbol,)).fetchone()
    if not r:
        return None
    return {"symbol": r[0], "price": r[1], "change": r[2] or 0.0, "source": r[3] or "",
            "ts": r[4] or 0, "confidence": r[5]}

def cache_put(symbol, price, change, source, ts, confidence):
    con().execute("INSERT INTO price_cache(symbol,price,change_pct,source,ts,confidence) VALUES(?,?,?,?,?,?) "
                  "ON CONFLICT(symbol) DO UPDATE SET price=excluded.price, change_pct=excluded.change_pct, "
                  "source=excluded.source, ts=excluded.ts, confidence=excluded.confidence",
                  (symbol, price, change, source, ts, confidence))

_HCOLS = "name,type,success_count,fail_count,avg_latency,last_status,cooldown_until,updated_at"

def _hrow(r):
    return {"name": r[0], "type": r[1], "success_count": r[2] or 0, "fail_count": r[3] or 0,
            "avg_latency": r[4] or 0.0, "last_status": r[5] or "", "cooldown_until": r[6] or 0,
            "updated_at": r[7] or 0}

def health_all(ptype):
    rows = con().execute(f"SELECT {_HCOLS} FROM provider_health WHERE type=?", (ptype,)).fetchall()
    return {r[0]: _hrow(r) for r in rows}

def health_get(name):
    r = con().execute(f"SELECT {_HCOLS} FROM provider_health WHERE name=?", (name,)).fetchone()
    return _hrow(r) if r else None

def health_put(row):
    con().execute(f"INSERT INTO provider_health({_HCOLS}) VALUES(?,?,?,?,?,?,?,?) "
                  "ON CONFLICT(name) DO UPDATE SET type=excluded.type, success_count=excluded.success_count, "
                  "fail_count=excluded.fail_count, avg_latency=excluded.avg_latency, "
                  "last_status=excluded.last_status, cooldown_until=excluded.cooldown_until, "
                  "updated_at=excluded.updated_at",
                  (row["name"], row["type"], row["success_count"], row["fail_count"], row["avg_latency"],
                   row["last_status"], row["cooldown_until"], row["updated_at"]))

def symbol_get(symbol):
    r = con().execute("SELECT cg_id FROM symbol_map WHERE symbol=?", (symbol,)).fetchone()
    return r[0] if r else None

def symbol_put(symbol, cg_id, ts):
    con().execute("INSERT INTO symbol_map(symbol,cg_id,updated_at) VALUES(?,?,?) "
                  "ON CONFLICT(symbol) DO UPDATE SET cg_id=excluded.cg_id, updated_at=excluded.updated_at",
                  (symbol, cg_id, ts))

def setting_get(key, default=None):
    r = con().execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return r[0] if r and r[0] is not None else default

def setting_set(key, value):
    con().execute("INSERT INTO settings(key,value) VALUES(?,?) "
                  "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, str(value)))

def setting_del(key):
    con().execute("DELETE FROM settings WHERE key=?", (key,))
