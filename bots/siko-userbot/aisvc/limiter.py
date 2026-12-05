"""Smart per-provider queue + rate limiter.

One `Gate` per provider; every session and every command (chat, translate, secretary) passes through it.

Algorithm choices
* Per-minute caps: SLIDING-WINDOW LOG. It is exact (no fixed-window boundary bursts) and, because the
  check-and-reserve below runs with no `await` in between on the single event loop, it is atomic.
* Fairness: 3 priority classes (admin interactive > user interactive > automatic) and, inside a class,
  per-user ROUND-ROBIN, so one spammer cannot starve anyone.
* Errors: 429/5xx/timeouts retry with Retry-After or exponential backoff + jitter; other 4xx never retry;
  consecutive failures open a circuit breaker (closed -> open -> half-open probe).
* Daily counters (provider and per user) are persisted in SQLite and survive restarts; the day boundary
  is configurable per provider (timezone + reset hour).
Everything is live-editable: `Gate.set_limits()` takes effect immediately.
"""
import asyncio
import logging
import random
from collections import deque
from dataclasses import asdict, dataclass, fields
from datetime import datetime, timedelta, timezone
from typing import Awaitable, Callable, Deque, Dict, List, Optional, Tuple
from . import clock, db
from .errors import AiError
log = logging.getLogger("sikoself.ai")
PRIO_ADMIN, PRIO_USER, PRIO_AUTO = 0, 1, 2
MINUTE = 60.0
MAX_RETRY_DELAY = 30.0
INF = float("inf")

@dataclass
class Limits:
    """0 (or empty) = unlimited, except where noted. Safe defaults."""
    rpm: int = 20
    rpd: int = 0
    min_gap_ms: int = 0
    max_inflight: int = 4
    max_queue: int = 40
    max_wait_s: int = 90
    timeout_s: int = 25
    retries: int = 2
    retry_base_s: float = 1.0
    tpm: int = 0
    tpd: int = 0
    user_rpm: int = 6
    user_rpd: int = 200
    user_pending: int = 2
    dedupe_s: float = 3.0
    breaker_fails: int = 5
    breaker_cooldown_s: int = 60
    reset_hour: int = 0
    reset_tz: str = "UTC"
    failover: int = 0

LIMIT_FIELDS: List[Tuple[str, str, str, float, float]] = [
    ("rpm", "درخواست در دقیقه", "int", 0, 100000), ("rpd", "درخواست در روز", "int", 0, 10_000_000),
    ("min_gap_ms", "حداقل فاصله‌ی دو درخواست (میلی‌ثانیه)", "int", 0, 3_600_000),
    ("max_inflight", "همزمانی (درخواست در حال اجرا)", "int", 0, 1000), ("max_queue", "حداکثر طول صف", "int", 0, 100000),
    ("max_wait_s", "حداکثر انتظار در صف (ثانیه)", "int", 0, 86400), ("timeout_s", "تایم‌اوت هر درخواست (ثانیه)", "int", 1, 600),
    ("retries", "تعداد تلاش مجدد", "int", 0, 10), ("retry_base_s", "پایه‌ی backoff (ثانیه)", "float", 0.05, 120),
    ("tpm", "توکن در دقیقه", "int", 0, 1_000_000_000), ("tpd", "توکن در روز", "int", 0, 100_000_000_000),
    ("user_rpm", "هر کاربر: درخواست در دقیقه", "int", 0, 100000), ("user_rpd", "هر کاربر: درخواست در روز", "int", 0, 10_000_000),
    ("user_pending", "هر کاربر: درخواست‌های در انتظار", "int", 0, 1000), ("dedupe_s", "بازه‌ی حذف درخواست تکراری (ثانیه)", "float", 0, 3600),
    ("breaker_fails", "خطای پیاپی تا قطع موقت", "int", 0, 1000), ("breaker_cooldown_s", "مدت قطع موقت (ثانیه)", "int", 1, 86400),
    ("reset_hour", "ساعت ریست روزانه (۰ تا ۲۳)", "int", 0, 23), ("reset_tz", "منطقه‌ی زمانی ریست", "text", 0, 0),
    ("failover", "فیل‌اور به مدل دیگر", "bool", 0, 1),
]
_FIELD = {f[0]: f for f in LIMIT_FIELDS}

