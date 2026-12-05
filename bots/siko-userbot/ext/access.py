import asyncio
import html
import re
import time
import core as C
from pyrogram import StopPropagation, filters
from pyrogram.enums import ChatMemberStatus as MS
from pyrogram.enums import ChatType
from pyrogram.errors import ChannelInvalid, ChannelPrivate, ChatAdminRequired, ChatIdInvalid, FloodWait, UserNotParticipant
from pyrogram.types import InlineKeyboardButton as B
from . import util
LSD_TTL = C.LOGIN_TTL
BROKEN = (ChatAdminRequired, ChannelPrivate, ChannelInvalid, ChatIdInvalid)
BOTOK = {}
MEMBER_OK = {}
MEMBER_TTL = 90
WARNED = {}

def cfg():
    return C.D["cfg"]

def jchats():
    return cfg().setdefault("join", [])

def holds(uid):
    if uid in C.READY:
        return True
    L = C.LSD.get(uid)
    if L is not None and time.time() - L.get("t", 0) < LSD_TTL:
        return True
    return bool(C.user_meta(uid)) and C.has_session_file(uid)

def used():
    return sum(1 for u in set(C.all_sessions()) | set(C.READY) | set(C.LSD) if holds(u))

def full_msg():
    txt = ("⛔ <b>ظرفیت سرور پر است</b>\n\nدر حال حاضر امکان فعال‌سازی یوزربات جدید نیست.\n"
           f"👨‍💻 لطفاً با پشتیبانی تماس بگیرید: {C.SUPPORT}")
    return lambda: (txt, C.KB([[B(f"👨‍💻 پشتیبانی {C.SUPPORT}", url=C.SUPPORT_URL)]]))

def cap_gate(uid, reserve):
    cap = int(cfg().get("cap") or 0)
    if cap <= 0 or C.is_admin(uid) or holds(uid):
        return None
    if used() >= cap:
        return full_msg()
    if reserve:
        C.ls(uid)
    return None

def warn_admin(ch):
    now = time.time()
    if now - WARNED.get(ch["id"], 0) < 21600:
        return
    WARNED[ch["id"]] = now
    C.spawn(C.rpc(C.bot.send_message, C.ADMIN_ID,
                  f"⚠️ ربات در «{html.escape(ch['t'])}» دیگر ادمین/دسترسی ندارد؛ گیت جویین اجباری برای این مورد "
                  "موقتاً نادیده گرفته می‌شود. ربات را دوباره ادمین کنید.", parse_mode=C.ParseMode.HTML))

async def member_state(chat_id, uid):
    ts = MEMBER_OK.get((chat_id, uid))
    if ts is not None and time.time() - ts < MEMBER_TTL:
        return "ok"
    r = await _member_state(chat_id, uid)
    if r == "ok":
        now = time.time()
        if len(MEMBER_OK) > 5000:
            for k in [k for k, t in MEMBER_OK.items() if now - t > MEMBER_TTL]:
                MEMBER_OK.pop(k, None)
        MEMBER_OK[(chat_id, uid)] = now
    return r

async def _member_state(chat_id, uid):
    for _ in range(3):
        try:
            cm = await C.bot.get_chat_member(chat_id, uid)
        except UserNotParticipant:
            BOTOK[chat_id] = (True, time.time())
            return "no"
        except FloodWait as e:
            await asyncio.sleep(min(e.value, 5) + 0.5)
            continue
        except BROKEN:
            BOTOK[chat_id] = (False, time.time())
            return "broken"
        except Exception as e:
            C.log.warning("member check %s: %s", chat_id, e)
            await asyncio.sleep(1)
            continue
        BOTOK[chat_id] = (True, time.time())
        st = cm.status
        if st in (MS.OWNER, MS.ADMINISTRATOR, MS.MEMBER):
            return "ok"
        if st == MS.RESTRICTED:
            return "no" if getattr(cm, "is_member", None) is False else "ok"
        return "banned" if st == MS.BANNED else "no"
    return "unsure"

async def check_all(uid):
    sem = asyncio.Semaphore(5)

    async def one(ch):
        async with sem:
            return ch, await member_state(ch["id"], uid)
    res = await asyncio.gather(*[one(c) for c in list(jchats())])
    for ch, st in res:
        if st == "broken":
            warn_admin(ch)
    return res

