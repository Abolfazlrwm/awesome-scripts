/* Table Desk • MIT • Abolfazl_rwm. One engine for both browsers and Node. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.TableDesk = factory();
})(globalThis, function () {
  'use strict';
  const VERSION = '1.2.0';
  const LIMITS = Object.freeze({bytes: 2 * 1024 * 1024, rows: 20000, columns: 128, cells: 300000});
  const separators = Object.freeze({comma: ',', semicolon: ';', tab: '\t'});
  const messages = {
    limit: 'Input exceeds the supported file, row, column or cell limit.',
    encoding: 'Expected a UTF-8 text file.', delimiter: 'Unsupported delimiter.',
    quote: 'Invalid quotation or text after a closing quote.', empty: 'A header row is required.',
    header: 'Headers must be nonempty and unique.', width: 'The record width differs from the header.',
    schema: 'The two files must have the same column names (order may differ).',
    key: 'Select a column present in both files as the key.', missingKey: 'A record has a blank key.',
    duplicateKey: 'Keys must be unique in each file.'
  };
  class TableError extends Error {
    constructor(code, record, side) {
      super((side ? side + ': ' : '') + messages[code] + (record ? ' [record ' + record + ']' : ''));
      this.code = code;
      this.record = record || 0;
      this.side = side || '';
    }
  }
  function decode(bytes) {
    if (bytes.byteLength > LIMITS.bytes) throw new TableError('limit');
    try { return new TextDecoder('utf-8', {fatal: true}).decode(bytes); }
    catch (_) { throw new TableError('encoding'); }
  }
  function detect(text) {
    // Count supported separators only in the first nonempty logical record.
    const counts = new Map(Object.values(separators).map(s => [s, 0]));
    let quoted = false;
    for (const c of text.replace(/^[\r\n]+/, '')) {
      if (c === '"') quoted = !quoted;
      else if (!quoted && (c === '\r' || c === '\n')) break;
      else if (!quoted && counts.has(c)) counts.set(c, counts.get(c) + 1);
    }
    return [...counts].sort((a, b) => b[1] - a[1])[0][0];
  }
  function parse(text, format = 'auto') {
    if (typeof text !== 'string' || text.includes('\0')) throw new TableError('encoding');
    if (text.length > LIMITS.bytes || new TextEncoder().encode(text).length > LIMITS.bytes) throw new TableError('limit');
    text = text.replace(/^\uFEFF/, '');
    const sep = format === 'auto' ? detect(text) : Object.hasOwn(separators, format) ? separators[format] : null;
    if (!sep) throw new TableError('delimiter');
    let header, row = [], value = '', quoted = false, closed = false, started = false, cells = 0;
    const rows = [];
    const record = () => header ? rows.length + 2 : 1;
    function field() {
      row.push(value);
      if (row.length > LIMITS.columns || ++cells > LIMITS.cells) throw new TableError('limit', record());
      value = '';
      closed = false;
    }
    function finish() {
      if (!started) return;
      field();
      if (!header) {
        header = row.map(s => s.trim());
        if (header.some(s => !s) || new Set(header).size !== header.length) throw new TableError('header', 1);
      } else {
        if (row.length !== header.length) throw new TableError('width', record());
        if (rows.length === LIMITS.rows) throw new TableError('limit', record());
        rows.push(row);
      }
      row = [];
      started = false;
    }
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (quoted) {
        if (c === '"') {
          if (text[i + 1] === '"') { value += '"'; i++; }
          else { quoted = false; closed = true; }
        } else value += c;
      } else if (c === '\n' || c === '\r') {
        finish();
        if (c === '\r' && text[i + 1] === '\n') i++;
      } else if (c === sep) {
        started = true;
        field();
      } else if (closed || (c === '"' && value !== '')) {
        throw new TableError('quote', record());
      } else {
        started = true;
        if (c === '"') quoted = true;
        else value += c;
      }
    }
    if (quoted) throw new TableError('quote', record());
    finish();
    if (!header) throw new TableError('empty');
    return {header, rows, delimiter: sep};
  }
  function profile(table) {
    const {header, rows} = table;
    const seenRows = new Set();
    const columns = header.map((name, i) => {
      const unique = new Set();
      let blank = 0;
      for (const row of rows) {
        if (!row[i].trim()) blank++;
        else unique.add(row[i]);
      }
      return {name, blank, distinctNonblank: unique.size};
    });
    for (const row of rows) seenRows.add(JSON.stringify(row));
    return {schemaVersion: 1, kind: 'profile', rows: rows.length, columns,
      blankCells: columns.reduce((n, c) => n + c.blank, 0), duplicateRows: rows.length - seenRows.size};
  }
  function byKey(table, key, side) {
    const i = table.header.indexOf(key);
    if (i < 0) throw new TableError('key');
    const map = new Map();
    table.rows.forEach((row, n) => {
      if (!row[i].trim()) throw new TableError('missingKey', n + 2, side);
      if (map.has(row[i])) throw new TableError('duplicateKey', n + 2, side);
      map.set(row[i], row);
    });
    return map;
  }
  function columnOrder(before, after) {
    const order = before.header.map(name => after.header.indexOf(name));
    if (order.includes(-1) || order.length !== after.header.length) throw new TableError('schema');
    return order;
  }
  // Keep only counts in the result. Never coerce numeric-looking IDs or
  // let a strong overlap silently choose a key on the user's behalf.
  function keyCandidates(before, after) {
    const order = columnOrder(before, after);
    function inspect(rows, index) {
      const values = new Set();
      let blank = 0, duplicates = 0;
      for (const row of rows) {
        const value = row[index];
        if (!value.trim()) blank++;
        else if (values.has(value)) duplicates++;
        else values.add(value);
      }
      return {values, counts: {blank, duplicates}, valid: blank === 0 && duplicates === 0};
    }
    return before.header.map((name, i) => {
      const left = inspect(before.rows, i);
      const right = inspect(after.rows, order[i]);
      let shared = 0;
      for (const value of left.values) {
        if (right.values.has(value)) shared++;
      }
      return {name, shared, valid: left.valid && right.valid,
        before: left.counts, after: right.counts};
    }).sort((a, b) => Number(b.valid) - Number(a.valid) || b.shared - a.shared);
  }
  function compare(before, after, key) {
    const order = columnOrder(before, after);
    const old = byKey(before, key, 'before');
    const fresh = byKey(after, key, 'after');
    const changes = [];
    const counts = {added: 0, removed: 0, modified: 0, unchanged: 0};
    for (const [id, row] of old) {
      if (!fresh.has(id)) { counts.removed++; changes.push({kind: 'removed', key: id, values: row}); continue; }
      const next = fresh.get(id);
      const fields = [];
      before.header.forEach((name, i) => {
        if (row[i] !== next[order[i]]) fields.push({name, before: row[i], after: next[order[i]]});
      });
      if (fields.length) { counts.modified++; changes.push({kind: 'modified', key: id, fields}); }
      else counts.unchanged++;
    }
    for (const [id, row] of fresh) {
      if (!old.has(id)) { counts.added++; changes.push({kind: 'added', key: id, values: order.map(i => row[i])}); }
    }
    return {schemaVersion: 1, kind: 'comparison', keyColumn: key, columns: before.header, counts, changes};
  }
  return Object.freeze({VERSION, LIMITS, TableError, decode, parse, profile, keyCandidates, compare});
});
