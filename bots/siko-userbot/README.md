# 🧩 Siko Userbot — فریم‌ورک ماژولار سلف‌باز

A modular Telegram userbot framework built on kurigram (a pyrogram fork):
`core.py` boots the clients and the persistent store, `ext/` ships the plugin
modules (AI assistant with admin/safety/prompt services, store, panel,
secretary, presence, price, forwards, access control, groups and more), and
`main.py` installs every plugin and runs the event loop. All configuration
comes from a documented `.env` — nothing is hard-coded.

## Setup (EN)

1. `pip install -r requirements.txt` (kurigram, tgcrypto, uvloop, httpx).
2. `cp .env.example .env` and fill in `BOT_TOKEN` (from @BotFather), `API_ID` /
   `API_HASH` (from my.telegram.org), `ADMIN_ID` and a long random `AI_SECRET`.
3. `python main.py` — the core validates the environment, starts the bot client
   and loads every `ext/` plugin; userbot sessions are managed in-process.
4. Add your own plugins as files in `ext/` — each module registers its handlers
   through `ext.install()`, so no wiring is needed.

## خلاصه‌ی فارسی

فریم‌ورک سلف‌باز ماژولار بر پایه‌ی kurigram: هسته در `core.py`، پلاگین‌ها در
`ext/` (دستیار AI، فروشگاه، پنل، منشی، حضور، قیمت، فوروارد و…) و اجرا با
`main.py`. نصب: ابتدا `pip install -r requirements.txt`، سپس `.env.example` را
به `.env` تبدیل و `BOT_TOKEN`، `API_ID`، `API_HASH`، `ADMIN_ID` و `AI_SECRET`
(یک رشته‌ی تصادفی بلند) را پر کنید و `python main.py` را اجرا کنید. پلاگین‌های
تازه را داخل `ext/` بگذارید؛ هر ماژول هندلرهای خودش را ثبت می‌کند.
