# 💬 Persian GPT UI — رابط چت فارسی به سبک ChatGPT

A Persian ChatGPT-style chat UI in a single file: conversation history, Markdown
rendering, RTL layout and a built-in API guide card. Bring your own key — it
talks to any OpenAI-compatible `/v1/chat/completions` endpoint (OpenAI,
OpenRouter, local gateways) directly from the browser, so the key only lives in
your browser's local storage and never touches a third-party backend.

## Setup (EN)

1. Host `index.html` on any static host; no backend and no build step.
2. Open the page, fill in the API guide card with your endpoint URL, API key and
   model name (stored locally in the browser).
3. Chat away — history is kept per conversation and can be cleared with one
   button; switching endpoints is instant.

## خلاصه‌ی فارسی

رابط چت تک‌فایلی فارسی به سبک ChatGPT: تاریخچه‌ی گفتگو، رندر Markdown، چیدمان
RTL و کارت راهنمای API. کلید خودتان را بدهید — مستقیم به هر اندپوینت سازگار با
OpenAI (از جمله OpenRouter و گیت‌وی محلی) وصل می‌شود و کلید فقط در مرورگر خودتان
ذخیره می‌شود. روی هاست استاتیک بگذارید، از کارت راهنما آدرس API و کلید و مدل را
وارد کنید و گفتگو را شروع کنید؛ پاک‌کردن تاریخچه با یک دکمه انجام می‌شود.
