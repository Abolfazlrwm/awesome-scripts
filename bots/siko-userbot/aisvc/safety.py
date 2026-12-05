"""Secret handling helpers: redaction, masking and URL validation."""
import ipaddress
import re
from typing import Iterable, Optional
from urllib.parse import urlparse
BAD_URL = "آدرس نامعتبر است. باید با https:// شروع شود"
_PATTERNS = [
    re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._~+/=-]{6,}"),
    re.compile(r"(?i)((?:api[_-]?key|x-goog-api-key|key|token|authorization)\s*[=:]\s*)[^\s&\"',;]{6,}"),
    re.compile(r"AIza[0-9A-Za-z_\-]{20,}"),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{12,}"),
    re.compile(r"\bgsk_[A-Za-z0-9]{12,}"),
]

def redact(text: object, secrets: Iterable[Optional[str]] = ()) -> str:
    """Remove known secrets and generic key-looking tokens from any text before it is shown or logged."""
    s = str(text)
    for sec in secrets:
        if sec and len(sec) >= 4:
            s = s.replace(sec, "***")
    for p in _PATTERNS:
        s = p.sub(lambda m: (m.group(1) + "***") if m.lastindex else "***", s)
    return s

def mask_key(key: Optional[str]) -> str:
    """>8 chars: first4 + **** + last4; otherwise ****."""
    key = key or ""
    return f"{key[:4]}****{key[-4:]}" if len(key) > 8 else "****"

def _is_internal_host(host: str) -> bool:
    """True for localhost, *.local/*.internal and literal private/loopback/link-local IPs (basic SSRF guard)."""
    h = host.strip("[]").lower().rstrip(".")
    if h == "localhost" or h.endswith((".localhost", ".local", ".internal", ".lan", ".home")) or "." not in h and ":" not in h:
        return True
    try:
        ip = ipaddress.ip_address(h)
    except ValueError:
        return False
    return not ip.is_global

def validate_base_url(text: str) -> Optional[str]:
    """-> normalized https URL without trailing slashes, or None."""
    t = (text or "").strip()
    if not t or re.search(r"\s", t) or len(t) > 300:
        return None
    try:
        u = urlparse(t)
    except ValueError:
        return None
    if u.scheme.lower() != "https" or not u.netloc or not u.hostname:
        return None
    if _is_internal_host(u.hostname):
        return None
    return t.rstrip("/")

def clip(text: object, n: int) -> str:
    s = str(text)
    return s if len(s) <= n else s[:n]
