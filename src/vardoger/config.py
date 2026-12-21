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
class ClineConfig:
    """Filesystem locations owned by Cline's shared SDK (Cline 4.x).

    Resolution mirrors Cline's ``sdk/packages/shared/src/storage/paths.ts``:
    ``CLINE_DIR`` replaces ``~/.cline``; ``CLINE_DATA_DIR`` replaces
    ``<cline_dir>/data``; ``CLINE_SESSION_DATA_DIR`` replaces
    ``<data_dir>/sessions``. Each override takes precedence over the default
    derived from its parent, independently of the other overrides.
    """

    cline_dir: Path
    data_dir: Path
    sessions_dir: Path

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> ClineConfig:
        """Build configuration from Cline's directory overrides and the current home."""
        values = os.environ if environ is None else environ
        cline_dir = _env_path(values, "CLINE_DIR") or Path.home() / ".cline"
        data_dir = _env_path(values, "CLINE_DATA_DIR") or cline_dir / "data"
        sessions_dir = _env_path(values, "CLINE_SESSION_DATA_DIR") or data_dir / "sessions"
        return cls(cline_dir=cline_dir, data_dir=data_dir, sessions_dir=sessions_dir)

    @property
    def legacy_tasks_dir(self) -> Path:
        """Pre-SDK task histories written by the Cline CLI, JetBrains, and VS Code 3.x."""
        return self.data_dir / "tasks"

    @property
    def skills_dir(self) -> Path:
        """User-global skills directory scanned by Cline."""
        return self.cline_dir / "skills"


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
    return _env_path(values, variable) or Path.home() / default_name


def _env_path(values: Mapping[str, str], name: str) -> Path | None:
    """Return the expanded path stored in ``name``, or ``None`` when unset/blank."""
    configured = values.get(name, "").strip()
    return Path(configured).expanduser() if configured else None
