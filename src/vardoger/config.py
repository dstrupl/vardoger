# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Centralized environment-backed configuration for supported hosts."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ClaudeCodeConfig:
    """Filesystem locations owned by Claude Code.

    ``CLAUDE_CONFIG_DIR`` relocates the complete ``~/.claude`` directory.
    Current Claude Code releases stop loading ``~/.claude`` instructions when
    it is set, so history and user-global rules must follow the same root.
    """

    home: Path

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> ClaudeCodeConfig:
        """Build configuration from ``CLAUDE_CONFIG_DIR`` and the current home."""
        return cls(home=_home_from_env(environ, "CLAUDE_CONFIG_DIR", ".claude"))

    @property
    def projects_dir(self) -> Path:
        """Directory containing per-project session transcripts."""
        return self.home / "projects"

    @property
    def rules_dir(self) -> Path:
        """User-global modular rules directory."""
        return self.home / "rules"


@dataclass(frozen=True)
class CodexConfig:
    """Filesystem locations owned by OpenAI Codex.

    ``CODEX_HOME`` relocates the complete ``~/.codex`` directory, including
    session rollouts and the user-global ``AGENTS.md``.
    """

    home: Path

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> CodexConfig:
        """Build configuration from ``CODEX_HOME`` and the current home."""
        return cls(home=_home_from_env(environ, "CODEX_HOME", ".codex"))

    @property
    def sessions_dir(self) -> Path:
        """Directory containing active session rollouts."""
        return self.home / "sessions"

    @property
    def archived_sessions_dir(self) -> Path:
        """Directory containing rollouts the user archived in Codex."""
        return self.home / "archived_sessions"

    @property
    def agents_path(self) -> Path:
        """User-global ``AGENTS.md`` managed by Vardoger."""
        return self.home / "AGENTS.md"

    @property
    def agents_override_path(self) -> Path:
        """Optional override that makes Codex ignore ``AGENTS.md`` entirely."""
        return self.home / "AGENTS.override.md"


@dataclass(frozen=True)
class CopilotConfig:
    """Filesystem locations owned by GitHub Copilot CLI.

    ``COPILOT_HOME`` replaces the complete default ``~/.copilot`` directory,
    so every Copilot integration must derive its paths from the same root.
    """

    home: Path

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> CopilotConfig:
        """Build configuration from ``COPILOT_HOME`` and the current home."""
        return cls(home=_home_from_env(environ, "COPILOT_HOME", ".copilot"))

    @property
    def session_state_dir(self) -> Path:
        """Directory containing current and legacy session event logs."""
        return self.home / "session-state"

    @property
    def instructions_path(self) -> Path:
        """User-global custom-instructions file."""
        return self.home / "copilot-instructions.md"


@dataclass(frozen=True)
class OpenClawConfig:
    """Opt-in access to OpenClaw's documented local Gateway CLI.

    Gateway reads are disabled by default because they connect to a running
    authenticated service rather than opening passive history files.  Vardoger
    never accepts a Gateway URL, token, or password; the official OpenClaw CLI
    resolves its own local configuration and authentication.
    """

    gateway_enabled: bool

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> OpenClawConfig:
        """Build configuration from an explicit boolean enablement flag."""
        values = os.environ if environ is None else environ
        raw = values.get("VARDOGER_OPENCLAW_GATEWAY", "").strip().lower()
        return cls(gateway_enabled=raw in {"1", "true", "yes", "on"})


def _home_from_env(environ: Mapping[str, str] | None, variable: str, default_name: str) -> Path:
    """Return a host home directory from ``variable`` or ``~/<default_name>``."""
    values = os.environ if environ is None else environ
    configured = values.get(variable, "").strip()
    return Path(configured).expanduser() if configured else Path.home() / default_name
