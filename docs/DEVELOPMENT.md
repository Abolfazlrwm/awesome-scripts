# Development Guide — راهنمای توسعه

Everything you need to work on the repository itself (tooling, site, CI) or to add a project. / هر آنچه برای کار روی خود مخزن (ابزارها، سایت، CI) یا افزودن پروژه لازم دارید.

## Prerequisites

- **Python 3.11+** — the tooling is stdlib-only; `pytest` is the only dev dependency
- **Node.js 20+** (recommended) — the site tests in `tools/tests/test_site_pages.py` execute the pages' inline JavaScript with Node; they are skipped, not failed, when Node is missing
- **Git 2.38+** — publication uses regular files and blob IDs from the Git index. Local validation also inspects untracked non-ignored candidates so problems can be caught before staging.
- No build step, no framework — the site is plain HTML/CSS/JS

```bash
git clone https://github.com/Abolfazlrwm/awesome-scripts.git
cd awesome-scripts
pip install -r requirements-dev.txt
python -m pytest tools/tests -q        # must pass before you start
```

## Adding a project

1. **Scaffold** — `python tools/new_project.py my-new-bot --lang python` (`python | php | node | web`) creates the folder, README skeleton and stubs.
2. **Fill the folder** — real runnable code, a README with heading + ≥200 chars of setup (EN + FA), **no secrets** (tokens/api_keys → documented placeholders like `your-bot-token-here`).
3. **Register** — add one row to the README's English category table and one row to the matching Persian table (the declared counts in the headings must match the rows).
4. **Regenerate & verify**:

```bash
python tools/generate_catalog.py          # rebuild data/catalog.{json,js}
python tools/generate_sitemap.py          # only if the project ships index.html
# Review the new project's files, then stage only the intended public sources.
# For edits to existing files, stage the intended hunks (e.g. git add -p).
git add -- bots/my-new-bot
python tools/generate_stats.py            # per-project size stats (compare.html)
python tools/generate_code_index.py       # code-search payloads (search.html)
python tools/validate_projects.py --project my-new-bot   # fast single-folder check
python tools/validate_projects.py
python -m pytest tools/tests -q
```

5. **Ship** — one project per PR; CI runs Validate (catalog + sitemap + hygiene + tests), Lint (Python, JavaScript and PHP syntax checks) and CodeQL. Lint also builds the C++, Java and .NET entry points, parses PowerShell, and checks PHP compile-time deprecations on 8.2 and 8.5. Neither these checks nor the offline fixtures certify live integrations. The maintainer tags the merge as a new MINOR release.

## Working on the site

- The pages are `index.html`, `compare.html`, `search.html`, `stats.html` — plain files, served by GitHub Pages; preview locally with `python -m http.server 8000` and open `http://localhost:8000`.
- Project data comes **only** from `window.AWESOME_CATALOG` (`data/catalog.js`). Never hard-code project data into a page.
- Keep the a11y contract: one `<main>`, unique ids, skip link, `:focus-visible` ring, `prefers-reduced-motion` respected.
- **Service worker**: bump `VERSION` (`sw.js`) on every release that changes shell files — stale caches are the #1 self-inflicted PWA bug.

## Regenerating derived data

| Changed… | Run |
| --- | --- |
| README project tables | `generate_catalog.py` (+ `generate_sitemap.py` if `index.html` pages changed) |
| Any project file | `generate_stats.py` **and** `generate_code_index.py` (both are CI-gated) |
| New release tag | `generate_stats_history.py` |
| Catalog, gallery layout or featured previews | `generate_presentation.py` then `render_presentation.py` (see below) |

CI runs `--check` modes for the catalog, sitemap, stats and code index — regenerate **before** you commit, or the Validate job will fail. All four generators are deterministic: the same files produce the same bytes on Windows and Linux (text is measured with LF line endings, gzip headers carry no timestamp).

### Local checks are not publication inputs

Validate the working folder first. Search text, per-project statistics and the current history snapshot are built from **staged regular-file blobs**, not the live contents of the directory. An unstaged edit does not appear until staged; a locally deleted file is still present until the deletion is staged. Symlinks and submodules are excluded. Publishing from a nested directory, an extracted ZIP, or an unavailable/conflicted Git index fails instead of scanning local drafts. This is a selection boundary, **not** a secret detector: sensitive content explicitly staged by mistake is still sensitive.

