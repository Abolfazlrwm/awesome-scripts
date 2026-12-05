import asyncio
import html
import re
import time
from urllib.parse import quote
import core as C
from pyrogram import StopPropagation, filters
from pyrogram.enums import ChatType
from pyrogram.types import InlineKeyboardButton as B
from pyrogram.types import InlineKeyboardMarkup as IKM
from . import agroup, xpdb
try:
    from pyrogram.types import CopyTextButton
except ImportError:
    CopyTextButton = None

HAS_COPY = CopyTextButton is not None and "copy_text" in C._BTN_PARAMS
TICK = 60
MAX_GAP = 180
STATE_TTL = 1800
LAST = {}
WARNED = set()
USTATE = {}
KEYS = {
    "hour": ("⏱ هزینه‌ی ساعتی", "xp"), "gift": ("🎁 هدیه‌ی اولیه", "xp"), "ref": ("👥 پاداش دعوت موفق", "xp"),
    "min": ("⬇️ حداقل خرید", "whole"), "max": ("⬆️ حداکثر خرید", "whole"), "presets": ("🔢 مقدارهای پیشنهادی خرید", "list"),
    "pend_max": ("📥 سقف سفارش در انتظار هر کاربر", "int"), "warn": ("⚠️ هشدار موجودی کم (ساعت مانده)", "int"),
}

def esc(s):
    return html.escape(str(s), quote=False)

def uid():
    return C.CUR.get()

def xp_on():
    return xpdb.on() or C.DEMO.get()

def billable(u):
    if C.is_admin(u):
        return False
    return xpdb.get("acl") == "1" or not C.explicit(u)

def dur(s):
    s = int(max(0, s))
    d, r = divmod(s, 86400)
    h, r = divmod(r, 3600)
    parts = ([f"{d} روز"] if d else []) + ([f"{h} ساعت"] if h else []) + ([f"{r // 60} دقیقه"] if r >= 60 and not d else [])
    return " و ".join(parts) or "کمتر از یک دقیقه"

