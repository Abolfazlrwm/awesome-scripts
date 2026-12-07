"""Read the selected Git index, not mutable working-tree files, for publication.

Requires Git 2.38+ (ls-files --format). Never falls back to scanning a local
folder. Paths are metadata; only regular-file blob IDs are read. Consequently
links, submodules, drafts and unstaged edits cannot supply published content.
"""
from __future__ import annotations

import os
import re
import subprocess
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import NamedTuple


class Blob(NamedTuple):
    path: str
    oid: bytes
    size: int


class SnapshotError(RuntimeError):
    pass


def project_blobs(root: Path, roots: Iterable[str] = ('bots', 'web', 'desktop')) -> list[Blob]:
    root = root.resolve()
    try:
        # In particular, never accidentally inherit a parent checkout when the
        # supplied folder is an extracted archive nested in a different project.
        top = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=root,
                             check=True, capture_output=True, timeout=30).stdout.rstrip(b'\r\n')
        if not root.samefile(os.fsdecode(top)):
            raise SnapshotError('Publication needs the repository root, not a nested directory.')
        raw = subprocess.run([
            'git', 'ls-files', '-z', '--format=%(objectmode) %(objectname) %(objectsize) %(stage)%x09%(path)',
            '--', *roots,
        ], cwd=root, check=True, capture_output=True, timeout=120).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        raise SnapshotError('Cannot read the Git index. Use a Git 2.38+ checkout and stage project changes first.') from exc
    result = []
    for entry in filter(None, raw.split(b'\0')):
        metadata, path = entry.split(b'\t', 1)
        mode, oid, size, stage = metadata.split()
        if stage != b'0':
            raise SnapshotError('Resolve project merge conflicts before building publication data.')
        if mode not in (b'100644', b'100755'):
            continue
        if not re.fullmatch(rb'(?:[a-f0-9]{40}|[a-f0-9]{64})', oid) or not size.isdigit():
            raise SnapshotError('Git supplied invalid blob metadata; publication stopped.')
        result.append(Blob(path.decode('utf-8'), oid, int(size)))
    return sorted(result)


def contents(root: Path, blobs: Iterable[Blob]) -> Iterator[tuple[Blob, bytes]]:
    """Stream blob contents using one Git process and bounded per-file memory."""
    with subprocess.Popen(['git', '--no-replace-objects', 'cat-file', '--batch'], cwd=root,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as git:
        assert git.stdin is not None and git.stdout is not None
        try:
            for blob in blobs:
                git.stdin.write(blob.oid + b'\n')
                git.stdin.flush()
                header = git.stdout.readline().split()
                if header != [blob.oid, b'blob', str(blob.size).encode('ascii')]:
                    raise SnapshotError('Indexed object missing or changed; no output was published.')
                data = git.stdout.read(blob.size)
                if len(data) != blob.size or git.stdout.read(1) != b'\n':
                    raise SnapshotError('Incomplete Git object stream; no output was published.')
                yield blob, data
        finally:
            git.stdin.close()
            git.stdout.close()
        if git.wait(timeout=30) != 0:
            raise SnapshotError('Git object reader failed; publication stopped.')