def prompt(res):
    L = ["🔐 <b>عضویت اجباری</b>", "",
         "برای فعال‌سازی یوزربات ابتدا در موارد زیر عضو شوید، سپس «✅ عضو شدم، بررسی» را بزنید:", ""]
    rows, unsure, banned = [], False, False
    for ch, st in res:
        ic = {"ok": "✅", "broken": "✅", "unsure": "❔", "banned": "🚫"}.get(st, "❌")
        L.append(f"{ic} {html.escape(ch['t'])}")
        unsure |= st == "unsure"
        banned |= st == "banned"
        if st in ("no", "unsure") and ch["l"]:
            rows.append([B(f"📢 عضویت در {ch['t'][:28]}", url=ch["l"])])
    if unsure:
        L += ["", "⏳ بررسی بعضی موارد موقتاً ممکن نشد؛ چند ثانیه بعد دوباره بزنید."]
    if banned:
        L += ["", f"🚫 در برخی موارد مسدود شده‌اید؛ با پشتیبانی تماس بگیرید: {C.SUPPORT}"]
    L += ["", "🔄 آخرین بررسی: " + time.strftime("%H:%M:%S")]
    rows.append([B("✅ عضو شدم، بررسی", callback_data="jn:chk")])
    txt = "\n".join(L)
    return lambda: (txt, C.KB(rows))

async def entry_gate(uid, reserve):
    r = cap_gate(uid, False)
    if r:
        return r
    if jchats():
        res = await check_all(uid)
        if any(st in ("no", "unsure", "banned") for _, st in res):
            return prompt(res)
    return cap_gate(uid, reserve)

async def on_jn(c, q):
    if not (q.data or "").startswith("jn:"):
        return
    try:
        uid = C.CUR.get()
        C.PVC.set(True)
        await C.rpc(q.answer, "⏳ در حال بررسی...")
        if uid not in C.READY and not C.is_admin(uid) and jchats():
            res = await check_all(uid)
            if any(st == "no" for _, st in res):
                await asyncio.sleep(1.5)
        await C.put(q, await C.start_screen(uid))
    except StopPropagation:
        raise
    except Exception:
        C.log.exception("join check cb")
    raise StopPropagation

C.bot.on_callback_query(filters.regex(r"^jn:"), group=-50)(on_jn)

async def add_chat(tok):
    ref = util.parse_ref(tok)
    if ref is None or (isinstance(ref, str) and ("+" in ref or "joinchat" in ref)):
        return "❌", f"{tok} — آدرس نامعتبر (یوزرنیم، لینک عمومی یا آیدی -100... بفرستید)"
    try:
        chat = await util.call(C.bot.get_chat, ref)
    except Exception as e:
        return "❌", f"{tok} — چت پیدا نشد (ربات باید عضو باشد): {util.reason(e)}"
    t = chat.title or str(chat.id)
    if chat.type not in (ChatType.CHANNEL, ChatType.SUPERGROUP, ChatType.GROUP):
        return "❌", f"{t} — فقط کانال یا گروه"
    if any(j["id"] == chat.id for j in jchats()):
        return "♻️", f"{t} — تکراری"
    try:
        bm = await util.call(C.bot.get_chat_member, chat.id, "me")
        am = await util.call(C.bot.get_chat_member, chat.id, C.CUR.get())
    except Exception as e:
        return "❌", f"{t} — بررسی ادمین ناموفق: {util.reason(e)}"
    if bm.status not in (MS.ADMINISTRATOR, MS.OWNER):
        return "❌", f"{t} — ربات ادمین نیست"
    if am.status not in (MS.ADMINISTRATOR, MS.OWNER):
        return "❌", f"{t} — شما ادمین این چت نیستید"
    link = f"https://t.me/{chat.username}" if chat.username else ""
    if not link:
        try:
            link = (await util.call(C.bot.create_chat_invite_link, chat.id, name=C.NAME)).invite_link
        except Exception:
            return "❌", f"{t} — برای چت خصوصی ربات باید دسترسی «دعوت کاربران» داشته باشد"
    jchats().append({"id": chat.id, "t": t[:60], "u": chat.username or "", "l": link})
    BOTOK[chat.id] = (True, time.time())
    C.save_data()
    return "✅", f"{t} — ثبت شد"

