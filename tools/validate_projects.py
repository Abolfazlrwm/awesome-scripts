#!/usr/bin/env python3
"""Project validator for awesome-scripts.

Quality gate for every project folder under bots/, web/ and desktop/:

  1. every folder must ship a real README (heading + setup content)
  2. every folder must contain runnable code or a web entry point
  3. literal PHP ``require``/``include`` targets must exist in the folder
     (catches sources that never reached the repository, e.g. because an
     ignore rule swallowed them), unless documented as installed separately
  4. no secrets may be committed — anywhere in the repository
     (Telegram bot tokens and API hashes, GitHub/AWS/Google/Slack/Stripe/
     OpenAI-style keys, private key blocks, credential literals)

Also scans repo-level files (tools/, data/, .github/, root files) and checks
that the README prose counters agree with data/catalog.json.

Only files that git would ship are inspected (tracked + untracked-but-not-
ignored, see tools/repo_files.py), so local ``.env`` files never trip the gate
and files hidden by an ignore rule are reported by check 3 instead.

Usage:
    python tools/validate_projects.py                    # full scan, exit 1 on failure
    python tools/validate_projects.py --quiet            # only failures + summary
    python tools/validate_projects.py --project dice-duel-bot   # one folder only

Exit codes: 0 = all green, 1 = one or more problems found.
"""

from __future__ import annotations

import argparse
import bisect
import json
import os
import re
import sys
from pathlib import Path

_TOOLS_DIR = str(Path(__file__).resolve().parent)
if _TOOLS_DIR not in sys.path:
    sys.path.insert(0, _TOOLS_DIR)

from repo_files import REPO_ROOT as _REPO_ROOT  # noqa: E402
from repo_files import is_binary_bytes, normalized_bytes, repo_files  # noqa: E402

REPO_ROOT = _REPO_ROOT
PROJECT_DIR_NAMES = ("bots", "web", "desktop")
PROJECT_DIRS = [REPO_ROOT / d for d in PROJECT_DIR_NAMES]

CODE_EXTS = {".py", ".js", ".php", ".java", ".cs", ".cpp", ".cc", ".c", ".h", ".ps1", ".html", ".lua"}

# Every text file is scanned for secrets except these, which are binary or
# compressed by nature (a NUL-byte sniff catches anything else binary).
BINARY_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".psd", ".tgs",
    ".ttf", ".otf", ".woff", ".woff2", ".eot",
    ".mp3", ".ogg", ".wav", ".m4a", ".flac", ".mp4", ".webm", ".mov",
    ".zip", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar", ".jar", ".whl",
    ".exe", ".dll", ".so", ".dylib", ".bin", ".pyc", ".class", ".o",
    ".pdf", ".db", ".sqlite", ".sqlite3", ".session",
}
# Third-party code that is shipped as-is (composer vendor/ trees).
VENDORED_DIRS = {"vendor"}

# Safety valve only — real source files up to this size are always scanned.
MAX_SCAN_BYTES = 20_000_000

HYGIENE_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("Telegram bot token", re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b")),
    ("Telegram API hash", re.compile(r"api[_-]?hash['\"]?\s*[:=]\s*['\"][0-9a-f]{32}['\"]", re.I)),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{50,}\b")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Slack token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b")),
    ("Stripe live key", re.compile(r"\b(?:sk|rk)_live_[A-Za-z0-9]{20,}\b")),
    ("OpenAI-style key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("Private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    (
        "Hard-coded credential literal",
        re.compile(
            r"(?:api[_-]?key|secret|passwd|password|token)\s*[:=]\s*['\"][A-Za-z0-9/+_-]{24,}['\"]",
            re.I,
        ),
    ),
]

# Values that look like secrets but are documented placeholders
PLACEHOLDER_HINTS = ("your", "xxx", "example", "placeholder", "here", "<", ">", "abcd", "changeme", "1234")

# --- PHP include resolution -------------------------------------------------

PHP_INCLUDE_RE = re.compile(
    r"""\b(?:require|include)(?:_once)?\s*\(?\s*"""
    r"""(?P<dir>(?:__DIR__|dirname\s*\(\s*__FILE__\s*\))\s*\.\s*)?"""
    r"""(?P<q>['"])(?P<path>[^'"$\n{]+?\.(?:php|inc|phtml))(?P=q)\s*\)?\s*;""",
    re.I,
)

# Include targets that are produced at install time by the project's own
# setup instructions rather than committed: Composer's autoloader and the
# self-downloading MadelineProto loader.
RUNTIME_PROVIDED_INCLUDES = {"vendor/autoload.php", "madeline.php"}

