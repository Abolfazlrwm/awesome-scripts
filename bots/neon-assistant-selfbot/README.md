# 🌟 سلف دستیار نئون (Neon Assistant Selfbot)

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

دستیار شخصی ترکیبی از Telethon (برای اکانت) و python-telegram-bot (برای پنل ربات) با تم نئونی — پاسخ با هوش مصنوعی، ترجمه‌ی متن، تبدیل متن به گفتار، ساخت QR، اخبار و قیمت ارز/طلا، پاک‌سازی پیام‌های خصوصی و پنل قفل‌ها. امکانات سنگین (TTS، yt-dlp، PIL) اختیاری‌اند و در نبودشان بات بالا می‌آید.

## ✨ امکانات
- 🤖 پاسخ‌دهی هوشمند به پیام‌ها و ترجمه‌ی متن (fa/en)- 🗣 تبدیل متن به گفتار با gTTS و ساخت QR Code- 📰 اخبار و قیمت لحظه‌ای ارز/طلا از API عمومی- 🧹 پاک‌سازی گروهی پیام‌های خصوصی (PV cleanup) با فیلتر- 🔐 پنل قفل‌ها (ربات/مدیا/لینک…) و آمار سلف- 🧩 معماری دو-کلاینت: Telethon برای اکانت، PTB برای پنل ربات
## 📋 پیش‌نیازها
- Python ۳.۱۰+- `API_ID` و `API_HASH` از my.telegram.org- توکن یک ربات از @BotFather و شناسه‌ی عددی ادمین
## ⚙️ نصب و راه‌اندازی

### گام 1: نصب وابستگی‌ها
```bash
pip install -r requirements.txt
```

### گام 2: تنظیم متغیرها
در ابتدای `neon_assistant.py` مقادیر `API_ID`، `API_HASH`، `BOT_TOKEN` و `ADMIN_ID` را پر کنید.

### گام 3: اجرا و ورود
```bash
python neon_assistant.py
```
اولین اجرا شماره‌ی اکانت و کد ورود را می‌پرسد و سشن می‌سازد.

## 🔒 ذکر منبع

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

استفاده، ویرایش و بازنشر این سورس **فقط با ذکر منبع** مجاز است — حذف یا تغییر این اعتبار مجاز نیست.

---
**EN:** Hybrid Telethon (account) + python-telegram-bot (panel) assistant selfbot with a neon-themed inline UI — AI replies, translation, TTS, QR maker, news/prices, PV message cleanup and a locks panel; heavy extras are optional imports. **Attribution to @Abolfazl_rwm required.**
