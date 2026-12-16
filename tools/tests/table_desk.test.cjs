const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { spawnSync } = require('node:child_process');
const E = require('../../products/table-desk/core.js');
const cli = path.resolve(__dirname, '../../desktop/table-desk-cli/table-desk.js');

function fails(fn, code) { assert.throws(fn, e => e instanceof E.TableError && e.code === code); }

test('UTF-8 BOM, Persian text, quotes, CRLF and embedded newline are preserved', () => {
  const t = E.parse('\ufeffid,name,notes\r\n001,سارا,"line 1\r\nline 2, with ""quotes"""\r\n');
  assert.deepEqual(t.header, ['id','name','notes']);
  assert.deepEqual(t.rows, [['001','سارا','line 1\r\nline 2, with "quotes"']]);
});
test('auto delimiter ignores quoted separators, and manual tab works', () => {
  assert.deepEqual(E.parse('\n"a,b";c\n1;2').header, ['a,b','c']);
  assert.deepEqual(E.parse('a\tb\n1\t2','tab').rows, [['1','2']]);
  assert.equal(E.parse('a,b\n"",z').rows[0][0], '');
  assert.deepEqual(E.parse('single\n\n""\ntext\n').rows, [[''],['text']]);
});
test('bad quoting, missing header, duplicate labels, and ragged records fail with context', () => {
  for (const [src, code] of [['','empty'], ['a,','header'], ['a, a','header'], ['a,b\n1','width'],
      ['a\n"x','quote'], ['a\nx"y','quote'], ['a\n"x"x','quote']]) fails(() => E.parse(src), code);
  assert.throws(() => E.parse('a,b\n"1\n2",x\ny'), e => e.record === 3);
  fails(() => E.parse('x','valueOf'), 'delimiter');
});
test('reject invalid encoding and enforce byte, row, column and aggregate cell budgets', () => {
  fails(() => E.decode(new Uint8Array([0xff,0xfe])), 'encoding');
  fails(() => E.parse('a\0b'), 'encoding');
  fails(() => E.parse('س'.repeat(E.LIMITS.bytes / 2 + 1)), 'limit');
  fails(() => E.parse(Array.from({length:E.LIMITS.columns+1},(_,i) => 'c'+i).join(',')), 'limit');
  fails(() => E.parse('h\n' + 'a\n'.repeat(E.LIMITS.rows+1)), 'limit');
  const header = Array.from({length:100},(_,i) => 'c'+i).join(',');
  fails(() => E.parse(header + '\n' + (','.repeat(99)+'\n').repeat(3000)), 'limit');
});
test('profile counts whitespace-only blanks and identical full records', () => {
  const p = E.profile(E.parse('id,v\n001,\n001,\n1,  \n2,9'));
  assert.equal(p.rows, 4); assert.equal(p.blankCells, 3); assert.equal(p.duplicateRows, 1);
  assert.deepEqual(p.columns.map(c => c.distinctNonblank), [3,1]);
  assert.equal(E.profile(E.parse('id,v')).rows, 0);
});
test('comparison joins by exact ID, aligns named columns, counts each record once', () => {
  const a = E.parse('id,n,v\n001,A,1\n1,B,2\n2,C,3');
  const b = E.parse('v,id,n\n2,1,B\n8,001,A2\n0,003,D');
  const diff = E.compare(a,b,'id');
  assert.deepEqual(diff.counts,{added:1,removed:1,modified:1,unchanged:1});
  assert.deepEqual(diff.changes, [
    {kind:'modified',key:'001',fields:[{name:'n',before:'A',after:'A2'},{name:'v',before:'1',after:'8'}]},
    {kind:'removed',key:'2',values:['2','C','3']}, {kind:'added',key:'003',values:['003','D','0']}
  ]);
});
test('blank or duplicate keys, missing columns and schema drift never produce a partial diff', () => {
  const t = E.parse('id,n\n1,a');
  for (const [src, key, code] of [['id,n\n ,a','id','missingKey'],['id,n\n1,a\n1,b','id','duplicateKey'],
      ['id,n','other','key'], ['id,m','id','schema']]) fails(() => E.compare(t,E.parse(src),key),code);
});
test('empty tables and arbitrary column names are data, not object properties', () => {
  const t = E.parse('__proto__,constructor\n__proto__,001');
  assert.equal(E.compare(t,t,'__proto__').counts.unchanged,1);
  assert.equal(E.compare(E.parse('id'),E.parse('id'),'id').changes.length,0);
});
test('CLI matches engine, protects output files, and exposes distinct automation exit codes', t => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'table-desk-'));
  t.after(() => fs.rmSync(dir, {recursive:true,force:true}));
  const a = path.join(dir,'a.csv'), b = path.join(dir,'b.csv'), report = path.join(dir,'out.json');
  fs.writeFileSync(a,'id,value\n001,سارا'); fs.writeFileSync(b,'id,value\n001,تارا');
  const run = args => spawnSync(process.execPath,[cli,...args],{encoding:'utf8'});
  assert.deepEqual(JSON.parse(run(['profile',a]).stdout),E.profile(E.parse(fs.readFileSync(a,'utf8'))));
  const changed = run(['compare',a,b,'--key','id','--fail-on-change','--out',report]);
  assert.equal(changed.status,1); assert.equal(JSON.parse(fs.readFileSync(report)).counts.modified,1);
  assert.equal(run(['compare',a,a,'--key','id','--fail-on-change']).status,0);
  assert.equal(run(['profile',a,'--out',a]).status,2); assert.equal(fs.readFileSync(a,'utf8'),'id,value\n001,سارا');
  assert.equal(run(['compare',a,b]).status,2); assert.equal(run(['profile',dir]).status,2);
  assert.equal(run(['profile',a,'--out']).status,2); assert.equal(run(['profile',a,'--unknown']).status,2);
});

