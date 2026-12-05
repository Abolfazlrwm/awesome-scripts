"""🧠 هوش مصنوعی: .چت، .ترجمه، .مدل، .منشی ai و پنل انتخاب مدل (ربات مدیریت).

Telegram glue only; the engine is in the pure `aisvc` package. Admin UI: ext/ai_admin.py.

Commands
  .چت <سوال>              پرسش و پاسخ (حافظه‌ی ۱۰ پیام؛ ریپلای روی عکس = ورودی تصویر)
  .چت جدید                پاک‌کردن حافظه‌ی گفتگو
  .ترجمه [زبان]           ریپلای روی یک پیام؛ فقط ترجمه برمی‌گردد
  .مدل [لیست|N|پیش‌فرض|فوتر روشن/خاموش]   مدل هوش مصنوعی خودتان
  .منشی ai [@کاربر|آیدی]   منشی هوشمند در این چت (در گروه: فقط همان کاربر)
  .منشی ai روشن|خاموش|وضعیت|لیست|تنظیم ...
  .منشی توقف [@کاربر]      توقف منشی هوشمند در همین چت
"""
import asyncio
import html
import os
import time
from typing import List, Optional
import core as C
from aisvc import crypto, langs, prompts, render, secai, service
from aisvc import db as aidb
from aisvc.adapters import GenRequest, Image
from aisvc.errors import AiError
from pyrogram import StopPropagation, filters
from pyrogram.enums import ChatAction, ChatType, ParseMode
from pyrogram.errors import FloodWait, MessageNotModified
from pyrogram.types import InlineKeyboardButton as B
from . import store, util
log = C.log
GENERIC = "خطا در ارتباط با سرویس هوش مصنوعی. لطفاً کمی بعد دوباره امتحان کنید یا با ادمین تماس بگیرید"
GROUP_TYPES = (ChatType.GROUP, ChatType.SUPERGROUP)
QUOTE_MAX, ERR_TTL = 3000, 15

def uid() -> int:
    return C.CUR.get()

def startup() -> None:
    """Bind the engine to the project's SQLite connection, configure key encryption and admin id."""
    crypto.configure(os.getenv("AI_SECRET") or C.BOT_TOKEN)
    aidb.use(store.con())
    service.configure(admin_id=C.ADMIN_ID, is_admin=C.is_admin)
    try:
        from aisvc import clock, limiter
        aidb.usage_prune(limiter.day_key(clock.wall() - 3 * 86400, "UTC", 0))
    except Exception as e:
        log.warning("ai usage prune failed: %s", e)

def esc(s) -> str:
    return html.escape(str(s), quote=False)

def bot_note(u: int, text: str) -> None:
    """DM via the manager bot (never shown to the people in the chat where a command was typed)."""
    C.spawn(C.rpc(C.bot.send_message, u, text, parse_mode=ParseMode.HTML))

class Status:
    START_AFTER_S = 3.0

    def __init__(self, m):
        self.m, self.ticket, self.edits, self.last = m, None, 0, None
        self.dead, self._stop, self.task = False, asyncio.Event(), None

    def attach(self, ticket) -> None:
        self.ticket = ticket

    def start(self) -> "Status":
        self.task = asyncio.get_running_loop().create_task(self._run())
        return self

    async def stop(self) -> None:
        """Always stop (awaiting any in-flight edit) before the final response is sent."""
        self._stop.set()
        if self.task:
            try:
                await self.task
            except Exception:
                pass

    async def _sleep(self, s: float) -> bool:
        try:
            await asyncio.wait_for(self._stop.wait(), s)
            return True
        except asyncio.TimeoutError:
            return False

    async def _run(self) -> None:
        if await self._sleep(self.START_AFTER_S):
            return
        i = 0
        while self.edits < render.PROGRESS_MAX_EDITS and not self.dead:
            pos = self.ticket.position() if self.ticket else 0
            if pos > 0:
                eta = self.ticket.eta_s()
                text = f"⏳ در صف پردازش: نفر {pos}" + (f" (حدود {util.fmt_dur(eta)})" if eta >= 5 else "")
            else:
                text = render.PROGRESS_FRAMES[i % len(render.PROGRESS_FRAMES)]
                i += 1
            if text != self.last:
                await self._edit(text)
            if await self._sleep(render.PROGRESS_EVERY_S):
                return

    async def _edit(self, text: str) -> None:
        try:
            await self.m.edit_text(text, parse_mode=ParseMode.HTML)
            self.last = text
            self.edits += 1
        except MessageNotModified:
            self.last = text
        except FloodWait:
            self.dead = True
        except Exception:
            self.dead = True

