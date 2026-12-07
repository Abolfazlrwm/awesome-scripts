"""Integration tests: the committed catalog data must agree with the README
tables, the project folders and the site payload — offline and deterministic.

These are the tests that make refactoring the pipeline safe: if the parser or
the generator drifts, CI fails here before the site can go stale.
"""
import json
import re
from pathlib import Path

import pytest

from conftest import load_tool, REPO_ROOT

cat = load_tool("generate_catalog")


@pytest.fixture(scope="module")
def catalog() -> dict:
    return json.loads((REPO_ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))


def test_catalog_payload_matches_catalog_js(catalog):
    js_text = (REPO_ROOT / "data" / "catalog.js").read_text(encoding="utf-8")
    payload = re.search(r"window\.AWESOME_CATALOG = (.+);\s*$", js_text, re.S)
    assert payload, "catalog.js has no AWESOME_CATALOG payload"
    js_data = json.loads(payload.group(1))
    js_data.pop("generated_at", None)
    json_data = dict(catalog)
    json_data.pop("generated_at", None)
    assert js_data == json_data


def test_count_stats_and_projects_agree(catalog):
    projects = catalog["projects"]
    assert catalog["count"] == len(projects)
    for group, counter in catalog["stats"].items():
        assert sum(counter.values()) == len(projects), f"stats/{group} does not sum to count"


def test_every_project_folder_exists_with_readme(catalog):
    for p in catalog["projects"]:
        folder = REPO_ROOT / p["path"]
        assert folder.is_dir(), f"missing folder: {p['path']}"
        assert (folder / "README.md").is_file(), f"missing README: {p['path']}"


def test_paths_match_categories(catalog):
    dirs = cat.CATEGORY_DIRS
    for p in catalog["projects"]:
        assert p["path"] == f"{dirs[p['category']]}/{p['slug']}", p["slug"]


def test_bilingual_fields_present_and_nonempty(catalog):
    for p in catalog["projects"]:
        assert p["name_en"].strip()
        assert p["name_fa"].strip()
        assert p["description_en"].strip()
        assert p["description_fa"].strip()


def test_demo_urls_are_https_and_unique(catalog):
    seen: dict[str, str] = {}
    for p in catalog["projects"]:
        if p["demo"] is None:
            continue
        assert p["demo"].startswith("https://"), f"{p['slug']} demo must be https"
        assert p["demo"] not in seen, f"demo reused by {p['slug']} and {seen[p['demo']]}"
        seen[p["demo"]] = p["slug"]


def test_filesystem_and_tables_are_in_sync(catalog):
    fs_slugs = sorted(p.name for d in ("bots", "web", "desktop")
                      for p in (REPO_ROOT / d).iterdir() if p.is_dir())
    assert fs_slugs == sorted(p["slug"] for p in catalog["projects"])


def test_readme_headline_and_table_rows_match_catalog(catalog):
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    n = len(catalog["projects"])
    m = re.search(r"\*\*(\d+) catalog projects", readme)
    assert m and int(m.group(1)) == n, "README headline count drifted from catalog"
    rows = len(re.findall(r"^\| \[", readme, re.M))
    assert rows == 2 * n, "README tables must carry EN + FA rows for every project"


def test_site_payload_files_exist():
    for rel in ("data/catalog.js", "data/catalog.json", "data/stats.js", "data/stats.json",
                "sitemap.xml", "manifest.json", "sw.js", "assets/banner.svg"):
        assert (REPO_ROOT / rel).is_file(), f"site payload missing: {rel}"


def test_generator_is_deterministic_on_committed_data(catalog):
    # build_catalog() re-parses the README; apart from the timestamp the
    # result must be byte-identical to the committed catalog.
    fresh = cat.build_catalog()
    fresh.pop("generated_at", None)
    committed = dict(catalog)
    committed.pop("generated_at", None)
    assert fresh == committed


def test_setup_commands_do_not_point_to_the_retired_src_layout(catalog):
    for project in catalog["projects"]:
        guide = REPO_ROOT / project["path"] / "README.md"
        body = guide.read_text(encoding="utf-8-sig")
        former = re.escape(project["slug"])
        assert not re.search(rf"^\s*cd\s+(?:\./)?src/{former}(?:\s|$)", body, re.M), guide


def test_presentation_inventory_and_bilingual_labels():
    presentation = load_tool("generate_presentation")
    sample = [
        {"category": "web-tool", "language": "HTML/CSS/JS", "demo": "https://example.org/"},
        {"category": "web-tool", "language": "HTML/CSS/JS", "demo": None},
        {"category": "telegram-bot", "language": "Python", "demo": None},
    ]
    counts = presentation.inventory(sample)
    assert counts == dict(total=3, bots=1, web=2, desktop=0, demos=1, stacks=2)
    assert "۳ پروژه" in presentation.summary(counts, "fa")
    assert "2 language/stack labels" in presentation.summary(counts, "en")


def test_presentation_refresh_preserves_maintained_content():
    presentation = load_tool("generate_presentation")
    markers = "keep me\n<!-- catalog-summary:en -->\nold\n<!-- /catalog-summary:en -->\n"
    markers += "<!-- catalog-summary:fa -->\nold\n<!-- /catalog-summary:fa -->\nkeep me too"
    fresh = presentation.refresh_readme(markers, presentation.inventory([]))
    assert "old" not in fresh and fresh.startswith("keep me\n") and fresh.endswith("keep me too")
    with pytest.raises(ValueError, match="marker pair"):
        presentation.refresh_readme(markers.replace("<!-- /catalog-summary:fa -->", ""), presentation.inventory([]))


def test_published_presentation_matches_catalog():
    load_tool("generate_presentation").main(["--check"])
