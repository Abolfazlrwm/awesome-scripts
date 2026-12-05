"""Shared async HTTP layer: one client, fixed headers, per-request timeout,
global semaphore, single-flight."""
import asyncio
from . import config
from .errors import HttpError
_client = None
_sem = None
_inflight = {}

def _headers():
    return {"User-Agent": config.USER_AGENT, "Accept": config.ACCEPT}

def get_client():
    """Lazily create the one shared httpx.AsyncClient (inside the running loop)."""
    global _client
    if _client is None:
        import httpx
        _client = httpx.AsyncClient(headers=_headers(), follow_redirects=True)
    return _client

def set_client(client):
    """Inject a client (tests)."""
    global _client
    _client = client

async def close():
    global _client
    c, _client = _client, None
    if c is not None and hasattr(c, "aclose"):
        await c.aclose()

def semaphore():
    """One global Semaphore(10); re-created if the event loop changed (tests)."""
    global _sem
    loop = asyncio.get_running_loop()
    if _sem is None or _sem[0] is not loop:
        _sem = (loop, asyncio.Semaphore(config.HTTP_CONCURRENCY))
    return _sem[1]

async def get_json(url, timeout_ms):
    """GET url -> parsed JSON. Non-2xx raises HttpError('HTTP {status}')."""
    client = get_client()
    async with semaphore():
        resp = await asyncio.wait_for(client.get(url, timeout=timeout_ms / 1000.0),
                                      timeout=timeout_ms / 1000.0 + 0.5)
    status = resp.status_code
    if not (200 <= status < 300):
        raise HttpError(status)
    return resp.json()

async def single_flight(key, factory):
    """Run `factory()` once for concurrent callers with the same key; the rest
    await the same result. The slot is removed when the work is done (finally)."""
    task = _inflight.get(key)
    if task is None:
        task = asyncio.ensure_future(factory())
        _inflight[key] = task

        def _done(t, key=key):
            if _inflight.get(key) is t:
                del _inflight[key]
            if not t.cancelled():
                t.exception()
        task.add_done_callback(_done)
    try:
        return await asyncio.shield(task)
    finally:
        if task.done() and _inflight.get(key) is task:
            del _inflight[key]

def inflight_count():
    return len(_inflight)
