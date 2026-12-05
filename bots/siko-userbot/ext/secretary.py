import re
import time
import core as C
from pyrogram.enums import ChatType, ParseMode
from . import store, util
MAX_PAIRS, COOL_S, CHAT_MAX = 300, 20, 6
SEC = {}
COOL = {}
CHATRATE = {}
_TR = str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "ۀ": "ه", "ة": "ه", "أ": "ا", "إ": "ا", "ٱ": "ا", "ؤ": "و",
                     "\u200c": " ", "\u0640": ""})
_DIA = re.compile("[\u064b-\u065f\u0670\u06d6-\u06ed]")
_PUN = re.compile(r"[^\w\s]", re.U)

def norm(t):
    o = t
    t = _PUN.sub(" ", _DIA.sub("", t.translate(C.FA_DIGITS).translate(_TR)).lower())
    return " ".join(t.split()) or " ".join(o.split()).lower()

def load(uid):
    q = {}
    for n, a in store.q("SELECT q,a FROM qa WHERE uid=?", uid).fetchall():
        q[n] = a
    st = {"on": store.kget(uid, "sec_on", True), "pv": store.kget(uid, "sec_pv", True),
          "gp": store.kget(uid, "sec_gp", True), "q": q, "ans": {norm(a) for a in q.values()}}
    SEC[uid] = st
    return st

async def on_incoming(c, m):
    uid = c.uid
    st = SEC.get(uid) or load(uid)
    if not st["on"] or not st["q"] or not m.text or len(m.text) > 300:
        return
    u = m.from_user
    if not u or u.is_self or u.is_bot or m.via_bot or m.outgoing:
        return
    ty = m.chat.type
    if ty == ChatType.PRIVATE:
        if not st["pv"]:
            return
    elif ty in (ChatType.GROUP, ChatType.SUPERGROUP):
        if not st["gp"]:
            return
    else:
        return
    n = norm(m.text)
    ans = st["q"].get(n)
    if ans is None or n in st["ans"]:
        return
    now = time.monotonic()
    key = (m.chat.id, u.id)
    if now - COOL.get(key, 0) < COOL_S:
        return
    rate = [t for t in CHATRATE.get(m.chat.id, []) if now - t < 60]
    if len(rate) >= CHAT_MAX:
        return
    rate.append(now)
    CHATRATE[m.chat.id] = rate
    COOL[key] = now
    if len(COOL) > 3000:
        for k in [k for k, t in COOL.items() if now - t > 60]:
            COOL.pop(k, None)
    if len(CHATRATE) > 3000:
        for k in [k for k, v in CHATRATE.items() if not v or now - v[-1] > 60]:
            CHATRATE.pop(k, None)
    C.CUR.set(uid)
    kw = {"parse_mode": ParseMode.DISABLED}
    if ty != ChatType.PRIVATE:
        kw["reply_to_message_id"] = m.id
    if getattr(m, "message_thread_id", None):
        kw["message_thread_id"] = m.message_thread_id
    try:
        await util.call(c.send_message, m.chat.id, ans, **kw)
    except Exception as e:
        C.log.warning("secretary send: %s", e)

USAGE = ("🤖 <code>.منشی افزودن سلام:سلام عزیز، چطور کمکت کنم؟</code>\n"
         "<code>.منشی حذف سلام</code> | <code>.منشی لیست</code> | <code>.منشی پاکسازی</code>\n"
         "<code>.منشی روشن</code> | <code>.منشی خاموش</code>\n"
         "<code>.منشی پیوی روشن</code> | <code>.منشی پیوی خاموش</code>\n"
         "<code>.منشی گروه روشن</code> | <code>.منشی گروه خاموش</code>")

async def cmd_secretary(m, a):
    uid = C.CUR.get()
    st = SEC.get(uid) or load(uid)
    w = a.split(None, 1)
    sub, rest = (w[0] if w else ""), (w[1].strip() if len(w) > 1 else "")
    sl, rl = sub.lower(), rest.lower()
    if sl in C.ON or sl in C.OFF:
        st["on"] = sl in C.ON
        store.kset(uid, "sec_on", st["on"])
        return await C.reply(m, f"🤖 منشی: {C.tick(st['on'])}")
    if sub in ("پیوی", "گروه") and rl in (C.ON | C.OFF):
        k, v = ("pv" if sub == "پیوی" else "gp"), rl in C.ON
        st[k] = v
        store.kset(uid, "sec_" + k, v)
        return await C.reply(m, f"🤖 منشی در {sub}: {C.tick(v)}")
    if sub == "افزودن":
        qa = re.split(r"[:：]", rest, maxsplit=1)
        if len(qa) != 2 or not qa[0].strip() or not qa[1].strip():
            return await C.reply(m, "❌ نمونه: <code>.منشی افزودن سلام:سلام عزیز</code>", ttl=20)
        q, ans = qa[0].strip(), qa[1].strip()
        n = norm(q)
        if len(q) > 200 or len(ans) > 3500:
            return await C.reply(m, "❌ سوال یا جواب خیلی طولانی است.", ttl=20)
        if n not in st["q"] and len(st["q"]) >= MAX_PAIRS:
            return await C.reply(m, f"⛔ حداکثر {MAX_PAIRS} جفت مجاز است.", ttl=20)
        store.q("INSERT OR REPLACE INTO qa VALUES(?,?,?,?)", uid, n, q, ans)
        st["q"][n] = ans
        st["ans"] = {norm(x) for x in st["q"].values()}
        return await C.reply(m, f"✅ ثبت شد: «{C.html.escape(q)}»")
    if sub == "حذف" and rest:
        n = norm(rest)
        if n not in st["q"]:
            return await C.reply(m, "ℹ️ چنین سوالی ثبت نشده است.", ttl=20)
        store.q("DELETE FROM qa WHERE uid=? AND q=?", uid, n)
        st["q"].pop(n, None)
        st["ans"] = {norm(x) for x in st["q"].values()}
        return await C.reply(m, "🗑 حذف شد.")
    if sub == "پاکسازی":
        store.q("DELETE FROM qa WHERE uid=?", uid)
        st["q"].clear()
        st["ans"] = set()
        return await C.reply(m, "🧹 همه‌ی جفت‌ها پاک شد.")
    if sub == "لیست":
        rows = store.q("SELECT qo,a FROM qa WHERE uid=? ORDER BY qo LIMIT 40", uid).fetchall()
        head = f"🤖 <b>منشی</b> {C.tick(st['on'])} | پیوی {C.tick(st['pv'])} | گروه {C.tick(st['gp'])}\n\n"
        if not rows:
            return await C.reply(m, head + "ℹ️ جفتی ثبت نشده است.", ttl=30)
        body = "\n".join(f"• {C.html.escape(q[:40])} ← {C.html.escape(a[:50])}" for q, a in rows)
        return await C.reply(m, (head + body)[:3900], ttl=60)
    await C.reply(m, USAGE, ttl=40)

async def on_erase(uid):
    SEC.pop(uid, None)

async def on_stop(uid):
    SEC.pop(uid, None)