async def _edit_chunk(m, chunk: str) -> bool:
    for plain in (False, True):
        try:
            if plain:
                await util.call(m.edit_text, render.to_plain(chunk), parse_mode=ParseMode.DISABLED)
            else:
                await util.call(m.edit_text, chunk, parse_mode=ParseMode.HTML, **C.lp_kw(False))
            return True
        except MessageNotModified:
            return True
        except Exception as e:
            log.warning("ai edit failed (%s)%s", type(e).__name__, " [plain]" if plain else "")
    return False

async def _send_chunk(m, chunk: str, reply_to: int) -> bool:
    chunk = render.neutralize_command_prefix(chunk)
    kw = {"reply_to_message_id": reply_to}
    if getattr(m, "message_thread_id", None):
        kw["message_thread_id"] = m.message_thread_id
    for plain in (False, True):
        try:
            if plain:
                await util.call(m._client.send_message, m.chat.id, render.to_plain(chunk), parse_mode=ParseMode.DISABLED, **kw)
            else:
                await util.call(m._client.send_message, m.chat.id, chunk, parse_mode=ParseMode.HTML, **C.lp_kw(False), **kw)
            return True
        except Exception as e:
            log.warning("ai send failed (%s)%s", type(e).__name__, " [plain]" if plain else "")
    return False

async def deliver(m, body_html: str) -> None:
    chunks = render.split_message(body_html or "…")
    await _edit_chunk(m, chunks[0])
    for ch in chunks[1:]:
        await asyncio.sleep(render.CHUNK_PAUSE_S)
        await _send_chunk(m, ch, m.id)

def fail_text(u: int, e: Exception) -> str:
    """Users get the generic/kind message only; the admin additionally sees the redacted details (<= 500 chars)."""
    public = e.public if isinstance(e, AiError) else GENERIC
    out = f"⚠️ {esc(public)}"
    if C.is_admin(u):
        out += f"\n<code>{esc(service.admin_detail(e))}</code>"
    return out

def maybe_notice(u: int, res) -> None:
    n = getattr(res, "fallback_notice", None)
    if n:
        bot_note(u, n)

async def get_image(reply) -> Optional[Image]:
    p = getattr(reply, "photo", None)
    if not p:
        return None
    try:
        sizes = [(p, p.file_size or 0)] + [(t, t.file_size or 0) for t in (getattr(p, "thumbs", None) or [])]
        best = render.pick_photo_size(sizes)
        bio = await reply._client.download_media(best.file_id, in_memory=True)
        return Image(render.to_b64(bio.getvalue()), render.mime_from_name(getattr(bio, "name", None)))
    except Exception as e:
        log.warning("ai image download failed: %s", type(e).__name__)
        return None

CHAT_USAGE = ("🧠 <code>.چت سلام</code>\n<code>.چت جدید</code> ← پاک‌کردن حافظه\n"
              "ℹ️ روی عکس ریپلای کنید تا تصویر هم بررسی شود؛ روی متن ریپلای کنید تا همان متن مبنای پاسخ باشد.")

async def cmd_chat(m, a):
    u, text = uid(), a.strip()
    if text in ("جدید", "پاک", "پاکسازی", "new", "clear"):
        n = aidb.mem_clear(u)
        return await C.reply(m, "🧹 حافظه‌ی گفتگو پاک شد." if n else "ℹ️ حافظه‌ای برای پاک‌کردن نبود.", ttl=12)
    reply = await C.get_reply(m)
    image = await get_image(reply) if reply else None
    quoted = ((reply.text or reply.caption or "") if reply else "").strip()[:QUOTE_MAX]
    if not text and not image and not quoted:
        return await C.reply(m, CHAT_USAGE, ttl=40)
    if not service.LOCK.acquire(u):
        return await C.reply(m, esc(AiError(kind="locked").public), ttl=10)
    status = Status(m).start()
    try:
        user_text = text
        if quoted:
            user_text = (text or "پاسخ بده") + f"\n\n<quoted>\n{quoted}\n</quoted>"
        req = GenRequest(user_text=user_text, system=prompts.DEFAULT_SYSTEM, history=aidb.mem_load(u), image=image)
        try:
            comp = await service.complete(u, req, on_ticket=status.attach)
        except Exception as e:
            await status.stop()
            if not isinstance(e, AiError):
                log.exception("ai chat")
            return await C.reply(m, fail_text(u, e), ttl=ERR_TTL)
        aidb.mem_add(u, "user", (text or (prompts.MEMORY_PLACEHOLDER_IMAGE if image else quoted))[:prompts.MAX_USER_SAVE])
        aidb.mem_add(u, "assistant", comp.text[:prompts.MAX_ASSISTANT_SAVE])
        body = render.sanitize(comp.text)
        head = f"❓ {esc((text or '…')[:200])}\n\n"
        if aidb.user_get(u)["footer"]:
            body += "\n\n" + render.footer(comp.model_name)
        await status.stop()
        await deliver(m, head + body)
        maybe_notice(u, comp.resolution)
    finally:
        await status.stop()
        service.LOCK.release(u)

