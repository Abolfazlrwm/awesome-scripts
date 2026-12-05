"""Fiat / gold / coin / oil free-market data (Nabz market.json) and its query parser."""
import asyncio
import logging
import re
from datetime import datetime
from . import clock, config
from .cache import CACHE
from .errors import ProviderError
from .fmt import format_magnitude
from .http import get_json, single_flight
from .numbers import market_num
from .textnorm import NOT_LETTER_AFTER, clean_query, normalize_query_text
log = logging.getLogger("sikoself.price")
CURRENCIES = [
    ("usd", "دلار آمریکا", ["دلار", "دلار آمریکا", "دلار امریکا", "dollar", "usd"]),
    ("eur", "یورو اروپا", ["یورو", "یورو اروپا", "euro", "eur"]),
    ("aed", "درهم امارات", ["درهم", "درهم امارات", "dirham", "aed"]),
    ("try", "لیر ترکیه", ["لیر", "لیر ترکیه", "lira"]),
    ("gbp", "پوند انگلیس", ["پوند", "پوند انگلیس", "pound", "gbp"]),
    ("cad", "دلار کانادا", ["دلار کانادا", "cad"]),
    ("aud", "دلار استرالیا", ["دلار استرالیا", "aud"]),
    ("cny", "یوان چین", ["یوان", "یوان چین", "yuan", "cny"]),
    ("rub", "روبل روسیه", ["روبل", "روبل روسیه", "rub"]),
    ("myr", "رینگیت مالزی", ["رینگیت", "رینگیت مالزی", "myr"]),
    ("iqd", "دینار عراق", ["دینار عراق"]),
    ("gel", "لاری گرجستان", ["لاری", "لاری گرجستان"]),
    ("omr", "ریال عمان", ["ریال عمان"]),
    ("azn", "منات آذربایجان", ["منات آذربایجان"]),
    ("amd", "درام ارمنستان", ["درام ارمنستان"]),
    ("thb", "بات تایلند", ["بات تایلند", "thb"]),
    ("inr", "روپیه هند", ["روپیه هند", "inr"]),
    ("jpy", "ین ژاپن", ["ین", "ین ژاپن", "yen", "jpy"]),
    ("sar", "ریال عربستان", ["ریال عربستان", "sar"]),
    ("chf", "فرانک سوئیس", ["فرانک", "فرانک سوئیس", "chf"]),
    ("qar", "ریال قطر", ["ریال قطر", "qar"]),
    ("afn", "افغانی افغانستان", ["افغانی", "افغانی افغانستان"]),
    ("sek", "کرون سوئد", ["کرون سوئد", "sek"]),
    ("krw", "وون کره جنوبی", ["وون", "وون کره", "وون کره جنوبی", "krw"]),
    ("nok", "کرون نروژ", ["کرون نروژ", "nok"]),
    ("sgd", "دلار سنگاپور", ["دلار سنگاپور", "sgd"]),
    ("hkd", "دلار هنگ‌کنگ", ["دلار هنگ کنگ", "دلار هنگکنگ", "hkd"]),
    ("nzd", "دلار نیوزیلند", ["دلار نیوزیلند", "nzd"]),
    ("kwd", "دینار کویت", ["دینار کویت", "kwd"]),
    ("bhd", "دینار بحرین", ["دینار بحرین", "bhd"]),
    ("tjs", "سامانی تاجیکستان", ["سامانی", "سامانی تاجیکستان"]),
    ("dkk", "کرون دانمارک", ["کرون دانمارک", "dkk"]),
    ("tmt", "منات ترکمنستان", ["منات ترکمنستان"]),
    ("kgs", "سوم قرقیزستان", ["سوم قرقیزستان"]),
    ("brl", "رئال برزیل", ["رئال", "رئال برزیل", "ریال برزیل", "brl"]),
    ("syp", "لیر سوریه", ["لیر سوریه"]),
    ("pkr", "روپیه پاکستان", ["روپیه پاکستان", "pkr"]),
    ("ars", "پزو آرژانتین", ["پزو", "پزو آرژانتین"]),
]
GOLD = [
    ("coin_emami", "سکه تمام امامی (طرح جدید)", ["سکه امامی", "سکه تمام", "سکه تمام امامی", "سکه طرح جدید"]),
    ("coin_bahar", "سکه بهار آزادی (طرح قدیم)", ["سکه بهار آزادی", "سکه بهار", "بهار آزادی", "سکه طرح قدیم"]),
    ("coin_half", "نیم سکه بهار آزادی", ["نیم سکه", "نیمسکه", "نیم سکه بهار آزادی"]),
    ("coin_quarter", "ربع سکه بهار آزادی", ["ربع سکه", "ربع سکه بهار آزادی"]),
    ("coin_gram", "سکه گرمی", ["سکه گرمی"]),
    ("gold_18k", "طلای ۱۸ عیار (هر گرم)", ["طلا", "طلای 18", "طلای 18 عیار", "طلا 18", "طلا 18 عیار", "gold"]),
    ("gold_mesghal", "مثقال طلا (آبشده)", ["مثقال", "مثقال طلا", "مثقال آبشده", "طلای آبشده", "آبشده"]),
    ("gold_ounce", "انس جهانی طلا (USD)", ["انس", "انس طلا", "انس جهانی", "انس جهانی طلا", "اونس", "اونس طلا",
                                           "ounce", "xau"]),
    ("oil", "نفت خام برنت / اوپک (USD)", ["نفت", "نفت برنت", "نفت خام", "برنت", "brent", "oil"]),
]
CURRENCY_TABLE_ALIASES = ["ارز", "ارزها", "نرخ ارز", "قیمت ارز", "قیمت ارزها", "نرخ ارزها", "نرخ بازار",
                          "قیمت بازار", "بازار آزاد", "جدول نرخ", "جدول نرخ ها", "نرخ ها", "قیمت ها"]
