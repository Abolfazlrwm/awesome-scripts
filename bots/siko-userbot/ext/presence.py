import asyncio
import random
import time
import core as C
from pyrogram import raw
from pyrogram.errors import FloodWait
from . import store, util
ONL = {}
ACT = {}
MAX_ACT = 8
ACTIONS = {
    "تایپ": ("SendMessageTypingAction", "در حال تایپ"),
    "ضبط_ویدیو": ("SendMessageRecordVideoAction", "ضبط ویدیو"),
    "ارسال_ویدیو": ("SendMessageUploadVideoAction", "ارسال ویدیو"),
    "ضبط_ویس": ("SendMessageRecordAudioAction", "ضبط ویس"),
    "ارسال_ویس": ("SendMessageUploadAudioAction", "ارسال ویس/آهنگ"),
    "ارسال_عکس": ("SendMessageUploadPhotoAction", "ارسال عکس"),
    "ارسال_فایل": ("SendMessageUploadDocumentAction", "ارسال فایل"),
    "لوکیشن": ("SendMessageGeoLocationAction", "انتخاب لوکیشن"),
    "مخاطب": ("SendMessageChooseContactAction", "انتخاب مخاطب"),
    "بازی": ("SendMessageGamePlayAction", "در حال بازی"),
    "ضبط_مسیج": ("SendMessageRecordRoundAction", "ضبط ویدیو مسیج"),
    "ارسال_مسیج": ("SendMessageUploadRoundAction", "ارسال ویدیو مسیج"),
    "استیکر": ("SendMessageChooseStickerAction", "انتخاب استیکر"),
    "صحبت": ("SpeakingInGroupCallAction", "صحبت در ویس‌چت"),
    "ایمپورت": ("SendMessageHistoryImportAction", "ایمپورت چت"),
}
ALIAS = {"ارسال_آهنگ": "ارسال_ویس", "ویس": "ضبط_ویس", "ویدیو": "ضبط_ویدیو", "عکس": "ارسال_عکس", "فایل": "ارسال_فایل"}

def avail():
    return {k: v for k, v in ACTIONS.items() if hasattr(raw.types, v[0])}

def mk_action(cls):
    c = getattr(raw.types, cls)
    for kw in ({"progress": 0}, {}):
        try:
            return c(**kw)
        except TypeError:
            continue
    return None

async def online_loop(uid):
    C.CUR.set(uid)
    while True:
        cl = C.UC.get(uid)
        try:
            if cl:
                await cl.invoke(raw.functions.account.UpdateStatus(offline=False))
        except FloodWait as e:
            await asyncio.sleep(min(e.value, 600) + 1)
            continue
        except asyncio.CancelledError:
            raise
        except Exception as e:
            C.log.warning("online ping: %s", e)
            await asyncio.sleep(30)
            continue
        await asyncio.sleep(random.uniform(55, 95))

async def _offline(uid):
    cl = C.UC.get(uid)
    if cl:
        try:
            await cl.invoke(raw.functions.account.UpdateStatus(offline=True))
        except Exception:
            pass

def online_start(uid):
    if uid not in ONL or ONL[uid].done():
        ONL[uid] = C.spawn(online_loop(uid))

async def online_stop(uid, offline=True):
    t = ONL.pop(uid, None)
    if t:
        t.cancel()
        await asyncio.gather(t, return_exceptions=True)
    if offline:
        await _offline(uid)

async def cmd_online(m, a):
    uid, w = C.CUR.get(), a.strip().lower()
    on = bool(store.kget(uid, "online", False))
    if w in C.ON:
        store.kset(uid, "online", True)
        online_start(uid)
        return await C.reply(m, "🟢 <b>آنلاین دائمی روشن شد</b>\n\n⚠️ نکته‌ها:\n"
                                "• اگر «آخرین بازدید» را مخفی کرده باشید، دیگران فقط «اخیراً» می‌بینند نه آنلاین.\n"
                                "• تا وقتی یک سشن آنلاین است، نوتیفیکیشن گوشی ممکن است دیرتر برسد یا بی‌صدا شود.", ttl=30)
    if w in C.OFF:
        store.kset(uid, "online", False)
        await online_stop(uid)
        return await C.reply(m, "🔴 آنلاین دائمی خاموش شد (وضعیت آفلاین ثبت شد).")
    await C.reply(m, f"🟢 آنلاین دائمی: {C.tick(on)}\n<code>.آنلاین روشن</code> | <code>.آنلاین خاموش</code>", ttl=20)