TR_USAGE = ("🌐 روی پیامِ متنی ریپلای کنید:\n<code>.ترجمه انگلیسی</code> | <code>.ترجمه فارسی</code> | "
            "<code>.ترجمه عربی</code> | <code>.ترجمه fr</code>\nℹ️ بدون زبان: متن فارسی/عربی ← انگلیسی، بقیه ← فارسی.")

async def cmd_translate(m, a):
    u = uid()
    reply = await C.get_reply(m)
    src = ((reply.text or reply.caption or "") if reply else "").strip()
    if not reply or not src:
        return await C.reply(m, TR_USAGE, ttl=25)
    try:
        lang, _ = langs.parse_translate_args(a, src)
    except ValueError:
        return await C.reply(m, "❌ زبان نامعتبر است.\n" + TR_USAGE, ttl=25)
    parts = render.split_source(src[:prompts.MAX_INPUT_CHARS])
    if parts is None:
        return await C.reply(m, "❌ متن خیلی طولانی است.", ttl=15)
    if not service.LOCK.acquire(u):
        return await C.reply(m, esc(AiError(kind="locked").public), ttl=10)
    status = Status(m).start()
    try:
        out: List[str] = []
        comp = None
        try:
            service.credits_check(u)
            for i, part in enumerate(parts):
                req = GenRequest(user_text=prompts.translation_user(part), system=prompts.translation_system(lang))
                comp = await service.complete(u, req, charge=False, on_ticket=status.attach, salt=f"tr{i}")
                out.append(comp.text.strip())
            service.credits_charge(u)
        except Exception as e:
            await status.stop()
            if not isinstance(e, AiError):
                log.exception("ai translate")
            return await C.reply(m, fail_text(u, e), ttl=ERR_TTL)
        body = esc("\n\n".join(out))
        if aidb.user_get(u)["footer"]:
            body += "\n\n" + render.footer(comp.model_name)
        await status.stop()
        await deliver(m, body)
        maybe_notice(u, comp.resolution)
    finally:
        await status.stop()
        service.LOCK.release(u)

def role_of(u: int) -> str:
    return "ادمین" if C.is_admin(u) else "کاربر"

def profile_text(u: int) -> str:
    p = service.profile(u, role_of(u))
    m = p["model"]
    model = esc(aidb.model_label(m, 80)) if m else "—"
    src = {"user": "انتخاب شما", "primary": "پیش‌فرض ربات", "first_active": "پیش‌فرض ربات", "none": ""}[p["source"]]
    lines = ["🧠 <b>مدل هوش مصنوعی</b>", "", f"🆔 <code>{u}</code> | 👤 {p['role']}",
             f"🤖 مدل فعال: <b>{model}</b>" + (f" ({src})" if src else "")]
    if p["credits"] is not None:
        lines.append(f"💳 اعتبار: <b>{p['credits']}</b>")
    lines.append(f"🧾 فوتر مدل: {C.tick(aidb.user_get(u)['footer'])}")
    return "\n".join(lines)

