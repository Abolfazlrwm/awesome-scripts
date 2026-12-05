import hashlib
import re
import secrets
import sqlite3
import time
import core as C
from aisvc import db as aidb
from pyrogram.enums import ChatType
from . import store, xpdb
ALERT = "در حالت نمایشی فقط قابل مشاهده است"
BADGE = "🧪 <i>Demo Mode</i> · حالت نمایشی\n\n"
CORE_VIEWS = frozenset({"menu", "look", "emo", "acl", "aadd", "adel", "mon", "ses", "sd", "bl", "cf", "brandv", "ek"})
XP_VIEWS = frozenset({"me", "bal", "wal", "buy", "inv", "ords", "off", "cu"})
DIGITS = re.compile(r"\d{5,}")
HANDLE = re.compile(r"@[A-Za-z][A-Za-z0-9_]{3,31}")
SALT = secrets.token_hex(8)
DB = {"c": None}

def fake(m):
    s = m.group(0)
    h = hashlib.sha256(f"{SALT}|{s}".encode()).hexdigest()
    d = "".join(str(int(ch, 16) % 10) for ch in h)
    while len(d) < len(s):
        d += d
    d = d[:len(s)]
    return ("1" if d[0] == "0" else d[0]) + d[1:]

def mask_handle(m):
    return m.group(0) if m.group(0).lower() == C.SUPPORT.lower() else "@demo_user"

def redact_text(text):
    return HANDLE.sub(mask_handle, DIGITS.sub(fake, text or ""))

def redact_markup(kb):
    for row in getattr(kb, "inline_keyboard", None) or []:
        for b in row:
            b.text = redact_text(b.text)
            if isinstance(b.callback_data, str):
                b.callback_data = DIGITS.sub(fake, b.callback_data)
            if getattr(b, "url", None):
                b.url = DIGITS.sub(fake, b.url)
            ct = getattr(b, "copy_text", None)
            if ct is not None and getattr(ct, "text", None):
                ct.text = DIGITS.sub(fake, ct.text)
    return kb

def sanitize(data):
    return DIGITS.sub("0", data or "")

def seed(c):
    t = time.time()
    users = [(0, "کاربر نمونه"), (10000001, "علی رضایی"), (10000002, "سارا محمدی"), (10000003, "امین یحیایی"), (10000004, "نرگس کریمی")]
    for i, (u, n) in enumerate(users):
        c.execute("INSERT INTO bu(uid, t0, name, un, phone) VALUES(?,?,?,?,?)", (u, t - 86400 * (6 - i), n, "", f"+98912000000{i}"))
    c.execute("UPDATE bu SET ref=0, via='ref_0' WHERE uid=10000002")
    for u, b in ((0, 1250), (10000001, 5000), (10000002, 300), (10000003, 0), (10000004, 12000)):
        c.execute("INSERT INTO xp_wallet(uid, bal, gift) VALUES(?,?,1)", (u, b))
    rows = [(0, 300, "gift", 300, "هدیه‌ی فعال‌سازی"), (0, 200, "invite", 500, "دعوت کاربر"), (0, 3000, "buy", 3500, "خرید"),
            (0, -2250, "usage", 1250, "مصرف")]
    for k, (u, d, kind, bal, note) in enumerate(rows):
        c.execute("INSERT INTO xp_tx(uid, d, kind, bal, ts, note) VALUES(?,?,?,?,?,?)", (u, d, kind, bal, t - 3600 * (10 - k), note))
    c.execute("INSERT INTO xp_use(uid, day, u, s) VALUES(0, ?, 2250, 81000)", (xpdb.day_key(),))
    c.execute("INSERT INTO xp_ref(inv, by, ts, u) VALUES(10000002, 0, ?, 200)", (t - 86400,))
    c.execute("INSERT INTO xp_card(num, holder, bank) VALUES('6034556788765483', 'Amin Yahyaei', 'Melli')")
    c.execute("INSERT INTO xp_card(num, holder, bank) VALUES('6034679088765483', 'Sara Mohammadi', 'Mellat')")
    orders = [("XP-DEMO0001", 10000001, 3000, 200000, "pend"), ("XP-DEMO0002", 10000002, 1000, 66667, "pend"),
              ("XP-DEMO0003", 10000004, 6000, 400000, "ok"), ("XP-DEMO0004", 10000003, 500, 33334, "rej")]
    for k, (code, u, x, r, s) in enumerate(orders):
        c.execute("INSERT INTO xp_order(code, uid, xp, rials, st, t0, rate) VALUES(?,?,?,?,?,?,?)",
                  (code, u, x, r, s, t - 1800 * (k + 1), "3000:200000"))

def demo_con():
    if DB["c"] is None:
        c = sqlite3.connect(":memory:", isolation_level=None, check_same_thread=False)
        c.executescript(store.SCHEMA)
        c.executescript(xpdb.SCHEMA)
        c.executescript(aidb.SCHEMA)
        seed(c)
        DB["c"] = c
    return DB["c"]

def sandbox(fn):
    con = demo_con()
    saved = store._con, aidb._con
    store._con = aidb._con = con
    con.execute("BEGIN")
    try:
        return fn()
    finally:
        try:
            con.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        store._con, aidb._con = saved

def render(make):
    text, kb = sandbox(make)
    if kb is not None:
        redact_markup(kb)
    return BADGE + redact_text(text), kb

def route(data):
    kind, _, arg = data.partition(":")
    op = arg.partition(":")[0]
    if kind == "m":
        return C.PAGES.get(arg)
    if kind == "a":
        if op in CORE_VIEWS or op in C.ADMIN_VIEWS:
            return lambda: C.admin_view(arg)
        return None
    if kind == "xp" and op in XP_VIEWS:
        from . import xp
        return xp.PAGES.get(op)
    if kind == "ai" and op == "p":
        from . import ai
        n = arg.partition(":")[2]
        return lambda: ai.ai_page(C.CUR.get(), int(n) if n.isdigit() else 0)
    return None

async def on_cb(c, q):
    data = sanitize(q.data)
    if data == "noop":
        return await C.rpc(q.answer)
    make = route(data)
    if make is None:
        return await C.rpc(q.answer, ALERT, show_alert=True)
    private = bool(q.message and q.message.chat and q.message.chat.type == ChatType.PRIVATE)
    toks = [(C.DEMO, C.DEMO.set(True)), (C.CUR, C.CUR.set(0)), (C.PVC, C.PVC.set(private)), (C.ICONS, C.ICONS.set(not q.inline_message_id))]
    try:
        await C.show(q, lambda: render(make))
    except Exception:
        C.log.exception("demo render")
        await C.rpc(q.answer, "خطا", show_alert=True)
    finally:
        for var, tok in reversed(toks):
            var.reset(tok)

async def on_msg(c, m):
    if not (m.chat and m.chat.type == ChatType.PRIVATE):
        return
    head = (m.text or "").split(maxsplit=1)
    if not head or head[0].split("@")[0] != "/start":
        return
    toks = [(C.DEMO, C.DEMO.set(True)), (C.CUR, C.CUR.set(0)), (C.PVC, C.PVC.set(True))]
    try:
        await C.put(m, lambda: render(C.PAGES["main"]))
    finally:
        for var, tok in reversed(toks):
            var.reset(tok)

def install():
    C.DEMO_HOOK.update({"msg": on_msg, "cb": on_cb})
