#!/usr/bin/env python3
"""Build only Table Desk, not the full archive. Stdlib, deterministic, no network."""
import argparse
import hashlib
import io
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    'LICENSE',
    'products/table-desk/README.md', 'products/table-desk/core.js',
    'products/table-desk/app.css', 'products/table-desk/browser.js', 'products/table-desk/summary.js',
    'products/table-desk/before.csv', 'products/table-desk/after.csv',
    'products/table-desk/example-summary-en.html', 'products/table-desk/example-summary-fa.html',
    'web/table-desk-inspector/index.html', 'web/table-desk-inspector/README.md',
    'web/table-desk-inspector/docs/preview.png', 'web/table-desk-compare/index.html',
    'web/table-desk-compare/README.md', 'web/table-desk-compare/docs/preview.png',
    'desktop/table-desk-cli/table-desk.js', 'desktop/table-desk-cli/README.md',
)
START = '''Table Desk | میز داده

Extract this whole archive before opening either page. No install or server is required.
  Inspect:   web/table-desk-inspector/index.html
  Compare:   web/table-desk-compare/index.html
  Guide:     products/table-desk/README.md
  Sample:    products/table-desk/example-summary-en.html (or example-summary-fa.html)
  Share:     choose Counts-only HTML in either tool for a printable numeric brief.

For an offline CLI demo, run from this directory with Node.js 20+:
  node desktop/table-desk-cli/table-desk.js compare products/table-desk/before.csv products/table-desk/after.csv --key sku

پوشه‌ی فشرده را کامل استخراج کنید و سپس یکی از دو صفحه را باز کنید.
برای زبان فارسی، دکمه‌ی «فارسی» را بزنید. داده‌ی نمونه برای هر دو ابزار آماده است.

MIT · Abolfazl / @Abolfazl_rwm
'''


def build(root=ROOT):
    core = (root / 'products/table-desk/core.js').read_text(encoding='utf-8')
    match = re.search(r"const VERSION = '(\d+\.\d+\.\d+)';", core)
    if not match:
        raise ValueError('Missing product version')
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w') as archive:
        for name in sorted((*FILES, 'START-HERE.txt')):
            if name == 'START-HERE.txt':
                content = START.encode('utf-8')
            else:
                content = (root / name).read_bytes()
                if not name.endswith('.png'):
                    content = content.replace(b'\r\n', b'\n')
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return 'table-desk-v' + match[1] + '.zip', stream.getvalue()


def create_or_verify(path, content):
    try:
        with path.open('xb') as handle:
            handle.write(content)
    except FileExistsError:
        if path.read_bytes() != content:
            raise SystemExit(f'Refusing to overwrite different artifact: {path}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    name, content = build()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    checksum = hashlib.sha256(content).hexdigest()
    create_or_verify(args.output_dir / name, content)
    create_or_verify(args.output_dir / (name + '.sha256'), f'{checksum}  {name}\n'.encode())
    print(f'{name}: {len(content):,} bytes; SHA-256 {checksum}')


if __name__ == '__main__':
    main()
