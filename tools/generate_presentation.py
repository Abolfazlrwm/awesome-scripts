#!/usr/bin/env python3
"""Refresh README metrics and vector artwork from data/catalog.json.

Run without arguments to write the text/SVGs. --check also verifies the raster
artifacts against their last render receipt, without browser or image libraries.
Run render_presentation.py whenever the render inputs change.
"""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets"
RASTERS = ("banner.png", "og-banner.png", "gallery.png", "site-preview.png", "site-demo.gif")
FEATURED = ("fractal-explorer", "2048-web", "pixel-art-studio")
FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def inventory(projects):
    groups = Counter(p['category'] for p in projects)
    return dict(total=len(projects), bots=groups['telegram-bot'], web=groups['web-tool'],
                desktop=groups['desktop-tool'], demos=sum(bool(p.get('demo')) for p in projects),
                stacks=len({p['language'] for p in projects}))


def summary(m, lang):
    if lang == 'en':
        return ("**{total} catalog projects** · {bots} Telegram bots · {web} web tools · "
                "{desktop} desktop utilities<br>\n**{demos} demo links** · **{stacks} language/stack labels**").format(**m)
    return ("**{total} پروژه** · {bots} ربات تلگرام · {web} ابزار وب · {desktop} ابزار دسکتاپ<br>\n"
            "**{demos} لینک دمو** · **{stacks} برچسب زبان یا پشته‌ی فنی**").format(**m).translate(FA_DIGITS)


def refresh_readme(source, counts):
    for lang in ('en', 'fa'):
        start, end = f'<!-- catalog-summary:{lang} -->', f'<!-- /catalog-summary:{lang} -->'
        if source.count(start) != 1 or source.count(end) != 1 or source.index(start) > source.index(end):
            raise ValueError(f'Expected one ordered README summary marker pair for {lang}')
        source = re.sub(re.escape(start) + '.*?' + re.escape(end),
                        lambda _: f'{start}\n{summary(counts, lang)}\n{end}', source, flags=re.S)
    return source


def banner(m, social=False):
    height = 630 if social else 400
    pad = 91 if social else 28
    rows = [('Telegram bots', 'bots', '#67d8ff'), ('Web tools', 'web', '#ac95ff'),
            ('Desktop utilities', 'desktop', '#80e1bc')]
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">
<title id="title">Awesome Scripts — project catalog</title>
<desc id="desc">{m['total']} projects: {m['bots']} Telegram bots, {m['web']} web tools and {m['desktop']} desktop utilities. {m['demos']} demo links.</desc>
<defs>
  <linearGradient id="surface" x2="1" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#112636"/><stop offset=".53" stop-color="#101c2f"/><stop offset="1" stop-color="#181b36"/></linearGradient>
  <linearGradient id="ink"><stop stop-color="#71e7dd"/><stop offset=".55" stop-color="#6dbeff"/><stop offset="1" stop-color="#aa98ff"/></linearGradient>
  <pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse"><path d="M36 0H0V36" fill="none" stroke="#83aed6" stroke-opacity=".09"/></pattern>
