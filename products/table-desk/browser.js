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
      inputs:'Inputs',demo:'Load example',source:'Input table',before:'Baseline table',after:'Updated table',choose:'Open a UTF-8 file',paste:'Or paste text',delimiter:'Delimiter',auto:'Detect from header',comma:'Comma',semicolon:'Semicolon',tab:'Tab',key:'Key column',keyHint:'Use a unique, nonempty ID in both tables.',runProfile:'Inspect table',runCompare:'Compare tables',clear:'Clear',limits:'Per file: UTF-8 · 2 MiB · 20,000 rows.',report:'REPORT',profileHeading:'Data quality',comparisonHeading:'Change summary',export:'Full JSON',brief:'Counts-only HTML',exportNote:'HTML contains totals only. Full JSON includes column names and may contain cell values.',footer:'Part of Awesome Scripts',
      checkKeys:'Check columns',pickKey:'Choose a key',eligible:'Usable columns',shared:'Shared IDs',
      keyRule:'Shared IDs are exact matches. Choose the field that actually identifies a record.',
      noKey:'No column is unique and nonblank in both tables.',noOverlap:'No shared IDs. Rows will be additions or removals.',
      picked:'Key selected. Run Compare tables to update the report.',
      issues:(blank,repeated) => `${blank} blank · ${repeated} repeated`,
      resetFilters:'Clear filters',showSpaces:'Show whitespace',exact:'IDs are compared exactly. Search also matches localized digits.',
      emptyCell:'Empty',showFull:'Show full text',showLess:'Show less',
      example:'Example data. Replace it with your own table to begin.',ready:'Report ready. Nothing was uploaded.',dirty:'Input changed. Run again to refresh the report.',cleared:'Workspace cleared. Open a file, paste text or load the example.',loading:'Reading file locally…',read:'File loaded. Run to analyze.',rows:'Rows',columns:'Columns',blank:'Blank cells',duplicates:'Duplicate rows',field:'Column',distinct:'Distinct nonblank',columnProfile:'Column profile',preview:'Data preview',previewHint:'Shown: up to 10 rows and 12 columns. Profile counts use the whole table.',find:'Find an ID or changed column',showKind:'Change type',allChanges:'All changes',pagePrev:'Previous page',pageNext:'Next page',
      reviewRange:(first,last,total) => `Showing ${first}–${last} of ${total} matching changes. Exports cover the entire report.`,noMatches:'No matching changes. Try a different ID, column or change type.',details:'Record changes',added:'Added',removed:'Removed',modified:'Modified',unchanged:'Unchanged',none:'No record changes.',previous:'Before',next:'After',value:'Value',record:'record',fail:'Unable to read this file.'},
    fa: {skip:'رفتن به فضای کار',eyebrow:'ابزارهای محلی داده',private:'● پردازش روی دستگاه',inspectNav:'بازرس',compareNav:'مقایسه',profileTitle:'بازرس CSV',comparisonTitle:'مقایسه‌ی دو جدول',profileDesc:'پیش از وارد کردن جدول، خانه‌های خالی و رکوردهای تکراری را پیدا کنید.',comparisonDesc:'حتی اگر ترتیب ردیف‌ها عوض شده باشد، ببینید کدام رکورد اضافه، حذف یا ویرایش شده است.',
      inputs:'ورودی‌ها',demo:'بارگذاری نمونه',source:'جدول ورودی',before:'جدول مبنا',after:'جدول جدید',choose:'انتخاب فایل UTF-8',paste:'یا متن را اینجا بچسبانید',delimiter:'جداکننده',auto:'تشخیص از سطر عنوان',comma:'ویرگول',semicolon:'نقطه‌ویرگول',tab:'تب',key:'ستون شناسه',keyHint:'شناسه باید در هر دو جدول یکتا و غیرخالی باشد.',runProfile:'بررسی جدول',runCompare:'مقایسه‌ی جدول‌ها',clear:'پاک کردن',limits:'هر فایل: UTF-8 · حداکثر ۲ مِبی‌بایت و ۲۰٬۰۰۰ ردیف.',report:'گزارش',profileHeading:'کیفیت داده',comparisonHeading:'خلاصه‌ی تغییرات',export:'JSON کامل',brief:'خلاصه‌ی آماری HTML',exportNote:'HTML فقط آمار کل را دارد. JSON کامل شامل نام ستون‌هاست و ممکن است مقادیر خانه‌ها را هم داشته باشد.',footer:'از مجموعه‌ی Awesome Scripts',
      checkKeys:'بررسی ستون‌ها',pickKey:'انتخاب شناسه',eligible:'ستون‌های قابل انتخاب',shared:'شناسهٔ مشترک',
      keyRule:'شناسه‌های مشترک دقیقاً یکسان‌اند. ستونی را انتخاب کنید که هویت هر رکورد را مشخص می‌کند.',
      noKey:'هیچ ستونی در هر دو جدول هم یکتا و هم بدون خانهٔ خالی نیست.',noOverlap:'شناسهٔ مشترکی نیست. رکوردها فقط افزوده یا حذف می‌شوند.',
      picked:'شناسه انتخاب شد. برای به‌روزرسانی گزارش، جدول‌ها را مقایسه کنید.',
      issues:(blank,repeated) => `${blank} خالی · ${repeated} تکراری`,
      resetFilters:'پاک کردن فیلترها',showSpaces:'نمایش فاصله‌ها',exact:'شناسه‌ها دقیق مقایسه می‌شوند. جست‌وجو ارقام فارسی، عربی و لاتین را هم پیدا می‌کند.',
      emptyCell:'خالی',showFull:'نمایش متن کامل',showLess:'نمایش کمتر',
      example:'داده‌ی نمونه است؛ برای شروع، جدول خودتان را جایگزین کنید.',ready:'گزارش آماده است. فایلی آپلود نشد.',dirty:'ورودی تغییر کرده؛ برای گزارش تازه دوباره اجرا کنید.',cleared:'فضای کار پاک شد. فایل، متن یا نمونه را وارد کنید.',loading:'در حال خواندن فایل روی دستگاه…',read:'فایل خوانده شد. اکنون بررسی را اجرا کنید.',rows:'ردیف',columns:'ستون',blank:'خانه‌ی خالی',duplicates:'ردیف تکراری',field:'نام ستون',distinct:'مقدار غیرخالی یکتا',columnProfile:'وضعیت ستون‌ها',preview:'پیش‌نمایش داده',previewHint:'حداکثر ۱۰ ردیف و ۱۲ ستون نمایش داده می‌شود؛ آمار براساس کل جدول است.',find:'جست‌وجو در شناسه یا نام ستون ویرایش‌شده',showKind:'نوع تغییر',allChanges:'همه‌ی تغییرات',pagePrev:'صفحه‌ی قبل',pageNext:'صفحه‌ی بعد',
      reviewRange:(first,last,total) => `نمایش ${first} تا ${last} از ${total} تغییر منطبق. خروجی‌ها شامل کل گزارش هستند.`,noMatches:'تغییر منطبقی نیست؛ شناسه، ستون یا نوع تغییر را عوض کنید.',details:'تغییرات رکوردها',added:'افزوده',removed:'حذف‌شده',modified:'ویرایش‌شده',unchanged:'بدون تغییر',none:'تغییری در رکوردها نیست.',previous:'قبل',next:'بعد',value:'مقدار',record:'رکورد',fail:'خواندن فایل ممکن نیست.'}
  };
  const errors = {limit:'فایل از سقف حجم، ردیف، ستون یا خانه‌ها بزرگ‌تر است.',encoding:'فایل متنی UTF-8 لازم است.',delimiter:'جداکننده پشتیبانی نمی‌شود.',quote:'نقل‌قول نامعتبر یا متن بعد از نقل‌قول پایانی.',empty:'سطر عنوان لازم است.',header:'نام ستون‌ها باید یکتا و غیرخالی باشد.',width:'تعداد خانه‌های رکورد با عنوان‌ها یکسان نیست.',schema:'نام ستون‌ها در دو جدول یکسان نیست.',key:'نام یک ستون مشترک را برای شناسه وارد کنید.',missingKey:'شناسه‌ی خالی پیدا شد.',duplicateKey:'شناسه در این جدول تکراری است.'};
  const queryLang = new URLSearchParams(location.search).get('lang');
  let lang = queryLang === 'fa' || (!queryLang && navigator.language.startsWith('fa')) ? 'fa' : 'en';
  let result = null, table = null, notice = 'example', problem = null;
  const PAGE_SIZE = 25;
  let reviewPage = 0;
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
  // The inspector shares this bundle but has no comparison controls.
  let candidates = null;
  function localButton(id, label, className) {
    const button = elem('button', t(label), className);
    button.type = 'button';
    button.id = id;
    button.dataset.i18n = label;
    return button;
  }
  function mountComparisonControls() {
    const heading = elem('div', undefined, 'key-heading');
    const label = document.querySelector('label[for="key"]');
    label.before(heading);
    const check = localButton('check-keys', 'checkKeys', 'link');
    check.setAttribute('aria-controls', 'key-advisor');
    check.setAttribute('aria-expanded', 'false');
    check.addEventListener('click', checkKeys);
    heading.append(label, check);
    const advisor = elem('section', undefined, 'key-advisor');
    advisor.id = 'key-advisor';
    advisor.hidden = true;
    advisor.setAttribute('aria-labelledby', 'key-title');
    $('key-hint').after(advisor);

    const toolbar = elem('div', undefined, 'review-options');
    const labelSpaces = elem('label');
    const show = elem('input');
    show.type = 'checkbox';
    show.id = 'show-spaces';
    show.addEventListener('change', () => renderReview(true));
    const caption = elem('span');
    caption.dataset.i18n = 'showSpaces';
    labelSpaces.append(show, caption);
    const clean = localButton('reset-filters', 'resetFilters', 'link');
    clean.addEventListener('click', () => {
      $('review-query').value = '';
      $('review-kind').value = 'all';
      reviewPage = 0;
      renderReview();
      $('review-query').focus();
    });
    toolbar.append(labelSpaces, clean);
    const hint = elem('small', undefined, 'search-note');
    hint.id = 'search-note';
    hint.dataset.i18n = 'exact';
    $('review-query').setAttribute('aria-describedby', hint.id);
    $('review-count').before(hint, toolbar);
  }
  function parseInputs() {
    return ids.map(id => {
      const value = fileContents.has(id) ? fileContents.get(id) : $(id).value;
      try { return E.parse(value, $('delimiter').value); }
      catch (err) {
        if (compare && err instanceof E.TableError) throw new E.TableError(err.code, err.record, id);
        throw err;
      }
    });
  }
  function checkKeys() {
    if (busy.size) return;
    if (candidates) {
      candidates = null;
      renderKeys();
      return;
    }
    try {
      const [before, after] = parseInputs();
      candidates = E.keyCandidates(before, after);
      renderKeys();
      $('key-title').focus();
    } catch (err) {
      reset('dirty');
      problem = err;
      render();
    }
  }
  function renderKeys() {
    const box = $('key-advisor');
    box.replaceChildren();
    box.hidden = !candidates;
    $('check-keys').disabled = busy.size !== 0;
    $('check-keys').setAttribute('aria-expanded', String(Boolean(candidates)));
    if (!candidates) return;
    const usable = candidates.filter(c => c.valid);
    const title = elem('h3', t('pickKey'));
    title.id = 'key-title';
    title.tabIndex = -1;
    const count = elem('strong', t('eligible') + ': ' + num(usable.length));
    const explanation = !usable.length ? 'noKey' : usable[0].shared ? 'keyRule' : 'noOverlap';
    const options = elem('div', undefined, 'key-options');
    options.tabIndex = 0;
    for (const candidate of candidates) {
      const card = elem(candidate.valid ? 'button' : 'div', undefined, 'key-option');
      card.append(elem('bdi', short(candidate.name)));
      if (candidate.valid) {
        card.type = 'button';
        card.append(elem('span', t('shared') + ': ' + num(candidate.shared), 'key-score'));
        card.addEventListener('click', () => {
          $('key').value = candidate.name;
          reset('picked');
          $('run').focus();
        });
      } else {
        for (const side of ids) {
          const {blank, duplicates} = candidate[side];
          if (blank || duplicates) {
            card.append(elem('span', t(side) + ': ' + t('issues')(num(blank), num(duplicates))));
          }
        }
      }
      options.append(card);
    }
    box.append(title, count, elem('p', t(explanation)), options);
  }
  // Search is forgiving; the join and the two exports always use literal values.
  function searchText(text) {
    return text.toLowerCase().replace(/[٠-٩۰-۹]/gu,
      digit => String('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹'.indexOf(digit) % 10));
  }
  function renderValue(cell, value) {
    const show = $('show-spaces').checked;
    cell.dir = 'auto';
    if (show && !value) {
      cell.append(elem('span', t('emptyCell'), 'empty-cell'));
      return;
    }
    const display = part => show ? part.replace(/ /g, '·').replace(/\t/g, '⇥')
      .replace(/\r/g, '␍').replace(/\n/g, '␊') : part;
    const preview = elem('span', display(short(value)), 'literal');
    cell.append(preview);
    if (value.length <= 180) return;
    const expand = elem('button', t('showFull'), 'link full-value');
    expand.type = 'button';
    expand.setAttribute('aria-expanded', 'false');
    expand.addEventListener('click', () => {
      const open = expand.getAttribute('aria-expanded') === 'false';
      preview.textContent = display(open ? value : short(value));
      expand.textContent = t(open ? 'showLess' : 'showFull');
      expand.setAttribute('aria-expanded', String(open));
    });
    cell.append(expand);
  }
  function makeTable(headers, rows, details = false) {
    const wrap = elem('div', undefined, 'scroll');
    wrap.tabIndex = 0;
    const grid = elem('table');
    const head = grid.createTHead().insertRow();
    headers.forEach(name => { const th = elem('th', name); th.scope = 'col'; head.append(th); });
    const body = grid.createTBody();
    rows.forEach(row => {
      const tr = body.insertRow();
      row.forEach(value => {
        const cell = tr.insertCell();
        if (details) renderValue(cell, value);
        else cell.textContent = value;
      });
    });
    wrap.append(grid);
    return wrap;
  }
  function short(value) { return value.length > 180 ? value.slice(0, 179) + '…' : value; }
  function render() {
    $('download').disabled = !result;
    $('brief').disabled = !result;
    if (compare) {
      $('review').hidden = !result;
      renderKeys();
    }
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
      renderReview(true);
    }
  }
  function renderReview(keepOpen = false) {
    if (!result || !compare) return;
    const query = searchText($('review-query').value.trim());
    const kind = $('review-kind').value;
    $('reset-filters').hidden = !query && kind === 'all';
    const matches = result.changes.filter(change => {
      if (kind !== 'all' && kind !== change.kind) return false;
      return !query || searchText(change.key).includes(query) ||
        (change.fields && change.fields.some(field => searchText(field.name).includes(query)));
    });
    const pages = Math.ceil(matches.length / PAGE_SIZE);
    reviewPage = Math.max(0, Math.min(reviewPage, pages - 1));
    const begin = PAGE_SIZE * reviewPage;
    const end = Math.min(begin + PAGE_SIZE, matches.length);
    $('review-count').textContent = matches.length ? t('reviewRange')(num(begin + 1), num(end), num(matches.length)) :
      (result.changes.length ? t('noMatches') : t('none'));
    $('pager').hidden = pages <= 1;
    $('page-prev').disabled = reviewPage === 0;
    $('page-next').disabled = reviewPage + 1 >= pages;
    const list = $('review-list');
    const expanded = keepOpen ? Array.from(list.children, row => row.open) : [];
    list.replaceChildren();
    for (const change of matches.slice(begin, end)) {
      const detail = elem('details', undefined, 'detail');
      const summary = elem('summary');
      summary.append(elem('span', t(change.kind), 'chip ' + change.kind), elem('bdi', short(change.key)));
      detail.append(summary);
      detail.addEventListener('toggle', () => {
        if (!detail.isConnected || !detail.open || detail.children.length > 1) return;
        detail.append(change.fields ? makeTable([t('field'),t('previous'),t('next')], change.fields.map(f => [f.name, f.before, f.after]), true) :
          makeTable([t('field'),t('value')],result.columns.map((name,i) => [name, change.values[i]]), true));
      });
      detail.open = expanded[list.childElementCount] || false;
      list.append(detail);
    }
  }
  function reset(state) {
    result = null; table = null; problem = null; notice = state;
    if (compare) {
      candidates = null;
      $('show-spaces').checked = false;
      reviewPage = 0;
      $('review-query').value = '';
      $('review-kind').value = 'all';
      $('review-list').replaceChildren();
      $('review-count').textContent = '';
    }
    render();
  }
  function analyze(example = false) {
    if (busy.size) return;
    reset('dirty');
    try {
      const parsed = parseInputs();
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
  function saveReport(summaryOnly) {
    if (!result) return;
    const content = summaryOnly ? globalThis.TableDeskSummary.render(result, lang) : JSON.stringify(result,null,2) + '\n';
    const type = summaryOnly ? 'text/html;charset=utf-8' : 'application/json';
    const link = elem('a');
    const url = URL.createObjectURL(new Blob([content], {type}));
    link.href = url;
    link.download = 'table-desk-' + result.kind + (summaryOnly ? '-summary-' + lang + '.html' : '.json');
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  }
  $('download').addEventListener('click', () => saveReport(false));
  $('brief').addEventListener('click', () => saveReport(true));
  if (compare) {
    mountComparisonControls();
    function updateFilter() { reviewPage = 0; renderReview(); }
    $('review-query').addEventListener('input', updateFilter);
    $('review-kind').addEventListener('change', updateFilter);
    $('page-prev').addEventListener('click', () => { reviewPage--; renderReview(); });
    $('page-next').addEventListener('click', () => { reviewPage++; renderReview(); });
  }
  language();
  demo();
})();
