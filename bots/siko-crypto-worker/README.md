# 💰 ورکر ارز دیجیتال سیکو (Siko Crypto Worker)

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

بات ارز دیجیتال روی Cloudflare Worker با دیتابیس D1 — قیمت لحظه‌ای رمزارزها، مدیریت سبد و دستورات ادمین، همه بدون هیچ سروری. راهنمای کامل استقرار ۰ تا ۱۰۰ (ساخت Worker، اتصال D1 و تنظیم Webhook) به فارسی داخل سورس و پوشه‌ی `docs/` آمده است.

## ✨ امکانات
- 📈 قیمت لحظه‌ای رمزارزها و جست‌وجوی کوین- 💼 مدیریت سبد و دنبال‌کردن دارایی‌ها با D1- ☁️ اجرای کاملاً serverless روی Cloudflare Workers (پلن رایگان)- 📖 راهنمای استقرار فارسی ۰ تا ۱۰۰ داخل کد- ⚙️ تنظیم Webhook از پنل ادمین
## 📋 پیش‌نیازها
- اکانت رایگان Cloudflare- توکن ربات از @BotFather و شناسه‌ی عددی خودتان- یک دیتابیس D1 (ساخت جدول دستی لازم نیست)
## ⚙️ نصب و راه‌اندازی

### گام 1: ساخت ربات
در @BotFather با `/newbot` ربات بسازید و توکن را کپی کنید.

### گام 2: ساخت Worker
Cloudflare Dashboard → Workers & Pages → Create Worker، محتوای `worker.js` را جای‌گذاری و Deploy کنید.

### گام 3: ساخت D1 و اتصال
یک دیتابیس D1 بسازید و مطابق راهنمای داخل کد بایند کنید؛ سپس Webhook را تنظیم و ربات را استارت بزنید.

## 🔒 ذکر منبع

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

استفاده، ویرایش و بازنشر این سورس **فقط با ذکر منبع** مجاز است — حذف یا تغییر این اعتبار مجاز نیست.

---
**EN:** Serverless Telegram crypto bot on Cloudflare Workers — live coin prices, portfolio tracking and admin commands backed by a D1 database, zero servers; the source ships a full Persian deploy guide. Original by @Siko_TMT. **Attribution to @Abolfazl_rwm required.**
