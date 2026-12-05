import asyncio
import collections
import html
import logging
import re
import time
import traceback
import core as C
from pyrogram import StopPropagation, filters
from pyrogram.enums import ChatMemberStatus as MS
from pyrogram.enums import ChatType
from pyrogram.errors import FloodWait
from pyrogram.types import InlineKeyboardButton as B
from pyrogram.types import InlineKeyboardMarkup as IKM
from . import xpdb
try:
    from pyrogram.errors import InputUserDeactivated, PeerIdInvalid, UserDeactivated, UserIsBlocked
    DEAD = (InputUserDeactivated, PeerIdInvalid, UserDeactivated, UserIsBlocked)
except ImportError:
    DEAD = ()

TOPICS = {
    "log": ("📛 لاگ و خطاها", "ag_t_log", "همه‌ی خطاهای ربات همراه با توضیح فارسی کامل در این تاپیک ثبت می‌شود."),
    "buy": ("💳 خرید xp🔮", "ag_t_buy", "سفارش‌های خرید و کارت‌به‌کارت، رسیدها و تراکنش‌های در انتظار تأیید اینجا می‌آید."),
    "new": ("🆕 کاربران جدید", "ag_t_new", "اولین /start هر کاربر با اطلاعات کامل و نوع ورود اینجا ثبت می‌شود."),
    "notif": ("🔔 اعلان‌ها", "ag_t_notif", "اقدام‌های کاربران با جزئیات اینجا ثبت می‌شود."),
    "chat": ("💬 گفتگوی ادمین‌ها", "ag_t_chat", "فضای گفتگوی ادمین‌ها با یکدیگر."),
    "bc": ("📣 پیام همگانی", "ag_t_bc", "فقط ادمین اصلی: پیام را بفرستید یا فوروارد کنید؛ بعد از تأیید برای همه‌ی کاربران ارسال می‌شود."),
}
MIN_GAP = 3.2
Q = collections.deque(maxlen=300)
STATE = {"evt": None, "bce": None, "lock": None, "last": 0.0, "dropped": 0, "fails": 0, "err": ""}
GW = {}
SEEN = {}
GW_TTL = 300
EXPLAIN = (
    (r"FloodWait|FLOOD_WAIT", "تلگرام به‌خاطر درخواست‌های زیاد ربات را موقتاً محدود کرده است (FloodWait). ربات خودکار صبر می‌کند و دوباره تلاش می‌کند؛ اگر تکرار شد سرعت عملیات را کم کنید."),
    (r"USER_IS_BLOCKED|UserIsBlocked", "کاربر ربات را بلاک کرده و پیام به او نرسید. نیازی به اقدام نیست."),
    (r"InputUserDeactivated|USER_DEACTIVATED|UserDeactivated", "حساب این کاربر در تلگرام حذف یا غیرفعال شده است."),
    (r"PEER_ID_INVALID|PeerIdInvalid", "ربات این کاربر یا چت را نمی‌شناسد (کاربر هنوز /start نزده یا آیدی نامعتبر است)."),
    (r"CHAT_WRITE_FORBIDDEN|ChatWriteForbidden", "ربات اجازه‌ی نوشتن در این چت را ندارد."),
    (r"CHAT_ADMIN_REQUIRED|ChatAdminRequired", "ربات در این چت ادمین نیست یا دسترسی لازم را ندارد؛ دسترسی‌های ربات را بررسی کنید."),
    (r"CHANNEL_PRIVATE|ChannelPrivate", "ربات به این کانال یا گروه دسترسی ندارد (حذف شده یا ربات اخراج شده است)."),
    (r"MESSAGE_ID_INVALID|MessageIdInvalid", "پیام موردنظر پیدا نشد (احتمالاً حذف شده است)."),
    (r"BUTTON_DATA_INVALID|ButtonDataInvalid", "داده‌ی یکی از دکمه‌ها نامعتبر یا بیش از حد طولانی است."),
    (r"ENTITY_BOUNDS_INVALID|MESSAGE_TOO_LONG|MessageTooLong", "متن پیام بیش از حد طولانی است یا فرمت‌بندی آن نامعتبر است."),
    (r"TOPIC_CLOSED|TOPIC_DELETED|TopicClosed|TopicDeleted|MESSAGE_THREAD", "یکی از تاپیک‌های گروه ادمین بسته یا حذف شده است؛ در گروه دوباره /set بزنید."),
    (r"AUTH_KEY|AuthKey|SESSION_REVOKED|SessionRevoked|SessionExpired", "نشست یک اکانت در تلگرام بسته یا منقضی شده است؛ کاربر باید دوباره وارد شود."),
    (r"PHONE_CODE|PhoneCode", "کد تأیید ورود اشتباه یا منقضی شده است."),
    (r"PASSWORD_HASH_INVALID|PasswordHash", "رمز تأیید دومرحله‌ای اشتباه وارد شد."),
    (r"database is locked|OperationalError|sqlite", "مشکل در پایگاه‌داده‌ی داخلی (قفل یا خطای SQLite). اگر تکرار شد ربات را ریستارت کنید."),
    (r"TimeoutError|ConnectionError|ConnectionReset|OSError|socket|Network", "مشکل اتصال شبکه یا سرور؛ معمولاً موقتی است و خودکار برطرف می‌شود."),
    (r"JSONDecodeError", "یک فایل یا داده‌ی JSON خراب است."),
    (r"PermissionError|No space left", "مشکل دسترسی به فایل یا کمبود فضای دیسک سرور."),
    (r"KeyError|AttributeError|TypeError|ValueError|IndexError|NameError", "خطای برنامه‌نویسی در کد ربات است؛ جزئیات فنی را برای توسعه‌دهنده بفرستید."),
)