def left_text(bal):
    rate = xpdb.iget("hour")
    return "نامحدود (استفاده رایگان است)" if rate <= 0 else dur(bal * 3600 // rate)

def back(to="xp:me"):
    return [C.BK(to)]

def off_page():
    return lambda: ("🔮 <b>xp🔮</b>\n\nسیستم xp🔮 در حال حاضر غیرفعال است و استفاده از ربات بدون هزینه است.", C.KB([back("m:main")]))

def cards_text(cs):
    return "\n".join(f"{i}. شماره کارت: <code>{num}</code>\n- {esc(holder)} | {esc(bank)}" for i, (_, num, holder, bank) in enumerate(cs, 1))

def card_rows(cs):
    rows = []
    for i, (cid, num, holder, bank) in enumerate(cs, 1):
        label = f"{i}. {holder}"[:40]
        rows.append([B(label, copy_text=CopyTextButton(text=num)) if HAS_COPY else B(label, callback_data=f"xp:cc:{cid}")])
    return rows

def p_me():
    u = uid()
    rec = xpdb.user_get(u) or {}
    active = u in C.READY or C.DEMO.get()
    inv = xpdb.referral_stats(u)
    lines = [f"👤 <b>پروفایل من</b>\n\n🆔 <code>{u}</code>", f"📛 نام: {esc(rec.get('name') or '—')}"]
    if xp_on():
        bal = xpdb.balance(u)
        lines += [f"🔮 موجودی: <b>{xpdb.xp(bal)}</b>", f"⏱ هزینه: {xpdb.xp(xpdb.iget('hour'))} در ساعت فعال بودن یوزربات",
                  f"⏳ زمان تقریبی باقی‌مانده: {left_text(bal)}"]
    lines += [f"🔌 یوزربات: {'فعال ✅' if active else 'خاموش ⏸'}", f"📱 شماره‌ی تأییدشده: {'✅' if rec.get('phone') else '—'}"]
    if xp_on():
        lines.append(f"👥 دعوت‌ها: {inv[0]} نفر (موفق: {inv[1]})")
    rows = []
    if xp_on():
        rows += [[B("🔮 موجودی xp🔮", callback_data="xp:bal"), B("💼 کیف پول", callback_data="xp:wal")],
                 [B("👥 دعوت دوستان", callback_data="xp:inv")]]
    rows.append([B("⏹ خاموش کردن یوزربات", callback_data="xp:off")] if active else [B("▶️ فعال‌سازی یوزربات", callback_data="xp:on")])
    rows.append([C.BK("m:main")])
    return "\n".join(lines), C.KB(rows)

def p_bal():
    if not xp_on():
        return off_page()()
    u = uid()
    bal = xpdb.balance(u)
    used, secs = xpdb.usage_total(u)
    hist = xpdb.history(u, 5)
    h = "\n".join(f"{'➕' if d > 0 else '➖'} {xpdb.fmt(abs(d))} — {esc(n or k)} — {xpdb.teh(t)[:16]}" for d, k, b, t, n in hist) or "—"
    txt = (f"🔮 <b>موجودی xp🔮</b>\n\n💰 موجودی: <b>{xpdb.xp(bal)}</b>\n⏱ هزینه: {xpdb.xp(xpdb.iget('hour'))} در ساعت\n"
           f"⏳ باقی‌مانده: {left_text(bal)}\n📉 مصرف کل: {xpdb.xp(used)} ({dur(secs)})\n\n<b>آخرین تراکنش‌ها</b>\n{h}")
    return txt, C.KB([[B("🛒 خرید xp🔮", callback_data="xp:buy"), B("👥 دعوت دوستان", callback_data="xp:inv")], back()])

def p_wal():
    if not xp_on():
        return off_page()()
    u = uid()
    txt = (f"💼 <b>کیف پول</b>\n\n💰 موجودی: <b>{xpdb.xp(xpdb.balance(u))}</b>\n📊 نرخ تبدیل: {xpdb.rate_text()}\n\n"
           "با «خرید xp🔮» مقدار دلخواه را کارت‌به‌کارت پرداخت و رسید را ارسال کنید؛ بعد از تأیید ادمین، موجودی شما شارژ می‌شود.")
    return txt, C.KB([[B("🛒 خرید xp🔮", callback_data="xp:buy")], [B("📋 سفارش‌های من", callback_data="xp:ords")], back()])

def status_fa(s):
    return {"wait": "⌛ در انتظار پرداخت", "pend": "⏳ در انتظار تأیید", "ok": "✅ تأیید شد", "rej": "❌ رد شد", "exp": "⌛ منقضی/لغو"}.get(s, s)

def p_ords():
    rows = xpdb.user_orders(uid(), 8)
    body = "\n\n".join(f"🔖 <code>{c}</code>\n🔮 {xpdb.xp(x)} | 💰 {xpdb.rials(r)}\n{status_fa(s)} | {xpdb.teh(t)[:16]}"
                       for c, x, r, s, t in rows) or "هنوز سفارشی ندارید."
    return f"📋 <b>سفارش‌های من</b>\n\n{body}", C.KB([back("xp:wal")])

def buy_ready():
    return bool(xpdb.cards()) and xpdb.price(xpdb.iget("min")) > 0

def p_buy():
    if not xp_on():
        return off_page()()
    if not buy_ready():
        return "🛒 <b>خرید xp🔮</b>\n\nدر حال حاضر امکان خرید فعال نیست. لطفاً بعداً تلاش کنید.", C.KB([back("xp:wal")])
    ps = xpdb.presets()
    rows = []
    for i in range(0, len(ps), 2):
        rows.append([B(f"{xpdb.fmt(u)} xp🔮 — {xpdb.price(u):,} ریال", callback_data=f"xp:pk:{u}") for u in ps[i:i + 2]])
    rows += [[B("✍️ مقدار دلخواه", callback_data="xp:cu")], back("xp:wal")]
    txt = (f"🛒 <b>خرید xp🔮</b>\n\n📊 نرخ: {xpdb.rate_text()}\n⬇️ حداقل: {xpdb.xp(xpdb.iget('min'))} | ⬆️ حداکثر: {xpdb.xp(xpdb.iget('max'))}\n\n"
           "مقدار موردنظر را انتخاب کنید یا «مقدار دلخواه» را بزنید.")
    return txt, C.KB(rows)

def p_cu():
    return (f"✍️ <b>مقدار دلخواه</b>\n\nتعداد xp🔮 موردنظر را به‌صورت عدد صحیح بفرستید (بین {xpdb.fmt(xpdb.iget('min'))} تا {xpdb.fmt(xpdb.iget('max'))}).",
            C.KB([back("xp:buy")]))

def p_pay(o):
    cs = xpdb.cards()
    txt = (f"🧾 <b>سفارش خرید</b>\n\n🔖 کد پیگیری: <code>{o['code']}</code>\n🔮 مقدار: <b>{xpdb.xp(o['xp'])}</b>\n"
           f"💰 مبلغ دقیق قابل پرداخت: <b>{xpdb.rials(o['rials'])}</b>\n📊 نرخ: {xpdb.rate_text()}\n\n"
           f"💳 <b>کارت‌ها</b>\n{cards_text(cs)}\n\nمبلغ بالا را دقیقاً به یکی از کارت‌ها واریز کنید (با دکمه‌ها شماره‌ی کارت کپی می‌شود). "
           "سپس «✅ پرداخت کردم» را بزنید و <b>عکس رسید بانکی</b> را بفرستید. ثبت رسید الزامی است و سفارش تا ۲۴ ساعت معتبر است.")
    rows = card_rows(cs) + [[B("✅ پرداخت کردم", callback_data=f"xp:pay:{o['code']}")], [B("❌ انصراف از سفارش", callback_data=f"xp:cn:{o['code']}")]]
    return lambda: (txt, C.KB(rows))

def p_inv():
    if not xp_on():
        return off_page()()
    u = uid()
    link = f"https://t.me/{C.BOT_USERNAME or 'bot'}?start=ref_{u}"
    inv = xpdb.referral_stats(u)
    txt = (f"👥 <b>دعوت دوستان</b>\n\nلینک اختصاصی شما:\n<code>{link}</code>\n\n"
           f"🎁 به‌ازای هر دوست که وارد ربات شود و همه‌ی مراحل ورود (عضویت اجباری و تأیید شماره) را کامل کند، "
           f"<b>{xpdb.xp(xpdb.iget('ref'))}</b> هدیه می‌گیرید (برای هر نفر فقط یک‌بار).\n\n"
           f"📊 دعوت‌شده‌ها: {inv[0]} | موفق: {inv[1]} | دریافتی: {xpdb.xp(inv[2])}")
    share = f"https://t.me/share/url?url={quote(link, safe='')}&text={quote('با این ربات یوزربات بساز!')}"
    return txt, C.KB([[B("📤 اشتراک‌گذاری لینک", url=share)], back()])

def p_off():
    return ("⏹ <b>خاموش کردن یوزربات</b>\n\nیوزربات شما به‌صورت کامل غیرفعال می‌شود و محاسبه و کسر xp🔮 از همین لحظه متوقف می‌شود. "
            "هر زمان بخواهید می‌توانید دوباره فعالش کنید. مطمئن هستید؟",
            C.KB([[B("✅ بله، خاموش شود", callback_data="xp:offy"), B("❌ خیر", callback_data="xp:me")]]))

PAGES = {"me": p_me, "bal": p_bal, "wal": p_wal, "buy": p_buy, "inv": p_inv, "off": p_off, "ords": p_ords, "cu": p_cu}

def blocked_page():
    txt = (f"🔮 <b>موجودی xp🔮 شما کافی نیست</b>\n\nبرای فعال‌سازی یوزربات به xp🔮 نیاز دارید. هزینه: {xpdb.xp(xpdb.iget('hour'))} در ساعت.\n"
           "می‌توانید xp🔮 بخرید یا با دعوت دوستان رایگان دریافت کنید.")
    rows = [[B("🛒 خرید xp🔮", callback_data="xp:buy"), B("👥 دعوت دوستان", callback_data="xp:inv")],
            [B("💼 کیف پول", callback_data="xp:wal"), B("👤 پروفایل", callback_data="xp:me")]]
    return lambda: (txt, C.KB(rows))

async def reward_referral(u):
    rec = xpdb.user_get(u)
    if not rec or not rec["ref"] or xpdb.referral_rewarded(u) or C.banned(rec["ref"]):
        return
    amount = xpdb.referral_reward(u, rec["ref"])
    if amount is None:
        return
    inviter = rec["ref"]
    agroup.act(inviter, "🎉 پاداش دعوت پرداخت شد", f"دعوت‌شده: {agroup.who(u)}\n🔮 {xpdb.xp(amount)}")
    if amount > 0:
        await C.rpc(C.bot.send_message, inviter,
                    f"🎉 دوست دعوت‌شده‌ی شما وارد ربات شد و همه‌ی مراحل را کامل کرد!\n🔮 {xpdb.xp(amount)} به موجودی شما اضافه شد.\n"
                    f"💰 موجودی فعلی: {xpdb.xp(xpdb.balance(inviter))}")

async def gate(u, reserve):
    if not xpdb.on() or not billable(u):
        return None
    await reward_referral(u)
    if xpdb.iget("hour") <= 0 or xpdb.balance(u) > 0 or not xpdb.gift_claimed(u):
        return None
    return blocked_page()

async def start_guard(u):
    if xpdb.paused(u):
        return False
    if not xpdb.on() or not billable(u) or C.demo_on() or xpdb.iget("hour") <= 0:
        return True
    return xpdb.balance(u) > 0 or not xpdb.gift_claimed(u)

async def on_start(m, u, arg):
    usr = m.from_user
    mt = re.fullmatch(r"ref_(\d{1,13})", (arg or "").strip())
    ref = int(mt.group(1)) if mt else None
    name = " ".join(x for x in (usr.first_name, usr.last_name) if x)[:60]
    new, inviter = xpdb.user_seen(u, name, usr.username or "", ref, (arg or "")[:40])
    if new:
        C.spawn(agroup.new_user(usr, u, inviter))
    else:
        agroup.act(u, "▶️ /start مجدد")

async def on_explicit(u):
    if xpdb.paused(u):
        xpdb.set_paused(u, False)

async def on_ready(u):
    if not xpdb.on() or not billable(u):
        return
    LAST[u] = time.monotonic()
    amount = xpdb.grant_gift(u)
    if amount:
        agroup.act(u, "🎁 هدیه‌ی فعال‌سازی داده شد", f"🔮 {xpdb.xp(amount)}")
        await C.rpc(C.bot.send_message, u, f"🎁 هدیه‌ی فعال‌سازی: {xpdb.xp(amount)} به موجودی شما اضافه شد!\n"
                    f"⏱ هزینه‌ی یوزربات: {xpdb.xp(xpdb.iget('hour'))} در ساعت.")

async def on_stop(u):
    t = LAST.pop(u, None)
    WARNED.discard(u)
    if t is not None and xpdb.on() and billable(u) and not C.demo_on():
        xpdb.charge([(u, min(int(time.monotonic() - t), MAX_GAP))])

async def deplete(u):
    LAST.pop(u, None)
    WARNED.discard(u)
    await C.scoped(u, C.stop_session, u)
    agroup.act(u, "🔋 موجودی تمام شد؛ یوزربات خاموش شد")
    await C.rpc(C.bot.send_message, u, "🔋 <b>موجودی xp🔮 شما تمام شد</b> و یوزربات به‌صورت کامل غیرفعال شد.\n"
                "با خرید xp🔮 یا دعوت دوستان، دوباره /start بزنید تا فعال شود.", parse_mode=C.ParseMode.HTML,
                reply_markup=IKM([[B("🛒 خرید xp🔮", callback_data="xp:buy"), B("👥 دعوت دوستان", callback_data="xp:inv")]]))

async def tick():
    now = time.monotonic()
    live = [u for u in list(C.READY) if billable(u)]
    if not xpdb.on() or C.demo_on():
        LAST.clear()
        return
    for u in [u for u in LAST if u not in C.READY]:
        LAST.pop(u, None)
    items = []
    for u in live:
        last = LAST.get(u, now)
        LAST[u] = now
        items.append((u, min(int(now - last), MAX_GAP)))
    warn_units = xpdb.iget("warn") * xpdb.iget("hour")
    for u, st, spent, bal in xpdb.charge(items):
        if st == "empty":
            await deplete(u)
        elif st == "ok" and warn_units > 0 and bal <= warn_units and u not in WARNED:
            WARNED.add(u)
            await C.rpc(C.bot.send_message, u, f"⚠️ موجودی xp🔮 شما کم است ({xpdb.xp(bal)}) و حدود {left_text(bal)} دیگر یوزربات فعال می‌ماند.",
                        reply_markup=IKM([[B("🛒 خرید xp🔮", callback_data="xp:buy")]]))
        elif st == "ok" and bal > warn_units:
            WARNED.discard(u)
    cut = time.monotonic() - STATE_TTL
    for k in [k for k, v in USTATE.items() if v["t"] < cut]:
        USTATE.pop(k, None)

async def billing_loop():
    n = 0
    while True:
        await asyncio.sleep(TICK)
        try:
            await tick()
            n += 1
            if n % 1440 == 0:
                xpdb.prune()
        except asyncio.CancelledError:
            raise
        except Exception:
            C.log.exception("billing tick")

def migrate():
    ids = {int(k) for k in C.D["users"] if k.isdigit()} | set(C.ADMINS) | {i for i in C.acl()["ids"] if isinstance(i, int)}
    rows = []
    for u in sorted(ids):
        meta = C.user_meta(u)
        rows.append((u, meta.get("name") or "", meta.get("username") or ""))
    return xpdb.import_users(rows)

async def startup():
    migrate()
    C.spawn(billing_loop())

def is_pv(q):
    return bool(q.message and q.message.chat and q.message.chat.type == ChatType.PRIVATE)

async def decide_order(aid, code, approve):
    st, _ = xpdb.order_decide(code, aid, approve)
    o = xpdb.order_get(code)
    status = ""
    if st in ("ok", "rej") and o:
        who = (xpdb.user_get(aid) or {}).get("name") or str(aid)
        if st == "ok":
            status = f"✅ تأیید شد — {esc(who)} — {xpdb.teh()}"
            await C.rpc(C.bot.send_message, o["uid"], f"✅ <b>سفارش {o['code']} تأیید شد</b>\n🔮 {xpdb.xp(o['xp'])} به موجودی شما اضافه شد.\n"
                        f"💰 موجودی فعلی: {xpdb.xp(xpdb.balance(o['uid']))}", parse_mode=C.ParseMode.HTML,
                        reply_markup=IKM([[B("💼 کیف پول", callback_data="xp:wal"), B("👤 پروفایل", callback_data="xp:me")]]))
        else:
            status = f"❌ رد شد — {esc(who)} — {xpdb.teh()}"
            await C.rpc(C.bot.send_message, o["uid"], f"❌ <b>سفارش {o['code']} رد شد.</b>\nدر صورت اشتباه با پشتیبانی تماس بگیرید: {C.SUPPORT}",
                        parse_mode=C.ParseMode.HTML)
        agroup.act(aid, "✅ تأیید سفارش" if st == "ok" else "❌ رد سفارش", f"🔖 <code>{o['code']}</code> — {agroup.who(o['uid'])}")
    return st, o, status

async def admin_order(q, op, code):
    aid = uid()
    chat = q.message.chat if q.message else None
    if not C.is_admin(aid) or not (chat and (chat.id == agroup.gid() or chat.type == ChatType.PRIVATE)):
        return await C.rpc(q.answer, "⛔", show_alert=True)
    st, o, status = await decide_order(aid, code, op == "ok")
    if st == "none":
        return await C.rpc(q.answer, "سفارش پیدا نشد", show_alert=True)
    if st in ("done", "fail") or not o:
        return await C.rpc(q.answer, "این سفارش قبلاً بررسی شده است." if st == "done" else "❌ خطا در ثبت؛ دوباره تلاش کنید.", show_alert=True)
    cap = agroup.order_caption(o, status)
    kb = agroup.order_kb(code, o["uid"], True)
    if q.message.photo:
        await agroup._try(q.message.edit_caption, cap[:1020], parse_mode=C.ParseMode.HTML, reply_markup=kb)
    else:
        await agroup._try(q.message.edit_text, cap, parse_mode=C.ParseMode.HTML, reply_markup=kb)
    if o.get("gm") and not (chat.id == agroup.gid() and q.message.id == o["gm"]):
        await agroup.mark_order(o, status)
    await C.rpc(q.answer, "✅ تأیید شد" if st == "ok" else "❌ رد شد")

async def on_xp(c, q):
    if not (q.data or "").startswith("xp:"):
        return
    try:
        p = q.data.split(":")
        op, arg = p[1] if len(p) > 1 else "", p[2] if len(p) > 2 else ""
        if op in ("ok", "no"):
            await admin_order(q, op, arg)
            raise StopPropagation
        if not is_pv(q):
            await C.rpc(q.answer, "این بخش فقط در چت خصوصی ربات کار می‌کند.", show_alert=True)
            raise StopPropagation
        C.PVC.set(True)
        u = uid()
        if op in PAGES:
            await C.show(q, PAGES[op])
            if op == "cu":
                USTATE[u] = {"mode": "amt", "t": time.monotonic()}
            else:
                USTATE.pop(u, None)
        elif op == "pk":
            await new_order(q, u, int(arg) if arg.isdigit() else 0)
        elif op == "ord":
            o = xpdb.order_wait(u)
            if o and o["code"] == arg:
                await C.show(q, p_pay(o))
            else:
                await C.show(q, p_buy)
        elif op == "pay":
            o = xpdb.order_wait(u)
            if not o or o["code"] != arg:
                await C.show(q, p_buy)
                return await C.rpc(q.answer, "این سفارش دیگر معتبر نیست.", show_alert=True)
            USTATE[u] = {"mode": "rcpt", "code": arg, "t": time.monotonic()}
            await C.show(q, lambda: (f"📸 <b>ارسال رسید</b>\n\n🔖 کد پیگیری: <code>{arg}</code>\n"
                                     f"💰 مبلغ: {xpdb.rials(o['rials'])}\n\nعکس رسید بانکی را همین‌جا بفرستید. فقط عکس پذیرفته می‌شود و ثبت رسید الزامی است.",
                                     C.KB([[B("🔙 بازگشت به سفارش", callback_data=f"xp:ord:{arg}")]])))
        elif op == "cn":
            xpdb.order_cancel(u, arg)
            USTATE.pop(u, None)
            await C.show(q, p_buy, "❌ سفارش لغو شد")
        elif op == "cc":
            card = next((r for r in xpdb.cards() if str(r[0]) == arg), None)
            if card:
                await C.rpc(C.bot.send_message, q.message.chat.id, f"<code>{card[1]}</code>", parse_mode=C.ParseMode.HTML)
            await C.rpc(q.answer, "شماره‌ی کارت ارسال شد")
        elif op == "offy":
            xpdb.set_paused(u, True)
            await C.scoped(u, C.stop_session, u)
            agroup.act(u, "⏹ یوزربات توسط کاربر خاموش شد")
            await C.show(q, lambda: ("⏹ <b>یوزربات خاموش شد</b>\n\nمحاسبه و کسر xp🔮 متوقف شد. هر زمان خواستید دوباره فعالش کنید.",
                                     C.KB([[B("▶️ فعال‌سازی مجدد", callback_data="xp:on")], [B("👤 پروفایل", callback_data="xp:me")]])), "⏹ خاموش شد")
        elif op == "on":
            xpdb.set_paused(u, False)
            await C.put(q, await C.start_screen(u))
            await C.rpc(q.answer)
        else:
            await C.rpc(q.answer)
    except StopPropagation:
        raise
    except Exception:
        C.log.exception("xp callback")
        await C.rpc(q.answer, "خطا؛ دوباره تلاش کنید.", show_alert=True)
    raise StopPropagation

async def new_order(q, u, units):
    if not xpdb.on() or not buy_ready():
        return await C.rpc(q.answer, "خرید فعلاً غیرفعال است.", show_alert=True)
    st, o = xpdb.order_create(u, units)
    msg = {"range": "مقدار خارج از بازه‌ی مجاز است.", "many": "چند سفارش شما در انتظار بررسی است؛ لطفاً صبر کنید.",
           "rate": "نرخ تبدیل تنظیم نشده است.", "fail": "خطا؛ دوباره تلاش کنید."}.get(st)
    if msg:
        return await C.rpc(q.answer, msg, show_alert=True)
    agroup.act(u, "🛒 سفارش خرید ساخته شد", f"🔖 <code>{o['code']}</code> — {xpdb.xp(o['xp'])} — {xpdb.rials(o['rials'])}")
    await C.show(q, p_pay(o))

async def on_misc(c, m):
    u = uid()
    st = USTATE.get(u)
    if not st or time.monotonic() - st["t"] > STATE_TTL:
        USTATE.pop(u, None)
        return
    if C.LSD.get(u, {}).get("step") in ("phone", "password"):
        return
    C.PVC.set(True)
    if st["mode"] == "rcpt":
        await C.rpc(m.reply_text, "📸 فقط عکس رسید بانکی پذیرفته می‌شود؛ لطفاً عکس را بفرستید.")
        raise StopPropagation
    if not m.text:
        await C.rpc(m.reply_text, "❌ مقدار را به‌صورت عدد بفرستید.")
        raise StopPropagation
    units = xpdb.parse_units(m.text)
    if units is None or units % xpdb.SCALE:
        await C.rpc(m.reply_text, "❌ فقط عدد صحیح بفرستید. مثال: <code>25</code>", parse_mode=C.ParseMode.HTML)
        raise StopPropagation
    s, o = xpdb.order_create(u, units)
    if s == "range":
        await C.rpc(m.reply_text, f"❌ مقدار باید بین {xpdb.fmt(xpdb.iget('min'))} تا {xpdb.fmt(xpdb.iget('max'))} باشد.")
    elif s == "many":
        USTATE.pop(u, None)
        await C.rpc(m.reply_text, "⏳ چند سفارش شما در انتظار بررسی است؛ لطفاً صبر کنید.")
    elif s != "ok":
        await C.rpc(m.reply_text, "❌ خطا؛ دوباره تلاش کنید.")
    else:
        USTATE.pop(u, None)
        agroup.act(u, "🛒 سفارش خرید ساخته شد", f"🔖 <code>{o['code']}</code> — {xpdb.xp(o['xp'])} — {xpdb.rials(o['rials'])}")
        await C.put(m, p_pay(o))
    raise StopPropagation

async def on_photo(c, m):
    u = uid()
    st = USTATE.get(u)
    if not st or st["mode"] != "rcpt" or time.monotonic() - st["t"] > STATE_TTL:
        return
    C.PVC.set(True)
    r = xpdb.order_submit(st["code"], u, m.photo.file_unique_id, m.photo.file_id)
    if r == "dup":
        await C.rpc(m.reply_text, "⛔ این عکس قبلاً به‌عنوان رسید ثبت شده است. رسید معتبر خودتان را بفرستید.")
    elif r != "ok":
        USTATE.pop(u, None)
        await C.rpc(m.reply_text, "⌛ این سفارش دیگر معتبر نیست. از «خرید xp🔮» دوباره شروع کنید.")
    else:
        USTATE.pop(u, None)
        o = xpdb.order_get(st["code"])
        g, mid = await agroup.post_order(o, m.photo.file_id)
        if mid:
            xpdb.order_set_msg(o["code"], mid)
        agroup.act(u, "🧾 رسید پرداخت ثبت شد", f"🔖 <code>{o['code']}</code>")
        await C.rpc(m.reply_text, f"✅ <b>رسید شما ثبت شد</b>\n\n🔖 کد پیگیری: <code>{o['code']}</code>\n"
                    "بعد از بررسی و تأیید ادمین، xp🔮 به موجودی شما اضافه می‌شود. این کد را برای پیگیری نگه دارید.",
                    parse_mode=C.ParseMode.HTML)
    raise StopPropagation

def rows_main():
    return [[B("👤 پروفایل من", callback_data="xp:me")]] if (C.PVC.get() or C.DEMO.get()) else []

def v_xp(rest, p):
    on = xpdb.on()
    txt = (f"🔮 <b>مدیریت xp🔮</b> — {C.tick(on)}\n\nروشن: نگه‌داشتن سشن یوزربات و استفاده از امکانات آن نیازمند موجودی xp🔮 است "
           "(ادمین‌ها و کاربران لیست مجاز دستی معاف‌اند، مگر گزینه‌ی مربوطه روشن باشد).\n\n"
           f"📊 نرخ تبدیل: <b>{esc(xpdb.rate_text())}</b>\n⏱ هزینه‌ی ساعتی: {xpdb.xp(xpdb.iget('hour'))}\n"
           f"🎁 هدیه‌ی اولیه: {xpdb.xp(xpdb.iget('gift'))}\n👥 پاداش دعوت: {xpdb.xp(xpdb.iget('ref'))}\n"
           f"🛒 بازه‌ی خرید: {xpdb.fmt(xpdb.iget('min'))} تا {xpdb.fmt(xpdb.iget('max'))} xp🔮\n"
           f"💳 کارت‌ها: {len(xpdb.cards())}/{xpdb.MAX_CARDS} | 📋 سفارش در انتظار: {xpdb.order_count('pend')}\n"
           f"👥 کاربران: {xpdb.user_count()}\n🔓 اعمال هزینه روی لیست مجاز دستی: {C.tick(xpdb.get('acl') == '1')}")
    rows = [[B("🔴 خاموش کردن سیستم" if on else "🟢 روشن کردن سیستم", callback_data="a:xpt")],
            [B("⏱ هزینه‌ی ساعتی", callback_data="a:xps:hour"), B("🎁 هدیه‌ی اولیه", callback_data="a:xps:gift")],
            [B("👥 پاداش دعوت", callback_data="a:xps:ref"), B("💱 نرخ تبدیل", callback_data="a:xpr")],
            [B("⬇️ حداقل خرید", callback_data="a:xps:min"), B("⬆️ حداکثر خرید", callback_data="a:xps:max")],
            [B("🔢 مقدارهای پیشنهادی", callback_data="a:xps:presets"), B("📥 سقف سفارش باز", callback_data="a:xps:pend_max")],
            [B("⚠️ هشدار موجودی کم", callback_data="a:xps:warn"), B(f"🔓 هزینه برای لیست مجاز {C.tick(xpdb.get('acl') == '1')}", callback_data="a:xpa")],
            [B("💳 مدیریت کارت‌ها", callback_data="a:xpc"), B("📋 سفارش‌ها", callback_data="a:xpo:pend:0")],
            [B("🔎 مدیریت کاربر", callback_data="a:xpu")], [C.BK("a:menu")]]
    return txt, C.KB(rows)

def v_xpv(rest, p):
    key = rest.split(":")[0]
    if key not in KEYS:
        return v_xp("", 0)
    label, kind = KEYS[key]
    cur = xpdb.get(key)
    shown = {"xp": xpdb.xp(xpdb.iget(key)), "whole": xpdb.xp(xpdb.iget(key)), "list": cur or "—", "int": cur}[kind]
    hint = {"xp": "مقدار را بفرستید؛ اعشار تا دو رقم مجاز است (مثال: <code>1</code> یا <code>0.5</code>). صفر = رایگان/بدون پاداش.",
            "whole": "یک عدد صحیح xp🔮 بفرستید.", "list": "مقدارها را با فاصله یا کاما بفرستید. مثال: <code>10 30 60 100</code>",
            "int": "یک عدد صحیح بفرستید."}[kind]
    return f"{label}\n\nمقدار فعلی: <b>{esc(shown)}</b>\n\n{hint}", C.KB([[C.BK("a:xp")]])

def v_xpr(rest, p):
    return ("💱 <b>نرخ تبدیل xp🔮 به ریال</b>\n\nدر خط اول مقدار xp🔮 و در خط دوم معادل آن را به ریال بفرستید.\nمثال:\n<code>30\n200000</code>\n"
            "یعنی ۳۰ xp🔮 = ۲۰۰٬۰۰۰ ریال. مبلغ پرداخت کارت‌به‌کارت دقیقاً با همین نرخ محاسبه می‌شود (گرد به بالا تا ریال کامل).\n\n"
            f"نرخ فعلی: <b>{esc(xpdb.rate_text())}</b>", C.KB([[C.BK("a:xp")]]))

def v_xpc(rest, p):
    cs = xpdb.cards()
    body = cards_text(cs) if cs else "هنوز کارتی ثبت نشده است."
    rows = [[B(f"❌ {i}. {holder}"[:40], callback_data=f"a:xpcq:{cid}")] for i, (cid, _, holder, _b) in enumerate(cs, 1)]
    if len(cs) < xpdb.MAX_CARDS:
        rows.append([B("➕ افزودن کارت", callback_data="a:xpca")])
    rows.append([C.BK("a:xp")])
    return f"💳 <b>کارت‌ها</b> ({len(cs)}/{xpdb.MAX_CARDS})\n\n{body}\n\nروی هر کارت بزنید تا حذف شود.", C.KB(rows)

def v_xpca(rest, p):
    return ("➕ <b>افزودن کارت</b>\n\nدر یک پیام بفرستید:\nخط اول: شماره‌ی کارت (۱۶ رقم)\nخط دوم: نام صاحب کارت | نام بانک\nمثال:\n"
            "<code>6034556788765483\nAmin Yahyaei | Melli</code>", C.KB([[C.BK("a:xpc")]]))

def v_xpcq(rest, p):
    card = next((r for r in xpdb.cards() if str(r[0]) == rest), None)
    if not card:
        return v_xpc("", 0)
    return (f"⚠️ <b>حذف کارت</b>\n\n<code>{card[1]}</code>\n{esc(card[2])} | {esc(card[3])}\n\nحذف شود؟",
            C.KB([[B("✅ بله", callback_data=f"a:xpcy:{card[0]}"), B("❌ خیر", callback_data="a:xpc")]]))

def v_xpo(rest, p):
    parts = rest.split(":")
    state = parts[0] if parts and parts[0] in ("pend", "ok", "rej") else "pend"
    pg = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
    total = xpdb.order_count(state)
    pg, nav = C.pager(total, pg, f"a:xpo:{state}")
    rows = [[B(("⏳ " if state == "pend" else "✅ " if state == "ok" else "❌ ") + f"{c} | {xpdb.fmt(x)} xp🔮 | {u}", callback_data=f"a:xpov:{c}")]
            for c, u, x, r, s, t in xpdb.orders(state, C.PAGE, pg * C.PAGE)]
    tabs = [B(("• " if state == k else "") + n, callback_data=f"a:xpo:{k}:0") for k, n in (("pend", "در انتظار"), ("ok", "تأییدشده"), ("rej", "ردشده"))]
    return f"📋 <b>سفارش‌ها</b> ({total})", C.KB([tabs] + rows + [nav, [C.BK("a:xp")]])

def v_xpov(rest, p):
    o = xpdb.order_get(rest)
    if not o:
        return v_xpo("pend:0", 0)
    txt = (f"🧾 <b>سفارش</b>\n\n🔖 <code>{o['code']}</code>\n👤 <code>{o['uid']}</code>\n🔮 {xpdb.xp(o['xp'])}\n💰 {xpdb.rials(o['rials'])}\n"
           f"📊 وضعیت: {status_fa(o['st'])}\n🕒 {xpdb.teh(o['t0'])}")
    rows = []
    if o["st"] == "pend":
        rows.append([B("✅ تأیید", callback_data=f"a:xpod:ok:{o['code']}"), B("❌ رد", callback_data=f"a:xpod:no:{o['code']}")])
    if o["fid"]:
        rows.append([B("🖼 مشاهده‌ی رسید", callback_data=f"a:xpop:{o['code']}")])
    rows.append([B("👤 کاربر", callback_data=f"a:xpuv:{o['uid']}")])
    rows.append([C.BK(f"a:xpo:{o['st'] if o['st'] in ('pend', 'ok', 'rej') else 'pend'}:0")])
    return txt, C.KB(rows)

def v_xpu(rest, p):
    return "🔎 <b>مدیریت کاربر</b>\n\nآیدی عددی کاربر را بفرستید.", C.KB([[C.BK("a:xp")]])

def v_xpuv(rest, p):
    t = rest.split(":")[0]
    if not t.isdigit():
        return v_xpu("", 0)
    u = int(t)
    text, _ = agroup.user_panel(u)
    rows = [[B("➕ افزودن xp", callback_data=f"a:xpadj:add:{u}"), B("➖ کسر xp", callback_data=f"a:xpadj:sub:{u}")],
            [B("✉️ پیام به کاربر", callback_data=f"a:xpadj:msg:{u}"), B("📜 تراکنش‌ها", callback_data=f"a:xph:{u}")],
            [B("⏹ توقف سشن", callback_data=f"a:cf:stop:{u}"), B("🚫 بن", callback_data=f"a:cf:ban:{u}")],
            [C.BK("a:xp")]]
    return text, C.KB(rows)

def v_xph(rest, p):
    t = rest.split(":")[0]
    u = int(t) if t.isdigit() else 0
    body = "\n".join(f"{'➕' if d > 0 else '➖'} {xpdb.fmt(abs(d))} | {esc(k)} | مانده {xpdb.fmt(b)} | {xpdb.teh(ts)[:16]}"
                     for d, k, b, ts, n in xpdb.history(u, 15)) or "—"
    return f"📜 <b>تراکنش‌های {u}</b>\n\n{body}", C.KB([[C.BK(f"a:xpuv:{u}")]])

async def cb_xpt(q, rest):
    xpdb.put("on", "0" if xpdb.on() else "1")
    agroup.act(uid(), "⚙️ سیستم xp " + ("روشن شد" if xpdb.on() else "خاموش شد"))
    return "xp", "🔮 " + ("روشن شد" if xpdb.on() else "خاموش شد")

async def cb_xpa(q, rest):
    xpdb.put("acl", "0" if xpdb.get("acl") == "1" else "1")
    return "xp", ""

async def cb_xps(q, rest):
    key = rest.split(":")[0]
    if key not in KEYS:
        return "xp", ""
    C.AW[uid()] = {"mode": "xp_set", "key": key}
    return f"xpv:{key}", ""

async def cb_xpr(q, rest):
    C.AW[uid()] = {"mode": "xp_rate"}
    return "xpr", ""

async def cb_xpca(q, rest):
    C.AW[uid()] = {"mode": "xp_card"}
    return "xpca", ""

async def cb_xpcy(q, rest):
    return "xpc", "🗑 حذف شد" if rest.isdigit() and xpdb.card_del(int(rest)) else "ℹ️ یافت نشد"

async def cb_xpu(q, rest):
    C.AW[uid()] = {"mode": "xp_uid"}
    return "xpu", ""

async def cb_xpod(q, rest):
    op, _, code = rest.partition(":")
    st, o, status = await decide_order(uid(), code, op == "ok")
    if o and o.get("gm") and st in ("ok", "rej"):
        await agroup.mark_order(o, status)
    note = {"ok": "✅ تأیید شد", "rej": "❌ رد شد", "done": "ℹ️ قبلاً بررسی شده", "none": "سفارش پیدا نشد", "fail": "❌ خطا"}.get(st, "")
    return f"xpov:{code}", note

async def cb_xpop(q, rest):
    o = xpdb.order_get(rest)
    if o and o["fid"] and q.message:
        await C.rpc(C.bot.send_photo, q.message.chat.id, o["fid"], caption=f"🧾 <code>{o['code']}</code>", parse_mode=C.ParseMode.HTML)
    return f"xpov:{rest}", ""

async def cb_xpadj(q, rest):
    op, _, t = rest.partition(":")
    if not t.isdigit() or op not in ("add", "sub", "msg"):
        return "xp", ""
    C.AW[uid()] = {"mode": "xp_adj", "op": op, "uid": int(t)}
    prompt = {"add": "➕ مقدار xp🔮 برای افزودن را بفرستید:", "sub": "➖ مقدار xp🔮 برای کسر را بفرستید:", "msg": "✉️ متن پیام را بفرستید:"}[op]
    return f"xpadjv:{prompt}:{t}", ""

def v_xpadjv(rest, p):
    prompt, _, t = rest.rpartition(":")
    return prompt, C.KB([[C.BK(f"a:xpuv:{t}")]])

async def reply_view(m, view, note):
    def make():
        t, kb = C.admin_view(view)
        return f"{note}\n\n{t}", kb
    await C.put(m, make)

async def in_set(m, st, text):
    key = st["key"]
    kind = KEYS[key][1]
    val = None
    if kind == "xp":
        u = xpdb.parse_units(text, allow_zero=True)
        val = u
    elif kind == "whole":
        n = xpdb.parse_int(text, 1, 10 ** 7)
        val = n * xpdb.SCALE if n else None
        if val is not None and ((key == "min" and val > xpdb.iget("max")) or (key == "max" and val < xpdb.iget("min"))):
            return await C.rpc(m.reply_text, "❌ حداقل نباید از حداکثر بزرگ‌تر باشد.")
    elif kind == "int":
        val = xpdb.parse_int(text, 1 if key == "pend_max" else 0, 1000)
    else:
        nums = [xpdb.parse_int(t, 1, 10 ** 7) for t in re.split(r"[\s,;،]+", text.strip()) if t]
        val = ",".join(str(n) for n in nums if n) if nums and all(nums) else None
    if val is None or val == "":
        return await C.rpc(m.reply_text, "❌ مقدار نامعتبر است؛ دوباره بفرستید.")
    xpdb.put(key, val)
    C.AW.pop(uid(), None)
    agroup.act(uid(), "⚙️ تنظیم xp تغییر کرد", f"{KEYS[key][0]} ← <code>{esc(val)}</code>")
    await reply_view(m, "xp", "✅ ذخیره شد.")

async def in_rate(m, st, text):
    toks = text.split()
    if len(toks) != 2:
        return await C.rpc(m.reply_text, "❌ دو مقدار بفرستید: خط اول xp🔮 و خط دوم ریال.\nمثال:\n<code>30\n200000</code>", parse_mode=C.ParseMode.HTML)
    a, b = xpdb.parse_units(toks[0]), xpdb.parse_int(toks[1], 1, 10 ** 12)
    if not a or not b or not xpdb.set_rate(a, b):
        return await C.rpc(m.reply_text, "❌ مقدارها نامعتبرند (باید مثبت باشند).")
    C.AW.pop(uid(), None)
    agroup.act(uid(), "💱 نرخ تبدیل تغییر کرد", esc(xpdb.rate_text()))
    await reply_view(m, "xp", f"✅ نرخ ثبت شد: {xpdb.rate_text()}\n۱ xp🔮 ≈ {xpdb.price(xpdb.SCALE):,} ریال")

async def in_card(m, st, text):
    toks = [t.strip() for t in re.split(r"[|\n]", text) if t.strip()]
    if len(toks) != 3:
        return await C.rpc(m.reply_text, "❌ قالب نادرست. خط اول شماره‌ی کارت، خط دوم «نام صاحب کارت | بانک».")
    r = xpdb.card_add(*toks)
    err = {"bad": "❌ شماره‌ی کارت باید ۱۶ رقم و نام/بانک خالی نباشد.", "dup": "♻️ این کارت قبلاً ثبت شده است.",
           "full": f"⛔ حداکثر {xpdb.MAX_CARDS} کارت مجاز است."}.get(r)
    if err:
        return await C.rpc(m.reply_text, err)
    C.AW.pop(uid(), None)
    num = re.sub(r"\D", "", toks[0].translate(xpdb.FA))
    warn = "" if xpdb.luhn(num) else "\n⚠️ شماره‌ی کارت از اعتبارسنجی استاندارد رد نشد؛ یک‌بار دیگر درستی آن را بررسی کنید."
    await reply_view(m, "xpc", "✅ کارت اضافه شد." + warn)

async def in_uid(m, st, text):
    n = xpdb.parse_int(text, 1, 10 ** 13)
    if not n:
        return await C.rpc(m.reply_text, "❌ آیدی عددی معتبر بفرستید.")
    C.AW.pop(uid(), None)
    await reply_view(m, f"xpuv:{n}", "")

async def in_adj(m, st, text):
    target = st["uid"]
    if st["op"] == "msg":
        C.AW.pop(uid(), None)
        r = await C.rpc(C.bot.send_message, target, "📩 <b>پیام از طرف پشتیبانی:</b>\n\n" + esc(text), parse_mode=C.ParseMode.HTML)
        return await reply_view(m, f"xpuv:{target}", "❌ ارسال نشد." if r is C.ERR else "✅ پیام ارسال شد.")
    units = xpdb.parse_units(text)
    if units is None:
        return await C.rpc(m.reply_text, "❌ مقدار نامعتبر است.")
    sign = 1 if st["op"] == "add" else -1
    new = xpdb.apply(target, units * sign, "admin", note=f"ادمین {uid()}")
    if new is None:
        return await C.rpc(m.reply_text, "❌ موجودی کاربر برای این کسر کافی نیست.")
    C.AW.pop(uid(), None)
    verb = "افزوده" if sign > 0 else "کسر"
    agroup.act(uid(), "🔮 تغییر دستی موجودی", f"هدف: <code>{target}</code> — {verb} {xpdb.xp(units)} — موجودی جدید {xpdb.xp(new)}")
    await C.rpc(C.bot.send_message, target, f"💼 موجودی xp🔮 شما توسط پشتیبانی {verb} شد: {xpdb.xp(units)}\n🔮 موجودی فعلی: {xpdb.xp(new)}")
    await reply_view(m, f"xpuv:{target}", f"✅ انجام شد. موجودی جدید: {xpdb.xp(new)}")

def register_keys():
    C.reg_btn(
        ("xp:bal", "موجودی xp"), ("xp:wal", "کیف پول"), ("xp:buy", "خرید xp"), ("xp:inv", "دعوت دوستان"),
        ("xp:off", "خاموش کردن یوزربات"), ("xp:offy", "تأیید خاموش کردن یوزربات"), ("xp:on", "فعال‌سازی یوزربات"),
        ("xp:ords", "سفارش‌های من"), ("xp:cu", "مقدار دلخواه خرید"), ("xp:pk", "مقدار پیشنهادی خرید"),
        ("xp:pay", "پرداخت کردم"), ("xp:cn", "انصراف از سفارش"), ("xp:ord", "بازگشت به سفارش"), ("xp:cc", "کپی شماره‌ی کارت"),
        ("a:xpt", "روشن/خاموش سیستم xp"), ("a:xps:hour", "هزینه‌ی ساعتی"), ("a:xps:gift", "هدیه‌ی اولیه"),
        ("a:xps:ref", "پاداش دعوت"), ("a:xps:min", "حداقل خرید"), ("a:xps:max", "حداکثر خرید"),
        ("a:xps:presets", "مقدارهای پیشنهادی"), ("a:xps:pend_max", "سقف سفارش باز"), ("a:xps:warn", "هشدار موجودی کم"),
        ("a:xpr", "نرخ تبدیل"), ("a:xpa", "هزینه برای لیست مجاز"), ("a:xpc", "مدیریت کارت‌ها"), ("a:xpca", "افزودن کارت"),
        ("a:xpcq", "حذف کارت"), ("a:xpcy", "تأیید حذف کارت"), ("a:xpo:pend", "سفارش‌های در انتظار"),
        ("a:xpo:ok", "سفارش‌های تأییدشده"), ("a:xpo:rej", "سفارش‌های ردشده"), ("a:xpov", "ردیف سفارش"),
        ("a:xpod:ok", "تأیید سفارش"), ("a:xpod:no", "رد سفارش"), ("a:xpop", "مشاهده‌ی رسید"), ("a:xpu", "جستجوی کاربر"),
        ("a:xpuv", "مشخصات کاربر"), ("a:xpadj:add", "افزودن xp به کاربر"), ("a:xpadj:sub", "کسر xp از کاربر"),
        ("a:xpadj:msg", "پیام به کاربر"), ("a:xph", "تراکنش‌های کاربر"),
    )
    C.KEY_RULES.extend([
        (re.compile(r"xp:(pk|pay|cn|ord|cc):.*"), r"xp:\1"),
        (re.compile(r"a:xpo:(pend|ok|rej):\d+"), r"a:xpo:\1"),
        (re.compile(r"a:(xpcq|xpcy|xpov|xpop|xpuv|xph):.+"), r"a:\1"),
        (re.compile(r"a:xpod:(ok|no):.+"), r"a:xpod:\1"),
        (re.compile(r"a:xpadj:(add|sub|msg):\d+"), r"a:xpadj:\1"),
    ])

def install():
    register_keys()
    C.ADMIN_VIEWS.update({"xp": v_xp, "xpv": v_xpv, "xpr": v_xpr, "xpc": v_xpc, "xpca": v_xpca, "xpcq": v_xpcq, "xpo": v_xpo,
                          "xpov": v_xpov, "xpu": v_xpu, "xpuv": v_xpuv, "xph": v_xph, "xpadjv": v_xpadjv})
    C.ADMIN_CBS.update({"xpt": cb_xpt, "xpa": cb_xpa, "xps": cb_xps, "xpr": cb_xpr, "xpca": cb_xpca, "xpcy": cb_xpcy, "xpu": cb_xpu,
                        "xpod": cb_xpod, "xpop": cb_xpop, "xpadj": cb_xpadj})
    C.ADMIN_INPUTS.update({"xp_set": in_set, "xp_rate": in_rate, "xp_card": in_card, "xp_uid": in_uid, "xp_adj": in_adj})
    C.ADMIN_ROWS["menu"].append(lambda: [[B(f"🔮 مدیریت xp🔮 {C.tick(xpdb.on())}", callback_data="a:xp")]])
    C.PANEL_ROWS.append(rows_main)
    C.ENTRY_GATES.append(gate)
    C.START_GUARDS.append(start_guard)
    C.START_HOOKS.append(on_start)
    C.STARTUP.append(startup)
    C.HOOKS["ready"].append(on_ready)
    C.HOOKS["stop"].append(on_stop)
    C.HOOKS["explicit"].append(on_explicit)
    C.bot.on_callback_query(filters.regex(r"^xp:"), group=-50)(on_xp)
    C.bot.on_message(filters.private & filters.photo, group=-55)(on_photo)
    C.bot.on_message(filters.private & ~filters.photo & ~filters.contact & ~filters.command(["start", "logout"]), group=-55)(on_misc)
