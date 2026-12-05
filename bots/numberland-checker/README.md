<div align="center">

# zal · numberland.ir checker

**Account checker for NumberLand.ir — proxy support, rate-limit recovery, live captures.**

[![Python](https://img.shields.io/badge/python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![curl_cffi](https://img.shields.io/badge/curl__cffi-0.7%2B-2E8B57?style=flat-square)](https://pypi.org/project/curl-cffi/)
[![License](https://img.shields.io/badge/license-Proprietary-red?style=flat-square)](LICENSE)

[GitHub](https://github.com/professorzal) · [Telegram Channel](https://t.me/professor_zal_projects) · [Contact](https://t.me/mr_crkz)

---

## ⚠️ Authorship

**This checker was first published by [professorzal](https://github.com/professorzal).**
Anyone who re-uploads this project under their own name — **you know what you are.**

- Official repo: [github.com/professorzal/zal-numberland-checker](https://github.com/professorzal/zal-numberland-checker)
- Official channel: [t.me/professor_zal_projects](https://t.me/professor_zal_projects)

</div>

---

## Table of Contents

- [Features](#features)
- [How it works](#how-it-works)
- [Requirements](#requirements)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Input Formats](#input-formats)
- [Output](#output)
- [Rate-Limit Recovery](#rate-limit-recovery)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [FAQ](#faq)
- [Credits](#credits)
- [License](#license)

---

## Features

- ⚡ **Threaded combo checking** with `curl_cffi` — Chrome 146 TLS fingerprint impersonation
- 🧪 **Proxy tester** — checks liveness, measures latency, sorts fastest first, writes `proxies_live.txt`
- 🔁 **Rate-limit recovery** — throttled requests are requeued with exponential backoff
- 🧊 **Second pass** — items that exhaust retries during the main run get one cooled-down second chance
- 💰 **Full capture** — balance + name + phone via JWT decode and authenticated API calls
- 📄 **Structured hits file** — every hit written with timestamp, name, phone, password, balance
- 🎨 **Live terminal UI** — hit boxes, progress bar, running counters (hits / fails / rate-limits / errors)

---

## How it works

The script runs in three stages:

```
 ┌─────────────────┐    ┌──────────────────┐    ┌──────────────────┐
 │  1. PROXY TEST  │ →  │  2. COMBO CHECK  │ →  │  3. SECOND PASS  │
 │                 │    │                  │    │                  │
 │  liveness check │    │  login + capture │    │  retry the ones  │
 │  latency sort   │    │  rate-limit      │    │  that exhausted  │
 │  write _live    │    │  auto-requeue    │    │  the RL retries  │
 └─────────────────┘    └──────────────────┘    └──────────────────┘
```

**Login sequence per combo:**

1. `POST https://auth.numberland.ir/token` with `grant_type=password`
2. Body-keycheck: `رمز عبور واردشده صحیح نیست` → **FAIL**, `"access_token"` → success
3. Parse the JWT → extract `name`, `phone_number`, `sub`
4. `GET https://api.numberland.ir/v2/user/balance` with `Bearer` → capture **balance**
5. `GET https://auth.numberland.ir/me` with `Bearer` → capture **name**
6. If everything succeeds → **HIT**

---

## Requirements

- **Python 3.9** or newer
- **pip**
- Working proxies (optional — but recommended to avoid rate-limits)
- A combo list (`user:pass` per line)

---

## Installation

### Step 1 — Clone the repo

```bash
git clone https://github.com/professorzal/zal-numberland-checker.git
cd zal-numberland-checker
```

### Step 2 — (Optional) Create a virtual environment

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

or directly:

```bash
pip install curl_cffi
```

---

## Quick Start

### 1. Prepare your files

Create two files in the project folder:

**`combo.txt`** — your combo list, one per line:

```
user1@mail.com:password123
user2@mail.com:password456
user3@mail.com:password789
```

**`proxies.txt`** — your proxy list, one per line (any supported format):

```
1.2.3.4:8080
user:pass@5.6.7.8:8080
http://9.10.11.12:3128
socks5://user:pass@13.14.15.16:1080
```

### 2. Run the checker

```bash
python zal_numberland_checker.py
```

### 3. Answer the prompts

```
  ? Use proxies? (y/n) [y] : y
  ? Proxy file path [proxies.txt] :
  ? Test threads [40] :
  ? Combo file path [combo.txt] :
  ? Output txt path [numberland_hits.txt] :
  ? Check threads [10] :
```

### 4. Watch it run

```
  ── step 1 · proxy check ─────────────────────────────────────
    4 proxies  ·  40 threads

    ✓  1.2.3.4:8080                    0.42s  ip=51.75.12.88
    ✓  5.6.7.8:8080                    0.61s  ip=45.13.201.9
    ✗  9.10.11.12:3128                 connection refused

  ── step 2 · combo check ─────────────────────────────────────
    3 combos  ·  10 threads  ·  2 proxies

  ┌─ HIT #1 ─────────────────────────────────────────────────┐
  │  name:      Ali Rezaei
  │  phone:     09123456789
  │  pass:      password123
  │  balance:   125000
  └──────────────────────────────────────────────────────────┘

     [████████████████████░░]  checked 2/3  ·  hits 1  ·  fails 1  ·  rl 0  ·  err 0

  ── done ────────────────────────────────────────────────────
```

### 5. Collect your hits

Hits are saved to `numberland_hits.txt` as they're found. Live proxy list is saved to `proxies_live.txt`.

---

## Input Formats

### Combo file

Separator can be `:` `|` or `;` — mixed is fine.

```
user1@mail.com:password123
user2@mail.com|password456
user3@mail.com;password789
```

Lines starting with `#` are ignored.

### Proxy file

Any of these formats work, mixed on the same file:

| Input | Interpreted as |
| ----- | -------------- |
| `host:port` | `http://host:port` |
| `host:port:user:pass` | `http://user:pass@host:port` |
| `user:pass@host:port` | `http://user:pass@host:port` |
| `http://host:port` | unchanged |
| `http://user:pass@host:port` | unchanged |
| `socks5://user:pass@host:port` | unchanged |
| `socks5h://user:pass@host:port` | unchanged (DNS via proxy) |

Lines starting with `#` are ignored.

---

## Output

### Live terminal

Every hit is rendered as a box in real time:

```
  ┌─ HIT #7 ─────────────────────────────────────────────────┐
  │  name:      Sara Ahmadi
  │  phone:     09351234567
  │  pass:      hunter2
  │  balance:   48000
  └──────────────────────────────────────────────────────────┘
```

Progress bar updates every worker tick:

```
     [████████████░░░░░░░░░░]  checked 142/500  ·  hits 7  ·  fails 121  ·  rl 3  ·  err 11
```

### `numberland_hits.txt`

Written continuously while the checker runs — safe to open mid-run.

```
════════════════════════════════════════════════════════════════════
 NumberLand Hits  ·  zal checker
 github.com/professorzal  ·  t.me/professor_zal_projects
 generated 2026-10-03 22:14 UTC
 3 hits  ·  142 checked  ·  8 proxies
════════════════════════════════════════════════════════════════════

 [1]  2026-10-03T22:14:07Z
      name     : Ali Rezaei
      phone    : 09123456789
      pass     : password123
      balance  : 125000

 [2]  2026-10-03T22:14:31Z
      name     : Sara Ahmadi
      phone    : 09351234567
      pass     : hunter2
      balance  : 48000
```

### `proxies_live.txt`

Written after stage 1 — only the proxies that passed the liveness test, sorted fastest first.

---

## Rate-Limit Recovery

NumberLand throttles the login endpoint hard. When the server responds with `بیش از حد مجاز` (rate limit exceeded), the checker doesn't drop the combo — it recovers.

### Stage 1 — in-run requeue

Every rate-limited combo is put back on the queue after a delay:

| Attempt | Backoff |
| ------- | ------- |
| 1 | 20s + jitter |
| 2 | 40s + jitter |
| 3 | 80s + jitter |
| 4 | 160s + jitter |

Capped at 240s. If the combo survives all 4 attempts without success, it's handed to stage 2.

### Stage 2 — second pass

After the main queue drains, items that exhausted their retries are held. The script:

1. Prints a notice
2. Waits 90 seconds (configurable) for global cooldowns to decay
3. Replays the whole list with **half the thread count** and a slower pace
4. Items that still rate-limit here are retried up to 3 more times with 30/60/90s backoff

**Result:** a combo is only dropped when it's truly unreachable — not when the server was momentarily busy.

---

## Configuration

All tunables live at the top of `zal_numberland_checker.py`. Edit them directly.

### Threading

| Constant | Default | Meaning |
| -------- | ------- | ------- |
| `CHECK_THREADS` | `10` | Parallel combo workers |
| `PROXY_TEST_THREADS` | `40` | Parallel proxy test workers |

### Proxy rotation

| Constant | Default | Meaning |
| -------- | ------- | ------- |
| `PER_PROXY_MAX_USES` | `5` | Max uses per proxy before resting |
| `PER_PROXY_WINDOW` | `60` | Window length in seconds |
| `RATE_LIMIT_COOLDOWN` | `180` | Seconds a proxy is benched after a rate-limit |

### Rate-limit recovery

| Constant | Default | Meaning |
| -------- | ------- | ------- |
| `RL_BACKOFF_BASE` | `20` | First backoff after rate-limit (seconds) |
| `RL_BACKOFF_MAX` | `240` | Cap for backoff |
| `RL_MAX_RETRIES` | `4` | Attempts before item goes to second pass |
| `SECOND_PASS_DELAY` | `90` | Cooldown before second pass starts |

### Timing

| Constant | Default | Meaning |
| -------- | ------- | ------- |
| `JITTER_MIN` / `JITTER_MAX` | `1.0` / `3.0` | Per-request sleep jitter |
| `PROXY_TEST_TIMEOUT` | `12` | Timeout for proxy liveness check |

### Endpoints

```python
LOGIN_URL   = "https://auth.numberland.ir/token"
BALANCE_URL = "https://api.numberland.ir/v2/user/balance"
ME_URL      = "https://auth.numberland.ir/me"
```

If NumberLand rotates their API paths, update these.

---

## Troubleshooting

### `pip install curl_cffi` fails

On Linux you may need build tools:

```bash
sudo apt-get install python3-dev build-essential libcurl4-openssl-dev
pip install --upgrade pip
pip install curl_cffi
```

On Windows, make sure you're on Python 3.9+ and pip is upgraded:

```bash
python -m pip install --upgrade pip
pip install curl_cffi
```

### Every request fails with "proxy:" error

- Your proxies are dead or your list is filtered. Run the proxy test alone first to check the list.
- Try a smaller test — use 3-5 proxies you trust to confirm the script itself works.
- Some proxies block `api.ipify.org` / `httpbin.org`. If both test URLs fail but the proxy works for NumberLand, swap the `PROXY_TEST_URLS` list for a host you know works.

### Everything returns `FAIL`

- The combo file has the wrong separator. Check your format.
- NumberLand changed their login flow. Check the network tab on the website and update `LOGIN_URL` / form fields.

### High `rl` counter, low `hits`

- Reduce `CHECK_THREADS` to `3` or `5`.
- Use more proxies — with fewer than 20, the site throttles quickly.
- Increase `RATE_LIMIT_COOLDOWN` to `300` or `600`.
- Increase `SECOND_PASS_DELAY` to `180` if you have a small proxy pool.

### `ModuleNotFoundError: No module named 'curl_cffi'`

You installed with one Python but ran with another. Use:

```bash
python -m pip install curl_cffi
python zal_numberland_checker.py
```

Same interpreter for both.

### Terminal output is garbled

Your terminal doesn't support ANSI colors. Redirect output to a file:

```bash
python zal_numberland_checker.py > run.log 2>&1
```

### Hits file grows too slowly

Every hit rewrites the whole file. With hundreds of hits this becomes slow on network drives. Save the output file locally.

---

## FAQ

**Do I need proxies?**
No. Set `Use proxies?` to `n` and it will run direct. But NumberLand rate-limits aggressively — you'll hit `rl` errors fast.

**How many threads should I use?**
With 0 proxies: `2-3`. With 10-30 proxies: `5-10`. With 100+ proxies: `20-30`. Going higher just burns through proxies faster.

**How many combos per second?**
Depends on proxies and site load. Typical: **5-15 CPM per thread** under healthy conditions.

**Can I stop it mid-run?**
Yes — `Ctrl+C`. It stops cleanly, the hits file is already saved, and you can rerun.

**Can I resume a run?**
Not built in. Split your combo file into chunks and run them separately.

**Does it write passwords to disk in plaintext?**
Yes — `numberland_hits.txt` contains plaintext passwords. Keep it local. Don't commit it.

**Does it work on Windows / macOS / Linux?**
Yes. Pure Python + `curl_cffi`. Tested on all three.

**Does it work with SOCKS5?**
Yes. Use `socks5://` or `socks5h://` prefix in `proxies.txt`. `socks5h` resolves DNS through the proxy.

---

## Credits

Built by **[professorzal](https://github.com/professorzal)**
Telegram: [@mr_crkz](https://t.me/mr_crkz)
Channel: [professor_zal_projects](https://t.me/professor_zal_projects)

---

## License

**Proprietary — All Rights Reserved.**

This project was first published by [professorzal](https://github.com/professorzal).
Redistribution, rebranding, re-uploading, or claiming authorship is prohibited.
See [LICENSE](LICENSE) for full terms.


---

## 📦 Archived in awesome-scripts

> 📬 **Telegram:** [@Abolfazl_rwm](https://t.me/Abolfazl_rwm)

این سورس به‌صورت آرشیوی در مجموعه‌ی [awesome-scripts](https://github.com/Abolfazlrwm/awesome-scripts) نگه‌داری می‌شود؛ اثر اصلی و اعتبار متعلق به **professorzal** است و بدون تغییر در فایل‌های اصلی نگه داشته شده است. استفاده، ویرایش و بازنشر در این مخزن **فقط با ذکر منبع** مجاز است.
