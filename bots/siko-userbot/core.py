import asyncio
import contextvars
import glob
import html
import inspect
import json
import logging
import os
import re
import secrets
import shutil
import sys
import time
from datetime import datetime, timedelta, timezone
try:
    os.umask(0o077)
except Exception:
    pass

try:
    import uvloop
    LOOP = uvloop.new_event_loop()
except Exception:
    LOOP = asyncio.new_event_loop()
asyncio.set_event_loop(LOOP)
from pyrogram import Client, StopPropagation, filters, idle, raw
from pyrogram.enums import ChatType, MessageEntityType, ParseMode
from pyrogram.errors import (
    FloodWait, MessageNotModified, PasswordHashInvalid, PhoneCodeExpired,
    PhoneCodeInvalid, PhoneNumberInvalid, SessionPasswordNeeded,
)
from pyrogram.handlers import MessageHandler
from pyrogram.types import (
    InlineKeyboardButton, InlineKeyboardMarkup, InlineQueryResultArticle,
    InputTextMessageContent,
)
try:
    from pyrogram.enums import ButtonStyle
except ImportError:
    ButtonStyle = None
try:
    from pyrogram.types import LinkPreviewOptions
except ImportError:
    LinkPreviewOptions = None

_BTN_PARAMS = inspect.signature(InlineKeyboardButton.__init__).parameters
HAS_STYLE = ButtonStyle is not None and "style" in _BTN_PARAMS
HAS_ICON = "icon_custom_emoji_id" in _BTN_PARAMS

def _load_env(path=".env"):
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    except FileNotFoundError:
        pass

_load_env()

def _env_int(name):
    try:
        return int((os.getenv(name) or "0").strip())
    except ValueError:
        return 0

def _env_ids(name):
    out = []
    for t in re.split(r"[\s,;،]+", os.getenv(name) or ""):
        t = t.strip().translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
        if t.isascii() and t.isdigit() and int(t) > 0 and int(t) not in out:
            out.append(int(t))
    return out

BOT_TOKEN = (os.getenv("BOT_TOKEN") or "").strip()
API_ID = _env_int("API_ID")
API_HASH = (os.getenv("API_HASH") or "").strip()
ADMIN_IDS = _env_ids("ADMIN_ID")
ADMIN_ID = ADMIN_IDS[0] if ADMIN_IDS else 0
NAME = "sikoself"
SUPPORT = "@sikotmt"
SUPPORT_URL = "https://t.me/sikotmt"
AUTO_DELETE = 10
DATA_FILE = "sikoself_data.json"
USER_SESSION = "sikoself_user"
BOT_SESSION = "sikoself_bot"
PAGE = 8
EMO_PAGE = 16
logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(NAME)
if not (BOT_TOKEN and API_ID and API_HASH and ADMIN_ID):
    print("❌ BOT_TOKEN ، API_ID ، API_HASH و ADMIN_ID باید تنظیم شوند "
          "(متغیر محیطی یا فایل .env).")
    sys.exit(1)

try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("Asia/Tehran")
except Exception:
    TZ = timezone(timedelta(hours=3, minutes=30))

FONTS = [
    ['𝟎', '𝟏', '𝟐', '𝟑', '𝟒', '𝟓', '𝟔', '𝟕', '𝟖', '𝟗'],
    ['𝟬', '𝟭', '𝟮', '𝟯', '𝟰', '𝟱', '𝟲', '𝟳', '𝟴', '𝟵'],
    ['０', '１', '２', '３', '４', '５', '６', '７', '８', '９'],
    ['𝟢', '𝟣', '𝟤', '𝟥', '𝟦', '𝟧', '𝟨', '𝟩', '𝟪', '𝟫'],
    ['𝟘', '𝟙', '𝟚', '𝟛', '𝟜', '𝟝', '𝟞', '𝟟', '𝟠', '𝟡'],
    ['0҉', '1҉', '2҉', '3҉', '4҉', '5҉', '6҉', '7҉', '8҉', '9҉'],
    ['⓿', '❶', '❷', '❸', '❹', '❺', '❻', '❼', '❽', '❾'],
    ['⓪', '①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨'],
    ['0̷', '1̷', '2̷', '3̷', '4̷', '5̷', '6̷', '7̷', '8̷', '9̷'],
    ['【0】', '【1】', '【2】', '【3】', '【4】', '【5】', '【6】', '【7】', '【8】', '【9】'],
    ['0️⃣', '1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣', '6️⃣', '7️⃣', '8️⃣', '9️⃣'],
    ['𝟶', '𝟷', '𝟸', '𝟹', '𝟺', '𝟻', '𝟼', '𝟽', '𝟾', '𝟿'],
    ['⓪', '⑴', '⑵', '⑶', '⑷', '⑸', '⑹', '⑺', '⑻', '⑼'],
    ['⁰', '¹', '²', '³', '⁴', '⁵', '⁶', '⁷', '⁸', '⁹'],
    ['₀', '₁', '₂', '₃', '₄', '₅', '₆', '₇', '₈', '₉'],
]
UDEF = {
    "clock": {"on": False, "font": 1, "base": ""},
    "fmt": {"bold": False, "code": False, "quote": False, "link": False, "url": "", "lp": True},
    "emoji": {"on": True, "map": {}},
    "react": {"on": True, "users": {}},
    "meta": {},
}
GDEF = {
    "cfg": {"color": "default", "emo_on": False, "emo": {}, "brand": True, "public": False, "cap": 0, "join": [], "admins": [], "demo": False},
    "acl": {"ids": [], "names": [], "un": {}, "ban": []},
    "users": {},
}
CUR = contextvars.ContextVar("cur", default=0)
DEMO = contextvars.ContextVar("demo", default=False)

def fresh():
    return json.loads(json.dumps(UDEF))

def _as_dict(v):
    return v if isinstance(v, dict) else {}

def merge_user(saved):
    u = fresh()
    for k, v in (saved if isinstance(saved, dict) else {}).items():
        if k in u and isinstance(v, dict):
            u[k].update(v)
    c = u["clock"]
    c["on"] = bool(c.get("on"))
    c["font"] = c["font"] if isinstance(c.get("font"), int) and 1 <= c["font"] <= 15 else 1
    c["base"] = c["base"] if isinstance(c.get("base"), str) else ""
    f = u["fmt"]
    for k in ("bold", "code", "quote", "link", "lp"):
        f[k] = bool(f.get(k))
    f["url"] = f["url"] if isinstance(f.get("url"), str) else ""
    e = u["emoji"]
    e["on"] = bool(e.get("on"))
    e["map"] = {k.replace("\ufe0f", ""): str(v) for k, v in _as_dict(e.get("map")).items()
                if k and str(v).isdigit()}
    r = u["react"]
    r["on"] = bool(r.get("on"))
    r["users"] = {str(k): {"e": str(v.get("e") or ""), "n": str(v.get("n") or "")}
                  for k, v in _as_dict(r.get("users")).items() if isinstance(v, dict) and v.get("e")}
    u["meta"] = _as_dict(u.get("meta"))
    return u

def _int_list(v):
    out = []
    for x in (v if isinstance(v, list) else []):
        try:
            out.append(int(x))
        except (TypeError, ValueError):
            continue
    return list(dict.fromkeys(i for i in out if i > 0))

def load_data():
    d = json.loads(json.dumps(GDEF))
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            saved = json.load(f)
        if not isinstance(saved, dict):
            raise ValueError("bad root")
    except FileNotFoundError:
        return d
    except Exception as e:
        log.warning("data load error: %s", e)
        try:
            shutil.copyfile(DATA_FILE, DATA_FILE + ".corrupt")
        except Exception:
            pass
        return d
    for k in ("cfg", "acl"):
        if isinstance(saved.get(k), dict):
            d[k].update(saved[k])
    users = saved.get("users")
    if not isinstance(users, dict):
        users = {}
        if any(k in saved for k in UDEF):
            users = {str(ADMIN_ID): {k: saved[k] for k in UDEF if k in saved}}
            try:
                shutil.copyfile(DATA_FILE, DATA_FILE + ".bak")
            except Exception:
                pass
    d["users"] = {str(k): merge_user(v) for k, v in users.items()}
    a = d["acl"]
    a["ids"] = _int_list(a.get("ids"))
    a["ban"] = _int_list(a.get("ban"))
    a["names"] = list(dict.fromkeys(str(x).lower() for x in (a["names"] if isinstance(a.get("names"), list) else [])))
    a["un"] = {str(k): str(v) for k, v in _as_dict(a.get("un")).items()}
    c = d["cfg"]
    c["emo"] = {str(k): str(v) for k, v in _as_dict(c.get("emo")).items() if str(v).isdigit()}
    c["public"] = bool(c.get("public"))
    c["brand"] = bool(c.get("brand", True))
    c["emo_on"] = bool(c.get("emo_on"))
    c["color"] = c["color"] if isinstance(c.get("color"), str) else "default"
    c["cap"] = int(c["cap"]) if str(c.get("cap", 0)).isdigit() else 0
    c["admins"] = [i for i in _int_list(c.get("admins")) if i not in ADMIN_IDS]
    c["demo"] = bool(c.get("demo"))
    c["join"] = [{"id": int(j["id"]), "t": str(j.get("t") or j["id"]), "u": str(j.get("u") or ""), "l": str(j.get("l") or "")}
                 for j in (c.get("join") if isinstance(c.get("join"), list) else [])
                 if isinstance(j, dict) and str(j.get("id", "")).lstrip("-").isdigit()]
    return d

D = load_data()
ACL_IDS = set()
ACL_BAN = set()

def sync_acl():
    a = D["acl"]
    ACL_IDS.clear()
    ACL_IDS.update(a["ids"])
    ACL_BAN.clear()
    ACL_BAN.update(a["ban"])

sync_acl()
ADMINS = set(ADMIN_IDS)

def sync_admins():
    ADMINS.clear()
    ADMINS.update(ADMIN_IDS)
    ADMINS.update(D["cfg"]["admins"])

sync_admins()

def is_admin(uid):
    return uid in ADMINS

def demo_on():
    return bool(D["cfg"].get("demo"))

def S():
    if DEMO.get():
        return fresh()
    k = str(CUR.get())
    u = D["users"].get(k)
    if u is None:
        u = D["users"][k] = fresh()
    return u

SAVE_DELAY = 1.0
_save_state = {"dirty": False, "handle": None, "lock": None}

def _write_file(payload):
    tmp = DATA_FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, DATA_FILE)
        return True
    except Exception as e:
        log.warning("data save error: %s", e)
        return False

def _dump():
    try:
        return json.dumps(D, ensure_ascii=False)
    except Exception as e:
        log.warning("data serialize error: %s", e)
        return None

async def _flush():
    st = _save_state
    st["handle"] = None
    if st["lock"] is None:
        st["lock"] = asyncio.Lock()
    async with st["lock"]:
        if not st["dirty"]:
            return
        st["dirty"] = False
        payload = _dump()
        if payload is None:
            return
        if not await asyncio.to_thread(_write_file, payload):
            st["dirty"] = True

def _kick():
    asyncio.ensure_future(_flush())

def save_data():
    st = _save_state
    st["dirty"] = True
    if st["handle"] is None:
        st["handle"] = LOOP.call_later(SAVE_DELAY, _kick)

async def flush_data():
    st = _save_state
    if st["handle"] is not None:
        st["handle"].cancel()
        st["handle"] = None
    if st["dirty"]:
        await _flush()

def save_now():
    st = _save_state
    if st["handle"] is not None:
        st["handle"].cancel()
        st["handle"] = None
    if not st["dirty"]:
        return
    st["dirty"] = False
    payload = _dump()
    if payload is not None:
        _write_file(payload)

def harden_files():
    for pat in (DATA_FILE + "*", USER_SESSION + "*", BOT_SESSION + "*", "sikoself_ext.db*", ".env"):
        for path in glob.glob(pat):
            try:
                if os.path.isfile(path):
                    os.chmod(path, 0o600)
            except OSError:
                pass

ON = {"روشن", "on", "فعال"}
OFF = {"خاموش", "off", "غیرفعال"}
FA_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
ZWNJ = "\u200c"
VS16 = "\ufe0f"

def to_int(s):
    t = str(s).strip().translate(FA_DIGITS)
    return int(t) if t.isascii() and t.isdigit() else None

def utf16len(s):
    return len(s.encode("utf-16-le")) // 2

def u16slice(s, off, ln):
    b = str(s).encode("utf-16-le")
    return b[off * 2:(off + ln) * 2].decode("utf-16-le", "ignore")

def norm_emoji(e):
    return e.replace(VS16, "")

def tick(x):
    return "✅" if x else "❌"

def fontify(s, n):
    digs = FONTS[max(1, min(15, n)) - 1]
    return "".join(digs[int(c)] if c in "0123456789" else c for c in s)

