#!/usr/bin/env python3
"""Browser acceptance checks. Run after pip install playwright and playwright install chromium."""
import argparse
import csv
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def check_showcase(page, checkout):
    """Check the hosted-only page against the actual inventory fixtures."""
    product = checkout / 'products/table-desk'
    snapshots = []
    for filename in ('before.csv', 'after.csv'):
        with (product / filename).open(encoding='utf-8', newline='') as handle:
            snapshots.append({row['sku']: row['stock'] for row in csv.DictReader(handle)})
    before, after = snapshots
    expected = {sku for sku in before.keys() | after.keys() if before.get(sku) != after.get(sku)}
    page.goto((product / 'index.html').as_uri())
    for lang in ('en', 'fa'):
        page.locator(f'nav a[href="#{lang}"]').click()
        active = page.locator(f'main > section#{lang}')
        expect(active).to_be_visible()
        expect(page.locator('main > section:visible')).to_have_count(1)
        rows = active.locator('tbody tr').evaluate_all('(rows) => rows.map(r => Array.from(r.cells, c => c.textContent))')
        assert {row[0] for row in rows} == expected
        for sku, _, previous, updated in rows:
            assert (previous, updated) == (before.get(sku, '—'), after.get(sku, '—'))
        for width in (360, 1280):
            page.set_viewport_size({'width': width, 'height': 830})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Showcase overflows'
        for suffix in ('.zip', '.zip.sha256'):
            expect(active.locator(f'a[href$="{suffix}"]')).to_have_count(1)
    page.locator('#fa .hero .primary').click()
    expect(page.locator('html')).to_have_attribute('lang', 'fa')
    expect(page.locator('#download')).to_be_enabled()
    print('PASS: bilingual product overview, published links, mobile layout and inventory example')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT, help='Checkout or extracted standalone package')
    parser.add_argument('--channel', help='Installed Chromium channel, e.g. msedge')
    parser.add_argument('--capture', action='store_true', help='Refresh the two gallery preview images')
    parser.add_argument('--showcase-root', type=Path, help='Also test the hosted product page from this checkout')
    args = parser.parse_args()
    root = args.root.resolve()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, channel=args.channel)
        context = browser.new_context(viewport={'width': 1280, 'height': 830}, locale='en-US', accept_downloads=True)
        page = context.new_page()
        external = []
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('request', lambda request: external.append(request.url) if urlsplit(request.url).scheme in ('http', 'https') else None)
        for tool in ('inspector', 'compare'):
            folder = root / 'web' / f'table-desk-{tool}'
            page.goto((folder / 'index.html').as_uri())
            expect(page.locator('#download')).to_be_enabled()
            metrics = page.locator('.kpi b').all_text_contents()
            assert metrics == (['6', '4', '2', '1'] if tool == 'inspector' else ['1', '1', '1', '2']), metrics
            if args.capture:
                out = folder / 'docs' / 'preview.png'
                out.parent.mkdir(exist_ok=True)
                page.screenshot(path=out, animations='disabled')
            with page.expect_download() as download:
                page.locator('#download').click()
            report = json.loads(Path(download.value.path()).read_text(encoding='utf-8'))
            if tool == 'inspector':
                assert report['rows'] == 6 and report['duplicateRows'] == 1
                page.locator('#file-before').set_input_files({'name': 'fixture.csv', 'mimeType': 'text/csv', 'buffer': 'id,name\n001,سارا'.encode()})
                expect(page.locator('#before')).to_have_value('id,name\n001,سارا')
                expect(page.locator('#download')).to_be_disabled()
                page.locator('#run').click()
                expect(page.locator('.kpi b').first).to_have_text('1')
            else:
                assert report['counts']['modified'] == 1 and len(report['changes']) == 3
                page.locator('details summary').first.click()
                expect(page.locator('details[open] table')).to_be_visible()
                # A file input must retain embedded CRLF values even though a
                # textarea displays normalized newlines. The CLI uses exact values.
                for side, content in [('before', b'sku,n\r\n001,"a\r\nb"'), ('after', b'sku,n\n001,"a\nb"')]:
                    page.locator('#file-' + side).set_input_files({
                        'name': side + '.csv', 'mimeType': 'text/csv', 'buffer': content,
                    })
                    expect(page.locator('#' + side)).to_have_value('sku,n\n001,"a\nb"')
                page.locator('#run').click()
                expect(page.locator('.kpi b').nth(2)).to_have_text('1')
                page.locator('#key').fill('not-a-column')
                page.locator('#run').click()
                expect(page.locator('#status')).to_have_attribute('data-state', 'error')
            page.locator('#before').fill('id,value\n1')
            page.locator('#run').click()
            expect(page.locator('#status')).to_have_attribute('data-state', 'error')
            expect(page.locator('#download')).to_be_disabled()
            page.locator('#clear').click()
            expect(page.locator('#before')).to_have_value('')
            page.locator('#demo').click()
            page.locator('#language').click()
            expect(page.locator('html')).to_have_attribute('dir', 'rtl')
            page.set_viewport_size({'width': 360, 'height': 800})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Mobile viewport overflows'
            expect(page.locator('#run')).to_be_visible()
            page.set_viewport_size({'width': 1280, 'height': 830})
        if args.showcase_root:
            check_showcase(page, args.showcase_root.resolve())
        assert not errors, errors
        assert not external, 'Offline product attempted an HTTP request'
        browser.close()
    print('PASS: local launch, sample reports, file input, validation, JSON downloads, reset, RTL and mobile for both tools')


if __name__ == '__main__':
    main()
