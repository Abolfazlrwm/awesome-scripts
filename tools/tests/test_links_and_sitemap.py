"""Tests for the smaller pipeline tools: link-check input hygiene and the
sitemap generator (run against a synthetic repo root in tmp_path)."""
import json

from conftest import load_tool, REPO_ROOT

sitemap = load_tool("generate_sitemap")


def _catalog_payload(tmp_path, with_pages):
    projects = []
    for p in with_pages:
        (tmp_path / p["path"]).mkdir(parents=True)
        (tmp_path / p["path"] / "index.html").write_text("<html></html>", encoding="utf-8")
    for p in with_pages + without_pages:
        projects.append(dict(p))
    data_dir = tmp_path / "data"
    data_dir.mkdir(exist_ok=True)
    (data_dir / "catalog.json").write_text(json.dumps({"projects": projects}), encoding="utf-8")


with_pages = [
    {"path": "web/tool-a", "slug": "tool-a", "category": "web-tool"},
    {"path": "web/tool-b", "slug": "tool-b", "category": "web-tool"},
]
without_pages = [
    {"path": "bots/bot-a", "slug": "bot-a", "category": "telegram-bot"},
]


def test_sitemap_lists_only_servable_project_pages(tmp_path, monkeypatch):
    _catalog_payload(tmp_path, with_pages)
    monkeypatch.setattr(sitemap, "REPO_ROOT", tmp_path)
    sitemap.main([])

    text = (tmp_path / "sitemap.xml").read_text(encoding="utf-8")
    assert "<loc>https://abolfazlrwm.github.io/awesome-scripts/</loc>" in text
    for p in with_pages:
        assert f"{p['path']}/" in text
    for p in without_pages:
        assert f"{p['path']}/" not in text
    assert text.count("<url>") == 4 + len(with_pages)  # root + compare + search + stats + pages


def test_sitemap_is_valid_xml_with_lastmod(tmp_path, monkeypatch):
    import xml.etree.ElementTree as ET

    _catalog_payload(tmp_path, with_pages)
    monkeypatch.setattr(sitemap, "REPO_ROOT", tmp_path)
    sitemap.main([])

    root = ET.parse(tmp_path / "sitemap.xml").getroot()
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = root.findall("s:url", ns)
    assert len(urls) == 4 + len(with_pages)
    for url in urls:
        assert url.find("s:lastmod", ns).text.strip()  # every entry carries lastmod
        assert url.find("s:priority", ns).text.strip()


def test_sitemap_check_ignores_lastmod_but_catches_staleness(tmp_path, monkeypatch):
    _catalog_payload(tmp_path, with_pages)
    monkeypatch.setattr(sitemap, "REPO_ROOT", tmp_path)
    sitemap.main([])  # writes today's sitemap

    committed = (tmp_path / "sitemap.xml").read_text(encoding="utf-8")

    # same URLs, different date -> still fresh (lastmod is the generation day)
    dated_otherwise = sitemap.strip_lastmod(committed).replace(
        "<lastmod/>", "<lastmod>2000-01-01</lastmod>"
    )
    assert sitemap.strip_lastmod(committed) == sitemap.strip_lastmod(dated_otherwise)

    # a page vanishes from the catalog -> committed sitemap must be judged stale
    (tmp_path / "web/tool-b/index.html").unlink()
    fresh = sitemap.render()
    assert sitemap.strip_lastmod(committed) != sitemap.strip_lastmod(fresh)


def test_committed_sitemap_covers_exactly_the_servable_pages():
    catalog = json.loads((REPO_ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
    sitemap_text = (REPO_ROOT / "sitemap.xml").read_text(encoding="utf-8")
    servable = {
        p["path"] for p in catalog["projects"]
        if (REPO_ROOT / p["path"] / "index.html").is_file()
    }
    for path in servable:
        assert f"{PAGES}{path}/" in sitemap_text, f"servable page missing from sitemap: {path}"
    assert "https://abolfazlrwm.github.io/awesome-scripts/</loc>" in sitemap_text


PAGES = "https://abolfazlrwm.github.io/awesome-scripts/"


def test_every_demo_url_in_catalog_is_well_formed():
    import urllib.parse

    catalog = json.loads((REPO_ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
    for p in catalog["projects"]:
        if p["demo"] is None:
            continue
        parsed = urllib.parse.urlparse(p["demo"])
        assert parsed.scheme == "https" and parsed.netloc, f"{p['slug']}: {p['demo']}"


def test_product_overviews_are_listed_only_if_they_have_pages(tmp_path, monkeypatch):
    _catalog_payload(tmp_path, with_pages)
    monkeypatch.setattr(sitemap, "REPO_ROOT", tmp_path)
    showcase = tmp_path / "products" / "table-desk"
    showcase.mkdir(parents=True)
    (tmp_path / "products" / "docs-only").mkdir()
    (showcase / "index.html").write_text("<title>Table Desk</title>", encoding="utf-8")
    urls = [loc for loc, _ in sitemap.sitemap_urls()]
    assert urls.count(PAGES + "products/table-desk/") == 1
    assert PAGES + "products/docs-only/" not in urls
