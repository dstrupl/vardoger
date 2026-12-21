# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for centralized host configuration."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from vardoger.config import (
    ClaudeCodeConfig,
    ClineConfig,
    CodexConfig,
    CopilotConfig,
    OpenClawConfig,
    OpenCodeConfig,
    PiConfig,
    VSCodeConfig,
)


def test_copilot_config_defaults_to_dot_copilot(fake_home: Path) -> None:
    config = CopilotConfig.from_env({})

    assert config.home == fake_home / ".copilot"
    assert config.session_state_dir == fake_home / ".copilot" / "session-state"
    assert config.instructions_path == fake_home / ".copilot" / "copilot-instructions.md"
    assert config.skills_dir == fake_home / ".copilot" / "skills"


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


def test_pi_config_defaults_to_dot_pi_agent(fake_home: Path) -> None:
    config = PiConfig.from_env({})
    agent_dir = fake_home / ".pi" / "agent"

    assert config == PiConfig(agent_dir=agent_dir, sessions_dir=agent_dir / "sessions")
    assert config.skills_dir == agent_dir / "skills"
    assert config.prompts_dir == agent_dir / "prompts"
    assert config.agents_path == agent_dir / "AGENTS.md"
    assert config.agents_override_path == agent_dir / "AGENTS.override.md"


def test_pi_agent_dir_relocates_sessions(tmp_path: Path) -> None:
    root = tmp_path / "agent"

    config = PiConfig.from_env({"PI_CODING_AGENT_DIR": str(root)})

    assert config == PiConfig(agent_dir=root, sessions_dir=root / "sessions")


def test_pi_settings_session_dir_is_honored_when_absolute(tmp_path: Path) -> None:
    root = tmp_path / "agent"
    root.mkdir()
    custom = tmp_path / "custom-sessions"
    (root / "settings.json").write_text(
        json.dumps({"defaultModel": "m", "sessionDir": str(custom)}), encoding="utf-8"
    )

    config = PiConfig.from_env({"PI_CODING_AGENT_DIR": str(root)})

    assert config == PiConfig(agent_dir=root, sessions_dir=custom)


def test_pi_settings_session_dir_expands_tilde(fake_home: Path) -> None:
    agent_dir = fake_home / ".pi" / "agent"
    agent_dir.mkdir(parents=True)
    (agent_dir / "settings.json").write_text('{"sessionDir": "~/pi-sessions"}', encoding="utf-8")

    assert PiConfig.from_env({}).sessions_dir == fake_home / "pi-sessions"


@pytest.mark.parametrize(
    "settings",
    ['{"sessionDir": "relative/sessions"}', '{"sessionDir": "  "}', "not json", "[]"],
)
def test_pi_unusable_settings_session_dir_falls_back(tmp_path: Path, settings: str) -> None:
    root = tmp_path / "agent"
    root.mkdir()
    (root / "settings.json").write_text(settings, encoding="utf-8")

    assert PiConfig.from_env({"PI_CODING_AGENT_DIR": str(root)}).sessions_dir == root / "sessions"


def test_pi_session_dir_env_takes_precedence_over_settings(tmp_path: Path) -> None:
    root = tmp_path / "agent"
    root.mkdir()
    (root / "settings.json").write_text(
        json.dumps({"sessionDir": str(tmp_path / "from-settings")}), encoding="utf-8"
    )

    config = PiConfig.from_env(
        {
            "PI_CODING_AGENT_DIR": str(root),
            "PI_CODING_AGENT_SESSION_DIR": str(tmp_path / "from-env"),
        }
    )

    assert config == PiConfig(agent_dir=root, sessions_dir=tmp_path / "from-env")


