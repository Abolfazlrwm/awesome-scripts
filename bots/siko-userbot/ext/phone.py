import html
import re
import core as C
from pyrogram import StopPropagation, filters
from pyrogram.enums import ChatType
from pyrogram.types import InlineKeyboardButton as B
from pyrogram.types import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from . import agroup, xpdb

def enabled():
    return xpdb.get("ph_on") == "1"

def prefixes():
    return [p for p in xpdb.get("ph_pre").split(",") if p]

def norm_phone(raw):
    d = re.sub(r"\D", "", str(raw or "").translate(xpdb.FA))
    if d.startswith("00"):
        d = d[2:]
    return "+" + d if 7 <= len(d) <= 15 else None

def parse_prefixes(text):
    out, bad = [], []
    for t in re.split(r"[\s,;،]+", str(text).translate(xpdb.FA)):
        if not t:
            continue
        d = re.sub(r"\D", "", t)
        if d.startswith("00"):
            d = d[2:]
        if t.lstrip("+").isdigit() and 1 <= len(d) <= 6 and d[0] != "0":
            if "+" + d not in out:
                out.append("+" + d)
        else:
            bad.append(t)
    return out, bad

def allowed_phone(phone):
    pre = prefixes()
    return not pre or any(phone.startswith(p) for p in pre)

def mask(phone):
    return phone[:5] + "***" + phone[-3:] if phone and len(phone) > 8 else "***"

def page():
    pre = prefixes()
    hint = ("\n\n🌍 پیش‌شماره‌های مجاز: " + "، ".join(f"<code>{html.escape(p)}</code>" for p in pre)) if pre else ""
    text = ("📱 <b>تأیید شماره‌ی تلفن</b>\n\nبرای ادامه، روی دکمه‌ی زیر بزنید و شماره‌ی تلگرام خودتان را با دکمه‌ی "
            "«ارسال شماره» بفرستید. فقط شماره‌ی خودِ شما پذیرفته می‌شود." + hint)
    return lambda: (text, C.KB([[B("📱 ارسال شماره", callback_data="ph:ask")]]))

async def gate(uid, reserve):
    if not enabled() or xpdb.phone_get(uid):
        return None
    return page()

async def on_ph(c, q):
    if not (q.data or "").startswith("ph:"):
        return
    try:
        uid = C.CUR.get()
        if not (q.message and q.message.chat and q.message.chat.type == ChatType.PRIVATE):
            return await C.rpc(q.answer, "این بخش فقط در چت خصوصی ربات کار می‌کند", show_alert=True)
        if not enabled() or xpdb.phone_get(uid):
            await C.put(q, await C.start_screen(uid))
            return await C.rpc(q.answer)
        kb = ReplyKeyboardMarkup([[KeyboardButton("📱 ارسال شماره‌ی من", request_contact=True)]],
                                 resize_keyboard=True, one_time_keyboard=True)
        await C.rpc(C.bot.send_message, q.message.chat.id, "👇 با دکمه‌ی پایین، شماره‌ی خودتان را بفرستید.", reply_markup=kb)
        await C.rpc(q.answer)
    except StopPropagation:
        raise
    except Exception:
        C.log.exception("phone ask")
    raise StopPropagation

async def on_contact(c, m):
    if not enabled():
        return
    uid = C.CUR.get()
    C.PVC.set(True)
    ct = m.contact
    if ct is None or ct.user_id is None or ct.user_id != m.from_user.id:
        await C.rpc(m.reply_text, "❌ فقط شماره‌ی خودتان پذیرفته می‌شود. با دکمه‌ی «ارسال شماره» بفرستید.")
        raise StopPropagation
    phone = norm_phone(ct.phone_number)
    if not phone:
        await C.rpc(m.reply_text, "❌ شماره نامعتبر است.")
        raise StopPropagation
    if not allowed_phone(phone):
        agroup.act(uid, "📵 شماره‌ی مجاز نبود", f"📞 {mask(phone)}")
        await C.rpc(m.reply_text, "⛔ شماره‌ی شما برای استفاده از این ربات مجاز نیست.", reply_markup=ReplyKeyboardRemove())
        raise StopPropagation
    st = xpdb.phone_set(uid, phone)
    if st == "dup":
        agroup.act(uid, "⚠️ شماره‌ی تکراری", f"📞 {mask(phone)}")
        await C.rpc(m.reply_text, "⛔ این شماره قبلاً برای حساب دیگری تأیید شده است.", reply_markup=ReplyKeyboardRemove())
        raise StopPropagation
    agroup.act(uid, "✅ شماره تأیید شد", f"📞 {mask(phone)}")
    await C.rpc(m.reply_text, "✅ شماره‌ی شما تأیید شد.", reply_markup=ReplyKeyboardRemove())
    await C.put(m, await C.start_screen(uid))
    raise StopPropagation

