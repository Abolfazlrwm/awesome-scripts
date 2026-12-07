"""Compile and exercise the two self-contained C programs, offline."""
import os
import shutil
import subprocess

import pytest

from conftest import REPO_ROOT


@pytest.fixture(scope="module")
def programs(tmp_path_factory):
    cc = shutil.which("gcc") or shutil.which("clang")
    if not cc:
        pytest.skip("C compiler unavailable")
    out = tmp_path_factory.mktemp("c-exercises")
    programs = {}
    for name in ("bignumber-math", "hello-string-check"):
        source = REPO_ROOT / "desktop/c-practice-projects" / name / "main.c"
        exe = out / (name + (".exe" if os.name == "nt" else ""))
        subprocess.run([cc, "-std=c99", "-Wall", "-Wextra", "-Werror", str(source), "-o", str(exe)], check=True)
        programs[name] = exe
    return programs


def execute(exe, data):
    return subprocess.run([exe], input=data, text=True, capture_output=True, timeout=5)


def test_exact_arithmetic_and_leading_zeroes(programs):
    a = 10**50 - 1
    run = execute(programs["bignumber-math"], f"{a} {a} 000153 00010\n")
    assert run.returncode == 0
    assert f"Multiplication Result: {a*a}" in run.stdout
    assert "Quotient: 15" in run.stdout and "Remainder: 3" in run.stdout


@pytest.mark.parametrize("data", ["1 1 10 000", "3", "hello 2 3 4", "0" * 51 + " 2 3 4"])
def test_invalid_number_exits_without_dividing(programs, data):
    run = execute(programs["bignumber-math"], data)
    assert run.returncode != 0 and run.stderr and "Quotient:" not in run.stdout


@pytest.mark.parametrize(("data", "status", "suffix"), [
    ("abc\nb\n", 0, "YES"), ("abc\nz", 0, "NO"), ("abc\n\n", 0, "YES"),
    ("", 1, ""), ("abc\n", 1, ""), ("a" * 100 + "\na\n", 1, ""),
])
def test_substring_inputs(programs, data, status, suffix):
    run = execute(programs["hello-string-check"], data)
    assert run.returncode == status
    if status:
        assert run.stderr
    else:
        assert run.stdout.rstrip().endswith(suffix)
