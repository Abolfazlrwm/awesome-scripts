"""Natural-language understanding of crypto queries (Persian + English) and the entry gates."""
import re
from dataclasses import dataclass
from . import config
from .coins import ALIAS_MAP, COIN_RE, find_coin_in_text, find_coins, is_ambiguous
from .textnorm import B_AFTER, B_BEFORE, NOT_LETTER_AFTER, clean_query
MULTIPLIERS = {"هزار": 1e3, "میلیون": 1e6, "میلیارد": 1e9, "تریلیون": 1e12, "k": 1e3, "m": 1e6, "b": 1e9}
_MULT = "|".join(sorted(MULTIPLIERS, key=len, reverse=True))
_UNIT = r"تومان|تومن|ریال|دلار|تتر|usdt|usd|\$"
_NUM = r"\d+(?:\.\d+)?"
_LEAD = r"(?<![\w.])"
FIAT_RE = re.compile(rf"{_LEAD}({_NUM})\s*(?:({_MULT}){NOT_LETTER_AFTER})?\s*({_UNIT}){NOT_LETTER_AFTER}")
FIAT_DOLLAR_PREFIX_RE = re.compile(rf"\$\s*({_NUM})(?:\s*({_MULT}){NOT_LETTER_AFTER})?")
ASKS_RE = re.compile(r"چند|چقدر|می ?شود|معادل|بخرم|چنده|چی")
TOMAN_WORD_RE = re.compile(rf"{B_BEFORE}(?:تومان|تومن|ریال){B_AFTER}")
DOLLAR_WORD_RE = re.compile(rf"{B_BEFORE}(?:دلار|تتر|usdt|usd){B_AFTER}|\$")
_BEFORE_NUM_RE = re.compile(rf"{_LEAD}({_NUM})\s*(?:({_MULT}){NOT_LETTER_AFTER})?\s*(?:عدد|واحد|تا)?\s*$")
_AFTER_NUM_RE = re.compile(rf"^\s*({_NUM})(?:\s*({_MULT}){NOT_LETTER_AFTER})?")
_ANY_NUM_RE = re.compile(_NUM)
FREE_EXCLUDED = {"usd", "usdt", "irr", "tmn", "price", "toman", "irt", "buy", "sell",
                 "to", "in", "unit", "units", "coin", "coins"}
_TOKEN_RE = re.compile(r"[a-z0-9]+")
_NUM_WITH_MULT_TOKEN = re.compile(r"^\d+(?:\.\d+)?[kmb]$")
FIAT_WORDS = {"تومان", "تومن", "ریال", "دلار", "تتر", "usdt", "usd", "$"}
MULT_WORDS = set(MULTIPLIERS)
FILLER_WORDS = {"قیمت", "نرخ", "price", "چند", "چنده", "چقدر", "میشه", "می شود", "می شه", "میشود", "شود",
                "معادل", "معادلش", "بخرم", "چی", "عدد", "واحد", "تا", "به", "to", "in", "unit", "units",
                "coin", "coins", "buy", "sell", "و"}
_FILLER_SINGLE = {w for w in FILLER_WORDS if " " not in w}
_FILLER_MULTI = sorted((w for w in FILLER_WORDS if " " in w), key=len, reverse=True)
_NUM_MULT_REMOVE = re.compile(rf"{_LEAD}{_NUM}(?:\s*(?:{_MULT}){NOT_LETTER_AFTER})?")
_MATH_CHARS = re.compile(r"[+\-*/x×÷()=.%$]")

@dataclass
class ParsedCrypto:
    symbol: str
    amount: float
    convert_to: str
    mode: str
    fiat_amount: float = 0.0
    fiat_unit: str = ""

def _mult(w):
    return MULTIPLIERS.get(w, 1.0) if w else 1.0

def _find_fiat(text):
    """-> (amount, unit 'TMN'|'USD', start, end) or None."""
    m = FIAT_RE.search(text)
    if m:
        amt = float(m.group(1)) * _mult(m.group(2))
        u = m.group(3)
        if u == "ریال":
            return amt / 10.0, "TMN", m.start(), m.end()
        if u in ("تومان", "تومن"):
            return amt, "TMN", m.start(), m.end()
        return amt, "USD", m.start(), m.end()
    m = FIAT_DOLLAR_PREFIX_RE.search(text)
    if m:
        return float(m.group(1)) * _mult(m.group(2)), "USD", m.start(), m.end()
    return None

def _coin_amount(text, hit, fiat_span):
    """Number before the alias (with multiplier/filler) or right after it; never part of the fiat expression."""
    def inside(a, b):
        return fiat_span is not None and a < fiat_span[1] and b > fiat_span[0]
    m = _BEFORE_NUM_RE.search(text[:hit.start])
    if m and not inside(m.start(), m.end()):
        return float(m.group(1)) * _mult(m.group(2))
    m = _AFTER_NUM_RE.match(text[hit.end:])
    if m:
        a, b = hit.end + m.start(1), hit.end + m.end()
        if not inside(a, b):
            return float(m.group(1)) * _mult(m.group(2))
    return None

