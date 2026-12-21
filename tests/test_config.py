# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for centralized host configuration."""

from __future__ import annotations

from pathlib import Path

from vardoger.config import (
    ClaudeCodeConfig,
    ClineConfig,
    CodexConfig,
    CopilotConfig,
    OpenClawConfig,
)


def test_copilot_config_defaults_to_dot_copilot(fake_home: Path) -> None:
    config = CopilotConfig.from_env({})

    assert config.home == fake_home / ".copilot"
    assert config.session_state_dir == fake_home / ".copilot" / "session-state"
    assert config.instructions_path == fake_home / ".copilot" / "copilot-instructions.md"


def test_copilot_home_replaces_complete_default_root(tmp_path: Path) -> None:
    configured = tmp_path / "custom-copilot"
    config = CopilotConfig.from_env({"COPILOT_HOME": str(configured)})

    assert config.home == configured
    assert config.session_state_dir == configured / "session-state"
    assert config.instructions_path == configured / "copilot-instructions.md"


def test_openclaw_gateway_requires_explicit_enablement() -> None:
    assert OpenClawConfig.from_env({}).gateway_enabled is False
    assert OpenClawConfig.from_env({"VARDOGER_OPENCLAW_GATEWAY": "0"}).gateway_enabled is False


def test_openclaw_gateway_accepts_explicit_boolean_values() -> None:
    for value in ("1", "true", "YES", "on"):
        assert OpenClawConfig.from_env({"VARDOGER_OPENCLAW_GATEWAY": value}).gateway_enabled


def test_claude_code_config_defaults_to_dot_claude(fake_home: Path) -> None:
    config = ClaudeCodeConfig.from_env({})

    assert (config.home, config.projects_dir, config.rules_dir) == (
        fake_home / ".claude",
        fake_home / ".claude" / "projects",
        fake_home / ".claude" / "rules",
    )


def test_claude_config_dir_replaces_complete_default_root(tmp_path: Path) -> None:
    config = ClaudeCodeConfig.from_env({"CLAUDE_CONFIG_DIR": str(tmp_path / "c")})

    assert (config.projects_dir, config.rules_dir) == (
        tmp_path / "c" / "projects",
        tmp_path / "c" / "rules",
    )


def test_codex_config_defaults_to_dot_codex(fake_home: Path) -> None:
    config = CodexConfig.from_env({})

    assert (
        config.sessions_dir,
        config.archived_sessions_dir,
        config.agents_path,
        config.agents_override_path,
    ) == (
        fake_home / ".codex" / "sessions",
        fake_home / ".codex" / "archived_sessions",
        fake_home / ".codex" / "AGENTS.md",
        fake_home / ".codex" / "AGENTS.override.md",
    )


def test_codex_home_replaces_complete_default_root(tmp_path: Path) -> None:
    config = CodexConfig.from_env({"CODEX_HOME": f"  {tmp_path / 'x'}  "})

    assert config.home == tmp_path / "x"


def test_cline_config_defaults_to_dot_cline(fake_home: Path) -> None:
    config = ClineConfig.from_env({})

    assert config == ClineConfig(
        cline_dir=fake_home / ".cline",
        data_dir=fake_home / ".cline" / "data",
        sessions_dir=fake_home / ".cline" / "data" / "sessions",
    )
    assert config.legacy_tasks_dir == fake_home / ".cline" / "data" / "tasks"
    assert config.skills_dir == fake_home / ".cline" / "skills"


def test_cline_dir_relocates_derived_roots(tmp_path: Path) -> None:
    root = tmp_path / "custom"

    config = ClineConfig.from_env({"CLINE_DIR": str(root)})

    assert config == ClineConfig(
        cline_dir=root, data_dir=root / "data", sessions_dir=root / "data" / "sessions"
    )
    assert config.skills_dir == root / "skills"


def test_cline_data_and_session_overrides_take_precedence(tmp_path: Path) -> None:
    config = ClineConfig.from_env(
        {
            "CLINE_DIR": str(tmp_path / "root"),
            "CLINE_DATA_DIR": str(tmp_path / "data"),
            "CLINE_SESSION_DATA_DIR": "  ",
        }
    )

    assert config == ClineConfig(
        cline_dir=tmp_path / "root",
        data_dir=tmp_path / "data",
        sessions_dir=tmp_path / "data" / "sessions",
    )
    assert config.legacy_tasks_dir == tmp_path / "data" / "tasks"

    explicit = ClineConfig.from_env({"CLINE_SESSION_DATA_DIR": str(tmp_path / "s")})
    assert explicit.sessions_dir == tmp_path / "s"
