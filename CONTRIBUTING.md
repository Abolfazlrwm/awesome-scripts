# 🤝 راهنمای مشارکت

خوشحالیم که می‌خوای توی این پروژه مشارکت کنی! لطفاً قبل از ارسال تغییرات، این چند نکته رو رعایت کن.

## 📁 ساختار پروژه

پروژه‌ها بر اساس نوع‌شان در سه پوشه قرار دارن: `bots/` (ربات‌های تلگرام)، `web/` (ابزارهای وب) و `desktop/` (ابزارهای دسکتاپ). هر پروژه یک زیرپوشه‌ی مستقل با `README.md` اختصاصی خودشه.

## ➕ اضافه کردن پروژه‌ی جدید

**راه سریع — اسکالدا:** از ابزار آماده استفاده کن تا همه‌ی فایل‌های اولیه با قالب استاندارد ساخته بشن:

```bash
python tools/new_project.py my-new-bot --lang python   # python | php | node | web
```

**قدم‌های کامل:**

1. یک پوشه‌ی جدید با نام مناسب (کوچک، با خط تیره، انگلیسی) داخل پوشه‌ی دسته‌ی مربوطه (`bots/`، `web/` یا `desktop/`) بساز — یا با اسکالدا بساز.
2. یک `README.md` برای پروژه‌ات بنویس که شامل توضیح، نحوه‌ی نصب و اجرا باشه (انگلیسی + فارسی).
3. کد رو تمیز و مرتب نگه‌دار و از commit های واضح استفاده کن. وابستگی‌های شخص ثالث رو در `requirements.txt` (یا `package.json`) بنویس؛ اگه پروژه فقط کتابخانه استاندارد داره، همین رو با کامنت توی فایل بگو.
4. لینک پروژه‌ی جدید رو به جدول مناسب توی `README.md` اصلی (روت پروژه) اضافه کن — هم بخش انگلیسی هم بخش فارسی. README تک‌منبع حقیقت کاتالوگه.
5. داده‌های کاتالوگ رو دوباره بساز و اعتبارسنجی رو اجرا کن — هر دو باید سبز بشن:

```bash
python tools/generate_catalog.py       # بازتولید data/catalog.json و data/catalog.js
python tools/generate_sitemap.py       # فقط اگر صفحات index.html پروژه‌ها تغییر کردند
# پیش از تولید داده‌های عمومی، فقط فایل‌های بازبینی‌شده‌ی پروژه را stage کن.
git add -- bots/my-new-bot             # مسیر پروژه‌ی خودت را جایگزین کن
python tools/generate_stats.py         # بازتولید data/stats.{json,js} — هر بار که فایل‌های پروژه تغییر کرد
python tools/generate_code_index.py    # بازتولید ایندکس جست‌وجوی کد — هر بار که فایل‌های پروژه تغییر کرد
python tools/validate_projects.py      # باید همه‌ی پروژه‌ها سبز و «README/catalog consistency» پاس بشه
python tools/validate_projects.py --project my-new-bot   # بررسی سریع فقط یک پروژه
python -m pytest tools/tests -q        # suite تست pipeline (نیازمند pip install -r requirements-dev.txt)
```

> 📌 **نکته:** هر پروژه باید یک خط تماس شامل `Telegram: @Abolfazl_rwm` در README خودش داشته باشه و تبلیغ یا اسم شخص ثالث دیگه‌ای در کد یا مستندات نباید باشه.

راهنمای کامل کار روی مخزن (ابزارها، سایت، قرارداد a11y، چک‌لیست ریلیز) در [docs/DEVELOPMENT.md](./docs/DEVELOPMENT.md) و معماری pipeline در [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) است.

## 🐛 گزارش باگ یا پیشنهاد

- برای مشکل قابل‌مشاهده، [فرم گزارش باگ](https://github.com/Abolfazlrwm/awesome-scripts/issues/new?template=bug_report.yml) را با نام پروژه، محیط اجرا و نتیجه‌ی مورد انتظار پر کن.
- برای [بهبود ابزار موجود](https://github.com/Abolfazlrwm/awesome-scripts/issues/new?template=feature_request.yml) یا [پیشنهاد پروژه‌ی جدید](https://github.com/Abolfazlrwm/awesome-scripts/issues/new?template=idea.md)، فرم متناسب را انتخاب کن.
- سؤال عمومی را در [Discussions](https://github.com/Abolfazlrwm/awesome-scripts/discussions) بپرس. برای مشکل امنیتی از [مسیر خصوصی](SECURITY.md) استفاده کن. فایل واقعی CSV، توکن، شناسه‌های خصوصی و لاگ حاوی اطلاعات مشتری را در Issue عمومی نگذار.

## 🔀 ارسال Pull Request

1. یک برنچ جدید از `main` بساز.
2. تغییراتت رو با commit message های واضح ثبت کن.
3. مطمئن شو کدت اجرا می‌شه و لینک‌های README شکسته نیستن.
4. یک Pull Request باز کن و توضیح کوتاهی از تغییرات بده.

ممنون بابت وقتی که می‌ذاری 🙏