async def cmd_model(m, a):
    u = uid()
    w = a.split(None, 1)
    sub, rest = (w[0] if w else ""), (w[1].strip() if len(w) > 1 else "")
    if not sub:
        return await C.reply(m, profile_text(u) + "\n\n<code>.مدل لیست</code> | <code>.مدل 2</code> | "
                                                 "<code>.مدل پیش‌فرض</code> | <code>.مدل فوتر روشن</code>", ttl=40)
    if sub == "لیست":
        items = aidb.default_list()
        q = rest.lower()
        rows = [(i, d) for i, d in enumerate(items, 1) if d["provider_active"] and (not q or q in aidb.model_label(d, 200).lower())]
        if not rows:
            return await C.reply(m, "ℹ️ مدلی پیدا نشد." if items else "ℹ️ هنوز مدلی توسط ادمین تعیین نشده است.", ttl=20)
        cur = service.resolve_model(u, notify=False).model
        body = "\n".join(f"{'✅ ' if cur and d['id'] == cur['id'] else ''}{i}. {esc(aidb.model_label(d))}"
                         + (" ⭐" if d["primary"] else "") for i, d in rows[:40])
        return await C.reply(m, f"🧠 <b>مدل‌های در دسترس</b>\n\n{body}\n\nانتخاب: <code>.مدل شماره</code>", ttl=60)
    if sub in ("پیش‌فرض", "پیشفرض", "ریست", "default"):
        aidb.user_set_model(u, None)
        return await C.reply(m, "🔄 مدل شما به پیش‌فرض ربات برگشت.", ttl=15)
    if sub in ("فوتر", "footer"):
        if rest.lower() not in C.ON | C.OFF:
            return await C.reply(m, "ℹ️ <code>.مدل فوتر روشن</code> | <code>.مدل فوتر خاموش</code>", ttl=15)
        aidb.user_set_footer(u, rest.lower() in C.ON)
        return await C.reply(m, f"🧾 فوتر مدل: {C.tick(rest.lower() in C.ON)}", ttl=12)
    n = sub.translate(C.FA_DIGITS)
    items = aidb.default_list()
    if n.isdigit() and 1 <= int(n) <= len(items) and items[int(n) - 1]["provider_active"]:
        d = items[int(n) - 1]
        aidb.user_set_model(u, d["id"])
        return await C.reply(m, f"✅ مدل شما: <b>{esc(aidb.model_label(d))}</b>", ttl=15)
    await C.reply(m, "❌ شماره‌ی نامعتبر. <code>.مدل لیست</code> را ببینید.", ttl=15)

SEC = {}

class Pending:
    def __init__(self):
        self.texts: List[str] = []
        self.msg_id = 0
        self.user_id = 0
        self.task: Optional[asyncio.Task] = None
        self.running = False

def sec_state(u: int) -> dict:
    st = SEC.get(u)
    if st is None:
        chats = {}
        for r in aidb.sec_list(u):
            chats.setdefault(r["chat_id"], set()).add(r["target_id"])
        st = SEC[u] = {"on": bool(store.kget(u, "aisec_on", True)), "chats": chats,
                       "cfg": secai.settings_from_dict(store.kget(u, "aisec_cfg", {})), "mem": secai.SecMemory(),
                       "guard": secai.SecGuard(), "pend": {}}
    return st

def sec_reset_runtime(st: dict, chat_id: Optional[int] = None) -> None:
    """Pending replies and the temporary conversation memory are erased on stop / switch-off."""
    for key in [k for k in st["pend"] if chat_id is None or k[0] == chat_id]:
        p = st["pend"].pop(key)
        if p.task and not p.running:
            p.task.cancel()
    if chat_id is None:
        st["mem"].clear()
    else:
        st["mem"].clear_chat(chat_id)
        st["guard"].clear_chat(chat_id)

def old_secretary_will_answer(u: int, m) -> bool:
    """The classic Q/A secretary (untouched) answers exact matches itself; the AI then stays out of the way."""
    from . import secretary
    st = secretary.SEC.get(u) or secretary.load(u)
    if not st["on"] or not st["q"] or len(m.text) > 300:
        return False
    if m.chat.type == ChatType.PRIVATE and not st["pv"]:
        return False
    if m.chat.type in GROUP_TYPES and not st["gp"]:
        return False
    n = secretary.norm(m.text)
    return n in st["q"] and n not in st["ans"]

SEC_USAGE = ("🤖 <b>منشی هوشمند</b>\n"
             "PV: <code>.منشی ai</code>\nگروه: <code>.منشی ai @username</code> یا <code>.منشی ai 123456789</code> "
             "(یا ریپلای روی پیام همان کاربر)\n"
             "<code>.منشی ai خاموش</code> | <code>.منشی ai روشن</code> | <code>.منشی توقف</code>\n"
             "<code>.منشی ai وضعیت</code> | <code>.منشی ai لیست</code> | <code>.منشی ai تنظیمات</code>\n"
             "<code>.منشی ai تنظیم پرسونا دوستانه و کوتاه</code>\n"
             "کلیدها: پرسونا، اطلاعات، پاسخ‌نامشخص، هویت (صادق|ارجاع)، تاخیر (دو عدد)، مکث، کولداون، سقف_چت، سقف_کاربر، حافظه\n"
             "🔒 تنظیمات را ترجیحاً در «پیام‌های ذخیره‌شده» بزنید تا دیگران نبینند.")

