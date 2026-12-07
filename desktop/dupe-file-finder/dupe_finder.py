#!/usr/bin/env python3
# Telegram: @Abolfazl_rwm
"""Dupe Finder — duplicate file detection CLI.

Find duplicate files by content: files are grouped by size first, then
hashed (partial hash for big files, full hash only when sizes match) so
big folders stay fast. Shows duplicate groups with wasted space, and
can optionally delete extras safely — dry-run is the default, the
shortest path in each group is kept, and --apply writes a deletion log
you can review.

Stdlib only (hashlib, argparse, pathlib, csv).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import stat
from collections import defaultdict
from pathlib import Path

CHUNK = 1024 * 1024  # 1 MiB
PARTIAL_BYTES = 64 * 1024  # bytes hashed in the first pass


def is_link(st: os.stat_result) -> bool:
    # Windows junctions and other reparse points need not be symbolic links.
    return stat.S_ISLNK(st.st_mode) or bool(
        getattr(st, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def iter_files(root: Path, exts: set[str] | None, min_size: int, depth: int) -> list[Path]:
    files = []
    pending = [(root, 1)]
    while pending:
        folder, level = pending.pop()
        if level > depth or is_link(folder.lstat()):
            continue
        with os.scandir(folder) as entries:
            for entry in entries:
                # Windows DirEntry.stat omits the inode and link count.
                info = os.lstat(entry.path)
                if is_link(info):
                    continue
                path = Path(entry.path)
                if stat.S_ISDIR(info.st_mode) and level < depth:
                    pending.append((path, level + 1))
                elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size >= min_size:
                    if not exts or path.suffix.lower().lstrip(".") in exts:
                        files.append(path)
    return sorted(files)


def file_stamp(info: os.stat_result) -> tuple[int, ...]:
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def eligible_file(path: Path, root: Path) -> os.stat_result:
    # Reject renamed paths, symlinks and junctions even if introduced after discovery.
    relative = path.relative_to(root)
    parent = root
    for part in relative.parts[:-1]:
        if is_link(parent.lstat()):
            raise OSError(f"linked directory: {parent}")
        parent = parent / part
    if is_link(parent.lstat()):
        raise OSError(f"linked directory: {parent}")
    info = path.lstat()
    if is_link(info) or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise OSError(f"not a single-link regular file: {path}")
    return info


def remove_verified(keeper: Path, candidate: Path, root: Path) -> None:
    """Hashes choose candidates; fresh byte equality authorizes deletion."""
    left = eligible_file(keeper, root)
    right = eligible_file(candidate, root)
    if os.path.samestat(left, right) or left.st_size != right.st_size:
        raise OSError("files changed since discovery")
    with keeper.open("rb") as a, candidate.open("rb") as b:
        if not os.path.samestat(os.fstat(a.fileno()), left) or not os.path.samestat(os.fstat(b.fileno()), right):
            raise OSError("file replaced before comparison")
        while True:
            block = a.read(CHUNK)
            if block != b.read(CHUNK):
                raise OSError("contents no longer match")
            if not block:
                break
    if file_stamp(eligible_file(keeper, root)) != file_stamp(left) or file_stamp(eligible_file(candidate, root)) != file_stamp(right):
        raise OSError("file changed during comparison")
    candidate.unlink()


def partial_hash(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        h.update(f.read(PARTIAL_BYTES))
    return h.hexdigest()


def full_hash(path: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def find_duplicates(files: list[Path], algo: str) -> list[list[Path]]:
    """3-phase pipeline: size → partial hash → full hash."""
    by_size: dict[int, list[Path]] = defaultdict(list)
    for f in files:
        by_size[f.stat().st_size].append(f)

    by_partial: dict[tuple[int, str], list[Path]] = defaultdict(list)
    for size, group in by_size.items():
        if len(group) < 2:
            continue
        for f in group:
            by_partial[(size, partial_hash(f))].append(f)

    groups: list[list[Path]] = []
    for (_size, _ph), group in by_partial.items():
        if len(group) < 2:
            continue
        by_full: dict[str, list[Path]] = defaultdict(list)
        for f in group:
            by_full[full_hash(f, algo)].append(f)
        for exact in by_full.values():
            if len(exact) >= 2:
                groups.append(sorted(exact, key=lambda p: (len(str(p)), str(p))))
    groups.sort(key=lambda g: -g[0].stat().st_size)
    return groups


def plan_deletions(groups: list[list[Path]]) -> list[Path]:
    """Keep the shortest path in every group (likely the original); mark the rest."""
    doomed: list[Path] = []
    for g in groups:
        doomed.extend(g[1:])
    return doomed


def human(nbytes: int) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if nbytes < 1024:
            return f"{nbytes:.1f} {unit}" if unit != "B" else f"{nbytes} B"
        nbytes /= 1024
    return f"{nbytes:.1f} PB"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(
        description="find duplicate files by content — dry-run by default, CSV export, safe delete",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("dir", nargs="?", default=".", help="folder to scan (default: current)")
    ap.add_argument("--ext", nargs="+", help="only scan these extensions (e.g. --ext jpg mp4)")
    ap.add_argument("--min-size", type=int, default=1024, help="ignore files smaller than N bytes")
    ap.add_argument("--depth", type=int, default=3, help="how many levels deep to scan")
    ap.add_argument("--algo", default="sha256", choices=["md5", "sha1", "sha256"], help="final hash algorithm")
    ap.add_argument("--apply", action="store_true", help="delete duplicates (default: preview only)")
    ap.add_argument("--csv", help="write a CSV report of duplicate groups")
    args = ap.parse_args(argv)

    root = Path(args.dir).absolute()
    if args.depth < 1 or args.min_size < 0:
        ap.error("--depth must be positive and --min-size nonnegative")
    if not root.is_dir():
        raise SystemExit(f"error: {root} is not a directory")

    exts = {e.lower().lstrip(".") for e in args.ext} if args.ext else None
    files = iter_files(root, exts, args.min_size, args.depth)
    print(f"🔎 scanning {len(files)} file(s) in {root} …")

    groups = find_duplicates(files, args.algo)
    if not groups:
        print("✅ no duplicates found")
        return

    wasted = sum(sum(p.stat().st_size for p in g[1:]) for g in groups)
    print(f"\n🧬 {len(groups)} duplicate group(s) — wasted space: {human(wasted)}\n")
    doomed = plan_deletions(groups)
    for i, g in enumerate(groups, 1):
        size = human(g[0].stat().st_size)
        print(f"[{i}] {size} × {len(g)}")
        for j, p in enumerate(g):
            mark = "  keep " if j == 0 else "  ❌ delete"
            print(f"{mark}  {p}")
        print()

    if args.csv:
        with open(args.csv, "x", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["group", "status", "path", "size_bytes", "hash"])
            for i, g in enumerate(groups, 1):
                digest = full_hash(g[0], args.algo)
                for p in g:
                    w.writerow([i, "keep" if p is g[0] else "delete", p, p.stat().st_size, digest])
        print(f"📄 CSV report saved → {args.csv}")

    if args.apply:
        log = Path(f"dupe-deleted-{os.getpid()}.log")
        removed = 0
        with log.open("x", encoding="utf-8") as lf:
            for keeper, *candidates in groups:
                for candidate in candidates:
                    try:
                        remove_verified(keeper, candidate, root)
                    except OSError as exc:
                        print(f"  ! skipped {candidate}: {exc}")
                        continue
                    lf.write(str(candidate) + "\n")
                    lf.flush()
                    removed += 1
        print(f"🗑 deleted {removed}/{len(doomed)} file(s) — paths logged in {log}")
        if removed != len(doomed):
            raise SystemExit(1)
    else:
        print(f"🔍 preview only — {len(doomed)} file(s) would be deleted. re-run with --apply to execute.")


if __name__ == "__main__":
    try:
        main()
    except OSError as exc:
        raise SystemExit(f"error: {exc}") from exc