def limits_from_dict(d: dict) -> Limits:
    base = Limits()
    for f in fields(Limits):
        if f.name in d:
            try:
                v = d[f.name]
                kind = _FIELD[f.name][2]
                setattr(base, f.name, str(v) if kind == "text" else float(v) if kind == "float" else int(float(v)))
            except (TypeError, ValueError):
                pass
    return base

def validate_limit(key: str, text: str):
    """-> (value, None) or (None, error message). Empty text / 0 means unlimited where allowed."""
    if key not in _FIELD:
        return None, "پارامتر نامعتبر"
    _, _, kind, lo, hi = _FIELD[key]
    t = (text or "").strip().translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
    if kind == "text":
        if _tz(t) is None:
            return None, "منطقه‌ی زمانی نامعتبر است (مثال: Asia/Tehran یا UTC+3:30)"
        return t, None
    if t in ("", "-"):
        t = "0"
    try:
        v = float(t)
    except ValueError:
        return None, "عدد نامعتبر است"
    if v < lo or v > hi:
        return None, f"عدد باید بین {lo:g} و {hi:g} باشد"
    return (v if kind == "float" else int(v)), None

def _tz(name: str):
    n = (name or "UTC").strip()
    if n.upper().startswith("UTC") and len(n) > 3:
        import re
        m = re.fullmatch(r"(?i)UTC([+-])(\d{1,2})(?::?(\d{2}))?", n)
        if not m:
            return None
        off = int(m.group(2)) * 60 + int(m.group(3) or 0)
        return timezone(timedelta(minutes=-off if m.group(1) == "-" else off))
    if n.upper() == "UTC":
        return timezone.utc
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(n)
    except Exception:
        return None

def day_key(ts: float, tz_name: str = "UTC", reset_hour: int = 0) -> str:
    tz = _tz(tz_name) or timezone.utc
    local = datetime.fromtimestamp(ts, tz) - timedelta(hours=reset_hour)
    return local.date().isoformat()

def seconds_to_reset(ts: float, tz_name: str = "UTC", reset_hour: int = 0) -> float:
    tz = _tz(tz_name) or timezone.utc
    local = datetime.fromtimestamp(ts, tz)
    nxt = local.replace(hour=reset_hour, minute=0, second=0, microsecond=0)
    if nxt <= local:
        nxt += timedelta(days=1)
    return (nxt - local).total_seconds()

class Req:
    __slots__ = ("uid", "prio", "call", "fut", "key", "state", "timer", "t_enq", "t_start", "loop")

    def __init__(self, uid, prio, call, key, fut, loop):
        self.uid, self.prio, self.call, self.key, self.fut, self.loop = uid, prio, call, key, fut, loop
        self.state = "queued"
        self.timer = None
        self.t_enq = clock.mono()
        self.t_start = 0.0

class Ticket:
    """Handle returned by Gate.submit(): await `.result()`; poll `.position()` / `.eta_s()` for UX."""

    def __init__(self, gate: "Gate", req: Req):
        self.gate, self.req = gate, req

    @property
    def state(self) -> str:
        return self.req.state

    def position(self) -> int:
        """1-based place in the queue (0 once running/finished)."""
        return self.gate.position_of(self.req) if self.req.state == "queued" else 0

    def eta_s(self) -> float:
        return self.gate.eta_for(self.position()) if self.req.state == "queued" else 0.0

    async def result(self):
        return await self.req.fut

