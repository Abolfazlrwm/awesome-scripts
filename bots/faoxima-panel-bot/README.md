# 🛰 ربات فاکسیما — فروشگاه VPN چندپنلی (Faoxima Panel Bot)

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

بازطراحی بهینه‌شده‌ی «ربات میرزا» برای فروش و مدیریت اکانت‌های VPN روی تلگرام — پشتیبانی هم‌زمان از پنل‌های Marzban، Marzneshin، x-ui، Hiddify، IBSng و WGDashboard، ساخت خودکار لینک اشتراک، انبارداری پیشرفته، فروش دستی عمده، پنل ادمین وب و پرداخت زرین‌پال. سرویس `sub/` لینک‌های اشتراک را مستقل سرو می‌کند و `cronbot/` کارهای دوره‌ای را می‌سپارد. با کامیپوزر و درخت `vendor/` عرضه می‌شود.

## ✨ امکانات
- 🔌 اتصال هم‌زمان به Marzban، Marzneshin، x-ui، Hiddify، IBSng و WGDashboard- 🛒 فروشگاه اکانت: ساخت/تمدید/ارتقا خودکار و لینک اشتراک (sub/)- 📦 انبارداری پیشرفته — فروش دستی عمده و پنل اضطراری- 🎨 رنگ‌بندی دکمه‌ها و ایموجی پرمیوم برای مالک- 🧾 پنل وب ادمین بازطراحی‌شده + پرداخت زرین‌پال- ⏰ cronbot برای کارهای دوره‌ای و گزارش‌ها
## 📋 پیش‌نیازها
- PHP ۸+ با افزونه‌های mysqli/PDO و cURL- یک دیتابیس MySQL و مشخصات آن در `config.php`- هاست/سرور با HTTPS برای Webhook و پنل وب- `composer install` اگر `vendor/` موجود نباشد
## ⚙️ نصب و راه‌اندازی

### گام 1: پیکربندی
فایل `config.php` را با مشخصات دیتابیس و توکن ربات پر کنید (پیش‌فرض‌ها خالی و بدون سکرت هستند).

### گام 2: استقرار
کل پوشه را روی هاست بگذارید، Webhook را روی فایل ورودی ربات تنظیم کنید و `sub/` را به‌عنوان سرویس‌دهنده‌ی لینک اشتراک در دسترس بگذارید.

### گام 3: پنل وب
پنل ادمین وب روی همان هاست بالا می‌آید؛ ورود و پیکربندی پنل‌های VPN را از داخل بخش مدیریت انجام دهید.

## 🔒 ذکر منبع

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

استفاده، ویرایش و بازنشر این سورس **فقط با ذکر منبع** مجاز است — حذف یا تغییر این اعتبار مجاز نیست.

---
**EN:** Refactored 'Mirza' VPN-account shop bot (1142 files incl. composer vendor/): simultaneous Marzban/Marzneshin/x-ui/Hiddify/IBSng/WGDashboard panel integrations, auto subscription links (sub/), web admin panel, ZarinPal payments, warehouse & bulk manual sales. Ships with its own license. (Sourcekade). **Attribution to @Abolfazl_rwm required.**
