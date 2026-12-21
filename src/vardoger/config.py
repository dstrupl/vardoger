# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Centralized environment-backed configuration for supported hosts."""

from __future__ import annotations

import os
import shutil
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from pydantic import ValidationError

from vardoger.models import PiSettings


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

    @property
    def skills_dir(self) -> Path:
        """Personal skills directory read by Copilot CLI and Copilot Chat in VS Code."""
        return self.home / "skills"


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
class PiConfig:
    """Filesystem locations owned by the pi coding agent.

    ``PI_CODING_AGENT_DIR`` replaces the ``~/.pi/agent`` directory that holds
    settings, user skills, prompt templates, and the user-global context file.
    Session storage resolves like pi itself: ``PI_CODING_AGENT_SESSION_DIR``,
    then the ``sessionDir`` setting in ``<agent_dir>/settings.json``, then
    ``<agent_dir>/sessions``. A relative ``sessionDir`` resolves against the
    directory pi was started in, which differs per session, so Vardoger only
    honors absolute (or ``~``-prefixed) values.
    """

    agent_dir: Path
    sessions_dir: Path

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> PiConfig:
        """Build configuration from pi's directory overrides and ``settings.json``."""
        values = os.environ if environ is None else environ
        agent_dir = _env_path(values, "PI_CODING_AGENT_DIR") or Path.home() / ".pi" / "agent"
        sessions_dir = (
            _env_path(values, "PI_CODING_AGENT_SESSION_DIR")
            or _pi_settings_session_dir(agent_dir / "settings.json")
            or agent_dir / "sessions"
        )
        return cls(agent_dir=agent_dir, sessions_dir=sessions_dir)

    @property
    def skills_dir(self) -> Path:
        """User-global skills directory scanned by pi."""
        return self.agent_dir / "skills"

    @property
    def prompts_dir(self) -> Path:
        """User-global prompt templates exposed as slash commands."""
        return self.agent_dir / "prompts"

    @property
    def agents_path(self) -> Path:
        """Default user-global ``AGENTS.md`` managed by Vardoger."""
        return self.agent_dir / "AGENTS.md"

    @property
    def agents_override_path(self) -> Path:
        """Optional override that pi loads instead of the agent-dir ``AGENTS.md``."""
        return self.agent_dir / "AGENTS.override.md"


@dataclass(frozen=True)
class VSCodeConfig:
    """Filesystem locations used to read GitHub Copilot Chat in VS Code.

    ``user_dirs`` lists candidate VS Code ``User`` data directories (stable
    and Insiders) for the current operating system.
    ``VARDOGER_VSCODE_USER_DIRS`` replaces the defaults with an
    ``os.pathsep``-separated list, e.g. for portable installs or
    ``--user-data-dir`` profiles. ``import_dir`` holds JSON files the user
    saved with VS Code's documented "Chat: Export Chat..." command.
    """

    user_dirs: tuple[Path, ...]
    import_dir: Path

    @classmethod
    def from_env(
        cls,
        environ: Mapping[str, str] | None = None,
        platform: str | None = None,
    ) -> VSCodeConfig:
        """Build configuration from the environment, home, and OS (``sys.platform``)."""
        values = os.environ if environ is None else environ
        configured = values.get("VARDOGER_VSCODE_USER_DIRS", "")
        user_dirs = tuple(
            Path(entry.strip()).expanduser()
            for entry in configured.split(os.pathsep)
            if entry.strip()
        )
        return cls(
            user_dirs=user_dirs or _default_vscode_user_dirs(values, platform or sys.platform),
            import_dir=Path.home() / ".vardoger" / "imports" / "vscode",
        )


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


