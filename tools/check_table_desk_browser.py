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


def check_full_review(page, root):
    """Reach the last change past the former limit and export the unfiltered totals."""
    page.goto((root / 'web/table-desk-compare/index.html').as_uri())
    header = 'private-id,private-stock\n'
    before = header + '\n'.join(f'key-{i:03},private-old' for i in range(103))
    after = header + '\n'.join(f'key-{i:03},private-new' for i in range(102)) + '\nnew-item,private-new'
    page.locator('#before').fill(before)
    page.locator('#after').fill(after)
    page.locator('#key').fill('private-id')
    page.locator('#run').click()
    expect(page.locator('#review-count')).to_contain_text('1–25 of 104')
    for _ in range(4):
        page.locator('#page-next').click()
    expect(page.locator('#review-count')).to_contain_text('101–104 of 104')
    expect(page.locator('#page-next')).to_be_disabled()
    page.locator('#page-prev').click()
    expect(page.locator('#review-count')).to_contain_text('76–100 of 104')
    page.locator('#review-kind').select_option('modified')
    expect(page.locator('#review-count')).to_contain_text('1–25 of 102')
    page.locator('#review-query').fill('PRIVATE-stock')
    expect(page.locator('#review-count')).to_contain_text('1–25 of 102')
    page.locator('#review-query').fill('KEY-101')
    expect(page.locator('#review-list details')).to_have_count(1)
    expect(page.locator('#review-list summary')).to_contain_text('key-101')
    page.locator('#review-kind').select_option('removed')
    expect(page.locator('#review-count')).to_contain_text('No matching changes')
    expect(page.locator('#review-list details')).to_have_count(0)
    page.locator('#language').click()
    with page.expect_download() as download:
        page.locator('#brief').click()
    exported = download.value
    assert exported.suggested_filename == 'table-desk-comparison-summary-fa.html'
    source = Path(exported.path()).read_text(encoding='utf-8')
    assert 'private-' not in source and 'key-101' not in source and 'new-item' not in source
    assert '<script' not in source and 'lang="fa" dir="rtl"' in source
    summary_page = page.context.new_page()
    summary_page.set_content(source)
    expect(summary_page.locator('html')).to_have_attribute('dir', 'rtl')
    expect(summary_page.locator('article b').nth(0)).to_have_text('۱۰۳')
    expect(summary_page.locator('article b').nth(2)).to_have_text('۱۰۴')
    summary_page.emulate_media(media='print')
    expect(summary_page.locator('table tbody tr')).to_have_count(4)
    summary_page.close()
    page.locator('#before').fill('id,name')
    expect(page.locator('#brief')).to_be_disabled()
    expect(page.locator('#download')).to_be_disabled()
    expect(page.locator('#review')).to_be_hidden()
    print('PASS: page boundaries, key/field search, filters, unfiltered private-count export and RTL print layout')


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
                with page.expect_download() as numeric_download:
                    page.locator('#brief').click()
                numeric_source = Path(numeric_download.value.path()).read_text(encoding='utf-8')
                assert 'Notebook' not in numeric_source and 'sku' not in numeric_source
                assert '<b>6</b><span>Data rows</span>' in numeric_source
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
        check_full_review(page, root)
        assert not errors, errors
        assert not external, 'Offline product attempted an HTTP request'
        browser.close()
    print('PASS: local launch, sample reports, file input, validation, JSON downloads, reset, RTL and mobile for both tools')


if __name__ == '__main__':
    main()
