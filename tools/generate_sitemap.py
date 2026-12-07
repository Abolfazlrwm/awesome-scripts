#!/usr/bin/env python3
"""Regenerate sitemap.xml from data/catalog.json (root + every project page).

Usage:
    python tools/generate_sitemap.py            # rewrite sitemap.xml
    python tools/generate_sitemap.py --check    # exit 1 if committed sitemap is stale
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PAGES_URL = "https://abolfazlrwm.github.io/awesome-scripts/"
TEHRAN_TZ = timezone(timedelta(hours=3, minutes=30))


def sitemap_urls() -> list[tuple[str, str]]:
    catalog = json.loads((REPO_ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
    urls = [(PAGES_URL, "1.0"), (PAGES_URL + "compare.html", "0.9"),
            (PAGES_URL + "search.html", "0.9"), (PAGES_URL + "stats.html", "0.8")]
    # Product overview pages are not catalog entries: include them without
    # counting them as independent projects or publishing non-page folders.
    for page in sorted((REPO_ROOT / "products").glob("*/index.html")):
        if page.is_file():
            urls.append((PAGES_URL + page.parent.relative_to(REPO_ROOT).as_posix() + "/", "0.9"))
    for project in sorted(catalog["projects"], key=lambda p: p["path"]):
        # only pages that actually serve: bots/desktop folders have no index.html
        if not (REPO_ROOT / project["path"] / "index.html").exists():
            continue
        urls.append((PAGES_URL + project["path"] + "/", "0.7"))
    return urls


def render() -> str:
    today = datetime.now(TEHRAN_TZ).date().isoformat()
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, priority in sitemap_urls():
        lines.append(
            f"  <url><loc>{loc}</loc><lastmod>{today}</lastmod>"
            f"<changefreq>weekly</changefreq><priority>{priority}</priority></url>"
        )
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def strip_lastmod(text: str) -> str:
    """lastmod is the generation date — compare everything except it."""
    return re.sub(r"<lastmod>[^<]*</lastmod>", "<lastmod/>", text)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Regenerate sitemap.xml from the catalog")
    parser.add_argument("--check", action="store_true", help="verify committed sitemap is current")
    args = parser.parse_args(argv)

    fresh = render()
    sitemap_path = REPO_ROOT / "sitemap.xml"

    if args.check:
        if not sitemap_path.exists():
            print("✗ sitemap.xml is missing", file=sys.stderr)
            raise SystemExit(1)
        if strip_lastmod(sitemap_path.read_text(encoding="utf-8")) != strip_lastmod(fresh):
            print("✗ sitemap.xml is stale — servable pages changed? re-run the generator",
                  file=sys.stderr)
            raise SystemExit(1)
        print(f"✓ sitemap.xml is up to date ({fresh.count('<url>')} URLs)")
        return

    sitemap_path.write_text(fresh, encoding="utf-8")
    print(f"sitemap.xml: {fresh.count('<url>')} URLs — root + servable pages (lastmod "
          f"{datetime.now(TEHRAN_TZ).date().isoformat()})")


if __name__ == "__main__":
    main()
