# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Write vardoger output to the context files the pi coding agent loads.

pi loads at most one context file per directory: the first existing file of
``AGENTS.override.md``, ``AGENTS.md``, ``AGENTS.MD``, ``CLAUDE.md``, and
``CLAUDE.MD``. It reads the agent directory (``~/.pi/agent``, or
``PI_CODING_AGENT_DIR``) for user-global instructions, then the working
directory and its ancestors for project instructions.

Vardoger therefore writes into whichever regular context file pi already
loads from the target directory and creates ``AGENTS.md`` only when none
exists. Creating ``AGENTS.md`` next to an existing ``CLAUDE.md`` would make
pi stop loading that ``CLAUDE.md``. An ``AGENTS.override.md`` is never
written: it shadows the other files in its directory, so Vardoger warns
instead, like the Codex writer.

pi's block uses platform-qualified ``<!-- vardoger:pi:start -->`` markers so
it coexists with the generic block that Codex writes to a shared project
``AGENTS.md``.
"""

from __future__ import annotations

import logging
from pathlib import Path

from vardoger.config import PiConfig
from vardoger.writers._fenced import FencedSection
from vardoger.writers._projects import ensure_project

logger = logging.getLogger(__name__)

PI_SECTION = FencedSection.for_platform("pi")

OVERRIDE_FILE_NAME = "AGENTS.override.md"
# Regular context-file names in the order pi checks them after the override.
CONTEXT_FILE_NAMES: tuple[str, ...] = ("AGENTS.md", "AGENTS.MD", "CLAUDE.md", "CLAUDE.MD")


def write_pi_rules(
    content: str,
    scope: str = "global",
    project_path: Path | None = None,
) -> Path:
    """Write the vardoger section into the context file pi loads.

    scope="global": the agent directory's context file (default
    ``~/.pi/agent/AGENTS.md``).
    scope="project": ``<project>/AGENTS.md`` (or the ``CLAUDE.md`` pi already
    loads there). The base directory (or an ancestor) must contain a project
    marker, otherwise :class:`vardoger.writers._projects.NotAProjectError` is
    raised.

    Stale pi sections in other context files of the same directory are
    removed so only the loaded file carries the personalization. Returns the
    path of the written file.
    """
    if scope == "project":
        ensure_project(project_path or Path.cwd(), platform="pi")
    directory = _context_dir(scope, project_path)
    existing = _existing_context_files(directory)
    output_path = existing[0] if existing else directory / CONTEXT_FILE_NAMES[0]
    PI_SECTION.upsert(output_path, content)
    for stale in existing[1:]:
        PI_SECTION.remove(stale)

    logger.info("Wrote pi rules to %s", output_path)
    override_path = directory / OVERRIDE_FILE_NAME
    if override_path.is_file():
        logger.warning(
            "%s exists, so pi ignores %s and the Vardoger section will not load. "
            "Move the Vardoger section into the override file or remove the override.",
            override_path,
            output_path,
        )
    return output_path


def read_pi_rules(
    scope: str = "global",
    project_path: Path | None = None,
) -> str | None:
    """Return only the content inside the pi-managed fenced block.

    Returns ``None`` when no context file in the target directory contains a
    pi section. User-authored content and other platforms' blocks are ignored.
    """
    for path in _existing_context_files(_context_dir(scope, project_path)):
        content = PI_SECTION.read(path)
        if content is not None:
            return content
    return None


def clear_pi_rules(
    scope: str = "global",
    project_path: Path | None = None,
) -> bool:
    """Remove the pi-managed fenced block from the target directory's context files.

    Leaves user-authored content and other platforms' blocks intact. A file
    that becomes empty is deleted. Returns True if a block was removed.
    """
    removed = False
    for path in _existing_context_files(_context_dir(scope, project_path)):
        if PI_SECTION.remove(path):
            logger.info("Removed pi vardoger section from %s", path)
            removed = True
    return removed


def _context_dir(scope: str, project_path: Path | None) -> Path:
    if scope == "project":
        return project_path or Path.cwd()
    return PiConfig.from_env().agent_dir


def _existing_context_files(directory: Path) -> list[Path]:
    """Return regular context files in pi's lookup order, one path per file.

    On case-insensitive filesystems ``AGENTS.md`` and ``AGENTS.MD`` name the
    same file, so duplicates are collapsed.
    """
    found: list[Path] = []
    for name in CONTEXT_FILE_NAMES:
        candidate = directory / name
        if candidate.is_file() and not any(_same_file(candidate, seen) for seen in found):
            found.append(candidate)
    return found


def _same_file(first: Path, second: Path) -> bool:
    try:
        return first.samefile(second)
    except OSError:
        return False