GOLD_TABLE_ALIASES = ["سکه", "سکه ها", "قیمت سکه", "نرخ سکه", "طلا و سکه", "سکه و طلا", "قیمت طلا و سکه",
                      "نرخ طلا و سکه"]
TABLE_TITLES = {"currency": "نرخ ارزهای بازار آزاد", "gold": "نرخ سکه، طلا و کامودیتی"}
ITEM_NAME = {k: n for k, n, _ in CURRENCIES + GOLD}
USD_ITEMS = {"gold_ounce", "oil"}
SOURCE_KEYS = {"gold_ounce": ("gold_ounce", "usd_xau"), "oil": ("oil",)}
ALL_KEYS = [k for k, _, _ in CURRENCIES + GOLD]

def build_alias_index():
    """normalized alias -> ('item', key) | ('table', 'currency'|'gold').
    Later definitions overwrite earlier ones: items, then currency table, then gold table."""
    idx = {}
    for key, _, aliases in CURRENCIES + GOLD:
        for a in aliases:
            idx[normalize_query_text(a)] = ("item", key)
    for a in CURRENCY_TABLE_ALIASES:
        idx[normalize_query_text(a)] = ("table", "currency")
    for a in GOLD_TABLE_ALIASES:
        idx[normalize_query_text(a)] = ("table", "gold")
    return idx

ALIAS_INDEX = build_alias_index()
_PREFIX = re.compile(r"^(?:قیمت|نرخ|price|الان|امروز)\s+")
_SUFFIX = re.compile(r"\s+(?:قیمت|نرخ|price|چنده|چقدره|چقدر|چند|چیه|الان|امروز)$")
_AMOUNT = re.compile(rf"^(\d+(?:\.\d+)?)(?:\s*(هزار|میلیون|میلیارد|k|m|b){NOT_LETTER_AFTER})?\s*(?:عدد|واحد|تا)?\s*(.+)$")
_MULT = {"هزار": 1e3, "میلیون": 1e6, "میلیارد": 1e9, "k": 1e3, "m": 1e6, "b": 1e9}

class MarketQuery:
    def __init__(self, kind, key, amount=1.0):
        self.kind, self.key, self.amount = kind, key, amount

    def __repr__(self):
        return f"MarketQuery({self.kind},{self.key},{self.amount})"

    def __eq__(self, o):
        return isinstance(o, MarketQuery) and (self.kind, self.key, self.amount) == (o.kind, o.key, o.amount)

def parse_market_query(raw):
    text = clean_query(raw or "")
    if not text or len(text) > config.MARKET_QUERY_MAX_LEN:
        return None
    original = text
    for _ in range(3):
        t = _SUFFIX.sub("", _PREFIX.sub("", text, count=1), count=1).strip()
        if t == text:
            break
        text = t
    if not text:
        return None
    hit = ALIAS_INDEX.get(text)
    if hit:
        return MarketQuery(hit[0], hit[1])
    m = _AMOUNT.match(text)
    if m:
        amount = float(m.group(1)) * _MULT.get(m.group(2), 1.0)
        hit = ALIAS_INDEX.get(m.group(3).strip())
        if hit:
            if hit[0] != "item" or not (0 < amount <= config.MARKET_AMOUNT_MAX):
                return None
            return MarketQuery("item", hit[1], amount)
    if original != text:
        hit = ALIAS_INDEX.get(original)
        if hit and hit[0] == "table":
            return MarketQuery("table", hit[1])
    return None

LAST_GOOD = {"data": None}

def extract_market(root):
    """Parse the JSON root into the compact result. Raises ProviderError on bad data."""
    if not isinstance(root, dict):
        raise ProviderError("market_bad_root")
    v = {}
    for key in ALL_KEYS:
        for src in SOURCE_KEYS.get(key, (key,)):
            n = market_num(root.get(src))
            if n is not None:
                v[key] = n
                break
    if len(v) < config.MARKET_MIN_ITEMS:
        raise ProviderError("market_empty")
    date = root.get("date_shamsi_full") or root.get("date_shamsi") or ""
    return {"v": v, "updated_at": str(root.get("updated_at") or "")[:25],
            "date": str(date)[:40], "time": str(root.get("time") or "")[:10]}