def test_vscode_config_defaults_per_operating_system(fake_home: Path) -> None:
    def user_dirs(base: Path) -> tuple[Path, ...]:
        return (base / "Code" / "User", base / "Code - Insiders" / "User")

    imports = fake_home / ".vardoger" / "imports" / "vscode"
    assert [
        VSCodeConfig.from_env({}, platform="darwin"),
        VSCodeConfig.from_env({}, platform="linux"),
        VSCodeConfig.from_env({"XDG_CONFIG_HOME": "/xdg"}, platform="linux"),
        VSCodeConfig.from_env({}, platform="win32"),
        VSCodeConfig.from_env({"APPDATA": "/appdata"}, platform="win32"),
    ] == [
        VSCodeConfig(user_dirs(fake_home / "Library" / "Application Support"), imports),
        VSCodeConfig(user_dirs(fake_home / ".config"), imports),
        VSCodeConfig(user_dirs(Path("/xdg")), imports),
        VSCodeConfig(user_dirs(fake_home / "AppData" / "Roaming"), imports),
        VSCodeConfig(user_dirs(Path("/appdata")), imports),
    ]


def test_vscode_user_dirs_override_replaces_defaults(fake_home: Path) -> None:
    configured = os.pathsep.join(["/a/User", " ", "~/b/User"])

    config = VSCodeConfig.from_env({"VARDOGER_VSCODE_USER_DIRS": configured}, platform="darwin")

    assert config == VSCodeConfig(
        user_dirs=(Path("/a/User"), fake_home / "b" / "User"),
        import_dir=fake_home / ".vardoger" / "imports" / "vscode",
    )


def test_opencode_config_defaults(fake_home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("vardoger.config._OPENCODE_SYSTEM_APPLICATIONS", fake_home)
    assert OpenCodeConfig.from_env({}) == OpenCodeConfig(
        history_enabled=False,
        binary="opencode",
        server=None,
        config_dir=fake_home / ".config" / "opencode",
    )


def test_opencode_config_finds_the_macos_cli_when_not_on_path(
    fake_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("vardoger.config.sys.platform", "darwin")
    monkeypatch.setattr("vardoger.config._OPENCODE_SYSTEM_APPLICATIONS", fake_home)
    bundled = fake_home / "Applications/OpenCode.app/Contents/Resources/opencode-cli"
    bundled.parent.mkdir(parents=True)
    bundled.touch()
    bundled.chmod(0o700)
    bin_dir = fake_home / "bin"
    bin_dir.mkdir()
    env = {"PATH": str(bin_dir)}

    assert OpenCodeConfig.from_env(env).binary == str(bundled)
    standalone = bin_dir / "opencode"
    standalone.touch()
    standalone.chmod(0o700)
    assert OpenCodeConfig.from_env(env).binary == "opencode"
    assert (
        OpenCodeConfig.from_env({**env, "VARDOGER_OPENCODE_BIN": "custom-cli"}).binary
        == "custom-cli"
    )


def test_opencode_config_reads_overrides(fake_home: Path, tmp_path: Path) -> None:
    config = OpenCodeConfig.from_env(
        {
            "VARDOGER_OPENCODE_HISTORY": " Yes ",
            "VARDOGER_OPENCODE_BIN": "~/bin/opencode-cli",
            "VARDOGER_OPENCODE_SERVER": "http://127.0.0.1:4096",
            "XDG_CONFIG_HOME": str(tmp_path / "xdg"),
        }
    )

    assert config == OpenCodeConfig(
        history_enabled=True,
        binary=str(fake_home / "bin" / "opencode-cli"),
        server="http://127.0.0.1:4096",
        config_dir=tmp_path / "xdg" / "opencode",
    )
    assert (
        config.agents_path,
        config.skills_dir,
        config.commands_dir,
        config.claude_fallback_path,
    ) == (
        tmp_path / "xdg" / "opencode" / "AGENTS.md",
        tmp_path / "xdg" / "opencode" / "skills",
        tmp_path / "xdg" / "opencode" / "commands",
        fake_home / ".claude" / "CLAUDE.md",
    )


def test_opencode_history_requires_explicit_true_value() -> None:
    assert [
        OpenCodeConfig.from_env({"VARDOGER_OPENCODE_HISTORY": value}).history_enabled
        for value in ("", "0", "false", "no", "1", "on")
    ] == [False, False, False, False, True, True]
