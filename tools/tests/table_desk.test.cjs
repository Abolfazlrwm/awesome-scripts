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
