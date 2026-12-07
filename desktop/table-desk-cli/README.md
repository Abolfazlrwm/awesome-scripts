# Table Desk CLI | خط فرمان میز داده

A dependency-free Node.js 20+ command-line companion to the [Table Desk product](../../products/table-desk/README.md). Both commands use the browser apps' parser and produce the same versioned JSON. Keep the whole checkout or standalone ZIP; the engine is shared across projects.

From the repository or bundle root:

```sh
node desktop/table-desk-cli/table-desk.js --version
node desktop/table-desk-cli/table-desk.js profile products/table-desk/before.csv
node desktop/table-desk-cli/table-desk.js compare products/table-desk/before.csv products/table-desk/after.csv --key sku --fail-on-change --out changes.json
node desktop/table-desk-cli/table-desk.js compare products/table-desk/before.csv products/table-desk/after.csv --key sku --format summary-html --lang fa --out summary.html
```

`--format json` remains the default. `--format summary-html` creates an offline, print-friendly brief containing only aggregate counts. Pass `--lang en` (default) or `--lang fa` only with HTML. JSON keeps schema version 1, and `--fail-on-change` and no-overwrite rules work with both formats. خودِ تعدادها هم ممکن است حساس باشند؛ پیش از اشتراک‌گذاری بررسی کنید.

`--delimiter auto|comma|semicolon|tab` works in both modes. Use `--` for filenames beginning with `--`. Standard output contains only the report; diagnostics go to standard error. `--out` creates a new file exclusively and will not replace inputs or an existing report. Exit `0` = success, `1` = valid differences with `--fail-on-change`, `2` = command, input or filesystem error. Use the version and format contracts in the product guide for automation.

برای اجرای دوره‌ای یا CI مناسب است. فقط Node.js نسخه‌ی ۲۰ به بالا لازم دارید. کلیدها و داده‌ها به متن تبدیل نمی‌شوند چون از ابتدا رشته‌اند؛ مثلاً `001` با `1` یکسان نیست. اگر خروجی موجود باشد، ابزار آن را بازنویسی نمی‌کند.

MIT · @Abolfazl_rwm
