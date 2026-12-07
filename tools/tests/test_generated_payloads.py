"""Tests for the code-search index and per-project stats generators.

Both run against synthetic repo roots in tmp_path, so they are fast, offline
and independent of the real collection.
"""
import gzip
import json
import subprocess

import pytest

from conftest import load_tool

from publish_snapshot import SnapshotError
gci = load_tool("generate_code_index")
gst = load_tool("generate_stats")


def _git(root, *args):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def _stage_tree(root):
    _git(root, "init", "-q")
    (root / ".gitattributes").write_text("* text=auto\n", encoding="utf-8")
    _git(root, "add", "-A")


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
    _stage_tree(tmp_path)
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
    _git(root, "add", "bots/alpha-bot/extra.py")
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
    _stage_tree(tmp_path / "lf")
    _stage_tree(tmp_path / "crlf")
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
    _git(root, "add", "web/beta-web/app.js")
    with pytest.raises(SystemExit):
        gst.main(["--check"])


def test_c_sources_contribute_to_stats_and_code_search(tmp_path):
    project = tmp_path / "desktop" / "math"
    project.mkdir(parents=True)
    (project / "main.c").write_text("int main(void) { return 0; }\n", encoding="utf-8")
    _stage_tree(tmp_path)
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


def test_publication_reads_index_contents_not_unreviewed_local_files(tmp_path):
    root = _tree(tmp_path)
    project = root / "bots/alpha-bot"
    expected_files = gci.collect_files(root)
    expected_stats = gst.collect(project, root)
    (project / "bot.py").write_text("unpublished_local_edit", encoding="utf-8")
    (project / "notes.txt").write_text("unpublished_draft", encoding="utf-8")
    (project / "README.md").unlink()  # not staged for deletion yet
    assert gci.collect_files(root) == expected_files
    assert gst.collect(project, root) == expected_stats
    _git(root, "add", "-u")
    new_files = {path: value for _, path, value in gci.collect_files(root)}
    assert new_files["bots/alpha-bot/bot.py"] == "unpublished_local_edit"
    assert "bots/alpha-bot/README.md" not in new_files and "bots/alpha-bot/notes.txt" not in new_files


def test_publication_fails_closed_outside_the_checkout_root(tmp_path):
    root = _tree(tmp_path)
    for folder in (root / "web", root / "web/beta-web"):
        with pytest.raises(SnapshotError):
            gci.collect_files(folder)


def test_staged_link_is_not_exported_even_if_worktree_contains_a_regular_file(tmp_path):
    root = _tree(tmp_path)
    path = "web/beta-web/local.txt"
    (root / path).write_text("unreviewed scratch content", encoding="utf-8")
    # Create a Git mode-120000 entry without requiring Windows symlink privileges.
    oid = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=root, input=b"../README.md",
                         capture_output=True, check=True).stdout.decode().strip()
    _git(root, "update-index", "--add", "--cacheinfo", f"120000,{oid},{path}")
    assert path not in [name for _, name, _ in gci.collect_files(root)]
    assert gst.collect(root / "web/beta-web", root)["files"] == 2


def test_manifest_check_rejects_a_mismatched_gzip_receipt(tmp_path, monkeypatch):
    root = _tree(tmp_path)
    (root / "data").mkdir()
    monkeypatch.setattr(gci, "REPO_ROOT", root)
    gci.main([])
    manifest = root / gci.MANIFEST_PATH
    receipt = json.loads(manifest.read_bytes())
    receipt["texts"]["sha256"] = "0" * 64
    manifest.write_text(json.dumps(receipt), encoding="utf-8")
    with pytest.raises(SystemExit):
        gci.main(["--check"])
    manifest.unlink()
    with pytest.raises(SystemExit):
        gci.main(["--check"])
