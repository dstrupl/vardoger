# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Write vardoger output for GitHub Copilot Chat in VS Code.

Copilot Chat in VS Code reads the same custom-instructions files as GitHub
Copilot CLI, so the ``vscode`` slug delegates to
:mod:`vardoger.writers.copilot` instead of maintaining a second block:

* Global: a fenced ``<!-- vardoger:start -->`` / ``<!-- vardoger:end -->``
  block in ``<copilot-home>/copilot-instructions.md`` (``COPILOT_HOME`` or
  ``~/.copilot``).
* Project: the same fenced block in ``<project>/.github/copilot-instructions.md``.

The ``copilot`` and ``vscode`` slugs therefore share one block: writing with
either slug replaces the block, and clearing ``vscode`` also clears a block
written with ``--platform copilot`` (and vice versa).
"""

from __future__ import annotations

from pathlib import Path

from vardoger.writers.copilot import clear_copilot_rules, read_copilot_rules, write_copilot_rules


def write_vscode_rules(
    content: str,
    scope: str = "global",
    project_path: Path | None = None,
) -> Path:
    """Write the shared Copilot instructions block and return the path written.

    For ``scope="project"`` the base directory (or an ancestor) must contain a
    project marker, otherwise
    :class:`vardoger.writers._projects.NotAProjectError` is raised.
    """
    return write_copilot_rules(content, scope=scope, project_path=project_path)


def read_vscode_rules(
    scope: str = "global",
    project_path: Path | None = None,
) -> str | None:
    """Return the content of the shared Copilot block, or None when absent."""
    return read_copilot_rules(scope=scope, project_path=project_path)


def clear_vscode_rules(
    scope: str = "global",
    project_path: Path | None = None,
) -> bool:
    """Remove the shared Copilot block (also written by ``copilot``)."""
    return clear_copilot_rules(scope=scope, project_path=project_path)
