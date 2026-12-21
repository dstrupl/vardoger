# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Write vardoger output to GitHub Copilot's instructions files.

Copilot CLI reads instructions from two user-shared markdown files:
  <copilot-home>/copilot-instructions.md           (global)
  <project>/.github/copilot-instructions.md       (project)

The Copilot home defaults to ``~/.copilot`` and honors ``COPILOT_HOME``.

Both files are typically authored by the user or their team, so vardoger
manages a fenced section delimited by HTML comments
(``<!-- vardoger:start -->`` / ``<!-- vardoger:end -->``) so we can update
the section idempotently without disturbing hand-written content.
"""

from __future__ import annotations

import logging
from pathlib import Path

from vardoger.config import CopilotConfig
from vardoger.writers._fenced import VARDOGER_SECTION
from vardoger.writers._projects import ensure_project

logger = logging.getLogger(__name__)


def _instructions_path(scope: str, project_path: Path | None) -> Path:
    if scope == "project":
        base = project_path or Path.cwd()
        return base / ".github" / "copilot-instructions.md"
    return CopilotConfig.from_env().instructions_path


def write_copilot_rules(
    content: str,
    scope: str = "global",
    project_path: Path | None = None,
) -> Path:
    """Write the vardoger section into a Copilot instructions file.

    scope="global": writes to ``<copilot-home>/copilot-instructions.md``
    scope="project": writes to ``<project>/.github/copilot-instructions.md``.
    The base directory (or an ancestor) must contain a project marker,
    otherwise :class:`vardoger.writers._projects.NotAProjectError` is
    raised (see https://github.com/dstrupl/vardoger/issues/21).

    If the file already exists and contains a vardoger section, that section
    is replaced. Otherwise the section is appended. Returns the path that was
    written.
    """
    if scope == "project":
        ensure_project(project_path or Path.cwd(), platform="GitHub Copilot CLI")
    output_path = _instructions_path(scope, project_path)
    VARDOGER_SECTION.upsert(output_path, content)

    logger.info("Wrote Copilot rules to %s", output_path)
    return output_path


def read_copilot_rules(
    scope: str = "global",
    project_path: Path | None = None,
) -> str | None:
    """Return only the content inside the vardoger-managed fenced block.

    Returns ``None`` if the instructions file is absent or does not contain a
    vardoger section. User-authored content outside the section is ignored.
    """
    return VARDOGER_SECTION.read(_instructions_path(scope, project_path))


def clear_copilot_rules(
    scope: str = "global",
    project_path: Path | None = None,
) -> bool:
    """Remove the vardoger-managed fenced block from the instructions file.

    Leaves user-authored content intact. If the file becomes empty after
    removal, the file itself is deleted. Returns True if a block was removed.
    """
    output_path = _instructions_path(scope, project_path)
    if not VARDOGER_SECTION.remove(output_path):
        return False
    logger.info("Removed Copilot vardoger section from %s", output_path)
    return True
