#!/usr/bin/env python3
"""Shared, git-aware file listing for the awesome-scripts tooling.

Every generator and the validator used to walk the filesystem with
``Path.rglob``. That had two real consequences:

* files that are **ignored by git** (local ``.env`` files, runtime data, or
  folders swallowed by an over-broad ``.gitignore`` pattern) were indexed and
  published inside ``data/code-texts.json.gz`` although they never existed in
  the repository; and
* byte counts depended on the checkout's line endings, so ``data/stats.json``
  differed between Windows and Linux for the very same commit.

This module answers one question consistently: *which files would this
commit ship?* Inside a git work tree that is the union of tracked files and
untracked files that are **not** ignored (so a project that is about to be
added is already validated and indexed). Outside git — e.g. an extracted
release archive — it falls back to a filesystem walk that skips VCS,
dependency and cache folders.
"""

from __future__ import annotations

import os
import subprocess
from functools import lru_cache
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Directory names that never contain first-party, reviewable content.
ALWAYS_SKIP_DIRS = frozenset({".git", "node_modules", "__pycache__", ".venv", "venv"})


def _git_listing(root: Path) -> list[str] | None:
    """Return repo-relative POSIX paths from git, or None if git is unusable."""
    try:
        proc = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=root,
            capture_output=True,
            check=True,
            timeout=120,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    names = proc.stdout.decode("utf-8", errors="surrogateescape").split("\0")
    return sorted({name for name in names if name})


def _walk_listing(root: Path) -> list[str]:
    out: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in ALWAYS_SKIP_DIRS)
        for filename in filenames:
            rel = (Path(dirpath) / filename).relative_to(root).as_posix()
            out.append(rel)
    return sorted(out)


@lru_cache(maxsize=8)
def _listing(root: Path) -> tuple[str, ...]:
    names = _git_listing(root) if (root / ".git").exists() else None
    if names is None:
        names = _walk_listing(root)
    return tuple(names)


def repo_files(root: Path | None = None, under: str | Path | None = None) -> list[Path]:
    """List shippable files as absolute paths, sorted, optionally below ``under``.

    ``under`` is a path relative to ``root`` (``"bots/dice-duel-bot"``) or an
    absolute path inside it. Files deleted from the work tree but still in the
    index are dropped, so the result always describes what is on disk.
    """
    root = (root or REPO_ROOT).resolve()
    prefix = ""
    if under is not None:
        under_path = Path(under)
        if under_path.is_absolute():
            under_path = under_path.resolve().relative_to(root)
        prefix = under_path.as_posix().rstrip("/") + "/"
        if prefix == "./":
            prefix = ""
    out: list[Path] = []
    for rel in _listing(root):
        if prefix and not rel.startswith(prefix):
            continue
        if any(part in ALWAYS_SKIP_DIRS for part in rel.split("/")[:-1]):
            continue
        path = root / rel
        if path.is_file():
            out.append(path)
    return out


def clear_cache() -> None:
    """Forget cached listings (tests create files after a first listing)."""
    _listing.cache_clear()


def is_binary_bytes(data: bytes) -> bool:
    """Git's own heuristic: a NUL byte in the first 8000 bytes means binary."""
    return b"\x00" in data[:8000]


def normalized_bytes(data: bytes) -> bytes:
    """Content as git stores it under ``* text=auto``: LF line endings for text."""
    if is_binary_bytes(data):
        return data
    return data.replace(b"\r\n", b"\n")


def read_text(path: Path) -> str:
    """Decode a text file as UTF-8 (BOM tolerated) with LF line endings."""
    data = path.read_bytes()
    return normalized_bytes(data).decode("utf-8-sig", errors="replace")