const brief = require('../../products/table-desk/summary.js');

test('counts-only profile is identical for unrelated source labels and values with equal metrics', () => {
  const privateProfile = E.profile(E.parse('customer_secret,private_balance\nconfidential-a,42\nconfidential-a,42\nconfidential-b,'));
  const other = E.profile(E.parse('fruit,color\napple,green\napple,green\npear,'));
  for (const lang of ['en', 'fa']) {
    const html = brief.render(privateProfile, lang);
    assert.equal(html, brief.render(other, lang));
    assert.doesNotMatch(html, /customer_secret|private_balance|confidential-|\b42\b/);
    assert.match(html, /@media print/);
    assert.doesNotMatch(html, /<script\b|https?:\/\/|data-src=/i);
  }
});

test('comparison summary uses complete base/update record totals without touching changes or column names', () => {
  const report = {schemaVersion:1, kind:'comparison', counts:{added:4,removed:1,modified:2,unchanged:5},
    get changes() { throw Error('The summary must not access individual changes'); },
    get keyColumn() { throw Error('The summary must not access the key column'); }};
  const html = brief.render(report, 'en');
  for (const [label, value] of [['Baseline rows',8],['Updated rows',11],['Changed records',7],['Unchanged records',5]]) {
    assert.ok(html.includes(`<b>${value}</b><span>${label}</span>`));
  }
  assert.match(brief.render(report, 'fa'), /lang="fa" dir="rtl"/);
});

test('invalid versions, languages and nonnumeric report counts are rejected rather than rendered', () => {
  const report = E.profile(E.parse('a\n1'));
  for (const value of [-1, NaN, 'secret', Infinity, 0.5]) {
    assert.throws(() => brief.render({...report, rows:value}), /count/);
  }
  assert.throws(() => brief.render({...report, schemaVersion:2}), /report/);
  assert.throws(() => brief.render(report,'unknown'), /language/);
});

