# ⚡ Siko Reaction Worker — سرویس ری‌اکشن

A single Cloudflare Worker (`worker.js`) that drives Telegram message reactions
through the Bot API: emoji presets (positive / negative / fast …), named
strategies (خنده، لایک، دیسلایک، انرژی …) and per-request configuration.
`help.html` is the embedded usage guide. There is no database — the worker is a
stateless proxy in front of `api.telegram.org`.

## Setup (EN)

1. Create a bot with @BotFather and add it to your channel as an admin with the
   reaction permission.
2. Deploy `worker.js` to Cloudflare Workers (free plan is enough) and store the
   bot token as a Worker **secret** — never hard-code it in the file.
3. Call the worker with the documented parameters (chat/message + strategy or an
   emoji list); `help.html` documents every option.
4. The version constant and creator footer live at the top of `worker.js`; the
   presets/strategies are plain tables you can extend freely.

## خلاصه‌ی فارسی

یک Cloudflare Worker تک‌فایلی که ری‌اکشن پست‌های کانال را با Bot API تنظیم
می‌کند: پیش‌ست‌های ایموجی و استراتژی‌های نام‌دار (خنده، لایک، دیسلایک، انرژی و…)
با پیکربندی در هر درخواست؛ `help.html` راهنمای استفاده است و دیتابیس ندارد.
راه‌اندازی: ساخت بات با BotFather و ادمین‌کردن آن در کانال، دیپلوی `worker.js`
در Cloudflare و ذخیره‌ی توکن به‌صورت Secret (هرگز هاردکد نکنید)، سپس فراخوانی
طبق پارامترهای مستند.
