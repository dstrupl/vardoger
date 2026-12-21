# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for the shared fenced-section helper."""

from __future__ import annotations

from pathlib import Path

from vardoger.writers._fenced import VARDOGER_SECTION, FencedSection


def test_upsert_creates_then_replaces_section(tmp_path: Path) -> None:
    target = tmp_path / "AGENTS.md"
    target.write_text("# Mine\n")

    VARDOGER_SECTION.upsert(target, "first")
    VARDOGER_SECTION.upsert(target, "second")

    assert target.read_text() == (
        "# Mine\n\n<!-- vardoger:start -->\nsecond\n<!-- vardoger:end -->\n"
    )


def test_upsert_keeps_backslashes_literal(tmp_path: Path) -> None:
    target = tmp_path / "AGENTS.md"
    VARDOGER_SECTION.upsert(target, "old")

    VARDOGER_SECTION.upsert(target, r"Match \d+ in C:\new\path and \1")

    assert VARDOGER_SECTION.read(target) == r"Match \d+ in C:\new\path and \1"


def test_platform_sections_coexist_with_generic_block(tmp_path: Path) -> None:
    target = tmp_path / "AGENTS.md"
    pi = FencedSection.for_platform("pi")
    VARDOGER_SECTION.upsert(target, "codex rules")
    pi.upsert(target, "pi rules")
    pi.upsert(target, "pi rules v2")

    assert (VARDOGER_SECTION.read(target), pi.read(target)) == ("codex rules", "pi rules v2")

    assert pi.remove(target)
    assert target.read_text() == "<!-- vardoger:start -->\ncodex rules\n<!-- vardoger:end -->\n"


def test_remove_deletes_file_left_empty(tmp_path: Path) -> None:
    target = tmp_path / "AGENTS.md"
    VARDOGER_SECTION.upsert(target, "only")

    assert VARDOGER_SECTION.remove(target)
    assert not target.exists()
    assert not VARDOGER_SECTION.remove(target)
    assert VARDOGER_SECTION.read(target) is None
