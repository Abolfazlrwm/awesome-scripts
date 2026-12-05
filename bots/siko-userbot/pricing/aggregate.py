"""Outlier-resistant consensus of several provider prices."""
import math
from . import config

def _r(x):
    return int(math.floor(x + 0.5))

def aggregate_prices(results):
    """results: non-empty list of objects/dicts with price, change, name, score.
    -> dict(price, change, best, count, confidence)   (count = agreeing sources)."""
    get = (lambda r, k: r[k]) if isinstance(results[0], dict) else getattr
    rows = [{"price": float(get(r, "price")), "change": float(get(r, "change") or 0.0),
             "name": get(r, "name"), "score": float(get(r, "score") or 0.0)} for r in results]
    rows.sort(key=lambda r: r["price"])
    total = len(rows)
    mid = rows[total // 2]["price"]
    inliers = [r for r in rows if mid > 0 and abs(r["price"] - mid) / mid <= config.INLIER_TOLERANCE]
    if not inliers:
        inliers = rows
    weights = [max(1.0, r["score"]) for r in inliers]
    half = sum(weights) / 2.0
    acc, pick = 0.0, inliers[-1]
    for r, w in zip(inliers, weights):
        acc += w
        if acc >= half:
            pick = r
            break
    best = max(inliers, key=lambda r: r["score"])
    change = pick["change"]
    for r in sorted(inliers, key=lambda r: -r["score"]):
        if math.isfinite(r["change"]) and r["change"] != 0:
            change = r["change"]
            break
    lo, hi = inliers[0]["price"], inliers[-1]["price"]
    spread = (hi - lo) / lo * 100.0 if lo > 0 else 0.0
    conf = 100 - spread * config.CONF_SPREAD_FACTOR - (total - len(inliers)) * config.CONF_OUTLIER_PENALTY
    if len(inliers) == 1:
        conf = min(conf, config.CONF_CAP_ONE_INLIER)
    elif len(inliers) == 2:
        conf = min(conf, config.CONF_CAP_TWO_INLIERS)
    conf = max(config.CONF_MIN, min(config.CONF_MAX, _r(conf)))
    return {"price": pick["price"], "change": change if math.isfinite(change) else 0.0,
            "best": best["name"], "count": len(inliers), "confidence": conf}

def source_label(agg):
    return f"{agg['best']} +{agg['count'] - 1}" if agg["count"] > 1 else agg["best"]
