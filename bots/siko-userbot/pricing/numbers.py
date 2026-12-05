import math
import re

def to_num(x):
    """Best-effort float; NaN when it cannot be parsed. Accepts '1,234.5', '1.2%'."""
    if x is None or isinstance(x, bool):
        return math.nan
    if isinstance(x, (int, float)):
        return float(x)
    try:
        s = str(x).strip().replace(",", "").rstrip("%").strip()
        return float(s) if s else math.nan
    except (TypeError, ValueError):
        return math.nan

def finite(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)

def calc_pct(last, open_):
    last, open_ = to_num(last), to_num(open_)
    if not (math.isfinite(last) and math.isfinite(open_)) or not open_ > 0:
        return 0.0
    return (last - open_) / open_ * 100.0

def parse_price_result(last, change):
    """-> (price, change_percent). Raises ProviderError('empty') if price is not > 0."""
    from .errors import ProviderError
    price = to_num(last)
    if not price > 0 or not math.isfinite(price):
        raise ProviderError("empty")
    ch = to_num(change)
    if not math.isfinite(ch):
        ch = 0.0
    return price, ch

_NUM_STR = re.compile(r"^\s*[+-]?\d+(?:\.\d+)?\s*$")

def market_num(x):
    """Market JSON value: number or comma-formatted string; finite and > 0 only."""
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        v = float(x)
    elif isinstance(x, str):
        s = x.strip().replace(",", "")
        if not _NUM_STR.match(s):
            return None
        v = float(s)
    else:
        return None
    return v if math.isfinite(v) and v > 0 else None
