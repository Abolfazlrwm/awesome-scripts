"""Tests for tools/validate_projects.py — the secrets-hygiene and quality gate.

Unit tests use synthetic files in tmp_path; the secret samples below are
dummies crafted to trip the rules while carrying no real credentials.
"""
import pytest

from conftest import load_tool

val = load_tool("validate_projects")


# --- hygiene rules: real-shaped secrets must trip, placeholders must not ---

# NOTE: samples are concatenated so the FILE TEXT never contains a full
# secret-shaped literal — the repo-level scanner scans this file too, and the
# gate must stay green without weakening any rule. At runtime the joined
# values are complete and trip the rules exactly like real secrets would.
REAL_SECRETS = {
    "Telegram bot token": "8765432" + "1:QwErTyUiOpAsDfGhJkLzXcVbNmQwErTyUi",
    "GitHub token": "ghp_" + "QwErTyUiOpAsDfGhJkLzXcVbNm12",
    "AWS access key": "AKIA" + "QWERTYUIOPASDFGH",
    "OpenAI-style key": "sk-" + "QwErTyUiOpAsDfGhJkLzXcVbNmQwErTy",
    "Private key block": "-----BEGIN RSA " + "PRIVATE KEY-----",
}


def _scan(text, name="config.py"):
    """Write a synthetic file in a temp dir and run the scanner on it."""
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / name
        f.write_text(text, encoding="utf-8")
        return val.scan_text(f)


PLACEHOLDER_SECRET = 'api_key = "your-example-key-here-0123456789abcdef"'


@pytest.mark.parametrize(("rule", "sample"), sorted(REAL_SECRETS.items()))
def test_hygiene_rules_trip_real_shaped_secrets(rule, sample):
    findings = _scan(sample)
    assert findings, f"{rule} must be detected"
    assert findings[0].startswith(rule)


def test_documented_placeholders_are_not_flagged():
    assert _scan(PLACEHOLDER_SECRET) == []


def test_findings_never_echo_the_secret():
    secret = REAL_SECRETS["GitHub token"]
    findings = _scan(f"token = '{secret}'")
    assert findings and all("ghp_" not in f and secret not in f for f in findings)


def test_scan_text_tolerates_unreadable_files(tmp_path):
    f = tmp_path / "broken.json"
    f.write_bytes(b"\xff\xfe\x00binary-ish")  # decodes with errors="replace"
    assert val.scan_text(f) == [] or isinstance(val.scan_text(f), list)


# --- binary / tree filtering ---

def test_is_binary_detects_nul_bytes(tmp_path):
    binary = tmp_path / "blob.py"
    binary.write_bytes(b"\x00\x01binary")
    text = tmp_path / "ok.py"
    text.write_text("print('hi')", encoding="utf-8")
    assert val.is_binary(binary) is True
    assert val.is_binary(text) is False


def test_files_to_scan_skips_vendored_and_vcs_dirs(tmp_path):
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config.txt").write_text("x")
    (tmp_path / "vendor").mkdir()
    (tmp_path / "vendor" / "lib.py").write_text("x")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "app.js").write_text("x")
    keep = tmp_path / "main.py"
    keep.write_text("print('hi')", encoding="utf-8")
    ignore_ext = tmp_path / "asset.bin"
    ignore_ext.write_text("nope", encoding="utf-8")

    found = {p.name for p in val.files_to_scan(tmp_path)}
    assert found == {"main.py"}


# --- per-folder quality gate ---

LONG_README = "# Fake Project\n\n" + ("Setup guide line. " * 20)  # >200 chars


def _make_good_folder(tmp_path):
    folder = tmp_path / "good-bot"
    folder.mkdir()
    (folder / "README.md").write_text(LONG_README, encoding="utf-8")
    (folder / "bot.py").write_text("TOKEN = 'your-bot-token-here'\n", encoding="utf-8")
    return folder


def test_check_project_passes_a_clean_folder(tmp_path):
    assert val.check_project(_make_good_folder(tmp_path)) == []


def test_check_project_flags_missing_readme_and_code(tmp_path):
    folder = tmp_path / "empty-bot"
    folder.mkdir()
    problems = val.check_project(folder)
    assert "missing README.md" in problems
    assert "no runnable code or web entry point found" in problems


def test_check_project_flags_short_readme(tmp_path):
    folder = tmp_path / "thin-bot"
    folder.mkdir()
    (folder / "README.md").write_text("# thin\n", encoding="utf-8")
    (folder / "bot.py").write_text("x = 1\n", encoding="utf-8")
    assert "README is too short to be a setup guide (<200 chars)" in val.check_project(folder)


def test_check_project_flags_committed_secret(tmp_path):
    folder = _make_good_folder(tmp_path)
    (folder / "settings.py").write_text(
        f'GH = "{REAL_SECRETS["GitHub token"]}"\n', encoding="utf-8"
    )
    problems = val.check_project(folder)
    assert any("secret in settings.py" in p for p in problems)
