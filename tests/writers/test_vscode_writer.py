# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for the VS Code writer, which shares the Copilot instructions block."""

from __future__ import annotations

from pathlib import Path

import pytest

from vardoger.writers._projects import NotAProjectError
from vardoger.writers.copilot import read_copilot_rules, write_copilot_rules
from vardoger.writers.vscode import clear_vscode_rules, read_vscode_rules, write_vscode_rules


def test_global_scope_writes_shared_copilot_block(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    copilot_home = tmp_path / "copilot"
    monkeypatch.setenv("COPILOT_HOME", str(copilot_home))
    instructions = copilot_home / "copilot-instructions.md"
    instructions.parent.mkdir()
    instructions.write_text("# Mine\n")

    path = write_vscode_rules("- prefer small diffs\n")

    assert (path, read_copilot_rules(), read_vscode_rules()) == (
        instructions,
        "- prefer small diffs",
        "- prefer small diffs",
    )
    write_copilot_rules("- written by copilot\n")
    assert read_vscode_rules() == "- written by copilot"
    assert instructions.read_text().count("<!-- vardoger:start -->") == 1

    assert clear_vscode_rules() is True
    assert (read_copilot_rules(), instructions.read_text()) == (None, "# Mine\n")
    assert clear_vscode_rules() is False


def test_project_scope_writes_github_instructions(tmp_path: Path) -> None:
    project = tmp_path / "repo"
    (project / ".git").mkdir(parents=True)

    path = write_vscode_rules("- project rule\n", scope="project", project_path=project)

    assert path == project / ".github" / "copilot-instructions.md"
    assert read_vscode_rules(scope="project", project_path=project) == "- project rule"
    assert clear_vscode_rules(scope="project", project_path=project) is True
    assert not path.exists()


def test_project_scope_requires_project_marker(tmp_path: Path) -> None:
    with pytest.raises(NotAProjectError):
        write_vscode_rules("x", scope="project", project_path=tmp_path)
