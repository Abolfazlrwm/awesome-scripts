"""Tests for tools/repo_files.py — the git-aware listing every tool relies on.

The listing decides what is validated, indexed and published, so its two
promises are tested against real temporary git repositories:
ignored files are never listed, and not-yet-committed files are.
"""
import shutil
import subprocess

import pytest

from conftest import load_tool

import repo_files as rf  # noqa: E402  (same module the tools use)

needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")


def _git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def _make_repo(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / ".gitignore").write_text("/lib/\n.env\n", encoding="utf-8")
    (tmp_path / "bots" / "demo-bot" / "lib").mkdir(parents=True)
    (tmp_path / "bots" / "demo-bot" / "lib" / "Db.php").write_text("<?php\n", encoding="utf-8")
    (tmp_path / "bots" / "demo-bot" / "bot.php").write_text("<?php\n", encoding="utf-8")
    (tmp_path / "bots" / "demo-bot" / ".env").write_text("TOKEN=real\n", encoding="utf-8")
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / "build-artifact.py").write_text("x = 1\n", encoding="utf-8")
    _git(tmp_path, "add", ".gitignore", "bots/demo-bot/bot.php")
    rf.clear_cache()
    return tmp_path


@needs_git
def test_ignored_files_are_never_listed(tmp_path):
    root = _make_repo(tmp_path)
    listed = {p.relative_to(root).as_posix() for p in rf.repo_files(root)}
    assert "bots/demo-bot/.env" not in listed          # local secrets stay local
    assert "lib/build-artifact.py" not in listed       # root-anchored ignore rule


@needs_git
def test_untracked_but_not_ignored_files_are_listed(tmp_path):
    root = _make_repo(tmp_path)
    listed = {p.relative_to(root).as_posix() for p in rf.repo_files(root)}
    # a project lib/ folder is NOT matched by the anchored /lib/ rule
    assert "bots/demo-bot/lib/Db.php" in listed
    assert "bots/demo-bot/bot.php" in listed


@needs_git
def test_under_filters_to_a_subtree(tmp_path):
    root = _make_repo(tmp_path)
    listed = [p.relative_to(root).as_posix() for p in rf.repo_files(root, under="bots/demo-bot/lib")]
    assert listed == ["bots/demo-bot/lib/Db.php"]


@needs_git
def test_files_deleted_from_the_work_tree_are_dropped(tmp_path):
    root = _make_repo(tmp_path)
    (root / "bots" / "demo-bot" / "bot.php").unlink()  # still in the index
    rf.clear_cache()
    listed = {p.relative_to(root).as_posix() for p in rf.repo_files(root)}
    assert "bots/demo-bot/bot.php" not in listed


def test_falls_back_to_a_filesystem_walk_outside_git(tmp_path):
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "dep.js").write_text("x", encoding="utf-8")
    (tmp_path / "app.py").write_text("x", encoding="utf-8")
    rf.clear_cache()
    assert [p.name for p in rf.repo_files(tmp_path)] == ["app.py"]


def test_normalized_bytes_match_git_storage():
    assert rf.normalized_bytes(b"a\r\nb\r\n") == b"a\nb\n"
    binary = b"\x89PNG\r\n\x00\r\n"
    assert rf.normalized_bytes(binary) == binary  # binaries are never rewritten
