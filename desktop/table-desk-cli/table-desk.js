#!/usr/bin/env node
'use strict';
const fs = require('node:fs');
const engine = require('../../products/table-desk/core.js');
const summary = require('../../products/table-desk/summary.js');
const HELP = `Table Desk ${engine.VERSION} — local CSV reports (Node.js 20+)
  node table-desk.js profile FILE [--delimiter auto|comma|semicolon|tab] [--out NEW.json]
  node table-desk.js compare BEFORE AFTER --key COLUMN [--fail-on-change] [--out NEW.json]
Both commands accept --delimiter and --format json|summary-html (default: json).
Use --lang en|fa with summary-html. HTML contains counts only; full JSON may contain source values.
Omit --out to write to stdout. Existing output files are never overwritten.
Exit status: 0 success, 1 differences with --fail-on-change, 2 invalid input / I/O error.`;

function load(path, format) {
  const fd = fs.openSync(path, fs.constants.O_RDONLY | (fs.constants.O_NONBLOCK || 0));
  try {
    const info = fs.fstatSync(fd);
    if (!info.isFile()) throw new Error('Expected a regular file.');
    if (info.size > engine.LIMITS.bytes) throw new engine.TableError('limit');
    const buffer = Buffer.alloc(info.size + 1);
    let n = 0;
    while (n < buffer.length) {
      const count = fs.readSync(fd, buffer, n, buffer.length - n, null);
      if (!count) break;
      n += count;
    }
    if (n !== info.size) throw new Error('File size changed while reading. Retry with a stable copy.');
    return engine.parse(engine.decode(buffer.subarray(0, n)), format);
  } finally { fs.closeSync(fd); }
}
function main(args) {
  if (args.length === 1 && ['--help', '-h'].includes(args[0])) { console.log(HELP); return 0; }
  if (args.length === 1 && args[0] === '--version') { console.log(engine.VERSION); return 0; }
  const [command, ...rest] = args;
  const files = [];
  const options = new Map();
  for (let i = 0; i < rest.length; i++) {
    const item = rest[i];
    if (item === '--') { files.push(...rest.slice(i + 1)); break; }
    if (!item.startsWith('--')) { files.push(item); continue; }
    if (options.has(item)) throw new Error(`Repeated option: ${item}`);
    if (item === '--fail-on-change') options.set(item, true);
    else if (['--key', '--out', '--delimiter', '--format', '--lang'].includes(item)) {
      if (!rest[i + 1] || rest[i + 1].startsWith('--')) throw new Error(`Missing value: ${item}`);
      options.set(item, rest[++i]);
    } else throw new Error(`Unknown option: ${item}`);
  }
  const format = options.get('--delimiter') || 'auto';
  const outputFormat = options.get('--format') || 'json';
  const language = options.get('--lang') || 'en';
  if (!['json', 'summary-html'].includes(outputFormat)) throw new Error('Expected --format json or summary-html.');
  if (!['en', 'fa'].includes(language) || (options.has('--lang') && outputFormat !== 'summary-html')) {
    throw new Error('--lang en|fa applies only to --format summary-html.');
  }
  let report;
  if (command === 'profile' && files.length === 1 && !options.has('--key') && !options.has('--fail-on-change')) {
    report = engine.profile(load(files[0], format));
  } else if (command === 'compare' && files.length === 2 && options.has('--key')) {
    report = engine.compare(load(files[0], format), load(files[1], format), options.get('--key'));
  } else throw new Error(HELP);
  const output = outputFormat === 'summary-html' ? summary.render(report, language) : JSON.stringify(report, null, 2) + '\n';
  if (options.has('--out')) fs.writeFileSync(options.get('--out'), output, {flag: 'wx', mode: 0o600});
  else process.stdout.write(output);
  return options.has('--fail-on-change') && report.changes.length ? 1 : 0;
}
if (require.main === module) {
  try { process.exitCode = main(process.argv.slice(2)); }
  catch (err) { console.error(`Table Desk: ${err.message}`); process.exitCode = 2; }
}