@dataclass(frozen=True)
class OpenCodeConfig:
    """Opt-in access to OpenCode V2 history through the official ``opencode`` CLI.

    History reads are disabled by default because the CLI talks to the user's
    running OpenCode background service rather than opening passive files.
    Vardoger never opens OpenCode's SQLite database, which also stores
    credentials.

    ``VARDOGER_OPENCODE_HISTORY`` enables history reads. ``VARDOGER_OPENCODE_BIN``
    selects the CLI executable. Without an override, use ``opencode`` on
    ``PATH`` or the CLI bundled with OpenCode.app on macOS.
    ``VARDOGER_OPENCODE_SERVER`` is forwarded as ``--server`` to target a
    specific server URL instead of the background service. ``XDG_CONFIG_HOME``
    relocates ``~/.config``, which holds OpenCode's global instructions,
    skills, and commands.
    """

    history_enabled: bool
    binary: str
    server: str | None
    config_dir: Path

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> OpenCodeConfig:
        """Build configuration from Vardoger's OpenCode variables and XDG paths."""
        values = os.environ if environ is None else environ
        raw_enabled = values.get("VARDOGER_OPENCODE_HISTORY", "").strip().lower()
        server = values.get("VARDOGER_OPENCODE_SERVER", "").strip()
        xdg_config = _env_path(values, "XDG_CONFIG_HOME") or Path.home() / ".config"
        return cls(
            history_enabled=raw_enabled in _TRUE_VALUES,
            binary=_opencode_binary(values),
            server=server or None,
            config_dir=xdg_config / "opencode",
        )

    @property
    def agents_path(self) -> Path:
        """User-global ``AGENTS.md`` loaded by OpenCode."""
        return self.config_dir / "AGENTS.md"

    @property
    def skills_dir(self) -> Path:
        """User-global skills directory (skill ID = directory name)."""
        return self.config_dir / "skills"

    @property
    def commands_dir(self) -> Path:
        """User-global Markdown slash-command directory."""
        return self.config_dir / "commands"

    @property
    def claude_fallback_path(self) -> Path:
        """Claude Code instructions OpenCode loads only without a global ``AGENTS.md``."""
        return Path.home() / ".claude" / "CLAUDE.md"


_TRUE_VALUES = frozenset({"1", "true", "yes", "on"})


def _home_from_env(environ: Mapping[str, str] | None, variable: str, default_name: str) -> Path:
    """Return a host home directory from ``variable`` or ``~/<default_name>``."""
    values = os.environ if environ is None else environ
    return _env_path(values, variable) or Path.home() / default_name


_VSCODE_PRODUCT_DIRS = ("Code", "Code - Insiders")


def _default_vscode_user_dirs(values: Mapping[str, str], platform: str) -> tuple[Path, ...]:
    """Return VS Code stable/Insiders ``User`` directories for ``platform``."""
    home = Path.home()
    if platform == "darwin":
        base = home / "Library" / "Application Support"
    elif platform.startswith("win"):
        base = _env_path(values, "APPDATA") or home / "AppData" / "Roaming"
    else:
        base = _env_path(values, "XDG_CONFIG_HOME") or home / ".config"
    return tuple(base / product / "User" for product in _VSCODE_PRODUCT_DIRS)


def _env_path(values: Mapping[str, str], name: str) -> Path | None:
    """Return the expanded path stored in ``name``, or ``None`` when unset/blank."""
    configured = values.get(name, "").strip()
    return Path(configured).expanduser() if configured else None


def _pi_settings_session_dir(settings_path: Path) -> Path | None:
    """Return pi's absolute ``sessionDir`` setting, or ``None`` when unusable."""
    try:
        raw = settings_path.read_text(encoding="utf-8")
    except OSError:
        return None
    try:
        configured = (PiSettings.model_validate_json(raw).sessionDir or "").strip()
    except ValidationError:
        return None
    if not configured:
        return None
    path = Path(configured).expanduser()
    return path if path.is_absolute() else None


_OPENCODE_SYSTEM_APPLICATIONS = Path("/Applications")
_OPENCODE_BUNDLED_CLI = Path("OpenCode.app/Contents/Resources/opencode-cli")


def _opencode_binary(values: Mapping[str, str]) -> str:
    configured = values.get("VARDOGER_OPENCODE_BIN", "").strip()
    if configured:
        return str(Path(configured).expanduser())
    if sys.platform == "darwin" and not shutil.which(
        "opencode", path=values.get("PATH", os.defpath)
    ):
        for directory in (_OPENCODE_SYSTEM_APPLICATIONS, Path.home() / "Applications"):
            bundled_cli = directory / _OPENCODE_BUNDLED_CLI
            if bundled_cli.is_file() and os.access(bundled_cli, os.X_OK):
                return str(bundled_cli)
    return "opencode"
