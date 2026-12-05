# 🎮 Stars Game Mini App — مینی‌اپ بازی استارز

Telegram bot + WebApp (PHP) that runs competitive mini-games funded by Telegram
Stars deposits: a 5×5 tic-tac-toe board (4-in-a-row wins), a shared multiplayer
Arena, a multiplayer Crash curve, dice (تاس) and rock (سنگ) games. It also ships
a referral system with a 10% deposit commission, mandatory-channel join,
withdrawal locking and an admin panel with an order log channel.

## Setup (EN)

1. Requirements: PHP 8+ with the curl extension and an HTTPS host that serves
   `game.php` (the WebApp page).
2. Fill the constants at the top of `bot.php`: `BOT_TOKEN`, `BOT_USERNAME`,
   `WEBAPP_URL` (public URL of `game.php`), `ADMIN_ID`, `LOG_CHANNEL_ID`.
3. Register the webhook for `bot.php` (or run polling) — keep `WEBAPP_URL` in
   sync with the deployed `game.php`.
4. Send `/start`, deposit Stars and play. Timers, board size and rewards are
   `define()`d at the top of `bot.php`; the PNG files next to `game.php` are the
   game assets and must ship with it.

## خلاصه‌ی فارسی

ربات PHP با مینی‌اپ وب برای بازی‌های رقابتی با واریز استارز تلگرام: دوز ۵×۵،
آرنا و انفجار چندنفره، تاس و سنگ. سیستم معرفی با ۱۰٪ کمیسیون واریز، جوین اجباری،
قفل برداشت و پنل ادمین دارد. برای راه‌اندازی به PHP 8+ و هاست HTTPS برای
`game.php` نیاز دارید؛ ثابت‌های `BOT_TOKEN`، `WEBAPP_URL`، `ADMIN_ID` و
`LOG_CHANNEL_ID` را بالای `bot.php` تنظیم و وبهوک را ثبت کنید. تصاویر PNG کنار
`game.php` assetهای بازی هستند و باید همراه فایل بمانند.