def esc(s):
    return html.escape(str(s), quote=False)

def gid():
    try:
        return int(xpdb.get("ag_gid") or 0)
    except ValueError:
        return 0

def tid(kind):
    try:
        return int(xpdb.get(TOPICS[kind][1]) or 0)
    except ValueError:
        return 0

def ready():
    return xpdb.get("ag_on") == "1" and bool(gid())

def enabled(kind):
    if not ready() or not tid(kind):
        return False
    return xpdb.get("ag_e_" + kind) != "0" if kind in ("log", "new", "notif") else True

def is_fwd(m):
    return any(getattr(m, a, None) for a in ("forward_origin", "forward_date", "forward_from", "forward_from_chat", "forward_sender_name"))

def thread_of(m):
    return getattr(m, "message_thread_id", None) or getattr(m, "reply_to_top_message_id", None) or 0

def who(uid):
    u = xpdb.user_get(uid) or {}
    name = esc((u.get("name") or str(uid))[:40])
    un = f" | @{esc(u['un'])}" if u.get("un") else ""
    return f'👤 <a href="tg://user?id={uid}">{name}</a>{un} | <code>{uid}</code>'

async def _try(fn, *a, **kw):
    for _ in range(2):
        try:
            return await fn(*a, **kw), ""
        except FloodWait as e:
            await asyncio.sleep(min(e.value, 60) + 1)
        except Exception as e:
            STATE["fails"] += 1
            STATE["err"] = f"{type(e).__name__}: {e}"[:200]
            return None, STATE["err"]
    return None, "FloodWait"

async def paced(fn, *a, **kw):
    if STATE["lock"] is None:
        STATE["lock"] = asyncio.Lock()
    async with STATE["lock"]:
        wait = MIN_GAP - (time.monotonic() - STATE["last"])
        if wait > 0:
            await asyncio.sleep(wait)
        try:
            return (await _try(fn, *a, **kw))[0]
        finally:
            STATE["last"] = time.monotonic()

async def send(kind, text, **kw):
    g, t = gid(), tid(kind)
    if not g or not t:
        return None
    return await paced(C.bot.send_message, g, text[:4000], message_thread_id=t, parse_mode=C.ParseMode.HTML, **C.lp_kw(False), **kw)

async def send_photo(kind, photo, caption, **kw):
    g, t = gid(), tid(kind)
    if not g or not t:
        return None
    return await paced(C.bot.send_photo, g, photo, caption=caption[:1020], message_thread_id=t, parse_mode=C.ParseMode.HTML, **kw)

def enqueue(kind, text):
    if len(Q) == Q.maxlen:
        STATE["dropped"] += 1
    Q.append((kind, text))
    if STATE["evt"] is not None:
        STATE["evt"].set()

def notify(kind, text):
    if enabled(kind):
        enqueue(kind, text)

def act(uid, title, detail=""):
    if not enabled("notif"):
        return
    notify("notif", f"<b>{title}</b>\n{who(uid)}" + (f"\n{detail}" if detail else "") + f"\n🕒 {xpdb.teh()}")

def click(q, uid):
    if xpdb.get("ag_e_click") == "1" and enabled("notif"):
        enqueue("notif", f"🖱 <b>کلیک</b>\n{who(uid)}\n<code>{esc((q.data or '')[:60])}</code>\n🕒 {xpdb.teh()}")