async def resolve_target(m, arg: str):
    """-> (user_id, label) or (None, error)."""
    reply = await C.get_reply(m)
    ref = util.parse_ref(arg) if arg else None
    if ref is None and reply is not None and reply.from_user:
        u = reply.from_user
        return (None, "bot") if u.is_bot else (u.id, f"@{u.username}" if u.username else (u.first_name or str(u.id)))
    if ref is None or isinstance(ref, str) and "/" in ref:
        return None, "invalid"
    try:
        usr = await m._client.get_users(ref)
    except Exception:
        if isinstance(ref, int) and ref > 0:
            return ref, str(ref)
        return None, "invalid"
    if getattr(usr, "is_bot", False):
        return None, "bot"
    return usr.id, f"@{usr.username}" if getattr(usr, "username", None) else (usr.first_name or str(usr.id))

async def cmd_sec_ai(m, a):
    u = uid()
    st = sec_state(u)
    w = a.split(None, 1)
    sub, rest = (w[0] if w else ""), (w[1].strip() if len(w) > 1 else "")
    sl = sub.lower()
    if sl in C.ON or sl in C.OFF:
        st["on"] = sl in C.ON
        store.kset(u, "aisec_on", st["on"])
        if not st["on"]:
            sec_reset_runtime(st)
        return await C.reply(m, f"🤖 منشی هوشمند: {C.tick(st['on'])}" + ("" if st["on"] else " (چت‌های فعال حفظ شد)"), ttl=10)
    if sub in ("وضعیت", "status"):
        here = st["chats"].get(m.chat.id)
        mod = service.resolve_model(u, notify=False).model
        return await C.reply(m, f"🤖 منشی هوشمند: {C.tick(st['on'])} | این چت: {C.tick(bool(here))}\n"
                                f"مدل: {esc(aidb.model_label(mod)) if mod else '—'}", ttl=20)
    if sub == "لیست":
        rows = aidb.sec_list(u)
        body = "\n".join(f"• <code>{r['chat_id']}</code>" + (f" ← {esc(r['label'])}" if r["target_id"] else " (PV)")
                         for r in rows) or "—"
        bot_note(u, f"🤖 <b>چت‌های منشی هوشمند</b>\n\n{body}")
        return await C.reply(m, "📬 لیست در ربات مدیریت برایتان ارسال شد.", ttl=8)
    if sub in ("تنظیمات", "settings"):
        c = st["cfg"]
        bot_note(u, "⚙️ <b>تنظیمات منشی هوشمند</b>\n\n" + "\n".join(
            f"• {k}: <code>{esc(v)}</code>" for k, v in
            [("پرسونا", c.persona or "—"), ("اطلاعات مجاز", c.allowed or "—"), ("پاسخ نامشخص", c.unknown_reply),
             ("هویت", c.disclose), ("تاخیر", f"{c.delay_min:g}–{c.delay_max:g}s"), ("مکث پس از پیام شما", f"{c.owner_pause_s}s"),
             ("کولداون چت", f"{c.chat_cooldown_s}s"), ("سقف چت/ساعت", c.per_chat_hour), ("سقف کاربر/روز", c.per_user_day),
             ("حافظه", c.memory_msgs)]))
        return await C.reply(m, "📬 تنظیمات در ربات مدیریت برایتان ارسال شد.", ttl=8)
    if sub == "تنظیم":
        k = rest.split(None, 1)
        if len(k) < 2:
            return await C.reply(m, SEC_USAGE, ttl=60)
        d = dict(store.kget(u, "aisec_cfg", {}))
        ok, msg = secai.apply_setting(d, k[0], k[1])
        if ok:
            store.kset(u, "aisec_cfg", d)
            st["cfg"] = secai.settings_from_dict(d)
        return await C.reply(m, ("✅ " if ok else "❌ ") + msg, ttl=10)
    if sub in ("حذف", "توقف"):
        return await stop_chat(m, rest)
    ty = m.chat.type
    if ty == ChatType.PRIVATE:
        target, label = 0, ""
    elif ty in GROUP_TYPES:
        target, label = await resolve_target(m, a.strip())
        if target is None:
            msg = {"bot": "❌ ربات‌ها قابل انتخاب نیستند."}.get(label, "ℹ️ در گروه باید کاربر هدف را بدهید:\n"
                  "<code>.منشی ai @username</code> یا <code>.منشی ai 123456789</code> (یا ریپلای روی پیام او)")
            return await C.reply(m, msg, ttl=20)
        if target == u:
            return await C.reply(m, "❌ نمی‌توانید خودتان را هدف قرار دهید.", ttl=12)
    else:
        return await C.reply(m, "❌ منشی هوشمند فقط در PV و گروه کار می‌کند.", ttl=12)
    aidb.sec_add(u, m.chat.id, target, label)
    st["chats"].setdefault(m.chat.id, set()).add(target)
    note = ""
    if service.resolve_model(u, notify=False).model is None:
        note = "\n⚠️ هنوز مدل فعالی تنظیم نشده؛ تا آن موقع پاسخی داده نمی‌شود."
    elif not st["on"]:
        note = "\n⚠️ کلید کلی منشی هوشمند خاموش است: <code>.منشی ai روشن</code>"
    await C.reply(m, ("🤖 منشی هوشمند در این چت فعال شد." if not target else f"🤖 منشی هوشمند فقط با {esc(label)} گفتگو می‌کند.")
                  + note, ttl=10)