async def refresh_bot_status():
    for ch in list(jchats()):
        try:
            m = await util.call(C.bot.get_chat_member, ch["id"], "me")
            BOTOK[ch["id"]] = (m.status in (MS.ADMINISTRATOR, MS.OWNER), time.time())
        except Exception:
            BOTOK[ch["id"]] = (False, time.time())

def rows_acl():
    cap = int(cfg().get("cap") or 0)
    return [[B("🌐 حالت عمومی", callback_data="a:pubv")],
            [B(f"🔢 سقف مجاز تعداد یوزربات: {cap or '∞'} ({used()} فعال)", callback_data="a:cap")]]

def rows_menu():
    return [[B(f"🔐 جویین اجباری ({len(jchats())})", callback_data="a:jn:0")]]

def back(t):
    return [B("🔙 بازگشت", callback_data=t)]

def affected():
    return [u for u in sorted(set(C.READY) | set(C.LSD)) if not C.explicit(u)]

def v_pubc(rest, p):
    return (f"⚠️ <b>خاموش‌کردن حالت عمومی</b>\n\n{len(affected())} کاربر خارج از لیست مجاز در حال حاضر یوزربات فعال دارند. "
            "سشن آن‌ها متوقف می‌شود (فایل سشن حفظ می‌شود و با روشن‌شدن مجدد حالت عمومی یا افزودن به لیست مجاز دوباره فعال می‌شوند).",
            C.KB([[B("✅ بله، خاموش شود", callback_data="a:pubx"), B("❌ خیر", callback_data="a:pubv")]]))

def v_pub(rest, p):
    on = C.public()
    return (f"🌐 <b>حالت عمومی</b> — {C.tick(on)}\n\nروشن: همه می‌توانند از ربات استفاده کنند و یوزربات را برای خودشان فعال کنند "
            "(با رعایت سقف ظرفیت و جویین اجباری).\nخاموش: فقط ادمین و آیدی‌های ثبت‌شده در «👥 دسترسی‌ها» مجازند.",
            C.KB([[B("🔴 خاموش کردن" if on else "🟢 روشن کردن", callback_data="a:pubt")], back("a:acl:0")]))

def v_cap(rest, p):
    cap = int(cfg().get("cap") or 0)
    return (f"🔢 <b>سقف مجاز تعداد یوزربات</b>\n\nسقف فعلی: {cap or 'نامحدود'}\n🔌 اسلات‌های پر: {used()}\n\n"
            "عدد جدید را بفرستید (<code>0</code> = نامحدود). هر زمان قابل تغییر است؛ یوزربات‌های فعلی حفظ می‌شوند "
            "و فقط کاربران جدید محدود می‌شوند.", C.KB([back("a:acl:0")]))

def v_jn(rest, p):
    items = jchats()
    p, nav = C.pager(len(items), p, "a:jn")
    rows = [[B("➕ افزودن", callback_data="a:jnadd"), B("🔄 بررسی وضعیت ربات", callback_data="a:jnchk")]]
    for ch in items[p * C.PAGE:(p + 1) * C.PAGE]:
        bad = not BOTOK.get(ch["id"], (True, 0))[0]
        rows.append([B(("⚠️ " if bad else "") + "❌ " + ch["t"][:40], callback_data=f"a:jnrm:{ch['id']}")])
    txt = (f"🔐 <b>جویین اجباری</b> ({len(items)})\n\nکاربران برای فعال‌سازی یوزربات باید در همه‌ی موارد زیر عضو باشند "
           "(ادمین معاف است). روی هر مورد بزنید تا حذف شود.\n⚠️ = ربات در آن چت ادمین نیست (گیت آن نادیده گرفته می‌شود).")
    return txt + ("" if items else "\n\nℹ️ مورد ثبت‌شده‌ای نیست؛ گیت غیرفعال است."), C.KB(rows + [nav, back("a:menu")])

