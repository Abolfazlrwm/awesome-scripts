# 🔎 NullX v5 — Recon & Vulnerability Detection

A detection-only reconnaissance and vulnerability-detection CLI (~70 checks):
WordPress exposures, security headers, TLS/cookie issues, directory listings,
known CVE fingerprints and XML-RPC/SSRF exposure — with scope enforcement, rate
limiting and HTML/CSV reports. Standard library only (PyYAML is optional, for
YAML scope files).

## Setup (EN)

1. `python3 nullx.py --help` — nothing to install; Python 3.8+ (optionally
   `pip install pyyaml` for YAML scope files).
2. Scan **only assets you own or are explicitly authorized to test** — the tool
   is scope-enforced and rate-limited by design; detection-only, no exploitation.
3. Examples: `python3 nullx.py -u https://example.com` for a single host; the
   written report (HTML/CSV) is meant for triage and follow-up on your own stack.

## خلاصه‌ی فارسی

ابزار خط‌فرمانی ریکان و شناسایی آسیب‌پذیری «فقط تشخیصی» با حدود ۷۰ چک:
افشاگریزهای وردپرس، هدرهای امنیتی، TLS و کوکی، دایرکتوری لیستینگ، اثر انگشت
CVEهای شناخته‌شده و XML-RPC/SSRF؛ با محدودسازی اسکوپ، محدودیت نرخ و گزارش
HTML/CSV. فقط کتابخانه‌ی استاندارد پایتون را می‌خواهد — `python3 nullx.py
--help`. **فقط روی دارایی‌های خودتان یا اهدافی که مجوز تست صریح دارید استفاده
کنید؛ این ابزار exploiting انجام نمی‌دهد و صرفاً یافته‌ها را گزارش می‌کند.**
