"""💹 قیمت لحظه‌ای: کریپتو، ارز، سکه/طلا، نفت و تتر.

Telegram glue only. All logic lives in the pure `pricing` package.

Commands
  .قیمت <متن>            پرسش قیمت/تبدیل (فارسی و انگلیسی)         ← همه
  .قیمت تازه <متن>        بدون کش (رفرش)
  .قیمت روشن|خاموش        روشن/خاموش کردن ابزار
  .قیمت خودکار ...        پاسخ خودکار به پیام‌های دیگران (پیش‌فرض خاموش)
  .قیمت ttl [ثانیه]       TTL کش نمایش                                 ← فقط مالک
  .تتر [مبلغ|خودکار|وضعیت] نرخ تتر؛ تنظیم دستی/خودکار                   ← تنظیم فقط مالک
  .دیباگ قیمت <نماد>      نتیجه‌ی تک‌تک ارائه‌دهنده‌ها                   ← فقط مالک
"""
import re
import time
import core as C
from pricing import config as PC
from pricing import consensus, service
from pricing import db as pdb
from pricing.textnorm import normalize_digits
from pyrogram.enums import ChatType, ParseMode
from . import store, util
FEAT = "price"
LABEL = "💹 قیمت"
RESULT_TTL = 120
STATE = {}
COOL, CHATRATE = {}, {}
COOL_S, CHAT_MAX, MAX_LEN = 15, 6, 200
USAGE = (
    "💹 <b>قیمت لحظه‌ای</b>\n\n"
    "<b>کریپتو</b>\n"
    "<code>.قیمت بیت کوین</code> | <code>.قیمت eth</code>\n"
    "<code>.قیمت ۲ اتریوم به تومان</code> | <code>.قیمت 0.5 btc</code>\n"
    "<code>.قیمت ۵۰ میلیون تومان بیت کوین</code> | <code>.قیمت ۱۰۰ دلار btc</code>\n"
    "<code>.قیمت 1 btc to eth</code> | <code>.قیمت ۵ میلیون تومان چند دلار</code>\n\n"
    "<b>ارز، سکه، طلا، نفت</b>\n"
    "<code>.قیمت دلار</code> | <code>.قیمت ۱۰ یورو</code> | <code>.قیمت سکه امامی</code>\n"
    "<code>.قیمت ۲ نیم سکه</code> | <code>.قیمت طلا</code> | <code>.قیمت نفت برنت</code> | <code>.قیمت انس</code>\n"
    "<code>.قیمت ارز</code> | <code>.قیمت سکه</code> | <code>.قیمت طلا و سکه</code> ← جدول کامل\n\n"
    "<b>تتر</b>: <code>.تتر</code> | <code>.قیمت تتر</code>\n"
    "<b>بدون کش</b>: <code>.قیمت تازه بیت کوین</code>\n\n"
    "<b>پاسخ خودکار به پیام‌های دیگران</b> (پیش‌فرض خاموش)\n"
    "<code>.قیمت خودکار روشن</code> | <code>.قیمت خودکار خاموش</code>\n"
    "<code>.قیمت خودکار پیوی روشن</code> | <code>.قیمت خودکار گروه خاموش</code> | <code>.قیمت خودکار وضعیت</code>\n\n"
    "<b>فقط مالک</b>\n"
    "<code>.تتر 270000</code> ← نرخ دستی | <code>.تتر خودکار</code> | <code>.تتر وضعیت</code>\n"
    "<code>.قیمت ttl 180</code> (پیشنهاد: 60 / 180 / 300 / 600) | <code>.دیباگ قیمت BTC</code>\n"
    "<code>.قیمت روشن</code> | <code>.قیمت خاموش</code>")

def uid():
    return C.CUR.get()

def is_owner():
    return C.is_admin(uid())

async def deny(m):
    await C.reply(m, "⛔ این دستور فقط برای مالک ربات است.", ttl=15)

def load(u):
    st = {"on": bool(store.kget(u, "px_on", False)), "pv": bool(store.kget(u, "px_pv", True)),
          "gp": bool(store.kget(u, "px_gp", True)), "feat": bool(util.feat_on(u, FEAT))}
    STATE[u] = st
    return st

def startup():
    pdb.use(store.con())

def _auto_status(st):
    return (f"🤖 <b>پاسخ خودکار قیمت</b>: {C.tick(st['on'])}\n"
            f"💬 پیوی: {C.tick(st['pv'])} | 👥 گروه: {C.tick(st['gp'])}\n"
            "ℹ️ فقط به پیام‌های دیگران جواب می‌دهد، با کول‌داون ضداسپم؛ نمادهای ناشناس در پیوی نادیده گرفته می‌شوند.")

async def _auto_cmd(m, rest):
    u = uid()
    st = STATE.get(u) or load(u)
    w = rest.split(None, 1)
    sub, val = (w[0] if w else ""), (w[1].strip().lower() if len(w) > 1 else "")
    if sub.lower() in C.ON or sub.lower() in C.OFF:
        st["on"] = sub.lower() in C.ON
        store.kset(u, "px_on", st["on"])
        return await C.reply(m, f"🤖 پاسخ خودکار قیمت: {C.tick(st['on'])}")
    if sub in ("پیوی", "گروه") and val in (C.ON | C.OFF):
        k = "pv" if sub == "پیوی" else "gp"
        st[k] = val in C.ON
        store.kset(u, "px_" + k, st[k])
        return await C.reply(m, f"🤖 پاسخ خودکار قیمت در {sub}: {C.tick(st[k])}")
    await C.reply(m, _auto_status(st), ttl=30)