async def _download():
    return extract_market(await get_json(config.MARKET_URL, config.MARKET_TIMEOUT_MS))

async def get_market(fresh=False):
    """-> dict(v, updated_at, date, time, stale) or None. Memory cache 90 s; `fresh` bypasses it.
    On error the last good data is returned with stale=True."""
    if not fresh:
        hit = CACHE.get("market_mem", config.MARKET_TTL_S)
        if hit is not None:
            return dict(hit, stale=False)
    key = "market_json_fresh" if fresh else "market_json"

    async def work():
        try:
            data = await _download()
        except asyncio.CancelledError:
            raise
        except Exception as e:
            log.warning("market fetch failed: %s", e)
            lg = LAST_GOOD["data"]
            return dict(lg, stale=True) if lg else None
        CACHE.set("market_mem", data)
        LAST_GOOD["data"] = data
        return dict(data, stale=False)
    return await single_flight(key, work)

def gregorian_to_jalali(gy, gm, gd):
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = (355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400 + gd + g_d_m[gm - 1])
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm, jd = 1 + days // 31, 1 + days % 31
    else:
        jm, jd = 7 + (days - 186) // 30, 1 + (days - 186) % 30
    return jy, jm, jd

def _parse_updated(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(s[:19] if fmt.endswith("%S") else s[:16], fmt)
        except ValueError:
            continue
    return None

def updated_age_ms(updated_at, now_ms=None):
    """Tehran-local 'YYYY-MM-DD HH:MM[:SS]' -> age in ms; None if unparsable or >1h in the future."""
    dt = _parse_updated(updated_at)
    if dt is None:
        return None
    naive_ms = int((dt - datetime(1970, 1, 1)).total_seconds() * 1000)
    utc_ms = naive_ms - config.TEHRAN_OFFSET_MS
    age = (clock.time_ms() if now_ms is None else now_ms) - utc_ms
    return None if age < -config.MARKET_FUTURE_TOLERANCE_MS else max(0, age)

def fmt_ago(age_ms):
    mins = int(age_ms // 60_000)
    if mins < 1:
        return "چند لحظه پیش"
    if mins < 60:
        return f"{mins} دقیقه پیش"
    hours = mins // 60
    if hours < 24:
        return f"{hours} ساعت پیش"
    return f"{hours // 24} روز پیش"

def item_price_text(key, v):
    if v is None:
        return "در دسترس نیست"
    if key in USD_ITEMS:
        return f"{format_magnitude(v, 2)} دلار"
    return f"{format_magnitude(v, 0)} تومان"

def footer(data, now_ms=None):
    dt = _parse_updated(data.get("updated_at", ""))
    date = data.get("date") or ""
    tm = data.get("time") or ""
    if dt and not date:
        jy, jm, jd = gregorian_to_jalali(dt.year, dt.month, dt.day)
        date = f"{jy}/{jm:02d}/{jd:02d}"
    if dt and not tm:
        tm = dt.strftime("%H:%M")
    age = updated_age_ms(data.get("updated_at", ""), now_ms)
    when = " — ".join(x for x in (date, tm) if x)
    line = "آخرین بروزرسانی: " + (when or "نامشخص")
    if age is not None:
        line += f" ({fmt_ago(age)})"
    lines = [line, "منبع: نبض بازار"]
    if data.get("stale") or (age is not None and age > config.MARKET_OLD_AFTER_MS):
        lines.append("نرخ‌ها ممکن است قدیمی باشند")
    return "\n".join(lines)

def render(q, data, now_ms=None, esc=lambda s: s):
    """MarketQuery + data -> plain/HTML text (callers pass `esc` for HTML escaping of names)."""
    v = data["v"]
    if q.kind == "table":
        keys = [k for k, _, _ in (CURRENCIES if q.key == "currency" else GOLD)]
        body = "\n".join(f"{esc(ITEM_NAME[k])}: {item_price_text(k, v.get(k))}" for k in keys)
        head = f"💱 <b>{TABLE_TITLES[q.key]}</b>"
        return f"{head}\n\n{body}\n\n{footer(data, now_ms)}"
    key = q.key
    price = v.get(key)
    head = f"💱 <b>{esc(ITEM_NAME[key])}</b>"
    if price is None:
        return f"{head}\n\nدر دسترس نیست\n\n{footer(data, now_ms)}"
    lines = [head, "", item_price_text(key, price)]
    if q.amount != 1:
        amt = format_magnitude(q.amount, 0) if float(q.amount).is_integer() else format_magnitude(q.amount, 4).rstrip("0").rstrip(".")
        lines.append(f"{amt} واحد = {item_price_text(key, price * q.amount)}")
    return "\n".join(lines) + f"\n\n{footer(data, now_ms)}"
