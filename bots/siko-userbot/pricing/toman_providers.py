"""Registry of the 9 USDT->Toman providers (exact order from the spec). All results in Toman.

Every fetch is `async (None, timeout_ms) -> (price_toman, 0.0)`; the value goes through
range validation (config.TOMAN_MIN..TOMAN_MAX), otherwise `out_of_market_bounds`.
"""
import math
from . import clock, config
from .errors import ProviderError
from .http import get_json
from .numbers import to_num
from .probe import Provider

def valid_toman(v, lo=None, hi=None):
    """Range check used by every Toman provider and by the aggregation filter."""
    lo = config.TOMAN_MIN if lo is None else lo
    hi = config.TOMAN_MAX if hi is None else hi
    return isinstance(v, (int, float)) and math.isfinite(v) and lo <= v <= hi

def _checked(v):
    v = to_num(v)
    if not valid_toman(v):
        raise ProviderError("out_of_market_bounds")
    return v, 0.0

URL_BITPIN = "https://api.bitpin.ir/v1/mkt/markets/"
URL_TETHERLAND = "https://api.tetherland.com/currencies"
URL_NOBITEX_STATS = "https://apiv2.nobitex.ir/market/stats?srcCurrency=usdt&dstCurrency=rls"
URL_EXIR_TICKER = "https://api.exir.io/v2/ticker?symbol=usdt-irt"
URL_EXIR_BOOK = "https://api.exir.io/v2/orderbook?symbol=usdt-irt"
URL_TGJU = "https://call.tgju.org/ajax.json"
URL_TGJU5 = "https://call5.tgju.org/ajax.json"
URL_NAVASAN = "https://raw.githubusercontent.com/HosseinOdd/Navasan-API/main/data/fiat.json"

def url_nobitex_udf(now_s=None):
    now = int(clock.time_s() if now_s is None else now_s)
    return (f"https://apiv2.nobitex.ir/market/udf/history?symbol=USDTIRT&resolution=60"
            f"&from={now - 86400}&to={now}")

def _is_usdt_irt(m):
    if not isinstance(m, dict):
        return False
    if m.get("code") in ("USDT_IRT", "USDT_TMN"):
        return True
    c1, c2 = m.get("currency1") or {}, m.get("currency2") or {}
    return c1.get("code") == "USDT" and c2.get("code") == "IRT"

async def fetch_bitpin(_, t):
    j = await get_json(URL_BITPIN, t)
    results = j.get("results") if isinstance(j, dict) else j
    for m in results or []:
        if _is_usdt_irt(m):
            return _checked(m.get("price"))
    raise ProviderError("empty")

async def fetch_tetherland(_, t):
    j = await get_json(URL_TETHERLAND, t)
    return _checked(j["data"]["currencies"]["USDT"]["price"])

async def fetch_nobitex_stats(_, t):
    j = await get_json(URL_NOBITEX_STATS, t)
    return _checked(to_num(j["stats"]["usdt-rls"]["latest"]) / 10)

async def fetch_nobitex_udf(_, t):
    j = await get_json(url_nobitex_udf(), t)
    c = j.get("c")
    if not isinstance(c, list) or not c:
        raise ProviderError("empty")
    return _checked(c[-1])

async def fetch_exir_ticker(_, t):
    j = await get_json(URL_EXIR_TICKER, t)
    return _checked(j["last"])

async def fetch_exir_book(_, t):
    j = await get_json(URL_EXIR_BOOK, t)
    return _checked(j["usdt-irt"]["asks"][0][0])

async def _tgju(url, t):
    j = await get_json(url, t)
    cur = j["current"]
    item = cur.get("crypto_usdt") or cur.get("price_dollar_rl")
    return _checked(to_num(item["p"]) / 10)

async def fetch_tgju(_, t):
    return await _tgju(URL_TGJU, t)

async def fetch_tgju5(_, t):
    return await _tgju(URL_TGJU5, t)

async def fetch_navasan(_, t):
    j = await get_json(URL_NAVASAN, t)
    item = j.get("usd") or j.get("usdt")
    return _checked(item["value"])

TOMAN_PROVIDERS = [
    Provider("بیت‌پین (Bitpin)",           "A", 2800, fetch_bitpin),
    Provider("تترلند (TetherLand)",         "A", 2800, fetch_tetherland),
    Provider("نوبیتکس (Nobitex apiv2)",     "A", 2800, fetch_nobitex_stats),
    Provider("نوبیتکس کندل (Nobitex UDF)",  "A", 2800, fetch_nobitex_udf),
    Provider("اکسیر (Exir Ticker)",         "A", 2800, fetch_exir_ticker),
    Provider("اکسیر بوک (Exir Book)",       "B", 3000, fetch_exir_book),
    Provider("شبکه طلا و ارز (TGJU)",       "B", 3000, fetch_tgju),
    Provider("TGJU سرور ۵ (TGJU Call5)",    "B", 3000, fetch_tgju5),
    Provider("نوسان (Navasan CDN)",         "C", 3200, fetch_navasan),
]