async def worker():
    while True:
        if not Q:
            STATE["evt"].clear()
            await STATE["evt"].wait()
            continue
        kind, text = Q.popleft()
        if enabled(kind):
            if STATE["dropped"]:
                text += f"\n\n⚠️ {STATE['dropped']} اعلان قدیمی‌تر به‌دلیل ازدحام حذف شد."
                STATE["dropped"] = 0
            await send(kind, text)

def explain(rec):
    exc = rec.exc_info[1] if rec.exc_info else None
    blob = f"{type(exc).__name__ if exc else ''} {rec.getMessage()} {exc or ''}"
    for pat, fa in EXPLAIN:
        if re.search(pat, blob, re.I):
            return fa
    return "خطای پیش‌بینی‌نشده؛ جزئیات فنی زیر را بررسی کنید. اگر تکرار شد، متن این پیام را برای توسعه‌دهنده بفرستید."

class TopicLog(logging.Handler):
    def emit(self, rec):
        if rec.levelno < logging.WARNING or rec.name.startswith("sikoself.ag"):
            return
        try:
            C.LOOP.call_soon_threadsafe(self.handle_rec, rec)
        except Exception:
            pass

    def handle_rec(self, rec):
        try:
            if not enabled("log"):
                return
            msg = rec.getMessage()
            key = (rec.name, msg[:120])
            now = time.monotonic()
            hit = SEEN.get(key)
            if hit and now - hit[0] < 120:
                hit[1] += 1
                return
            if len(SEEN) > 200:
                SEEN.clear()
            rep = hit[1] if hit else 0
            SEEN[key] = [now, 0]
            tb = ""
            if rec.exc_info and rec.exc_info[0]:
                lines = "".join(traceback.format_exception(*rec.exc_info)).strip().splitlines()[-8:]
                tb = "\n<pre>" + esc("\n".join(lines))[-1200:] + "</pre>"
            lvl = "🚨 <b>خطا</b>" if rec.levelno >= logging.ERROR else "⚠️ <b>هشدار</b>"
            text = (f"{lvl}\n📍 <code>{esc(rec.name)}:{esc(rec.funcName)}</code> (خط {rec.lineno})\n"
                    f"📝 <b>توضیح:</b> {explain(rec)}\n🔎 <b>جزئیات فنی:</b> <code>{esc(msg[:500])}</code>{tb}"
                    + (f"\n🔁 این خطا قبلاً {rep} بار دیگر هم رخ داده بود." if rep else "") + f"\n🕒 {xpdb.teh()}")
            enqueue("log", text)
        except Exception:
            pass

async def welcome(chat_id, kind, thread):
    title, _, desc = TOPICS[kind]
    return await _try(C.bot.send_message, chat_id, f"<b>{title}</b>\n\n{desc}", message_thread_id=thread, parse_mode=C.ParseMode.HTML)

async def ensure_topics(chat_id):
    out = []
    for kind, (title, key, _) in TOPICS.items():
        t = int(xpdb.get(key) or 0)
        if t:
            r, err = await welcome(chat_id, kind, t)
            if r is not None:
                out.append(f"✅ {title}")
                continue
        topic, err = await _try(C.bot.create_forum_topic, chat_id, title)
        if topic is None:
            out.append(f"❌ {title} — {esc(err)[:80]}")
            continue
        xpdb.put(key, topic.id)
        await welcome(chat_id, kind, topic.id)
        out.append(f"🆕 {title}")
    return out

async def cmd_set(c, m):
    aid = C.CUR.get()
    if not C.is_admin(aid) or not m.chat or m.chat.type != ChatType.SUPERGROUP:
        if C.is_admin(aid):
            await C.rpc(m.reply_text, "❌ این دستور فقط در سوپرگروه (با تاپیک‌ها) کار می‌کند.")
        raise StopPropagation
    if gid() and gid() != m.chat.id and aid != C.ADMIN_ID:
        await C.rpc(m.reply_text, "⛔ گروه ادمین قبلاً تنظیم شده؛ فقط ادمین اصلی می‌تواند آن را تغییر دهد.")
        raise StopPropagation
    if getattr(m.chat, "is_forum", None) is False:
        await C.rpc(m.reply_text, "❌ ابتدا در تنظیمات گروه، گزینه‌ی «تاپیک‌ها (Topics)» را روشن کنید و دوباره /set بزنید.")
        raise StopPropagation
    me, err = await _try(C.bot.get_chat_member, m.chat.id, "me")
    if me is None or me.status not in (MS.ADMINISTRATOR, MS.OWNER):
        await C.rpc(m.reply_text, "❌ ربات باید در این گروه ادمین باشد و دسترسی «مدیریت تاپیک‌ها» و «ارسال پیام» داشته باشد.")
        raise StopPropagation
    if gid() != m.chat.id:
        for _, key, _d in TOPICS.values():
            xpdb.put(key, 0)
    xpdb.put("ag_gid", m.chat.id)
    xpdb.put("ag_on", "1")
    res = await ensure_topics(m.chat.id)
    ok = all(not r.startswith("❌") for r in res)
    await C.rpc(m.reply_text, ("✅ گروه ادمین فعال شد.\n\n" if ok else "⚠️ گروه ذخیره شد ولی بعضی تاپیک‌ها ساخته نشد.\n\n") + "\n".join(res),
                parse_mode=C.ParseMode.HTML)
    act(aid, "🛠 گروه ادمین تنظیم شد", f"🆔 <code>{m.chat.id}</code>")
    raise StopPropagation