async def act_loop(uid, chat_id, cls, until, thread):
    C.CUR.set(uid)
    fails = 0
    try:
        cl = C.UC[uid]
        peer = await cl.resolve_peer(chat_id)
        action = mk_action(cls)
        while time.time() < until:
            try:
                await cl.invoke(raw.functions.messages.SetTyping(peer=peer, action=action, top_msg_id=thread))
                fails = 0
            except FloodWait as e:
                await asyncio.sleep(min(e.value, 120) + 1)
            except asyncio.CancelledError:
                raise
            except Exception as e:
                fails += 1
                if type(e).__name__ in util.REASONS or fails >= 5:
                    break
            await asyncio.sleep(4.2 + random.random() * 0.6)
    except asyncio.CancelledError:
        pass
    finally:
        ACT.pop((uid, chat_id), None)
        try:
            await C.UC[uid].invoke(raw.functions.messages.SetTyping(
                peer=await C.UC[uid].resolve_peer(chat_id), action=raw.types.SendMessageCancelAction(), top_msg_id=thread))
        except BaseException:
            pass

async def act_stop(uid, chat_id=None):
    keys = [k for k in ACT if k[0] == uid and (chat_id is None or k[1] == chat_id)]
    for k in keys:
        t = ACT.get(k)
        if t:
            t[0].cancel()
            await asyncio.gather(t[0], return_exceptions=True)
    return len(keys)

async def cmd_action(m, a):
    uid, w = C.CUR.get(), a.split()
    if await util.toggle(m, a, "act", "🎭 اکشن"):
        return
    if not await util.gate(m, "act", "🎭 اکشن", "اکشن"):
        return
    acts, sub = avail(), (w[0] if w else "")
    if sub == "لیست" or not w:
        L = ["🎭 <b>اکشن‌ها</b>\n"] + [f"<code>.اکشن {k}</code> ← {v[1]}" for k, v in acts.items()]
        L.append("\n<code>.اکشن تایپ 90</code> ← مدت (ثانیه، یا 5m / 1h)\n<code>.اکشن توقف</code> | <code>.اکشن توقف همه</code>\n"
                 "<code>.اکشن مدت 120</code> ← مدت پیش‌فرض | <code>.اکشن وضعیت</code>")
        return await C.reply(m, "\n".join(L), ttl=60)
    if sub == "توقف":
        n = await act_stop(uid, None if w[1:2] == ["همه"] else m.chat.id)
        return await C.reply(m, f"🛑 {n} اکشن متوقف شد." if n else "ℹ️ اکشن فعالی نبود.", ttl=15)
    if sub == "وضعیت":
        rows = [(k[1], v) for k, v in ACT.items() if k[0] == uid]
        if not rows:
            return await C.reply(m, "ℹ️ اکشن فعالی ندارید.", ttl=15)
        return await C.reply(m, "🎭 <b>اکشن‌های فعال</b>\n\n" + "\n".join(
            f"• <code>{c}</code>: {v[1]} — {util.fmt_dur(v[2] - time.time())}" for c, v in rows), ttl=30)
    if sub == "مدت":
        d = util.parse_dur(w[1]) if len(w) > 1 else None
        if not d or not 5 <= d <= 43200:
            return await C.reply(m, "❌ نمونه: <code>.اکشن مدت 120</code> (5 ثانیه تا 12 ساعت)", ttl=20)
        store.kset(uid, "act_dur", d)
        return await C.reply(m, f"⏱ مدت پیش‌فرض اکشن: {util.fmt_dur(d)}")
    name = ALIAS.get(sub, sub)
    if name not in acts:
        return await C.reply(m, "❌ اکشن نامعتبر است. <code>.اکشن لیست</code>", ttl=20)
    d = util.parse_dur(w[1]) if len(w) > 1 else store.kget(uid, "act_dur", 60)
    if not d or not 5 <= d <= 43200:
        return await C.reply(m, "❌ مدت نامعتبر است (5 ثانیه تا 12 ساعت).", ttl=20)
    await act_stop(uid, m.chat.id)
    if sum(1 for k in ACT if k[0] == uid) >= MAX_ACT:
        return await C.reply(m, f"⛔ حداکثر {MAX_ACT} اکشن هم‌زمان مجاز است.", ttl=20)
    until = time.time() + d
    t = C.spawn(act_loop(uid, m.chat.id, acts[name][0], until, getattr(m, "message_thread_id", None)))
    ACT[(uid, m.chat.id)] = (t, acts[name][1], until)
    await C.reply(m, f"🎭 <b>{acts[name][1]}</b> برای {util.fmt_dur(d)} فعال شد.")

async def on_ready(uid):
    if store.kget(uid, "online", False):
        online_start(uid)

async def on_stop(uid):
    await act_stop(uid)
    await online_stop(uid, offline=bool(store.kget(uid, "online", False)))
