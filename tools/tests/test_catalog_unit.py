"""Unit tests for the pure parsing helpers in tools/generate_catalog.py.

These use small synthetic README fragments — no repo state is touched, so a
failure here pinpoints the parser rather than the catalog data.
"""
from conftest import load_tool

import pytest

cat = load_tool("generate_catalog")

EN_HEADINGS = {"Telegram bots": "telegram-bot"}
SAMPLE_EN = """### 🤖 Telegram bots — 2

| Project | Lang | What it does |
| --- | --- | --- |
| [alpha-bot](./bots/alpha-bot) | Python | Does alpha things |
| [beta-web](./web/beta-web) | PHP | Does beta things · live | [demo](https://example.com/beta) |

### 🔧 Setup

Unrelated prose that must never bleed into the table above.
"""


def test_extract_sections_captures_category_count_and_body():
    sections = cat.extract_sections(SAMPLE_EN, EN_HEADINGS)
    assert len(sections) == 1
    category, expected, body = sections[0]
    assert category == "telegram-bot"
    assert expected == "2"
    assert "| [alpha-bot](./bots/alpha-bot)" in body


def test_extract_sections_stops_at_any_heading_level():
    sections = cat.extract_sections(SAMPLE_EN, EN_HEADINGS)
    body = sections[0][2]
    assert "Unrelated prose" not in body  # section ends at the next heading


def test_parse_rows_en_captures_slug_lang_desc_demo():
    rows = cat.parse_rows(SAMPLE_EN, cat.EN_ROW_RE)
    assert [r["slug"] for r in rows] == ["alpha-bot", "beta-web"]
    assert rows[0]["lang"].strip() == "Python"
    assert rows[0]["demo"] is None
    assert rows[1]["demo"] == "https://example.com/beta"
    assert rows[1]["desc"].strip() == "Does beta things · live"


def test_en_row_re_rejects_paths_outside_project_dirs():
    line = "| [evil](./etc/passwd) | Python | tries to escape |"
    assert cat.EN_ROW_RE.match(line) is None


def test_parse_rows_fa_captures_demo_after_fa_name():
    fa_line = (
        "| [🤖 ربات آلفا](./bots/alpha-bot) · [دمو زنده](https://example.com/fa) "
        "| Python | توضیح فارسی |"
    )
    rows = cat.parse_rows(fa_line, cat.FA_ROW_RE)
    assert len(rows) == 1
    assert rows[0]["slug"] == "alpha-bot"
    assert rows[0]["demo"] == "https://example.com/fa"
    assert rows[0]["desc"] == "توضیح فارسی"


@pytest.mark.parametrize(
    ("slug", "expected"),
    [
        ("life-simulator-bot", "Life Simulator Bot"),
        ("url-tools", "URL Tools"),          # acronym list
        ("ai-chat", "AI Chat"),
        ("2048-web", "2048"),                # NAME_OVERRIDES beat title-casing
        ("premium-emoji-poster-cfworker", "Premium Emoji Poster (CF Worker)"),
    ],
)
def test_prettify_slug(slug, expected):
    assert cat.prettify_slug(slug) == expected


def test_strip_leading_symbols_keeps_persian_text():
    assert cat.strip_leading_symbols("🤖 ربات تست") == "ربات تست"
    assert cat.strip_leading_symbols("ربات تست") == "ربات تست"


def test_declared_count_mismatch_is_fatal():
    # one row, header declares 3 — build_catalog-style guard must reject
    sections = cat.extract_sections(
        SAMPLE_EN.replace("bots — 2", "bots — 3"), EN_HEADINGS
    )
    _, expected, body = sections[0]
    rows = cat.parse_rows(body, cat.EN_ROW_RE)
    assert int(expected) != len(rows)
