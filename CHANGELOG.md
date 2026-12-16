# 📋 Changelog — تاریخچه تغییرات

## [Unreleased]

- **Table Desk 1.2.0** (standalone): preview candidate keys, blank and repeated values, and exact overlap before choosing a column. Search localized digits without changing the join. Preserve expanded records when switching languages and reveal long cells, spaces, tabs or line endings in the review. The report schema, CLI and counts-only export are unchanged.

- Build search payloads and aggregate project statistics from staged Git blobs, not untracked files or unstaged edits. Deliver fingerprinted search snapshots on demand, with corruption detection, retry, bounded offline caching and a browser acceptance test.
- **Table Desk 1.1.0** (independent product release): search the full comparison by ID/modified field, filter changes and page through results. Both browser tools and the CLI can export a standalone English/Persian HTML brief containing only aggregate counts. Existing JSON and exit-status contracts remain unchanged.
- Give Table Desk a bilingual, shareable GitHub Pages overview with direct demos, offline download and checksum. Consolidate public issue forms and keep security reports on the private reporting route. This presentation update does not change the shipped 1.0.0 bundle.
- Add **Table Desk 1.0.0**, an independently packaged local-data product: two bilingual browser tools (CSV Inspector and Snapshot Compare) and a Node.js CLI. Includes deterministic JSON reports, offline samples and a separate product ZIP/checksum. The collection now contains 211 projects.
- **میز داده**: بازرس CSV، مقایسه‌گر جدولی و خط فرمان آفلاین با یک موتور مشترک، ورودی فارسی و گزارش قابل دانلود.
- Rebuild the bilingual repository introduction, gallery preview, cover artwork and walkthrough from the catalog. Guard presentation counts and raster provenance in CI; refresh the release chart, count C sources and use distinct calendar months for commit activity.
- Repair setup paths in 59 project guides. Extend CI beyond syntax lint with offline bot suites, a real spreadsheet round trip, compiled C exercises, and additional language builds.
- Stop duplicate-file deletion on stale comparisons and refuse report/undo collisions. Keep admin exports outside the web root and preserve the first record, nulls and text identifiers.
- Fix code search on empty queries and language switches; correct source links and isolate the gallery's offline cache. Clean up PHP 8.5 compile warnings and make the optional image renderer return a useful unavailable status.
- Fix cross-platform Emoji Forge font selection and exercise the upload validator from a clean checkout. Reject incomplete decimal input and division by zero in the C exercises.

اصلاح مسیر نصب، محافظت از فایل‌ها هنگام حذف و بازگشت، کامل شدن گزارش‌های اکسل، رفع خطاهای جست‌وجو و کش، و اجرای تست‌های آفلاین پروژه‌ها در CI.