# Project-specific includes that are documented as installed separately.
# Keep every entry justified — this list is reviewed like code.
DOCUMENTED_EXTERNAL_INCLUDES: dict[tuple[str, str], str] = {
    ("bots/audio-tools-bot", "getid3/getid3.php"):
        "getID3 library, not vendored — README step 1 installs it",
    ("bots/php-bot-maker", "../../Function.php"):
        "Haji.php is a template copied into bots/<name>/ at runtime; resolves to the root file there",
    ("bots/php-bot-maker", "../../connect.php"):
        "Haji.php is a template copied into bots/<name>/ at runtime; resolves to the root file there",
    ("web/public-api-suite", "Font/FarsiGD.php"):
        "FarsiGD text-shaping class, not shipped — README 'Dependencies' section",
    ("web/public-api-suite", "jdf.php"):
        "jdf Jalali-date library, not shipped — README 'Dependencies' section",
}


def is_binary(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            return is_binary_bytes(handle.read(8000))
    except OSError:
        return True


def looks_like_placeholder(match_text: str) -> bool:
    low = match_text.lower()
    return any(hint in low for hint in PLACEHOLDER_HINTS)


def scan_content(text: str) -> list[str]:
    """Return 'rule (evidence redacted, N chars)' findings for some text."""
    findings: list[str] = []
    for rule, pattern in HYGIENE_RULES:
        for match in pattern.finditer(text):
            evidence = match.group(0)
            if looks_like_placeholder(evidence):
                continue
            # Never echo the matched secret (or any fragment of it) into the
            # log; the rule name plus file path is enough to locate it.
            findings.append(f"{rule} (evidence redacted, {len(evidence)} chars)")
    return findings


def scan_text(path: Path) -> list[str]:
    """Return list of 'rule: evidence' findings for one text file."""
    try:
        data = path.read_bytes()
    except OSError:
        return []
    return scan_content(normalized_bytes(data).decode("utf-8-sig", errors="replace"))


def _shippable_files(root: Path) -> list[Path]:
    root = root.resolve()
    try:
        root.relative_to(REPO_ROOT)
    except ValueError:
        return repo_files(root)
    return repo_files(REPO_ROOT, under=root)


def files_to_scan(root: Path) -> list[Path]:
    """Text files below ``root`` that the secrets scan must inspect."""
    out: list[Path] = []
    root = root.resolve()
    for path in _shippable_files(root):
        rel_parts = path.relative_to(root).parts
        if any(part in VENDORED_DIRS for part in rel_parts[:-1]):
            continue
        if path.suffix.lower() in BINARY_EXTS:
            continue
        try:
            if path.stat().st_size > MAX_SCAN_BYTES:
                continue
        except OSError:
            continue
        if not is_binary(path):
            out.append(path)
    return out


def _block_comment_spans(source: str) -> list[tuple[int, int]]:
    """(start, end) offsets of /* ... */ comments, found in one linear pass."""
    spans: list[tuple[int, int]] = []
    pos = 0
    while True:
        start = source.find("/*", pos)
        if start < 0:
            return spans
        end = source.find("*/", start + 2)
        end = len(source) if end < 0 else end + 2
        spans.append((start, end))
        pos = end


def _is_commented_out(source: str, offset: int, block_spans: list[tuple[int, int]]) -> bool:
    line_start = source.rfind("\n", 0, offset) + 1
    prefix = source[line_start:offset]
    if "//" in prefix or prefix.lstrip().startswith("#"):
        return True
    index = bisect.bisect_right(block_spans, (offset, float("inf"))) - 1
    return index >= 0 and block_spans[index][0] <= offset < block_spans[index][1]


def _is_file_exact_case(path: Path, stop: Path) -> bool:
    """``path.is_file()`` with Linux semantics on every OS.

    Windows and macOS resolve ``config.php`` to ``Config.php``; the Linux
    hosts these bots are deployed on do not. Every path component below
    ``stop`` must match a directory entry exactly. Paths are normalised with
    ``os.path.normpath`` — NOT ``Path.resolve()``, which on Windows rewrites
    components to their on-disk case and would hide the very mismatch we test.
    """
    if not path.is_file():
        return False
    target = os.path.normpath(os.path.abspath(path))
    root = os.path.normpath(os.path.abspath(stop))
    try:
        relative = os.path.relpath(target, root)
    except ValueError:
        return True  # different drive: cannot judge, accept
    if relative.startswith(os.pardir):
        return True  # outside the project: cannot judge, accept
    current = root
    for part in relative.split(os.sep):
        try:
            if part not in os.listdir(current):
                return False
        except OSError:
            return False
        current = os.path.join(current, part)
    return True


def unresolved_php_includes(folder: Path, php_file: Path) -> list[str]:
    """Literal include targets of ``php_file`` that do not exist in ``folder``.

    ``__DIR__ . '/x.php'`` resolves against the including file. Bare relative
    paths are resolved the way PHP does in practice (include_path ``.`` = the
    entry script's directory, then the calling file's directory), so any
    ancestor directory up to the project root is accepted.
    """
    try:
        source = php_file.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    folder = folder.resolve()
    block_spans = _block_comment_spans(source)
    missing: list[str] = []
    for match in PHP_INCLUDE_RE.finditer(source):
        if _is_commented_out(source, match.start(), block_spans):
            continue
        target = match.group("path").strip()
        if re.match(r"^[a-z][a-z0-9+.-]*://", target, re.I) or "[" in target or "*" in target:
            continue  # stream wrappers and runtime template placeholders
        if target.lstrip("/") in RUNTIME_PROVIDED_INCLUDES or Path(target).name in RUNTIME_PROVIDED_INCLUDES:
            continue
        base = php_file.parent.resolve()
        if match.group("dir"):
            candidates = [base / target.lstrip("/")]
        else:
            candidates = []
            directory = base
            while True:
                candidates.append(directory / target)
                if directory == folder or folder not in directory.parents:
                    break
                directory = directory.parent
        if not any(_is_file_exact_case(candidate, folder) for candidate in candidates):
            missing.append(target)
    return missing


def check_php_includes(folder: Path) -> list[str]:
    problems: list[str] = []
    folder = folder.resolve()
    try:
        project_key = folder.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        project_key = folder.name
    for path in _shippable_files(folder):
        if path.suffix.lower() != ".php":
            continue
        rel_parts = path.relative_to(folder).parts
        if any(part in VENDORED_DIRS for part in rel_parts[:-1]):
            continue
        for target in unresolved_php_includes(folder, path):
            if (project_key, target) in DOCUMENTED_EXTERNAL_INCLUDES:
                continue
            rel = path.relative_to(folder).as_posix()
            problems.append(
                f"{rel} includes '{target}', which is not in the repository with that exact name "
                "(case mismatch? not committed? ignored by .gitignore? or document it as external)"
            )
    return problems


def check_project(folder: Path) -> list[str]:
    problems: list[str] = []

    readme = folder / "README.md"
    if not readme.exists():
        problems.append("missing README.md")
    else:
        # utf-8-sig: tolerate files saved with a UTF-8 BOM before the heading
        content = readme.read_text(encoding="utf-8-sig", errors="replace")
        if not re.search(r"^#\s+\S", content, re.M):
            problems.append("README has no top-level heading")
        if len(content.strip()) < 200:
            problems.append("README is too short to be a setup guide (<200 chars)")

    files = _shippable_files(folder)
    if not any(p.suffix.lower() in CODE_EXTS for p in files):
        problems.append("no runnable code or web entry point found")

    problems.extend(check_php_includes(folder))

    for path in files_to_scan(folder):
        rel = path.relative_to(folder.resolve()).as_posix()
        for finding in scan_text(path):
            problems.append(f"secret in {rel} — {finding}")

    return problems


def check_repo_level() -> list[str]:
    """Secrets scan of everything outside the per-project folders."""
    findings: list[str] = []
    project_roots = tuple(d.resolve() for d in PROJECT_DIRS)
    for path in files_to_scan(REPO_ROOT):
        if any(root in path.parents for root in project_roots):
            continue  # already covered by check_project()
        for finding in scan_text(path):
            findings.append(f"{path.relative_to(REPO_ROOT).as_posix()} — {finding}")
    return findings


def _en_section_categories() -> dict[str, str]:
    """EN README heading names -> category slug, shared with the catalog generator."""
    try:
        import generate_catalog
    except ImportError:  # pragma: no cover - generate_catalog ships alongside
        return {}
    return dict(generate_catalog.EN_SECTIONS)


def check_readme_consistency(readme: str, catalog: dict) -> tuple[list[str], int, int]:
    """Cross-check README prose counters and table rows against the catalog."""
    problems: list[str] = []
    projects = catalog.get("projects", [])
    n_projects = len(projects)

    m = re.search(r"\*\*(\d+) complete, ready-to-run projects", readme)
    if not m:
        problems.append("README headline count not found")
    elif int(m.group(1)) != n_projects:
        problems.append(f"README headline says {m.group(1)} projects, catalog has {n_projects}")

    rows = len(re.findall(r"^\| \[", readme, re.M))
    if rows != 2 * n_projects:  # EN + FA tables
        problems.append(f"README table rows = {rows}, expected {2 * n_projects} (EN + FA)")

    m = re.search(r"spans \*\*(\d+) languages\*\*", readme)
    n_langs = len({p.get("language") for p in projects})
    if not m:
        problems.append("README language count sentence not found")
    elif int(m.group(1)) != n_langs:
        problems.append(f"README says {m.group(1)} languages, catalog has {n_langs}")

    # Per-category: declared heading count == rows under it == catalog count
    sections = _en_section_categories()
    declared: dict[str, int] = {}
    counted: dict[str, int] = {}
    current: str | None = None
    for line in readme.splitlines():
        if re.match(r"^#{1,4} ", line):
            current = None
            heading = re.match(r"^### (.+?) — (\d+)$", line)
            if heading:
                category = next((c for name, c in sections.items() if name in heading.group(1)), None)
                if category:
                    current = category
                    declared[category] = int(heading.group(2))
                    counted.setdefault(category, 0)
        elif current and line.startswith("| ["):
            counted[current] += 1

    by_category: dict[str, int] = {}
    for p in projects:
        by_category[p["category"]] = by_category.get(p["category"], 0) + 1
    for category in sorted(set(declared) | set(by_category)):
        want = by_category.get(category, 0)
        if category not in declared:
            problems.append(f"README has no EN section heading for category '{category}'")
            continue
        if declared[category] != want:
            problems.append(f"README heading declares {declared[category]} '{category}' projects, catalog has {want}")
        if counted.get(category, 0) != want:
            problems.append(f"README '{category}' table has {counted.get(category, 0)} rows, catalog has {want}")

    return problems, n_projects, n_langs


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Validate project folders and secrets hygiene")
    parser.add_argument("--quiet", action="store_true", help="only print failures and the summary")
    parser.add_argument("--project", metavar="SLUG", help="validate a single project folder and exit")
    args = parser.parse_args(argv)

    missing = [d for d in PROJECT_DIRS if not d.exists()]
    if missing:
        print("✗ missing project dirs: " + ", ".join(d.name for d in missing), file=sys.stderr)
        raise SystemExit(1)

    folders = sorted(p for d in PROJECT_DIRS for p in d.iterdir() if p.is_dir())
    if args.project:
        folders = [p for p in folders if p.name == args.project]
        if not folders:
            print(f"✗ no project folder named '{args.project}' under bots/, web/ or desktop/", file=sys.stderr)
            raise SystemExit(1)

    failed = 0
    for folder in folders:
        problems = check_project(folder)
        if problems:
            failed += 1
            print(f"✗ {folder.name}")
            for problem in problems:
                print(f"    - {problem}")
        elif not args.quiet:
            print(f"✓ {folder.name}")

    if args.project:
        print()
        if failed:
            print(f"✗ {args.project} has problems")
            raise SystemExit(1)
        print(f"✓ {args.project} is clean")
        return

    repo_findings = check_repo_level()
    if repo_findings:
        failed += 1
        print("✗ repo-level secret scan")
        for finding in repo_findings:
            print(f"    - {finding}")
    elif not args.quiet:
        print("✓ repo-level secret scan (tools, data, workflows, root)")

    total = len(folders)

    # README <-> catalog consistency (catches drift between prose counters
    # and data/catalog.json, which is generated from the README tables)
    catalog_path = REPO_ROOT / "data" / "catalog.json"
    readme_path = REPO_ROOT / "README.md"
    if catalog_path.exists() and readme_path.exists():
        try:
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            readme = readme_path.read_text(encoding="utf-8-sig", errors="replace")
        except (OSError, ValueError) as exc:
            print(f"✗ README/catalog consistency — unreadable: {exc}")
            failed += 1
        else:
            problems, n_projects, n_langs = check_readme_consistency(readme, catalog)
            if problems:
                failed += 1
                print("✗ README/catalog consistency")
                for problem in problems:
                    print(f"    - {problem}")
            elif not args.quiet:
                print(f"✓ README/catalog consistency ({n_projects} projects, {n_langs} languages)")

    print()
    if failed:
        print(f"✗ {failed} problem area(s) — {total - failed}/{total} projects clean")
        raise SystemExit(1)
    print(f"✓ {total}/{total} projects clean · no secrets committed")


if __name__ == "__main__":
    main()
