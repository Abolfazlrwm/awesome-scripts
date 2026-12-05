"""Provider health: scoring, ranking, cooldown, recording."""
import re
from . import clock, config, db
from .cache import CACHE
_HTTP4 = re.compile(r"^HTTP (4\d\d)$")

def base_score(tier):
    return config.TIER_BASE.get(tier, config.TIER_BASE["C"])

def provider_score(tier, row):
    """No history -> base score. Else base * (s+2)/(s+f+4) - min(avg_latency/60, 40)."""
    base = base_score(tier)
    if not row or (row["success_count"] + row["fail_count"]) == 0:
        return float(base)
    s, f = row["success_count"], row["fail_count"]
    rate = (s + 2) / (s + f + 4)
    penalty = min(row["avg_latency"] / config.LATENCY_PENALTY_DIV, config.LATENCY_PENALTY_MAX)
    return base * rate - penalty

def is_neutral_error(err):
    """Errors that are NOT the provider's fault: 4xx except 429, 'empty', 'no_cg_id'.
    (out_of_market_bounds is deliberately NOT neutral.)"""
    err = str(err or "")
    if err in config.NEUTRAL_ERROR_TEXTS:
        return True
    m = _HTTP4.match(err)
    return bool(m and m.group(1) != "429")

def load_health(ptype):
    key = f"health:{ptype}"
    hit = CACHE.get(key, config.HEALTH_CACHE_TTL_MS / 1000.0)
    if hit is not None:
        return hit
    try:
        rows = db.health_all(ptype)
    except Exception:
        rows = {}
    CACHE.set(key, rows)
    return rows

def invalidate(ptype=None):
    for t in ([ptype] if ptype else ["usd", "toman"]):
        CACHE.delete(f"health:{t}")

def rank_providers(providers, ptype, now_ms=None):
    """-> list of (provider, score) sorted by score desc.
    Providers in cooldown are 'not ready'; if >= 3 are ready use only those."""
    now = clock.time_ms() if now_ms is None else now_ms
    health = load_health(ptype)
    ready = [p for p in providers if (health.get(p.name) or {}).get("cooldown_until", 0) <= now]
    pool = ready if len(ready) >= config.MIN_READY_PROVIDERS else list(providers)
    scored = [(p, provider_score(p.tier, health.get(p.name))) for p in pool]
    scored.sort(key=lambda x: -x[1])
    return scored

def _streak(row):
    st = (row or {}).get("last_status") or ""
    m = re.match(r"^fail:(\d+)$", st)
    return int(m.group(1)) if m else 0

def _add_counter(old, inc, total):
    return (old // 2 if total > config.COUNTER_HALVE_ABOVE else old) + inc

def record_results(ptype, results, now_ms=None):
    """results: iterable of ProbeResult (name, ok, latency_ms, error).
    Neutral failures are skipped. Cache invalidated after writing."""
    now = clock.time_ms() if now_ms is None else now_ms
    wrote = False
    for r in results:
        if not r.ok and is_neutral_error(r.error):
            continue
        row = db.health_get(r.name) or {"name": r.name, "type": ptype, "success_count": 0, "fail_count": 0,
                                        "avg_latency": 0.0, "last_status": "", "cooldown_until": 0,
                                        "updated_at": 0}
        total = row["success_count"] + row["fail_count"]
        s = _add_counter(row["success_count"], 1 if r.ok else 0, total)
        f = _add_counter(row["fail_count"], 0 if r.ok else 1, total)
        new_lat = float(r.latency_ms) if r.ok else 0.0
        old_lat = float(row["avg_latency"] or 0)
        if old_lat == 0:
            lat = new_lat
        elif new_lat == 0:
            lat = old_lat
        else:
            lat = (old_lat * config.LATENCY_EWMA_OLD + new_lat * config.LATENCY_EWMA_NEW) / 10.0
        if r.ok:
            streak, cooldown, status = 0, 0, "ok"
        else:
            streak = _streak(row) + 1
            cooldown = now + min(config.COOLDOWN_BASE_MS * (2 ** (streak - 1)), config.COOLDOWN_MAX_MS)
            status = f"fail:{streak}"
        db.health_put({"name": r.name, "type": ptype, "success_count": s, "fail_count": f,
                       "avg_latency": lat, "last_status": status, "cooldown_until": cooldown,
                       "updated_at": now})
        wrote = True
    if wrote:
        invalidate(ptype)
