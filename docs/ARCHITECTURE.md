# Architecture — معماری

How this repository is engineered: one source of truth, generated site payloads, and CI gates that make drift impossible to merge. / نحوه‌ی مهندسی این مخزن: یک منبع حقیقت، داده‌های تولیدی برای سایت و گیت‌های CI که ناهماهنگی را غیرممکن می‌کنند.

## Design in one sentence

**`README.md` is the single source of truth; everything else — catalog data, the interactive site, search index, stats, sitemap — is generated from it and verified by CI.**

## System overview

```mermaid
flowchart TD
    RM["README.md\n(bilingual EN/FA project tables)\n— single source of truth —"]

    GC["tools/generate_catalog.py"]
    VP["tools/validate_projects.py\n(README quality · secrets hygiene)"]
    GCI["tools/generate_code_index.py"]
    GSH["tools/generate_stats_history.py"]
    GSM["tools/generate_sitemap.py"]

    CJ["data/catalog.json\n(CI + tools)"]
    CJS["data/catalog.js\n(window.AWESOME_CATALOG)"]
    IDX["data/code-index.json.gz\n(~7.6 MB with texts, reproducible)"]
    HIS["data/stats-history.js"]

    SITE["index.html\ninteractive gallery / PWA"]
    CMP["compare.html\nproject matrix"]
    SCH["search.html\ngrep-style code search"]
    STA["stats.html\nhistory from git tags"]
    SM["sitemap.xml"]

    RM --> GC
    GC --> CJ
    GC --> CJS
    CJS --> SITE
    CJS --> CMP
    CJS --> SCH
    SRC["bots/ · web/ · desktop/\nindexed first-party source and documentation files\n(git-shippable only, vendor/ excluded)"] --> GCI
    GCI --> IDX
    IDX --> SCH
    TAGS["git tags v*"] --> GSH
    GSH --> HIS
    HIS --> STA
    CJS --> GSM
    GSM --> SM
    RM -.->|gates| VP
    VP --> FILES["every project folder:\nREADME + runnable code + no secrets"]
```

## The catalog pipeline

1. **Author** — projects are added as folders under `bots/`, `web/` or `desktop/`, then registered in the README's EN **and** FA tables (one row each, with an optional `[demo]` link for web tools).
2. **Generate** — `tools/generate_catalog.py` parses those tables with strict regexes (slug charset, path prefixes, declared-count agreement, duplicate detection, EN ↔ FA parity) and emits `data/catalog.json` + `data/catalog.js`. Output is deterministic: same README in, same bytes out, apart from the `generated_at` timestamp.
3. **Consume** — the site pages read `window.AWESOME_CATALOG` at runtime; tools and CI read the JSON. No page carries hand-written project data.
4. **Verify** — `generate_catalog.py --check` (CI) re-parses the README and fails on any drift except the timestamp. `validate_projects.py` cross-checks headline counters, table-row parity (`2 × N`), folder ↔ table equality and scans every text file for secret-shaped literals (evidence is redacted in logs).

## Site payloads

| Artifact | Producer | Consumer |
| --- | --- | --- |
| `data/catalog.js` / `.json` | `generate_catalog.py` | all four pages, CI |
| `data/search-manifest.json` + indexed/text gzip pair | `generate_code_index.py` | `search.html` |
| `data/stats-history.js` | `generate_stats_history.py` | `stats.html` |
| `sitemap.xml` | `generate_sitemap.py` (`--check` in CI) | crawlers |
| `assets/banner.svg` / `og-banner.png` | `tools/generate_presentation.py` (SVG design) + `tools/render_presentation.py` (PNG and real gallery captures) | README, embeds, social preview |

The gallery (`index.html`), matrix (`compare.html`), code search (`search.html`) and stats (`stats.html`) are dependency-free, hand-rolled pages — no framework, no build step — served by GitHub Pages as a PWA (`manifest.json` + `sw.js`; the app shell precaches and every cache version is tagged with the release).

Public search data and statistics use the staged Git object snapshot, while the local hygiene validator includes untracked, non-ignored candidates. For search, a small manifest binds the compressed index and text payloads by exact size and SHA-256. A usable query triggers their download; the browser verifies both before accepting either. The worker keeps at most two verified revisions per search resource and can reuse a matching cached snapshot when offline.

## CI gates

- **Validate** — catalog and sitemap freshness, bilingual README summaries and image provenance, secrets/folder quality, pipeline pytest suite (`tools/tests/`, offline and deterministic).
- **Lint** — compile-check Python sources, syntax-check JavaScript with Node.js, and lint PHP sources (excluding vendored dependencies). Build the RSS C++ bot, Java quiz bot and .NET uptime bot without launching them; parse the PowerShell organizer. The pipeline suite also compiles and tests both C exercises when a compiler is available. Lua runtime behavior is not tested.
- **Link Check** — probes every live-demo URL weekly; the summary is informational (external demos flake), not a hard gate.
- **CodeQL** — weekly static analysis of the Python and JavaScript tooling.
- **Release** — re-runs the validation gates, builds notes from git log + catalog stats, packs `bots/ web/ desktop/ README.md LICENSE` into ZIPs, emits `SHA256SUMS.txt`, publishes the GitHub Release.

## Versioning & release flow

SemVer-style: **MAJOR** = breaking catalog format, **MINOR** = new projects/features, **PATCH** = fixes. Tagging `vX.Y.Z` triggers the Release workflow; every published release maps 1:1 to a `CHANGELOG.md` entry (EN bullets + FA summary).

## خلاصه‌ی فارسی

`README.md` تنها منبع حقیقت است؛ کاتالوگ، سایت، ایندکس جست‌وجو، آمار و sitemap همه از روی آن تولید می‌شوند و پنج گیت CI (Validate، Lint، Link Check، CodeQL، Release) مانع ورود ناهماهنگی و سکرت می‌شوند. تگ‌گذاری به سبک SemVer ریلیز خودکار با ZIP، چک‌سام و یادداشت می‌سازد و هر ریلیز با یک ورودی CHANGELOG متناظر است.
