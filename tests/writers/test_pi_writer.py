# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for the pi coding agent prompt writer."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from vardoger.writers._projects import NotAProjectError
from vardoger.writers.codex import read_codex_rules, write_codex_rules
from vardoger.writers.pi import clear_pi_rules, read_pi_rules, write_pi_rules

PI_BLOCK = "<!-- vardoger:pi:start -->\n{}\n<!-- vardoger:pi:end -->"


@pytest.fixture
def agent_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    directory = tmp_path / "agent"
    monkeypatch.setenv("PI_CODING_AGENT_DIR", str(directory))
    return directory


@pytest.fixture
def project(tmp_path: Path) -> Path:
    directory = tmp_path / "project"
    (directory / ".git").mkdir(parents=True)
    return directory


def test_global_write_creates_agents_md_in_agent_dir(agent_dir: Path) -> None:
    path = write_pi_rules("- prefer short answers")

    assert path == agent_dir / "AGENTS.md"
    assert path.read_text(encoding="utf-8") == PI_BLOCK.format("- prefer short answers") + "\n"
    assert read_pi_rules() == "- prefer short answers"


def test_global_write_replaces_section_and_keeps_user_content(agent_dir: Path) -> None:
    agent_dir.mkdir()
    agents = agent_dir / "AGENTS.md"
    agents.write_text("# Mine\n\nKeep this.\n", encoding="utf-8")

    write_pi_rules("first")
    write_pi_rules("second")

    assert agents.read_text(encoding="utf-8") == (
        "# Mine\n\nKeep this.\n\n" + PI_BLOCK.format("second") + "\n"
    )


def test_global_write_uses_existing_claude_md_instead_of_shadowing_it(agent_dir: Path) -> None:
    agent_dir.mkdir()
    claude = agent_dir / "CLAUDE.md"
    claude.write_text("# Global notes\n", encoding="utf-8")

    path = write_pi_rules("body")

    assert path == claude
    assert sorted(p.name for p in agent_dir.iterdir()) == ["CLAUDE.md"]
    assert (
        claude.read_text(encoding="utf-8") == "# Global notes\n\n" + PI_BLOCK.format("body") + "\n"
    )
    assert read_pi_rules() == "body"


def test_write_moves_section_to_the_file_pi_now_loads(agent_dir: Path) -> None:
    agent_dir.mkdir()
    claude = agent_dir / "CLAUDE.md"
    claude.write_text("# Notes\n", encoding="utf-8")
    write_pi_rules("old")
    (agent_dir / "AGENTS.md").write_text("# New agents file\n", encoding="utf-8")

    path = write_pi_rules("new")

    assert path == agent_dir / "AGENTS.md"
    assert claude.read_text(encoding="utf-8") == "# Notes\n"
    assert read_pi_rules() == "new"


def test_global_write_warns_when_override_shadows_agents_md(
    agent_dir: Path, caplog: pytest.LogCaptureFixture
) -> None:
    agent_dir.mkdir()
    (agent_dir / "AGENTS.override.md").write_text("override", encoding="utf-8")

    with caplog.at_level(logging.WARNING, logger="vardoger.writers.pi"):
        path = write_pi_rules("body")

    assert path == agent_dir / "AGENTS.md"
    assert (agent_dir / "AGENTS.override.md").read_text(encoding="utf-8") == "override"
    assert "AGENTS.override.md exists" in caplog.text


def test_project_write_coexists_with_codex_block(project: Path) -> None:
    write_codex_rules("codex body", scope="project", project_path=project)
    path = write_pi_rules("pi body", scope="project", project_path=project)
    write_codex_rules("codex body 2", scope="project", project_path=project)

    assert path == project / "AGENTS.md"
    assert read_pi_rules(scope="project", project_path=project) == "pi body"
    assert read_codex_rules(scope="project", project_path=project) == "codex body 2"

    assert clear_pi_rules(scope="project", project_path=project) is True
    assert path.read_text(encoding="utf-8") == (
        "<!-- vardoger:start -->\ncodex body 2\n<!-- vardoger:end -->\n"
    )


def test_clear_deletes_file_left_empty(agent_dir: Path) -> None:
    path = write_pi_rules("body")

    assert clear_pi_rules() is True
    assert not path.exists()
    assert clear_pi_rules() is False
    assert read_pi_rules() is None


def test_read_and_clear_ignore_files_without_a_pi_section(project: Path) -> None:
    agents = project / "AGENTS.md"
    agents.write_text("<!-- vardoger:start -->\ncodex\n<!-- vardoger:end -->\n", encoding="utf-8")

    assert read_pi_rules(scope="project", project_path=project) is None
    assert clear_pi_rules(scope="project", project_path=project) is False
    assert agents.read_text(encoding="utf-8").startswith("<!-- vardoger:start -->")


def test_project_write_refuses_non_project_directory(tmp_path: Path) -> None:
    bare = tmp_path / "bare"
    bare.mkdir()

    with pytest.raises(NotAProjectError):
        write_pi_rules("body", scope="project", project_path=bare)
    assert list(bare.iterdir()) == []