</defs>
<rect width="1200" height="{height}" fill="url(#surface)"/><rect width="1200" height="{height}" fill="url(#grid)"/>
<g transform="translate(58 {pad})" font-family="Arial,Helvetica,sans-serif">
<g transform="translate(1 15)" fill="none" stroke="url(#ink)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><rect width="36" height="36" rx="10"/><path d="M13 12l-6 6 6 6m10-12 6 6-6 6"/></g>
<text x="55" y="39" fill="#c1d7e8" font-size="14" font-weight="bold" letter-spacing="3">ABOLFAZLRWM  /  PROJECT LIBRARY</text>
<text y="146" fill="#f4f8ff" font-size="75" font-weight="bold" letter-spacing="-4">Awesome Scripts</text>
<rect y="169" width="116" height="5" rx="2.5" fill="url(#ink)"/>
<text y="217" fill="#c6d5e4" font-size="23">Telegram bots, web tools and desktop utilities.</text>
<text y="250" fill="#94a9c3" font-size="19">Browse the catalog in English or Persian.</text>
<rect x="694" y="8" width="388" height="267" rx="16" fill="#112235" stroke="#395067"/>
<text x="722" y="45" fill="#9ab0c5" font-size="13" font-weight="bold" letter-spacing="3">CATALOG INVENTORY</text>
<text x="718" y="110" fill="#f4f8ff" font-size="64" font-weight="bold">{m['total']}</text>
<text x="855" y="108" fill="#a9c1d6" font-size="19">projects</text>''']
    offset = 722
    for label, key, color in rows:
        width = 325 * m[key] / max(m['total'], 1)
        parts.append(f'<rect x="{offset:.3f}" y="133" width="{width:.3f}" height="5" fill="{color}"/>')
        offset += width
    for i, (label, key, color) in enumerate(rows):
        y = 170 + 34 * i
        parts.append(f'<circle cx="727" cy="{y-5}" r="4" fill="{color}"/><text x="743" y="{y}" fill="#d9e8f4" font-size="17">{label}</text><text x="1048" y="{y}" text-anchor="end" fill="#f4fbff" font-size="17" font-weight="bold">{m[key]}</text>')
    parts.append(f'''</g><g font-family="Arial,Helvetica,sans-serif"><path d="M58 {height-76}h1083" stroke="#365168"/>
<text x="58" y="{height-39}" fill="#c3d5e6" font-size="16" font-weight="bold">{m['stacks']} stack labels  ·  {m['demos']} demo links</text>
<text x="1140" y="{height-39}" fill="#9bb5cf" font-size="15" text-anchor="end">abolfazlrwm.github.io/awesome-scripts</text></g></svg>''')
    return '\n'.join(parts) + '\n'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def receipt(catalog):
    # Ignore generation timestamps and checkout line endings. Hash the catalog
    # and artwork/HTML actually used by the renderer, not its temp directory.
    inputs = {'catalog': digest(json.dumps(catalog['projects'], sort_keys=True, ensure_ascii=False).encode())}
    stats = json.loads((ROOT / 'data/stats.json').read_text(encoding='utf-8'))
    inputs['comparison'] = digest(json.dumps([stats['projects'][slug] for slug in ('2048-web', 'pixel-art-studio')], sort_keys=True).encode())
    for rel in ('index.html', 'compare.html', 'assets/banner.svg', 'assets/og-banner.svg',
                'tools/render_presentation.py'):
        inputs[rel] = digest((ROOT / rel).read_text(encoding='utf-8').encode())
    for slug in FEATURED:
        rel = f'web/{slug}/docs/preview.png'
        inputs[rel] = digest((ROOT / rel).read_bytes())
    return {'inventory': inventory(catalog['projects']), 'inputs': inputs,
            'images': {name: digest((ART / name).read_bytes()) for name in RASTERS}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args(argv)
    catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf-8'))
    counts = inventory(catalog['projects'])
    readme = ROOT / 'README.md'
    outputs = {readme: refresh_readme(readme.read_text(encoding='utf-8'), counts),
               ART / 'banner.svg': banner(counts), ART / 'og-banner.svg': banner(counts, True)}
    for path, content in outputs.items():
        if args.check:
            if not path.is_file() or path.read_text(encoding='utf-8') != content:
                raise SystemExit(f'{path.name} is stale; run tools/generate_presentation.py')
        else:
            path.write_text(content, encoding='utf-8', newline='\n')
    if args.check:
        record = json.loads((ART / 'presentation.json').read_text(encoding='utf-8'))
        if record != receipt(catalog):
            raise SystemExit('Presentation assets or inputs changed; run tools/render_presentation.py')
    print(f"Presentation {'checked' if args.check else 'generated'}: {counts}")


if __name__ == '__main__':
    main()
