"""Tests for the hand-rolled site pages (index, compare, search, stats).

The pages have no build step, so these tests execute the pages' *own* inline
JavaScript with Node.js (skipped when Node is unavailable):

* every inline <script> must be syntactically valid;
* the shared escaping / URL / storage helpers must neutralise hostile input;
* the code-search highlighter must not corrupt HTML entities.
"""
import json
import re
import shutil
import subprocess

import pytest

from conftest import REPO_ROOT

NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not installed")
PAGES = ("index.html", "compare.html", "search.html", "stats.html", "404.html")
INLINE_SCRIPT_RE = re.compile(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", re.S | re.I)


def _inline_scripts(page: str) -> list[str]:
    html = (REPO_ROOT / page).read_text(encoding="utf-8")
    return [s for s in INLINE_SCRIPT_RE.findall(html) if s.strip() and "application/ld+json" not in s]


def _node(source: str) -> str:
    proc = subprocess.run([NODE, "-e", source], capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert proc.returncode == 0, proc.stderr
    return proc.stdout


@needs_node
@pytest.mark.parametrize("page", PAGES)
def test_inline_scripts_are_valid_javascript(page, tmp_path):
    for i, script in enumerate(_inline_scripts(page)):
        f = tmp_path / f"{page}.{i}.js"
        f.write_text(script, encoding="utf-8")
        proc = subprocess.run([NODE, "--check", str(f)], capture_output=True, text=True, encoding="utf-8")
        assert proc.returncode == 0, f"{page} script #{i}: {proc.stderr}"


def _as_util_source() -> str:
    for script in _inline_scripts("index.html"):
        if "window.AS_UTIL" in script and "function esc" in script:
            return script
    raise AssertionError("index.html must define window.AS_UTIL")


@needs_node
def test_index_helpers_neutralise_hostile_catalog_values():
    harness = (
        "var window = {};\n" + _as_util_source() + "\n"
        "var U = window.AS_UTIL;\n"
        "console.log(JSON.stringify({\n"
        "  esc: U.esc('<img src=x onerror=\"alert(1)\">\\'&'),\n"
        "  escNull: U.esc(null),\n"
        "  js: U.safeUrl('javascript:alert(1)'),\n"
        "  data: U.safeUrl('data:text/html,<script>'),\n"
        "  quote: U.safeUrl('https://x.test/\" onload=\"x'),\n"
        "  ok: U.safeUrl('https://abolfazlrwm.github.io/awesome-scripts/web/2048-web/'),\n"
        "  storeGet: U.store.get('k'),\n"
        "  favs: U.readJsonArray('k'),\n"
        "  fa: U.faDigits(149)\n"
        "}));\n"
    )
    out = json.loads(_node(harness))  # window.localStorage is undefined -> store must not throw
    assert out["esc"] == "&lt;img src=x onerror=&quot;alert(1)&quot;&gt;&#39;&amp;"
    assert out["escNull"] == ""
    assert out["js"] == "" and out["data"] == "" and out["quote"] == ""
    assert out["ok"].startswith("https://abolfazlrwm.github.io/")
    assert out["storeGet"] is None and out["favs"] == []
    assert out["fa"] == "۱۴۹"


@needs_node
def test_corrupt_favorites_in_storage_do_not_throw():
    harness = (
        "var window = { localStorage: { getItem: function () { return '{not json'; } } };\n"
        + _as_util_source()
        + "\nconsole.log(JSON.stringify(window.AS_UTIL.readJsonArray('as_favs')));\n"
    )
    assert json.loads(_node(harness)) == []


def _search_fmt_source() -> str:
    html = (REPO_ROOT / "search.html").read_text(encoding="utf-8")
    esc = re.search(r"  function esc\(s\) \{.*?\n", html).group(0)
    fmt = re.search(r"  function fmt\(s\) \{.*?\n  \}\n", html, re.S).group(0)
    return esc + fmt


@needs_node
@pytest.mark.parametrize(
    ("query", "line", "expected"),
    [
        ("lt", "if (a < b) return lt;", "if (a &lt; b) return <mark>lt</mark>;"),
        ("amp", "x && amp", "x &amp;&amp; <mark>amp</mark>"),
        ("quot", 'say("quot")', "say(&quot;<mark>quot</mark>&quot;)"),
        ("token", "TOKEN = token", "<mark>TOKEN</mark> = <mark>token</mark>"),
        ("", "<b>", "&lt;b&gt;"),
    ],
)
def test_search_highlight_never_breaks_entities(query, line, expected):
    harness = (
        "var state = { q: " + json.dumps(query) + " };\n" + _search_fmt_source()
        + "console.log(fmt(" + json.dumps(line) + "));\n"
    )
    assert _node(harness).strip() == expected


def test_no_stale_hardcoded_release_versions_in_pages():
    for page in PAGES:
        html = (REPO_ROOT / page).read_text(encoding="utf-8")
        assert not re.search(r"awesome-scripts v1\.\d+", html), f"{page} hard-codes a release version"


def test_pages_do_not_touch_localstorage_unguarded():
    for page in PAGES:
        html = (REPO_ROOT / page).read_text(encoding="utf-8")
        raw = re.findall(r"localStorage\.(?:get|set)Item", html)
        guarded = re.findall(r"try \{ return window\.localStorage\.getItem|try \{ window\.localStorage\.setItem", html)
        assert len(raw) == len(guarded), f"{page}: localStorage used outside the guarded store"
