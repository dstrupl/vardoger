# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for the legacy Windsurf rules writer (routed to Devin Local)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from vardoger.legacy import WINDSURF_DEPRECATION_NOTICE
from vardoger.writers._projects import NotAProjectError, find_project_root
from vardoger.writers.devin import PROJECT_FRONTMATTER, write_devin_rules
from vardoger.writers.windsurf import (
    clear_windsurf_rules,
    legacy_global_rules_path,
    read_windsurf_rules,
    write_windsurf_rules,
)

LEGACY_BLOCK = "<!-- vardoger:start -->\nold body\n<!-- vardoger:end -->"


def _as_project(dir_: Path) -> Path:
    """Create ``dir_`` (if needed) and attach a ``.git`` marker."""
    dir_.mkdir(parents=True, exist_ok=True)
    (dir_ / ".git").mkdir(exist_ok=True)
    return dir_


def _legacy_rules(home: Path, text: str) -> Path:
    path = home / ".codeium" / "windsurf" / "memories" / "global_rules.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# Project scope: .windsurf/rules/vardoger.md with Devin-compatible frontmatter
# ---------------------------------------------------------------------------


def test_project_scope_writes_frontmatter_file(tmp_path: Path) -> None:
    project = _as_project(tmp_path)
    path = write_windsurf_rules("body", scope="project", project_path=project)

    assert path == project / ".windsurf" / "rules" / "vardoger.md"
    assert path.read_text() == PROJECT_FRONTMATTER + "body"
    assert read_windsurf_rules(scope="project", project_path=project) == "body"


def test_project_scope_overwrites_in_place(tmp_path: Path) -> None:
    project = _as_project(tmp_path)
    write_windsurf_rules("first", scope="project", project_path=project)
    write_windsurf_rules("second", scope="project", project_path=project)
    path = project / ".windsurf" / "rules" / "vardoger.md"
    assert path.read_text() == PROJECT_FRONTMATTER + "second"


def test_project_scope_reads_legacy_file_without_frontmatter(tmp_path: Path) -> None:
    project = _as_project(tmp_path)
    path = project / ".windsurf" / "rules" / "vardoger.md"
    path.parent.mkdir(parents=True)
    path.write_text("legacy body")
    assert read_windsurf_rules(scope="project", project_path=project) == "legacy body"


def test_project_scope_clear_removes_file(tmp_path: Path) -> None:
    project = _as_project(tmp_path)
    write_windsurf_rules("body", scope="project", project_path=project)
    assert clear_windsurf_rules(scope="project", project_path=project) is True
    assert not (project / ".windsurf" / "rules" / "vardoger.md").is_file()
    assert clear_windsurf_rules(scope="project", project_path=project) is False


def test_project_scope_refuses_non_project_dir(tmp_path: Path) -> None:
    """scope=project must reject a directory with no project markers."""
    bare = tmp_path / "nothome"
    bare.mkdir()
    with pytest.raises(NotAProjectError):
        write_windsurf_rules("content", scope="project", project_path=bare)


def test_project_scope_accepts_nested_subdir_of_project(tmp_path: Path) -> None:
    """Writing inside a project subdirectory is fine."""
    project = _as_project(tmp_path / "proj")
    nested = project / "packages" / "service"
    nested.mkdir(parents=True)
    output = write_windsurf_rules("body", scope="project", project_path=nested)
    assert output == nested / ".windsurf" / "rules" / "vardoger.md"


def test_find_project_root_detects_cargo_toml(tmp_path: Path) -> None:
    """Cargo.toml anchors a project root."""
    project = tmp_path / "proj"
    project.mkdir()
    (project / "Cargo.toml").write_text("")
    nested = project / "a" / "b"
    nested.mkdir(parents=True)
    assert find_project_root(nested) == project.resolve()


# ---------------------------------------------------------------------------
# Global scope: delegated to ~/.config/devin/AGENTS.md
# ---------------------------------------------------------------------------


def test_global_scope_delegates_to_devin_and_warns(
    fake_home: Path, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING, logger="vardoger.writers.windsurf"):
        path = write_windsurf_rules("content", scope="global")

    assert path == fake_home / ".config" / "devin" / "AGENTS.md"
    assert path.read_text() == "<!-- vardoger:start -->\ncontent\n<!-- vardoger:end -->\n"
    assert not legacy_global_rules_path().exists()
    assert [record.getMessage() for record in caplog.records] == [
        f"{WINDSURF_DEPRECATION_NOTICE} Wrote the global personalization to {path} instead "
        "of the Windsurf global rules file, which Devin Local does not read."
    ]


def test_global_scope_flags_but_keeps_obsolete_legacy_block(
    fake_home: Path, caplog: pytest.LogCaptureFixture
) -> None:
    legacy = _legacy_rules(fake_home, f"# Mine\n\n{LEGACY_BLOCK}\n")

    with caplog.at_level(logging.WARNING, logger="vardoger.writers.windsurf"):
        write_windsurf_rules("new body", scope="global")

    assert legacy.read_text() == f"# Mine\n\n{LEGACY_BLOCK}\n"
    assert any(
        f"obsolete vardoger block remains in {legacy}" in r.getMessage() for r in caplog.records
    )


def test_global_scope_read_prefers_devin_block(fake_home: Path) -> None:
    _legacy_rules(fake_home, LEGACY_BLOCK + "\n")
    write_windsurf_rules("current", scope="global")
    assert read_windsurf_rules(scope="global") == "current"


def test_global_scope_read_falls_back_to_legacy_block(fake_home: Path) -> None:
    _legacy_rules(fake_home, f"# Mine\n\n{LEGACY_BLOCK}\n")
    assert read_windsurf_rules(scope="global") == "old body"


def test_global_scope_read_returns_none_when_absent(fake_home: Path) -> None:
    _legacy_rules(fake_home, "# Only user content\n")
    assert read_windsurf_rules(scope="global") is None


def test_global_scope_clear_removes_legacy_and_devin_blocks(fake_home: Path) -> None:
    legacy = _legacy_rules(fake_home, f"# User rules\n\nKeep.\n\n{LEGACY_BLOCK}\n")
    agents = fake_home / ".config" / "devin" / "AGENTS.md"
    agents.parent.mkdir(parents=True)
    agents.write_text("# Devin rules\n")
    write_windsurf_rules("body", scope="global")

    assert clear_windsurf_rules(scope="global") is True

    assert legacy.read_text() == "# User rules\n\nKeep.\n"
    assert agents.read_text() == "# Devin rules\n"
    assert clear_windsurf_rules(scope="global") is False


def test_global_scope_clear_deletes_legacy_file_when_only_vardoger_content(
    fake_home: Path,
) -> None:
    legacy = _legacy_rules(fake_home, LEGACY_BLOCK + "\n")
    assert clear_windsurf_rules(scope="global") is True
    assert not legacy.exists()


def test_global_scope_clear_also_clears_shared_devin_block(fake_home: Path) -> None:
    """The slug shares Devin's block, so clearing it removes a devin-written block."""
    agents = write_devin_rules("devin body", scope="global")
    assert clear_windsurf_rules(scope="global") is True
    assert not agents.exists()
