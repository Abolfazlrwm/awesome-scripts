"""Tests for the code-search index and per-project stats generators.

Both run against synthetic repo roots in tmp_path, so they are fast, offline
and independent of the real collection.
"""
import gzip
import json

import pytest

from conftest import load_tool

import repo_files as rf  # noqa: E402  (same module the tools use)
gci = load_tool("generate_code_index")
gst = load_tool("generate_stats")


def _tree(tmp_path):
    files = {
        "bots/alpha-bot/bot.py": "import os\nTOKEN = os.environ['TOKEN']\n",
        "bots/alpha-bot/README.md": "# Alpha\nsetup guide\n",
        "bots/alpha-bot/vendor/lib/huge.php": "<?php function vendored_symbol() {}\n",
        "web/beta-web/index.html": "<html><body>beta_widget</body></html>\n",
        "web/beta-web/logo.png": "not really a png",
    }
    for rel, body in files.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    rf.clear_cache()
    return tmp_path


# --- code index -------------------------------------------------------------

def test_code_index_skips_vendor_and_non_code(tmp_path):
    root = _tree(tmp_path)
    rels = [rel for _, rel, _ in gci.collect_files(root)]
    assert "bots/alpha-bot/bot.py" in rels
    assert "web/beta-web/index.html" in rels
    assert not any("/vendor/" in r for r in rels)
    assert not any(r.endswith(".png") for r in rels)


def test_code_index_payload_is_byte_reproducible(tmp_path):
    root = _tree(tmp_path)
    first = gci.build_index(gci.collect_files(root))
    second = gci.build_index(gci.collect_files(root))
    assert gci.encode(first[0]) == gci.encode(second[0])  # no gzip timestamp, stable order
    assert gci.encode(first[1]) == gci.encode(second[1])


def test_code_index_postings_point_at_the_right_line(tmp_path):
    root = _tree(tmp_path)
    index, texts = gci.build_index(gci.collect_files(root))
    flat = index["tokens"]["token"]
    file_idx, line_no = flat[0], flat[1]
    assert texts[file_idx].splitlines()[line_no - 1].startswith("TOKEN")


def test_code_index_check_detects_staleness(tmp_path, monkeypatch, capsys):
    root = _tree(tmp_path)
    (root / "data").mkdir()
    monkeypatch.setattr(gci, "REPO_ROOT", root)
    gci.main([])
    gci.main(["--check"])  # freshly written -> passes
    assert "up to date" in capsys.readouterr().out

    (root / "bots/alpha-bot/extra.py").write_text("new_symbol = 1\n", encoding="utf-8")
    rf.clear_cache()
    with pytest.raises(SystemExit):
        gci.main(["--check"])


def test_committed_code_index_has_no_vendor_or_ignored_files():
    from conftest import REPO_ROOT

    index = json.loads(gzip.decompress((REPO_ROOT / "data/code-index.json.gz").read_bytes()))
    assert index["meta"]["files"] == len(index["files"])
    for _, rel in index["files"]:
        assert "/vendor/" not in f"/{rel}", rel


# --- stats --------------------------------------------------------------------

def test_stats_bytes_do_not_depend_on_line_endings(tmp_path):
    lf = tmp_path / "lf" / "bots" / "x"
    crlf = tmp_path / "crlf" / "bots" / "x"
    lf.mkdir(parents=True)
    crlf.mkdir(parents=True)
    (lf / "a.py").write_bytes(b"x = 1\ny = 2\n")
    (crlf / "a.py").write_bytes(b"x = 1\r\ny = 2\r\n")
    rf.clear_cache()
    assert gst.collect(lf, tmp_path / "lf") == gst.collect(crlf, tmp_path / "crlf")
    assert gst.collect(lf, tmp_path / "lf") == {"files": 1, "loc": 2, "bytes": 12}


def test_stats_loc_ignores_blank_and_comment_lines():
    src = "# comment\n\nx = 1\n// js comment\n  y = 2  \n<!-- html -->\n"
    assert gst.loc_of_text(src) == 2


def test_stats_check_ignores_timestamp_but_catches_drift(tmp_path, monkeypatch):
    root = _tree(tmp_path)
    data = root / "data"
    data.mkdir()
    catalog = {"projects": [{"slug": "alpha-bot", "path": "bots/alpha-bot"},
                            {"slug": "beta-web", "path": "web/beta-web"}]}
    (data / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
    monkeypatch.setattr(gst, "REPO_ROOT", root)
    monkeypatch.setattr(gst, "DATA_DIR", data)
    gst.main([])

    stats = json.loads((data / "stats.json").read_text(encoding="utf-8"))
    stats["generated_at"] = "2000-01-01T00:00:00+03:30"
    (data / "stats.json").write_text(json.dumps(stats), encoding="utf-8")
    gst.main(["--check"])  # timestamp drift alone is fine

    (root / "web/beta-web/app.js").write_text("let a = 1;\n", encoding="utf-8")
    rf.clear_cache()
    with pytest.raises(SystemExit):
        gst.main(["--check"])


def test_c_sources_contribute_to_stats_and_code_search(tmp_path):
    project = tmp_path / "desktop" / "math"
    project.mkdir(parents=True)
    (project / "main.c").write_text("int main(void) { return 0; }\n", encoding="utf-8")
    assert gst.collect(project, tmp_path)["loc"] == 1
    assert [name for _, name, _ in gci.collect_files(tmp_path)] == ["desktop/math/main.c"]


def test_commit_activity_uses_calendar_months(monkeypatch):
    import datetime
    from types import SimpleNamespace

    history = load_tool("generate_stats_history")

    class FixedDate(datetime.date):
        @classmethod
        def today(cls):
            return cls(2024, 3, 1)

    monkeypatch.setattr(history, "dt", SimpleNamespace(date=FixedDate))
    monkeypatch.setattr(history, "MONTHS_BACK", 4)
    monkeypatch.setattr(history, "run", lambda *args: b"2024-02\n2024-02\n2024-03\n")
    assert history.commit_activity() == [
        {"ym": "2023-12", "count": 0}, {"ym": "2024-01", "count": 0},
        {"ym": "2024-02", "count": 2}, {"ym": "2024-03", "count": 1},
    ]
