# What Chats Do I Own? — replica of @WhatIOwnBot

A from-scratch replica built from the exploration snapshot in `SNAPSHOT.md`
(2026-11-13). The original bot's real source and server are not accessible;
this is a clean re-implementation of its visible behaviour.

## What it does
- `/start` → the original's welcome text + a reply keyboard with 4 buttons.
- Each button is a Telegram **request-chat** button. The user's own Telegram
  client filters their chats and shows a picker:
  1. `List of channels where I am an admin` — channels, user is administrator
  2. `List of group chats where I am an admin` — groups, user is administrator
  3. `List of my channels` — channels, user is the owner/creator
  4. `List of my group chats` — groups, user is the owner/creator
- Picking a chat sends the bot a `chat_shared` update; the bot replies with
  the chat's name, linked to `https://t.me/<username>` when the chat is public.
- Everything else (random text, `/help`, `/settings`, …) gets no reply —
  exactly like the original.

There is no database, no admin panel, no forced join and no payments,
because the original has none of those.

## Run it
```bash
pip install -r requirements.txt
BOT_TOKEN=<your token from @BotFather> python3 bot.py
```
The token is read from the `BOT_TOKEN` environment variable only — it is
never written into any file.

## Make your bot look like the original (BotFather)
Telegram only lets a bot's owner set these via @BotFather:
- `/setname` → `What Chats Do I Own?`
- `/setabouttext` → the about text in `bot.py` (`BOT_ABOUT_TEXT`)
- `/setdescription` → same text as the about text
- `/setuserpic` → a picture of your choice (the original's avatar was not copied)
- Commands list: the original exposes no command menu; setting just
  `start` is optional and does not change behaviour.

## Verify
```bash
python3 test_smoke.py   # 26 checks against SNAPSHOT.md — keyboard + texts
```

## Files
- `bot.py` — the whole replica (aiogram 3.x, polling)
- `SNAPSHOT.md` — the dated exploration record this was built from
- `REPORT.md` — what matches, the one deviation, and the honest limits
- `test_smoke.py` — offline verification against the snapshot

---

## خلاصه‌ی فارسی

باز‌سازی تمیز و کامل ربات @WhatIOwnBot فقط از روی رفتار قابل‌مشاهده‌ی آن:
`/start` متن خوش‌آمد به‌همراه یک کیبورد با ۴ دکمه‌ی request-chat بومی می‌فرستد
(کانال/گروه × ادمین/مالک). انتخاب چت در کلاینت خودِ کاربر فیلتر می‌شود و ربات
نام و لینک چت را نشان می‌دهد؛ هیچ دیتابیس، پنل ادمین، جوین اجباری یا پرداختی در
کار نیست. راه‌اندازی: `pip install -r requirements.txt` (فقط aiogram)، سپس
`BOT_TOKEN` را در env تنظیم و `python bot.py` را اجرا کنید. `test_smoke.py`
نیز یک تست دود ساده برای پاسخ‌های پایه است.