All notable releases of this repository. Every entry matches a published [GitHub Release](https://github.com/Abolfazlrwm/awesome-scripts/releases) with a downloadable ZIP archive.
تمام نسخه‌های منتشرشده‌ی این مخزن — هر مورد با یک [GitHub Release](https://github.com/Abolfazlrwm/awesome-scripts/releases) دارای فایل ZIP مطابق است.

> Format: `version — date — projects (categories) · highlights`
> قالب: `نسخه — تاریخ — پروژه‌ها (دسته‌ها) · نکات اصلی`

---

## [v1.33.0] — 2026-12-06 — 🛡 Production Hardening — 3 broken projects fixed · 13 dependency alerts closed · gallery XSS fixed

- **Broken projects repaired** — `faoxima-panel-bot` and `kaj-anonymous-bot` shipped without the `lib/` files they `require` (the root `.gitignore`'s unanchored Python `lib/` pattern swallowed them), so both died with a PHP fatal error on the first request. 14 files recovered verbatim from the code-search payload; packaging ignore patterns are now anchored to the repo root. `pirce-currency-bot`'s table installer included `config.php` while the file is `Config.php` — fatal on Linux hosting, invisible on Windows.
- **Security: dependencies** — `faoxima-panel-bot` vendored PhpSpreadsheet 4.1.0 (13 Dependabot alerts: 1 critical SSRF/RCE, 9 high XXE/DoS/SSRF, 3 moderate XSS). Upgraded to 5.12.0 with the PHP platform pinned to the declared 8.2 minimum; `composer audit` is clean, `composer.lock` is committed, and the missing `sodium_compat` dependency is now installed. The admin “export users / orders / payments” XLSX buttons, broken since the `re/rx` refactor dropped their `use` imports, work again.
- **Security: site** — the gallery injected README-sourced catalog fields into `innerHTML` and an `<iframe src>` without escaping; reproduced in headless Edge (payload executed, `javascript:` link live) and fixed with a shared escaping / URL-allowlist / guarded-storage helper. Corrupt or blocked `localStorage` can no longer blank a page; the code-search highlighter no longer corrupts `&lt;`/`&amp;` entities.
- **Security: secret scanning** — the validator only scanned an extension allowlist up to 1 MB, so 139 text files (`wrangler.toml`, systemd units, SQL dumps, extensionless scripts) and the 1.1 MB `php-bot-maker/Haji.php` were never inspected. Every non-binary file is now scanned, with new rules for Telegram API hashes, Google, Slack, Stripe-live and GitHub fine-grained tokens. The full git history was re-scanned: clean.
- **New validator checks** — literal PHP `require`/`include` targets must exist with exact case (Linux semantics on every OS); per-category README counts are enforced; `--project SLUG` validates one folder. Fixed a bug that scanned every project twice.
- **Data pipeline** — code index and stats are built only from files git ships (ignored files can no longer leak into the published search payload), byte-reproducible across OSes, and gained `--check` modes that CI now gates. The search download shrank from 9.15 MB to 7.58 MB (vendored code and 16 phantom files removed).
- **CI** — stats/code-index freshness gates, unit tests on Python 3.11 + 3.13, NUL-safe `git ls-files -z | xargs -0` linting, concurrency and timeouts; the Release workflow now also runs the test suite.
- **UX & accessibility** — the “Live demo only” / “Favorites” toggles rendered as unstyled native buttons (undefined CSS class); now styled chips with `aria-pressed`. Stale literals removed (the hero said 136 bots instead of 149; footers claimed v1.21/v1.23).
- **Tests** — pipeline suite grew from 41 to 89 tests, including Node-executed site tests and real temporary git repositories.
- Carried over from Unreleased: 208-project counters and social SVG corrected; architecture and development guides aligned with the actual Lint workflow; service-worker cache namespace bumped (now `as-v1.33.0`).

دو پروژه که بدون فایل‌های `lib/` خود منتشر شده بودند و یک پروژه با خطای حروف بزرگ/کوچک در include ترمیم شدند؛ ۱۳ هشدار امنیتی وابستگی (از جمله یک مورد بحرانی) با ارتقای PhpSpreadsheet به ۵٫۱۲ بسته شد و خروجی Excel پنل ادمین دوباره کار می‌کند؛ آسیب‌پذیری XSS گالری با تست مرورگر واقعی اثبات و رفع شد؛ اسکن سکرت حالا همه‌ی فایل‌های متنی را پوشش می‌دهد و کل تاریخچه‌ی گیت تمیز است؛ داده‌های سایت بازتولیدپذیر شدند و CI تازه‌بودن‌شان را تضمین می‌کند؛ تعداد تست‌ها از ۴۱ به ۸۹ رسید.

## [v1.32.0] — 2026-12-05 — 🆕 Seven New Projects — bots ×7 · updates ×2

- **parsi-editor-bot** (Python) — image/PDF editor bot on PTB: watermark, resize/crop, 30+ PIL filters, banner maker, PDF convert/merge, SQLite state, optional OpenCV
- **temp-mail-bot** (Python) — disposable-email bot on pyTeleBot: upstream mail API, inline inbox panel, retry-backed HTTP sessions, forced channel lock
- **neon-assistant-selfbot** (Python) — hybrid Telethon (account) + PTB (panel) assistant: AI replies, translation, TTS, QR, news/prices, PV cleanup, neon inline UI; heavy extras are optional imports
- **darkself-bot** (Python) — single-file ~800KB Pyrogram selfbot: anti-delete, g4f AI assistant, yt-dlp downloads, Persian text shaping, system stats
- **siko-crypto-worker** (JavaScript) — serverless Cloudflare Worker crypto bot: live coin prices & portfolio on D1, full Persian deploy guide (by @Siko_TMT)
- **numberland-checker** (Python) — NumberLand.ir account checker: proxy support, rate-limit recovery, live captures (by professorzal — archived as-is with its own LICENSE and authorship notice)
- **faoxima-panel-bot** (PHP) — Mirza-refactored VPN shop bot: Marzban/Marzneshin/x-ui/Hiddify/IBSng/WGDashboard integrations, auto subscription links, web admin panel, ZarinPal payments; ships composer vendor/ (1,142 files)
- **Updates** — emoji-forge-bot → v10.0.0 "Emoji Forge AI": importer guard, TGS validation hardening (final-tr, group-color signature, vertex caps), resilient publishing — the repo's own logo rebrand (`abolfazl_logo_shapes.json`) is preserved. voicecall-userbot: bootstrap/launcher/main/media_features/install refresh
- **Hygiene** — neon-assistant-selfbot shipped two broken empty assignments (`API_ID = `, `ADMIN_ID = `); replaced with documented numeric placeholders before integration — collection stays **208/208 secrets-clean**
- **Rejected on purpose** — a multi-account synchronized spam/raid tool (leader+worker sessions, unthrottled infinite send loop, attack/kill lists) — harassment tooling, out of scope for this collection
- **Counters & assets** — every "201" prose counter, meta description and banner moved to **208** (149 bots · 51 web · 8 desktop · 12 languages); banner.svg/og-banner.svg + PNGs re-rendered; code index now spans 2,430 files / 725,882 lines; sw bumped to as-v1.32.0

هفت پروژه‌ی تازه (پنج پایتونی، یک جاوااسکریپت و یک PHP) و دو به‌روزرسانی (Emoji Forge AI نسخه‌ی ۱۰ و تازه‌سازی یوزربات ویس‌چت). یک ابزار اسپم/ریج چنداکانته هم عمداً رد شد؛ مجموعه ۲۰۸/۲۰۸ بدون سکرت ماند و همه‌ی شمارنده‌ها و بنرها به ۲۰۸ به‌روز شدند.

## [v1.31.0] — 2026-12-05 — 🆕 Nine New Projects — bots ×6 · web ×2 · desktop ×1

- **what-i-own-bot** (Python) — clean from-scratch replica of @WhatIOwnBot: the bot's four request-chat buttons (channel/group × admin/owner) make the user's own client filter their chats; zero database, ships a smoke test
- **gfw-music-bot** (Python) — music search/stream/download on Aiogram 3 via the GFw Music API, SQLite cache, throttling middleware, Docker + systemd deployment and its own test suite
- **siko-userbot** (Python) — modular kurigram userbot framework (MIT): `core.py` + `ext/` plugin system (AI assistant with safety/prompt services, store, panel, secretary, presence, price, forwards, access), all config from a documented env file
- **her-self-builder** (Python) — single-file selfbot builder: in-process pyrogram instances, AES-256-GCM + scrypt session encryption, diamond economy, multi-channel forced join, admin panel
- **stars-game-miniapp** (PHP) — Telegram Stars game WebApp: 5×5 tic-tac-toe, multiplayer Arena & Crash, dice/rock games, referral commission, withdrawal lock, admin panel; PNG game assets included
- **siko-reaction-worker** (JavaScript) — Cloudflare Worker reaction engine: emoji presets & named strategies on channel posts through the Bot API, embedded help page, stateless
- **shomal-vip-landing** (HTML/CSS/JS) — Persian single-file landing for VPN config shops — plans, pricing, discounts, support; RTL, dependency-free, live demo
- **persian-gpt-ui** (HTML/CSS/JS) — Persian ChatGPT-style chat UI — bring-your-own OpenAI-compatible key (stays in the browser), conversation history, Markdown, RTL, live demo
- **nullx-scanner** (Python) — NullX v5 recon & vulnerability-**detection** CLI: ~70 checks, scope-enforced, rate-limited, stdlib-only, HTML/CSV reports; authorized targets only
- **Hygiene** — one upload shipped a real bot token, `API_ID`/`API_HASH` and owner ID hardcoded as env fallbacks; all four were replaced with empty placeholders and documented before integration — the scanner stays **201/201 secrets-clean**
- **Counters & assets** — every "192" prose counter, meta description and banner moved to **201** (142 bots · 51 web · 8 desktop); both banner PNGs re-rendered; `data/stats-history.js` now spans all 32 release points (v1.0.0 → v1.30.0) plus the current state; sitemap grew to 53 URLs (two new live demos)
- One upload was **rejected** on purpose: an SMS-bomber that spams Telegram login codes at arbitrary phone numbers — harassment tooling, out of scope for this collection

نُه پروژه‌ی تازه: شش ربات (بازسازی WhatIOwnBot، موزیک GFw، فریم‌ورک سلف‌باز Siko، سازنده‌ی سلف، مینی‌اپ بازی استارز، ورکر ری‌اکشن)، دو ابزار وب (لندینگ شمال وی‌آی‌پی و رابط جی‌پی‌تی فارسی با کلید خود کاربر) و یک ابزار دسکتاپ (NullX فقط-تشخیصی). اعتبارنامه‌ی هاردکد یک آپلود پیش از افزودن پاک شد و مجموعه ۲۰۱/۲۰۱ تمیز ماند؛ همه‌ی شمارنده‌ها و بنرها به ۲۰۱ به‌روز شدند و یک آپلود مزاحمت‌افزار هم عمداً رد شد.

## [v1.30.0] — 2026-12-01 — 🛠 Engineering Quality — pipeline test suite, release checksums, a11y & docs

- **Pipeline test suite (41 tests)** — `tools/tests/`: catalog parser units, README ↔ catalog ↔ filesystem integration, secrets-hygiene rules, sitemap generation; offline, deterministic, and wired into CI as a new **Pipeline unit tests** job
- **Real bug caught by the suite** — the committed `sitemap.xml` was stale (`bots/proxy-join-toolkit` missing); `generate_sitemap.py` gained a `--check` mode (lastmod-insensitive) and the **Validate**/**Release** workflows now gate it
- **Release integrity** — releases now ship a `SHA256SUMS.txt` checksum file next to the ZIPs
- **CI hardening** — the Lint workflow received least-privilege `permissions:`; Dependabot now also covers `pip` (`requirements-dev.txt`)
- **Site accessibility** — `:focus-visible` ring, skip links and `prefers-reduced-motion` support on all four pages; duplicate `id="codeSearchLink"`/`id="statsLink"` fixed (the language toggle was rewriting whole anchors at runtime and destroying the icons)
- **Mobile overflow fixed** — `header-actions` gained `flex-wrap` on every page; `compare.html` overflowed a 375 px viewport by 62 px → measured **0 px overflow on all pages** after the fix
- **Stale hardcoded counts eliminated** — compare EN said "138", FA still said "۱۰۹", the 404 page said "109" and the release chip fallback said "v1.23"; UI strings are now derived from the catalog at runtime (`faNum()` helper for Persian digits), meta descriptions corrected to 192
- **PWA** — service worker `VERSION` bumped to `as-v1.30.0` (was pinned at v1.22.0) and the precache shell now covers `search.html` + `stats.html`
- **Documentation** — `docs/ARCHITECTURE.md` (Mermaid pipeline diagram, payload table, CI gates), `docs/DEVELOPMENT.md` (add-a-project recipe, site/a11y contract, regeneration matrix, release checklist), README Testing + Roadmap sections (EN + FA), CONTRIBUTING refresh (stale "74+" counter replaced, sitemap/pytest steps, docs pointers)
- **Secrets-fixture hygiene** — test fixtures are split at the source so the repo-level scanner stays green with zero rule weakening and zero path exclusions

کیفیت مهندسی: suite تست ۴۱تایی برای pipeline، گیت تازگی sitemap، چک‌سام SHA256 در ریلیزها، سخت‌سازی CI، دسترس‌پذیری (skip link، focus ring، reduced-motion) در چهار صفحه، رفع سرریز ۶۲ پیکسلی موبایل در compare و حذف کامل شمارنده‌های کهنه؛ مستندات معماری و توسعه و بخش‌های Testing/Roadmap هم اضافه شدند.

## [v1.29.0] — 2026-11-25 — 🛠 Professional Polish — vector banners & metadata refresh

- **New vector banner** (`assets/banner.svg`) now heads the root README — crisp on any screen, and the numbers finally match the catalog: the terminal reads `validate: 192/192 projects green` (was 49/49) and the language chips show `+8 more` (was +5)
- **`banner.png` and `og-banner.png` re-rendered** from the same design, so every page and card that embeds them (site header/og images, stats, search, compare) shows correct counters too; `og-banner.svg` is added as the editable source of the social preview
- **Repo metadata refresh** — description now advertises 192 projects (was 109) and topics gained `telethon`, `aiogram`, `userbot`, `lua` for search discoverability
- **Changelog consistency** — the v1.28.0 entry was completed to the house format (date, `138 → 192` range, English summary mirroring the Persian bullets)

بنر برداری جدید با شمارنده‌های به‌روز (۱۹۲/۱۹۲ و ۱۲ زبان) سرِ README نشست؛ نسخه‌های PNG و بنر social preview از همان طرح بازتولید شدند تا همه‌جا اعداد درست باشند؛ توضیحات ریپو به ۱۹۲ پروژه به‌روز شد و تاپیک‌های telethon/aiogram/userbot/lua برای جست‌وجو اضافه شدند؛ ورودی v1.28.0 نیز به قالب استاندارد CHANGELOG کامل شد.

## [v1.28.0] — 2026-11-23 — 📦 54 new projects from the fifth upload batch — 138 → 192

- **۵۴ پروژه‌ی جدید از دسته‌ی پنجم آپلودها**: ۴۹ بات تلگرام و ۵ ابزار وب — از سلف‌های پلاگین‌محور (SelfSaz با ۸۷ پلاگین، Source-Arz با ۱۸۶ پلاگین)، تبچی MadelineProto و بازی مافیا تا یوزربات Lua با موتور tdlua، APIهای عمومی و دایرکتوری وب‌سرویس
- **زبان جدید Lua** به مجموعه اضافه شد (اکنون ۱۲ زبان) و ابزارهای آماری/جستجو برای آن به‌روزرسانی شدند
- **بهداشت سکرت‌ها**: ۲۵ توکن بات، ۶ api_hash، ۸ api_id، ۸ رمز دیتابیس و کلیدهای سرویس در سورس‌های اصلی placeholder شدند
- **پاک‌سازی حرفه‌ای**: باینری ۵۲ مگابایتی tdlua و دیتاهای اجرایی (db/pyc/room-data) حذف، بنر ۴.۷ مگابایتی فشرده، vendor با composer بازسازی می‌شود
- همه‌ی پروژه‌ها attribution و بخش «🔒 ذکر منبع» دارند؛ ۵ آیتم هم‌خانواده‌ی پروژه‌های موجود اضافه نشد و افزونه‌ی تجاری Dokan Pro به‌دلیل کپی‌رایت منتشر نشد

Fifty-four new projects from the fifth upload batch — 49 Telegram bots and 5 web tools — brought the catalog from 138 to 192; **Lua** joins the language list (now 12). Secrets hygiene: 25 bot tokens, 6 api_hash values, 8 api_id values, 8 database passwords and service keys were replaced with documented placeholders — revoke the originals. Cleanup: the 52 MB tdlua binary, runtime data (db/pyc/room-data) and a 4.7 MB banner were dropped; composer vendor directories are rebuilt on install. Every project README carries attribution and a 🔒 "ذکر منبع" section; 5 near-duplicate items and the commercial Dokan Pro plugin were refused on purpose.

## [v1.27.0] — 2026-11-23 — 📦 21 new projects from the second upload batch — 117 → 138

- **17 new Telegram bots**: Telethon tabchi CLI, time-based auto-lock, group broadcast, DIO/krals/reload/plus/Jackmor selfbot panels (all documented as userbots, run at your own risk), story downloader, two scheduled post-copiers, staking-deposit tracker, group duel game, getID3 audio tools, an anonymous-chat platform with a web installer, the per-character-priced Kaj anonymous chat (original author: AbolfazlKaj) and a coin-bet game (in-game currency only).
- **3 new web tools** — temp-mail.io API wrapper, a Persian VPN-service landing and a Persian RTL login-form template with full Vazirmatn sources (the latter two ship live GitHub Pages demos).
- **1 new desktop project** — two classic C exercises (substring check, 50-digit big-number math); "C" joins the language list (now 10) and the validator now recognizes `.c` files as runnable code.
- **Mandatory attribution is now repo policy** — a 🔒 "ذکر منبع" section was added to all 138 project READMEs, the root README states the policy in both languages, and every source file of this batch carries a header comment with the @Abolfazl_rwm credit; redistribution without attribution is not permitted.
- **10 leaked secrets sanitized before commit** — 4 Telegram bot tokens, 5 API credentials (api_id/api_hash pairs, a Zarinpal merchant key, a truncated token prefix) and one embedded api_hash — placeholders now document where to put your own. Revoke the originals.
- **CI lint fixes within the release** — two shipped-broken sources (empty `groupid =` / `api_id =` assignments in the duel game and self-reload bot) now parse cleanly, regex patterns in the tabchi/post-copier family were made raw strings and invalid escape sequences (`\d`, `\.`, `\/`) were fixed warning-free.
- **5 zips in the batch are password-protected** (FilmHub, Notcoin, Tabchi[source kade] and two Sourcekade archives) and were not processed — send the passwords and they will be classified the same way.

بیست‌ویک پروژه‌ی جدید اضافه شد (۱۷ بات، ۳ ابزار وب، ۱ پروژه‌ی C)؛ سیاست «ذکر منبع اجباری» به همه‌ی READMEها و سورس‌های این دسته اعمال شد؛ ده سکرت نشت‌شده قبل از کامیت پاک شدند (اصلی‌ها را revoke کنید) و پنج زیپِ قفل‌شده بدون پسورد پردازش نشدند.

## [v1.26.0] — 2026-11-23 — 📦 8 new projects from the upload batch — 109 → 117

- **Seven new Telegram bots (PHP)** from the uploaded sources, each with a bilingual setup README: `proxy-scraper-bot` (10 fresh MTProto proxies per /start), `anonymous-message-bot` (personal /link, sender identity never shown), `self-cli-php-bot` (MadelineProto self-bot panel — userbot risk documented), `tabchi-forwarder-bot` (auto-forwarder between your own channels), `esrrar-chat-bot` (anonymous two-way chat + Telethon/Flask session runner), `php-uploader-bot` (URL → Telegram with MySQL, tutorial docx included) and `channel-tools-bot` (membership gate, member log, pin/edit/delete controls).
- **One new web tool** — `js-practice-playground`: the uploaded beginner `Game.js` exercises (star pyramid/triangle, number guess) packaged as a runnable, dependency-free page with a live GitHub Pages demo; the original file ships untouched.
- **2 uploads were refused on purpose**: `script2-php.php` is an explicit SMS bomber (OTP harassment) and `Sender.py` is a Rubika bulk-forwarder to random chats across multiple sessions — both are spam/abuse tools and do not belong in this collection.
- **Secrets hygiene** — a live OpenWeatherMap key in the self-bot source and a truncated bot-token prefix in the esrrar source were replaced with documented placeholders before commit (the leaked Rubika token lives only in the upload folder — revoke it).
- Counters updated everywhere: README headline/badge/tables, hero, search placeholder, OG/Twitter descriptions, catalog fallback — 70 bots · 41 web tools · 117 total.
- **CI fix within the release** — two decorative placeholder lines shipped as invalid PHP (`array(,,)` in the uploader config and an unquoted `[ *[ADMIN]* ]` bracket in channel-tools) are now parse-clean, so `php -l` passes on every PHP file in the repository.

هشت پروژه‌ی جدید از فایل‌های آپلودی اضافه شد (۷ بات PHP + ۱ ابزار وب با دموی زنده)؛ دو فایل به‌دلیل اسپم/آزار (SMS Bomber و ارسال‌کننده‌ی انبوه روبیکا) عمداً رد شدند؛ کلید و پیش‌توکن نشت‌شده قبل از کامیت با جای‌نگهدار پاک شدند؛ همه‌ی شمارنده‌ها به ۱۱۷ به‌روزرسانی شدند.

## [v1.25.0] — 2026-11-23 — 📊 Stats & Growth — the whole history, measured from git

- **New page: `stats.html`** — one data point per release tag (26 points, v1.0.0 → main), streamed out of `git archive` by the new `tools/generate_stats_history.py`: **38 projects / 53,296 lines at v1.0.0 → 109 / 185,535 today**. Growth chart with Projects / Lines-of-code tabs, a language-share donut (Python 94k · PHP 51k · HTML 30k · JS 7.6k), the top-15 biggest projects and an 18-month commit pulse (33 → 5 → 1 → **251** — the November sprint is visible).
- **Zero chart libraries** — every chart is hand-rolled SVG/CSS in the family design: bilingual (EN/فا), dark/light, offline via the service worker; sitemap grows to 43 URLs.
- **Fix** — the matrix header's 🔍 Code link pointed at GitHub since v1.24.0 (a patch-anchor mistake); now it opens `search.html`, and all three headers gained the 📊 Stats link.

صفحه‌ی آمار اضافه شد: یک نقطه به‌ازای هر ریلیز از تاریخچه‌ی گیت (۳۸ پروژه/۵۳ هزار خط در ابتدا → ۱۰۹/۱۸۵ هزار خط امروز)، دونات زبان‌ها، ۱۵ پروژه‌ی بزرگ‌تر و ضربان کامیت‌ها — بدون هیچ کتابخانه‌ی نمودار؛ لینک 🔍 هدر ماتریس که از v1.24 به‌اشتباه به گیت‌هاب می‌رفت هم اصلاح شد.

## [v1.24.0] — 2026-11-23 — 🧼 Polish pass — rich embeds, smart 404, fresh release chip

- **Rich link embeds** — the project matrix and code search now ship full Open Graph / Twitter card meta (1200×630 `og-banner.png`), so links shared in Telegram, Discord or X expand into proper preview cards. The landing head was de-duplicated: one `og:image`, one `twitter:image`, one favicon, and the stale "103" counts in the title, descriptions, hero and search placeholder are now 109.
- **Smart 404** — a custom `404.html` in the family design: project-style URLs (`/bots/anything/`) redirect straight to that project's gallery modal via `#p=slug`; everything else gets a bilingual 404 card with quick links and an auto-redirect home. `noindex` for crawlers.
- **Self-updating release chip** — the 🚀 header chip now fetches the latest tag from the GitHub API at boot and re-labels itself, so it can never go stale after a release again (static text stays as the offline fallback).

پولیش نهایی: پیش‌نمایش غنی لینک‌ها در تلگرام/دیسکورد برای ماتریس و جست‌وجو، صفحه‌ی 404 هوشمند هم‌خانواده با ریدایرکت مستقیم به پروژه، و چیپ 🚀 که خودش از API گیت‌هاب نسخه‌ی جدید را می‌گیرد؛ هد لندینگ هم از تکرارها و متن‌های کهنه‌ی «103» پاک شد.

## [v1.23.0] — 2026-11-20 — 🔍 Code Search — grep every line of all 109 projects

- **Global code search (`search.html`)** — a prebuilt, gzip-compressed index of **474 source files / 158,427 lines / 29,981 tokens** (~2.6 MB total, decompressed in-browser via DecompressionStream and cached offline by the service worker). Prefix or exact-word matching over identifiers, strings and comments — Persian and English alike — with project filtering, per-file hit grouping and direct GitHub links to the exact line.
- **`tools/generate_code_index.py`** — rebuilds the index (stopword capping, 300-posting cap per token); output lands in `data/code-index.json.gz` + `data/code-texts.json.gz`.
- Gallery and matrix headers now link to the code search; sitemap grows to 42 URLs; the matrix footer now carries the project signature (Telegram: @Abolfazl_rwm).
- Audit note: a repo-wide scan found **zero** third-party ad/promo content and **zero** other-author signatures to remove — the only t.me links are functional BotFather/userinfobot setup docs and the project signature itself.

جست‌وجوی سراسری کدها اضافه شد: ایندکس فشرده‌ی ۴۷۴ فایل و ~۱۵۸ هزار خط، جست‌وجوی پیشوندی/دقیق روی شناسه‌ها و کامنت‌ها (فارسی و انگلیسی)، فیلتر پروژه و لینک مستقیم به خط دقیق؛ اسکن کامل مخزن نشان داد هیچ تبلیغ یا امضای شخص ثالثی برای حذف وجود ندارد.

## [v1.22.0] — 2026-11-20 — 📲 PWA + shareable views — install it, share any filter, go offline

- **Progressive Web App** — `sw.js` precaches the app shell (pages, catalog, stats, icons), serves stale-while-revalidate for same-origin GETs and network-first navigations: the gallery and the matrix now **work offline** and are **installable** on desktop and mobile. `manifest.json` refreshed (109 projects, 192px icon, app shortcuts: **Project Matrix** and **Random project**).
- **Shareable URL state** — search, category, language, demo/favorite filters and UI language mirror into the URL (`?q=tetris&demo=1&fa=1`); any view can be bookmarked or shared and boots exactly as saved.
- **🎲 Random project** — header button (plus `#random` deep link and PWA shortcut) opens a random **live-demo** project in the modal.
- **🚀 Release chip + ⬇️ ZIP** — header links to the latest release and a stable one-click download (`releases/latest/download/awesome-scripts.zip`); the release workflow now publishes the alias ZIP alongside the versioned one.

سایت حالا PWA است (نصب + کارکرد آفلاین)، هر فیلتری URL اشتراکی دارد، دکمه‌ی 🎲 پروژه‌ی تصادفی و ⬇️ دانلود ZIP ثابت اضافه شد؛ workflow ریلیز ZIP نام‌دار و alias را هم‌زمان منتشر می‌کند.

## [v1.21.0] — 2026-11-20 — ⚖️ Project Matrix + walkthrough video (159,716 lines of code, measured)

- **⚖️ Project Matrix (`compare.html`)** — a new stats-driven companion page to the gallery: every project with real file counts, lines of code (159,716 across the repo) and size; advanced filters (category, language, has-demo, has-preview, LOC range), sortable columns and **side-by-side comparison of up to 4 projects** with preview thumbnails. Bilingual (EN/FA) with dark/light themes.
- **`tools/generate_stats.py`** — collects per-project file/LOC/size metrics into `data/stats.json` + `stats.js` (marked `linguist-generated`).
- **🎬 Walkthrough video** — a scripted 40-second screencast of the gallery (search → live preview → matrix → compare) embedded in the README as a 4.5 MB GIF; the full-quality MP4 ships with the release assets.
- Gallery header now links to the matrix; sitemap carries 41 URLs.

صفحه‌ی «ماتریس پروژه‌ها» با آمار واقعی هر پروژه (فایل/خط کد/حجم)، فیلتر پیشرفته و مقایسه‌ی ۴تایی اضافه شد؛ ویدیوی چهل‌ثانیه‌ای معرفی سایت در README است و MP4 با کیفیت کامل در Assets ریلیز.

## [v1.20.0] — 2026-11-19 — 💼 Professional polish — product + code, one click apart

- **Detail modal** — every project card now opens a modal with the live preview embed and five actions: **▶ Live demo**, **💻 Code**, **📖 README**, **📋 Copy git clone** (clipboard with feedback) and **🔗 Share** — an employer can run the product and read the source in the same minute.
- **Featured products grid** — six flagship web tools with real clickable screenshots at the top of the README: thumbnail ▶ runs the live product, 💻 opens the code.
- **Engineering practices table** — what each CI gate actually enforces (validate 109/109, catalog drift, link 200s, CodeQL, releases, Dependabot), in plain language.
- **Repo hygiene** — `.gitattributes` marks generated files (`catalog.json/js`, sitemap) as `linguist-generated` and normalizes line endings; first-interaction **Greetings** workflow welcomes new issues/PRs.

مودال هر پروژه حالا پروداکت زنده + کد + کپی git clone را یک‌جا می‌دهد؛ README شش محصول شاخص با اسکرین‌شات واقعی و جدول gateهای مهندسی دارد؛ `.gitattributes` و اکشن خوش‌آمدگویی اضافه شد.

## [v1.19.0] — 2026-11-19 — 🗂 Repository reorganized + gallery front & center (63 bots · 40 web · 6 desktop)

- **Structure** — the mixed `src/` bucket is gone: projects now live in **`bots/` (63)**, **`web/` (40)** and **`desktop/` (6)**. The whole toolchain followed: catalog generator, validator, scaffolder, release packaging, sitemap and every README row (218 folder links + 76 demo links rewritten).
- **Sitemap rebuilt** — new `tools/generate_sitemap.py` emits all **110 URLs** (root + every project page) from the catalog, plus `.nojekyll` for faster Pages builds.
- **Gallery visibility** — the interactive site now sits at the top of the README (hero + screenshot), is set as the **repository homepage link**, and the repo description points to it. Demo coverage: 38/40 web tools (the 2 without — a PHP web app and an API library — genuinely have no browser UI).
- Filter chips (`▶ Live demo only`, `⭐ Favorites`) are now bilingual and follow the language toggle.

`src/` قاطی حذف شد و پروژه‌ها به سه پوشه‌ی `bots/`، `web/` و `desktop/` رفتند؛ تمام ابزارها و لینک‌ها به‌روز شدند؛ سایت تعاملی حالا اول README، لینک homepage مخزن و همراه اسکرین‌شات است.

## [v1.18.0] — 2026-11-19 — 🔬 Pro tools + landing v7 favorites & live preview (63 bots · 40 web · 6 desktop)

- **3 new pro-grade tools** (`106 → 109`): `text-diff-web` (LCS line diff with word-level highlights and a similarity score), `image-compressor-web` (quality/resize with before-after compare — 100% client-side, verified 1.97 MB → 185 KB) and `cron-explainer-web` (plain-Persian explanation + the next five fire times; its weekday parser bug was caught and fixed in QA — `*` no longer collapses to Sunday-only, verified against Python's datetime).
- **Landing v7** — ⭐ **favorites**: star any of the 106 cards, persisted in localStorage, with a `⭐ علاقه‌مندی‌ها` filter chip; and **▶ live preview inside the modal** — demo projects embed their real running page in an iframe (tetris actually plays inside the modal), with image-restore and teardown on close.
- **Governance** — `SECURITY.md` policy (72 h response, private reporting) plus a weekly **CodeQL** security scan for JS & Python with a new badge.

سه ابزار حرفه‌ای (مقایسه‌گر متن، فشرده‌ساز تصویر، توضیح‌گر cron) اضافه شدند؛ لندینگ حالا ستاره‌ی علاقه‌مندی با ذخیره‌سازی و پیش‌نمایش زنده‌ی واقعی داخل مودال دارد؛ سیاست امنیتی و اسکن هفتگی CodeQL هم فعال شد.

## [v1.17.0] — 2026-11-18 — 🧰 Everyday tools + landing v6 (63 bots · 37 web · 6 desktop)

- **3 new everyday tools** (`103 → 106`): `markdown-editor-web` (live split preview with a safe escape-first parser, toolbar, autosave and .md export), `json-formatter-web` (pretty/minify, line-and-column precise errors, collapsible tree viewer) and `unit-converter-web` (length, mass, temperature, data and speed with exact SI factors) — each function-tested in a real browser and shipped with preview + live demo.
- **Landing v6** — curated **collection shelves** (🎮 Games / 🤖 AI / 🛒 Shop / 🎨 Creative / 🧰 Utils) with horizontal scrolling; every project card now opens via **shareable deep link** (`#p=slug`) with a one-click **Share** button in the modal; new **▶ demo-only** filter chip.
- **PWA + branding** — `manifest.json` with standalone display, SVG favicon and a 512 px app icon; the site is now installable from the browser menu.
- **SEO + social** — `sitemap.xml` and `robots.txt` generated from the catalog, plus a custom 1200×630 **OG banner** (`assets/og-banner.png`) wired into Twitter/OG meta for rich link cards.
- **CI** — new weekly **Link Check** workflow (`tools/check_links.py`): probes all demo URLs concurrently and posts a health table to the job summary.

سه ابزار کاربردی روزمره اضافه شدند؛ لندینگ قفسه‌ی مجموعه‌های منتخب، لینک اشتراک‌گذاری (#p=slug) و فیلتر «فقط دمودار» گرفت؛ سایت حالا نصب‌شدنی است (PWA)، برای موتورهای جستجو نقشه‌ی سایت و بنر شبکه‌های اجتماعی دارد و هر هفته CI همه‌ی لینک‌های دمو را بررس می‌کند.

## [v1.16.0] — 2026-11-18 — 🕹 Arcade pack (63 bots · 34 web · 6 desktop)

- **3 new arcade classics** (`100 → 103`): `2048-web` (real sliding-tile animation with line-compression merges, undo and swipe), `minesweeper-web` (three difficulties, always-safe first click, long-press flags, per-difficulty best times) and `breakout-web` (angle-based paddle physics, three level layouts, 2-HP bricks, particle bursts) — each QA'd interactively and shipped with preview + live demo.
- **Landing page v5** — every card now has a **cover thumbnail** (88 real previews, gradient+emoji fallback for the rest) and clicking a card opens a **glass detail modal** with cover, chips, bilingual description and demo/folder/README actions.
- **Catalog v2** — `generate_catalog.py` now emits a `preview` field per project (file-aware, deterministic).
- **Repo professionalization** — deep audit (100/103 READMEs signed, zero ad residue, zero JS syntax errors, all 29 live demo links HTTP 200), added `.github/FUNDING.yml` and a feature-request issue template, and refreshed the GitHub repo description + topics.

سه کلاسیک آرکید جدید (۲۰۴۸، مین‌یاب و آجرشکن) با QA تعاملی اضافه شدند؛ همه‌ی کارت‌های لندینگ کاور تصویری گرفتند و با کلیک، مودال جزئیات شیشه‌ای باز می‌شود؛ کاتالوگ فیلد preview گرفت و فایل‌های حرفه‌ای مخزن (FUNDING، قالب ایده، توضیحات و topics) به‌روز شدند.

## [v1.15.0] — 2026-11-17 — 💯 100 projects (63 bots · 31 web · 6 desktop)

- **The Century milestone** — the repo now ships exactly **100 complete, ready-to-run projects**.
- **5 new showpiece web tools** (`95 → 100`): `tetris-web` (full Tetris with 7-bag, hold, ghost piece and touch controls), `game-of-life-web` (Conway simulation with famous pattern stamps, live painting and fading trails), `pixel-art-studio` (pixel editor with flood fill, mirror symmetry and crisp PNG export), `matrix-rain-web` (the digital rain with a message-reveal mode and Persian glyphs) and `noise-art-web` (Perlin-noise generative art with flow-field particles) — each with preview + live demo.
- **Landing page v4** — `Ctrl+K` bilingual command palette with keyboard navigation, 3D pointer tilt on cards, rotating hero phrases, 🎲 confetti burst on the lucky button and a back-to-top button.

صد پروژه‌ی کامل! پنج ابزار وب نمایشی جدید (تتریس، بازی زندگی، استودیو پیکسل‌آرت، بارش ماتریکس و هنر نویز) با پیش‌نمایش و دموی زنده اضافه شدند و لندینگ‌پیج با پالت فرمان `Ctrl+K` دو‌زبانه، تیلت سه‌بعدی کارت‌ها، عبارت‌های چرخان قهرمان و کانفتی دکمه‌ی شانسی خفن‌تر شد.

## [v1.14.0] — 2026-11-17 — 95 projects (63 bots · 26 web · 6 desktop)

- **3 new showpiece web tools** (`92 → 95`): `snake-game-web` (neon snake with touch-swipe and keyboard controls, accelerating loop, persistent personal best), `fractal-explorer` (Mandelbrot & Julia deep-zoom explorer with smooth escape-time coloring, 5 palettes and PNG export) and `synthwave-keys` (two-octave WebAudio synthesizer with a live oscilloscope and an event recorder) — each with a screenshot preview and live demo.
- **Landing page v3** — animated aurora background, count-up hero counter, pointer-tracking card spotlight, a 🎲 random-project button and a scroll progress bar.

سه ابزار وب نمایشی جدید (مار نئونی، کاوشگر فرکتال و کیبورد سینتی‌سایزر) با پیش‌نمایش و دموی زنده اضافه شد و شمارنده‌ها از ۹۲ به ۹۵ رسید؛ لندینگ‌پیج با پس‌زمینه‌ی شفق متحرک، شمارنده‌ی عددی، نورافکن کارت‌ها و دکمه‌ی «پروژه‌ی شانسی» خفن‌تر شد.

## [v1.13.0] — 2026-11-17 — 92 projects (63 bots · 23 web · 6 desktop)

- **3 new interactive web tools** (`89 → 92`): `password-forge` (crypto-API password/passphrase generator with entropy scoring and crack-time estimates), `pomodoro-focus` (Web Worker timer with SVG dial and daily stats) and `regex-playground` (live tester with match highlighting and capture-group table) — each with a screenshot preview and live demo.
- **Landing page v2** — restyled with the repository design system (Vazirmatn + Outfit webfonts, glassmorphism, gradient orbs) and refreshed all static counters (74 → 92).
- **Security hardening** — TLS certificate verification in `iran-market-rate-bot`, expression-size guard in `calculator`, opt-in CORS in `caller-lookup-app`, 30s HTTP timeouts in `post-manager-bot` and `url-shortener-php-bot`.
- **Changelog backfill** — releases v1.9.0 … v1.12.0 documented below.

سه ابزار وب جدید (تولید پسورد، تایمر پومودورو، زمین بازی Regex) با پیش‌نمایش و دموی زنده اضافه شد و شمارنده‌ها از ۸۹ به ۹۲ رسید؛ لندینگ‌پیج با سیستم طراحی جدید بازطراحی شد، چند اصلاح امنیتی اعمال و ورودی‌های نسخه‌های قبلی تکمیل شد.

## [v1.12.0] — 2026-11-16 — 89 projects (63 bots · 20 web · 6 desktop)

- **UI/UX overhaul of the 4 flagship web tools** — Vazirmatn + Outfit typography, glassmorphism design system with per-tool accent palettes, dark & light themes.
- `typing-speed-race`: keypress audio, mistake heatmap, PB confetti, animated counters.
- `sudoku-game-web`: undo, auto-notes, digit counters, per-difficulty records, win confetti.
- `ascii-art-generator-web`: color FX modes, banner PNG export, procedural samples, clipboard paste.
- `canvas-paint-studio`: rainbow & glow brushes, 4-way symmetry, redo, keyboard shortcuts.

بازطراحی کامل ظاهر چهار ابزار وب شاخص با فونت وزیرمتن/Outfit و پنل‌های شیشه‌ای، همراه با قابلیت‌های جدید برای هر ابزار.

## [v1.11.0] — 2026-11-16 — 89 projects (63 bots · 20 web · 6 desktop)

- **8 new projects** (`81 → 89`): `typing-speed-race`, `sudoku-game-web`, `ascii-art-generator-web`, `canvas-paint-studio`, `dupe-file-finder`, `auction-house-bot`, `fortune-teller-bot` and `prayer-times-bot` — including four interactive web tools with screenshot previews.
- Catalog tooling hardened: stray artifacts ignored.

۸ پروژه‌ی جدید شامل چهار ابزار وب تعاملی (تایپ‌تست، سودوکو، استودیو ASCII و بوم نقاشی)، ابزار یافتن فایل‌های تکراری و سه ربات ثبت شد.

## [v1.10.0] — 2026-11-16 — 81 projects (60 bots · 16 web · 5 desktop)

- **7 new projects** (`74 → 81`): `drum-machine-web` (16-step WebAudio sequencer), `color-palette-studio` (harmony palettes with WCAG lab), `wordle-fa-bot` (Persian word game), `flashcard-srs-bot` (SM-2 spaced repetition), `expense-splitter-bot`, `dice-duel-bot` and `bulk-renamer-cli`.

۷ پروژه‌ی جدید شامل درام‌ماشین وب، استودیو پالت رنگ، وردل فارسی، بات‌های مطالعه/خرج گروهی/نردبان تاس و ابزار تغییر نام گروهی اضافه شد.

## [v1.9.0] — 2026-11-16 — 74 projects (56 bots · 14 web · 4 desktop)

- **Docs & tooling release** — added CHANGELOG, expanded the contributing guide, fixed language-count drift, added the project scaffolder (`tools/new_project.py`) and enforced README/catalog consistency in the validator, plus OG/Twitter meta tags for the site.

نسخه‌ی مستندات و ابزارها: چنج‌لاگ، راهنمای مشارکت توسعه‌یافته، اسکریپت ساخت پروژه‌ی جدید و کنترل سازگاری README/کاتالوگ در اعتبارسنج.

## [v1.8.0] — 2026-11-14 — 74 projects (56 bots · 14 web · 4 desktop)

- **Audit & branding cleanup** — full repo review: syntax-checked 162 Python + all JS files, fixed the only gap (`caller-lookup-app` missing `requirements.txt`, documented as stdlib-only).
- بازبینی کامل مخزن: سینتکس ۱۶۲ فایل پایتون و همه فایل‌های JS بررسی شد؛ تنها کمبود (`requirements.txt` در `caller-lookup-app`) رفع شد.

## [v1.7.0] — 2026-11-12 — 74 projects (56 bots · 14 web · 4 desktop)

- **4 new projects** (`70 → 74`): `ai-chat-webapp-php`, `likes-challenges-php-bot`, `pyrogram-selfbot-manager`, `giftix-premium-shop-bot` and more.
- ۴ پروژه‌ی جدید ثبت شد و شمارنده‌ها از ۷۰ به ۷۴ رسید.

## [v1.6.0] — 2026-11-12 — 70 projects (53 bots · 13 web · 4 desktop)

- **Repo-wide branding pass** — every project carries `Telegram: @Abolfazl_rwm` contact lines in code headers and READMEs; third-party credits replaced.
- برندسازی سراسری: همه پروژه‌ها خط تماس `Telegram: @Abolfazl_rwm` را در هدر کد و README دارند.

## [v1.5.0] — 2026-11-12 — 70 projects (53 bots · 13 web · 4 desktop)

- **14 new projects** (`56 → 70`): including `ton-nft-marketplace` (TON Connect NFT UI), `telegram-selfbot-panel`, economy & shop bots.
- ۱۴ پروژه‌ی جدید از جمله مارکت‌پلیس NFT روی TON و پنل سلف‌بات اضافه شد.

## [v1.4.0] — 2026-11-11 — 56 projects (43 bots · 9 web · 4 desktop)

- **7 new projects** (`49 → 56`): including `channel-likes-bot` (live like button for channel posts).
- ۷ پروژه‌ی جدید از جمله ربات لایک زنده‌ی پست کانال.

## [v1.3.0] — 2026-11-11 — 49 projects

- **Preview cards** for bot pages and window previews for desktop tools in README tables.
- کارت پیش‌نمایش برای ربات‌ها و پیش‌نمایش پنجره برای ابزارهای دسکتاپ در جداول README.

## [v1.2.0] — 2026-11-11 — 49 projects

- **Persian-aware search** in the interactive catalog (folds ی/ک, ZWNJ, diacritics, Persian digits); dynamic page title.
- جستجوی فارسی‌آگاه در کاتالوگ (ادغام ی/ک، نیم‌فاصله، اعراب و ارقام فارسی) و عنوان داینامیک صفحه.

## [v1.1.0] — 2026-11-11 — 46 projects (35 bots · 8 web · 3 desktop)

- **Live catalog promoted** in README; repo tooling hardened (`--check` tolerates timestamp drift); 11 new projects.
- کاتالوگ زنده در README جای گرفت، ابزارهای مخزن مقاوم‌تر شدند و ۱۱ پروژه‌ی جدید اضافه شد.

## [v1.0.0] — 2026-11-09

- **First release** — the collection goes public with the interactive catalog site and CI pipeline.
- اولین انتشار رسمی مجموعه به همراه کاتالوگ تعاملی و خط CI.

---

## 🔮 Versioning — نسخه‌بندی

[SemVer](https://semver.org/)-style: **MAJOR** reserved for breaking catalog format changes, **MINOR** for new projects or features, **PATCH** for fixes. Tags trigger the Release workflow which publishes a full ZIP automatically.
به سبک SemVer: تغییر ناسازگار در قالب کاتالوگ → Major، پروژه یا قابلیت جدید → Minor، رفع اشکال → Patch. هر تگ به‌طور خودکار ریلیز با ZIP کامل می‌سازد.
