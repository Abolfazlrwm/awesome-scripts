"""Coin alias tables + alias search with letter/digit boundaries."""
import re
from collections import namedtuple
from .textnorm import B_AFTER, B_BEFORE, normalize_query_text
COIN_ALIASES = {
    "BTC": ["BTC", "BITCOIN", "بیت کوین", "بیتکوین", "بیت‌کوین", "بیت"],
    "ETH": ["ETH", "ETHEREUM", "اتریوم", "اتر", "ایث"],
    "SOL": ["SOL", "SOLANA", "سولانا", "سول"],
    "BNB": ["BNB", "BINANCE", "بایننس کوین", "بایننسکوین", "بی ان بی"],
    "XRP": ["XRP", "RIPPLE", "ریپل"],
    "DOGE": ["DOGE", "DOGECOIN", "دوج کوین", "دوجکوین", "دوج"],
    "TON": ["TON", "TONCOIN", "تون کوین", "تونکوین", "تون"],
    "ADA": ["ADA", "CARDANO", "کاردانو", "آدا"],
    "TRX": ["TRX", "TRON", "ترون"],
    "AVAX": ["AVAX", "AVALANCHE", "اولنچ", "آوالانچ"],
    "LINK": ["LINK", "CHAINLINK", "چین لینک", "چینلینک"],
    "DOT": ["DOT", "POLKADOT", "پولکادات"],
    "SHIB": ["SHIB", "SHIBA", "شیبا", "شیبا اینو"],
    "PEPE": ["PEPE", "پپه"],
    "NOT": ["NOT", "NOTCOIN", "نات کوین", "ناتکوین", "نات"],
}
POPULAR = ("BTC", "ETH", "SOL", "BNB", "XRP", "DOGE", "TON", "ADA")
_AMBIGUOUS_RAW = ["not", "link", "dot", "ton", "sol", "ada", "نات", "تون", "بیت", "اتر", "سول", "آدا", "دوج",
                  "ایث", "شیبا", "اولنچ"]

AMBIGUOUS = {normalize_query_text(a) for a in _AMBIGUOUS_RAW}
ALIAS_MAP = {}
for _sym, _names in COIN_ALIASES.items():
    for _n in _names:
        ALIAS_MAP.setdefault(normalize_query_text(_n), _sym)

_ALT = "|".join(re.escape(a) for a in sorted(ALIAS_MAP, key=lambda a: (-len(a), a)))
COIN_RE = re.compile(f"{B_BEFORE}(?:{_ALT}){B_AFTER}")
CoinHit = namedtuple("CoinHit", "symbol alias start end")

def find_coins(text):
    """All non-overlapping alias hits, in text order."""
    return [CoinHit(ALIAS_MAP[m.group(0)], m.group(0), m.start(), m.end()) for m in COIN_RE.finditer(text)]

def find_coin_in_text(text):
    """Earliest alias wins; on a tie at the same position the longer alias wins."""
    m = COIN_RE.search(text)
    return CoinHit(ALIAS_MAP[m.group(0)], m.group(0), m.start(), m.end()) if m else None

def is_ambiguous(alias):
    return normalize_query_text(alias) in AMBIGUOUS
