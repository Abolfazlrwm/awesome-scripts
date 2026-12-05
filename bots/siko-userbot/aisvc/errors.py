"""AI errors. `kind` drives retry policy, failover and the user-facing message."""
from typing import Optional
GENERIC_PUBLIC = "خطا در ارتباط با سرویس هوش مصنوعی. لطفاً کمی بعد دوباره امتحان کنید یا با ادمین تماس بگیرید"
PUBLIC = {
    "queue_full": "🚦 صف پردازش این مدل پر است. لطفاً چند لحظه بعد دوباره امتحان کنید.",
    "queue_timeout": "⌛ زمان انتظار شما در صف تمام شد. لطفاً دوباره امتحان کنید.",
    "user_limit": "⏳ تعداد درخواست‌های شما از حد مجاز بیشتر شده است. کمی صبر کنید و دوباره امتحان کنید.",
    "duplicate": "♻️ این درخواست همین چند لحظه پیش ثبت شده است.",
    "daily_cap": "📅 سقف استفاده‌ی روزانه‌ی این سرویس تمام شده است. بعداً دوباره امتحان کنید.",
    "breaker_open": "🛠 این سرویس موقتاً در دسترس نیست؛ کمی بعد دوباره امتحان کنید.",
    "paused": "⏸ این سرویس موقتاً توسط ادمین متوقف شده است.",
    "flushed": "🧹 درخواست شما از صف حذف شد. دوباره امتحان کنید.",
    "no_model": "در حال حاضر هیچ مدل هوش مصنوعی فعالی تنظیم نشده. لطفاً به ادمین اطلاع دهید.",
    "credits": "اعتبار شما تمام شده است. برای دریافت اعتبار بیشتر با ادمین تماس بگیرید",
    "disabled": "⛔ سرویس هوش مصنوعی توسط ادمین غیرفعال شده است.",
    "locked": "پیام قبلی شما هنوز در حال پردازش است، لطفاً صبر کنید",
}
FAILOVER_KINDS = {"queue_full", "queue_timeout", "breaker_open", "paused", "daily_cap", "timeout", "network",
                  "http_5xx", "http_429"}

class AiError(Exception):
    """`str(e)` is the detailed (admin-only, redacted) text; `.public` is safe for ordinary users."""

    def __init__(self, message: str = "", *, kind: str = "error", status: Optional[int] = None,
                 retry_after: Optional[float] = None, retryable: bool = False):
        super().__init__(message or kind)
        self.kind = kind
        self.status = status
        self.retry_after = retry_after
        self.retryable = retryable

    @property
    def public(self) -> str:
        return PUBLIC.get(self.kind, GENERIC_PUBLIC)