test('CLI summary and JSON coexist; diff exit codes and exclusive file writes are unchanged', t => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(),'table-brief-'));
  t.after(() => fs.rmSync(dir,{recursive:true,force:true}));
  const a = path.join(dir,'private-a.csv'), b = path.join(dir,'private-b.csv');
  const out = path.join(dir,'summary.html');
  fs.writeFileSync(a,'private_id,private_value\nsecret-key,one');
  fs.writeFileSync(b,'private_id,private_value\nsecret-key,two');
  const run = args => spawnSync(process.execPath,[cli,...args],{encoding:'utf8'});
  const args = ['compare',a,b,'--key','private_id'];
  const original = JSON.parse(run(args).stdout);
  assert.equal(original.schemaVersion,1);
  const html = brief.render(original,'fa');
  const flags = [...args,'--format','summary-html','--lang','fa','--fail-on-change'];
  const stdout = run(flags);
  assert.equal(stdout.status,1); assert.equal(stdout.stdout,html);
  assert.doesNotMatch(html,/private_id|private_value|secret-key|private-a\.csv/);
  assert.equal(run([...flags,'--out',out]).status,1);
  assert.equal(run([...flags,'--out',out]).status,2);
  assert.equal(fs.readFileSync(out,'utf8'),html);
  assert.equal(run(['profile',a,'--lang','fa']).status,2);
  assert.equal(run(['profile',a,'--format','csv']).status,2);
  assert.equal(run(['profile',a,'--format','summary-html','--lang','de']).status,2);
});


test('published sample briefs match live engine output for the included CSV fixtures', () => {
  const folder = path.resolve(__dirname, '../../products/table-desk');
  const load = filename => E.parse(fs.readFileSync(path.join(folder, filename), 'utf8'));
  const report = E.compare(load('before.csv'), load('after.csv'), 'sku');
  for (const lang of ['en','fa']) {
    const saved = fs.readFileSync(path.join(folder, `example-summary-${lang}.html`), 'utf8');
    assert.equal(saved.replace(/\r\n/g, '\n'), brief.render(report, lang));
  }
});

test('key check counts blanks, repeated occurrences and exact overlap by column name', () => {
  const a = E.parse('code,label,area\n001,A,East\n002,A,\n003,A,East\n004,B,South');
  const b = E.parse('label,area,code\nA,North,003\nB,East,001\nC,East,002\nB, ,1');
  assert.deepEqual(E.keyCandidates(a, b), [
    {name: 'code', shared: 3, valid: true,
      before: {blank: 0, duplicates: 0}, after: {blank: 0, duplicates: 0}},
    {name: 'label', shared: 2, valid: false,
      before: {blank: 0, duplicates: 2}, after: {blank: 0, duplicates: 1}},
    {name: 'area', shared: 1, valid: false,
      before: {blank: 1, duplicates: 1}, after: {blank: 1, duplicates: 1}},
  ]);
  assert.equal(E.compare(a, b, 'code').counts.added, 1);
  fails(() => E.compare(a, b, 'label'), 'duplicateKey');
});

test('key candidates favor usable overlap without guessing or normalizing literal IDs', () => {
  const a = E.parse('tag,id,sku,ref\nA,۱,01,1\nA,۲,02,2');
  const b = E.parse('sku,ref,id,tag\n01,1,1,A\n02,2,2,A');
  const checks = E.keyCandidates(a, b);
  assert.deepEqual(checks.map(c => [c.name,c.shared,c.valid]), [
    ['sku',2,true],['ref',2,true],['id',0,true],['tag',1,false],
  ]);
  assert.deepEqual(a.header, ['tag','id','sku','ref']);
  assert.equal(E.compare(a, b, 'id').counts.added, 2);
  assert.equal(E.compare(a, b, 'id').counts.removed, 2);
});

test('key check has the same schema rules as compare, including empty tables', () => {
  const a = E.parse('__proto__,id');
  const b = E.parse('id,__proto__\nprivate-value,first');
  const result = E.keyCandidates(a, b);
  assert.ok(result.every(c => c.valid && c.shared === 0));
  assert.equal(JSON.stringify(result).includes('private-value'), false);
  fails(() => E.keyCandidates(a, E.parse('id,other')), 'schema');
  fails(() => E.keyCandidates(b, E.parse('id')), 'schema');
});
