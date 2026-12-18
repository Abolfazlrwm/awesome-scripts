# Code scanning triage

CodeQL analyses the whole collection on every push. The catalog keeps each project as its author
published it, so findings inside a catalog project are recorded here with the change an operator
should make before deploying that project. In the Security tab they are dismissed as
*won't fix* with a link to this page, so the open queue shows only new findings. Findings in this
repository's own tooling (`tools/`, the gallery pages) are fixed in place instead.

Last reviewed: 2026-12-18 (58 findings in 20 projects).

| Project | Finding | Severity | Count | Where | What to change before deploying |
| --- | --- | --- | ---: | --- | --- |
| `bots/darkself-bot` | `py/bad-tag-filter` | high | 1 | `bot.py:6166` | Use an HTML parser (or `html.escape` on output) instead of filtering tags with a regular expression. |
| `bots/darkself-bot` | `py/incomplete-url-substring-sanitization` | high | 1 | `bot.py:6410` | Compare `urlparse(url).hostname` with the expected host exactly instead of a substring test. |
| `bots/emoji-forge-bot` | `py/overly-large-range` | medium | 1 | `tests/test_premium_ui.py:170` | Fix the character range in the test pattern (`[A-z]` also matches punctuation). |
| `bots/esrrar-chat-bot` | `py/path-injection` | high | 13 | `run.py:17`, `run.py:18`, `run.py:20`, `run.py:26` (+8 more) | Build paths from a validated identifier (for example `^\d{6,15}$` for a phone number) and refuse any path that resolves outside the data directory. |
| `bots/esrrar-chat-bot` | `py/stack-trace-exposure` | medium | 9 | `run.py:67`, `run.py:70`, `run.py:72`, `run.py:103` (+5 more) | Return a fixed error code to the client and log the exception on the server. |
| `bots/faker-profile-bot` | `py/incomplete-url-substring-sanitization` | high | 1 | `main.py:227` | Compare `urlparse(url).hostname` with the expected host exactly instead of a substring test. |
| `bots/faoxima-panel-bot` | `js/incomplete-multi-character-sanitization` | high | 1 | `app/assets/v0.0.2/pages/service.js:757` | Escape every occurrence (global replacement) or render the value as text. |
| `bots/faoxima-panel-bot` | `js/insecure-randomness` | high | 1 | `panel/js/chart.js:120` | `Math.random()` is only acceptable for cosmetic values; use `crypto.getRandomValues()` for identifiers. |
| `bots/jackmor-selfbot` | `py/incomplete-hostname-regexp` | high | 1 | `plugins.py:157` | Escape the dots and anchor the hostname pattern (`^api\.example\.com$`). |
| `bots/makoran-chat-bot` | `js/unsafe-jquery-plugin` | medium | 1 | `pay/assets/js/util.js:103` | Vendored template helper; replace it with the maintained upstream version. |
| `bots/numberland-checker` | `py/clear-text-logging-sensitive-data` | high | 2 | `zal_numberland_checker.py:602`, `zal_numberland_checker.py:702` | Mask phone numbers, passwords and tokens before logging. |
| `bots/pyrogram-self-plus` | `py/incomplete-hostname-regexp` | high | 1 | `plugins.py:117` | Escape the dots and anchor the hostname pattern (`^api\.example\.com$`). |
| `bots/selfsaz-plugin-selfbot` | `py/incomplete-url-substring-sanitization` | high | 1 | `plugins/dl.py:256` | Compare `urlparse(url).hostname` with the expected host exactly instead of a substring test. |
| `bots/selfsaz-plugin-selfbot` | `py/weak-sensitive-data-hashing` | high | 2 | `plugins/anti.py:117`, `plugins/game_hack.py:132` | Use a password KDF (scrypt, bcrypt or Argon2) where the input is a password; a fast hash is only acceptable for random tokens. |
| `bots/siko-reaction-worker` | `js/incomplete-multi-character-sanitization` | high | 1 | `worker.js:119` | Escape every occurrence (global replacement) or render the value as text. |
| `bots/siko-userbot` | `py/incomplete-url-substring-sanitization` | high | 1 | `aisvc/adapters.py:230` | Compare `urlparse(url).hostname` with the expected host exactly instead of a substring test. |
| `bots/siko-userbot` | `py/weak-sensitive-data-hashing` | high | 2 | `aisvc/crypto.py:28`, `aisvc/crypto.py:55` | Use a password KDF (scrypt, bcrypt or Argon2) where the input is a password; a fast hash is only acceptable for random tokens. |
| `bots/slow-seen-bot` | `js/unsafe-jquery-plugin` | medium | 1 | `pay/assets/js/util.js:103` | Vendored template helper; replace it with the maintained upstream version. |
| `bots/telegram-post-worker` | `js/incomplete-sanitization` | high | 1 | `worker.js:56` | Escape every occurrence (global replacement) or render the value as text. |
| `bots/telethon-pro-selfbot` | `py/reflective-xss` | high | 1 | `helper.py:322` | Escape request values (`html.escape`) before writing them into HTML responses. |
| `bots/virtual-number-shop` | `js/unsafe-jquery-plugin` | medium | 1 | `pay/assets/js/util.js:103` | Vendored template helper; replace it with the maintained upstream version. |
| `desktop/nullx-scanner` | `py/incomplete-url-substring-sanitization` | high | 2 | `nullx.py:542`, `nullx.py:752` | Compare `urlparse(url).hostname` with the expected host exactly instead of a substring test. |
| `desktop/nullx-scanner` | `py/insecure-protocol` | high | 2 | `nullx.py:1001`, `nullx.py:1019` | The scanner deliberately negotiates legacy TLS to report it; never reuse that context for normal traffic. |
| `web/persian-gpt-ui` | `js/clear-text-storage-of-sensitive-data` | high | 3 | `index.html:174` | The API key is kept in the user's own browser by design; offer a session-only mode and document the risk on shared devices. |
| `web/shomal-vip-landing` | `js/xss-through-dom` | high | 2 | `index.html:1195`, `index.html:1197` | Insert the value with `.text()` / `textContent` instead of `.html()` / `innerHTML`. |
| `web/vpn-service-landing` | `js/functionality-from-untrusted-source` | medium | 2 | `index.html:14`, `index.html:391` | Add Subresource Integrity (`integrity` and `crossorigin`) to the CDN `<script>` tags or self-host the files. |
| `web/vpn-service-landing` | `js/xss-through-dom` | high | 3 | `index.html:435`, `index.html:463`, `index.html:465` | Insert the value with `.text()` / `textContent` instead of `.html()` / `innerHTML`. |

Reporting: if a finding here affects an instance you operate, follow [SECURITY.md](../SECURITY.md).
A fix contributed to a catalog project removes its row; please mention the alert number in the pull request.
