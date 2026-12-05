import asyncio
import re
import time
import core as C
from pyrogram import raw
from pyrogram.enums import ChatType
from pyrogram.errors import FloodWait
from . import store

def fmt_dur(s):
    s = int(max(0, round(s)))
    if s < 60:
        return f"{s} ثانیه"
    m, s = divmod(s, 60)
    if m < 60:
        return f"{m} دقیقه" + (f" و {s} ثانیه" if s and m < 5 else "")
    h, m = divmod(m, 60)
    return f"{h} ساعت" + (f" و {m} دقیقه" if m else "")

def parse_dur(t):
    t = (t or "").strip().lower().translate(C.FA_DIGITS)
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(s|m|h|ث|د|س)?", t)
    if not m:
        return None
    v, u = float(m.group(1)), m.group(2) or "s"
    return int(v * {"s": 1, "ث": 1, "m": 60, "د": 60, "h": 3600, "س": 3600}[u])

REASONS = {
    "ChatWriteForbidden": "ارسال پیام در این چت ممنوع است",
    "ChatAdminRequired": "نیاز به دسترسی ادمین",
    "UserBannedInChannel": "در این چت محدود/بن شده‌اید",
    "ChannelBanned": "از این چت بن شده‌اید",
    "UserKicked": "از این چت بن شده‌اید",
    "ChannelPrivate": "چت خصوصی است یا دسترسی ندارید",
    "ChannelInvalid": "چت نامعتبر است",
    "PeerIdInvalid": "چت نامعتبر یا در دسترس نیست",
    "SlowmodeWait": "اسلو مود فعال است",
    "SlowModeWait": "اسلو مود فعال است",
    "ChatSendPlainForbidden": "ارسال متن ممنوع است",
    "ChatSendMediaForbidden": "ارسال مدیا ممنوع است",
    "ChatSendPhotosForbidden": "ارسال عکس ممنوع است",
    "ChatSendVideosForbidden": "ارسال ویدیو ممنوع است",
    "ChatSendStickersForbidden": "ارسال استیکر ممنوع است",
    "ChatSendGifsForbidden": "ارسال گیف ممنوع است",
    "ChatGuestSendForbidden": "ابتدا باید عضو چت شوید",
    "UserNotParticipant": "عضو این چت نیستید",
    "ChatForwardsRestricted": "فوروارد در این چت محدود شده است",
    "UserCreator": "مالک چت هستید",
    "ChatRestricted": "چت محدود شده است",
    "TopicClosed": "تاپیک بسته است",
    "ChatIdInvalid": "چت نامعتبر است",
}
HARD = {"MessageIdInvalid": "پیام پیدا نشد (حذف شده؟)"}

def reason(e):
    n = type(e).__name__
    if n in REASONS:
        return REASONS[n]
    if n in HARD:
        return HARD[n]
    extra = re.sub(r"[<>&]", " ", str(e))[:60] if n in ("RuntimeError", "ValueError") else ""
    return f"خطا: {n}" + (f" ({extra})" if extra else "")

def err_kind(e):
    return "s" if type(e).__name__ in REASONS else "f"

async def call(fn, *a, **kw):
    for i in range(4):
        try:
            return await fn(*a, **kw)
        except FloodWait as e:
            if i == 3:
                raise
            await asyncio.sleep(min(e.value, 1800) + 1)

LINK = re.compile(r"(?i)^(?:https?://)?(?:t|telegram)\.me/(?:c/(\d+)(?:/\d+)*|(\+[\w-]+|joinchat/[\w-]+)|([a-z]\w{3,31}))(?:/\d+)*/?(?:\?.*)?$")

def parse_ref(s):
    s = (s or "").strip()
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"@?[A-Za-z]\w{3,31}", s):
        return s.lstrip("@")
    m = LINK.match(s)
    if m:
        if m.group(1):
            return int("-100" + m.group(1))
        return s if m.group(2) else m.group(3)
    return None

def split_colon(s):
    t = s.replace("：", ":").replace("://", "\x00")
    return [p.replace("\x00", "://").strip() for p in t.split(":")]

def kind_of(ch):
    t = getattr(ch, "type", None)
    if t in (ChatType.GROUP, ChatType.SUPERGROUP):
        return "g"
    if t == ChatType.CHANNEL:
        return "c"
    return None

def _banned(r, flag):
    return bool(r and getattr(r, flag, False) and (not r.until_date or r.until_date > time.time()))

async def post_reason(cl, chat_id, media=True, slow=True):
    try:
        peer = await cl.resolve_peer(chat_id)
        t = type(peer).__name__
        if t == "InputPeerChannel":
            full = await call(cl.invoke, raw.functions.channels.GetFullChannel(
                channel=raw.types.InputChannel(channel_id=peer.channel_id, access_hash=peer.access_hash)))
            cid, sm = peer.channel_id, getattr(full.full_chat, "slowmode_seconds", 0) or 0
        elif t == "InputPeerChat":
            full = await call(cl.invoke, raw.functions.messages.GetFullChat(chat_id=peer.chat_id))
            cid, sm = peer.chat_id, 0
        else:
            return "نوع چت پشتیبانی نمی‌شود"
        ch = next((c for c in full.chats if c.id == cid), None)
    except Exception as e:
        return reason(e) if type(e).__name__ in REASONS else None
    if ch is None:
        return None
    if getattr(ch, "left", False):
        return "عضو چت نیستید"
    if getattr(ch, "deactivated", False):
        return "گروه غیرفعال شده است"
    adm = getattr(ch, "creator", False) or getattr(ch, "admin_rights", None)
    if getattr(ch, "broadcast", False):
        ar = getattr(ch, "admin_rights", None)
        if not (getattr(ch, "creator", False) or (ar and ar.post_messages)):
            return "فقط ادمین‌ها می‌توانند در کانال پست کنند"
        return None
    br, dr = getattr(ch, "banned_rights", None), getattr(ch, "default_banned_rights", None)
    if _banned(br, "send_messages"):
        return "از ارسال پیام محروم شده‌اید"
    if adm:
        return None
    if _banned(dr, "send_messages"):
        return "ارسال پیام برای اعضا بسته است"
    if media and (_banned(br, "send_media") or _banned(dr, "send_media")):
        return "ارسال مدیا ممنوع است"
    if slow and sm:
        return f"اسلو مود فعال است ({sm} ثانیه)"
    return None

def feat_on(uid, feat, default=True):
    return store.kget(uid, "f_" + feat, default)

async def toggle(m, a, feat, label):
    w = a.strip().lower()
    if w in C.ON or w in C.OFF:
        v = w in C.ON
        store.kset(C.CUR.get(), "f_" + feat, v)
        await C.reply(m, f"{label}: {C.tick(v)}")
        return True
    return False

async def gate(m, feat, label, cmd):
    if feat_on(C.CUR.get(), feat):
        return True
    await C.reply(m, f"⛔ {label} خاموش است. با <code>.{cmd} روشن</code> فعالش کنید.", ttl=20)
    return False

def get_range(uid, kind):
    lo, hi = store.kget(uid, "rng_" + kind, [1, 20])
    return lo * 60.0, hi * 60.0

get_reply = C.get_reply