async def new_user(u, uid, inviter):
    if not enabled("new"):
        return
    chat, _ = await _try(C.bot.get_chat, uid)
    bio = esc(getattr(chat, "bio", "") or "—")[:200]
    if inviter:
        iu = xpdb.user_get(inviter) or {}
        inv_stats = xpdb.referral_stats(inviter)
        how = (f"🔗 <b>ورود با دعوت</b>\n🙋 دعوت‌کننده: {who(inviter)}\n📊 دعوت‌های قبلی او: {inv_stats[0]} نفر "
               f"(موفق: {inv_stats[1]})" if iu else "🔗 <b>ورود با لینک دعوت</b>")
    else:
        how = "🚪 <b>ورود عادی</b> (بدون دعوت‌کننده)"
    name = esc(" ".join(x for x in (u.first_name, u.last_name) if x) or "—")
    text = (f"🆕 <b>کاربر جدید</b>\n\n👤 نام: {name}\n🔖 یوزرنیم: " + (f"@{esc(u.username)}" if u.username else "—") +
            f"\n🆔 آیدی: <code>{uid}</code>\n🌐 زبان: {esc(getattr(u, 'language_code', None) or '—')}\n"
            f"💎 پریمیوم: {'✅' if getattr(u, 'is_premium', False) else '❌'}\n📝 بیو: {bio}\n\n{how}\n\n"
            f"👥 تعداد کل کاربران: {xpdb.user_count()}\n🕒 {xpdb.teh()}")
    photo = None
    if chat is not None and getattr(chat, "photo", None):
        photo, _ = await _try(C.bot.download_media, chat.photo.big_file_id, in_memory=True)
    if photo is not None:
        await send_photo("new", photo, "🖼 پروفایل کاربر جدید")
    await send("new", text, reply_markup=IKM([[B("👤 مدیریت کاربر", callback_data=f"ag:um:{uid}")]]))

def rate_of(o):
    try:
        a, b = (o.get("rate") or "").split(":")
        return f"{xpdb.fmt(int(a))} xp🔮 = {xpdb.rials(int(b))}"
    except ValueError:
        return xpdb.rate_text()

def order_caption(o, status):
    u = xpdb.user_get(o["uid"]) or {}
    return (f"💳 <b>سفارش خرید xp🔮</b>\n\n🔖 کد پیگیری: <code>{o['code']}</code>\n{who(o['uid'])}\n"
            f"📞 شماره: {esc(u.get('phone') or '—')}\n🔮 مقدار: <b>{xpdb.xp(o['xp'])}</b>\n💰 مبلغ: <b>{xpdb.rials(o['rials'])}</b>\n"
            f"📊 نرخ: {esc(rate_of(o))}\n💼 موجودی فعلی: {xpdb.xp(xpdb.balance(o['uid']))}\n"
            f"🕒 {xpdb.teh()}\n\n{status}")

def order_kb(code, uid, decided=False):
    rows = [] if decided else [[B("✅ تأیید", callback_data=f"xp:ok:{code}"), B("❌ رد", callback_data=f"xp:no:{code}")]]
    rows.append([B("👤 مدیریت کاربر", callback_data=f"ag:um:{uid}")])
    return IKM(rows)

async def post_order(o, fid):
    cap = order_caption(o, "⏳ در انتظار بررسی")
    kb = order_kb(o["code"], o["uid"])
    if enabled("buy"):
        msg = await send_photo("buy", fid, cap, reply_markup=kb)
        if msg is not None:
            return gid(), msg.id
    for a in sorted(C.ADMINS):
        await _try(C.bot.send_photo, a, fid, caption=cap[:1020], parse_mode=C.ParseMode.HTML, reply_markup=kb)
    return None, None

