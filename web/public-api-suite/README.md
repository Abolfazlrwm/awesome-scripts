# 🧫 مجموعه APIهای عمومی (Public API Suite)

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

مجموعه‌ای از APIهای آماده‌ی PHP: جستجوی دیجی‌کالا، OCR تصویر، وضعیت کرونا، ایمیل موقت، اینستاگرام، واترمارک، TextNow و… — هر سرویس یک فایل مستقل با خروجی JSON و نمونه‌های تصویری.

## ✨ امکانات

- جستجوی دیجی‌کالا (`api.php`)
- OCR و پردازش تصویر و واترمارک
- ایمیل موقت و TextNow
- وضعیت کرونا و ابزارهای متنوع
- تصاویر نمونه در `Photo/`

## 📋 پیش‌نیازها

- PHP ۷.۴+ با curl

### 📦 وابستگی‌های خارجی (Dependencies)

`photo.php` (ساخت تصویر با متن فارسی و تاریخ شمسی) به دو کتابخانه نیاز دارد که در این مخزن **نیستند** و باید کنار فایل‌ها قرار بگیرند؛ بقیه‌ی سرویس‌ها به آن‌ها نیازی ندارند:

| فایل لازم | چیست | کجا بگذارید |
| --- | --- | --- |
| `Font/FarsiGD.php` | کلاس `FarsiGD` برای چسباندن/راست‌چین کردن حروف فارسی در GD | پوشه‌ی `Font/` کنار `photo.php` |
| `jdf.php` | کتابخانه‌ی تاریخ شمسی jdf (تابع `jdate`) — همان فایلی که در `bots/kaj-anonymous-bot/lib/jdf.php` آمده | کنار `photo.php` |

رندر همچنین به افزونه‌ی GD با FreeType و قلمِ قالب نیاز دارد؛ قلم‌ها در مخزن نیستند. در یک نصب تمیز این endpoint به‌جای خطای PHP، وضعیت HTTP 503 با کد `image_renderer_unavailable` برمی‌گرداند و اطلاعات ورودی را بازتاب نمی‌دهد. خروجی تصویری سند پرداخت نیست؛ وضعیت پرداخت را فقط از درگاه معتبر تأیید کنید.

**EN:** `photo.php` needs two libraries that are *not* shipped here: the `FarsiGD` Persian text-shaping class at `Font/FarsiGD.php`, and the `jdf` Jalali-date library (`jdate()`) at `jdf.php` (the same file ships in `bots/kaj-anonymous-bot/lib/jdf.php`). GD with FreeType and the template fonts are also not bundled. In a clean checkout this endpoint returns HTTP 503 with `image_renderer_unavailable`; it does not prove a payment. The other endpoints do not require these rendering resources.

## ⚙️ نصب و راه‌اندازی

### گام ۱: پیکربندی
1. هر فایل یک سرویس مستقل است؛ مستقیم روی هاست بگذارید و با پارامتر `?q=` یا مشابه صدا بزنید.

### گام ۲: اجرا
```bash
php -S localhost:8000
```

## 🔒 ذکر منبع

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

استفاده، ویرایش و بازنشر این سورس **فقط با ذکر منبع** مجاز است — حذف یا تغییر این اعتبار مجاز نیست.

---
**EN:** Bundle of standalone PHP JSON APIs — Digikala search, OCR, temp mail, Instagram, watermark and more. **Attribution to @Abolfazl_rwm required.**