def clock_text():
    return fontify(datetime.now(TZ).strftime("%H:%M"), S()["clock"]["font"])

def compose_name(clock):
    base = S()["clock"]["base"]
    room = 64 - utf16len(clock) - 1
    while base and utf16len(base) > room:
        base = base[:-1]
    return f"{base} {clock}".strip()

SCHEMES = ("http", "https", "ftp", "tg", "ton", "mailto", "tel", "sms")
DOMAIN_RE = re.compile(r"(?i)(?:[\w-]+\.)+(?:[^\W\d_]{2,}|xn--[a-z0-9-]+)(?::\d{1,5})?(?:[/?#]\S*)?")
IP_RE = re.compile(r"\d{1,3}(?:\.\d{1,3}){3}(?::\d{1,5})?(?:[/?#]\S*)?")
MAIL_RE = re.compile(r"[^@\s:/]+@(?:[\w-]+\.)+[^\W\d_]{2,}")

def norm_link(t):
    t = t.strip()
    if not t or len(t) > 2000 or re.search(r"\s", t):
        return None
    if re.fullmatch(r"@[A-Za-z][A-Za-z0-9_]{3,31}", t):
        return "https://t.me/" + t[1:]
    m = re.match(r"(?i)([a-z][a-z0-9+.-]*):(.*)", t, re.S)
    if m and not re.fullmatch(r"\d{1,5}(?:[/?#].*)?", m.group(2)):
        if m.group(1).lower() in SCHEMES and m.group(2).strip("/"):
            return t
        return None
    if t.startswith("//"):
        t = t[2:]
    if MAIL_RE.fullmatch(t):
        return "mailto:" + t
    if DOMAIN_RE.fullmatch(t) or IP_RE.fullmatch(t):
        return "https://" + t
    return None

_bg = set()

def spawn(coro):
    t = asyncio.create_task(coro)
    _bg.add(t)
    t.add_done_callback(_bg.discard)
    return t

ERE = {}
HTML_TAG = re.compile(r"(<[^>]*>)")
SKIP_OPEN = re.compile(r"<(?:code|pre|emoji)\b")
SKIP_CLOSE = re.compile(r"</(?:code|pre|emoji)>")
EMO_TAIL = "(?![\u200d\ufe0f\u20e3\U0001F3FB-\U0001F3FF])"

def rebuild_emoji_re():
    keys = sorted(S()["emoji"]["map"], key=len, reverse=True)
    if not keys:
        ERE.pop(CUR.get(), None)
        return
    body = "|".join((VS16 + "?").join(re.escape(ch) for ch in k) for k in keys)
    ERE[CUR.get()] = re.compile(f"(?<!\u200d)(?:{body}){VS16}?{EMO_TAIL}")

def inject_emoji(h):
    rx = ERE.get(CUR.get())
    if not rx:
        return h, 0
    mp = S()["emoji"]["map"]
    total = depth = 0

    def repl(m):
        cid = mp.get(norm_emoji(m.group(0)))
        return f'<emoji id="{cid}">{m.group(0)}</emoji>' if cid else m.group(0)
    parts = HTML_TAG.split(h)
    for i, p in enumerate(parts):
        if i % 2:
            if SKIP_OPEN.match(p):
                depth += 1
            elif SKIP_CLOSE.match(p):
                depth = max(0, depth - 1)
        elif not depth:
            parts[i], n = rx.subn(repl, p)
            total += n
    return "".join(parts), total

def custom_emojis(msg):
    if not msg:
        return []
    text = msg.text or msg.caption or ""
    ents = msg.entities or msg.caption_entities or []
    out = []
    for e in ents:
        if e.type == MessageEntityType.CUSTOM_EMOJI and e.custom_emoji_id:
            ch = norm_emoji(u16slice(text, e.offset, e.length)).strip()
            if ch:
                out.append((ch, str(e.custom_emoji_id)))
    return out

MAX_EMOJI = 2000
MAX_REACT = 500

def register_emojis(pairs):
    mp = S()["emoji"]["map"]
    added = 0
    for ch, cid in pairs:
        key = norm_emoji(ch)
        if key not in mp and len(mp) >= MAX_EMOJI:
            continue
        mp[key] = cid
        added += 1
    save_data()
    rebuild_emoji_re()
    return added

def compose(message, emo):
    f = S()["fmt"]
    cap = message.text is None
    src = message.caption if cap else message.text
    if not src:
        return None
    link_on = bool(f["link"] and f["url"]) and not cap
    fm = not cap and bool(f["bold"] or f["code"] or f["quote"] or link_on)
    if not (fm or emo):
        return None
    n = 0
    if not cap and f["code"]:
        out = f"<code>{html.escape(str(src))}</code>"
    else:
        out = src.html
        if emo:
            out, n = inject_emoji(out)
        if not cap:
            if f["bold"]:
                out = f"<b>{out}</b>"
            if link_on:
                out = f'<a href="{html.escape(f["url"], quote=True)}">{out}</a>'
    if not cap and f["quote"]:
        out = f"<blockquote>{out}</blockquote>"
    if not (fm or n):
        return None
    return out, n

_CLIENT_PARAMS = inspect.signature(Client.__init__).parameters
LEAN = {k: v for k, v in (("fetch_replies", False), ("fetch_topics", False),
                          ("fetch_stories", False), ("fetch_stickers", False)) if k in _CLIENT_PARAMS}
USER_LEAN = dict(LEAN)
if "max_message_cache_size" in _CLIENT_PARAMS:
    USER_LEAN["max_message_cache_size"] = 64
BOT_WORKERS = 32
USER_WORKERS = 2
bot = Client(BOT_SESSION, api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN, workers=BOT_WORKERS, **LEAN)
BOT_USERNAME = None
UC = {}
READY = set()
ACCT = {}
AW = {}
LSD = {}
PREM = {}
ERR = object()

def resolve(uid):
    return ACCT.get(uid, uid)

def acl():
    return D["acl"]

def banned(uid):
    return uid in ACL_BAN

def explicit(uid):
    return is_admin(uid) or (uid in ACL_IDS and uid not in ACL_BAN)

def public():
    return bool(D["cfg"].get("public"))

def allowed(uid):
    return explicit(uid) or (public() and not banned(uid))

def U():
    return UC[CUR.get()]

def brand():
    return D["cfg"]["brand"]

def bn():
    return NAME if brand() else "ربات"

def sup():
    return f"\n👨‍💻 {SUPPORT}" if brand() else ""

def sess_name(uid):
    return USER_SESSION if uid == ADMIN_ID else f"{USER_SESSION}_{uid}"

def has_session_file(uid):
    return os.path.exists(sess_name(uid) + ".session")

def lp_kw(preview):
    if LinkPreviewOptions:
        return {"link_preview_options": LinkPreviewOptions(is_disabled=not preview)}
    return {"disable_web_page_preview": not preview}

async def rpc(fn, *a, **kw):
    for _ in range(3):
        try:
            return await fn(*a, **kw)
        except MessageNotModified:
            return None
        except FloodWait as e:
            await asyncio.sleep(min(e.value, 30) + 1)
        except Exception as e:
            log.warning("api error: %s", e)
            return ERR
    return ERR

async def scoped(uid, fn, *a):
    async def run():
        CUR.set(uid)
        return await fn(*a)
    return await asyncio.create_task(run())

async def safe_edit(m, text, preview=False):
    if m.text is None and getattr(m, "caption", None) is not None:
        r = await rpc(m.edit_caption, text, parse_mode=ParseMode.HTML)
    else:
        r = await rpc(m.edit_text, text, parse_mode=ParseMode.HTML, **lp_kw(preview))
    return r is not ERR

async def _delete_msg(cl, chat_id, msg_id):
    try:
        await cl.delete_messages(chat_id, msg_id)
    except Exception:
        pass

def _schedule_delete(m, ttl):
    cl = getattr(m, "_client", None)
    chat = getattr(m, "chat", None)
    if cl is None or chat is None:
        return
    chat_id, msg_id = chat.id, m.id
    LOOP.call_later(ttl, lambda: spawn(_delete_msg(cl, chat_id, msg_id)))

async def reply(m, text, ttl=None):
    await safe_edit(m, text)
    ttl = AUTO_DELETE if ttl is None else ttl
    if ttl:
        _schedule_delete(m, ttl)

async def get_reply(m):
    r = m.reply_to_message
    if r is None and getattr(m, "reply_to_message_id", None):
        r = await rpc(U().get_messages, m.chat.id, m.id, reply=True, replies=0)
        if r is ERR:
            return None
    return None if (r is None or getattr(r, "empty", False)) else r

async def send_inline(m, query):
    if not BOT_USERNAME:
        return False
    try:
        res = await U().get_inline_bot_results(BOT_USERNAME, query)
        if not res.results:
            return False
        kw = {}
        if getattr(m, "reply_to_message_id", None):
            kw["reply_to_message_id"] = m.reply_to_message_id
        if getattr(m, "message_thread_id", None):
            kw["message_thread_id"] = m.message_thread_id
        try:
            await U().send_inline_bot_result(m.chat.id, res.query_id, res.results[0].id, **kw)
        except TypeError:
            await U().send_inline_bot_result(m.chat.id, res.query_id, res.results[0].id)
        return True
    except Exception as e:
        log.warning("inline failed: %s", e)
        return False

async def is_premium():
    uid, now = CUR.get(), time.time()
    c = PREM.get(uid)
    if not c or now - c[1] > 600:
        me = await rpc(U().get_me)
        c = (True if me is ERR else bool(getattr(me, "is_premium", False)), now)
        PREM[uid] = c
    return c[0]

PENDING = {}
EMO_TAG = re.compile(r'<emoji id="\d+">(.*?)</emoji>', re.S)

async def send_via_helper(m, final_html, preview):
    token = secrets.token_hex(4)
    now = time.time()
    for k in [k for k, v in PENDING.items() if now - v[2] > 120]:
        PENDING.pop(k, None)
    PENDING[token] = (final_html, EMO_TAG.sub(r"\1", final_html), now, CUR.get(), preview)
    if await send_inline(m, f"pe {token}"):
        await rpc(m.delete)
        return True
    PENDING.pop(token, None)
    return False

async def edit_inline(c, imid, text, preview=False):
    try:
        return await c.edit_inline_text(imid, text, parse_mode=ParseMode.HTML, **lp_kw(preview))
    except TypeError:
        return await c.edit_inline_text(imid, text, parse_mode=ParseMode.HTML)

async def process_outgoing(m):
    is_cap = m.text is None
    emo = bool(S()["emoji"]["on"] and ERE.get(CUR.get()))
    res = compose(m, emo)
    if not res:
        return
    out, n = res
    f = S()["fmt"]
    preview = bool(f["link"] and f["url"] and f["lp"]) and not is_cap
    if n and not is_cap:
        if await send_via_helper(m, out, preview):
            return
        out = EMO_TAG.sub(r"\1", out)
    elif n and is_cap:
        if not await is_premium():
            out = EMO_TAG.sub(r"\1", out)
    await safe_edit(m, out, preview)

CT = {}

async def clock_loop(uid):
    CUR.set(uid)
    last = None
    while S()["clock"]["on"]:
        try:
            text = clock_text()
            if text != last:
                await U().update_profile(first_name=compose_name(text))
                last = text
        except FloodWait as e:
            await asyncio.sleep(min(e.value, 300) + 1)
            continue
        except asyncio.CancelledError:
            raise
        except Exception as e:
            log.warning("clock error: %s", e)
        n = datetime.now(TZ)
        await asyncio.sleep(60 - n.second - n.microsecond / 1e6 + 0.3 + (uid % 13) * 0.12)

async def clock_stop_task():
    t = CT.pop(CUR.get(), None)
    if t and not t.done():
        t.cancel()
        await asyncio.gather(t, return_exceptions=True)

async def clock_restart():
    await clock_stop_task()
    CT[CUR.get()] = asyncio.create_task(clock_loop(CUR.get()))

async def set_clock(on):
    c = S()["clock"]
    if on:
        if not c["base"]:
            c["base"] = (await U().get_me()).first_name or ""
        c["on"] = True
        save_data()
        await clock_restart()
    else:
        c["on"] = False
        await clock_stop_task()
        if c["base"]:
            try:
                await U().update_profile(first_name=c["base"])
            except Exception as e:
                log.warning("restore name failed: %s", e)
        c["base"] = ""
        save_data()