> برای انتشار، ابتدا فقط فایل‌ها یا تغییرات بازبینی‌شده را stage کنید. بررسی محلی همچنان فایل‌های تازه را می‌بیند؛ متن جست‌وجوی سایت از نسخه‌ی انتخاب‌شده در گیت ساخته می‌شود.

Rebuild the search index and include **both** gzip payloads and `data/search-manifest.json` in the same change. `--check` verifies their decoded content and the compressed sizes and hashes. The page loads no search payload on an empty query. On the first valid keyword it fetches a current manifest and checks both SHA-256 fingerprints before rendering. The hashes prevent accidental version mixing; they are not signatures. Offline search needs a successfully cached matching pair and browser storage. `python tools/check_search_offline.py` exercises cold load, version rollover, damaged data, retry and a reload after the local server is stopped (Playwright/Chromium required).

### README and gallery artwork

The English and Persian category tables are the catalog source; do not hand-edit summary blocks or cover images. The presentation generator counts **projects**, **catalog language/stack labels** and **entries with a demo URL** (not a claim of endpoint availability). Run from the repository root after regenerating the catalog:

```bash
python tools/generate_presentation.py
# In an isolated authoring environment, once:
python -m pip install playwright pillow
python -m playwright install chromium
# Rebuild the banner PNGs, featured-project strip, screenshot and walkthrough:
python tools/render_presentation.py
python tools/generate_presentation.py --check
```

Alternatively use `--channel msedge` with an installed Edge browser. Rendering serves only allowlisted checkout files in a fresh browser context; it does not start a bot or fetch demos. The normal CI check needs only Python's standard library. It compares the README and SVGs with the catalog, and compares the raster assets and their inputs with the receipt under `assets/`. A new render can differ by platform or fonts without requiring identical browser installations in CI.

## Release checklist (maintainer)

1. `python tools/generate_catalog.py --check && python tools/generate_sitemap.py --check && python tools/generate_stats.py --check && python tools/generate_code_index.py --check`
2. `python tools/validate_projects.py && python -m pytest tools/tests -q`
3. Add the `CHANGELOG.md` entry (EN bullets + FA summary) matching the version
4. Tag `vX.Y.Z` and push — the Release workflow validates again, packs the ZIP, emits `SHA256SUMS.txt` and publishes

## What the validator enforces

`tools/validate_projects.py` is the quality and security gate for every folder:

- **README** with a top-level heading and at least 200 characters of setup guidance.
- **Runnable code** or a web entry point.
- **PHP includes resolve**: every literal `require`/`include` target must exist in the project with the *exact* case (Linux semantics on every OS). Composer's `vendor/autoload.php` and MadelineProto's `madeline.php` are accepted as install-time files; anything else installed separately is listed with a written justification in `DOCUMENTED_EXTERNAL_INCLUDES` and documented in the project README.
- **No secrets** in any non-binary file (no extension allowlist, no size cap below 20 MB; third-party `vendor/` trees excluded): Telegram bot tokens and API hashes, GitHub classic and fine-grained tokens, AWS, Google, Slack, Stripe-live and OpenAI-style keys, private key blocks and long credential literals. Evidence is always redacted in logs.
- **README ↔ catalog consistency**: headline count, language count, `2 × N` table rows, and per-category heading = rows = catalog count.

## Conventions

- Commits follow Conventional Commits (`feat:`, `fix:`, `ci:`, `docs:`, `test:`, `a11y:`)
- Docs and site copy are bilingual (EN first, FA summary) — mirror that in PRs
- Never commit tokens, api_keys or DB passwords; the validator's regexes (see `tools/tests/test_validate_projects.py`) show exactly what trips
- Never edit `data/*` by hand — they are generated artifacts

## خلاصه‌ی فارسی

برای افزودن پروژه: اسکالدا بساز، کد واقعی بدون سکرت بگذار، یک ردیف در جدول EN و یک ردیف در جدول FA اضافه کن، بعد `generate_catalog` و ولیدیتورها و تست‌ها را اجرا کن. برای کار روی سایت: داده فقط از `window.AWESOME_CATALOG` می‌آید، قرارداد a11y را نگه دار و در هر ریلیز `VERSION` سرویس‌ورکر را bump کن. هرگز `data/*` را دستی ویرایش نکن — فایل‌های تولیدی‌اند.