def _convert_to(text, coin_symbol):
    if TOMAN_WORD_RE.search(text):
        return "TMN"
    if DOLLAR_WORD_RE.search(text):
        return "USD"
    for h in find_coins(text):
        if h.symbol != coin_symbol:
            return h.symbol
    return ""

def _free_symbol(text):
    for tok in _TOKEN_RE.findall(text):
        if not (config.FREE_SYMBOL_MIN <= len(tok) <= config.FREE_SYMBOL_MAX):
            continue
        if tok in FREE_EXCLUDED or tok.isdigit() or _NUM_WITH_MULT_TOKEN.match(tok):
            continue
        return tok
    return None

def parse_natural_crypto_query(raw, allow_free=False):
    text = clean_query(raw)
    if not text:
        return None
    fiat = _find_fiat(text)
    fiat_span = (fiat[2], fiat[3]) if fiat else None
    asks = bool(ASKS_RE.search(text))
    hit = find_coin_in_text(text)
    if hit is None:
        if fiat and asks:
            return ParsedCrypto("", 1.0, "", "fiat_convert", fiat[0], fiat[1])
        if not allow_free:
            return None
        tok = _free_symbol(text)
        if not tok:
            return None
        m = re.search(rf"{_LEAD}({_NUM})\s*(?:({_MULT}){NOT_LETTER_AFTER})?\s*(?:units?|coins?)?\s*{re.escape(tok)}",
                      text)
        amount = float(m.group(1)) * _mult(m.group(2)) if m else 1.0
        sym = tok.upper()
        return ParsedCrypto(sym, amount if amount > 0 else 1.0, _convert_to(text, sym), "coin")
    sym = hit.symbol
    amount = _coin_amount(text, hit, fiat_span)
    mode = "coin"
    if amount is None and fiat:
        mode, amount = "fiat_to_coin", 1.0
    if amount is None:
        m = _ANY_NUM_RE.search(text)
        amount = float(m.group(0)) if m else 1.0
    return ParsedCrypto(sym, amount if amount > 0 else 1.0, _convert_to(text, sym), mode,
                        fiat[0] if fiat else 0.0, fiat[1] if fiat else "")

def _has_unit(text):
    return bool(COIN_RE.search(text) or FIAT_RE.search(text) or FIAT_DOLLAR_PREFIX_RE.search(text)
                or TOMAN_WORD_RE.search(text) or DOLLAR_WORD_RE.search(text))

def is_quantity_query(raw, allow_free=False):
    text = clean_query(raw)
    if not re.search(r"\d", text):
        return False
    has_unit = _has_unit(text)
    if not has_unit and not allow_free:
        return False
    rest = COIN_RE.sub(" ", text)
    rest = _NUM_MULT_REMOVE.sub(" ", rest)
    for w in _FILLER_MULTI:
        rest = rest.replace(w, " ")
    rest = _MATH_CHARS.sub(" ", rest)
    left = [t for t in rest.split()
            if t not in FIAT_WORDS and t not in MULT_WORDS and t not in _FILLER_SINGLE]
    if not left:
        return has_unit
    return bool(allow_free and len(left) == 1 and re.fullmatch(r"[a-z]{2,10}", left[0]))

_PRICE_WORDS = re.compile(rf"{B_BEFORE}(?:قیمت|نرخ|price){B_AFTER}")

def is_pure_coin_query(raw):
    text = clean_query(raw)
    text = " ".join(_PRICE_WORDS.sub(" ", text).split())
    return text in ALIAS_MAP

def _is_price_word_present(text):
    return bool(re.search(rf"{B_BEFORE}(?:قیمت|price){B_AFTER}", text))

def gate_private(raw, allow_free=True):
    """Private chat gate -> ParsedCrypto or None."""
    text = (raw or "").strip()
    if not text:
        return None
    ok = (not re.search(r"[\d۰-۹٠-٩]", text)
          or is_quantity_query(text, allow_free=True)
          or re.fullmatch(r"[A-Za-z0-9]{2,12}", text) is not None)
    if not ok:
        return None
    return parse_natural_crypto_query(text, allow_free=allow_free)

def gate_group(raw):
    """Group gate -> ParsedCrypto or None (stricter: no free symbols, no fiat_convert)."""
    text = (raw or "").strip()
    if not text or len(text) > config.GROUP_MAX_LEN:
        return None
    if not (is_quantity_query(text, allow_free=False) or is_pure_coin_query(text)):
        return None
    norm = clean_query(text)
    hit = find_coin_in_text(norm)
    if (hit and is_ambiguous(hit.alias) and len(norm.split()) > 1
            and not re.search(r"\d", norm) and not _is_price_word_present(norm)):
        return None
    p = parse_natural_crypto_query(text, allow_free=False)
    if p is None or p.mode == "fiat_convert":
        return None
    return p
