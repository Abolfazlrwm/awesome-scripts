# Development Guide — راهنمای توسعه

Everything you need to work on the repository itself (tooling, site, CI) or to add a project. / هر آنچه برای کار روی خود مخزن (ابزارها، سایت، CI) یا افزودن پروژه لازم دارید.

## Prerequisites

- **Python 3.11+** — the tooling is stdlib-only; `pytest` is the only dev dependency
- **Node.js 20** (optional) — `node --check sw.js` for service-worker syntax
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
python tools/generate_catalog.py --check
python tools/validate_projects.py
python -m pytest tools/tests -q
```

5. **Ship** — one project per PR; CI runs Validate (catalog + sitemap + hygiene + tests), Lint (Python, JavaScript and PHP syntax checks) and CodeQL. The current Lint workflow does not yet compile-check C#, C/C++, Java or Lua projects. The maintainer tags the merge as a new MINOR release.

## Working on the site

- The pages are `index.html`, `compare.html`, `search.html`, `stats.html` — plain files, served by GitHub Pages; preview locally with `python -m http.server 8000` and open `http://localhost:8000`.
- Project data comes **only** from `window.AWESOME_CATALOG` (`data/catalog.js`). Never hard-code project data into a page.
- Keep the a11y contract: one `<main>`, unique ids, skip link, `:focus-visible` ring, `prefers-reduced-motion` respected.
- **Service worker**: bump `VERSION` (`sw.js`) on every release that changes shell files — stale caches are the #1 self-inflicted PWA bug.

## Regenerating derived data

| Changed… | Run |
| --- | --- |
| README project tables | `generate_catalog.py` (+ `generate_sitemap.py` if `index.html` pages changed) |
| Any project source file | `generate_code_index.py` |
| New release tag | `generate_stats_history.py` |
| Banner design | `scripts/banner_svg.py` (renders `assets/banner.svg` + PNGs) |

CI runs `--check` modes for the catalog and the sitemap — regenerate **before** you commit, or the Validate job will fail.

## Release checklist (maintainer)

1. `python tools/generate_catalog.py --check && python tools/generate_sitemap.py --check`
2. `python tools/validate_projects.py && python -m pytest tools/tests -q`
3. Add the `CHANGELOG.md` entry (EN bullets + FA summary) matching the version
4. Tag `vX.Y.Z` and push — the Release workflow validates again, packs the ZIP, emits `SHA256SUMS.txt` and publishes

## Conventions

- Commits follow Conventional Commits (`feat:`, `fix:`, `ci:`, `docs:`, `test:`, `a11y:`)
- Docs and site copy are bilingual (EN first, FA summary) — mirror that in PRs
- Never commit tokens, api_keys or DB passwords; the validator's regexes (see `tools/tests/test_validate_projects.py`) show exactly what trips
- Never edit `data/*` by hand — they are generated artifacts

## خلاصه‌ی فارسی

برای افزودن پروژه: اسکالدا بساز، کد واقعی بدون سکرت بگذار، یک ردیف در جدول EN و یک ردیف در جدول FA اضافه کن، بعد `generate_catalog` و ولیدیتورها و تست‌ها را اجرا کن. برای کار روی سایت: داده فقط از `window.AWESOME_CATALOG` می‌آید، قرارداد a11y را نگه دار و در هر ریلیز `VERSION` سرویس‌ورکر را bump کن. هرگز `data/*` را دستی ویرایش نکن — فایل‌های تولیدی‌اند.
