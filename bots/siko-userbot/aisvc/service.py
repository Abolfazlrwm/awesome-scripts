"""Application layer: model selection, credits, locks, failover and the single `complete()` entry point.

Every AI request of every session and every command goes through `complete()`, hence through the provider's Gate.
"""
import hashlib
import logging
from dataclasses import dataclass
from typing import Callable, List, Optional
from . import adapters, clock, crypto, db, limiter
from .adapters import GenRequest
from .errors import FAILOVER_KINDS, AiError
from .limiter import PRIO_ADMIN, PRIO_AUTO, PRIO_USER, REGISTRY
from .safety import clip, redact
log = logging.getLogger("sikoself.ai")
ADMIN_ID = 0
MAX_FAILOVER = 2
_IS_ADMIN = None

def configure(admin_id: int, is_admin=None) -> None:
    global ADMIN_ID, _IS_ADMIN
    ADMIN_ID = admin_id
    _IS_ADMIN = is_admin

def is_admin(uid: int) -> bool:
    return uid == ADMIN_ID or bool(_IS_ADMIN and _IS_ADMIN(uid))

DEFAULT_SETTINGS = {"enabled": 1, "credits_enabled": 0, "credits_initial": 20, "credits_daily": 50,
                    "credits_secretary": 0}

def enabled() -> bool:
    return db.setting_int("enabled", 1) == 1

def credits_enabled() -> bool:
    return db.setting_int("credits_enabled", 0) == 1

@dataclass
class Resolution:
    model: Optional[dict]
    source: str = ""
    fallback_notice: Optional[str] = None

def resolve_model(uid: int, notify: bool = True) -> Resolution:
    """1) the user's own model (its provider active, and still in the default list unless the admin set it by hand)
    2) the primary default model (provider active)  3) the first active provider's first model  4) none."""
    u = db.user_get(uid)
    notice = None
    if u["model_id"]:
        m = db.model_get(u["model_id"])
        ok = bool(m and m["provider_active"] and (u["admin_set"] or db.default_has(m["id"])))
        if ok:
            return Resolution(m, "user")
        if notify and not u["fb_notified"]:
            notice = ("ℹ️ مدل انتخابی شما دیگر در دسترس نیست (غیرفعال یا از لیست مدل‌های پیش‌فرض حذف شده). "
                      "موقتاً از مدل اصلی استفاده می‌شود؛ می‌توانید در پنل یا با <code>.مدل</code> مدل دیگری انتخاب کنید.")
            db.user_mark_notified(uid)
    p = db.default_primary()
    if p and p["provider_active"]:
        return Resolution(p, "primary", notice)
    f = db.first_active_model()
    if f:
        return Resolution(f, "first_active", notice)
    return Resolution(None, "none", notice)

def failover_candidates(exclude_provider: int) -> List[dict]:
    seen, out = {exclude_provider}, []
    for d in db.default_list():
        if d["provider_active"] and d["provider_id"] not in seen:
            seen.add(d["provider_id"])
            out.append(d)
    return out[:MAX_FAILOVER]

def profile(uid: int, role: str = "") -> dict:
    r = resolve_model(uid, notify=False)
    u = db.user_get(uid)
    return {"uid": uid, "role": role, "model": r.model, "source": r.source, "credits": u["credits"] if credits_enabled() else None,
            "custom": r.source == "user"}

def credits_check(uid: int) -> None:
    """Raises AiError(kind='credits') when the user has none left. Admin is exempt. Daily top-up happens once/day."""
    if not credits_enabled() or is_admin(uid):
        return
    today = limiter.day_key(clock.wall(), "UTC", 0)
    db.credits_daily_reset(uid, today, db.setting_int("credits_daily", 50))
    if db.user_get(uid)["credits"] <= 0:
        raise AiError("no credits", kind="credits")

def credits_charge(uid: int) -> None:
    if credits_enabled() and not is_admin(uid):
        db.credits_charge(uid)

class ProcLock:
    """One in-flight AI command per session. Stale after 180 s. Single event loop => check+take is atomic."""
    STALE_S = 180.0

    def __init__(self):
        self.t: dict = {}

    def acquire(self, uid: int) -> bool:
        now = clock.mono()
        t = self.t.get(uid)
        if t is not None and now - t < self.STALE_S:
            return False
        self.t[uid] = now
        return True

    def release(self, uid: int) -> None:
        self.t.pop(uid, None)

LOCK = ProcLock()

@dataclass
class Completion:
    text: str
    model_name: str
    provider_name: str
    model_id: int
    provider_id: int
    tokens: Optional[int] = None
    resolution: Optional[Resolution] = None