def v_ph(rest, p):
    pre = prefixes()
    on = enabled()
    n = xpdb.con().execute("SELECT COUNT(*) FROM bu WHERE phone IS NOT NULL").fetchone()[0]
    txt = (f"📱 <b>گیت تأیید شماره (گیت ۲)</b> — {C.tick(on)}\n\nروشن: کاربر قبل از فعال‌سازی یوزربات باید شماره‌ی خودش را با دکمه‌ی تلگرام "
           "بفرستد. فقط شماره‌ی خودِ کاربر پذیرفته می‌شود و هر شماره فقط برای یک حساب ثبت می‌شود.\n"
           "کاربرانی که قبلاً وارد شده‌اند و سشن فعال دارند تحت‌تأثیر قرار نمی‌گیرند.\n\n"
           f"🌍 پیش‌شماره‌های مجاز: " + ("، ".join(f"<code>{html.escape(x)}</code>" for x in pre) if pre else "همه") +
           f"\n✅ شماره‌های تأییدشده: {n}")
    rows = [[B("🔴 خاموش کردن" if on else "🟢 روشن کردن", callback_data="a:pht")],
            [B("🌍 تنظیم پیش‌شماره‌ها", callback_data="a:phs"), B("♾ مجاز کردن همه", callback_data="a:phc")],
            [C.BK("a:menu")]]
    return txt, C.KB(rows)

def v_phs(rest, p):
    return ("🌍 <b>پیش‌شماره‌های مجاز</b>\n\nپیش‌شماره‌ها را بفرستید؛ چند مورد را با فاصله، کاما یا خط جدید جدا کنید. "
            "مثال: <code>+98 +964 +90</code>\nکاربرانی که شماره‌شان با هیچ‌کدام شروع نشود رد می‌شوند.",
            C.KB([[C.BK("a:ph")]]))

async def cb_pht(q, rest):
    xpdb.put("ph_on", "0" if enabled() else "1")
    agroup.act(C.CUR.get(), "⚙️ گیت شماره " + ("روشن شد" if enabled() else "خاموش شد"))
    return "ph", "📱 " + ("روشن شد" if enabled() else "خاموش شد")

async def cb_phs(q, rest):
    C.AW[C.CUR.get()] = {"mode": "ph_pre"}
    return "phs", ""

async def cb_phc(q, rest):
    xpdb.put("ph_pre", "")
    return "ph", "♾ همه‌ی پیش‌شماره‌ها مجاز شد"

async def in_pre(m, st, text):
    pre, bad = parse_prefixes(text)
    if not pre:
        return await C.rpc(m.reply_text, "❌ پیش‌شماره‌ی معتبر نبود. مثال: <code>+98</code>", parse_mode=C.ParseMode.HTML)
    xpdb.put("ph_pre", ",".join(pre))
    C.AW.pop(C.CUR.get(), None)
    note = "✅ ثبت شد: " + " ".join(pre) + ("\n⚠️ نامعتبر: " + html.escape(" ".join(bad[:10])) if bad else "")

    def make():
        t, kb = v_ph("", 0)
        return f"{note}\n\n{t}", kb
    await C.put(m, make)

def install():
    C.reg_btn(("ph:ask", "ارسال شماره"), ("a:pht", "روشن/خاموش گیت شماره"), ("a:phs", "تنظیم پیش‌شماره‌ها"), ("a:phc", "مجاز کردن همه‌ی شماره‌ها"))
    C.ADMIN_VIEWS.update({"ph": v_ph, "phs": v_phs})
    C.ADMIN_CBS.update({"pht": cb_pht, "phs": cb_phs, "phc": cb_phc})
    C.ADMIN_INPUTS["ph_pre"] = in_pre
    C.ADMIN_ROWS["menu"].append(lambda: [[B(f"📱 گیت تأیید شماره {C.tick(enabled())}", callback_data="a:ph")]])
    C.ENTRY_GATES.append(gate)
    C.bot.on_callback_query(filters.regex(r"^ph:"), group=-50)(on_ph)
    C.bot.on_message(filters.private & filters.contact, group=-60)(on_contact)