async def mark_order(o, status):
    cap = order_caption(o, status)
    g, mid = gid(), o.get("gm")
    if g and mid:
        await _try(C.bot.edit_message_caption, g, mid, cap[:1020], parse_mode=C.ParseMode.HTML, reply_markup=order_kb(o["code"], o["uid"], True))

def user_panel(uid):
    u = xpdb.user_get(uid) or {}
    used, secs = xpdb.usage_total(uid)
    inv = xpdb.referral_stats(uid)
    state = "فعال ✅" if uid in C.READY else "متوقف ⏸"
    text = (f"👤 <b>مدیریت کاربر</b>\n\n{who(uid)}\n🔮 موجودی: <b>{xpdb.xp(xpdb.balance(uid))}</b>\n"
            f"⏱ مصرف کل: {xpdb.xp(used)} ({secs // 3600} ساعت)\n🔌 یوزربات: {state}\n🚫 مسدود: {C.tick(C.banned(uid))}\n"
            f"📞 شماره: {esc(u.get('phone') or '—')}\n👥 دعوت‌ها: {inv[0]} (موفق: {inv[1]})\n"
            f"📅 اولین استارت: {xpdb.teh(u['t0']) if u.get('t0') else '—'}")
    ban = B("✅ رفع مسدودی" if C.banned(uid) else "🚫 مسدود", callback_data=f"ag:ua:ban:{uid}")
    rows = [[B("➕ افزودن xp", callback_data=f"ag:ua:add:{uid}"), B("➖ کسر xp", callback_data=f"ag:ua:sub:{uid}")],
            [B("📜 تراکنش‌ها", callback_data=f"ag:ua:hist:{uid}"), B("✉️ پیام به کاربر", callback_data=f"ag:ua:msg:{uid}")],
            [B("⏹ توقف سشن", callback_data=f"ag:ua:stop:{uid}"), ban],
            [B("🔄 تازه‌سازی", callback_data=f"ag:ur:{uid}")]]
    return text, IKM(rows)

def admin_here(q):
    uid = C.CUR.get()
    if not C.is_admin(uid):
        return False
    chat = q.message.chat if q.message else None
    return bool(chat and (chat.id == gid() or chat.type == ChatType.PRIVATE))

async def on_ag(c, q):
    if not (q.data or "").startswith("ag:"):
        return
    try:
        aid = C.CUR.get()
        p = q.data.split(":")
        op = p[1] if len(p) > 1 else ""
        if not admin_here(q):
            return await C.rpc(q.answer, "⛔", show_alert=True)
        if op in ("um", "ur") and len(p) > 2 and p[2].isdigit():
            text, kb = user_panel(int(p[2]))
            if op == "um":
                await C.rpc(q.message.reply_text, text, reply_markup=kb, parse_mode=C.ParseMode.HTML)
            else:
                await C.rpc(q.message.edit_text, text, reply_markup=kb, parse_mode=C.ParseMode.HTML)
            return await C.rpc(q.answer)
        if op == "ua" and len(p) > 3 and p[3].isdigit():
            await user_action(q, aid, p[2], int(p[3]))
            return
        if op in ("bcy", "bcn", "bcs"):
            await bc_cb(q, aid, op, p[2] if len(p) > 2 else "")
            return
        await C.rpc(q.answer)
    except StopPropagation:
        raise
    except Exception:
        C.log.exception("agroup cb")
        await C.rpc(q.answer, "خطا")
    raise StopPropagation

async def user_action(q, aid, act_name, uid):
    chat = q.message.chat
    if act_name in ("add", "sub", "msg"):
        GW[aid] = {"mode": "adj" if act_name != "msg" else "msg", "uid": uid, "sign": 1 if act_name == "add" else -1,
                   "chat": chat.id, "t": time.monotonic()}
        prompt = {"add": "➕ مقدار xp🔮 برای افزودن را بفرستید (مثال: <code>5</code> یا <code>2.5</code>):",
                  "sub": "➖ مقدار xp🔮 برای کسر را بفرستید:", "msg": "✉️ متن پیام برای کاربر را بفرستید:"}[act_name]
        await C.rpc(q.message.reply_text, prompt, parse_mode=C.ParseMode.HTML)
        return await C.rpc(q.answer)
    if act_name == "hist":
        rows = xpdb.history(uid, 10)
        body = "\n".join(f"{'➕' if d > 0 else '➖'} {xpdb.fmt(abs(d))} | {esc(k)} | مانده {xpdb.fmt(b)} | {xpdb.teh(t)[:16]}"
                         for d, k, b, t, n in rows) or "—"
        await C.rpc(q.message.reply_text, f"📜 <b>تراکنش‌های {uid}</b>\n\n{body}", parse_mode=C.ParseMode.HTML)
        return await C.rpc(q.answer)
    if act_name == "stop":
        await C.scoped(uid, C.stop_session, uid)
        act(aid, "⏹ سشن توسط ادمین متوقف شد", f"هدف: <code>{uid}</code>")
        note = "⏹ متوقف شد"
    elif act_name == "ban":
        note, _ = await C.admin_do("unban" if C.banned(uid) else "ban", str(uid))
        act(aid, "🚫 تغییر وضعیت مسدودی", f"هدف: <code>{uid}</code> — {note}")
    else:
        return await C.rpc(q.answer)
    text, kb = user_panel(uid)
    await C.rpc(q.message.edit_text, text, reply_markup=kb, parse_mode=C.ParseMode.HTML)
    await C.rpc(q.answer, note)