def v_jnadd(rest, p):
    return ("➕ <b>افزودن به جویین اجباری</b>\n\nیوزرنیم، لینک عمومی یا آیدی عددی (<code>-100...</code> برای چت خصوصی) را بفرستید؛ "
            "چند مورد را با فاصله یا خط جدید جدا کنید.\n\nℹ️ ربات باید در آن چت ادمین باشد و شما هم ادمین باشید؛ "
            "در غیر این صورت ثبت نمی‌شود. برای چت خصوصی ربات باید دسترسی «دعوت کاربران» هم داشته باشد.",
            C.KB([back("a:jn:0")]))

async def cb_pub(q, rest):
    if not C.public():
        cfg()["public"] = True
        C.save_data()
        return "pubv", "🌐 حالت عمومی روشن شد"
    if affected():
        return "pubc", ""
    cfg()["public"] = False
    C.save_data()
    return "pubv", "🌐 حالت عمومی خاموش شد"

async def cb_pubx(q, rest):
    cfg()["public"] = False
    C.save_data()
    ids = affected()
    for u in ids:
        await C.scoped(u, C.stop_session, u)
    return "pubv", f"🌐 خاموش شد؛ {len(ids)} سشن متوقف شد"

async def cb_cap(q, rest):
    C.AW[C.CUR.get()] = {"mode": "cap"}
    return "cap", ""

async def cb_jnadd(q, rest):
    C.AW[C.CUR.get()] = {"mode": "jnadd"}
    return "jnadd", ""

async def cb_jnrm(q, rest):
    n = len(jchats())
    cfg()["join"] = [j for j in jchats() if str(j["id"]) != rest]
    if rest.lstrip("-").isascii() and rest.lstrip("-").isdigit():
        cid = int(rest)
        BOTOK.pop(cid, None)
        for k in [k for k in MEMBER_OK if k[0] == cid]:
            MEMBER_OK.pop(k, None)
    C.save_data()
    return "jn:0", "➖ حذف شد" if len(jchats()) < n else "ℹ️ یافت نشد"

async def cb_jnchk(q, rest):
    await refresh_bot_status()
    return "jn:0", "🔄 بررسی شد"

async def in_cap(m, st, text):
    t = text.strip().translate(C.FA_DIGITS)
    if not re.fullmatch(r"\d{1,5}", t):
        return await C.rpc(m.reply_text, "❌ فقط یک عدد بفرستید (0 = نامحدود). مثال: <code>20</code>", parse_mode=C.ParseMode.HTML)
    n = int(t)
    cfg()["cap"] = n
    C.save_data()
    C.AW.pop(C.CUR.get(), None)
    note = "✅ سقف نامحدود شد." if not n else f"✅ سقف روی {n} تنظیم شد."
    if n and used() >= n:
        note += f"\n⚠️ ظرفیت پر است ({used()} فعال)؛ کاربران فعلی حفظ می‌شوند و فقط کاربران جدید مسدود می‌شوند."

    def make():
        tx, kb = C.admin_view("acl:0")
        return f"{note}\n\n{tx}", kb
    await C.put(m, make)

async def in_jnadd(m, st, text):
    toks = [t for t in re.split(r"[\s,;،]+", text.translate(C.FA_DIGITS)) if t][:30]
    if not toks:
        return
    out = []
    for t in toks:
        ic, msg = await add_chat(t)
        out.append(f"{ic} {html.escape(msg)}")
    await C.put(m, lambda: ("\n".join(out) + "\n\nچت دیگری بفرستید یا بازگردید.", C.KB([back("a:jn:0")])))

def install():
    C.ADMIN_VIEWS.update({"pubv": v_pub, "pubc": v_pubc, "cap": v_cap, "jn": v_jn, "jnadd": v_jnadd})
    C.ADMIN_CBS.update({"pub": cb_pub, "pubt": cb_pub, "pubx": cb_pubx, "cap": cb_cap, "jnadd": cb_jnadd, "jnrm": cb_jnrm, "jnchk": cb_jnchk})
    C.ADMIN_INPUTS.update({"cap": in_cap, "jnadd": in_jnadd})
    C.ADMIN_ROWS["acl"].append(rows_acl)
    C.ADMIN_ROWS["menu"].append(rows_menu)
    C.ENTRY_GATES.append(entry_gate)
