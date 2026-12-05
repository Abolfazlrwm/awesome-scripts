"""Pure logic of the AI secretary (".منشی ai"): settings, short rolling memory, anti-loop guards,
output directives. Telegram I/O lives in ext/ai.py."""
import random
import re
from collections import deque
from dataclasses import dataclass, fields
from typing import Deque, Dict, List, Optional, Tuple
from . import render

@dataclass
class SecSettings:
    persona: str = ""
    allowed: str = ""
    unknown_reply: str = "فعلاً در دسترس نیستم، بعداً جواب می‌دم 🙏"
    disclose: str = "honest"
    delay_min: float = 2.0
    delay_max: float = 6.0
    owner_pause_s: int = 120
    chat_cooldown_s: int = 8
    per_chat_hour: int = 30
    per_user_day: int = 100
    memory_msgs: int = 8
    max_in_chars: int = 600

KEYS = {
    "پرسونا": ("persona", "text", 0, 500), "لحن": ("persona", "text", 0, 500),
    "اطلاعات": ("allowed", "text", 0, 500),
    "پاسخ‌نامشخص": ("unknown_reply", "text", 1, 300), "پاسخ_نامشخص": ("unknown_reply", "text", 1, 300),
    "هویت": ("disclose", "enum", 0, 0),
    "تاخیر": ("delay", "range", 0, 60), "تأخیر": ("delay", "range", 0, 60),
    "مکث": ("owner_pause_s", "int", 0, 86400), "کولداون": ("chat_cooldown_s", "int", 0, 3600),
    "سقف_چت": ("per_chat_hour", "int", 1, 1000), "سقف_کاربر": ("per_user_day", "int", 1, 10000),
    "حافظه": ("memory_msgs", "int", 0, 20),
}
DISCLOSE = {"صادق": "honest", "صادقانه": "honest", "honest": "honest", "ارجاع": "defer", "defer": "defer"}
_FA = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

def settings_from_dict(d: Optional[dict]) -> SecSettings:
    s = SecSettings()
    for f in fields(SecSettings):
        if d and f.name in d:
            try:
                cur = getattr(s, f.name)
                setattr(s, f.name, type(cur)(d[f.name]))
            except (TypeError, ValueError):
                pass
    if s.delay_max < s.delay_min:
        s.delay_max = s.delay_min
    return s

def apply_setting(d: dict, key: str, value: str) -> Tuple[bool, str]:
    """Mutate `d` for ".منشی ai تنظیم <key> <value>". -> (ok, message)."""
    spec = KEYS.get(key.strip())
    if not spec:
        return False, "کلید نامعتبر. کلیدها: " + "، ".join(sorted({k for k in KEYS if "_" not in k}))
    field_, kind, lo, hi = spec
    v = value.strip()
    if kind == "text":
        if len(v) > hi or (len(v) < lo):
            return False, f"طول متن باید بین {lo} و {hi} نویسه باشد"
        d[field_] = v
        return True, "ثبت شد"
    if kind == "enum":
        if v.lower() not in DISCLOSE:
            return False, "مقدار: صادق | ارجاع"
        d[field_] = DISCLOSE[v.lower()]
        return True, "ثبت شد"
    nums = re.findall(r"-?\d+(?:\.\d+)?", v.translate(_FA))
    if any(n.startswith("-") for n in nums):
        return False, "عدد منفی مجاز نیست"
    if kind == "range":
        if not nums or len(nums) > 2:
            return False, "نمونه: <code>.منشی ai تنظیم تاخیر 2 6</code> (ثانیه)"
        a = float(nums[0])
        b = float(nums[1]) if len(nums) == 2 else a
        if not (0 <= a <= hi and 0 <= b <= hi):
            return False, f"بین ۰ و {hi} ثانیه"
        d["delay_min"], d["delay_max"] = min(a, b), max(a, b)
        return True, "ثبت شد"
    if len(nums) != 1:
        return False, "یک عدد وارد کنید"
    n = int(float(nums[0]))
    if not (lo <= n <= hi):
        return False, f"عدد باید بین {lo} و {hi} باشد"
    d[field_] = n
    return True, "ثبت شد"

