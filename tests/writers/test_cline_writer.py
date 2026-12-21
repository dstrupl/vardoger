# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for the Cline rules writer."""

import tempfile
from pathlib import Path

import pytest

from vardoger.writers._projects import NotAProjectError, find_project_root
from vardoger.writers.cline import (
    clear_cline_rules,
    read_cline_rules,
    write_cline_rules,
)


def _as_project(dir_: Path) -> Path:
    """Create ``dir_`` (if needed) and attach a ``.git`` marker."""
    dir_.mkdir(parents=True, exist_ok=True)
    (dir_ / ".git").mkdir(exist_ok=True)
    return dir_


def test_new_project_uses_current_rules_directory(tmp_path: Path) -> None:
    project = _as_project(tmp_path / "proj")

    path = write_cline_rules("body", scope="project", project_path=project)

    assert path == project / ".cline" / "rules" / "vardoger.md"
    assert path.read_text(encoding="utf-8") == "body"
    assert not (project / ".clinerules").exists()
    assert read_cline_rules(scope="project", project_path=project) == "body"

    write_cline_rules("second", scope="project", project_path=project)
    assert path.read_text(encoding="utf-8") == "second"

    assert clear_cline_rules(scope="project", project_path=project) is True
    assert not path.exists()
    assert clear_cline_rules(scope="project", project_path=project) is False


def test_existing_current_rules_file_wins_over_later_legacy_file(tmp_path: Path) -> None:
    project = _as_project(tmp_path / "proj")
    path = write_cline_rules("first", scope="project", project_path=project)
    (project / ".clinerules").write_text("# Team rules\n", encoding="utf-8")

    assert write_cline_rules("second", scope="project", project_path=project) == path
    assert path.read_text(encoding="utf-8") == "second"
    assert (project / ".clinerules").read_text(encoding="utf-8") == "# Team rules\n"


def test_creates_fenced_section_in_existing_legacy_file():
    with tempfile.TemporaryDirectory() as tmp:
        project = _as_project(Path(tmp))
        (project / ".clinerules").write_text("# Team rules\n")
        path = write_cline_rules("body", scope="project", project_path=project)
        assert path == project / ".clinerules"
        text = path.read_text()
        assert "<!-- vardoger:start -->" in text
        assert "body" in text
        assert "<!-- vardoger:end -->" in text
        assert not (project / ".cline").exists()


def test_replaces_existing_section():
    with tempfile.TemporaryDirectory() as tmp:
        project = _as_project(Path(tmp))
        rules = project / ".clinerules"
        rules.write_text("# Team rules\n\nKeep this.\n")

        write_cline_rules("first", scope="project", project_path=project)
        write_cline_rules("second", scope="project", project_path=project)

        text = rules.read_text()
        assert "Keep this." in text
        assert "second" in text
        assert "first" not in text
        assert text.count("<!-- vardoger:start -->") == 1


def test_read_extracts_fenced_block():
    with tempfile.TemporaryDirectory() as tmp:
        project = _as_project(Path(tmp))
        (project / ".clinerules").write_text("# User\n\nUser content.\n")
        write_cline_rules("vardoger body", scope="project", project_path=project)
        assert read_cline_rules(scope="project", project_path=project) == "vardoger body"


def test_read_returns_none_when_absent():
    with tempfile.TemporaryDirectory() as tmp:
        # Read does NOT trigger project validation (it just returns None).
        assert read_cline_rules(scope="project", project_path=Path(tmp)) is None


def test_clear_preserves_user_content():
    with tempfile.TemporaryDirectory() as tmp:
        project = _as_project(Path(tmp))
        rules = project / ".clinerules"
        rules.write_text("# Team rules\n\nKeep this.\n")
        write_cline_rules("body", scope="project", project_path=project)
        assert clear_cline_rules(scope="project", project_path=project) is True
        remaining = rules.read_text()
        assert "Keep this." in remaining
        assert "vardoger:start" not in remaining


def test_clear_removes_file_when_only_vardoger():
    with tempfile.TemporaryDirectory() as tmp:
        project = _as_project(Path(tmp))
        (project / ".clinerules").write_text("")
        write_cline_rules("body", scope="project", project_path=project)
        assert clear_cline_rules(scope="project", project_path=project) is True
        assert not (project / ".clinerules").is_file()


def test_dedicated_file_when_directory_exists():
    with tempfile.TemporaryDirectory() as tmp:
        project = _as_project(Path(tmp))
        (project / ".clinerules").mkdir()

        path = write_cline_rules("body", scope="project", project_path=project)
        assert path == project / ".clinerules" / "vardoger.md"
        assert path.read_text() == "body"
        assert read_cline_rules(scope="project", project_path=project) == "body"

        write_cline_rules("second", scope="project", project_path=project)
        assert path.read_text() == "second"

        assert clear_cline_rules(scope="project", project_path=project) is True
        assert not path.is_file()


def test_global_scope_uses_documented_user_rules_directory(fake_home: Path) -> None:
    path = write_cline_rules("body", scope="global")

    assert path == fake_home / "Documents" / "Cline" / "Rules" / "vardoger.md"
    assert path.read_text(encoding="utf-8") == "body"
    assert read_cline_rules(scope="global") == "body"

    write_cline_rules("replacement", scope="global")
    assert path.read_text(encoding="utf-8") == "replacement"

    assert clear_cline_rules(scope="global") is True
    assert not path.exists()


def test_global_scope_is_default(fake_home: Path) -> None:
    path = write_cline_rules("body")

    assert path == fake_home / "Documents" / "Cline" / "Rules" / "vardoger.md"
    assert read_cline_rules() == "body"


# ---------------------------------------------------------------------------
# Project-marker validation — regression for
# https://github.com/dstrupl/vardoger/issues/21
#
# Project writes remain guarded even though Cline now has a safe global default.
# ---------------------------------------------------------------------------


def test_refuses_non_project_dir(tmp_path: Path) -> None:
    """Writing into a directory with no markers must raise, not silently land."""
    bare = tmp_path / "nothome"
    bare.mkdir()
    with pytest.raises(NotAProjectError):
        write_cline_rules("content", scope="project", project_path=bare)


def test_refuses_project_scope_from_bare_cwd(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Explicit project scope still refuses an unmarked cwd."""
    bare = tmp_path / "nothome"
    bare.mkdir()
    monkeypatch.chdir(bare)
    with pytest.raises(NotAProjectError):
        write_cline_rules("content", scope="project")


def test_accepts_nested_subdir_of_project(tmp_path: Path) -> None:
    """Writing inside a project subdirectory is fine."""
    project = _as_project(tmp_path / "proj")
    nested = project / "packages" / "service"
    nested.mkdir(parents=True)
    output = write_cline_rules("body", scope="project", project_path=nested)
    assert output.is_file()
    # Rules land at the supplied ``nested`` path, not at the detected
    # project root — the validator's job is "is this inside a project?",
    # not "relocate the write".
    assert output == nested / ".cline" / "rules" / "vardoger.md"


def test_find_project_root_detects_git(tmp_path: Path) -> None:
    """``.git`` anchors a project root for Cline."""
    project = _as_project(tmp_path / "proj")
    nested = project / "a" / "b"
    nested.mkdir(parents=True)
    assert find_project_root(nested) == project.resolve()
