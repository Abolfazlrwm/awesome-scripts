"""fetch_consensus_price (single coin, USD) and fetch_consensus_toman (USDT -> Toman)."""
import logging
from . import clock, config, db, health, providers, toman_providers
from .aggregate import aggregate_prices, source_label
from .cache import CACHE
from .http import single_flight
from .probe import probe_round
log = logging.getLogger("sikoself.price")
K_TOMAN_VAL = "toman_val"

def display_ttl():
    """price_cache_ttl setting (seconds). Valid 15..900, otherwise 300."""
    try:
        v = int(float(db.setting_get("price_cache_ttl", config.PRICE_TTL_DEFAULT_S)))
    except Exception:
        return config.PRICE_TTL_DEFAULT_S
    return v if config.PRICE_TTL_MIN_S <= v <= config.PRICE_TTL_MAX_S else config.PRICE_TTL_DEFAULT_S

def set_display_ttl(seconds):
    s = int(seconds)
    if not config.PRICE_TTL_MIN_S <= s <= config.PRICE_TTL_MAX_S:
        raise ValueError("ttl out of range")
    db.setting_set("price_cache_ttl", s)
    return s

async def _probe_ranked(registry, ptype, arg, fallback_end, valid):
    """Probe the top 5 ranked providers; if fewer than 2 valid, probe ranked[5:fallback_end] too.
    Health is recorded after each round. -> list of valid ProbeResult."""
    ranked = health.rank_providers(registry, ptype)
    all_valid = []
    for lo, hi in ((0, config.PROBE_PRIMARY), (config.PROBE_PRIMARY, fallback_end)):
        batch = ranked[lo:hi]
        if not batch:
            break
        results = await probe_round(batch, arg, ptype)
        try:
            health.record_results(ptype, results)
        except Exception as e:
            log.warning("health record failed: %s", e)
        all_valid += [r for r in results if r.ok and valid(r)]
        if len(all_valid) >= config.MIN_VALID_RESULTS:
            break
    return all_valid

def _from_row(row, now, **over):
    d = {"symbol": row["symbol"], "price": row["price"], "change": row["change"], "source": row["source"],
         "confidence": row["confidence"] or config.DB_CACHE_DEFAULT_CONFIDENCE,
         "ageMs": max(0, now - row["ts"])}
    d.update(over)
    return d

async def fetch_consensus_price(symbol, fresh=False):
    """-> dict(symbol, price, change, source, confidence, ageMs) or None."""
    S = str(symbol or "").strip().upper()
    if not providers.valid_symbol(S):
        return None
    key = f"price_{S}_{'f' if fresh else 'd'}"
    return await single_flight(key, lambda: _price_flow(S, fresh))

async def _price_flow(S, fresh):
    ttl = config.FRESH_TTL_S if fresh else display_ttl()
    mem_key = f"price:{S}"
    hit = CACHE.get_entry(mem_key, ttl)
    if hit:
        d = dict(hit[0])
        d["ageMs"] = hit[1]
        return d
    now = clock.time_ms()
    row = None
    try:
        row = db.cache_get(S)
    except Exception as e:
        log.warning("price_cache read failed: %s", e)
    if row and (now - row["ts"]) < ttl * 1000:
        return _from_row(row, now)
    valid = await _probe_ranked(providers.CRYPTO_PROVIDERS, "usd", S, config.CRYPTO_FALLBACK_END,
                                lambda r: r.price > 0)
    if valid:
        agg = aggregate_prices(valid)
        out = {"symbol": S, "price": agg["price"], "change": agg["change"], "source": source_label(agg),
               "confidence": agg["confidence"], "ageMs": 0}
        CACHE.set(mem_key, {k: v for k, v in out.items() if k != "ageMs"})
        try:
            db.cache_put(S, out["price"], out["change"], out["source"], clock.time_ms(), out["confidence"])
        except Exception as e:
            log.warning("price_cache write failed: %s", e)
        return out
    if row:
        return _from_row(row, clock.time_ms(), source=f"{row['source']} (Stale)",
                         confidence=config.STALE_CONFIDENCE_COIN)
    return None

def manual_rate():
    v = db.setting_get("toman_manual_rate")
    try:
        f = float(v) if v not in (None, "") else None
    except ValueError:
        return None
    return f if f else None

def toman_mode():
    return db.setting_get("toman_source", "auto")

def set_manual_rate(value):
    """Owner action. Must be > 1000 and < 10,000,000. Switches to manual mode."""
    v = float(value)
    if not (config.TOMAN_MANUAL_MIN_EXCL < v < config.TOMAN_MANUAL_MAX_EXCL):
        raise ValueError("manual rate out of range")
    db.setting_set("toman_manual_rate", v)
    db.setting_set("toman_source", "manual")
    CACHE.delete(K_TOMAN_VAL)
    return v

def set_auto():
    db.setting_set("toman_source", "auto")
    CACHE.delete(K_TOMAN_VAL)

async def fetch_consensus_toman():
    """-> dict(rate, source, confidence, ageMs) or None."""
    return await single_flight("toman_rate", _toman_flow)

async def _toman_flow():
    manual = manual_rate()
    if toman_mode() == "manual" and manual:
        return {"rate": manual, "source": config.TOMAN_MANUAL_SOURCE,
                "confidence": config.TOMAN_MANUAL_CONFIDENCE, "ageMs": 0}
    ttl = display_ttl()
    hit = CACHE.get_entry(K_TOMAN_VAL, ttl)
    if hit:
        d = dict(hit[0])
        d["ageMs"] = hit[1]
        return d
    now = clock.time_ms()
    row = None
    try:
        row = db.cache_get(config.TOMAN_SYMBOL)
    except Exception as e:
        log.warning("price_cache read failed: %s", e)
    if row and (now - row["ts"]) < ttl * 1000:
        return {"rate": row["price"], "source": row["source"], "confidence": config.TOMAN_DB_CONFIDENCE,
                "ageMs": max(0, now - row["ts"])}
    valid = await _probe_ranked(toman_providers.TOMAN_PROVIDERS, "toman", None, config.TOMAN_FALLBACK_END,
                                lambda r: toman_providers.valid_toman(r.price))
    if valid:
        agg = aggregate_prices(valid)
        out = {"rate": agg["price"], "source": source_label(agg),
               "confidence": max(agg["confidence"], config.TOMAN_MIN_CONFIDENCE), "ageMs": 0}
        CACHE.set(K_TOMAN_VAL, {k: v for k, v in out.items() if k != "ageMs"})
        try:
            db.cache_put(config.TOMAN_SYMBOL, out["rate"], 0, out["source"], clock.time_ms(), out["confidence"])
        except Exception as e:
            log.warning("price_cache write failed: %s", e)
        return out
    if row:
        return {"rate": row["price"], "source": f"{row['source']} (Stale)",
                "confidence": config.TOMAN_STALE_CONFIDENCE, "ageMs": max(0, clock.time_ms() - row["ts"])}
    if manual:
        return {"rate": manual, "source": config.TOMAN_EMERGENCY_SOURCE,
                "confidence": config.TOMAN_EMERGENCY_CONFIDENCE, "ageMs": 0}
    return None
