#!/usr/bin/env python3
"""Render repository artwork and capture the real gallery in an isolated browser.

Optional authoring dependencies: playwright, Pillow, Chromium. No account,
public website, running bot, server, or existing browser profile is used.
"""
import argparse
import io
import json
from html import escape
from tempfile import TemporaryDirectory
from pathlib import Path
from urllib.parse import unquote

from generate_presentation import ART, FEATURED, ROOT, RASTERS, inventory, receipt

BASE = 'https://abolfazlrwm.github.io/awesome-scripts/'


def allow_checkout(context, catalog):
    # Deliberately allow only the two gallery pages, their public data and their
    # images. No archived project code, external scripts or API calls run.
    resources = {'': 'index.html', 'index.html': 'index.html', 'compare.html': 'compare.html',
                 'data/catalog.js': 'data/catalog.js', 'data/stats.js': 'data/stats.js',
                 'assets/favicon.svg': 'assets/favicon.svg'}
    for item in catalog['projects']:
        expected = item['path'] + '/docs/preview.png'
        if item.get('preview') == expected:
            resources[expected] = expected
    types = {'.html': 'text/html', '.js': 'application/javascript', '.svg': 'image/svg+xml', '.png': 'image/png'}

    def respond(route):
        url = route.request.url.split('?', 1)[0]
        key = unquote(url[len(BASE):]) if url.startswith(BASE) else None
        if key not in resources:
            route.abort()
            return
        path = ROOT / resources[key]
        route.fulfill(status=200, content_type=types[path.suffix], body=path.read_bytes())

    context.route('**/*', respond)


def catalog_strip(catalog):
    projects = {item['slug']: item for item in catalog['projects']}
    cards = []
    captions = ('Explore the Mandelbrot set', 'Slide and merge numbered tiles', 'Draw on a pixel grid')
    for index, (slug, caption) in enumerate(zip(FEATURED, captions), 1):
        p = projects[slug]
        if not p.get('demo') or not p.get('preview'):
            raise ValueError(f'Featured entry needs a demo and preview: {slug}')
        cards.append(f'''<article><img src="{BASE}{escape(p['preview'])}"><section>
        <small>0{index} &nbsp; / &nbsp; BROWSER TOOL</small><h2>{escape(p['name_en'])}</h2>
        <p>{caption}</p></section></article>''')
    return '''<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;background:#0e1b2a;color:#eff5ff;font:18px Arial,sans-serif;padding:26px 36px}
header{display:flex;align-items:baseline;justify-content:space-between;margin-bottom:20px}
h1{font-size:31px;letter-spacing:-1px;margin:0}label,small{color:#88d4dc;letter-spacing:2px;font-size:12px;font-weight:bold}
main{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}article{border:1px solid #395068;border-radius:14px;background:#17283a;overflow:hidden}
img{display:block;width:100%;height:163px;object-fit:cover;object-position:center 43%;background:#101521}
section{padding:16px 20px 18px}h2{margin:7px 0 4px;font-size:23px}p{margin:0;color:#b9cbd8;font-size:16px}
</style><header><h1>Inside the collection</h1><label>SELECTED WEB DEMOS</label></header><main>''' + ''.join(cards) + '</main>'


def capture(page, directory, catalog):
    from PIL import Image

    for name, height in [('banner', 400), ('og-banner', 630)]:
        page.set_viewport_size({'width': 1200, 'height': height})
        page.set_content('<style>*{margin:0}svg{display:block}</style>' + (ART / f'{name}.svg').read_text(encoding='utf-8'))
        page.screenshot(path=directory / f'{name}.png')
    page.set_viewport_size({'width': 1200, 'height': 369})
    page.set_content(catalog_strip(catalog), wait_until='load')
    page.wait_for_function('Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)')
    page.screenshot(path=directory / 'gallery.png')
    page.set_viewport_size({'width': 1280, 'height': 800})
    page.goto(BASE, wait_until='load')
    total = inventory(catalog['projects'])['total']
    page.wait_for_function('n => document.querySelectorAll("article.card").length === n && '
                           'document.querySelector("#heroTitle").textContent.startsWith(String(n)) && '
                           '!document.querySelector("#heroTitle")._busy', arg=total)
    page.screenshot(path=directory / 'site-preview.png', animations='disabled')

    def frame():
        with Image.open(io.BytesIO(page.screenshot(animations='disabled'))) as src:
            return src.convert('RGB').resize((800, 500), Image.Resampling.LANCZOS)

    frames = [frame()]
    page.locator('#search').fill('2048')
    card = page.locator('article.card[data-slug="2048-web"]')
    page.wait_for_function('document.querySelectorAll("article.card").length === 1')
    card.scroll_into_view_if_needed()
    frames.append(frame())
    card.locator('.desc').click()
    page.locator('.modal-mask.open').wait_for()
    frames.append(frame())
    page.goto(BASE + 'compare.html', wait_until='load')
    for slug in ('2048-web', 'pixel-art-studio'):
        page.locator(f'input[data-cm="{slug}"]').check()
    page.locator('#cmGo').click()
    page.locator('#cmGrid').wait_for(state='visible')
    frames.append(frame())
    frames[0].save(directory / 'site-demo.gif', save_all=True, append_images=frames[1:],
                   duration=[2200, 2200, 2600, 2600], loop=0, optimize=True, disposal=2)


def main():
    from playwright.sync_api import sync_playwright

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--channel', help='installed Chromium channel, e.g. msedge')
    args = parser.parse_args()
    catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf-8'))
    # Replace published assets only after every screenshot succeeds.
    with TemporaryDirectory(dir=ART) as temporary, sync_playwright() as playwright:
        directory = Path(temporary)
        browser = playwright.chromium.launch(channel=args.channel, headless=True)
        context = browser.new_context(locale='en-US', color_scheme='dark',
                                      reduced_motion='reduce', service_workers='block')
        allow_checkout(context, catalog)
        capture(context.new_page(), directory, catalog)
        browser.close()
        for name in RASTERS:
            (directory / name).replace(ART / name)
    (ART / 'presentation.json').write_text(json.dumps(receipt(catalog), indent=2) + '\n',
                                            encoding='utf-8', newline='\n')
    print('Wrote', ', '.join(RASTERS), 'and the render receipt')


if __name__ == '__main__':
    main()