async def _ttl_cmd(m, rest):
    if not is_owner():
        return await deny(m)
    t = normalize_digits(rest)
    if not t:
        return await C.reply(m, f"⏱ TTL فعلی: <code>{consensus.display_ttl()}</code> ثانیه\n"
                                f"بازه‌ی مجاز {PC.PRICE_TTL_MIN_S} تا {PC.PRICE_TTL_MAX_S} | پیشنهاد: "
                                + " / ".join(str(x) for x in PC.PRICE_TTL_STEPS), ttl=30)
    try:
        v = consensus.set_display_ttl(int(float(t)))
    except ValueError:
        return await C.reply(m, f"❌ عدد بین {PC.PRICE_TTL_MIN_S} تا {PC.PRICE_TTL_MAX_S} ثانیه وارد کنید.", ttl=20)
    await C.reply(m, f"✅ TTL کش قیمت: <code>{v}</code> ثانیه")

async def cmd_price(m, a):
    if await util.toggle(m, a, FEAT, LABEL):
        STATE.pop(uid(), None)
        return
    w = a.split(None, 1)
    sub, rest = (w[0] if w else ""), (w[1].strip() if len(w) > 1 else "")
    if sub == "خودکار":
        return await _auto_cmd(m, rest)
    if sub.lower() == "ttl":
        return await _ttl_cmd(m, rest)
    if not a.strip() or sub in ("راهنما", "help"):
        return await C.reply(m, USAGE, ttl=90)
    if not await util.gate(m, FEAT, LABEL, "قیمت"):
        return
    fresh, text = service.split_fresh(a)
    if not text:
        return await C.reply(m, USAGE, ttl=90)
    await C.safe_edit(m, "⏳ در حال دریافت قیمت...")
    try:
        out = await service.answer_command(text, fresh)
    except Exception as e:
        C.log.exception("price command")
        return await C.reply(m, f"❌ خطا: {C.html.escape(str(e))[:200]}", ttl=20)
    if out is None:
        return await C.reply(m, service.UNDERSTAND, ttl=25)
    await C.reply(m, out, ttl=RESULT_TTL)

async def cmd_tether(m, a):
    a = a.strip()
    if not a:
        await C.safe_edit(m, "⏳ ...")
        return await C.reply(m, await service.tether_card(), ttl=RESULT_TTL)
    if not is_owner():
        return await deny(m)
    t = normalize_digits(a).lower()
    if t in ("خودکار", "auto"):
        consensus.set_auto()
        return await C.reply(m, "✅ نرخ تتر: <b>خودکار</b> (میانگین چندمنبعی)")
    if t in ("وضعیت", "status"):
        return await C.reply(m, service.toman_status(), ttl=40)
    t = re.sub(r"\s*(تومان|تومن)$", "", t)
    try:
        v = consensus.set_manual_rate(t)
    except ValueError:
        return await C.reply(
            m, f"❌ نرخ باید بزرگ‌تر از {PC.TOMAN_MANUAL_MIN_EXCL:,} و کوچک‌تر از {PC.TOMAN_MANUAL_MAX_EXCL:,} باشد.\n"
               "نمونه: <code>.تتر 270000</code> | <code>.تتر خودکار</code>", ttl=25)
    await C.reply(m, f"✅ نرخ تتر روی <b>دستی</b> قرار گرفت: <code>{v:,.0f}</code> تومان\n"
                     "برای برگشت: <code>.تتر خودکار</code>")

async def cmd_debug(m, a):
    if not is_owner():
        return await deny(m)
    a = a.strip()
    if a.startswith("قیمت"):
        a = a[len("قیمت"):].strip()
    if not a:
        return await C.reply(m, "ℹ️ نمونه: <code>.دیباگ قیمت BTC</code> | <code>.دیباگ قیمت تتر</code>", ttl=20)
    await C.safe_edit(m, "⏳ در حال تست همه‌ی ارائه‌دهنده‌ها...")
    await C.reply(m, await service.debug_report(a), ttl=120)

async def on_incoming(c, m):
    u = c.uid
    st = STATE.get(u) or load(u)
    if not (st["on"] and st["feat"]) or not m.text or len(m.text) > MAX_LEN:
        return
    usr = m.from_user
    if not usr or usr.is_self or usr.is_bot or m.via_bot or m.outgoing:
        return
    ty = m.chat.type
    if ty == ChatType.PRIVATE:
        kind = "private"
        if not st["pv"]:
            return
    elif ty in (ChatType.GROUP, ChatType.SUPERGROUP):
        kind = "group"
        if not st["gp"]:
            return
    else:
        return
    if m.text.startswith((".", "/")):
        return
    now = time.monotonic()
    key = (m.chat.id, usr.id)
    if now - COOL.get(key, 0) < COOL_S:
        return
    rate = [t for t in CHATRATE.get(m.chat.id, []) if now - t < 60]
    if len(rate) >= CHAT_MAX:
        return
    C.CUR.set(u)
    try:
        out = await service.answer_auto(m.text, kind, allow_free=False)
    except Exception as e:
        C.log.warning("price auto: %s", e)
        return
    if not out:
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
    kw = {"parse_mode": ParseMode.HTML, **C.lp_kw(False)}
    if kind == "group":
        kw["reply_to_message_id"] = m.id
    if getattr(m, "message_thread_id", None):
        kw["message_thread_id"] = m.message_thread_id
    try:
        await util.call(c.send_message, m.chat.id, out, **kw)
    except Exception as e:
        C.log.warning("price auto send: %s", e)

async def on_stop(u):
    STATE.pop(u, None)

async def on_erase(u):
    STATE.pop(u, None)
