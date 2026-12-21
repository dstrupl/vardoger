# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Write Vardoger personalization to OpenCode's ``AGENTS.md`` files.

OpenCode V2 loads the global ``~/.config/opencode/AGENTS.md`` (``XDG_CONFIG_HOME``
relocates ``~/.config``) followed by every project ``AGENTS.md`` from the
workspace up to the project root. Vardoger manages an OpenCode-qualified
fenced section so it can coexist with blocks written for other hosts that
read the same project ``AGENTS.md`` (for example Codex).

OpenCode reads ``~/.claude/CLAUDE.md`` only while no global ``AGENTS.md``
exists, so creating that file silently stops the Claude fallback. The writer
warns when that happens.
"""

from __future__ import annotations

import logging
from pathlib import Path

from vardoger.config import OpenCodeConfig
from vardoger.writers._fenced import FencedSection
from vardoger.writers._projects import ensure_project

logger = logging.getLogger(__name__)

OPENCODE_SECTION = FencedSection.for_platform("opencode")


def write_opencode_rules(
    content: str,
    scope: str = "global",
    project_path: Path | None = None,
) -> Path:
    """Upsert the Vardoger section in OpenCode's global or project ``AGENTS.md``.

    scope="global": writes to ``<config>/opencode/AGENTS.md``.
    scope="project": writes to ``<project>/AGENTS.md``; the directory (or an
    ancestor) must contain a project marker.

    Returns the path of the written file.
    """
    if scope == "project":
        ensure_project(project_path or Path.cwd(), platform="OpenCode")
    output_path = _agents_path(scope, project_path)
    notice = claude_fallback_notice() if scope != "project" else None
    OPENCODE_SECTION.upsert(output_path, content)
    logger.info("Wrote OpenCode rules to %s", output_path)
    if notice is not None:
        logger.warning(notice)
    return output_path


def read_opencode_rules(
    scope: str = "global",
    project_path: Path | None = None,
) -> str | None:
    """Return only the content inside the OpenCode Vardoger section."""
    return OPENCODE_SECTION.read(_agents_path(scope, project_path))


def clear_opencode_rules(
    scope: str = "global",
    project_path: Path | None = None,
) -> bool:
    """Remove the OpenCode Vardoger section, deleting the file if nothing else remains.

    Deleting an otherwise empty global ``AGENTS.md`` restores OpenCode's
    ``~/.claude/CLAUDE.md`` fallback. Returns True if a section was removed.
    """
    output_path = _agents_path(scope, project_path)
    if not OPENCODE_SECTION.remove(output_path):
        return False
    logger.info("Removed OpenCode vardoger section from %s", output_path)
    return True


def claude_fallback_notice(config: OpenCodeConfig | None = None) -> str | None:
    """Explain the CLAUDE.md fallback loss when a new global AGENTS.md would hide it.

    Returns ``None`` when the global ``AGENTS.md`` already exists (the
    fallback is already inactive) or no ``~/.claude/CLAUDE.md`` exists.
    """
    cfg = config or OpenCodeConfig.from_env()
    if cfg.agents_path.is_file() or not cfg.claude_fallback_path.is_file():
        return None
    return (
        f"OpenCode loads {cfg.claude_fallback_path} only while {cfg.agents_path} does "
        f"not exist. Writing Vardoger's global OpenCode rules creates {cfg.agents_path}, "
        f"so OpenCode will stop reading {cfg.claude_fallback_path}. Copy any "
        f"instructions you still want into {cfg.agents_path} outside the Vardoger "
        "section, or use --scope project instead."
    )


def _agents_path(scope: str, project_path: Path | None) -> Path:
    if scope == "project":
        return (project_path or Path.cwd()) / "AGENTS.md"
    return OpenCodeConfig.from_env().agents_path
