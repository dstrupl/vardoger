# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for the OpenCode prompt writer."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from vardoger.writers._projects import NotAProjectError
from vardoger.writers.codex import write_codex_rules
from vardoger.writers.opencode import (
    claude_fallback_notice,
    clear_opencode_rules,
    read_opencode_rules,
    write_opencode_rules,
)


def test_global_write_uses_xdg_config_home(
    fake_home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))

    path = write_opencode_rules("Be terse.")

    assert (path, path.read_text()) == (
        tmp_path / "xdg" / "opencode" / "AGENTS.md",
        "<!-- vardoger:opencode:start -->\nBe terse.\n<!-- vardoger:opencode:end -->\n",
    )


def test_global_write_defaults_to_dot_config(fake_home: Path) -> None:
    path = write_opencode_rules("Be terse.")

    assert path == fake_home / ".config" / "opencode" / "AGENTS.md"


def test_global_rewrite_preserves_user_content(fake_home: Path) -> None:
    agents = fake_home / ".config" / "opencode" / "AGENTS.md"
    agents.parent.mkdir(parents=True)
    agents.write_text("# Mine\n\nKeep me.\n")

    write_opencode_rules("first")
    write_opencode_rules("second")

    assert agents.read_text() == (
        "# Mine\n\nKeep me.\n\n"
        "<!-- vardoger:opencode:start -->\nsecond\n<!-- vardoger:opencode:end -->\n"
    )
    assert read_opencode_rules() == "second"


def test_project_block_coexists_with_codex_block(fake_home: Path, project_cwd: Path) -> None:
    write_codex_rules("codex rules", scope="project", project_path=project_cwd)
    write_opencode_rules("opencode rules", scope="project", project_path=project_cwd)
    write_codex_rules("codex rules v2", scope="project", project_path=project_cwd)

    assert (
        read_opencode_rules(scope="project", project_path=project_cwd),
        (project_cwd / "AGENTS.md").read_text().count("<!-- vardoger:start -->"),
        "codex rules v2" in (project_cwd / "AGENTS.md").read_text(),
    ) == ("opencode rules", 1, True)


def test_project_write_refuses_non_project(fake_home: Path, bare_cwd: Path) -> None:
    with pytest.raises(NotAProjectError, match="OpenCode"):
        write_opencode_rules("x", scope="project", project_path=bare_cwd)


def test_clear_removes_only_opencode_block(fake_home: Path, project_cwd: Path) -> None:
    write_codex_rules("codex rules", scope="project", project_path=project_cwd)
    write_opencode_rules("opencode rules", scope="project", project_path=project_cwd)

    removed = clear_opencode_rules(scope="project", project_path=project_cwd)

    assert (removed, read_opencode_rules(scope="project", project_path=project_cwd)) == (
        True,
        None,
    )
    assert "codex rules" in (project_cwd / "AGENTS.md").read_text()
    assert clear_opencode_rules(scope="project", project_path=project_cwd) is False


def test_clearing_sole_global_block_deletes_file(fake_home: Path) -> None:
    path = write_opencode_rules("x")

    assert (clear_opencode_rules(), path.exists()) == (True, False)


def test_creating_global_agents_warns_about_claude_fallback(
    fake_home: Path, caplog: pytest.LogCaptureFixture
) -> None:
    claude_md = fake_home / ".claude" / "CLAUDE.md"
    claude_md.parent.mkdir()
    claude_md.write_text("# Claude rules\n")

    with caplog.at_level(logging.WARNING, logger="vardoger.writers.opencode"):
        path = write_opencode_rules("x")

    warnings = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert len(warnings) == 1
    assert str(claude_md) in warnings[0]
    assert str(path) in warnings[0]


def test_no_claude_warning_when_global_agents_already_exists(
    fake_home: Path, caplog: pytest.LogCaptureFixture
) -> None:
    (fake_home / ".claude").mkdir()
    (fake_home / ".claude" / "CLAUDE.md").write_text("# Claude rules\n")
    agents = fake_home / ".config" / "opencode" / "AGENTS.md"
    agents.parent.mkdir(parents=True)
    agents.write_text("# Existing\n")

    with caplog.at_level(logging.WARNING, logger="vardoger.writers.opencode"):
        write_opencode_rules("x")

    assert [r for r in caplog.records if r.levelno == logging.WARNING] == []


def test_no_claude_warning_without_claude_md_or_for_project_scope(
    fake_home: Path, project_cwd: Path, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING, logger="vardoger.writers.opencode"):
        write_opencode_rules("x")
        (fake_home / ".claude").mkdir()
        (fake_home / ".claude" / "CLAUDE.md").write_text("# Claude rules\n")
        clear_opencode_rules()
        write_opencode_rules("x", scope="project", project_path=project_cwd)

    assert [r for r in caplog.records if r.levelno == logging.WARNING] == []
    assert claude_fallback_notice() is not None
