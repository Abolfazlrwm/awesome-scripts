/* Table Desk • MIT • Abolfazl_rwm. All user content is inserted as text. */
(() => {
  'use strict';
  const E = globalThis.TableDesk;
  const mode = document.body.dataset.mode;
  const compare = mode === 'comparison';
  const $ = id => document.getElementById(id);
  const labels = {
    en: {skip:'Skip to workspace',eyebrow:'LOCAL DATA TOOLS',private:'● On-device processing',inspectNav:'Inspector',compareNav:'Compare',
      profileTitle:'CSV Inspector',comparisonTitle:'Compare snapshots',profileDesc:'Find missing values and repeated records before you import a table.',comparisonDesc:'See which records were added, removed or changed, even if the row order moved.',
      inputs:'Inputs',demo:'Load example',source:'Input table',before:'Baseline table',after:'Updated table',choose:'Open a UTF-8 file',paste:'Or paste text',delimiter:'Delimiter',auto:'Detect from header',comma:'Comma',semicolon:'Semicolon',tab:'Tab',key:'Key column',keyHint:'Use a unique, nonempty ID in both tables.',runProfile:'Inspect table',runCompare:'Compare tables',clear:'Clear',limits:'Per file: UTF-8 · 2 MiB · 20,000 rows.',report:'REPORT',profileHeading:'Data quality',comparisonHeading:'Change summary',export:'Save JSON',footer:'Part of Awesome Scripts',
      example:'Example data. Replace it with your own table to begin.',ready:'Report ready. Nothing was uploaded.',dirty:'Input changed. Run again to refresh the report.',cleared:'Workspace cleared. Open a file, paste text or load the example.',loading:'Reading file locally…',read:'File loaded. Run to analyze.',rows:'Rows',columns:'Columns',blank:'Blank cells',duplicates:'Duplicate rows',field:'Column',distinct:'Distinct nonblank',columnProfile:'Column profile',preview:'Data preview',previewHint:'Shown: up to 10 rows and 12 columns. Profile counts use the whole table.',changeHint:'Shown: up to 80 changed records. Save JSON for the complete change list, including cell values.',details:'Record changes',added:'Added',removed:'Removed',modified:'Modified',unchanged:'Unchanged',none:'No record changes.',previous:'Before',next:'After',value:'Value',record:'record',fail:'Unable to read this file.'},
    fa: {skip:'رفتن به فضای کار',eyebrow:'ابزارهای محلی داده',private:'● پردازش روی دستگاه',inspectNav:'بازرس',compareNav:'مقایسه',profileTitle:'بازرس CSV',comparisonTitle:'مقایسه‌ی دو جدول',profileDesc:'پیش از وارد کردن جدول، خانه‌های خالی و رکوردهای تکراری را پیدا کنید.',comparisonDesc:'حتی اگر ترتیب ردیف‌ها عوض شده باشد، ببینید کدام رکورد اضافه، حذف یا ویرایش شده است.',
      inputs:'ورودی‌ها',demo:'بارگذاری نمونه',source:'جدول ورودی',before:'جدول مبنا',after:'جدول جدید',choose:'انتخاب فایل UTF-8',paste:'یا متن را اینجا بچسبانید',delimiter:'جداکننده',auto:'تشخیص از سطر عنوان',comma:'ویرگول',semicolon:'نقطه‌ویرگول',tab:'تب',key:'ستون شناسه',keyHint:'شناسه باید در هر دو جدول یکتا و غیرخالی باشد.',runProfile:'بررسی جدول',runCompare:'مقایسه‌ی جدول‌ها',clear:'پاک کردن',limits:'هر فایل: UTF-8 · حداکثر ۲ مِبی‌بایت و ۲۰٬۰۰۰ ردیف.',report:'گزارش',profileHeading:'کیفیت داده',comparisonHeading:'خلاصه‌ی تغییرات',export:'ذخیره‌ی JSON',footer:'از مجموعه‌ی Awesome Scripts',
      example:'داده‌ی نمونه است؛ برای شروع، جدول خودتان را جایگزین کنید.',ready:'گزارش آماده است. فایلی آپلود نشد.',dirty:'ورودی تغییر کرده؛ برای گزارش تازه دوباره اجرا کنید.',cleared:'فضای کار پاک شد. فایل، متن یا نمونه را وارد کنید.',loading:'در حال خواندن فایل روی دستگاه…',read:'فایل خوانده شد. اکنون بررسی را اجرا کنید.',rows:'ردیف',columns:'ستون',blank:'خانه‌ی خالی',duplicates:'ردیف تکراری',field:'نام ستون',distinct:'مقدار غیرخالی یکتا',columnProfile:'وضعیت ستون‌ها',preview:'پیش‌نمایش داده',previewHint:'حداکثر ۱۰ ردیف و ۱۲ ستون نمایش داده می‌شود؛ آمار براساس کل جدول است.',changeHint:'حداکثر ۸۰ رکورد تغییرکرده نمایش داده می‌شود. گزارش JSON همه‌ی تغییرات و مقادیر خانه‌ها را دارد.',details:'تغییرات رکوردها',added:'افزوده',removed:'حذف‌شده',modified:'ویرایش‌شده',unchanged:'بدون تغییر',none:'تغییری در رکوردها نیست.',previous:'قبل',next:'بعد',value:'مقدار',record:'رکورد',fail:'خواندن فایل ممکن نیست.'}
  };
  const errors = {limit:'فایل از سقف حجم، ردیف، ستون یا خانه‌ها بزرگ‌تر است.',encoding:'فایل متنی UTF-8 لازم است.',delimiter:'جداکننده پشتیبانی نمی‌شود.',quote:'نقل‌قول نامعتبر یا متن بعد از نقل‌قول پایانی.',empty:'سطر عنوان لازم است.',header:'نام ستون‌ها باید یکتا و غیرخالی باشد.',width:'تعداد خانه‌های رکورد با عنوان‌ها یکسان نیست.',schema:'نام ستون‌ها در دو جدول یکسان نیست.',key:'نام یک ستون مشترک را برای شناسه وارد کنید.',missingKey:'شناسه‌ی خالی پیدا شد.',duplicateKey:'شناسه در این جدول تکراری است.'};
  const queryLang = new URLSearchParams(location.search).get('lang');
  let lang = queryLang === 'fa' || (!queryLang && navigator.language.startsWith('fa')) ? 'fa' : 'en';
  let result = null, table = null, notice = 'example', problem = null;
  const ids = compare ? ['before', 'after'] : ['before'];
  const revision = {before:0, after:0};
  const busy = new Set();
  // HTML textareas normalize CRLF. Keep original decoded file data until edited,
  // so a multiline quoted value compares identically in the browser and CLI.
  const fileContents = new Map();
  const t = k => labels[lang][k];
  const num = n => n.toLocaleString(lang === 'fa' ? 'fa-IR' : 'en-US');
  const elem = (tag, value, className) => {
    const el = document.createElement(tag);
    if (value !== undefined) el.textContent = value;
    if (className) el.className = className;
    return el;
  };
  function makeTable(headers, rows) {
    const wrap = elem('div', undefined, 'scroll');
    wrap.tabIndex = 0;
    const grid = elem('table');
    const head = grid.createTHead().insertRow();
    headers.forEach(name => { const th = elem('th', name); th.scope = 'col'; head.append(th); });
    const body = grid.createTBody();
    rows.forEach(row => { const tr = body.insertRow(); row.forEach(value => { tr.insertCell().textContent = value; }); });
    wrap.append(grid);
    return wrap;
  }
  function short(value) { return value.length > 180 ? value.slice(0, 179) + '…' : value; }
  function render() {
    $('download').disabled = !result;
    $('run').disabled = busy.size !== 0;
    $('status').dataset.state = problem ? 'error' : 'ok';
    $('status').textContent = problem ? (lang === 'fa' && errors[problem.code] ?
      (problem.side ? t(problem.side) + ': ' : '') + errors[problem.code] + (problem.record ? ' [' + t('record') + ' ' + num(problem.record) + ']' : '') : problem.message || t('fail')) : t(notice);
    const box = $('output');
    box.replaceChildren();
    if (!result) return;
    const counts = compare ? result.counts : {rows:result.rows, columns:result.columns.length, blank:result.blankCells, duplicates:result.duplicateRows};
    const meters = elem('div', undefined, 'kpis');
    for (const [key, value] of Object.entries(counts)) {
      const meter = elem('div', undefined, 'kpi');
      meter.append(elem('b', num(value)), elem('span', t(key)));
      meters.append(meter);
    }
    box.append(meters);
    if (!compare) {
      box.append(elem('h3', t('columnProfile'), 'section-title'), makeTable([t('field'),t('blank'),t('distinct')], result.columns.map(c => [short(c.name),num(c.blank),num(c.distinctNonblank)])));
      box.append(elem('h3', t('preview'), 'section-title'), elem('p', t('previewHint'), 'note'), makeTable(table.header.slice(0,12).map(short), table.rows.slice(0,10).map(r => r.slice(0,12).map(short))));
    } else {
      box.append(elem('h3', t('details'), 'section-title'), elem('p', t('changeHint'), 'note'));
      if (!result.changes.length) box.append(elem('p', t('none')));
      for (const change of result.changes.slice(0,80)) {
        const detail = elem('details', undefined, 'detail');
        const summary = elem('summary');
        summary.append(elem('span', t(change.kind), 'chip ' + change.kind), elem('bdi', short(change.key)));
        detail.append(summary);
        detail.addEventListener('toggle', () => {
          if (!detail.open || detail.children.length > 1) return;
          detail.append(change.fields ? makeTable([t('field'),t('previous'),t('next')], change.fields.map(f => [short(f.name),short(f.before),short(f.after)])) :
            makeTable([t('field'),t('value')],result.columns.map((name,i) => [short(name),short(change.values[i])])));
        });
        box.append(detail);
      }
    }
  }
  function reset(state) { result = null; table = null; problem = null; notice = state; render(); }
  function analyze(example = false) {
    if (busy.size) return;
    reset('dirty');
    try {
      const parsed = ids.map(id => {
        try { return E.parse(fileContents.has(id) ? fileContents.get(id) : $(id).value, $('delimiter').value); }
        catch (err) { if (compare && err instanceof E.TableError) throw new E.TableError(err.code,err.record,id); throw err; }
      });
      table = parsed[0];
      result = compare ? E.compare(table, parsed[1], $('key').value) : E.profile(table);
      notice = example ? 'example' : 'ready';
    } catch (err) { problem = err; }
    render();
  }
  function cancel(id) { revision[id]++; busy.delete(id); fileContents.delete(id); $('file-' + id).value = ''; }
  function demo() {
    ids.forEach(cancel);
    $('delimiter').value = 'auto';
    if (compare) {
      $('before').value = 'sku,item,stock\n001,Notebook,12\n002,Pen,30\n003,Folder,8\n004,Tape,4';
      $('after').value = 'sku,item,stock\n003,Folder,8\n001,Notebook,10\n004,Tape,4\n005,Marker,7';
      $('key').value = 'sku';
    } else $('before').value = 'sku,item,category,stock\n001,Notebook,Paper,12\n002,Pen,Office,30\n003,Folder,,8\n004,Tape,Office,\n002,Pen,Office,30\n005,Marker,Office,7';
    analyze(true);
  }
  function language() {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === 'fa' ? 'rtl' : 'ltr';
    document.querySelectorAll('[data-i18n]').forEach(el => { el.textContent = t(el.dataset.i18n); });
    $('language').textContent = lang === 'fa' ? 'English' : 'فارسی';
    $('title').textContent = t(mode + 'Title');
    $('description').textContent = t(mode + 'Desc');
    $('report-heading').textContent = t(mode + 'Heading');
    $('run').textContent = t(compare ? 'runCompare' : 'runProfile');
    $('version').textContent = 'v' + E.VERSION;
    document.title = 'Table Desk · ' + t(mode + 'Title');
    $('nav-' + mode).setAttribute('aria-current', 'page');
    document.querySelectorAll('nav a, a.brand').forEach(a => { a.href = a.href.split('?')[0] + '?lang=' + lang; });
    render();
  }
  for (const id of ids) {
    $(id).addEventListener('input', () => { cancel(id); reset('dirty'); });
    $('file-' + id).addEventListener('change', async event => {
      const file = event.target.files[0];
      if (!file) return;
      const current = ++revision[id];
      busy.add(id);
      fileContents.delete(id);
      $(id).value = '';
      reset('loading');
      try {
        if (file.size > E.LIMITS.bytes) throw new E.TableError('limit');
        const value = E.decode(await file.arrayBuffer());
        if (current === revision[id]) { fileContents.set(id, value); $(id).value = value; notice = 'read'; }
      } catch (err) { if (current === revision[id]) problem = err; }
      finally { if (current === revision[id]) { busy.delete(id); render(); } }
    });
  }
  $('delimiter').addEventListener('change', () => reset('dirty'));
  if (compare) $('key').addEventListener('input', () => reset('dirty'));
  $('clear').addEventListener('click', () => { ids.forEach(id => { cancel(id); $(id).value=''; }); if (compare) $('key').value=''; reset('cleared'); });
  $('demo').addEventListener('click', demo);
  $('run').addEventListener('click', () => analyze());
  $('language').addEventListener('click', () => { lang = lang === 'fa' ? 'en' : 'fa'; language(); });
  $('download').addEventListener('click', () => {
    if (!result) return;
    const link = elem('a');
    const url = URL.createObjectURL(new Blob([JSON.stringify(result,null,2) + '\n'],{type:'application/json'}));
    link.href = url; link.download = 'table-desk-' + result.kind + '.json';
    link.click(); setTimeout(() => URL.revokeObjectURL(url), 2000);
  });
  language();
  demo();
})();
