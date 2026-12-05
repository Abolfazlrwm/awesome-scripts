"""Glue-free application layer: query text in -> HTML text out.

Routing order for every message: 1) market (currency/gold/coin/oil), 2) crypto.
So "۱۰ دلار" is answered by the market section, not by fiat_convert.
"""
import asyncio
import html
from . import clock, config, consensus, health, market, nlp, providers, toman_providers
from .aggregate import aggregate_prices
from .coins import find_coin_in_text
from .fmt import coin_qty, format_magnitude, toman_smart, usd_smart
from .numbers import finite
from .probe import probe_round
from .textnorm import clean_query
NOT_FOUND = "نماد در هیچ‌یک از صرافی‌های متصل یافت نشد یا شبکه موقتاً دچار اختلال است"
TOO_BIG = "عدد واردشده بیش از حد بزرگ است"
NO_RATE = "نرخ تومان موقتاً در دسترس نیست"
MARKET_DOWN = "نرخ بازار موقتاً در دسترس نیست"
UNDERSTAND = "متوجه درخواست نشدم. نمونه: <code>.قیمت بیت کوین</code> | <code>.قیمت ۲ اتریوم به تومان</code>"
FRESH_WORDS = {"تازه", "رفرش", "fresh", "refresh"}

def esc(s):
    return html.escape(str(s), quote=False)

def split_fresh(text):
    """'تازه بیت کوین' -> (True, 'بیت کوین')"""
    parts = (text or "").strip().split(None, 1)
    if parts and parts[0].lower() in FRESH_WORDS:
        return True, (parts[1] if len(parts) > 1 else "")
    return False, (text or "").strip()

def change_text(ch):
    ch = ch if finite(ch) else 0.0
    icon = "🟢" if ch > 0 else "🔴" if ch < 0 else "⚪"
    return f"{icon} {ch:+.2f}%"

