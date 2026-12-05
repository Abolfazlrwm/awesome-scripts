import json
import os
import sqlite3
PATH = os.getenv("EXT_DB") or "sikoself_ext.db"
_con = None
SCHEMA = """
CREATE TABLE IF NOT EXISTS kv(uid INTEGER, k TEXT, v TEXT, PRIMARY KEY(uid,k)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS qa(uid INTEGER, q TEXT, qo TEXT, a TEXT, PRIMARY KEY(uid,q)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS job(id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, kind TEXT, st TEXT,
  p TEXT, lo REAL, hi REAL, hist TEXT, nxt REAL, t0 REAL, t1 REAL, fast INTEGER DEFAULT 0, tgt TEXT);
CREATE TABLE IF NOT EXISTS item(job INTEGER, seq INTEGER, ref TEXT, t TEXT, st TEXT, note TEXT,
  PRIMARY KEY(job,seq)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS chats(uid INTEGER, gen INTEGER, kind TEXT, seq INTEGER, cid INTEGER, t TEXT, own INTEGER,
  PRIMARY KEY(uid,gen,kind,seq)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS ix_chats_cid ON chats(uid,gen,cid);
CREATE TABLE IF NOT EXISTS sel(sid TEXT, cid INTEGER, PRIMARY KEY(sid,cid)) WITHOUT ROWID;
"""

def con():
    global _con
    if _con is None:
        _con = sqlite3.connect(PATH, isolation_level=None, check_same_thread=False)
        for pr in ("journal_mode=WAL", "synchronous=NORMAL", "cache_size=-1024", "temp_store=MEMORY"):
            _con.execute("PRAGMA " + pr)
        _con.executescript(SCHEMA)
    return _con

def q(sql, *a):
    return con().execute(sql, a)

def one(sql, *a):
    return q(sql, *a).fetchone()

def kget(uid, k, default=None):
    r = one("SELECT v FROM kv WHERE uid=? AND k=?", uid, k)
    return json.loads(r[0]) if r else default

def kset(uid, k, v):
    q("INSERT OR REPLACE INTO kv VALUES(?,?,?)", uid, k, json.dumps(v, ensure_ascii=False))

def startup():
    q("DELETE FROM sel")

def purge(uid):
    for t in ("kv", "qa", "chats"):
        q("DELETE FROM %s WHERE uid=?" % t, uid)
    q("DELETE FROM item WHERE job IN (SELECT id FROM job WHERE uid=?)", uid)
    q("DELETE FROM job WHERE uid=?", uid)
