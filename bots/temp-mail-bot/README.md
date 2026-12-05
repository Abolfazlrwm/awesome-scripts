# 📭 ربات ایمیل موقت (Temp Mail Bot)

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

ربات ساخت و مدیریت ایمیل موقت با pyTelegramBotAPI — ساختن نشانی یک‌بارمصرف از طریق API سرویس، دریافت و نمایش پیام‌های ورودی در پنل اینلاین و حذف/تازه‌سازی صندوق. درخواست‌ها با سشن retry-دار (backoff نمایی) ساخته می‌شوند تا خطاهای موقت سرویس کاربر را نیندازد. قفل کانال اجباری و پنل ادمین هم دارد.

## ✨ امکانات
- 📮 ساختن نشانی ایمیل موقت با یک دکمه از API سرویس- 📥 دریافت و مرور پیام‌های ورودی در پنل اینلاین- 🔁 سشن requests با retry + backoff برای پایداری- 🔒 قفل کانال اجباری قبل از استفاده- 🛠 پنل ادمین و آمار با SQLite
## 📋 پیش‌نیازها
- Python ۳.۹+- `pip install -r pyTelegramBotAPI requests urllib3` یا `pip install -r requirements.txt`- توکن ربات و شناسه‌ی عددی ادمین‌ها
## ⚙️ نصب و راه‌اندازی

### گام 1: نصب وابستگی‌ها
```bash
pip install -r requirements.txt
```

### گام 2: تنظیم توکن
در ابتدای `temp_mail_bot.py` مقدار `TOKEN` را با توکن ربات و `ADMIN_IDS` را با شناسه‌ی خودتان جایگزین کنید.

### گام 3: اجرا
```bash
python temp_mail_bot.py
```

## 🔒 ذکر منبع

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

استفاده، ویرایش و بازنشر این سورس **فقط با ذکر منبع** مجاز است — حذف یا تغییر این اعتبار مجاز نیست.

---
**EN:** Disposable-email bot on pyTelegramBotAPI — creates one-shot addresses through the upstream mail API, renders incoming messages in an inline panel, retry-backed HTTP sessions, forced channel lock and SQLite bookkeeping. Original by @MansourDev (Sourcekade). **Attribution to @Abolfazl_rwm required.**