async def stop_chat(m, arg: str):
    u = uid()
    st = sec_state(u)
    here = st["chats"].get(m.chat.id)
    if not here:
        return await C.reply(m, "ℹ️ منشی هوشمند در این چت فعال نیست.", ttl=10)
    if m.chat.type in GROUP_TYPES and (arg.strip() or (await C.get_reply(m))):
        target, _ = await resolve_target(m, arg.strip())
        if target is not None and target in here:
            aidb.sec_remove(u, m.chat.id, target)
            here.discard(target)
            if not here:
                st["chats"].pop(m.chat.id, None)
            sec_reset_runtime(st, m.chat.id)
            return await C.reply(m, "⏹ منشی هوشمند برای این کاربر متوقف شد.", ttl=10)
    aidb.sec_remove(u, m.chat.id)
    st["chats"].pop(m.chat.id, None)
    sec_reset_runtime(st, m.chat.id)
    await C.reply(m, "⏹ منشی هوشمند در این چت متوقف شد.", ttl=10)

async def cmd_sec_stop(m, a):
    await stop_chat(m, a.strip())

async def sec_on_outgoing(c, m):
    """The owner writing in a chat pauses the AI there for `owner_pause_s` (both must not answer at once)."""
    st = SEC.get(c.uid)
    if not st or m.chat is None or m.chat.id not in st["chats"]:
        return
    if m.text and m.text.startswith("."):
        return
    st["guard"].owner_wrote(m.chat.id, time.monotonic())

async def sec_on_incoming(c, m):
    u = c.uid
    st = SEC.get(u) or sec_state(u)
    if not st["on"] or not st["chats"] or not m.text or m.chat is None:
        return
    here = st["chats"].get(m.chat.id)
    usr = m.from_user
    if not here or not usr or usr.is_self or usr.is_bot or m.via_bot or m.outgoing:
        return
    if m.chat.type == ChatType.PRIVATE:
        if 0 not in here or usr.id != m.chat.id:
            return
    elif m.chat.type in GROUP_TYPES:
        if usr.id not in here:
            return
    else:
        return
    if m.text.startswith("/") or old_secretary_will_answer(u, m):
        return
    cfg, now = st["cfg"], time.monotonic()
    key = (m.chat.id, 0 if m.chat.type == ChatType.PRIVATE else usr.id)
    st["guard"].note_incoming(m.chat.id, now)
    p = st["pend"].setdefault(key, Pending())
    p.texts = (p.texts + [secai.shrink_in(m.text, cfg.max_in_chars)])[-4:]
    p.msg_id, p.user_id = m.id, usr.id
    if p.running:
        return
    if p.task and not p.task.done():
        p.task.cancel()
    p.task = asyncio.get_running_loop().create_task(sec_run(c, u, key, p, m.chat.id, m.chat.type != ChatType.PRIVATE))

