# 🛠 Her Self Builder — ربات سازنده‌ی سلف

A single-file, Railway-ready Telegram bot that combines the raw Bot API (for
colored-button panels) with in-process pyrogram selfbots: owners spin up selfbot
instances from the panel, sessions are encrypted at rest with AES-256-GCM +
scrypt, and the package includes a diamond economy (balance, betting, in-group
transfers), multi-channel forced join with admin management and an optional
report chat.

## Setup (EN)

1. `pip install -r requirements.txt` (aiohttp, Pillow, cryptography, pyrogram)
   or deploy to Railway with the env vars below.
2. Required env: `BOT_TOKEN`, `API_ID`, `API_HASH`; optional: `OWNERS`
   (comma-separated Telegram IDs), `CHANNEL`, `SUPPORT`, `DATA_DIR`, `ENC_KEY`,
   `REPORT_CHAT`, `FONT_PATH`.
3. `python bot.py` — the bot validates the environment, builds its panel and
   starts listening. Never commit real tokens; keep `ENC_KEY` secret, because
   stored sessions are only as safe as that key.
4. Sessions live encrypted inside `DATA_DIR`; losing `ENC_KEY` means losing
   access to the stored sessions.

## خلاصه‌ی فارسی

ربات تک‌فایلی «سازنده‌ی سلف»: مالک‌ها از پنل دکمه‌ای، سلف‌های pyrogram
درون‌پروسه‌ای می‌سازند؛ سشن‌ها با AES-256-GCM و scrypt رمزنگاری و در `DATA_DIR`
ذخیره می‌شوند. اقتصاد الماس (موجودی، شرط‌بندی، انتقال در گروه)، جوین اجباری
چندکاناله با مدیریت ادمین و چت گزارش اختیاری دارد. متغیرهای الزامی: `BOT_TOKEN`،
`API_ID`، `API_HASH`؛ اختیاری: `OWNERS`، `CHANNEL`، `SUPPORT`، `ENC_KEY` و… .
بعد از نصب پیش‌نیازها فقط `python bot.py` را اجرا کنید و `ENC_KEY` را هرگز گم
نکنید.
