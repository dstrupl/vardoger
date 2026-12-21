# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Write vardoger output to Cline's user-global or project rules.

Cline reads user-global rules from ``~/Documents/Cline/Rules``. vardoger
owns a dedicated ``vardoger.md`` file in that directory.

Cline reads project rules from ``<project>/.cline/rules/`` (current layout)
and from the deprecated ``<project>/.clinerules`` file or directory. vardoger
picks the project target as follows:

* ``<project>/.cline/rules/vardoger.md`` already exists — keep using it.
* ``<project>/.clinerules/`` is a directory — vardoger owns a dedicated
  ``vardoger.md`` inside it.
* ``<project>/.clinerules`` is a file — vardoger manages a fenced section
  (``<!-- vardoger:start -->`` / ``<!-- vardoger:end -->``) to avoid
  clobbering hand-authored content.
* Otherwise — vardoger owns ``<project>/.cline/rules/vardoger.md``.
"""

from __future__ import annotations

import logging
from pathlib import Path

from vardoger.writers._fenced import VARDOGER_SECTION
from vardoger.writers._projects import ensure_project

logger = logging.getLogger(__name__)


def cline_global_rules_dir() -> Path:
    """Return Cline's documented default user-global rules directory."""
    return Path.home() / "Documents" / "Cline" / "Rules"


def write_cline_rules(
    content: str,
    scope: str = "global",
    project_path: Path | None = None,
) -> Path:
    """Write vardoger rules for Cline and return the path written.

    Global rules use Cline's documented user rules directory. Project rules
    keep an existing ``.clinerules`` file-or-directory layout, otherwise use
    ``.cline/rules/vardoger.md``, and require a real project marker (see
    https://github.com/dstrupl/vardoger/issues/21).
    """
    if scope == "project":
        ensure_project(project_path or Path.cwd(), platform="Cline")
    output_path, dedicated = _resolve_target(scope, project_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if dedicated:
        output_path.write_text(content, encoding="utf-8")
        logger.info("Wrote Cline %s rules to %s (dedicated file)", scope, output_path)
        return output_path

    VARDOGER_SECTION.upsert(output_path, content)
    logger.info("Wrote Cline rules to %s (fenced section)", output_path)
    return output_path


def read_cline_rules(
    scope: str = "global",
    project_path: Path | None = None,
) -> str | None:
    """Return the vardoger-managed rule body, or ``None`` if absent."""
    output_path, dedicated = _resolve_target(scope, project_path)
    if not output_path.is_file():
        return None

    if dedicated:
        return output_path.read_text(encoding="utf-8")

    return VARDOGER_SECTION.read(output_path)


def clear_cline_rules(
    scope: str = "global",
    project_path: Path | None = None,
) -> bool:
    """Remove vardoger's contribution from the selected Cline rules scope."""
    output_path, dedicated = _resolve_target(scope, project_path)
    if not output_path.is_file():
        return False

    if dedicated:
        output_path.unlink()
        logger.info("Removed Cline %s vardoger.md at %s", scope, output_path)
        return True

    if not VARDOGER_SECTION.remove(output_path):
        return False
    logger.info("Removed Cline vardoger section from %s", output_path)
    return True


def _resolve_project_target(project_path: Path | None) -> tuple[Path, bool]:
    """Return (path, uses_dedicated_file).

    An existing ``.cline/rules/vardoger.md`` stays the target. Otherwise a
    legacy ``.clinerules`` directory gets a dedicated ``vardoger.md``, a
    legacy ``.clinerules`` file gets a fenced section, and projects without
    either use the current ``.cline/rules/vardoger.md`` location.
    """
    base = project_path or Path.cwd()
    current = base / ".cline" / "rules" / "vardoger.md"
    if current.is_file():
        return current, True
    legacy = base / ".clinerules"
    if legacy.is_dir():
        return legacy / "vardoger.md", True
    if legacy.is_file():
        return legacy, False
    return current, True


def _resolve_target(scope: str, project_path: Path | None) -> tuple[Path, bool]:
    """Return the rules path and whether vardoger owns the whole file."""
    if scope == "global":
        return cline_global_rules_dir() / "vardoger.md", True
    return _resolve_project_target(project_path)
