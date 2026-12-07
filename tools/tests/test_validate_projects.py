"""Tests for tools/validate_projects.py — the secrets-hygiene and quality gate.

Unit tests use synthetic files in tmp_path; the secret samples below are
dummies crafted to trip the rules while carrying no real credentials.
"""
import pytest

from conftest import load_tool

val = load_tool("validate_projects")


@pytest.fixture(autouse=True)
def isolated_validation_root(tmp_path, monkeypatch):
    # Synthetic files are a standalone collection, even if pytest's basetemp
    # lives under the real repository's ignored build/cache directory.
    monkeypatch.setattr(val, "REPO_ROOT", tmp_path.resolve())
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))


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



# --- coverage added in the production-hardening audit ---------------------

NEW_RULE_SECRETS = {
    # concatenated for the same reason as REAL_SECRETS above
    "Telegram API hash": 'api_hash = "' + "0f1e2d3c4b5a6978" + "8796a5b4c3d2e1f0" + '"',
    "Google API key": "AIza" + "SyQwErTyUiOpAsDfGhJkLzXcVbNm1234567"[:35].replace("1234", "9876"),
    "Slack token": "xoxb-" + "1029384756-QwErTyUiOpAsDf",
    "Stripe live key": "sk_" + "live_" + "QwErTyUiOpAsDfGhJkLzXcVb",
    "GitHub fine-grained token": "github_pat_" + "11QWERTYUIOP0asdfghjklz_" + "QwErTyUiOpAsDfGhJkLzXcVbNmQwErTyUiOp",
}


@pytest.mark.parametrize(("rule", "sample"), sorted(NEW_RULE_SECRETS.items()))
def test_new_hygiene_rules_trip(rule, sample):
    findings = _scan(sample)
    assert any(f.startswith(rule) for f in findings), f"{rule} must be detected, got {findings}"


@pytest.mark.parametrize(
    "name",
    ["wrangler.toml", "emoji-forge.service", "install.sql", "launch", "composer.lock", "settings.conf"],
)
def test_secrets_in_previously_unscanned_file_types_are_found(tmp_path, name):
    # Regression: the scanner used an extension allowlist, so these files
    # (Worker configs, systemd units, SQL dumps, extensionless scripts) were
    # never inspected.
    folder = _make_good_folder(tmp_path)
    (folder / name).write_text(f'token = "{REAL_SECRETS["GitHub token"]}"\n', encoding="utf-8")
    assert any(f"secret in {name}" in p for p in val.check_project(folder))


def test_files_over_one_megabyte_are_still_scanned(tmp_path):
    # Regression: a 1 MB cap silently skipped php-bot-maker/Haji.php (1.1 MB).
    folder = _make_good_folder(tmp_path)
    padding = "// filler line for size\n" * 50_000
    (folder / "big.php").write_text(
        padding + f'$t = "{REAL_SECRETS["Telegram bot token"]}";\n', encoding="utf-8"
    )
    assert (folder / "big.php").stat().st_size > 1_000_000
    assert any("secret in big.php" in p for p in val.check_project(folder))


def test_repo_level_scan_skips_project_folders(tmp_path, monkeypatch):
    # Regression: the repo-level pass compared an absolute path's first part
    # with "src", which never matched, so every project was scanned twice and
    # each project secret was reported twice.
    for d in ("bots", "web", "desktop"):
        (tmp_path / d).mkdir()
    folder = tmp_path / "bots" / "leaky-bot"
    folder.mkdir()
    (folder / "bot.py").write_text(f'T = "{REAL_SECRETS["GitHub token"]}"\n', encoding="utf-8")
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "x.py").write_text(f'T = "{REAL_SECRETS["AWS access key"]}"\n', encoding="utf-8")
    monkeypatch.setattr(val, "REPO_ROOT", tmp_path.resolve())
    monkeypatch.setattr(val, "PROJECT_DIRS", [tmp_path / d for d in ("bots", "web", "desktop")])
    findings = val.check_repo_level()
    assert len(findings) == 1 and findings[0].startswith("tools/x.py")


# --- PHP include resolution -------------------------------------------------

def _php_folder(tmp_path):
    folder = _make_good_folder(tmp_path)
    (folder / "api").mkdir()
    return folder


def test_missing_php_include_is_reported(tmp_path):
    # The exact failure mode of faoxima-panel-bot before its lib/ was restored
    folder = _php_folder(tmp_path)
    (folder / "api" / "index.php").write_text(
        "<?php\nrequire_once __DIR__ . '/lib/Bootstrap.php';\n", encoding="utf-8"
    )
    problems = val.check_project(folder)
    assert any("api/index.php includes '/lib/Bootstrap.php'" in p for p in problems)


