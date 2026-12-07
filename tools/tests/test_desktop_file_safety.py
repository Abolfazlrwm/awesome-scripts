"""Exercise the shipped desktop utilities only against disposable files."""
import importlib.util
import json
import os

import pytest

from conftest import REPO_ROOT


def load_cli(project, name):
    path = REPO_ROOT / "desktop" / project / (name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dup = load_cli("dupe-file-finder", "dupe_finder")
rename = load_cli("bulk-renamer-cli", "bulk_renamer")


def test_duplicate_preview_then_apply(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    keeper = tmp_path / "a.txt"
    copy = tmp_path / "copy.txt"
    for f in (keeper, copy):
        f.write_bytes(b"same")
    args = [str(tmp_path), "--min-size", "1"]
    dup.main(args)
    assert copy.is_file() and not list(tmp_path.glob("*.log"))
    dup.main(args + ["--apply"])
    assert keeper.read_bytes() == b"same" and not copy.exists()
    assert next(tmp_path.glob("*.log")).read_text().splitlines() == [str(copy)]


def test_changed_same_size_duplicate_is_preserved(tmp_path):
    keeper, copy = tmp_path / "a", tmp_path / "b"
    keeper.write_bytes(b"one")
    copy.write_bytes(b"one")
    assert dup.find_duplicates([keeper, copy], "sha256") == [[keeper, copy]]
    copy.write_bytes(b"two")
    with pytest.raises(OSError, match="no longer match"):
        dup.remove_verified(keeper, copy, tmp_path)
    assert copy.read_bytes() == b"two"


def test_disappearing_keeper_does_not_delete_the_only_copy(tmp_path):
    copy = tmp_path / "b"
    copy.write_bytes(b"keep me")
    with pytest.raises(OSError):
        dup.remove_verified(tmp_path / "missing", copy, tmp_path)
    assert copy.is_file()


def test_csv_cannot_truncate_a_scanned_file(tmp_path):
    keeper, copy = tmp_path / "a", tmp_path / "b"
    for f in (keeper, copy):
        f.write_bytes(b"original")
    with pytest.raises(FileExistsError):
        dup.main([str(tmp_path), "--min-size", "1", "--csv", str(keeper), "--apply"])
    assert keeper.read_bytes() == copy.read_bytes() == b"original"


def test_directory_depth_and_hard_links(tmp_path):
    nested = tmp_path / "folder"
    nested.mkdir()
    file = nested / "keep.jpg"
    file.write_bytes(b"a")
    assert dup.iter_files(tmp_path, {"jpg"}, 1, 1) == []
    assert dup.iter_files(tmp_path, {"jpg"}, 1, 2) == [file]
    os.link(file, tmp_path / "alias.jpg")
    assert dup.iter_files(tmp_path, {"jpg"}, 1, 2) == []


def test_undo_from_another_directory_and_preserve_spaces(tmp_path, monkeypatch):
    folder = tmp_path / "photos"
    folder.mkdir()
    original = folder / "two words.txt"
    original.write_bytes(b"hello")
    monkeypatch.chdir(tmp_path)
    rename.main(["photos", "--find", "two", "--replace", "three", "--apply"])
    assert (folder / "three words.txt").read_bytes() == b"hello"
    log = next(tmp_path.glob("rename-undo-*.json"))
    monkeypatch.chdir(folder)
    rename.main(["--undo", str(log)])
    assert original.read_bytes() == b"hello"
    rename.main(["--undo", str(log)])  # idempotent


def test_occupied_undo_destination_is_never_overwritten(tmp_path):
    old, new, log = tmp_path / "old", tmp_path / "new", tmp_path / "log.json"
    old.write_bytes(b"before")
    rename.do_apply([(old, new)], log)
    old.write_bytes(b"unrelated")
    with pytest.raises(SystemExit, match="occupied"):
        rename.do_undo(log)
    assert old.read_bytes() == b"unrelated" and new.read_bytes() == b"before"


def test_existing_log_blocks_apply_before_any_move(tmp_path):
    old, new, log = tmp_path / "old", tmp_path / "new", tmp_path / "log.json"
    old.touch()
    log.write_bytes(b"already here")
    with pytest.raises(FileExistsError):
        rename.do_apply([(old, new)], log)
    assert old.is_file() and not new.exists() and log.read_bytes() == b"already here"


def test_recover_legacy_mapping_in_log_directory(tmp_path, monkeypatch):
    new = tmp_path / "b"
    new.write_bytes(b"original")
    log = tmp_path / "legacy.json"
    log.write_text(json.dumps({"a": "b"}))
    separate = tmp_path / "elsewhere"
    separate.mkdir()
    monkeypatch.chdir(separate)
    rename.do_undo(log)
    assert (tmp_path / "a").read_bytes() == b"original" and not new.exists()


def test_racing_destination_blocks_move(tmp_path):
    old, new = tmp_path / "old", tmp_path / "new"
    old.write_bytes(b"keep old")
    new.write_bytes(b"keep new")
    with pytest.raises(FileExistsError):
        rename.move_without_replacement(old, new)
    assert old.read_bytes() == b"keep old" and new.read_bytes() == b"keep new"