async def sec_run(c, u: int, key, p: Pending, chat_id: int, in_group: bool) -> None:
    st = SEC.get(u)
    if not st:
        return
    cfg, guard = st["cfg"], st["guard"]
    try:
        delay = secai.delay_for(cfg)
        waited = 0.0
        while True:
            try:
                await c.send_chat_action(chat_id, ChatAction.TYPING)
            except Exception:
                pass
            step = min(4.0, delay - waited)
            if step > 0:
                await asyncio.sleep(step)
            waited += step
            if waited >= delay:
                break
        day = int(time.time() // 86400)
        why = guard.check(chat_id, p.user_id, cfg, time.monotonic(), day)
        if why:
            p.texts.clear()
            return
        p.running = True
        guard.busy.add(chat_id)
        merged = "\n".join(p.texts)
        p.texts.clear()
        msg_id = p.msg_id
        hist = [(r, prompts.wrap_msg(t) if r == "user" else t) for r, t in st["mem"].get(key)]
        owner = (C.user_meta(u) or {}).get("name") or ""
        req = GenRequest(user_text=prompts.wrap_msg(merged), system=prompts.secretary_system(
            owner, cfg.persona, cfg.allowed, cfg.disclose), history=hist)
        charge = aidb.setting_int("credits_secretary", 0) == 1
        try:
            comp = await service.complete(u, req, auto=True, charge=charge, salt=str(chat_id))
        except Exception as e:
            if not isinstance(e, AiError):
                log.warning("ai secretary: %s", type(e).__name__)
            return
        kind, text = secai.parse_output(comp.text)
        st["mem"].add(key, "user", merged, cfg.memory_msgs)
        if kind == "unsure":
            kind, text = "reply", render.neutralize_command_prefix(cfg.unknown_reply)
        if kind != "reply":
            return
        if cfg.owner_pause_s and time.monotonic() - guard.owner_active.get(chat_id, -1e9) < cfg.owner_pause_s:
            return
        kw = {"parse_mode": ParseMode.DISABLED}
        if in_group:
            kw["reply_to_message_id"] = msg_id
        try:
            await util.call(c.send_message, chat_id, text, **kw)
        except Exception as e:
            log.warning("ai secretary send: %s", type(e).__name__)
            return
        st["mem"].add(key, "assistant", text, cfg.memory_msgs)
        guard.note_reply(chat_id, p.user_id, time.monotonic(), day)
    except asyncio.CancelledError:
        raise
    except Exception:
        log.exception("ai secretary")
    finally:
        was_running = p.running
        p.running = False
        guard.busy.discard(chat_id)
        if was_running and p.texts and st["pend"].get(key) is p and st["on"]:
            p.task = asyncio.get_running_loop().create_task(sec_run(c, u, key, p, chat_id, in_group))

FILT = {}
UAW = {}
PAGE_SIZE = 5

def pager5(n: int, p: int, pre: str):
    """5 items per page (the project's C.pager uses its global page size)."""
    pages = max(1, -(-n // PAGE_SIZE))
    p = max(0, min(p, pages - 1))
    nav = ([B("◀️", callback_data=f"{pre}:{p - 1}")] if p else []) + [B(f"{p + 1}/{pages}", callback_data=f"{pre}:{p}")] \
        + ([B("▶️", callback_data=f"{pre}:{p + 1}")] if p < pages - 1 else [])
    return p, nav

def ai_page(u: int, page: int = 0):
    p = service.profile(u, role_of(u))
    m = p["model"]
    src = {"user": "انتخاب شما", "primary": "پیش‌فرض ربات", "first_active": "پیش‌فرض ربات", "none": ""}[p["source"]]
    head = (f"🧠 <b>مدل هوش مصنوعی</b>\n\n🆔 <code>{u}</code> | 👤 {p['role']}\n"
            f"🤖 مدل فعال: <b>{esc(aidb.model_label(m, 80)) if m else '—'}</b>" + (f" ({src})" if src else ""))
    if p["credits"] is not None:
        head += f"\n💳 اعتبار: <b>{p['credits']}</b>"
    q = FILT.get(u, "")
    items = [d for d in aidb.default_list() if d["provider_active"] and (not q or q.lower() in aidb.model_label(d, 200).lower())]
    pg, nav = pager5(len(items), page, "ai:p")
    rows = [[B(("✅ " if m and d["id"] == m["id"] else "") + aidb.model_label(d), callback_data=f"ai:s:{d['id']}")]
            for d in items[pg * PAGE_SIZE:(pg + 1) * PAGE_SIZE]]
    if not items:
        head += "\n\n" + ("ℹ️ مدلی با این فیلتر پیدا نشد." if q else "ℹ️ ادمین هنوز مدلی تعیین نکرده است.")
    else:
        head += f"\n\nیکی از مدل‌ها را انتخاب کنید ({len(items)} مورد)" + (f" — فیلتر: <code>{esc(q)}</code>" if q else "")
        rows.append(nav)
    foot = aidb.user_get(u)["footer"]
    rows.append([B("🔎 جستجو", callback_data="ai:q")] + ([B("✖️ حذف فیلتر", callback_data="ai:x")] if q else []))
    rows.append([B("🔄 مدل پیش‌فرض ربات", callback_data="ai:r"), B(f"🧾 فوتر: {'روشن' if foot else 'خاموش'}", callback_data="ai:f")])
    rows.append([B("🔙 بازگشت", callback_data="m:main")])
    head += "\n\n<b>دستورات</b>\n<code>.چت سوال</code> | <code>.ترجمه انگلیسی</code> (ریپلای) | <code>.منشی ai</code> | <code>.مدل</code>"
    return head, C.KB(rows)

async def on_ai_cb(c, q):
    d = q.data or ""
    u = uid()
    try:
        if u not in C.READY:
            return await C.rpc(q.answer, "ابتدا در ربات /start بزنید و وارد اکانت شوید", show_alert=True)
        _, _, rest = d.partition(":")
        op, _, arg = rest.partition(":")
        page, note = 0, ""
        if op == "p" and arg.isdigit():
            page = int(arg)
        elif op == "s" and arg.isdigit():
            mod = aidb.model_get(int(arg))
            if mod and mod["provider_active"] and aidb.default_has(mod["id"]):
                aidb.user_set_model(u, mod["id"])
                note = "✅ مدل شما تغییر کرد"
            else:
                note = "⛔ این مدل دیگر در دسترس نیست"
        elif op == "r":
            aidb.user_set_model(u, None)
            note = "🔄 پیش‌فرض ربات"
        elif op == "f":
            aidb.user_set_footer(u, not aidb.user_get(u)["footer"])
        elif op == "q":
            UAW[u] = True
            return await C.rpc(q.message.reply_text if q.message else q.answer,
                               "🔎 عبارت جستجو را بفرستید (بخشی از نام سرویس‌دهنده یا مدل):", parse_mode=ParseMode.HTML)
        elif op == "x":
            FILT.pop(u, None)
        await C.show(q, lambda: ai_page(u, page), note)
    except StopPropagation:
        raise
    except Exception as e:
        log.exception("ai panel cb")
        await C.rpc(q.answer, f"خطا: {util.reason(e)}"[:190], show_alert=True)
    raise StopPropagation

async def on_user_text(c, m):
    u = uid()
    if u in UAW and m.text and not m.text.startswith("/"):
        UAW.pop(u, None)
        t = m.text.strip()[:40]
        if t:
            FILT[u] = t
        await C.put(m, lambda: ai_page(u, 0))
        raise StopPropagation

def panel_rows():
    return [[B("🧠 مدل هوش مصنوعی", callback_data="m:ai")]]

def panel_line():
    try:
        mod = service.resolve_model(uid(), notify=False).model
        return f"🧠 مدل: {esc(aidb.model_label(mod, 40)) if mod else '—'}"
    except Exception:
        return ""

async def on_stop(u: int) -> None:
    st = SEC.pop(u, None)
    if st:
        sec_reset_runtime(st)
    FILT.pop(u, None)
    UAW.pop(u, None)

async def on_erase(u: int) -> None:
    await on_stop(u)
    aidb.purge_user(u)

def install() -> None:
    C.reg_btn(("ai:r", "مدل پیش‌فرض ربات"), ("ai:f", "فوتر پاسخ هوش مصنوعی"), ("ai:q", "جستجوی مدل"), ("ai:x", "حذف فیلتر مدل"))
    C.PAGES["ai"] = lambda: ai_page(uid())
    C.PANEL_ROWS.append(panel_rows)
    C.PANEL_LINES.append(panel_line)
    C.bot.on_callback_query(filters.regex(r"^ai:"), group=-50)(on_ai_cb)
    C.bot.on_message(filters.private & filters.text & ~filters.command(["start", "logout"]), group=0)(on_user_text)
