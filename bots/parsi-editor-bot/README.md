# ✂️ ربات ادیتور پارسی (Parsi Editor Bot)

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

ربات ادیتور تصویر و PDF برای تلگرام با python-telegram-bot — واترمارک، تغییر اندازه، برش، بیش از ۳۰ فیلتر تصویری، ساخت بنر و تبدیل/ادغام PDF از داخل خود تلگرام. وضعیت هر کاربر در دیتابیس SQLite نگه‌داری می‌شود و گفتگوها با ConversationHandler چندمرحله‌ای مدیریت می‌شوند. OpenCV اختیاری است و اگر نصب نبود بات بدون امکانات ویدئویی کار می‌کند.

## ✨ امکانات
- 🖼 واترمارک متنی/تصویری، resize و crop با پیش‌نمایش- 🎨 بیش از ۳۰ فیلتر تصویر با PIL (روشنایی، کنتراست، بلور، هنری…)- 📄 تبدیل عکس به PDF و ادغام چند PDF با img2pdf- 🧾 ساخت بنر و کاور پروفایل با فونت فارسی- 💾 وضعیت کاربران در SQLite؛ چت‌های چندمرحله‌ای با ConversationHandler- 🧩 OpenCV اختیاری — افتادن هوشمند امکانات ویدئویی
## 📋 پیش‌نیازها
- Python ۳.۱۰+- کتابخانه‌ها: `pip install -r requirements.txt`- توکن ربات از @BotFather
## ⚙️ نصب و راه‌اندازی

### گام 1: نصب وابستگی‌ها
```bash
pip install -r requirements.txt
```

### گام 2: گذاشتن توکن
در ابتدای `parsi_editor_bot.py` مقدار `BOT_TOKEN` را با توکن ربات خود جایگزین کنید.

### گام 3: اجرا
```bash
python parsi_editor_bot.py
```

## 🔒 ذکر منبع

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

استفاده، ویرایش و بازنشر این سورس **فقط با ذکر منبع** مجاز است — حذف یا تغییر این اعتبار مجاز نیست.

---
**EN:** Telegram image/PDF editor bot on python-telegram-bot — watermark, resize/crop, 30+ PIL filters, banner maker and PDF convert/merge, SQLite user state, ConversationHandler flows; OpenCV optional. Original by @ShahghaIab (Sourcekade). **Attribution to @Abolfazl_rwm required.**
