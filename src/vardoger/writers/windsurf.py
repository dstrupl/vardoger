# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Write vardoger output for the legacy ``windsurf`` platform slug.

Windsurf's Cascade agent was removed in Devin Desktop 3.9.19 (2026-09-08).
Devin Local still imports workspace ``.windsurf/rules/*.md`` files, but it
does not read ``~/.codeium/windsurf/memories/global_rules.md``. The slug is
therefore kept for backward compatibility and routed as follows:

* Global: delegated to the Devin global writer — a fenced
  ``<!-- vardoger:start -->`` / ``<!-- vardoger:end -->`` block in
  ``~/.config/devin/AGENTS.md``. The obsolete Windsurf global rules file is
  no longer written; reads fall back to it so edit detection keeps working
  for generations made before the migration, and clears remove the stale
  block from it.
* Project: ``<project>/.windsurf/rules/vardoger.md`` — a dedicated file owned
  by vardoger, overwritten in place with the same ``trigger: always_on``
  frontmatter the Devin writer uses. Devin Local imports this file natively,
  and keeping the path avoids leaving a stale duplicate behind.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

from vardoger.legacy import WINDSURF_DEPRECATION_NOTICE
from vardoger.writers._projects import ensure_project
from vardoger.writers.devin import (
    PROJECT_FRONTMATTER,
    clear_devin_rules,
    read_devin_rules,
    write_devin_rules,
)

logger = logging.getLogger(__name__)

START_MARKER = "<!-- vardoger:start -->"
END_MARKER = "<!-- vardoger:end -->"

_SECTION_RE = re.compile(
    re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
    re.DOTALL,
)


def write_windsurf_rules(
    content: str,
    scope: str = "global",
    project_path: Path | None = None,
) -> Path:
    """Write rules for the legacy Windsurf slug and return the path written.

    Global scope delegates to :func:`vardoger.writers.devin.write_devin_rules`
    and logs a deprecation warning. For ``scope="project"`` the base directory
    (or an ancestor) must contain a project marker, otherwise
    :class:`vardoger.writers._projects.NotAProjectError` is raised (see
    https://github.com/dstrupl/vardoger/issues/21).
    """
    if scope != "project":
        output_path = write_devin_rules(content, scope="global")
        logger.warning(
            "%s Wrote the global personalization to %s instead of the Windsurf "
            "global rules file, which Devin Local does not read.",
            WINDSURF_DEPRECATION_NOTICE,
            output_path,
        )
        legacy_path = legacy_global_rules_path()
        if _read_legacy_global_section(legacy_path) is not None:
            logger.warning(
                "An obsolete vardoger block remains in %s; it is no longer read. "
                "Remove it by hand or by clearing the windsurf personalization.",
                legacy_path,
            )
        return output_path

    ensure_project(project_path or Path.cwd(), platform="Windsurf")
    output_path = _project_rules_path(project_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(PROJECT_FRONTMATTER + content, encoding="utf-8")
    logger.info("Wrote Windsurf project rules to %s", output_path)
    return output_path


def read_windsurf_rules(
    scope: str = "global",
    project_path: Path | None = None,
) -> str | None:
    """Return the vardoger-managed content for the given scope, or None.

    Global scope prefers the Devin ``AGENTS.md`` block (where new writes go)
    and falls back to the legacy Windsurf global rules block. Project files
    written before the migration have no frontmatter and are returned as-is.
    """
    if scope != "project":
        current = read_devin_rules(scope="global")
        if current is not None:
            return current
        return _read_legacy_global_section(legacy_global_rules_path())

    output_path = _project_rules_path(project_path)
    if not output_path.is_file():
        return None
    return output_path.read_text(encoding="utf-8").removeprefix(PROJECT_FRONTMATTER)


def clear_windsurf_rules(
    scope: str = "global",
    project_path: Path | None = None,
) -> bool:
    """Remove vardoger's contribution for the given scope.

    Global scope removes both the legacy Windsurf global rules block and the
    Devin ``AGENTS.md`` block that the slug now writes. The two slugs share
    that Devin block, so clearing ``windsurf`` also clears a block written
    with ``--platform devin``. Returns True if anything was removed.
    """
    if scope != "project":
        removed_legacy = _clear_legacy_global_section(legacy_global_rules_path())
        removed_devin = clear_devin_rules(scope="global")
        return removed_legacy or removed_devin

    output_path = _project_rules_path(project_path)
    if not output_path.is_file():
        return False
    output_path.unlink()
    logger.info("Removed Windsurf project rules at %s", output_path)
    return True


def legacy_global_rules_path() -> Path:
    """Return the obsolete Windsurf global rules file (no longer written)."""
    return Path.home() / ".codeium" / "windsurf" / "memories" / "global_rules.md"


def _project_rules_path(project_path: Path | None) -> Path:
    return (project_path or Path.cwd()) / ".windsurf" / "rules" / "vardoger.md"


def _read_legacy_global_section(path: Path) -> str | None:
    if not path.is_file():
        return None
    match = _SECTION_RE.search(path.read_text(encoding="utf-8"))
    if match is None:
        return None
    section = match.group(0)
    return section[len(START_MARKER) : -len(END_MARKER)].strip("\n")


def _clear_legacy_global_section(path: Path) -> bool:
    if not path.is_file():
        return False
    existing = path.read_text(encoding="utf-8")
    if not _SECTION_RE.search(existing):
        return False
    updated = _SECTION_RE.sub("", existing).strip()
    if updated:
        path.write_text(updated + "\n", encoding="utf-8")
    else:
        path.unlink()
    logger.info("Removed obsolete Windsurf vardoger section from %s", path)
    return True
