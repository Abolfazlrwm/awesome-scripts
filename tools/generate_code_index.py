#!/usr/bin/env python3
"""Build the global code-search index consumed by search.html.

Produces (both gzip-compressed, decompressed in the browser via
DecompressionStream — keeps the repo lean):
  data/code-index.json.gz   — token -> [fileIdx, lineNo, ...] postings
  data/code-texts.json.gz   — full source text of every indexed file

Read regular file blobs from the staged Git index (tools/publish_snapshot.py),
never local draft files or unstaged working-tree contents. Third-party ``vendor/`` trees are skipped — they are noise
in a search over the collection's own code.

Output is reproducible: same files in, same bytes out (sorted postings,
gzip header without timestamp, LF-normalised text).

Usage:
    python tools/generate_code_index.py            # rebuild both payloads
    python tools/generate_code_index.py --check    # exit 1 if they are stale (CI)
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
import time
from pathlib import Path

_TOOLS_DIR = str(Path(__file__).resolve().parent)
if _TOOLS_DIR not in sys.path:
    sys.path.insert(0, _TOOLS_DIR)

from repo_files import REPO_ROOT as _REPO_ROOT  # noqa: E402
from publish_snapshot import contents, project_blobs  # noqa: E402

REPO_ROOT = _REPO_ROOT
PROJECT_DIR_NAMES = ("bots", "web", "desktop")
SKIP_DIRS = {"__pycache__", "node_modules", ".git", ".venv", "venv", "vendor"}
CODE_EXTS = {".py", ".js", ".php", ".java", ".cs", ".cpp", ".cc", ".c", ".h", ".ps1", ".lua",
             ".html", ".css", ".sql", ".md", ".json", ".yml", ".yaml", ".txt"}
MAX_FILE_BYTES = 400_000
DF_CAP = 1500      # tokens with more postings are treated as stopwords
POST_CAP = 300     # keep at most this many (file,line) pairs per token
TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]{2,}|[\u0600-\u06FF]{2,}")
INDEX_PATH = "data/code-index.json.gz"
TEXTS_PATH = "data/code-texts.json.gz"


def collect_files(root: Path | None = None) -> list[tuple[str, str, str]]:
    """Return (project slug, repo-relative path, text) for every indexable file."""
    root = (root or REPO_ROOT).resolve()
    files = []
    blobs = [blob for blob in project_blobs(root, PROJECT_DIR_NAMES)
             if len(blob.path.split("/")) >= 3 and blob.size <= MAX_FILE_BYTES
             and Path(blob.path).suffix.lower() in CODE_EXTS
             and not SKIP_DIRS.intersection(blob.path.split("/")[:-1])]
    # Keep the historical category order so file IDs do not churn.
    blobs.sort(key=lambda blob: (PROJECT_DIR_NAMES.index(blob.path.split("/", 1)[0]), blob.path))
    for blob, raw in contents(root, blobs):
        if b"\0" in raw[:8000]:
            continue
        text = raw.replace(b"\r\n", b"\n").decode("utf-8-sig", errors="replace")
        if text.strip():
            files.append((blob.path.split("/")[1], blob.path, text))
    return files


def build_index(files: list[tuple[str, str, str]]) -> tuple[dict, list[str]]:
    projects: list[str] = []
    proj_idx: dict[str, int] = {}
    meta_files: list[list] = []
    texts: list[str] = []
    postings: dict[str, list[int]] = {}
    total_lines = 0
    for slug, rel, text in files:
        if slug not in proj_idx:
            proj_idx[slug] = len(projects)
            projects.append(slug)
        fi = len(meta_files)
        meta_files.append([proj_idx[slug], rel.split("/", 1)[1]])
        texts.append(text)
        total_lines += text.count("\n") + 1
        for ln, line in enumerate(text.splitlines(), 1):
            # sorted(): set order varies with PYTHONHASHSEED; keep output stable
            for tok in sorted({t.lower() for t in TOKEN_RE.findall(line)}):
                plist = postings.setdefault(tok, [])
                plist.append(fi)
                plist.append(ln)

    tokens = {tok: postings[tok][: POST_CAP * 2]
              for tok in sorted(postings) if len(postings[tok]) <= DF_CAP}
    index = {
        "v": 1,
        "projects": projects,
        "files": meta_files,
        "tokens": tokens,
        "meta": {
            "files": len(files),
            "lines": total_lines,
            "tokens": len(tokens),
            "dropped_stopwords": len(postings) - len(tokens),
            "caps": {"df": DF_CAP, "post": POST_CAP},
        },
    }
    return index, texts


def encode(payload) -> bytes:
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return gzip.compress(raw, compresslevel=9, mtime=0)


def decode(path: Path):
    return json.loads(gzip.decompress(path.read_bytes()).decode("utf-8"))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Build the code-search payloads for search.html")
    parser.add_argument("--check", action="store_true", help="verify the committed payloads are current")
    args = parser.parse_args(argv)

    started = time.time()
    index, texts = build_index(collect_files())
    index_path = REPO_ROOT / INDEX_PATH
    texts_path = REPO_ROOT / TEXTS_PATH

    if args.check:
        problems = []
        for path, fresh in ((index_path, index), (texts_path, texts)):
            rel = path.relative_to(REPO_ROOT).as_posix()
            if not path.exists():
                problems.append(f"{rel} is missing")
                continue
            try:
                committed = decode(path)
            except (OSError, ValueError, EOFError) as exc:
                problems.append(f"{rel} is unreadable: {exc}")
                continue
            if committed != fresh:
                problems.append(f"{rel} is stale — project sources changed? re-run the generator")
        if problems:
            for problem in problems:
                print(f"✗ {problem}", file=sys.stderr)
            raise SystemExit(1)
        meta = index["meta"]
        print(f"✓ code index is up to date ({meta['files']} files · {meta['lines']:,} lines)")
        return

    idx_gz = encode(index)
    txt_gz = encode(texts)
    index_path.parent.mkdir(exist_ok=True)
    index_path.write_bytes(idx_gz)
    texts_path.write_bytes(txt_gz)
    meta = index["meta"]
    print(f"✓ code index: {meta['files']} files · {meta['lines']:,} lines · "
          f"{meta['tokens']:,} tokens ({meta['dropped_stopwords']} stopwords dropped) · "
          f"index {len(idx_gz) / 1024 / 1024:.2f} MB gz · texts {len(txt_gz) / 1024 / 1024:.2f} MB gz · "
          f"{time.time() - started:.1f}s")


if __name__ == "__main__":
    main()