def meta_lines(price):
    age_s = int(max(0, price.get("ageMs", 0)) // 1000)
    return [f"🏦 منبع: {esc(price['source'])}",
            f"🎯 اطمینان: {int(price['confidence'])}%",
            f"⏱ سن داده: {age_s} ثانیه"]

def rate_line(rate):
    if not rate:
        return f"⚠️ {NO_RATE}"
    return f"💱 نرخ تتر: <code>{format_magnitude(rate['rate'], 0)}</code> تومان"

def price_card(sym, price, rate):
    tmn = (f"<code>{toman_smart(price['price'] * rate['rate'])}</code> تومان" if rate else NO_RATE)
    lines = [f"🪙 <b>{esc(sym)}</b>", "",
             f"💵 دلار: <code>{usd_smart(price['price'])}</code>",
             f"🇮🇷 تخمین تومان: {tmn}",
             f"📊 تغییر ۲۴ساعته: {change_text(price.get('change', 0))}"]
    lines += meta_lines(price)
    if rate:
        lines.append(rate_line(rate))
    return "\n".join(lines)

async def _rate():
    try:
        return await consensus.fetch_consensus_toman()
    except Exception:
        return None

async def _price(sym, fresh):
    try:
        return await consensus.fetch_consensus_price(sym, fresh=fresh)
    except Exception:
        return None

async def crypto_answer(p, fresh=False):
    """ParsedCrypto -> HTML text."""
    for v in (p.amount, p.fiat_amount):
        if not finite(v) or v > config.MAX_VALUE:
            return TOO_BIG
    if p.mode == "fiat_convert":
        rate = await _rate()
        if not rate:
            return f"❌ {NO_RATE}"
        r = rate["rate"]
        if p.fiat_unit == "TMN":
            usd, tmn = p.fiat_amount / r, p.fiat_amount
        else:
            usd, tmn = p.fiat_amount, p.fiat_amount * r
        src = f"<code>{toman_smart(tmn)}</code> تومان" if p.fiat_unit == "TMN" else f"<code>{usd_smart(usd)}</code>"
        return "\n".join([f"💱 <b>تبدیل</b>", "", f"{src} =",
                          f"💵 <code>{usd_smart(usd)}</code>",
                          f"🇮🇷 <code>{toman_smart(tmn)}</code> تومان", rate_line(rate)])
    sym = p.symbol
    price, rate = await asyncio.gather(_price(sym, fresh), _rate())
    if not price:
        return f"❌ {NOT_FOUND}"
    if p.mode == "fiat_to_coin":
        if p.fiat_unit == "TMN" and not rate:
            return f"❌ {NO_RATE}"
        usd = p.fiat_amount / rate["rate"] if p.fiat_unit == "TMN" else p.fiat_amount
        qty = usd / price["price"]
        tmn = usd * rate["rate"] if rate else None
        src = (f"<code>{toman_smart(p.fiat_amount)}</code> تومان" if p.fiat_unit == "TMN"
               else f"<code>{usd_smart(p.fiat_amount)}</code>")
        lines = ["🔁 <b>تبدیل به ارز دیجیتال</b>", "", f"{src} ≈",
                 f"🪙 <code>{coin_qty(qty)}</code> {esc(sym)}",
                 f"💵 <code>{usd_smart(usd)}</code>"]
        if tmn is not None:
            lines.append(f"🇮🇷 <code>{toman_smart(tmn)}</code> تومان")
        lines += meta_lines(price)
        lines.append(rate_line(rate))
        return "\n".join(lines)
    if p.amount == 1 and not p.convert_to:
        return price_card(sym, price, rate)
    total_usd = price["price"] * p.amount
    if p.convert_to and p.convert_to not in ("TMN", "USD"):
        target = await _price(p.convert_to, fresh)
        if target:
            qty = total_usd / target["price"]
            exr = price["price"] / target["price"]
            lines = ["🔁 <b>تبدیل ارز دیجیتال</b>", "",
                     f"<code>{coin_qty(p.amount)}</code> {esc(sym)} =",
                     f"🪙 <code>{coin_qty(qty)}</code> {esc(p.convert_to)}",
                     f"📐 نرخ: 1 {esc(sym)} = <code>{exr:.8f}</code> {esc(p.convert_to)}",
                     f"🏦 منبع: {esc(price['source'])} | {esc(target['source'])}",
                     f"🎯 اطمینان: {int(min(price['confidence'], target['confidence']))}%"]
            return "\n".join(lines)
    lines = ["🔁 <b>محاسبه</b>", "", f"<code>{coin_qty(p.amount)}</code> {esc(sym)} =",
             f"💵 <code>{usd_smart(total_usd)}</code>"]
    lines.append(f"🇮🇷 <code>{toman_smart(total_usd * rate['rate'])}</code> تومان" if rate else f"⚠️ {NO_RATE}")
    lines.append(f"💲 هر واحد: <code>{usd_smart(price['price'])}</code> | {change_text(price.get('change', 0))}")
    lines += meta_lines(price)
    return "\n".join(lines)

_TETHER_NOISE = {"قیمت", "نرخ", "price", "الان", "امروز", "چنده", "چقدره", "چقدر", "چند", "چیه"}
TETHER_WORDS = {"تتر", "usdt", "tether", "تتر تومان", "نرخ تتر", "قیمت تتر"}

def is_tether_query(text):
    """'تتر' / 'قیمت تتر' / 'usdt' (the rate itself, not a conversion)."""
    t = " ".join(w for w in clean_query(text).split() if w not in _TETHER_NOISE)
    return t in TETHER_WORDS

async def tether_card():
    rate = await _rate()
    if not rate:
        return f"❌ {NO_RATE}"
    age_s = int(max(0, rate.get("ageMs", 0)) // 1000)
    return "\n".join(["💱 <b>تتر (USDT)</b>", "",
                      f"🇮🇷 <code>{format_magnitude(rate['rate'], 0)}</code> تومان",
                      f"🏦 منبع: {esc(rate['source'])}",
                      f"🎯 اطمینان: {int(rate['confidence'])}%",
                      f"⏱ سن داده: {age_s} ثانیه"])

async def market_answer(q, fresh=False):
    data = await market.get_market(fresh=fresh)
    if not data:
        return f"❌ {MARKET_DOWN}"
    return market.render(q, data, esc=esc)

async def answer_command(text, fresh=False):
    """Explicit `.قیمت <text>`: market first, then crypto (free symbols allowed). None = not understood."""
    q = market.parse_market_query(text)
    if q:
        return await market_answer(q, fresh)
    if is_tether_query(text):
        return await tether_card()
    p = nlp.parse_natural_crypto_query(text, allow_free=True)
    if p:
        return await crypto_answer(p, fresh)
    return None

async def answer_auto(raw, kind, allow_free=False):
    """Auto-reply path for incoming chat messages. kind: 'private' | 'group'.
    Market is checked first (it only matches whole-message alias queries), then the crypto gate."""
    q = market.parse_market_query(raw)
    if q:
        return await market_answer(q)
    p = nlp.gate_private(raw, allow_free=allow_free) if kind == "private" else nlp.gate_group(raw)
    if not p:
        return None
    out = await crypto_answer(p)
    return None if out in (f"❌ {NOT_FOUND}", f"❌ {NO_RATE}") else out

def toman_status():
    mode = consensus.toman_mode()
    manual = consensus.manual_rate()
    return (f"💱 <b>نرخ تتر (USDT→تومان)</b>\n\n"
            f"حالت: <b>{'دستی' if mode == 'manual' else 'خودکار'}</b>\n"
            f"نرخ دستی: <code>{format_magnitude(manual, 0) if manual else '—'}</code>\n"
            f"بازه‌ی معتبر خودکار: <code>{config.TOMAN_MIN:,}</code> تا <code>{config.TOMAN_MAX:,}</code>\n"
            f"TTL نمایش: <code>{consensus.display_ttl()}</code> ثانیه")

def _row(r, now):
    cd = max(0, (r["cooldown_until"] - now) // 1000) if r.get("cooldown_until") else 0
    body = (f"{r['price']:,.8g}" if r["ok"] else r["error"])
    return (f"{'✅' if r['ok'] else '❌'} {r['name']} [{r['tier']}] {body} | {r['latency']}ms"
            f" | score {r['score']:.1f}" + (f" | cooldown {cd}s" if cd else ""))

async def debug_report(arg):
    """Owner-only: probe EVERY provider (no health recording) and show price/latency/error."""
    a = clean_query(arg or "")
    toman = a in ("toman", "usdt_toman", "usdt toman", "تتر", "تومان", "نرخ تتر", "tether")
    if toman:
        registry, ptype, label, key = toman_providers.TOMAN_PROVIDERS, "toman", "USDT→Toman", None
    else:
        hit = find_coin_in_text(a)
        S = (hit.symbol if hit else (arg or "").strip().upper())
        if not providers.valid_symbol(S):
            return "❌ نماد نامعتبر است. نمونه: <code>.دیباگ قیمت BTC</code> یا <code>.دیباگ قیمت تتر</code>"
        registry, ptype, label, key = providers.CRYPTO_PROVIDERS, "usd", S, S
    hs = health.load_health(ptype)
    scored = [(p, health.provider_score(p.tier, hs.get(p.name))) for p in registry]
    now = clock.time_ms()
    results = await probe_round(scored, key, ptype)
    rows = [{"name": r.name, "tier": r.tier, "ok": r.ok, "price": r.price, "error": r.error or "?",
             "latency": r.latency_ms, "score": r.score,
             "cooldown_until": (hs.get(r.name) or {}).get("cooldown_until", 0)} for r in results]
    good = [r for r in results if r.ok and (not toman or toman_providers.valid_toman(r.price))]
    out = [f"🛠 <b>debug {esc(label)}</b> — {len(good)}/{len(results)} ok", "",
           "<pre>" + esc("\n".join(_row(r, now) for r in rows)) + "</pre>"]
    if good:
        agg = aggregate_prices(good)
        out.append(f"\n🎯 consensus: <code>{agg['price']:,.8g}</code> | {esc(agg['best'])} +{agg['count'] - 1}"
                   f" | conf {agg['confidence']}%")
    return "\n".join(out)[:3900]
