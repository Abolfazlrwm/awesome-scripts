"""One shared async HTTP client for all AI traffic (httpx imported lazily; injectable for tests)."""
import asyncio
from dataclasses import dataclass, field
from typing import Any, Optional
_client = None

@dataclass
class HttpResult:
    status: int
    data: Any = None
    raw: str = ""
    headers: dict = field(default_factory=dict)

def get_client():
    global _client
    if _client is None:
        import httpx
        _client = httpx.AsyncClient(follow_redirects=False,
                                    limits=httpx.Limits(max_connections=100, max_keepalive_connections=20))
    return _client

def set_client(c) -> None:
    global _client
    _client = c

async def close() -> None:
    global _client
    c, _client = _client, None
    if c is not None and hasattr(c, "aclose"):
        await c.aclose()

async def request(method: str, url: str, *, headers: dict, json_body: Optional[dict] = None,
                  timeout_s: float) -> HttpResult:
    """Hard timeout: asyncio.TimeoutError is raised to the adapter, which labels it with the service."""
    c = get_client()
    resp = await asyncio.wait_for(
        c.request(method, url, headers=headers, json=json_body, timeout=timeout_s), timeout=timeout_s * 1.1 + 0.05)
    try:
        data = resp.json()
    except Exception:
        data = None
    try:
        raw = resp.text if isinstance(resp.text, str) else ""
    except Exception:
        raw = ""
    hdrs = {str(k).lower(): v for k, v in (getattr(resp, "headers", None) or {}).items()}
    return HttpResult(resp.status_code, data, raw, hdrs)
