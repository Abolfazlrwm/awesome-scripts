#!/usr/bin/env python3
"""Exercise the shipped search page and worker on loopback, with an isolated browser."""
import argparse
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from generate_code_index import build_index, bundle_manifest, encode

ROOT = Path(__file__).resolve().parents[1]
INDEX = '/data/code-index.json.gz'
TEXTS = '/data/code-texts.json.gz'
MANIFEST = '/data/search-manifest.json'
SHELL = {'/': 'index.html', **{f'/{p}': p for p in (
    'compare.html', 'index.html', 'search.html', 'stats.html', 'manifest.json', 'sw.js',
    'data/catalog.js', 'data/stats.js', 'data/stats-history.js', 'assets/favicon.svg',
    'assets/icon-192.png', 'assets/icon-512.png')}}


def snapshot(symbol):
    index, texts = build_index([('2048-web', 'web/2048-web/example.txt', symbol + '\n')])
    ig, tg = encode(index), encode(texts)
    return {INDEX: ig, TEXTS: tg, MANIFEST: json.dumps(bundle_manifest(ig, tg)).encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--channel', help='Installed Chromium channel, e.g. msedge')
    args = parser.parse_args()
    state = {'assets': snapshot('alpha_record'), 'corrupt': False}
    requests = Counter()

    class PublicHandler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            path = urlsplit(self.path).path
            requests[path] += 1
            if path in state['assets']:
                content = state['assets'][path]
                if state['corrupt'] and path == TEXTS:
                    content = content[:-1] + bytes([content[-1] ^ 1])
            elif path in SHELL:
                content = (ROOT / SHELL[path]).read_bytes()
            else:
                self.send_error(404)
                return
            suffix = Path(SHELL.get(path, path)).suffix
            mime = {'.js': 'text/javascript', '.json': 'application/json', '.html': 'text/html',
                    '.png': 'image/png', '.svg': 'image/svg+xml'}.get(suffix, 'application/octet-stream')
            self.send_response(200)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(content)))
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            self.wfile.write(content)

    server = ThreadingHTTPServer(('127.0.0.1', 0), PublicHandler)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    base = f'http://localhost:{server.server_port}/search.html'
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True, channel=args.channel)
            context = browser.new_context(locale='en-US')
            # Only the site's local public UI/data are part of this test.
            context.route('https://**/*', lambda route: route.abort())
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(base)
            page.wait_for_function('navigator.serviceWorker.controller !== null')
            expect(page.locator('#results')).to_contain_text('Type a code keyword')
            assert requests[MANIFEST] == requests[INDEX] == requests[TEXTS] == 0
            page.locator('#q').fill('alpha_record')
            page.locator('#q').press('Enter')
            expect(page.locator('.file-card code')).to_contain_text('alpha_record')
            assert requests[INDEX] == requests[TEXTS] == 1
            # Simulate the next publication on the very same unchanging asset paths.
            state['assets'] = snapshot('bravo_record')
            state['corrupt'] = True
            page.goto(base + '?q=bravo_record')
            expect(page.locator('#retryLoad')).to_be_visible()
            expect(page.locator('.file-card')).to_have_count(0)
            state['corrupt'] = False
            page.locator('#retryLoad').click()
            expect(page.locator('.file-card code')).to_contain_text('bravo_record')
            assert requests[TEXTS] == 3, 'A corrupt response must not persist in CacheStorage'
            # Closing the HTTP server proves that the worker, not a live fetch,
            # supplies the shell, most recently fetched manifest and matching pair.
            server.shutdown()
            server.server_close()
            page.goto(base + '?q=bravo_record&exact=1')
            expect(page.locator('.file-card code')).to_contain_text('bravo_record')
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=5)
    print('PASS: empty page transfers no search data; verified search, changed release, corruption, retry and offline reload')


if __name__ == '__main__':
    main()