class _ClassQ:
    def __init__(self):
        self.rot: Deque[int] = deque()
        self.per: Dict[int, Deque[Req]] = {}
        self.count = 0

    def add(self, r: Req):
        if r.uid not in self.per:
            self.per[r.uid] = deque()
            self.rot.append(r.uid)
        self.per[r.uid].append(r)
        self.count += 1

    def pop(self) -> Req:
        uid = self.rot.popleft()
        dq = self.per[uid]
        r = dq.popleft()
        if dq:
            self.rot.append(uid)
        else:
            del self.per[uid]
        self.count -= 1
        return r

    def remove(self, r: Req) -> bool:
        dq = self.per.get(r.uid)
        if not dq or r not in dq:
            return False
        dq.remove(r)
        if not dq:
            del self.per[r.uid]
            self.rot.remove(r.uid)
        self.count -= 1
        return True

    def evict_newest_of_biggest(self) -> Optional[Req]:
        if not self.count:
            return None
        uid = max(self.per, key=lambda u: len(self.per[u]))
        r = self.per[uid][-1]
        self.remove(r)
        return r

Call = Callable[[float], Awaitable]

class Gate:
    def __init__(self, pid: int, name: str, limits: Optional[Limits] = None, persist: bool = True):
        self.pid, self.name, self.limits = pid, name, limits or Limits()
        self.persist = persist
        self.classes = {PRIO_ADMIN: _ClassQ(), PRIO_USER: _ClassQ(), PRIO_AUTO: _ClassQ()}
        self.queued = 0
        self.inflight = 0
        self.paused = False
        self.minute_log: Deque[float] = deque()
        self.tok_log: Deque[Tuple[float, int]] = deque()
        self.last_start = 0.0
        self.blocked_until = 0.0
        self.user_log: Dict[int, Deque[float]] = {}
        self.user_pending: Dict[int, int] = {}
        self.user_day: Dict[int, Tuple[str, int]] = {}
        self.recent: Dict[Tuple[int, str], float] = {}
        self.outcomes: Deque[bool] = deque(maxlen=50)
        self.lat_ewma = 0.0
        self.consec_fail = 0
        self.breaker = "closed"
        self.open_until = 0.0
        self.open_mult = 1
        self.probe_out = False
        self._day = ""
        self._day_n = 0
        self._day_tok = 0
        self.served = 0
        self.failed = 0
        self._wake: Optional[asyncio.Event] = None
        self._task: Optional[asyncio.Task] = None
        self._closed = False

    def set_limits(self, limits: Limits) -> None:
        self.limits = limits
        self._poke()

    def pause(self) -> None:
        self.paused = True

    def resume(self) -> None:
        self.paused = False
        self._poke()

    def flush(self, kind: str = "flushed", message: str = "queue flushed by admin") -> int:
        n = 0
        for cq in self.classes.values():
            while cq.count:
                r = cq.pop()
                self._finish_queued(r, AiError(message, kind=kind))
                n += 1
        return n

    def reset_counters(self) -> None:
        self.minute_log.clear()
        self.tok_log.clear()
        self.user_log.clear()
        self.user_day.clear()
        self._day_n = self._day_tok = 0
        self.last_start = 0.0
        self.blocked_until = 0.0
        self.consec_fail, self.breaker, self.open_mult, self.probe_out = 0, "closed", 1, False
        if self.persist:
            db.usage_reset(self.pid)
        self._poke()

    def close(self) -> None:
        self._closed = True
        self.flush("flushed")
        if self._task:
            self._task.cancel()

    def _poke(self) -> None:
        if self._wake is not None:
            self._wake.set()

    def _ensure_task(self) -> None:
        if self._task is None or self._task.done():
            self._wake = asyncio.Event()
            self._task = asyncio.get_running_loop().create_task(self._pump())

    def _day_now(self) -> str:
        return day_key(clock.wall(), self.limits.reset_tz, self.limits.reset_hour)

    def _roll_day(self) -> str:
        d = self._day_now()
        if d != self._day:
            self._day = d
            u = db.usage_get(f"p:{self.pid}", d) if self.persist else {"n": 0, "tok": 0}
            self._day_n, self._day_tok = u["n"], u["tok"]
            self.user_day.clear()
        return d

    def _purge(self, now: float) -> None:
        while self.minute_log and now - self.minute_log[0] >= MINUTE:
            self.minute_log.popleft()
        while self.tok_log and now - self.tok_log[0][0] >= MINUTE:
            self.tok_log.popleft()

    def _interval(self) -> float:
        L = self.limits
        iv = max(L.min_gap_ms / 1000.0, (MINUTE / L.rpm) if L.rpm else 0.0)
        if L.max_inflight:
            iv = max(iv, self.lat_ewma / L.max_inflight)
        return iv

    def eta_for(self, position: int) -> float:
        """Rough seconds until the request at `position` (1-based) is started."""
        if position <= 0:
            return 0.0
        L, now = self.limits, clock.mono()
        self._purge(now)
        avail = max(0, L.rpm - len(self.minute_log)) if L.rpm else position
        eta = max(0, position - avail) * (MINUTE / L.rpm) if L.rpm else 0.0
        eta = max(eta, position * L.min_gap_ms / 1000.0)
        if L.max_inflight and self.lat_ewma:
            eta = max(eta, (position / L.max_inflight) * self.lat_ewma)
        return max(eta, self.blocked_until - now, 0.0)

    def position_of(self, r: Req) -> int:
        """Exact position under the dispatch order (priority, then per-user round-robin)."""
        pos = 0
        for prio in sorted(self.classes):
            cq = self.classes[prio]
            if prio < r.prio:
                pos += cq.count
                continue
            if prio > r.prio:
                break
            dq = cq.per.get(r.uid)
            if not dq or r not in dq:
                return pos + 1
            i = list(dq).index(r)
            ahead = i
            seen_me = False
            for u in cq.rot:
                if u == r.uid:
                    seen_me = True
                    continue
                n = len(cq.per[u])
                ahead += min(n, i) + (0 if seen_me else (1 if n > i else 0))
            return pos + ahead + 1
        return pos + 1

    def _breaker_gate(self, now: float) -> None:
        if self.breaker == "open":
            if now < self.open_until:
                raise AiError(f"{self.name}: circuit open for {self.open_until - now:.0f}s", kind="breaker_open")
            self.breaker, self.probe_out = "half", False
        if self.breaker == "half":
            if self.probe_out:
                raise AiError(f"{self.name}: probing", kind="breaker_open")
            self.probe_out = True

    def submit(self, uid: int, call: Call, *, prio: int = PRIO_USER, key: Optional[str] = None) -> Ticket:
        if self._closed:
            raise AiError("provider removed", kind="flushed")
        L, now = self.limits, clock.mono()
        loop = asyncio.get_running_loop()
        if self.paused:
            raise AiError(f"{self.name}: paused", kind="paused")
        day = self._roll_day()
        if L.rpd and self._day_n >= L.rpd:
            raise AiError(f"{self.name}: daily cap {L.rpd} reached", kind="daily_cap")
        if L.tpd and self._day_tok >= L.tpd:
            raise AiError(f"{self.name}: daily token cap {L.tpd} reached", kind="daily_cap")
        if key and L.dedupe_s:
            t = self.recent.get((uid, key))
            if t is not None and now - t < L.dedupe_s:
                raise AiError("duplicate request", kind="duplicate")
        if L.user_pending and self.user_pending.get(uid, 0) >= L.user_pending:
            raise AiError(f"user {uid}: pending cap {L.user_pending}", kind="user_limit")
        ulog = self.user_log.setdefault(uid, deque())
        while ulog and now - ulog[0] >= MINUTE:
            ulog.popleft()
        if L.user_rpm and len(ulog) >= L.user_rpm:
            raise AiError(f"user {uid}: {L.user_rpm}/min cap", kind="user_limit")
        ud = self.user_day.get(uid)
        if ud is None or ud[0] != day:
            n0 = db.usage_get(f"u:{self.pid}:{uid}", day)["n"] if self.persist else 0
            ud = self.user_day[uid] = (day, n0)
        if L.user_rpd and ud[1] >= L.user_rpd:
            raise AiError(f"user {uid}: {L.user_rpd}/day cap", kind="user_limit")
        self._breaker_gate(now)
        try:
            if L.max_queue and self.queued >= L.max_queue and not self._evict_for(prio):
                raise AiError(f"{self.name}: queue full ({L.max_queue})", kind="queue_full")
            pos = self.queued + 1
            if L.max_wait_s and self.eta_for(pos) > L.max_wait_s:
                raise AiError(f"{self.name}: estimated wait {self.eta_for(pos):.0f}s > {L.max_wait_s}s",
                              kind="queue_timeout")
        except AiError:
            if self.breaker == "half":
                self.probe_out = False
            raise
        ulog.append(now)
        self.user_day[uid] = (day, ud[1] + 1)
        if self.persist:
            db.usage_inc(f"u:{self.pid}:{uid}", day, 1)
        self.user_pending[uid] = self.user_pending.get(uid, 0) + 1
        if key:
            self.recent[(uid, key)] = now
            if len(self.recent) > 5000:
                for k in [k for k, t in self.recent.items() if now - t > max(L.dedupe_s, 1)]:
                    self.recent.pop(k, None)
        req = Req(uid, prio, call, key, loop.create_future(), loop)
        self.classes[prio].add(req)
        self.queued += 1
        if L.max_wait_s:
            req.timer = loop.call_later(L.max_wait_s, self._expire, req)
        self._ensure_task()
        self._poke()
        return Ticket(self, req)

    def _evict_for(self, prio: int) -> bool:
        """Queue full: drop the newest request of the busiest user in the lowest-priority class (only if it is
        strictly lower priority than the newcomer)."""
        for p in sorted(self.classes, reverse=True):
            if p <= prio:
                break
            victim = self.classes[p].evict_newest_of_biggest()
            if victim:
                self.queued -= 1
                self._finish_queued(victim, AiError("evicted by higher priority request", kind="queue_full"),
                                    counted=True)
                return True
        return False

    def _finish_queued(self, r: Req, err: AiError, counted: bool = False) -> None:
        if r.timer:
            r.timer.cancel()
        if not counted:
            self.queued = max(0, self.queued - 1)
        r.state = "done"
        self._dec_pending(r.uid)
        if r.key:
            self.recent.pop((r.uid, r.key), None)
        if not r.fut.done():
            r.fut.set_exception(err)
            r.fut.exception()
        if self.breaker == "half" and self.probe_out and self.inflight == 0 and self.queued == 0:
            self.probe_out = False

    def _expire(self, r: Req) -> None:
        if r.state == "queued" and self.classes[r.prio].remove(r):
            self._finish_queued(r, AiError(f"{self.name}: waited more than {self.limits.max_wait_s}s",
                                           kind="queue_timeout"))

    def _dec_pending(self, uid: int) -> None:
        n = self.user_pending.get(uid, 0) - 1
        if n > 0:
            self.user_pending[uid] = n
        else:
            self.user_pending.pop(uid, None)

    def _rate_wait(self, now: float) -> float:
        """Seconds until one more request may START (0 = now, INF = blocked until a daily reset/limit edit)."""
        L = self.limits
        self._roll_day()
        self._purge(now)
        if (L.rpd and self._day_n >= L.rpd) or (L.tpd and self._day_tok >= L.tpd):
            return INF
        w = max(0.0, self.blocked_until - now)
        if L.min_gap_ms:
            w = max(w, self.last_start + L.min_gap_ms / 1000.0 - now)
        if L.rpm and len(self.minute_log) >= L.rpm:
            w = max(w, self.minute_log[0] + MINUTE - now)
        if L.tpm and sum(t for _, t in self.tok_log) >= L.tpm and self.tok_log:
            w = max(w, self.tok_log[0][0] + MINUTE - now)
        return w

    def _reserve(self, now: float) -> None:
        self.minute_log.append(now)
        self.last_start = now
        self._day_n += 1
        if self.persist:
            db.usage_inc(f"p:{self.pid}", self._day, 1)

    async def _pump(self) -> None:
        try:
            while True:
                self._wake.clear()
                sleep_for: Optional[float] = None
                while self.queued and not self.paused:
                    L = self.limits
                    if L.max_inflight and self.inflight >= L.max_inflight:
                        break
                    now = clock.mono()
                    w = self._rate_wait(now)
                    if w == INF:
                        self.flush("daily_cap", f"{self.name}: daily cap reached while queued")
                        break
                    if w > 0:
                        sleep_for = w
                        break
                    r = next(self.classes[p].pop() for p in sorted(self.classes) if self.classes[p].count)
                    self.queued -= 1
                    if r.timer:
                        r.timer.cancel()
                    r.state, r.t_start = "running", now
                    self.inflight += 1
                    self._reserve(now)
                    asyncio.get_running_loop().create_task(self._run(r))
                try:
                    await asyncio.wait_for(self._wake.wait(), sleep_for)
                except asyncio.TimeoutError:
                    pass
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("queue pump crashed (provider %s)", self.pid)

    async def _slot_for_retry(self, budget_end: float) -> None:
        """A retry is another HTTP request: it must pass the same caps before it is sent."""
        while True:
            now = clock.mono()
            w = self._rate_wait(now)
            if w == 0:
                self._reserve(now)
                return
            if w == INF or now + w > budget_end:
                raise AiError(f"{self.name}: no slot available for retry", kind="daily_cap" if w == INF else
                              "queue_timeout")
            await asyncio.sleep(min(w, 5.0))

    def _backoff(self, attempt: int) -> float:
        d = self.limits.retry_base_s * (2 ** attempt)
        return min(MAX_RETRY_DELAY, d * random.uniform(0.75, 1.25))

    async def _run(self, r: Req) -> None:
        L = self.limits
        t0 = clock.mono()
        budget_end = t0 + (L.max_wait_s or 3600)
        attempt, result, error = 0, None, None
        try:
            while True:
                ts = clock.mono()
                try:
                    result = await asyncio.wait_for(r.call(float(L.timeout_s)), L.timeout_s + 2)
                    self._observe_latency(clock.mono() - ts)
                    break
                except asyncio.CancelledError:
                    raise
                except asyncio.TimeoutError:
                    error = AiError(f"{self.name}: timeout after {L.timeout_s}s", kind="timeout", retryable=True)
                except AiError as e:
                    error = e
                except Exception as e:
                    error = AiError(f"{type(e).__name__}", kind="error")
                if not error.retryable or attempt >= self.limits.retries:
                    break
                delay = error.retry_after if error.retry_after is not None else self._backoff(attempt)
                if delay > MAX_RETRY_DELAY or clock.mono() + delay > budget_end:
                    break
                if error.kind == "http_429":
                    self.blocked_until = max(self.blocked_until, clock.mono() + delay)
                await asyncio.sleep(delay)
                try:
                    await self._slot_for_retry(budget_end)
                except AiError as e2:
                    error = e2
                    break
                attempt += 1
                error = None
            if error is None:
                self._on_success(result)
                if not r.fut.done():
                    r.fut.set_result(result)
            else:
                self._on_failure(error)
                if not r.fut.done():
                    r.fut.set_exception(error)
                    r.fut.exception()
        except asyncio.CancelledError:
            if not r.fut.done():
                r.fut.cancel()
            raise
        finally:
            r.state = "done"
            self.inflight = max(0, self.inflight - 1)
            self._dec_pending(r.uid)
            self._poke()

    def _observe_latency(self, s: float) -> None:
        self.lat_ewma = s if not self.lat_ewma else self.lat_ewma * 0.7 + s * 0.3

    def _on_success(self, res) -> None:
        self.served += 1
        self.outcomes.append(True)
        self.consec_fail = 0
        if self.breaker != "closed":
            self.breaker, self.open_mult, self.probe_out = "closed", 1, False
        tok = getattr(res, "tokens", None)
        if tok is None:
            tok = max(1, len(getattr(res, "text", "")) // 3)
        self.tok_log.append((clock.mono(), tok))
        self._day_tok += tok
        if self.persist:
            db.usage_inc(f"p:{self.pid}", self._day, 0, tok)

    def _on_failure(self, e: AiError) -> None:
        self.failed += 1
        self.outcomes.append(False)
        counts = e.retryable or e.status in (401, 403) or e.kind in ("timeout", "network")
        if not counts:
            if self.breaker == "half":
                self.probe_out = False
            return
        self.consec_fail += 1
        L = self.limits
        if self.breaker == "half":
            self.open_mult = min(self.open_mult * 2, 8)
            self._open(L)
        elif L.breaker_fails and self.consec_fail >= L.breaker_fails:
            self._open(L)

    def _open(self, L: Limits) -> None:
        self.breaker = "open"
        self.open_until = clock.mono() + L.breaker_cooldown_s * self.open_mult
        self.probe_out = False
        log.warning("provider %s circuit opened for %ss", self.pid, L.breaker_cooldown_s * self.open_mult)

    def stats(self) -> dict:
        now, L = clock.mono(), self.limits
        self._purge(now)
        day = self._roll_day()
        out = list(self.outcomes)
        return {
            "queued": self.queued, "inflight": self.inflight, "paused": self.paused,
            "rpm_used": len(self.minute_log), "rpm_cap": L.rpm, "rpd_used": self._day_n, "rpd_cap": L.rpd,
            "tpm_used": sum(t for _, t in self.tok_log), "tpm_cap": L.tpm, "tpd_used": self._day_tok, "tpd_cap": L.tpd,
            "error_rate": (out.count(False) / len(out)) if out else 0.0, "avg_latency_s": self.lat_ewma,
            "breaker": self.breaker, "breaker_left_s": max(0.0, self.open_until - now) if self.breaker == "open" else 0.0,
            "served": self.served, "failed": self.failed, "day": day,
            "reset_in_s": seconds_to_reset(clock.wall(), L.reset_tz, L.reset_hour),
            "by_class": {p: cq.count for p, cq in self.classes.items()},
        }

class GateRegistry:
    """Provider id -> Gate. Limits are loaded from / saved to the database; edits apply live."""

    def __init__(self):
        self.gates: Dict[int, Gate] = {}

    def get(self, pid: int) -> Gate:
        g = self.gates.get(pid)
        if g is None:
            p = db.provider_get(pid)
            g = self.gates[pid] = Gate(pid, p["name"] if p else str(pid), limits_from_dict(db.limits_get(pid)))
        return g

    def set_limit(self, pid: int, key: str, value) -> Limits:
        g = self.get(pid)
        d = asdict(g.limits)
        d[key] = value
        db.limits_set(pid, d)
        g.set_limits(limits_from_dict(d))
        return g.limits

    def rename(self, pid: int, name: str) -> None:
        if pid in self.gates:
            self.gates[pid].name = name

    def remove(self, pid: int) -> None:
        g = self.gates.pop(pid, None)
        if g:
            g.close()

    def clear(self) -> None:
        for g in list(self.gates.values()):
            g.close()
        self.gates.clear()

REGISTRY = GateRegistry()
