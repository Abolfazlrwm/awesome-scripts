"""Registry of the 12 crypto USD providers (exact order from the spec).

Every fetch is `async (symbol_upper, timeout_ms) -> (price, change_percent)`.
Adding/removing a provider = editing the CRYPTO_PROVIDERS list at the bottom.
"""
import math
import re
from urllib.parse import quote
from . import clock, config, db
from .cache import CACHE
from .errors import ProviderError
from .http import get_json
from .numbers import calc_pct, parse_price_result, to_num
from .probe import Provider
SYMBOL_RE = re.compile(config.SYMBOL_PATTERN)

def valid_symbol(s):
    return bool(s) and bool(SYMBOL_RE.fullmatch(s))

def _first(lst):
    if not isinstance(lst, (list, tuple)) or not lst:
        raise ProviderError("empty")
    return lst[0]

def _obj(x):
    if not isinstance(x, dict):
        raise ProviderError("empty")
    return x

def url_coinbase(S):  return f"https://api.exchange.coinbase.com/products/{S}-USD/stats"
def url_bybit(S):     return f"https://api.bybit.com/v5/market/tickers?category=spot&symbol={S}USDT"
def url_kucoin(S):    return f"https://api.kucoin.com/api/v1/market/stats?symbol={S}-USDT"
def url_mexc(S):      return f"https://api.mexc.com/api/v3/ticker/24hr?symbol={S}USDT"
def url_coinex(S):    return f"https://api.coinex.com/v2/spot/ticker?market={S}USDT"
def url_bingx(S):     return f"https://open-api.bingx.com/openApi/spot/v1/ticker/24hr?symbol={S}-USDT"
def url_kraken(S):    return f"https://api.kraken.com/0/public/Ticker?pair={kraken_code(S)}USD"
def url_bitstamp(S):  return f"https://www.bitstamp.net/api/v2/ticker/{S.lower()}usd/"
def url_gate(S):      return f"https://api.gateio.ws/api/v4/spot/tickers?currency_pair={S}_USDT"
def url_xt(S):        return f"https://sapi.xt.com/v4/public/ticker/24h?symbol={S.lower()}_usdt"
def url_cryptocom(S): return f"https://api.crypto.com/exchange/v1/public/get-tickers?instrument_name={S}_USDT"
def url_cg_search(S): return f"https://api.coingecko.com/api/v3/search?query={quote(S, safe='')}"
def url_llama(cg_id): return f"https://coins.llama.fi/prices/current/coingecko:{quote(str(cg_id), safe='')}"

def kraken_code(S):
    return {"BTC": "XBT", "DOGE": "XDG"}.get(S, S)

async def fetch_coinbase(S, t):
    j = _obj(await get_json(url_coinbase(S), t))
    return parse_price_result(j.get("last"), calc_pct(j.get("last"), j.get("open")))

async def fetch_bybit(S, t):
    j = await get_json(url_bybit(S), t)
    row = _first(((j.get("result") or {}).get("list")))
    return parse_price_result(row.get("lastPrice"), to_num(row.get("price24hPcnt")) * 100)

async def fetch_kucoin(S, t):
    j = await get_json(url_kucoin(S), t)
    d = j.get("data")
    if not d:
        raise ProviderError("empty")
    return parse_price_result(d.get("last"), to_num(d.get("changeRate")) * 100)

async def fetch_mexc(S, t):
    j = _obj(await get_json(url_mexc(S), t))
    return parse_price_result(j.get("lastPrice"), calc_pct(j.get("lastPrice"), j.get("openPrice")))

async def fetch_coinex(S, t):
    j = await get_json(url_coinex(S), t)
    row = _first(j.get("data"))
    return parse_price_result(row.get("last"), calc_pct(row.get("last"), row.get("open")))

async def fetch_bingx(S, t):
    j = await get_json(url_bingx(S), t)
    d = j.get("data")
    if isinstance(d, list):
        d = d[0] if d else None
    if not d:
        raise ProviderError("empty")
    return parse_price_result(d.get("lastPrice"), to_num(d.get("priceChangePercent")))

async def fetch_kraken(S, t):
    j = await get_json(url_kraken(S), t)
    err = j.get("error")
    if err:
        raise ProviderError(str(err[0]))
    res = j.get("result")
    if not res:
        raise ProviderError("empty")
    row = next(iter(res.values()))
    price = (row.get("c") or [None])[0]
    return parse_price_result(price, calc_pct(price, row.get("o")))

async def fetch_bitstamp(S, t):
    j = _obj(await get_json(url_bitstamp(S), t))
    last = j.get("last")
    pc = to_num(j.get("percent_change_24"))
    return parse_price_result(last, pc if math.isfinite(pc) else calc_pct(last, j.get("open")))

async def fetch_gate(S, t):
    j = await get_json(url_gate(S), t)
    row = _first(j)
    return parse_price_result(row.get("last"), to_num(row.get("change_percentage")))

async def fetch_xt(S, t):
    j = await get_json(url_xt(S), t)
    row = _first(j.get("result"))
    return parse_price_result(row.get("c"), to_num(row.get("cr")) * 100)

async def fetch_cryptocom(S, t):
    j = await get_json(url_cryptocom(S), t)
    row = _first(((j.get("result") or {}).get("data")))
    return parse_price_result(row.get("a"), to_num(row.get("c")) * 100)

async def resolve_cg_id(S):
    key = f"cg:{S}"
    hit = CACHE.get(key, config.CG_ID_TTL_S)
    if hit:
        return hit
    try:
        cg = db.symbol_get(S)
    except Exception:
        cg = None
    if cg:
        CACHE.set(key, cg)
        return cg
    j = await get_json(url_cg_search(S), config.CG_SEARCH_TIMEOUT_MS)
    coins = j.get("coins") if isinstance(j, dict) else None
    for c in coins or []:
        if str(c.get("symbol", "")).upper() == S and c.get("id"):
            cg = c["id"]
            break
    else:
        raise ProviderError("no_cg_id")
    try:
        db.symbol_put(S, cg, clock.time_ms())
    except Exception:
        pass
    CACHE.set(key, cg)
    return cg

async def fetch_defillama(S, t):
    cg = await resolve_cg_id(S)
    j = await get_json(url_llama(cg), t)
    item = ((j.get("coins") or {}).get(f"coingecko:{cg}"))
    if not item:
        raise ProviderError("empty")
    return parse_price_result(item.get("price"), 0)

CRYPTO_PROVIDERS = [
    Provider("Coinbase",   "A", 2800, fetch_coinbase),
    Provider("Bybit",      "A", 2800, fetch_bybit),
    Provider("KuCoin",     "A", 2800, fetch_kucoin),
    Provider("MEXC",       "A", 2800, fetch_mexc),
    Provider("CoinEx",     "A", 2800, fetch_coinex),
    Provider("BingX",      "A", 2800, fetch_bingx),
    Provider("Kraken",     "B", 3200, fetch_kraken),
    Provider("Bitstamp",   "B", 3200, fetch_bitstamp),
    Provider("Gate.io",    "B", 3200, fetch_gate),
    Provider("XT.com",     "B", 3200, fetch_xt),
    Provider("Crypto.com", "C", 3200, fetch_cryptocom),
    Provider("DefiLlama",  "C", 3200, fetch_defillama),
]