class SecMemory:
    def __init__(self):
        self.d: Dict[Tuple[int, int], Deque[Tuple[str, str]]] = {}

    def add(self, key, role: str, text: str, n: int) -> None:
        if n <= 0:
            return
        dq = self.d.setdefault(key, deque(maxlen=n))
        if dq.maxlen != n:
            dq = self.d[key] = deque(dq, maxlen=n)
        dq.append((role, text))

    def get(self, key) -> List[Tuple[str, str]]:
        return list(self.d.get(key, ()))

    def clear_chat(self, chat_id: int) -> None:
        for k in [k for k in self.d if k[0] == chat_id]:
            self.d.pop(k, None)

    def clear(self) -> None:
        self.d.clear()

class SecGuard:
    """Per session. Cooldown, hourly/daily caps, owner-activity pause and ping-pong (secretary vs secretary) detection."""
    LOOP_WINDOW_S = 1.5
    LOOP_COUNT = 3
    LOOP_PAUSE_S = 600

    def __init__(self):
        self.last_reply: Dict[int, float] = {}
        self.chat_log: Dict[int, Deque[float]] = {}
        self.user_day: Dict[int, Tuple[int, int]] = {}
        self.owner_active: Dict[int, float] = {}
        self.loop_hits: Dict[int, int] = {}
        self.paused_until: Dict[int, float] = {}
        self.busy: set = set()

    def owner_wrote(self, chat_id: int, now: float) -> None:
        self.owner_active[chat_id] = now

    def note_incoming(self, chat_id: int, now: float) -> None:
        lr = self.last_reply.get(chat_id)
        if lr is not None and 0 <= now - lr <= self.LOOP_WINDOW_S:
            self.loop_hits[chat_id] = self.loop_hits.get(chat_id, 0) + 1
            if self.loop_hits[chat_id] >= self.LOOP_COUNT:
                self.paused_until[chat_id] = now + self.LOOP_PAUSE_S
                self.loop_hits[chat_id] = 0
        else:
            self.loop_hits[chat_id] = 0

    def check(self, chat_id: int, user_id: int, s: SecSettings, now: float, day: int) -> Optional[str]:
        """None = allowed, else the reason (for logs/tests)."""
        if chat_id in self.busy:
            return "busy"
        if now < self.paused_until.get(chat_id, 0):
            return "loop_pause"
        if now - self.owner_active.get(chat_id, -1e9) < s.owner_pause_s:
            return "owner_active"
        if now - self.last_reply.get(chat_id, -1e9) < s.chat_cooldown_s:
            return "cooldown"
        log = self.chat_log.setdefault(chat_id, deque())
        while log and now - log[0] > 3600:
            log.popleft()
        if len(log) >= s.per_chat_hour:
            return "chat_cap"
        d, n = self.user_day.get(user_id, (day, 0))
        if d == day and n >= s.per_user_day:
            return "user_cap"
        return None

    def note_reply(self, chat_id: int, user_id: int, now: float, day: int) -> None:
        self.last_reply[chat_id] = now
        self.chat_log.setdefault(chat_id, deque()).append(now)
        d, n = self.user_day.get(user_id, (day, 0))
        self.user_day[user_id] = (day, (n + 1) if d == day else 1)
        if len(self.last_reply) > 2000:
            for k in [k for k, t in self.last_reply.items() if now - t > 3600]:
                self.last_reply.pop(k, None)
                self.chat_log.pop(k, None)

    def clear_chat(self, chat_id: int) -> None:
        for dct in (self.last_reply, self.chat_log, self.owner_active, self.loop_hits, self.paused_until):
            dct.pop(chat_id, None)

def delay_for(s: SecSettings) -> float:
    return random.uniform(s.delay_min, s.delay_max) if s.delay_max > s.delay_min else s.delay_min

def shrink_in(text: str, limit: int) -> str:
    t = " ".join((text or "").split())
    return t if len(t) <= limit else t[:limit] + "…"

def plain_chat(text: str) -> str:
    """Secretary replies are sent as plain text: drop markdown decoration the model may add."""
    t = re.sub(r"```[\w+-]*\n?|```", "", text or "")
    t = re.sub(r"(\*\*|__|`)", "", t)
    t = re.sub(r"(?m)^\s*#{1,6}\s+", "", t)
    return t.strip()

def parse_output(out: str, max_len: int = 1200) -> Tuple[str, str]:
    """-> ("noreply"|"unsure"|"reply"|"empty", text)."""
    t = (out or "").strip()
    if not t:
        return "empty", ""
    if "<NOREPLY>" in t:
        return "noreply", ""
    if "<UNSURE>" in t:
        return "unsure", ""
    t = render.neutralize_command_prefix(plain_chat(t))[:max_len].strip()
    return ("reply", t) if t else ("empty", "")