def help_text():
    ex = SUPPORT[1:] if brand() else "username"
    foot = f"\n\n👨‍💻 سازنده و پشتیبانی: {SUPPORT}" if brand() else ""
    return f"""<b>📖 راهنمای {bn()}</b>

<b>⏰ ساعت کنار اسم</b>
<code>.ساعت روشن</code> | <code>.ساعت خاموش</code>
<code>.لیست فونت</code> | <code>.فونت 3</code>

<b>🎨 فرمت متن</b> (روی همه‌ی پیام‌های خودتان)
<code>.فرمت بلد روشن</code> | <code>.فرمت بلد خاموش</code>
<code>.فرمت کد روشن</code> | <code>.فرمت کد خاموش</code>
<code>.فرمت کوت روشن</code> | <code>.فرمت کوت خاموش</code>
<code>.فرمت هایپرلینک @{ex}</code> ← ست کردن لینک و روشن کردن (هر لینکی: https، www، t.me، tg://، mailto و ...)
<code>.فرمت هایپرلینک روشن</code> | <code>.فرمت هایپرلینک خاموش</code>
<code>.فرمت پیش‌نمایش روشن</code> | <code>.فرمت پیش‌نمایش خاموش</code> ← کارت پیش‌نمایش لینک
<code>.فرمت وضعیت</code> | <code>.فرمت ریست</code>
ℹ️ «کد» با بقیه‌ی فرمت‌ها و ایموجی پرمیوم ترکیب نمی‌شود.

<b>💎 ایموجی پرمیوم</b>
ریپلای روی پیامی که ایموجی پرمیوم دارد (یا فوروارد آن به ربات):
<code>.ایموجی افزودن</code> ← ثبت همه‌ی ایموجی‌های آن پیام
<code>.ایموجی تنظیم 😂</code> ← ثبت اولین ایموجی پرمیوم برای 😂
<code>.ایموجی حذف 😂</code> | <code>.ایموجی لیست</code> | <code>.ایموجی پاکسازی</code>
<code>.ایموجی روشن</code> | <code>.ایموجی خاموش</code>

<b>❤️ ریکشن خودکار</b>
<code>.ریکشن 😍</code> (ریپلای روی پیام کاربر) یا <code>.ریکشن 😍 @username</code>
<code>.ریکشن حذف</code> (ریپلای یا @username) | <code>.ریکشن لیست</code> | <code>.ریکشن پاکسازی</code>
<code>.ریکشن روشن</code> | <code>.ریکشن خاموش</code>

<b>💹 قیمت لحظه‌ای</b>
<code>.قیمت بیت کوین</code> | <code>.قیمت ۲ اتریوم به تومان</code> | <code>.قیمت ۵۰ میلیون تومان بیت کوین</code>
<code>.قیمت دلار</code> | <code>.قیمت ۱۰ یورو</code> | <code>.قیمت سکه امامی</code> | <code>.قیمت طلا</code> | <code>.قیمت ارز</code>
<code>.تتر</code> | <code>.قیمت تازه btc</code> ← بدون کش | <code>.قیمت</code> ← راهنمای کامل

<b>🧠 هوش مصنوعی</b>
<code>.چت سلام</code> | <code>.چت جدید</code> ← پاک‌کردن حافظه | ریپلای روی عکس = تحلیل تصویر
<code>.ترجمه انگلیسی</code> ← ریپلای روی پیام | <code>.مدل</code> | <code>.مدل لیست</code>
<code>.منشی ai</code> (PV) | <code>.منشی ai @user</code> (گروه) | <code>.منشی ai خاموش</code> | <code>.منشی توقف</code>

<b>🎛 دیگر</b>
<code>.پنل</code> | <code>.پینگ</code>

ℹ️ راهنمای ابزارهای دیگر (آنلاین، اکشن، لفت، منشی، فوروارد، بنر، جیسون، صف) داخل دکمه‌ی همان ابزار در <code>.پنل</code> است.{foot}"""

def status_line():
    f = S()["fmt"]
    active = [n for n, k in (("بلد", "bold"), ("کد", "code"), ("کوت", "quote")) if f[k]]
    if f["link"] and f["url"]:
        active.append("هایپرلینک")
    return active

def panel_text():
    c, e, r = S()["clock"], S()["emoji"], S()["react"]
    return (
        f"<b>㊙️ پنل مدیریت {bn()}</b>\n\n"
        f"⏰ ساعت: {tick(c['on'])} | فونت {c['font']}\n"
        f"🎨 فرمت: {'، '.join(status_line()) or 'هیچ‌کدام'}\n"
        f"💎 ایموجی پرمیوم: {tick(e['on'])} ({len(e['map'])} ایموجی)\n"
        f"❤️ ریکشن خودکار: {tick(r['on'])} ({len(r['users'])} کاربر)"
        + "".join("\n" + x for x in (fn() for fn in PANEL_LINES) if x)
        + (f"\n\n👨‍💻 پشتیبانی: {SUPPORT}" if brand() else "")
    )

def fmt_status():
    f = S()["fmt"]
    url = f"<code>{html.escape(f['url'])}</code>" if f["url"] else "—"
    return (f"🎨 <b>وضعیت فرمت‌ها</b>\n\nبلد: {tick(f['bold'])}\nکد: {tick(f['code'])}\n"
            f"کوت: {tick(f['quote'])}\nهایپرلینک: {tick(f['link'])}\nپیش‌نمایش لینک: {tick(f['lp'])}\nلینک: {url}")

async def cmd_ping(m, a):
    t = time.perf_counter()
    await safe_edit(m, "🏓 ...")
    ms = (time.perf_counter() - t) * 1000
    await reply(m, f"🏓 <b>پونگ!</b> {ms:.0f} ms")

async def cmd_panel(m, a):
    if await send_inline(m, "panel"):
        try:
            await m.delete()
        except Exception:
            pass
    else:
        await reply(m, "❌ پنل باز نشد. در @BotFather برای ربات "
                       "<code>/setinline</code> را فعال کنید.", ttl=20)

async def cmd_clock(m, a):
    a = a.strip().lower()
    try:
        if a in ON:
            await set_clock(True)
            await reply(m, f"⏰ ساعت <b>روشن</b> شد: {clock_text()}")
        elif a in OFF:
            await set_clock(False)
            await reply(m, "⏰ ساعت <b>خاموش</b> شد و اسم قبلی برگشت.")
        else:
            await reply(m, "⏰ <code>.ساعت روشن</code> یا <code>.ساعت خاموش</code>")
    except Exception as e:
        await reply(m, f"❌ خطا: {html.escape(str(e))}", ttl=20)

async def cmd_font(m, a):
    n = to_int(a)
    if n is None or not 1 <= n <= 15:
        return await reply(m, "🔤 عدد ۱ تا ۱۵: <code>.فونت 3</code> — لیست: <code>.لیست فونت</code>")
    S()["clock"]["font"] = n
    save_data()
    if S()["clock"]["on"]:
        await clock_restart()
    await reply(m, f"🔤 فونت {n} تنظیم شد: {clock_text()}")

async def cmd_fonts(m, a):
    sample = "12:34"
    rows = "\n".join(f"{i}. {fontify(sample, i)}" for i in range(1, 16))
    await reply(m, f"🔤 <b>فونت‌های ساعت</b>\n\n{rows}\n\n<code>.فونت شماره</code>", ttl=60)

FMT_NAMES = {"بلد": "bold", "بولد": "bold", "کد": "code", "کوت": "quote",
             "نقلقول": "quote", "هایپرلینک": "link", "لینک": "link",
             "پیشنمایش": "lp", "پریویو": "lp", "پیشنمایشلینک": "lp"}
FMT_FA = {"bold": "بلد", "code": "کد", "quote": "کوت", "link": "هایپرلینک", "lp": "پیش‌نمایش لینک"}

async def cmd_format(m, a):
    toks = a.replace(ZWNJ, "").split()
    if not toks or toks[0] == "وضعیت":
        return await reply(m, fmt_status(), ttl=30)
    if toks[0] == "ریست":
        S()["fmt"].update({"bold": False, "code": False, "quote": False, "link": False})
        save_data()
        return await reply(m, "🎨 همه‌ی فرمت‌ها خاموش شد.")
    state = None
    if toks[-1].lower() in ON:
        state, toks = True, toks[:-1]
    elif toks[-1].lower() in OFF:
        state, toks = False, toks[:-1]
    target, name_parts = None, []
    for t in toks:
        if t.startswith(("@", "http", "t.me", "www.", "tg:", "mailto:", "tel:")) or norm_link(t):
            target = t
        else:
            name_parts.append(t)
    key = FMT_NAMES.get("".join(name_parts))
    if not key:
        return await reply(m, "🎨 فرمت‌ها: بلد، کد، کوت، هایپرلینک، پیش‌نمایش\n"
                              "مثال: <code>.فرمت بلد روشن</code>", ttl=20)
    f = S()["fmt"]
    if key == "link":
        if target:
            url = norm_link(target)
            if not url:
                return await reply(m, "❌ لینک نامعتبر. مثال: <code>.فرمت هایپرلینک https://example.com</code>", ttl=20)
            f["url"] = url
            state = True if state is None else state
        if state is None:
            state = not f["link"]
        if state and not f["url"]:
            return await reply(m, "❌ اول لینک را ست کنید: <code>.فرمت هایپرلینک @username</code>", ttl=20)
        f["link"] = state
    else:
        f[key] = (not f[key]) if state is None else state
    save_data()
    extra = f"\n🔗 {html.escape(f['url'])}" if key == "link" and f["link"] else ""
    await reply(m, f"🎨 فرمت <b>{FMT_FA[key]}</b>: {tick(f[key])}{extra}")

ID_SEARCH = re.compile(r"\[\s*(\d{5,19})\s*\]|(?<!\d)(\d{5,19})(?!\d)")
PER_LIST = 25

def parse_id(t):
    m = ID_SEARCH.fullmatch(t.strip().translate(FA_DIGITS))
    cid = (m.group(1) or m.group(2)) if m else None
    return cid if cid and int(cid) < 2 ** 63 else None

def valid_lock(s):
    s = norm_emoji(s)
    return bool(s) and utf16len(s) <= 16 and not parse_id(s) and not any(c.isspace() for c in s) \
        and any(ord(c) > 0x7f for c in s) and not all(c.isalnum() for c in s)

