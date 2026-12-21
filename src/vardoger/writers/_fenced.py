# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Shared handling of Vardoger-managed fenced sections in Markdown files.

Several hosts read the same instruction files (most notably a project
``AGENTS.md``). The original targets share the generic
``<!-- vardoger:start -->`` block; targets added later use a
platform-qualified pair such as ``<!-- vardoger:pi:start -->`` so that each
host's personalization can coexist in one file without overwriting another.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class FencedSection:
    """A start/end marker pair delimiting Vardoger-owned Markdown content."""

    start: str = "<!-- vardoger:start -->"
    end: str = "<!-- vardoger:end -->"
    _pattern: re.Pattern[str] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        pattern = re.compile(re.escape(self.start) + r".*?" + re.escape(self.end), re.DOTALL)
        object.__setattr__(self, "_pattern", pattern)

    @classmethod
    def for_platform(cls, platform: str) -> FencedSection:
        """Return the platform-qualified marker pair for ``platform``."""
        return cls(
            start=f"<!-- vardoger:{platform}:start -->", end=f"<!-- vardoger:{platform}:end -->"
        )

    def wrap(self, content: str) -> str:
        """Return ``content`` enclosed in this section's markers."""
        return f"{self.start}\n{content}\n{self.end}"

    def upsert(self, path: Path, content: str) -> None:
        """Replace this section in ``path`` or append it, creating the file if needed."""
        section = self.wrap(content)
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.is_file():
            existing = path.read_text(encoding="utf-8")
            if self._pattern.search(existing):
                # A callable replacement keeps backslashes in content literal.
                updated = self._pattern.sub(lambda _match: section, existing)
            else:
                updated = existing.rstrip() + "\n\n" + section + "\n"
        else:
            updated = section + "\n"
        path.write_text(updated, encoding="utf-8")

    def read(self, path: Path) -> str | None:
        """Return the content inside this section, or ``None`` when absent."""
        if not path.is_file():
            return None
        match = self._pattern.search(path.read_text(encoding="utf-8"))
        if match is None:
            return None
        return match.group(0)[len(self.start) : -len(self.end)].strip("\n")

    def remove(self, path: Path) -> bool:
        """Remove this section, deleting ``path`` if nothing else remains.

        Returns True when a section was removed.
        """
        if not path.is_file():
            return False
        existing = path.read_text(encoding="utf-8")
        if not self._pattern.search(existing):
            return False
        updated = self._pattern.sub("", existing).strip()
        if updated:
            path.write_text(updated + "\n", encoding="utf-8")
        else:
            path.unlink()
        return True


VARDOGER_SECTION = FencedSection()