async def on_group_msg(c, m):
    g = gid()
    if not g or not m.chat or m.chat.id != g or not m.from_user:
        return
    aid = C.CUR.get()
    if not C.is_admin(aid):
        return
    text = m.text or ""
    st = GW.get(aid)
    if st and time.monotonic() - st["t"] > GW_TTL:
        GW.pop(aid, None)
        st = None
    if st and st["chat"] == g and text and not text.startswith("/"):
        GW.pop(aid, None)
        await group_input(m, aid, st, text)
        raise StopPropagation
    if thread_of(m) == tid("bc") and tid("bc") and aid == C.ADMIN_ID and not text.startswith("/") and not getattr(m, "service", None):
        await bc_ask(m)
        raise StopPropagation

async def group_input(m, aid, st, text):
    uid = st["uid"]
    if st["mode"] == "msg":
        r, err = await _try(C.bot.send_message, uid, "📩 <b>پیام از طرف پشتیبانی:</b>\n\n" + esc(text), parse_mode=C.ParseMode.HTML)
        act(aid, "✉️ پیام ادمین به کاربر", f"هدف: <code>{uid}</code>")
        return await C.rpc(m.reply_text, "✅ پیام ارسال شد." if r is not None else f"❌ ارسال نشد: {esc(err)[:100]}", parse_mode=C.ParseMode.HTML)
    units = xpdb.parse_units(text)
    if units is None:
        return await C.rpc(m.reply_text, "❌ مقدار نامعتبر؛ دوباره از دکمه شروع کنید.")
    new = xpdb.apply(uid, units * st["sign"], "admin", note=f"ادمین {aid}")
    if new is None:
        return await C.rpc(m.reply_text, "❌ موجودی کاربر برای این کسر کافی نیست.")
    verb = "افزوده" if st["sign"] > 0 else "کسر"
    act(aid, "🔮 تغییر دستی موجودی", f"هدف: <code>{uid}</code> — {verb} {xpdb.xp(units)} — موجودی جدید {xpdb.xp(new)}")
    await C.rpc(C.bot.send_message, uid, f"💼 موجودی xp🔮 شما توسط پشتیبانی {verb} شد: {xpdb.xp(units)}\n🔮 موجودی فعلی: {xpdb.xp(new)}")
    await C.rpc(m.reply_text, f"✅ انجام شد. موجودی جدید: {xpdb.xp(new)}")

async def bc_ask(m):
    if getattr(m, "media_group_id", None):
        return await C.rpc(m.reply_text, "ℹ️ آلبوم پشتیبانی نمی‌شود؛ هر پیام را جداگانه بفرستید.")
    fwd = is_fwd(m)
    n = xpdb.con().execute("SELECT COUNT(*) FROM bu WHERE dead=0").fetchone()[0]
    kb = IKM([[B("✅ تأیید و ارسال", callback_data=f"ag:bcy:{m.id}"), B("❌ لغو", callback_data=f"ag:bcn:{m.id}")]])
    await C.rpc(m.reply_text, f"📣 <b>تأیید ارسال همگانی</b>\n\n👥 گیرندگان: <b>{n}</b> کاربر (همه‌ی کسانی که /start زده‌اند)\n"
                f"📨 روش: {'فوروارد' if fwd else 'ارسال (کپی)'}\n\nبعد از تأیید، ارسال با صف اختصاصی و سرعت امن انجام می‌شود.",
                reply_markup=kb, parse_mode=C.ParseMode.HTML)