def test_present_php_includes_pass(tmp_path):
    folder = _php_folder(tmp_path)
    (folder / "api" / "lib").mkdir()
    (folder / "api" / "lib" / "Bootstrap.php").write_text("<?php\n", encoding="utf-8")
    (folder / "jdf.php").write_text("<?php\n", encoding="utf-8")
    (folder / "api" / "index.php").write_text(
        "<?php\n"
        "require_once __DIR__ . '/lib/Bootstrap.php';\n"
        "require_once(dirname(__FILE__) . '/lib/Bootstrap.php');\n"
        "include('jdf.php');           // relative to the entry script's dir\n"
        "require 'vendor/autoload.php'; // composer install\n"
        "include 'madeline.php';        // MadelineProto self-download\n"
        "require_once $base . '/dynamic.php';\n"
        "// require 'commented-out.php';\n"
        "/* include 'also-commented.php'; */\n",
        encoding="utf-8",
    )
    assert val.check_project(folder) == []


def test_php_include_case_mismatch_is_reported_on_every_os(tmp_path):
    # Regression: pirce-currency-bot/table.php included "config.php" while the
    # file is "Config.php" — fine on Windows/macOS, fatal on Linux hosting.
    folder = _php_folder(tmp_path)
    (folder / "Config.php").write_text("<?php\n", encoding="utf-8")
    (folder / "table.php").write_text('<?php\ninclude("config.php");\n', encoding="utf-8")
    (folder / "index.php").write_text('<?php\ninclude("Config.php");\n', encoding="utf-8")
    problems = val.check_project(folder)
    assert any("table.php includes 'config.php'" in p for p in problems)
    assert not any("index.php includes" in p for p in problems)


def test_vendored_php_is_not_include_checked(tmp_path):
    folder = _php_folder(tmp_path)
    (folder / "vendor" / "pkg").mkdir(parents=True)
    (folder / "vendor" / "pkg" / "a.php").write_text("<?php\nrequire 'missing.php';\n", encoding="utf-8")
    assert val.check_project(folder) == []


def test_documented_external_includes_are_justified():
    for (project, target), reason in val.DOCUMENTED_EXTERNAL_INCLUDES.items():
        assert project.split("/")[0] in ("bots", "web", "desktop") and target
        assert len(reason) > 20, f"allowlist entry {project}:{target} needs a real justification"


# --- README / catalog consistency -------------------------------------------

def _readme(bots_declared=2, bot_rows=2, web_rows=1):
    rows_bot = "".join(f"| [b{i}](./bots/b{i}) | Python | d |\n" for i in range(bot_rows))
    rows_web = "".join(f"| [w{i}](./web/w{i}) | HTML | d |\n" for i in range(web_rows))
    fa_rows = rows_bot + rows_web
    return (
        f"**{bot_rows + web_rows} complete, ready-to-run projects** and spans **2 languages**\n"
        f"### 🤖 Telegram bots — {bots_declared}\n{rows_bot}"
        f"### 🌐 Web tools — {web_rows}\n{rows_web}"
        f"#### فارسی\n{fa_rows}"
    )


def _catalog(bots=2, webs=1):
    return {"projects": [{"category": "telegram-bot", "language": "Python"}] * bots
            + [{"category": "web-tool", "language": "HTML"}] * webs}


def test_readme_consistency_passes_when_counts_agree():
    problems, n, langs = val.check_readme_consistency(_readme(), _catalog())
    assert problems == [] and n == 3 and langs == 2


def test_readme_consistency_flags_a_wrong_category_heading():
    # Regression: per-category numbers were computed but never compared.
    problems, _, _ = val.check_readme_consistency(_readme(bots_declared=5), _catalog())
    assert any("declares 5 'telegram-bot'" in p for p in problems)


def test_optional_image_endpoint_fails_closed_without_assets(tmp_path):
    import json
    import shutil
    import subprocess
    from conftest import REPO_ROOT

    php = shutil.which("php")
    if php is None:
        pytest.skip("PHP CLI not installed")
    shutil.copyfile(REPO_ROOT / "web/public-api-suite/photo.php", tmp_path / "photo.php")
    proc = subprocess.run(
        [php, "-d", "display_errors=1", "-r",
         "include 'photo.php'; exit(http_response_code() === 503 ? 0 : 1);"],
        cwd=tmp_path, check=True, capture_output=True, text=True,
    )
    assert json.loads(proc.stdout) == {"error": "image_renderer_unavailable"}
    assert not proc.stderr
