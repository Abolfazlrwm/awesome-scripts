"""Shared helpers for the pipeline test suite.

Tool scripts in tools/ are standalone scripts, not a package — load them
by file path so tests exercise the exact code that CI runs.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = TOOLS_DIR.parent

# Tools import their shared helper as a sibling module (`import repo_files`);
# tests must use that very module object so cache resets reach the tools.
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))


def load_tool(name: str):
    """Import tools/<name>.py as a module without touching sys.path."""
    spec = importlib.util.spec_from_file_location(name, TOOLS_DIR / f"{name}.py")
    assert spec and spec.loader, f"cannot load tools/{name}.py"
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