async def bc_cb(q, aid, op, arg):
    if aid != C.ADMIN_ID:
        return await C.rpc(q.answer, "⛔ فقط ادمین اصلی", show_alert=True)
    if q.message.chat.id != gid():
        return await C.rpc(q.answer, "⛔", show_alert=True)
    if op == "bcn":
        await C.rpc(q.message.edit_text, "❌ ارسال همگانی لغو شد.")
        return await C.rpc(q.answer)
    if op == "bcs":
        if arg.isdigit():
            xpdb.bc_finish(int(arg), "stop")
        await C.rpc(q.answer, "⏹ متوقف شد")
        return
    if not arg.isdigit():
        return await C.rpc(q.answer)
    src, err = await _try(C.bot.get_messages, gid(), int(arg))
    if src is None or getattr(src, "empty", False):
        await C.rpc(q.message.edit_text, "❌ پیام اصلی پیدا نشد.")
        return await C.rpc(q.answer)
    fwd = is_fwd(src)
    jid = xpdb.bc_create(gid(), int(arg), "fwd" if fwd else "copy", aid)
    if jid is None:
        return await C.rpc(q.answer, "⏳ یک ارسال همگانی دیگر در جریان است.", show_alert=True)
    xpdb.bc_status_msg(jid, q.message.chat.id, q.message.id)
    await bc_status(jid)
    act(aid, "📣 ارسال همگانی شروع شد", f"شناسه کار: {jid}")
    if STATE["bce"] is not None:
        STATE["bce"].set()
    await C.rpc(q.answer, "🚀 شروع شد")

async def bc_status(jid, final=False):
    j = xpdb.bc_get(jid)
    if not j or not j["st_chat"]:
        return
    done = j["sent"] + j["fail"]
    pct = int(done * 100 / j["total"]) if j["total"] else 100
    head = {"run": "🚀 در حال ارسال", "done": "✅ ارسال همگانی تمام شد", "stop": "⏹ ارسال متوقف شد"}.get(j["st"], j["st"])
    text = (f"📣 <b>{head}</b>\n\n👥 کل: {j['total']}\n✅ موفق: {j['sent']}\n❌ ناموفق/بلاک: {j['fail']}\n📊 پیشرفت: {pct}%")
    kb = IKM([[B("⏹ توقف", callback_data=f"ag:bcs:{jid}")]]) if j["st"] == "run" else None
    await _try(C.bot.edit_message_text, j["st_chat"], j["st_msg"], text, parse_mode=C.ParseMode.HTML, reply_markup=kb)

async def bc_send(j, uid):
    for _ in range(3):
        try:
            if j["mode"] == "fwd":
                await C.bot.forward_messages(uid, j["src_chat"], j["src_msg"])
            else:
                await C.bot.copy_message(uid, j["src_chat"], j["src_msg"])
            return True
        except FloodWait as e:
            await asyncio.sleep(min(e.value, 120) + 1)
        except DEAD:
            xpdb.mark_dead(uid)
            return False
        except Exception:
            return False
    return False

async def bc_run(jid):
    last = 0.0
    while True:
        j = xpdb.bc_get(jid)
        if not j or j["st"] != "run":
            break
        ids = xpdb.bc_batch(jid, 20)
        if not ids:
            xpdb.bc_finish(jid)
            break
        for uid in ids:
            ok = await bc_send(j, uid)
            xpdb.bc_progress(jid, uid, 1 if ok else 0, 0 if ok else 1)
            await asyncio.sleep(0.06)
        if time.monotonic() - last > 5:
            last = time.monotonic()
            await bc_status(jid)
    await bc_status(jid, True)
    j = xpdb.bc_get(jid)
    if j:
        notify("notif", f"📣 <b>ارسال همگانی پایان یافت</b>\n✅ {j['sent']} | ❌ {j['fail']} | کل {j['total']}\n🕒 {xpdb.teh()}")

async def bc_worker():
    while True:
        jid = xpdb.bc_active()
        if jid:
            try:
                await bc_run(jid)
            except asyncio.CancelledError:
                raise
            except Exception:
                C.log.exception("broadcast job")
                xpdb.bc_finish(jid, "stop")
            continue
        STATE["bce"].clear()
        try:
            await asyncio.wait_for(STATE["bce"].wait(), 30)
        except asyncio.TimeoutError:
            pass

async def startup():
    STATE["evt"], STATE["bce"] = asyncio.Event(), asyncio.Event()
    C.spawn(worker())
    C.spawn(bc_worker())

def wrap_core(name, title, detail=None):
    fn = getattr(C, name)

    async def inner(*a, **kw):
        r = await fn(*a, **kw)
        uid = C.CUR.get()
        act(uid, title, detail(uid) if detail else "")
        return r
    inner.__name__ = fn.__name__
    setattr(C, name, inner)

