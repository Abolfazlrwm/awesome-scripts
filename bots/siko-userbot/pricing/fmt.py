"""Number formatting helpers (exact rules from the spec)."""
import math
import re

def format_magnitude(n, d):
    """Thousands grouping with exactly d decimals; non-finite -> '0'."""
    try:
        f = float(n)
    except (TypeError, ValueError):
        return "0"
    if not math.isfinite(f):
        return "0"
    return f"{f:,.{d}f}"

def auto_decimals(price):
    if price >= 1000:
        return 2
    if price >= 1:
        return 3
    if price >= 0.001:
        return 6
    return 8

def usd_smart(v):
    return "$" + format_magnitude(v, auto_decimals(v))

def toman_smart(v):
    if v >= 1000:
        d = 0
    elif v >= 1:
        d = 2
    elif v >= 0.01:
        d = 4
    else:
        d = 6
    return format_magnitude(v, d)

def trim_num(n, maxdecs):
    s = format_magnitude(n, maxdecs)
    s = re.sub(r"(\.\d*?)0+$", r"\1", s)
    return re.sub(r"\.$", "", s)

def coin_qty(n):
    """Coin quantity: trim_num with 8 decimals below 1, otherwise 4."""
    return trim_num(n, 8 if n < 1 else 4)
