"""Provider abstraction + parallel probing (one provider failing never breaks the others)."""
import asyncio
import logging
import math
from dataclasses import dataclass
from typing import Any, Awaitable, Callable
from . import clock
from .errors import ProviderError
log = logging.getLogger("sikoself.price")

@dataclass(frozen=True)
class Provider:
    name: str
    tier: str
    timeout_ms: int
    fetch: Callable[[Any, int], Awaitable[tuple]]

@dataclass
class ProbeResult:
    name: str
    tier: str
    ok: bool
    price: float = 0.0
    change: float = 0.0
    latency_ms: int = 0
    error: str = ""
    score: float = 0.0

def describe_error(e):
    if isinstance(e, ProviderError):
        return str(e) or "error"
    if isinstance(e, asyncio.TimeoutError):
        return "timeout"
    if isinstance(e, (KeyError, IndexError, TypeError, ValueError, AttributeError)):
        return "bad_response"
    return type(e).__name__

async def probe_one(provider, arg, score=0.0, ptype="usd"):
    t0 = clock.perf()
    try:
        price, change = await provider.fetch(arg, provider.timeout_ms)
        lat = int((clock.perf() - t0) * 1000)
        ok = isinstance(price, (int, float)) and math.isfinite(price) and price > 0
        res = ProbeResult(provider.name, provider.tier, ok, float(price) if ok else 0.0,
                          float(change) if ok else 0.0, lat, "" if ok else "empty", score)
    except asyncio.CancelledError:
        raise
    except Exception as e:
        lat = int((clock.perf() - t0) * 1000)
        res = ProbeResult(provider.name, provider.tier, False, 0.0, 0.0, lat, describe_error(e), score)
    log.info("probe type=%s provider=%s ok=%s latency_ms=%d error=%s",
             ptype, res.name, res.ok, res.latency_ms, res.error or "-")
    return res

async def probe_round(scored, arg, ptype="usd"):
    """scored: [(provider, score)]. Runs all in parallel -> [ProbeResult]."""
    if not scored:
        return []
    return list(await asyncio.gather(*(probe_one(p, arg, s, ptype) for p, s in scored)))