def login_phone(uid):
    from . import phone
    return "📞 " + phone.mask((C.LSD.get(uid) or {}).get("phone") or "")

async def on_ready(uid):
    act(uid, "✅ یوزربات فعال شد")

async def on_stop(uid):
    act(uid, "⏹ یوزربات متوقف شد")

def rows_ag():
    return [[B(f"👥 گروه ادمین {C.tick(ready())}", callback_data="a:ag")]]

def v_ag(rest, p):
    g = gid()
    lines = "\n".join(f"{'✅' if tid(k) else '⚪'} {v[0]}" for k, v in TOPICS.items())
    txt = (f"👥 <b>گروه ادمین</b> — {C.tick(ready())}\n\n🆔 گروه: " + (f"<code>{g}</code>" if g else "تنظیم نشده") +
           f"\n\n{lines}\n\n📥 صف ارسال: {len(Q)} | ⚠️ خطاهای ارسال: {STATE['fails']}\n\n"
           "راه‌اندازی: ربات را در یک سوپرگروه با تاپیک‌های روشن اضافه و ادمین کنید (با دسترسی مدیریت تاپیک‌ها)، سپس در گروه <code>/set</code> بفرستید.\n"
           "هر تاپیک را می‌توانید جداگانه روشن/خاموش کنید.")
    t = lambda k, label: B(f"{label} {C.tick(xpdb.get('ag_e_' + k) != '0')}", callback_data=f"a:agt:{k}")
    rows = [[B("🔴 خاموش کردن کل" if xpdb.get("ag_on") == "1" else "🟢 روشن کردن کل", callback_data="a:agt:on")],
            [t("log", "📛 لاگ"), t("new", "🆕 کاربران")],
            [B(f"🔔 اعلان‌ها {C.tick(xpdb.get('ag_e_notif') != '0')}", callback_data="a:agt:notif"),
             B(f"🖱 ثبت همه‌ی کلیک‌ها {C.tick(xpdb.get('ag_e_click') == '1')}", callback_data="a:agt:click")],
            [B("🧪 تست ارسال", callback_data="a:agtest")], [C.BK("a:menu")]]
    return txt, C.KB(rows)

async def cb_agt(q, rest):
    if rest == "on":
        xpdb.put("ag_on", "0" if xpdb.get("ag_on") == "1" else "1")
    elif rest in ("log", "new", "notif"):
        xpdb.put("ag_e_" + rest, "0" if xpdb.get("ag_e_" + rest) != "0" else "1")
    elif rest == "click":
        xpdb.put("ag_e_click", "0" if xpdb.get("ag_e_click") == "1" else "1")
    return "ag", ""

async def cb_agtest(q, rest):
    if not ready():
        return "ag", "⚠️ گروه هنوز تنظیم نشده"
    for kind in ("log", "new", "notif", "buy", "chat"):
        if tid(kind):
            enqueue(kind, f"🧪 پیام آزمایشی ({TOPICS[kind][0]}) — {xpdb.teh()}")
    return "ag", "🧪 در صف ارسال قرار گرفت"

def install():
    C.reg_btn(("a:agt:on", "روشن/خاموش گروه ادمین"), ("a:agt:log", "اعلان لاگ و خطاها"), ("a:agt:new", "اعلان کاربران جدید"),
              ("a:agt:notif", "اعلان اقدام‌ها"), ("a:agt:click", "ثبت همه‌ی کلیک‌ها"), ("a:agtest", "تست ارسال گروه"))
    C.ADMIN_VIEWS["ag"] = v_ag
    C.ADMIN_CBS.update({"agt": cb_agt, "agtest": cb_agtest})
    C.ADMIN_ROWS["menu"].append(rows_ag)
    C.STARTUP.append(startup)
    C.CLICK_HOOKS.append(click)
    C.HOOKS["ready"].append(on_ready)
    C.HOOKS["stop"].append(on_stop)
    wrap_core("submit_phone", "📲 شماره‌ی ورود ارسال شد", login_phone)
    wrap_core("submit_code", "🔢 کد ورود وارد شد")
    wrap_core("submit_password", "🔒 رمز دومرحله‌ای وارد شد")
    wrap_core("erase_session", "🗑 سشن حذف شد / خروج از اکانت")
    logging.getLogger().addHandler(TopicLog(logging.WARNING))
    C.bot.on_message(filters.command("set") & filters.group, group=-40)(cmd_set)
    C.bot.on_message(filters.group & filters.text, group=-30)(on_group_msg)
    C.bot.on_callback_query(filters.regex(r"^ag:"), group=-50)(on_ag)
