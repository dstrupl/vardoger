# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for prompt template loading."""

import pytest

from vardoger.prompts import (
    analyze_skill_body,
    load_prompt,
    summarize_prompt,
    synthesize_prompt,
)


def test_summarize_prompt_loads():
    text = summarize_prompt()
    assert len(text) > 0
    assert isinstance(text, str)


def test_synthesize_prompt_loads():
    text = synthesize_prompt()
    assert len(text) > 0
    assert isinstance(text, str)


def test_claude_synthesis_excludes_auto_memory_content() -> None:
    text = synthesize_prompt("claude-code")

    assert "Claude Code memory boundary" in text
    assert "Omit repository facts" in text
    assert "durable, cross-project preferences" in text


def test_codex_synthesis_positions_agents_against_memories() -> None:
    text = synthesize_prompt("codex")

    assert "Codex memory boundary" in text
    assert "`AGENTS.md` is the durable instruction layer" in text
    assert "If a candidate rule merely restates remembered context, drop it" in text


def test_codex_analyze_skill_checks_scope_before_running_commands() -> None:
    text = analyze_skill_body("codex", "Codex")

    assert text.startswith("## Decide whether to proceed")
    assert "Wait for a new request that authorizes" in text
    assert "I won't delete your original Codex session" in text
    assert "Reading someone else's history without permission" in text
    assert "vardoger prepare --platform codex --full --read-only --batch 1" in text
    assert 'vardoger write --platform codex --scope project --project "$PWD"' in text
    assert text.index("## Preview without writing") < text.index("## Steps")


def test_openclaw_skill_explains_sqlite_history_limit() -> None:
    text = analyze_skill_body("openclaw", "OpenClaw")

    assert "2.0 stores canonical history in per-agent SQLite databases" in text
    assert "Ask the user before setting" in text
    assert "stop the workflow and suggest OpenClaw" in text


def test_devin_skill_explains_opt_in_atif_exports() -> None:
    text = analyze_skill_body("devin", "Devin Local")

    assert "documented, user-enabled ATIF exports" in text
    assert "--export ~/.vardoger/imports/devin/" in text


def test_shared_copilot_skill_selects_history_before_status() -> None:
    text = analyze_skill_body("vscode", "GitHub Copilot in VS Code")

    assert text.startswith("## Choose the Copilot history source")
    assert "Use `--platform copilot` for GitHub Copilot CLI or VS Code's default" in text
    assert "Use `--platform vscode` for VS Code's Local harness" in text
    assert "~/.vardoger/imports/vscode/" in text
    assert text.index("Keep the chosen platform for every command") < text.index(
        "vardoger status --platform vscode --json"
    )


def test_opencode_skill_explains_opt_in_cli_history() -> None:
    text = analyze_skill_body("opencode", "OpenCode")

    assert text.startswith("## OpenCode history access")
    assert "never opens OpenCode's database" in text
    assert "ask the user before enabling it" in text
    assert "VARDOGER_OPENCODE_HISTORY=1" in text
    assert "--platform opencode" in text


def test_opencode_command_prompt_loads_skill() -> None:
    from vardoger.prompts import opencode_command_prompt

    text = opencode_command_prompt()

    assert text.startswith("---\ndescription:")
    assert "`vardoger-analyze` skill" in text
    assert "$ARGUMENTS" in text


def test_load_nonexistent_prompt():
    with pytest.raises(FileNotFoundError):
        load_prompt("nonexistent_prompt_name")