def _dedupe_key(model_id: int, req: GenRequest, salt: str) -> str:
    h = hashlib.sha1()
    for part in (str(model_id), salt, req.system or "", req.user_text or "", repr(req.history[-1:]),
                 "img" if req.image else ""):
        h.update(part.encode("utf-8", "replace"))
        h.update(b"\x00")
    return h.hexdigest()

def _make_call(m: dict, req: GenRequest):
    adapter = adapters.get_adapter(m["provider_type"])
    try:
        key = crypto.decrypt(m["api_key"])
    except ValueError as e:
        raise AiError(f"{m['provider_name']}: {e}", kind="error") from None

    async def call(timeout_s: float):
        return await adapter.generate(m["base_url"], key, m["model_name"], req, timeout_s)
    return call

async def complete(uid: int, req: GenRequest, *, auto: bool = False, charge: bool = True,
                   dedupe: bool = True, salt: str = "", on_ticket: Optional[Callable] = None) -> Completion:
    """Run one request through selection -> credits -> the provider's queue (with optional failover).
    Raises AiError; `.public` is safe for users, `str(e)` is the redacted detail for the admin."""
    if not enabled():
        raise AiError("disabled", kind="disabled")
    res = resolve_model(uid)
    if res.model is None:
        raise AiError("no active model", kind="no_model")
    if charge:
        credits_check(uid)
    prio = PRIO_AUTO if auto else (PRIO_ADMIN if is_admin(uid) else PRIO_USER)
    cands = [res.model]
    extended, idx, last = False, 0, None
    while idx < len(cands):
        m = cands[idx]
        idx += 1
        gate = REGISTRY.get(m["provider_id"])
        try:
            ticket = gate.submit(uid, _make_call(m, req), prio=prio,
                                 key=_dedupe_key(m["id"], req, salt) if dedupe else None)
            if on_ticket:
                on_ticket(ticket)
            out = await ticket.result()
        except AiError as e:
            last = e
            if e.kind in FAILOVER_KINDS and gate.limits.failover and not extended:
                extended = True
                cands += failover_candidates(m["provider_id"])
            if idx < len(cands):
                log.info("failover provider %s -> %s (%s)", m["provider_id"], cands[idx]["provider_id"], e.kind)
                continue
            raise
        if charge:
            credits_charge(uid)
        return Completion(out.text, m["model_name"], m["provider_name"], m["id"], m["provider_id"], out.tokens, res)
    raise last or AiError("failed")

def admin_detail(e: Exception, limit: int = 500) -> str:
    """Error details for the admin only: redacted and cut."""
    return clip(redact(str(e)), limit)

async def fetch_models(pid: int) -> List[str]:
    p = db.provider_get(pid)
    if not p:
        raise AiError("provider not found")
    key = crypto.decrypt(p["api_key"])
    try:
        return await adapters.get_adapter(p["type"]).list_models(p["base_url"], key, adapters.LIST_TIMEOUT_S)
    except AiError as e:
        raise AiError(redact(str(e), [key]), kind=e.kind, status=e.status) from None

async def refresh_models(pid: int) -> int:
    """Fetch and REPLACE the provider's whole model list. -> new count (raises AiError)."""
    names = await fetch_models(pid)
    return db.models_replace(pid, names)

def add_provider(name: str, base_url: str, api_key: str) -> int:
    ptype = adapters.detect_type(base_url)
    pid = db.provider_add(name, base_url, crypto.encrypt(api_key), ptype)
    REGISTRY.get(pid)
    return pid

def update_provider(pid: int, **fields) -> None:
    if "api_key" in fields:
        fields["api_key"] = crypto.encrypt(fields["api_key"])
    db.provider_update(pid, **fields)
    if "name" in fields:
        REGISTRY.rename(pid, fields["name"])

def delete_provider(pid: int) -> None:
    REGISTRY.remove(pid)
    db.provider_delete(pid)

async def test_provider(pid: int) -> tuple:
    """Tiny request through the provider's queue. -> (latency_s, reply_snippet). Raises AiError."""
    p = db.provider_get(pid)
    ms = db.models_list(pid)
    if not ms:
        raise AiError("provider has no models; refresh the model list first")
    m = db.model_get(ms[0]["id"])
    t0 = clock.mono()
    gate = REGISTRY.get(pid)
    ticket = gate.submit(ADMIN_ID or 0, _make_call(m, GenRequest(user_text="ping")), prio=PRIO_ADMIN)
    out = await ticket.result()
    return clock.mono() - t0, clip(out.text.strip(), 80)