async def cmd_emoji(m, a):
    a = a.strip()
    parts = a.split()
    sub = parts[0] if parts else ""
    e = S()["emoji"]
    if sub.lower() in ON or sub.lower() in OFF:
        e["on"] = sub.lower() in ON
        save_data()
        return await reply(m, f"💎 ایموجی پرمیوم: {tick(e['on'])}")
    if sub == "لیست":
        items = list(e["map"].items())
        pages = max(1, -(-len(items) // PER_LIST))
        pg = to_int(parts[1]) if len(parts) > 1 else 1
        p = min(max((pg or 1) - 1, 0), pages - 1)
        rows = "\n".join(f"{i}. {html.escape(ch)} ← <code>{cid}</code>"
                         for i, (ch, cid) in enumerate(items[p * PER_LIST:(p + 1) * PER_LIST], p * PER_LIST + 1)) or "—"
        tail = f"\n\nصفحه {p + 1}/{pages} — <code>.ایموجی لیست {p + 2}</code>" if p + 1 < pages else ""
        return await reply(m, f"💎 <b>قفل‌های ثبت‌شده ({len(items)})</b>\n\n{rows}{tail}", ttl=60)
    if sub == "پاکسازی":
        e["map"].clear()
        save_data()
        rebuild_emoji_re()
        return await reply(m, "💎 همه‌ی قفل‌ها پاک شد.")
    if sub == "حذف" and len(parts) > 1:
        n = 0
        for t in parts[1:]:
            cid = parse_id(t)
            for k in [k for k, v in e["map"].items() if (v == cid if cid else k == norm_emoji(t))]:
                del e["map"][k]
                n += 1
        save_data()
        rebuild_emoji_re()
        return await reply(m, f"💎 {n} مورد حذف شد." if n else "❌ چنین ایموجی ثبت نشده بود.")
    if sub in ("افزودن", "تنظیم"):
        rest = a[len(sub):].strip()
        hit = ID_SEARCH.search(rest.translate(FA_DIGITS))
        lock = (rest[:hit.start()] + rest[hit.end():]).strip() if hit else rest
        cid = (hit.group(1) or hit.group(2)) if hit else None
        if cid and int(cid) >= 2 ** 63:
            return await reply(m, "❌ آیدی ایموجی نامعتبر است.", ttl=20)
        if sub == "تنظیم" and lock and not valid_lock(lock):
            return await reply(m, "❌ قفل باید یک ایموجی باشد. مثال: <code>.ایموجی تنظیم 😂 [5195027089295680513]</code>", ttl=20)
        if sub == "تنظیم" and cid and lock:
            pairs = [(lock, cid)]
        else:
            pairs = custom_emojis(m) or custom_emojis(await get_reply(m))
            if not pairs:
                return await reply(m, "❌ آیدی ایموجی را بدهید: <code>.ایموجی تنظیم 😂 [5195027089295680513]</code>\n"
                                      "یا روی پیامی که <b>ایموجی پرمیوم</b> دارد ریپلای کنید.", ttl=20)
            if sub == "تنظیم" and lock:
                pairs = [(lock, pairs[0][1])]
        n = register_emojis(pairs)
        if not n:
            return await reply(m, f"⛔ حداکثر {MAX_EMOJI} ایموجی مجاز است.", ttl=20)
        return await reply(m, f"💎 {n} ایموجی ثبت شد: " + html.escape(" ".join(p[0] for p in pairs)))
    await reply(m, "💎 <code>.ایموجی تنظیم 😂 [آیدی]</code> | <code>.ایموجی حذف 😂</code> | "
                   "<code>.ایموجی لیست</code> — راهنما: <code>.پنل</code> ← 📖 راهنما", ttl=20)

async def resolve_target(m, token):
    try:
        if token:
            t = token.lstrip("@")
            u = await U().get_users(int(t) if t.isdigit() else t)
        else:
            r = await get_reply(m)
            if not (r and r.from_user):
                return None
            u = r.from_user
        return str(u.id), (u.first_name or "")
    except Exception:
        return None

async def cmd_react(m, a):
    parts = a.split()
    r = S()["react"]
    if not parts:
        return await reply(m, "❤️ <code>.ریکشن 😍</code> (ریپلای) یا <code>.ریکشن 😍 @username</code>", ttl=20)
    sub = parts[0]
    if sub.lower() in ON or sub.lower() in OFF:
        r["on"] = sub.lower() in ON
        save_data()
        return await reply(m, f"❤️ ریکشن خودکار: {tick(r['on'])}")
    if sub == "لیست":
        rows = "\n".join(f"• {html.escape(v['n'] or k)} ({k}) → {html.escape(v['e'])}" for k, v in r["users"].items()) or "—"
        return await reply(m, f"❤️ <b>ریکشن خودکار ({len(r['users'])})</b>\n\n{rows}", ttl=40)
    if sub == "پاکسازی":
        r["users"].clear()
        save_data()
        return await reply(m, "❤️ لیست ریکشن پاک شد.")
    if sub == "حذف":
        t = await resolve_target(m, parts[1] if len(parts) > 1 else None)
        if not t:
            return await reply(m, "❌ کاربر پیدا نشد (ریپلای کنید یا @username بدهید).", ttl=20)
        ok = r["users"].pop(t[0], None)
        save_data()
        return await reply(m, "❤️ حذف شد." if ok else "❌ این کاربر در لیست نبود.")
    t = await resolve_target(m, parts[1] if len(parts) > 1 else None)
    if not t:
        return await reply(m, "❌ کاربر پیدا نشد (ریپلای کنید یا @username بدهید).", ttl=20)
    if len(sub) > 16 or any(ch.isspace() for ch in sub) or sub.isascii():
        return await reply(m, "❌ ریکشن باید یک ایموجی باشد: <code>.ریکشن 😍</code>", ttl=20)
    if t[0] not in r["users"] and len(r["users"]) >= MAX_REACT:
        return await reply(m, f"⛔ حداکثر {MAX_REACT} کاربر مجاز است.", ttl=20)
    r["users"][t[0]] = {"e": sub, "n": t[1]}
    save_data()
    await reply(m, f"❤️ از این به بعد به پیام‌های <b>{html.escape(t[1] or t[0])}</b> ریکشن {html.escape(sub)} می‌دهم.")

COMMANDS = {
    "پنل": cmd_panel, "پینگ": cmd_ping,
    "ساعت": cmd_clock, "تایم": cmd_clock, "لیست فونت": cmd_fonts, "فونت": cmd_font,
    "فرمت": cmd_format, "ایموجی": cmd_emoji, "ریکشن": cmd_react,
}
_KEYS = sorted(COMMANDS, key=len, reverse=True)
HOOKS = {"ready": [], "stop": [], "erase": [], "explicit": []}
ADMIN_VIEWS, ADMIN_CBS, ADMIN_INPUTS = {}, {}, {}
ADMIN_ROWS = {"menu": [], "acl": []}
PANEL_ROWS = []
PANEL_LINES = []
ENTRY_GATES = []
START_HOOKS = []
CLICK_HOOKS = []
START_GUARDS = []
STARTUP = []
DEMO_HOOK = {}

async def entry_check(uid, reserve=False):
    if is_admin(uid):
        return None
    for fn in ENTRY_GATES:
        try:
            r = await fn(uid, reserve)
        except Exception as e:
            log.warning("entry gate failed: %s", e)
            continue
        if r:
            return r
    return None

def add_commands(cmds):
    COMMANDS.update(cmds)
    _KEYS[:] = sorted(COMMANDS, key=len, reverse=True)

async def run_hooks(name, uid):
    for fn in HOOKS[name]:
        try:
            await fn(uid)
        except Exception as e:
            log.warning("hook %s failed: %s", name, e)

def route(text):
    if not text.startswith(".") or len(text) < 2:
        return None
    body = text[1:]
    for k in _KEYS:
        if body == k or body.startswith((k + " ", k + "\n")):
            return COMMANDS[k], body[len(k):].strip()
    return None

async def on_my_text(c, m):
    CUR.set(c.uid)
    if not allowed(c.uid):
        return
    t = m.text
    if t.startswith("/"):
        return
    hit = route(t)
    if hit:
        try:
            await hit[0](m, hit[1])
        except Exception as e:
            log.exception("command error")
            await reply(m, f"❌ خطا: {html.escape(str(e))}", ttl=20)
        return
    try:
        await process_outgoing(m)
    except Exception:
        log.exception("outgoing error")

async def on_my_caption(c, m):
    CUR.set(c.uid)
    if not allowed(c.uid):
        return
    try:
        await process_outgoing(m)
    except Exception:
        log.exception("caption error")

async def _cap_filter(_, __, m):
    return bool(m.caption)

async def _rx_filter(_, c, m):
    u = m.from_user
    if not u:
        return False
    st = D["users"].get(str(c.uid))
    if not st:
        return False
    r = st["react"]
    return bool(r["on"] and str(u.id) in r["users"])

RX = filters.create(_rx_filter)
CAP = filters.create(_cap_filter)

async def on_incoming_react(c, m):
    CUR.set(c.uid)
    if not allowed(c.uid):
        return
    ent = S()["react"]["users"].get(str(m.from_user.id))
    if not ent:
        return
    e = ent["e"]
    alts = [e, e.replace(VS16, "") if VS16 in e else e + VS16]
    for emo in alts:
        try:
            await c.send_reaction(m.chat.id, m.id, emo)
            return
        except FloodWait as ex:
            if ex.value <= 20:
                await asyncio.sleep(ex.value)
            return
        except Exception as ex:
            if "REACTION_INVALID" not in str(ex):
                return

USER_HANDLERS = (
    (on_my_text, filters.me & filters.text & ~filters.via_bot, 0),
    (on_my_caption, filters.me & CAP & ~filters.via_bot, 0),
    (on_incoming_react, filters.incoming & RX, 1),
)

def mk_client(uid):
    cl = Client(sess_name(uid), api_id=API_ID, api_hash=API_HASH, workers=USER_WORKERS, **USER_LEAN)
    cl.uid = uid
    cl.touched = time.time()
    for fn, flt, grp in USER_HANDLERS:
        cl.add_handler(MessageHandler(fn, flt), grp)
    return cl

PLAIN = contextvars.ContextVar("plain", default=False)
PVC = contextvars.ContextVar("pvc", default=False)
COLORS = {"default": "⚪ پیش‌فرض", "danger": "🔴 قرمز", "primary": "🔵 آبی", "success": "🟢 سبز", "mixed": "🌈 ترکیبی"}
STY = {"danger": ButtonStyle.DANGER, "primary": ButtonStyle.PRIMARY, "success": ButtonStyle.SUCCESS} if ButtonStyle else {}
CYCLE = ("danger", "primary", "success")
BTN_KEYS = [
    ("t:clock", "ساعت"), ("m:font", "فونت"), ("m:fmt", "فرمت‌ها"), ("t:emoji", "ایموجی پرمیوم"),
    ("t:react", "ریکشن"), ("m:help", "راهنما"), ("u:support", "پشتیبانی"), ("a:menu", "پنل ادمین"),
    ("m:ai", "مدل هوش مصنوعی"), ("xp:me", "پروفایل من"), ("m:refresh", "بروزرسانی منو"),
    ("m:main", "بازگشت"), ("t:bold", "بلد"), ("t:code", "کد"), ("t:quote", "کوت"), ("t:link", "هایپرلینک"),
    ("t:lp", "پیش‌نمایش لینک"), ("login", "ورود به اکانت"), ("c:send", "ارسال کد"), ("c:del", "پاک کردن رقم"),
    ("c:cancel", "انصراف ورود"), ("a:look", "ظاهر ربات"), ("a:emo:0", "افزودن ایموجی پرمیوم"),
    ("a:brand", "متن سازنده/برند"), ("a:acl:0", "دسترسی‌ها"), ("a:mon", "مانیتورینگ"), ("a:ses:0", "سشن‌ها"),
    ("a:bl:0", "بن‌شده‌ها"), ("a:ai", "هوش مصنوعی"), ("a:ph", "گیت تأیید شماره"), ("a:xp", "مدیریت xp"),
    ("a:ag", "گروه ادمین"), ("a:set", "تنظیمات"), ("a:adm", "مدیریت ادمین‌ها"),
    ("a:aadd", "افزودن مجاز"), ("a:adel", "حذف مجاز"), ("a:emt", "حالت ایموجی (عادی/با آیدی)"),
    ("a:col:default", "رنگ پیش‌فرض"), ("a:col:danger", "رنگ قرمز"), ("a:col:primary", "رنگ آبی"),
    ("a:col:success", "رنگ سبز"), ("a:col:mixed", "رنگ ترکیبی"),
    ("a:cf:stop", "توقف سشن"), ("a:do:start", "شروع سشن"), ("a:cf:del", "حذف سشن"), ("a:do:unban", "رفع بن"),
    ("a:cf:ban", "بن دائم"), ("a:do:stop", "تأیید توقف سشن"), ("a:do:del", "تأیید حذف سشن"),
    ("a:do:ban", "تأیید بن"), ("a:do:rm", "تأیید حذف از لیست مجاز"),
    ("a:pub", "حالت عمومی"), ("a:pubx", "تأیید خاموشی حالت عمومی"), ("a:cap", "سقف مجاز یوزربات"),
    ("a:jn:0", "جویین اجباری"), ("a:jnadd", "افزودن جویین اجباری"), ("a:jnchk", "بررسی وضعیت ربات (جویین)"),
    ("jn:chk", "عضو شدم، بررسی"),
    ("m:tl_online", "آنلاین دائمی"), ("m:tl_act", "اکشن‌ها"), ("m:tl_leave", "لفت"), ("m:tl_sec", "منشی"),
    ("m:tl_fwd", "فوروارد"), ("m:tl_banner", "بنر"), ("m:tl_json", "جیسون"), ("m:tl_queue", "صف‌ها"),
    ("tl:t", "روشن/خاموش ابزار"), ("tl:sec:pv", "منشی در پیوی"), ("tl:sec:gp", "منشی در گروه"),
    ("tl:fwd:caps", "حذف کپشن (فوروارد)"), ("tl:fwd:badge", "بج فوروارد (فوروارد)"),
    ("tl:banner:caps", "حذف کپشن (بنر)"), ("tl:banner:badge", "بج فوروارد (بنر)"),
    ("x:l:g", "لیست گروه‌ها"), ("x:l:c", "لیست کانال‌ها"), ("x:L:g", "لفت همه‌ی گروه‌ها"), ("x:L:c", "لفت همه‌ی کانال‌ها"),
    ("x:A", "انتخاب همه (بنر)"), ("x:N", "پاک‌کردن انتخاب"), ("x:a", "همه‌ی این لیست"), ("x:n", "هیچ‌کدام"),
    ("x:go", "شروع (بنر)"), ("x:ok", "تأیید و شروع"), ("x:y", "تأیید لفت"), ("x:rl", "بروزرسانی لیست چت‌ها"),
    ("x:h", "بازگشت (لیست چت‌ها)"), ("x:x", "بستن"),
    ("q:c", "لغو صف"), ("q:f", "اتمام فوری صف"), ("q:r", "بروزرسانی صف"),
]
BTN_LABEL = dict(BTN_KEYS)

def mixed_colors(sizes):
    cells = [(r, c, n) for r, n in enumerate(sizes) for c in range(n)]
    idx = {(r, c): i for i, (r, c, _) in enumerate(cells)}
    prior = []
    for r, c, n in cells:
        p = [idx[(r, c - 1)]] if c else []
        if r:
            m = sizes[r - 1]
            p += [idx[(r - 1, j)] for j in range(m) if c * m < (j + 1) * n and j * n < (c + 1) * m]
        prior.append(p)
    col, budget = [-1] * len(cells), [20000]

    def solve(i):
        if i == len(cells):
            return True
        budget[0] -= 1
        if budget[0] < 0:
            return False
        r, c, _ = cells[i]
        used = {col[j] for j in prior[i]}
        for k in range(3):
            v = (r + 2 * c + k) % 3
            if v not in used:
                col[i] = v
                if solve(i + 1):
                    return True
        col[i] = -1
        return False
    if not solve(0):
        for i, (r, c, _) in enumerate(cells):
            used = [col[j] for j in prior[i]]
            col[i] = min(((r + 2 * c + k) % 3 for k in range(3)), key=used.count)
    return [[col[idx[(r, c)]] for c in range(n)] for r, n in enumerate(sizes)]

ICONS = contextvars.ContextVar("icons", default=True)
_EM = (r"(?:[\U0001F1E6-\U0001F1FF]{2}|[0-9#*]\uFE0F?\u20E3|"
       r"[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2300-\u23FF\u2190-\u21FF\u2900-\u297F\u25A0-\u25FF"
       r"\u2139\u2122\u00A9\u00AE\u203C\u2049\u3030\u303D\u3297\u3299]"
       r"[\uFE0F\U0001F3FB-\U0001F3FF]?"
       r"(?:\u200D[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF][\uFE0F\U0001F3FB-\U0001F3FF]?)*)")
LEAD_EMOJI = re.compile(r"^\s*" + _EM + r"(?:\s*" + _EM + r")*\s*")
KEY_RULES = [
    (re.compile(r"a:cf:(stop|del|ban):.+"), r"a:cf:\1"),
    (re.compile(r"a:do:(stop|del|ban|start|unban|rm):.+"), r"a:do:\1"),
]
KEY_ALIAS = {
    "m:tl_clock": "t:clock", "m:tl_emoji": "t:emoji", "m:tl_react": "t:react", "m:tl_bold": "t:bold",
    "m:tl_code": "t:code", "m:tl_quote": "t:quote", "m:tl_link": "t:link", "m:tl_lp": "t:lp",
    "m:fmtb": "m:main", "a:brandv": "a:brand", "a:pubv": "a:pub", "a:brandt": "tl:t", "a:pubt": "tl:t",
}

def reg_btn(*items):
    for key, label in items:
        if key not in BTN_LABEL:
            BTN_KEYS.append((key, label))
            BTN_LABEL[key] = label

def REFRESH(to):
    b = InlineKeyboardButton("🔄 بروزرسانی منو", callback_data=to)
    b._ekey = "m:refresh"
    return b

def grid(rows, per=2, fill=None):
    flat = [b for r in rows for b in r]
    if fill and len(flat) % per:
        flat.append(fill())
    return [flat[i:i + per] for i in range(0, len(flat), per)]

def strip_lead(text):
    m = LEAD_EMOJI.match(text or "")
    return text[m.end():] if m and text[m.end():].strip() else text

def no_icons(fn):
    tok = ICONS.set(False)
    try:
        return fn()
    finally:
        ICONS.reset(tok)

def BK(to, text="🔙 بازگشت"):
    b = InlineKeyboardButton(text, callback_data=to)
    b._ekey = "m:main"
    return b

def btn_key(b):
    ek = getattr(b, "_ekey", None)
    if ek:
        return ek
    cb = b.callback_data
    if not isinstance(cb, str):
        if getattr(b, "copy_text", None):
            return "xp:cc"
        return "u:support" if b.url else ""
    if cb in KEY_ALIAS:
        return KEY_ALIAS[cb]
    for rx, out in KEY_RULES:
        m = rx.fullmatch(cb)
        if m:
            return m.expand(out)
    p = cb.split(":")
    if p[0] == "x" and len(p) > 2:
        return "x:" + (":".join(p[2:4]) if p[2] in ("l", "L") and len(p) > 3 else p[2])
    if p[0] == "q" and len(p) > 2:
        return "q:" + p[2]
    if p[0] == "tl" and len(p) == 3 and p[2] == "t":
        return "tl:t"
    return cb

def styled():
    c = D["cfg"]
    return bool((HAS_STYLE and (c["color"] in STY or c["color"] == "mixed")) or (HAS_ICON and c["emo_on"] and c["emo"]))

def KB(rows):
    c = D["cfg"]
    if not PLAIN.get():
        mode = c["color"]
        cols = mixed_colors([len(r) for r in rows]) if HAS_STYLE and mode == "mixed" else None
        for r, row in enumerate(rows):
            for i, b in enumerate(row):
                if cols:
                    b.style = STY[CYCLE[cols[r][i]]]
                elif HAS_STYLE and mode in STY:
                    b.style = STY[mode]
                if HAS_ICON and c["emo_on"]:
                    eid = c["emo"].get(btn_key(b))
                    if eid and ICONS.get():
                        b.icon_custom_emoji_id = eid
                        b.text = strip_lead(b.text)
    return InlineKeyboardMarkup(rows)

async def attempt(build, send):
    for plain in (False, True):
        tok = PLAIN.set(plain)
        try:
            args = build()
        finally:
            PLAIN.reset(tok)
        r = await send(*args)
        if r is not ERR or not styled():
            return r
    return ERR

async def put(t, make):
    fn = t.edit_message_text if hasattr(t, "edit_message_text") else t.reply_text
    return await attempt(make, lambda text, kb: rpc(fn, text, reply_markup=kb, parse_mode=ParseMode.HTML))

def P(text):
    return lambda: (text, None)

async def show(q, make, note=""):
    await put(q, make)
    await rpc(q.answer, note)

def kb_main():
    B = InlineKeyboardButton
    rows = [
        [B("⏰ ساعت", callback_data="m:tl_clock"), B("🔤 فونت", callback_data="m:font")],
        [B("🎨 فرمت‌ها", callback_data="m:fmt"), B("💎 ایموجی پرمیوم", callback_data="m:tl_emoji")],
        [B("❤️ ریکشن", callback_data="m:tl_react"), B("📖 راهنما", callback_data="m:help")],
    ]
    rows += [r for fn in PANEL_ROWS for r in fn()]
    if brand():
        rows.append([B(f"👨‍💻 پشتیبانی {SUPPORT}", url=SUPPORT_URL)])
    if (is_admin(CUR.get()) and PVC.get()) or DEMO.get():
        rows.append([B("🛠 پنل ادمین", callback_data="a:menu")])
    return KB(grid(rows, fill=lambda: REFRESH("m:main")))

def kb_back():
    return KB([[InlineKeyboardButton("🔙 بازگشت", callback_data="m:main")]])

def kb_fmt():
    B = InlineKeyboardButton
    return KB([
        [B("بلد", callback_data="m:tl_bold"), B("کد", callback_data="m:tl_code")],
        [B("کوت", callback_data="m:tl_quote"), B("هایپرلینک", callback_data="m:tl_link")],
        [B("🔗 پیش‌نمایش لینک", callback_data="m:tl_lp")],
        [B("🔙 بازگشت", callback_data="m:main")],
    ])

def kb_font():
    cur, B = S()["clock"]["font"], InlineKeyboardButton
    btns = [B(("✅ " if i == cur else "") + fontify("12:34", i), callback_data=f"f:{i}") for i in range(1, 16)]
    rows = [btns[i:i + 3] for i in range(0, 15, 3)]
    rows.append([B("🔙 بازگشت", callback_data="m:main")])
    return KB(rows)

PAGES = {
    "main": lambda: (panel_text(), kb_main()),
    "fmt": lambda: (fmt_status() + "\n\nروی هر فرمت بزنید تا توضیحات و کلید روشن/خاموش را ببینید.\n"
                    "ℹ️ لینک را با <code>.فرمت هایپرلینک @username</code> ست کنید | <code>.فرمت وضعیت</code> | <code>.فرمت ریست</code>", kb_fmt()),
    "font": lambda: ("🔤 <b>فونت ساعت را انتخاب کنید</b>", kb_font()),
    "help": lambda: (help_text(), kb_back()),
}

def pager(n, p, pre, size=PAGE):
    pages = max(1, -(-n // size))
    p = max(0, min(p, pages - 1))
    B = InlineKeyboardButton
    nav = ([B("◀️", callback_data=f"{pre}:{p - 1}")] if p else []) + [B(f"{p + 1}/{pages}", callback_data=f"{pre}:{p}")] \
        + ([B("▶️", callback_data=f"{pre}:{p + 1}")] if p < pages - 1 else [])
    return p, nav

def user_meta(uid):
    if DEMO.get():
        return {}
    return D["users"].get(str(uid), {}).get("meta", {})

def all_sessions():
    ids = {int(k) for k, v in D["users"].items() if k.isdigit() and v.get("meta")} | set(UC) | set(LSD)
    ids |= {u for u in sorted(ADMINS) + acl()["ids"] + acl()["ban"] if has_session_file(u)}
    return sorted(ids)

def sess_label(uid):
    meta = user_meta(uid)
    st = "🚫" if banned(uid) else "✅" if uid in READY else "🔑" if uid in LSD else "⏸"
    nm = meta.get("name") or (f"@{meta['username']}" if meta.get("username") else "")
    return f"{st} {nm} · {uid}" if nm else f"{st} {uid}"

def acl_items():
    return [f"i{i}" for i in acl()["ids"]] + [f"n{n}" for n in acl()["names"]]

def acl_label(k):
    if k[0] == "n":
        return f"@{k[1:]} ⏳"
    un = acl()["un"].get(k[1:])
    return f"{k[1:]} @{un}" if un else k[1:]

def admin_view(v):
    op, _, rest = v.partition(":")
    B, cfg, a = InlineKeyboardButton, D["cfg"], acl()
    p = int(rest) if rest.isdigit() else 0

    def back(t):
        return [B("🔙 بازگشت", callback_data=t)]
    if op == "look":
        warn = "" if HAS_STYLE else "\n\n⚠️ نسخه‌ی کتابخانه از رنگ دکمه پشتیبانی نمی‌کند؛ kurigram جدید (۲٫۲ به بالا) نصب کنید."
        rows = [[B(("✅ " if cfg["color"] == k else "") + t, callback_data=f"a:col:{k}")] for k, t in COLORS.items()]
        return ("🎨 <b>ظاهر ربات</b>\n\nرنگ همه‌ی دکمه‌های ربات را انتخاب کنید. در حالت ترکیبی هیچ دکمه‌ای "
                "هم‌رنگ دکمه‌ی چپ، بالا یا پایین خود نیست.\nℹ️ فقط در نسخه‌های جدید تلگرام (بعد از ۹ فوریه ۲۰۲۶) دیده می‌شود."
                + warn, KB(rows + [back("a:menu")]))
    if op == "emo":
        p, nav = pager(len(BTN_KEYS), p, "a:emo", EMO_PAGE)
        rows = [[B("🆔 حالت: ایموجی با آیدی" if cfg["emo_on"] else "🙂 حالت: ایموجی عادی", callback_data="a:emt")]]
        rows += grid([[B(f"{t} {'✅' if k in cfg['emo'] else '➖'}", callback_data=f"a:ek:{k}")]
                      for k, t in BTN_KEYS[p * EMO_PAGE:(p + 1) * EMO_PAGE]])
        return ("💎 <b>افزودن ایموجی پرمیوم به دکمه‌ها</b>\n\nدکمه را انتخاب و آیدی عددی ایموجی را بفرستید.\n"
                "🆔 حالت «با آیدی»: ایموجی پرمیوم جایگزین ایموجی پیش‌فرض همان دکمه می‌شود (دکمه‌ی بدون آیدی، ایموجی عادی را نگه می‌دارد).\n"
                "🙂 حالت «عادی»: همه‌ی دکمه‌ها ایموجی پیش‌فرض ربات را دارند.\n"
                "⚠️ فقط برای رباتی که یوزرنیم اضافه از Fragment دارد یا مالک ربات Premium است کار می‌کند.",
                KB(rows + [nav, back("a:menu")]))
    if op == "ek":
        cur = cfg["emo"].get(rest)
        rows = ([[B("🗑 حذف آیدی", callback_data=f"a:er:{rest}")]] if cur else []) + [back("a:emo:0")]
        return (f"💎 <b>{html.escape(BTN_LABEL.get(rest, rest))}</b>\n\nآیدی فعلی: "
                + (f"<code>{cur}</code>" if cur else "—")
                + "\n\nآیدی ایموجی پرمیوم را بفرستید، مثل <code>[4938458868452688874]</code> (کروشه اختیاری).", KB(rows))
    if op == "acl":
        items = acl_items()
        p, nav = pager(len(items), p, "a:acl")
        rows = [[B("➕ افزودن", callback_data="a:aadd"), B("➖ حذف چندتایی", callback_data="a:adel")]]
        rows += [r for fn in ADMIN_ROWS["acl"] for r in fn()]
        rows += [[B("❌ " + acl_label(k), callback_data=f"a:cf:rm:{k}")] for k in items[p * PAGE:(p + 1) * PAGE]]
        return (f"👥 <b>کاربران مجاز</b> ({len(a['ids'])} آیدی، {len(a['names'])} یوزرنیم در انتظار)\n\n"
                "روی هر مورد بزنید تا حذف شود.", KB(rows + [nav, back("a:menu")]))
    if op in ("aadd", "adel"):
        return (("➕ <b>افزودن به لیست مجاز</b>" if op == "aadd" else "➖ <b>حذف از لیست مجاز</b>")
                + "\n\nآیدی عددی یا یوزرنیم را بفرستید؛ چند مورد را با فاصله، خط جدید یا کاما جدا کنید.",
                KB([back("a:acl:0")]))
    if op == "mon":
        ss = all_sessions()
        lines = html.escape("\n".join(sess_label(u) for u in ss[:15]) or "—")
        rows = [[B("🔌 سشن‌ها", callback_data="a:ses:0"), B("🚫 بن‌شده‌ها", callback_data="a:bl:0")],
                [B("🔄 تازه‌سازی", callback_data="a:mon")], back("a:menu")]
        return (f"📊 <b>مانیتورینگ</b>\n\n👥 مجاز: {len(a['ids'])} (+{len(a['names'])} یوزرنیم در انتظار)\n"
                f"🚫 بن‌شده: {len(a['ban'])}\n🔌 سشن فعال: {sum(1 for u in ss if u in READY)} از {len(ss)}\n\n{lines}", KB(rows))
    if op == "ses":
        ss = all_sessions()
        p, nav = pager(len(ss), p, "a:ses")
        rows = [[B(sess_label(u), callback_data=f"a:sd:{u}")] for u in ss[p * PAGE:(p + 1) * PAGE]]
        return (f"🔌 <b>سشن‌ها ({len(ss)})</b>\n\n✅ فعال | ⏸ متوقف | 🔑 در حال ورود | 🚫 بن‌شده",
                KB(rows + [nav, back("a:mon")]))
    if op == "sd":
        uid = p
        meta = user_meta(uid)
        state = "فعال" if uid in READY else "در حال ورود" if uid in LSD else "متوقف"
        rows = []
        if uid in READY:
            rows.append([B("⏹ توقف", callback_data=f"a:cf:stop:{uid}")])
        elif allowed(uid) and has_session_file(uid):
            rows.append([B("▶️ شروع", callback_data=f"a:do:start:{uid}")])
        rows.append([B("🗑 حذف سشن", callback_data=f"a:cf:del:{uid}")])
        if banned(uid):
            rows.append([B("✅ رفع بن", callback_data=f"a:do:unban:{uid}")])
        elif not is_admin(uid):
            rows.append([B("🚫 بن دائم", callback_data=f"a:cf:ban:{uid}")])
        un = f"@{meta['username']}" if meta.get("username") else "—"
        return (f"👤 <b>سشن {uid}</b>\n\nنام: {html.escape(meta.get('name') or '—')}\nیوزرنیم: {html.escape(un)}\n"
                f"اکانت: {meta.get('acct', '—')}\nوضعیت: {state}\nمجاز: {tick(allowed(uid))}\n"
                f"بن: {tick(banned(uid))}", KB(rows + [back("a:ses:0")]))
    if op == "bl":
        p, nav = pager(len(a["ban"]), p, "a:bl")
        rows = [[B(f"✅ رفع بن {u}", callback_data=f"a:do:ubl:{u}")] for u in a["ban"][p * PAGE:(p + 1) * PAGE]]
        return (f"🚫 <b>بن‌شده‌ها ({len(a['ban'])})</b>" + ("" if a["ban"] else "\n\nخالی است."), KB(rows + [nav, back("a:mon")]))
    if op == "cf":
        act, _, arg = rest.partition(":")
        msg = {"stop": "⏹ سشن متوقف شود؟ (فایل سشن حفظ می‌شود)",
               "del": "🗑 سشن به‌طور کامل حذف شود؟ اکانت از سشن خارج و فایل سشن و تنظیمات کاربر پاک می‌شود. غیرقابل بازگشت!",
               "ban": "🚫 کاربر برای همیشه بن شود؟ سشن متوقف و دسترسی قطع می‌شود.",
               "rm": "➖ از لیست مجاز حذف شود؟ سشن فعالش متوقف می‌شود."}.get(act, "⚠️ مطمئن هستید؟")
        target = acl_label(arg) if act == "rm" and arg else arg
        cancel = "a:acl:0" if act == "rm" else f"a:sd:{arg}"
        return (f"⚠️ <b>تأیید</b>\n\n{html.escape(target)}\n{msg}",
                KB([[B("✅ بله", callback_data=f"a:do:{act}:{arg}"), B("❌ خیر", callback_data=cancel)]]))
    if op == "brandv":
        on = cfg["brand"]
        return (f"🏷 <b>متن سازنده/برند</b> — {tick(on)}\n\nروشن: نام ربات ({NAME}) و پشتیبانی ({SUPPORT}) در متن‌ها، پنل و دکمه‌ی "
                "«پشتیبانی» نمایش داده می‌شود.\nخاموش: ربات با نام «ربات» و بدون نام سازنده کار می‌کند.",
                KB([[B("🔴 خاموش کردن" if on else "🟢 روشن کردن", callback_data="a:brandt")], back("a:menu")]))
    if op in ADMIN_VIEWS:
        return ADMIN_VIEWS[op](rest, p)
    rows = [
        [B("🎨 ظاهر ربات", callback_data="a:look")],
        [B("💎 افزودن ایموجی پرمیوم", callback_data="a:emo:0")],
        [B("🏷 متن سازنده/برند", callback_data="a:brandv")],
        [B("👥 دسترسی‌ها", callback_data="a:acl:0"), B("📊 مانیتورینگ", callback_data="a:mon")],
        [B("🔌 سشن‌ها", callback_data="a:ses:0"), B("🚫 بن‌شده‌ها", callback_data="a:bl:0")],
    ]
    rows += [r for fn in ADMIN_ROWS["menu"] for r in fn()]
    return ("🛠 <b>پنل ادمین</b>\n\nتنظیمات سراسری (روی همه‌ی کاربران اثر دارد).", KB(grid(rows, fill=lambda: REFRESH("a:menu")) + [back("m:main")]))

async def admin_do(act, arg):
    a = acl()
    if act == "rm":
        if arg[:1] == "i" and arg[1:].isdigit() and int(arg[1:]) in a["ids"]:
            i = int(arg[1:])
            a["ids"].remove(i)
            a["un"].pop(str(i), None)
            sync_acl()
            save_data()
            await scoped(i, stop_session, i)
        elif arg[:1] == "n" and arg[1:] in a["names"]:
            a["names"].remove(arg[1:])
            save_data()
        return "➖ حذف شد", "acl:0"
    uid = int(arg) if arg.isdigit() else 0
    if not uid:
        return "⚠️", "ses:0"
    if act == "stop":
        await scoped(uid, stop_session, uid)
        return "⏹ متوقف شد", f"sd:{uid}"
    if act == "start":
        if not allowed(uid):
            return "⛔ دسترسی ندارد", f"sd:{uid}"
        await run_hooks("explicit", uid)
        return ("▶️ شروع شد" if await scoped(uid, start_session, uid) else "❌ شروع نشد"), f"sd:{uid}"
    if act == "del":
        await scoped(uid, erase_session, uid, True)
        return "🗑 حذف شد", "ses:0"
    if act == "ban":
        if is_admin(uid):
            return "⛔ ادمین قابل بن نیست", f"sd:{uid}"
        if uid not in a["ban"]:
            a["ban"].append(uid)
            sync_acl()
            save_data()
        await scoped(uid, stop_session, uid)
        return "🚫 بن شد", f"sd:{uid}"
    if act in ("unban", "ubl"):
        if uid in a["ban"]:
            a["ban"].remove(uid)
            sync_acl()
            save_data()
        return "✅ رفع بن شد", "bl:0" if act == "ubl" else f"sd:{uid}"
    return "⚠️", "ses:0"

async def admin_cb(q, arg):
    uid, cfg = CUR.get(), D["cfg"]
    if not is_admin(uid) or not PVC.get():
        return await rpc(q.answer, "⛔", show_alert=True)
    AW.pop(uid, None)
    op, _, rest = arg.partition(":")
    view, note = arg, ""
    if op == "col":
        if rest in COLORS:
            cfg["color"] = rest
            save_data()
        view = "look"
    elif op in ("brand", "brandt"):
        cfg["brand"] = not cfg["brand"]
        save_data()
        view = "menu" if op == "brand" else "brandv"
    elif op == "emt":
        cfg["emo_on"] = not cfg["emo_on"]
        save_data()
        view = "emo:0"
    elif op == "ek":
        if rest in BTN_LABEL:
            AW[uid] = {"mode": "emo", "key": rest}
        else:
            view = "emo:0"
    elif op == "er":
        cfg["emo"].pop(rest, None)
        save_data()
        view = "emo:0"
    elif op in ("aadd", "adel"):
        AW[uid] = {"mode": op}
    elif op == "do":
        act, _, a2 = rest.partition(":")
        note, view = await admin_do(act, a2)
    elif op in ADMIN_CBS:
        view, note = await ADMIN_CBS[op](q, rest)
    await show(q, lambda: admin_view(view), note)

def parse_entries(text):
    ids, names, bad = [], [], []
    for t in re.split(r"[\s,;،]+", text.translate(FA_DIGITS)):
        if not t:
            continue
        n = re.sub(r"(?i)^(?:https?://)?t\.me/", "", t).lstrip("@").lower()
        if re.fullmatch(r"\d{1,13}", t, re.ASCII) and int(t) > 0:
            ids.append(int(t))
        elif re.fullmatch(r"[a-z][a-z0-9_]{3,31}", n):
            names.append(n)
        else:
            bad.append(t)
    return list(dict.fromkeys(ids)), list(dict.fromkeys(names)), list(dict.fromkeys(bad))

async def lookup(name):
    try:
        u = await bot.get_users(name)
        return None if u.is_bot else u.id
    except Exception:
        return None

def summary(*pairs):
    return "\n".join(f"{t}: {len(v)} — " + html.escape(" ".join(v[:30])) for t, v in pairs if v) or "ℹ️ تغییری نبود."

async def add_entries(ids, names):
    a, dup, pend, added = acl(), [], [], []
    for n in names:
        i = await lookup(n)
        if i:
            ids.append(i)
            a["un"][str(i)] = n
        elif n in a["names"]:
            dup.append("@" + n)
        else:
            a["names"].append(n)
            pend.append("@" + n)
    for i in dict.fromkeys(ids):
        if is_admin(i) or i in a["ids"]:
            dup.append(str(i))
        else:
            a["ids"].append(i)
            added.append(str(i))
    sync_acl()
    save_data()
    blocked = [i for i in added if banned(int(i))]
    return summary(("✅ اضافه شد", added), ("♻️ تکراری", dup), ("⏳ یوزرنیم در انتظار اولین پیام", pend),
                   ("🚫 بن‌شده (تا رفع بن دسترسی ندارد)", blocked))

async def del_entries(ids, names):
    a, gone, miss = acl(), [], []
    for n in names:
        hit = [int(k) for k, v in a["un"].items() if v == n and int(k) in a["ids"]]
        if n in a["names"]:
            a["names"].remove(n)
            gone.append("@" + n)
        elif hit:
            ids.extend(hit)
        else:
            miss.append("@" + n)
    for i in dict.fromkeys(ids):
        if i in a["ids"]:
            a["ids"].remove(i)
            a["un"].pop(str(i), None)
            gone.append(str(i))
            sync_acl()
            await scoped(i, stop_session, i)
        else:
            miss.append(str(i))
    sync_acl()
    save_data()
    return summary(("➖ حذف شد", gone), ("❓ یافت نشد", miss))

async def admin_input(m):
    aid = CUR.get()
    st, text = AW[aid], m.text or ""
    if st["mode"] in ADMIN_INPUTS:
        return await ADMIN_INPUTS[st["mode"]](m, st, text)
    if st["mode"] == "emo":
        if text.strip().lower() in ("حذف", "-", "0", "remove", "delete"):
            D["cfg"]["emo"].pop(st["key"], None)
            note = "🗑 حذف شد."
        else:
            cid = parse_id(text)
            if not cid:
                return await rpc(m.reply_text, "❌ آیدی نامعتبر است. مثال: <code>[4938458868452688874]</code>",
                                 parse_mode=ParseMode.HTML)
            D["cfg"]["emo"][st["key"]] = cid
            note = "✅ ثبت شد."
        save_data()
        AW.pop(aid, None)

        def make():
            t, kb = admin_view("emo:0")
            return f"{note}\n\n{t}", kb
        return await put(m, make)
    ids, names, bad = parse_entries(text)
    if not (ids or names or bad):
        return
    res = await (add_entries if st["mode"] == "aadd" else del_entries)(ids, names)
    if bad:
        res += "\n⚠️ نامعتبر: " + html.escape(" ".join(bad[:20]))
    await put(m, lambda: (res + "\n\nمورد دیگری بفرستید یا بازگردید.",
                          KB([[InlineKeyboardButton("🔙 بازگشت", callback_data="a:acl:0")]])))

def touch(u):
    if not u:
        return
    a, un, ch = acl(), (u.username or "").lower(), False
    if un and a["names"] and un in a["names"]:
        a["names"].remove(un)
        if u.id not in ACL_IDS:
            a["ids"].append(u.id)
            sync_acl()
        ch = True
    if un and u.id in ACL_IDS and a["un"].get(str(u.id)) != un:
        a["un"][str(u.id)] = un
        ch = True
    if ch:
        sync_acl()
        save_data()

RATE = {}
RATE_WINDOW = 10.0
RATE_MAX = 30

def throttled(uid):
    if is_admin(uid):
        return False
    now = time.monotonic()
    w = RATE.get(uid)
    if w is None or now - w[0] > RATE_WINDOW:
        if len(RATE) > 5000:
            for k in [k for k, v in RATE.items() if now - v[0] > RATE_WINDOW]:
                RATE.pop(k, None)
        RATE[uid] = [now, 1]
        return False
    w[1] += 1
    return w[1] > RATE_MAX

@bot.on_message(group=-100)
async def gate_msg(c, m):
    u = m.from_user
    if not u:
        raise StopPropagation
    uid = resolve(u.id)
    if DEMO_HOOK and demo_on() and not is_admin(uid):
        try:
            await DEMO_HOOK["msg"](c, m)
        except StopPropagation:
            raise
        except Exception:
            log.exception("demo msg")
        raise StopPropagation
    touch(u)
    head = (m.text or "").split(maxsplit=1)
    if m.chat and m.chat.type == ChatType.PRIVATE and head and head[0].split("@")[0] == "/start":
        for fn in START_HOOKS:
            try:
                await fn(m, uid, head[1] if len(head) > 1 else "")
            except Exception:
                log.exception("start hook")
    if allowed(uid):
        if throttled(uid):
            raise StopPropagation
        CUR.set(uid)
        PVC.set(False)
        return
    if m.chat and m.chat.type == ChatType.PRIVATE and head and head[0].split("@")[0] == "/start":
        await rpc(m.reply_text, "⛔ دسترسی شما به این ربات مسدود شده است." if banned(uid) else
                  "🔒 این ربات خصوصی است." + (f"\n👨‍💻 سازنده: {SUPPORT}" if brand() else ""))
    raise StopPropagation

@bot.on_callback_query(group=-100)
async def gate_cb(c, q):
    uid = resolve(q.from_user.id)
    if DEMO_HOOK and demo_on() and not is_admin(uid):
        try:
            await DEMO_HOOK["cb"](c, q)
        except StopPropagation:
            raise
        except Exception:
            log.exception("demo cb")
        raise StopPropagation
    touch(q.from_user)
    if allowed(uid):
        if throttled(uid):
            await rpc(q.answer, "⏳ آهسته‌تر")
            raise StopPropagation
        CUR.set(uid)
        PVC.set(False)
        ICONS.set(not q.inline_message_id)
        if is_admin(uid) and not (q.data or "").startswith("a:"):
            AW.pop(uid, None)
        for fn in CLICK_HOOKS:
            try:
                fn(q, uid)
            except Exception:
                log.exception("click hook")
        return
    await rpc(q.answer, "⛔ این پنل برای شما نیست", show_alert=True)
    raise StopPropagation

@bot.on_inline_query(group=-100)
async def gate_inline(c, q):
    uid = resolve(q.from_user.id)
    if DEMO_HOOK and demo_on() and not is_admin(uid):
        await rpc(q.answer, [], cache_time=0, is_personal=True)
        raise StopPropagation
    touch(q.from_user)
    if allowed(uid):
        CUR.set(uid)
        PVC.set(False)
        return
    await rpc(q.answer, [], cache_time=0, is_personal=True)
    raise StopPropagation

@bot.on_inline_query()
async def on_inline(c, q):
    CUR.set(resolve(q.from_user.id))
    text = (q.query or "").strip()
    mt = re.fullmatch(r"pe ([0-9a-f]{8})", text)
    if mt:
        item = PENDING.get(mt.group(1))
        if not item or item[3] != CUR.get():
            return await rpc(q.answer, [], cache_time=0, is_personal=True)
        res = InlineQueryResultArticle(
            id=f"pe_{mt.group(1)}", title="✨ ایموجی پرمیوم",
            input_message_content=InputTextMessageContent(item[1], parse_mode=ParseMode.HTML),
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(".", callback_data="noop")]]))
        return await rpc(q.answer, [res], cache_time=0, is_personal=True)
    if text != "panel":
        return await rpc(q.answer, [], cache_time=0, is_personal=True)

    def build():
        return no_icons(lambda: ([InlineQueryResultArticle(
            id="panel", title=f"🎛 پنل {bn()}", description="مدیریت ساعت، فرمت، ایموجی، ریکشن و ابزارها",
            input_message_content=InputTextMessageContent(panel_text(), parse_mode=ParseMode.HTML),
            reply_markup=kb_main())],))
    await attempt(build, lambda r: rpc(q.answer, r, cache_time=0, is_personal=True))

@bot.on_chosen_inline_result()
async def on_chosen(c, r):
    if not r.inline_message_id:
        return
    if not r.result_id.startswith("pe_"):
        return
    item = PENDING.pop(r.result_id[3:], None)
    if not item:
        return
    for _ in range(3):
        try:
            await edit_inline(c, r.inline_message_id, item[0], item[4])
            return
        except Exception as e:
            log.warning("chosen edit failed: %s", e)
            await asyncio.sleep(0.8)

LOGIN_TTL = 1800
IDLE_CLIENT_TTL = 600
DEAD_AUTH = {"AuthKeyUnregistered", "AuthKeyInvalid", "AuthKeyDuplicated", "SessionRevoked",
             "SessionExpired", "UserDeactivated", "UserDeactivatedBan"}
_ULOCKS = {}
_SLOCKS = {}

def ulock(uid):
    return _ULOCKS.setdefault(uid, asyncio.Lock())

def slock(uid):
    return _SLOCKS.setdefault(uid, asyncio.Lock())

def ls(uid):
    L = LSD.get(uid)
    if L is None:
        L = LSD[uid] = {"step": None, "phone": None, "hash": None, "code": ""}
    L["t"] = time.time()
    return L

def kb_numpad():
    B = InlineKeyboardButton
    k = lambda d: B(d, callback_data=f"c:{d}")
    return KB([
        [k("1"), k("2"), k("3")], [k("4"), k("5"), k("6")], [k("7"), k("8"), k("9")],
        [B("⌫ پاک", callback_data="c:del"), k("0"), B("✅ ارسال", callback_data="c:send")],
        [B("🔙 انصراف", callback_data="c:cancel")],
    ])

def code_text(code):
    slots = list(code) + ["⚪"] * max(0, 5 - len(code))
    return (f"🔢 <b>کد تأیید را با دکمه‌ها وارد کنید</b>\n\n<code>{'.'.join(slots)}</code>\n\n"
            f"📱 کد در چت «Telegram» اکانت شما آمده است ({len(code)} رقم)")

def reset_login(uid):
    LSD.pop(uid, None)

async def close_client(cl):
    try:
        if getattr(cl, "is_initialized", False):
            await cl.stop()
        else:
            await cl.disconnect()
    except Exception:
        try:
            await cl.disconnect()
        except Exception:
            pass

async def drop_client(uid):
    if uid in READY:
        return
    cl = UC.pop(uid, None)
    if cl:
        await close_client(cl)

async def open_client(uid):
    async with ulock(uid):
        cl = UC.get(uid)
        if cl is None:
            cl = UC[uid] = mk_client(uid)
        cl.touched = time.time()
        try:
            if not cl.is_connected:
                await cl.connect()
            return cl, bool(await cl.storage.user_id())
        except Exception as e:
            log.warning("connect failed: %s", e)
            if UC.get(uid) is cl:
                UC.pop(uid, None)
            await close_client(cl)
            return None, False

def drop_session_files(uid):
    for sfx in (".session", ".session-journal"):
        try:
            os.remove(sess_name(uid) + sfx)
        except OSError:
            pass

async def janitor():
    while True:
        await asyncio.sleep(120)
        try:
            now = time.time()
            for uid, L in list(LSD.items()):
                if uid not in READY and now - L.get("t", now) > LOGIN_TTL:
                    LSD.pop(uid, None)
            for uid, cl in list(UC.items()):
                if uid in READY or uid in LSD or slock(uid).locked() or ulock(uid).locked():
                    continue
                if now - getattr(cl, "touched", now) < IDLE_CLIENT_TTL:
                    continue
                if UC.get(uid) is cl:
                    UC.pop(uid, None)
                await close_client(cl)
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("janitor failed")

async def go_live(uid):
    cl = UC[uid]
    await cl.disconnect()
    await cl.start()
    await on_user_ready(uid)

async def start_session(uid):
    async with slock(uid):
        if uid in READY:
            return True
        for fn in START_GUARDS:
            try:
                if not await fn(uid):
                    return False
            except Exception as e:
                log.warning("start guard failed: %s", e)
        cl, authed = await open_client(uid)
        if not (cl and authed):
            return False
        try:
            await go_live(uid)
        except Exception as e:
            log.warning("session start failed: %s", e)
            dead = type(e).__name__ in DEAD_AUTH
            await stop_session(uid)
            if dead:
                drop_session_files(uid)
            return False
        return True

async def stop_session(uid):
    await run_hooks("stop", uid)
    await clock_stop_task()
    cl = UC.pop(uid, None)
    READY.discard(uid)
    LSD.pop(uid, None)
    for k in [k for k, v in ACCT.items() if v == uid]:
        ACCT.pop(k, None)
    ERE.pop(uid, None)
    PREM.pop(uid, None)
    if cl:
        await close_client(cl)

async def erase_session(uid, settings):
    cl = UC.get(uid)
    if cl and uid in READY:
        try:
            if S()["clock"]["on"]:
                await set_clock(False)
            await cl.log_out()
        except Exception as e:
            log.warning("logout failed: %s", e)
    await stop_session(uid)
    drop_session_files(uid)
    if settings:
        D["users"].pop(str(uid), None)
        await run_hooks("erase", uid)
    save_data()

async def on_user_ready(uid):
    me = await UC[uid].get_me()
    READY.add(uid)
    if me.id != uid and not (explicit(me.id) or (public() and (has_session_file(me.id) or str(me.id) in D["users"]))):
        ACCT[me.id] = uid
    PREM[uid] = (bool(getattr(me, "is_premium", False)), time.time())
    S()["meta"].update(name=me.first_name or "", username=me.username or "", acct=me.id)
    save_data()
    rebuild_emoji_re()
    if S()["clock"]["on"]:
        await clock_restart()
    await run_hooks("ready", uid)
    print(f"✅ {NAME} فعال شد — اکانت: {me.first_name} ({me.id})")

async def finish_login(chat_id):
    uid = CUR.get()
    ls(uid)["step"] = "live"
    try:
        async with slock(uid):
            await go_live(uid)
    except Exception as e:
        log.warning("login finish failed: %s", e)
        await stop_session(uid)
        return await rpc(bot.send_message, chat_id, f"❌ خطا: {html.escape(str(e))[:150]}\n\nدوباره /start بزنید.",
                         parse_mode=ParseMode.HTML)
    reset_login(uid)
    await rpc(bot.send_message, chat_id, "✅ <b>لاگین انجام شد!</b>\n\nحالا در هر چتی بنویسید "
                                         "<code>.پنل</code>" + sup(),
              parse_mode=ParseMode.HTML)

def norm_phone(t):
    t = t.translate(FA_DIGITS).strip().replace(" ", "").replace("-", "")
    if t.startswith("09") and len(t) == 11:
        t = "+98" + t[1:]
    elif t.startswith("00"):
        t = "+" + t[2:]
    elif t and t[0].isdigit():
        t = "+" + t
    return t

def err_text(e):
    return html.escape(str(e))[:150]

async def submit_phone(m):
    uid = CUR.get()
    phone = norm_phone(m.text)
    cl = UC.get(uid)
    if cl is None:
        reset_login(uid)
        return await rpc(m.reply_text, "⌛ نشست ورود منقضی شد. دوباره /start بزنید.")
    cl.touched = time.time()
    try:
        sent = await cl.send_code(phone)
    except PhoneNumberInvalid:
        return await rpc(m.reply_text, "❌ شماره نامعتبر است. با کد کشور بفرستید، مثل +98912...")
    except FloodWait as e:
        return await rpc(m.reply_text, f"⏳ تلگرام محدود کرده؛ {e.value} ثانیه بعد دوباره امتحان کنید.")
    except Exception as e:
        return await rpc(m.reply_text, f"❌ خطا: {err_text(e)}", parse_mode=ParseMode.HTML)
    ls(uid).update(step="code", phone=phone, hash=sent.phone_code_hash, code="")
    await put(m, lambda: (code_text(""), kb_numpad()))

async def submit_code(q):
    uid, L = CUR.get(), ls(CUR.get())
    cl = UC.get(uid)
    if cl is None or not L.get("phone"):
        reset_login(uid)
        return await put(q, P("⌛ نشست ورود منقضی شد. دوباره /start بزنید."))
    cl.touched = time.time()
    try:
        await cl.sign_in(L["phone"], L["hash"], L["code"])
    except SessionPasswordNeeded:
        L.update(step="password", code="")
        return await put(q, P("🔒 رمز <b>تأیید دومرحله‌ای</b> را به‌صورت متن بفرستید (بعد از خواندن، پیامش پاک می‌شود):"))
    except PhoneCodeInvalid:
        L["code"] = ""
        return await put(q, lambda: ("❌ کد اشتباه بود.\n\n" + code_text(""), kb_numpad()))
    except PhoneCodeExpired:
        reset_login(uid)
        await drop_client(uid)
        return await put(q, P("⌛ کد منقضی شد. دوباره /start بزنید."))
    except Exception as e:
        reset_login(uid)
        await drop_client(uid)
        return await put(q, P(f"❌ خطا: {err_text(e)}\n\nدوباره /start بزنید."))
    await put(q, P("⏳ در حال راه‌اندازی ..."))
    await finish_login(q.message.chat.id)

async def submit_password(m):
    uid, pw = CUR.get(), m.text
    try:
        await m.delete()
    except Exception:
        pass
    cl = UC.get(uid)
    if cl is None:
        reset_login(uid)
        return await rpc(bot.send_message, m.chat.id, "⌛ نشست ورود منقضی شد. دوباره /start بزنید.")
    cl.touched = time.time()
    try:
        await cl.check_password(pw)
    except PasswordHashInvalid:
        return await rpc(bot.send_message, m.chat.id, "❌ رمز اشتباه است؛ دوباره بفرستید.")
    except Exception as e:
        reset_login(uid)
        await drop_client(uid)
        return await rpc(bot.send_message, m.chat.id, f"❌ خطا: {err_text(e)}\n\nدوباره /start بزنید.",
                         parse_mode=ParseMode.HTML)
    await finish_login(m.chat.id)

PACK_RE = re.compile(r"(?i)(?:(?:https?://)?(?:t|telegram)\.me/addemoji/|tg://addemoji\?set=)([A-Za-z0-9_]+)")

async def pack_emojis(name):
    for _ in range(2):
        try:
            r = await bot.invoke(raw.functions.messages.GetStickerSet(
                stickerset=raw.types.InputStickerSetShortName(short_name=name), hash=0))
            break
        except FloodWait as e:
            await asyncio.sleep(min(e.value, 30) + 1)
        except Exception as e:
            log.warning("sticker set failed: %s", e)
            return None, "invalid"
    else:
        return None, "invalid"
    if not getattr(r.set, "emojis", False):
        return None, "kind"
    out = []
    for d in r.documents:
        alt = next((x.alt for x in d.attributes if isinstance(x, raw.types.DocumentAttributeCustomEmoji)), "")
        out.append((alt or "🔹", str(d.id)))
    return out, None

async def send_ids(m, items):
    lines = [f'{html.escape(ch)} | <emoji id="{cid}">{html.escape(ch)}</emoji> | [<code>{cid}</code>]' for ch, cid in items]
    chunks, cur, size = [], [], 0
    for ln in lines:
        if size + len(ln) + 1 > 3800:
            chunks.append("\n".join(cur))
            cur, size = [], 0
        cur.append(ln)
        size += len(ln) + 1
    chunks.append("\n".join(cur))
    chunks[0] = f"💎 <b>{len(items)} ایموجی پرمیوم</b>\n\n" + chunks[0]
    chunks[-1] += "\n\nℹ️ برای ثبت: <code>.ایموجی تنظیم 😂 [آیدی]</code>"
    for t in chunks:
        r = await rpc(m.reply_text, t, parse_mode=ParseMode.HTML)
        if r is ERR:
            await rpc(m.reply_text, re.sub(r'<emoji id="\d+">(.*?)</emoji>', r"\1", t), parse_mode=ParseMode.HTML)
        await asyncio.sleep(0.3)

async def start_screen(uid):
    if uid not in READY:
        blocked = await entry_check(uid, False)
        if blocked:
            return blocked
        if uid not in LSD and has_session_file(uid):
            await start_session(uid)
    if uid in READY:
        return PAGES["main"]
    reset_login(uid)
    return lambda: (f"👋 به <b>{bn()}</b> خوش آمدید!\n\nبرای شروع، وارد اکانت شوید." + sup(),
                    KB([[InlineKeyboardButton("📲 ورود به اکانت", callback_data="login")]]))

@bot.on_message(filters.private & filters.command("start"))
async def h_start(c, m):
    uid = CUR.get()
    PVC.set(True)
    AW.pop(uid, None)
    await run_hooks("explicit", uid)
    await put(m, await start_screen(uid))

@bot.on_message(filters.private & filters.command("logout"))
async def h_logout(c, m):
    uid = CUR.get()
    if uid not in READY:
        return await rpc(m.reply_text, "ℹ️ شما در حال حاضر وارد اکانتی نشده‌اید. برای ورود /start بزنید.")
    await erase_session(uid, False)
    await rpc(m.reply_text, "👋 از اکانت خارج شدید. برای ورود دوباره /start بزنید.")

@bot.on_message(filters.private & filters.incoming & ~filters.command(["start", "logout"]), group=1)
async def h_private(c, m):
    uid, step = CUR.get(), LSD.get(CUR.get(), {}).get("step")
    if m.text and step == "phone":
        return await submit_phone(m)
    if m.text and step == "password":
        return await submit_password(m)
    if is_admin(uid) and m.text and uid in AW:
        return await admin_input(m)
    pack = PACK_RE.search(m.text or m.caption or "")
    if pack:
        items, err = await pack_emojis(pack.group(1))
        if not items:
            return await rpc(m.reply_text, "❌ این پک، پک ایموجی پرمیوم نیست." if err == "kind"
                             else "❌ پک نامعتبر یا خالی است.")
        return await send_ids(m, items)
    pairs = custom_emojis(m)
    if pairs:
        n = register_emojis(pairs)
        if not n:
            return await rpc(m.reply_text, f"⛔ حداکثر {MAX_EMOJI} ایموجی مجاز است.")
        return await rpc(m.reply_text, f"💎 {n} ایموجی پرمیوم ثبت شد: " + html.escape(" ".join(p[0] for p in pairs)),
                         parse_mode=ParseMode.HTML)
    if m.text or m.caption:
        await rpc(m.reply_text, "ℹ️ برای ثبت ایموجی پرمیوم، پیامی که ایموجی پرمیوم دارد را برای من فوروارد کنید.")

@bot.on_callback_query()
async def on_cb(c, q):
    d, uid = q.data or "", CUR.get()
    if d == "noop":
        return await rpc(q.answer)
    PVC.set(bool(q.message and q.message.chat and q.message.chat.type == ChatType.PRIVATE))
    if d == "login" or d.startswith("c:"):
        if d == "login":
            if uid in READY:
                return await rpc(q.answer, "قبلاً لاگین شده", show_alert=True)
            await run_hooks("explicit", uid)
            blocked = await entry_check(uid, True)
            if blocked:
                await put(q, blocked)
                return await rpc(q.answer)
            cl, authed = await open_client(uid)
            if not cl:
                reset_login(uid)
                return await rpc(q.answer, "❌ اتصال برقرار نشد", show_alert=True)
            if authed and await start_session(uid):
                await put(q, P("✅ سشن قبلی فعال شد."))
                return await rpc(q.answer)
            if UC.get(uid) is None:
                cl, authed = await open_client(uid)
                if not cl:
                    reset_login(uid)
                    return await rpc(q.answer, "❌ اتصال برقرار نشد", show_alert=True)
            ls(uid).update(step="phone", code="")
            await put(q, P("📱 شماره‌ی اکانت را با کد کشور بفرستید\nمثال: <code>+989121234567</code>"))
            return await rpc(q.answer)
        L = LSD.get(uid)
        if not L or L["step"] != "code":
            return await rpc(q.answer, "ابتدا /start بزنید", show_alert=True)
        key = d[2:]
        if key == "cancel":
            reset_login(uid)
            await drop_client(uid)
            await put(q, P("❌ لغو شد. برای شروع دوباره /start بزنید."))
            return await rpc(q.answer)
        if key == "send":
            if len(L["code"]) < 5:
                return await rpc(q.answer, "کد باید حداقل ۵ رقم باشد", show_alert=True)
            await rpc(q.answer, "⏳")
            return await submit_code(q)
        if key == "del":
            L["code"] = L["code"][:-1]
        elif len(key) == 1 and key.isascii() and key.isdigit():
            L["code"] = (L["code"] + key)[:6]
        else:
            return await rpc(q.answer)
        await put(q, lambda: (code_text(L["code"]), kb_numpad()))
        return await rpc(q.answer)
    kind, _, arg = d.partition(":")
    if kind == "a":
        return await admin_cb(q, arg)
    if kind in ("m", "f", "t") and uid not in READY:
        if q.inline_message_id:
            return await rpc(q.answer, "ابتدا در ربات /start بزنید و وارد اکانت شوید", show_alert=True)
        await put(q, await start_screen(uid))
        return await rpc(q.answer)
    page = "main"
    try:
        if kind == "m" and arg in PAGES:
            page = arg
        elif kind == "f" and arg.isascii() and arg.isdigit():
            S()["clock"]["font"] = max(1, min(15, int(arg)))
            save_data()
            if S()["clock"]["on"]:
                await clock_restart()
            page = "font"
        elif kind == "t":
            if arg == "clock":
                await set_clock(not S()["clock"]["on"])
            elif arg in ("bold", "code", "quote"):
                S()["fmt"][arg] = not S()["fmt"][arg]
                page = "fmt"
            elif arg == "link":
                if not S()["fmt"]["url"]:
                    return await rpc(q.answer, "اول لینک را با .فرمت هایپرلینک @username ست کنید", show_alert=True)
                S()["fmt"]["link"] = not S()["fmt"]["link"]
                page = "fmt"
            elif arg == "lp":
                S()["fmt"]["lp"] = not S()["fmt"]["lp"]
                page = "fmt"
            elif arg == "emoji":
                S()["emoji"]["on"] = not S()["emoji"]["on"]
            elif arg == "react":
                S()["react"]["on"] = not S()["react"]["on"]
            save_data()
    except Exception as e:
        return await rpc(q.answer, f"خطا: {e}"[:190], show_alert=True)
    await show(q, PAGES[page])

START_CONCURRENCY = 6

async def notify_dead(uid):
    await rpc(bot.send_message, uid, "⚠️ نشست اکانت شما در تلگرام بسته یا منقضی شده است. برای ورود دوباره /start بزنید.")

async def boot_one(sem, uid):
    async with sem:
        try:
            ok = await scoped(uid, start_session, uid)
        except Exception as e:
            log.warning("boot failed for %s: %s", uid, e)
            return
    if not ok and not has_session_file(uid):
        await notify_dead(uid)

async def main():
    global BOT_USERNAME
    harden_files()
    await bot.start()
    harden_files()
    BOT_USERNAME = (await bot.get_me()).username
    for fn in STARTUP:
        try:
            await fn()
        except Exception:
            log.exception("startup hook")
    jan = spawn(janitor())
    boot = {ADMIN_ID} | {int(k) for k in D["users"] if k.isdigit()}
    todo = [u for u in sorted(boot) if allowed(u) and has_session_file(u)]
    sem = asyncio.Semaphore(START_CONCURRENCY)
    await asyncio.gather(*(boot_one(sem, u) for u in todo))
    if ADMIN_ID not in READY:
        print(f"⚠️ هنوز لاگین نشده‌اید. در تلگرام به @{BOT_USERNAME} بروید و /start بزنید.")
        await rpc(bot.send_message, ADMIN_ID, f"👋 {bn()} آماده است. برای ورود به اکانت /start بزنید.")
    await idle()
    jan.cancel()
    sem = asyncio.Semaphore(20)

    async def stop_one(uid):
        async with sem:
            try:
                await scoped(uid, stop_session, uid)
            except Exception as e:
                log.warning("stop failed for %s: %s", uid, e)
    await asyncio.gather(*(stop_one(u) for u in list(UC)))
    try:
        await bot.stop()
    except Exception:
        try:
            await bot.disconnect()
        except Exception:
            pass
    await flush_data()
