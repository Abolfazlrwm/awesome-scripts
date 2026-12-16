# Table Desk · میز داده

**Version 1.2.0** · A local CSV inspector, keyed snapshot comparison and automation CLI. No account, telemetry, backend, runtime dependencies or build step. The same parser and reporting code serves all three projects.

[Open Inspector](https://abolfazlrwm.github.io/awesome-scripts/web/table-desk-inspector/) · [Compare snapshots](https://abolfazlrwm.github.io/awesome-scripts/web/table-desk-compare/) · [Standalone download](https://github.com/Abolfazlrwm/awesome-scripts/releases/tag/table-desk-v1.2.0)

## A two-minute demonstration

1. Open **Inspector** and select **Load example**: six inventory records, four columns, two blank cells and one duplicate record. Replace the example with your own UTF-8 file or paste text; press **Inspect table**.
2. Open **Compare**. The stock snapshots use `sku` as their key. The example contains one addition, one removal, one modification and two unchanged records. Expand the modification to see stock for `001` change from `12` to `10`. Changing row order alone is not a change.
3. Filter by change type or search by record ID or modified column name. The reviewer pages through **all** matching changes, 25 at a time. Switching display language preserves the review; editing input invalidates the report.
4. Choose **Full JSON** for detail, or **Counts-only HTML** for a printable brief. Exports always use the whole input, never just the filtered page. The HTML brief contains no source filenames, column names, keys, values or search terms. Totals may still be sensitive. [See an English sample](example-summary-en.html) · [نمونه‌ی فارسی](example-summary-fa.html). The [CLI](../../desktop/table-desk-cli/README.md) produces the same reports. Pick **فارسی** for the RTL workspace. The examples are synthetic and labeled as such.

![Snapshot comparison](../../web/table-desk-compare/docs/preview.png)

## Choosing a key without guessing

Select **Check columns** in Compare. The check runs only when requested and
ranks nonblank, unique columns by shared IDs. Ties keep the baseline column
order. A repeated count is the number of extra occurrences, not the number
of distinct repeated values. Empty cells never contribute to overlap. If
there are no matches, all records will be additions or removals. A header-only
file is allowed. A usable key is not necessarily a meaningful one: an
inventory quantity could be unique today without identifying an item.
Choose the intended column, then **Compare tables**. No key is selected for you.

The review search folds Persian, Arabic-Indic and Latin digits. This changes
**only the search**: `۰۰۱` and `001` remain different keys. **Show whitespace**
marks a space, tab, carriage return and line feed as `·`, `⇥`, `␍` and `␊`.
Use **Show full text** for a long cell. The markers are a display aid; full
JSON retains the original text. Changing language keeps the current page,
filter and open records. **Clear filters** does not clear the source tables.

## Offline use

Extract the **entire** standalone ZIP; keep its directory layout. Double-click `web/table-desk-inspector/index.html` or `web/table-desk-compare/index.html`. Use a current Chromium, Firefox or Safari with JavaScript enabled. No Node installation is needed for the browser apps. The CLI requires Node.js 20+.

## Input and report contract

- UTF-8 with or without BOM. Supports comma, semicolon and tab. Auto-detection counts separators outside quotes on the first nonempty header record; ties prefer comma, then semicolon. Select a delimiter explicitly for ambiguous input. In comparison mode, automatic detection is independent for each table.
- Supports quoted fields, doubled quotes, LF/CRLF/CR and multiline quoted data. Unquoted empty **lines** are skipped. Quoted empty fields and trailing empty fields remain cells. After a closing quote, only a separator or record ending is valid. Logical record numbers include the header as record 1, not the physical line number.
- Headers are trimmed, case-sensitive, nonblank and unique. Every data row must match the header width. Data cells remain literal strings; a leading zero, whitespace or Persian text is not normalized away. A whitespace-only value is counted as blank.
- Profile: `rows`, per-column `blank` and `distinctNonblank`, `blankCells`, `duplicateRows` (identical records beyond the first). A header-only file is valid.
- Compare: both schemas must contain the same names; column and row order may differ. Keys must be unique and nonblank in each table. Schema or key errors stop the comparison. `counts` contains `added`, `removed`, `modified`, `unchanged`. `changes` contains row values in `columns` order for additions/removals, and before/after fields for modifications. No fuzzy matching, automatic numeric conversion or silent deduplication.
- Reports use `schemaVersion: 1`. Comparisons can contain sensitive cell values; share exports intentionally. Browser state stays in memory. Reload or clear to discard the current input. The tools do not edit source files.
- Each file: at most **2 MiB**, **20,000 data records**, **128 columns**, **300,000 cells including the header**. The Inspector previews up to 10 rows and 12 columns, while Compare offers paged review of the full change list. Exported JSON includes the entire report. Not a streaming engine or an Excel workbook reader.

## میز داده به فارسی

در مقایسه‌گر «بررسی ستون‌ها» را بزنید. تعداد شناسه‌های مشترک و خانه‌های خالی یا تکراری هر جدول را ببینید و خودتان ستون مناسب را انتخاب کنید. این بررسی مقدار هیچ سلولی را تغییر نمی‌دهد. جست‌وجوی «۰۰۱» شکل‌های دیگر همین ارقام را پیدا می‌کند، اما در مقایسه، «۰۰۱» و «001» دو شناسهٔ جدا هستند. با «نمایش فاصله‌ها» و «نمایش متن کامل» می‌توانید تفاوت‌های پنهان را هم ببینید.

[بازرس CSV](https://abolfazlrwm.github.io/awesome-scripts/web/table-desk-inspector/?lang=fa) خانه‌های خالی، مقادیر یکتا و ردیف‌های تکراری را می‌شمارد. [مقایسه‌گر](https://abolfazlrwm.github.io/awesome-scripts/web/table-desk-compare/?lang=fa) دو خروجی را با شناسه‌ی یکتا تطبیق می‌دهد؛ جابه‌جایی ردیف یا ستون تغییر محسوب نمی‌شود. نسخه‌ی خط فرمان همان گزارش را برای استفاده در کارهای دوره‌ای تولید می‌کند. داده‌ها روی دستگاه می‌مانند، اما گزارش دانلودشده ممکن است حاوی مقادیر واقعی باشد. برای ارائه، از «بارگذاری نمونه» شروع کنید.

برای ارائه به دیگران، «خلاصه‌ی آماری HTML» را بگیرید. این سند مستقل و قابل چاپ است؛ نه کلید، نه نام ستون و نه مقدار خانه‌ها در آن قرار نمی‌گیرد. برای بررسی ریز تغییرات، نوع تغییر را فیلتر کنید یا در شناسه و نام ستون ویرایش‌شده جست‌وجو کنید. خروجی همیشه برای کل گزارش است.

## Verification and packaging

From repository root: `node --test tools/tests/table_desk.test.cjs` tests the shared engine and real CLI. `python tools/check_table_desk_browser.py` checks local file launch, downloads, reset, validation and responsive RTL (requires Playwright and Chromium; `--channel msedge` is also supported). `python tools/package_table_desk.py --output-dir dist` produces a reproducible, allowlisted bundle and SHA-256 checksum. Do not copy just one project folder; the three entry points share this directory.

MIT · Abolfazl / @Abolfazl_rwm
