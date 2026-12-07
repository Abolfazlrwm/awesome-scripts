/* Table Desk • MIT • Abolfazl_rwm. A presentation export, not a serialized report. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.TableDeskSummary = factory();
})(globalThis, function () {
  'use strict';

  const copy = {
    en: {
      locale: 'en-US', dir: 'ltr', eyebrow: 'WORKSPACE REPORT / COUNTS ONLY',
      comparison: 'Snapshot comparison', profile: 'Table quality',
      complete: 'Totals for the complete input, independent of screen filters.',
      before: 'Baseline rows', after: 'Updated rows', changed: 'Changed records', stable: 'Unchanged records',
      rows: 'Data rows', columns: 'Columns', blankCells: 'Blank cells', duplicateRows: 'Repeated rows',
      breakdown: 'Change breakdown', measure: 'Measure', count: 'Count', note: 'Meaning',
      added: ['Added', 'Present only in the updated table.'], removed: ['Removed', 'Present only in the baseline.'],
      modified: ['Modified', 'An existing identifier has at least one changed field.'],
      unchanged: ['Unchanged', 'The identifier and all its values match.'],
      explanation: 'How to read this report', profileNote: 'Blank cells include whitespace-only values. Repeated rows count exact matches beyond their first occurrence. Header rows are excluded.',
      privacy: 'This document contains aggregate counts only. No filenames, column names, record identifiers, cell values or search terms are included. Totals themselves may still be sensitive.',
      footer: 'Generated on-device · Open offline or use your browser’s Print / Save as PDF command.'
    },
    fa: {
      locale: 'fa-IR', dir: 'rtl', eyebrow: 'گزارش میز داده / فقط آمار',
      comparison: 'خلاصه‌ی مقایسه‌ی دو جدول', profile: 'خلاصه‌ی کیفیت جدول',
      complete: 'آمار کل ورودی، مستقل از فیلترهای روی صفحه.',
      before: 'ردیف‌های مبنا', after: 'ردیف‌های جدید', changed: 'رکوردهای تغییرکرده', stable: 'رکوردهای بدون تغییر',
      rows: 'ردیف‌های داده', columns: 'ستون‌ها', blankCells: 'خانه‌های خالی', duplicateRows: 'ردیف‌های تکراری',
      breakdown: 'تفکیک تغییرات', measure: 'نوع تغییر', count: 'تعداد', note: 'توضیح',
      added: ['افزوده', 'فقط در جدول جدید وجود دارد.'], removed: ['حذف‌شده', 'فقط در جدول مبنا وجود دارد.'],
      modified: ['ویرایش‌شده', 'شناسه حفظ شده، اما دست‌کم یک فیلد تغییر کرده است.'],
      unchanged: ['بدون تغییر', 'شناسه و همه‌ی مقادیر آن یکسان هستند.'],
      explanation: 'راهنمای خواندن گزارش', profileNote: 'مقادیر حاوی فقط فاصله نیز خالی محسوب می‌شوند. تکرار یک ردیف کامل پس از اولین رخداد شمرده می‌شود. سطر عنوان جزو ردیف‌های داده نیست.',
      privacy: 'این سند فقط آمار کلی دارد. نام فایل و ستون، شناسه‌ی رکورد، مقدار خانه‌ها و عبارت جست‌وجو در آن ذخیره نمی‌شوند. خودِ تعدادها هم ممکن است حساس باشند.',
      footer: 'تولید روی دستگاه · آفلاین باز کنید یا با فرمان چاپ مرورگر به PDF تبدیل کنید.'
    }
  };
  const css = `*{box-sizing:border-box}body{margin:0;background:#edf4ee;color:#143931;font:16px/1.65 system-ui,Tahoma,sans-serif}.sheet{max-width:900px;margin:40px auto;background:#fff;padding:clamp(20px,5vw,54px);border:1px solid #cad8cd;border-radius:16px}header{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;padding-bottom:18px;border-bottom:3px solid #08765b}.brand{font-size:22px;font-weight:760}.label{align-self:center;font-size:12px;color:#14644c;font-weight:700}h1{font-size:clamp(28px,5vw,43px);line-height:1.22;margin:24px 0 6px}p{margin:4px 0 18px;color:#415d52}.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:9px;margin:25px 0}article{background:#edf6ef;border:1px solid #ccded0;border-radius:10px;padding:14px}article b{display:block;color:#075c44;font-size:30px;line-height:1.3;font-variant-numeric:tabular-nums}article span{font-size:13px}h2{font-size:21px;margin:24px 0 8px}table{width:100%;border-collapse:collapse}th,td{text-align:start;border-bottom:1px solid #dce7df;padding:8px}th{color:#37584a;font-size:13px}.privacy{border-inline-start:4px solid #78ab91;background:#f3f7f2;padding:12px 16px;margin-top:26px;font-size:14px}footer{color:#456451;font-size:13px;margin-top:24px}@media(max-width:620px){.sheet{margin:0;border:0;border-radius:0}.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}td,th{padding:5px}table{font-size:14px}}@media print{@page{margin:16mm}body{background:white}.sheet{border:0;padding:0;margin:0;max-width:none}.tiles{grid-template-columns:repeat(4,1fr)}article,tr,.privacy{break-inside:avoid}footer{border-top:1px solid #999;padding-top:6px}}`;

  function number(value) {
    if (!Number.isSafeInteger(value) || value < 0) throw new TypeError('Invalid report count');
    return value;
  }
  function render(report, language = 'en') {
    if (!Object.hasOwn(copy, language)) throw new TypeError('Invalid summary language');
    if (!report || report.schemaVersion !== 1 || !['profile','comparison'].includes(report.kind)) throw new TypeError('Unsupported report');
    const t = copy[language];
    const format = n => number(n).toLocaleString(t.locale);
    // Explicit allowlist: never interpolate report text or serialize the full object.
    let metrics, section;
    if (report.kind === 'comparison') {
      const kinds = ['added','removed','modified','unchanged'];
      const [added, removed, modified, unchanged] = kinds.map(k => number(report.counts[k]));
      metrics = [[t.before, removed + modified + unchanged], [t.after, added + modified + unchanged],
                 [t.changed, added + removed + modified], [t.stable, unchanged]];
      const rows = kinds.map(k => `<tr><td>${t[k][0]}</td><td>${format(report.counts[k])}</td><td>${t[k][1]}</td></tr>`).join('');
      section = `<h2>${t.breakdown}</h2><table><thead><tr><th scope="col">${t.measure}</th><th scope="col">${t.count}</th><th scope="col">${t.note}</th></tr></thead><tbody>${rows}</tbody></table>`;
    } else {
      if (!Array.isArray(report.columns)) throw new TypeError('Invalid report columns');
      metrics = [[t.rows, report.rows], [t.columns, report.columns.length], [t.blankCells, report.blankCells], [t.duplicateRows, report.duplicateRows]];
      section = `<h2>${t.explanation}</h2><p>${t.profileNote}</p>`;
    }
    const tiles = metrics.map(([label,n]) => `<article><b>${format(n)}</b><span>${label}</span></article>`).join('');
    return `<!doctype html>\n<html lang="${language}" dir="${t.dir}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"><title>${t[report.kind]} · Table Desk</title><style>${css}</style></head><body><main class="sheet"><header><span class="brand">▦ Table Desk</span><span class="label">${t.eyebrow}</span></header><h1>${t[report.kind]}</h1><p>${t.complete}</p><div class="tiles">${tiles}</div>${section}<p class="privacy">${t.privacy}</p><footer>${t.footer}</footer></main></body></html>\n`;
  }
  return Object.freeze({render});
});
