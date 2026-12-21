# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Read Cline conversation histories.

Cline has persisted conversations in three layouts over time. vardoger reads
all of them and keeps one copy per session/task id, preferring the newest
layout:

1. **Cline 4.x SDK sessions** (VS Code extension 4.x, CLI, JetBrains)::

       ~/.cline/data/sessions/<id>/<id>.messages.json

   A ``{version, agent, sessionId, messages: [...]}`` document (messages
   contract v1). Subagent transcripts share the folder as
   ``<agentId>.messages.json`` and are ignored; only the file whose stem
   equals the directory name is the lead session. The sibling
   ``<id>.json`` manifest supplies the workspace root when present.
   ``CLINE_DIR`` / ``CLINE_DATA_DIR`` / ``CLINE_SESSION_DATA_DIR`` relocate
   the tree (see :class:`vardoger.config.ClineConfig`).

2. **Pre-SDK Cline data directory** (CLI, JetBrains, VS Code 3.x)::

       ~/.cline/data/tasks/<id>/api_conversation_history.json

3. **Legacy VS Code globalStorage** (``saoudrizwan.claude-dev``), e.g. on
   macOS::

       ~/Library/Application Support/Code/User/globalStorage/
           saoudrizwan.claude-dev/tasks/<id>/api_conversation_history.json

Both task layouts hold a JSON array of Anthropic-style ``{role, content}``
messages where ``content`` is a plain string or a list of content blocks.

Only user/assistant ``text`` content is kept; ``thinking``, ``tool_use``,
``tool_result``, and file blocks are dropped.

Relative paths (checkpoint keys) are distinct per source: SDK sessions use
``sessions/<id>/<id>.messages.json``, pre-SDK data tasks use
``tasks/<id>/api_conversation_history.json``, and globalStorage tasks keep
their original ``<id>/api_conversation_history.json`` key so existing
checkpoints stay valid.
"""

from __future__ import annotations

import json
import logging
import sys
from collections.abc import Callable
from pathlib import Path

from pydantic import ValidationError

from vardoger.config import ClineConfig
from vardoger.history.models import Conversation, Message, extract_text
from vardoger.models import (
    ClineMessage,
    ClineSessionManifest,
    ClineSessionMessage,
    ClineSessionMessagesFile,
)

logger = logging.getLogger(__name__)


def _default_cline_dir() -> Path:
    """Return the platform-specific default Cline VS Code globalStorage tasks directory."""
    home = Path.home()
    if sys.platform == "darwin":
        base = home / "Library" / "Application Support" / "Code" / "User" / "globalStorage"
    elif sys.platform.startswith("win"):
        appdata = Path.home() / "AppData" / "Roaming"
        base = appdata / "Code" / "User" / "globalStorage"
    else:
        base = home / ".config" / "Code" / "User" / "globalStorage"
    return base / "saoudrizwan.claude-dev" / "tasks"


DEFAULT_CLINE_DIR = _default_cline_dir()

RELEVANT_ROLES = {"user", "assistant"}

SESSIONS_PREFIX = "sessions/"
DATA_TASKS_PREFIX = "tasks/"
TASK_HISTORY_FILENAME = "api_conversation_history.json"
SESSION_MESSAGES_SUFFIX = ".messages.json"


def discover_cline_files(
    cline_dir: Path | None = None,
    config: ClineConfig | None = None,
) -> list[tuple[Path, str]]:
    """Return (absolute_path, relative_path) pairs, one per session/task id.

    ``cline_dir`` overrides the VS Code globalStorage tasks directory;
    ``config`` overrides the ``~/.cline`` roots (defaults to the environment).
    When the same id exists in several layouts, the SDK session wins over the
    pre-SDK data task, which wins over the globalStorage task.
    """
    cfg = config or ClineConfig.from_env()
    candidates = [
        *_discover_sessions(cfg.sessions_dir),
        *_discover_tasks(cfg.legacy_tasks_dir, DATA_TASKS_PREFIX),
        *_discover_tasks(cline_dir or DEFAULT_CLINE_DIR, ""),
    ]

    seen: set[str] = set()
    results: list[tuple[Path, str]] = []
    for abs_path, rel_path in candidates:
        session_id = abs_path.parent.name
        if session_id in seen:
            continue
        seen.add(session_id)
        results.append((abs_path, rel_path))
    return results


def resolve_cline_file(
    rel_path: str,
    cline_dir: Path | None = None,
    config: ClineConfig | None = None,
) -> Path:
    """Map a relative path from :func:`discover_cline_files` back to its file."""
    cfg = config or ClineConfig.from_env()
    if rel_path.startswith(SESSIONS_PREFIX):
        return cfg.sessions_dir / rel_path.removeprefix(SESSIONS_PREFIX)
    if rel_path.startswith(DATA_TASKS_PREFIX):
        return cfg.legacy_tasks_dir / rel_path.removeprefix(DATA_TASKS_PREFIX)
    return (cline_dir or DEFAULT_CLINE_DIR) / rel_path


def read_cline_history(
    cline_dir: Path | None = None,
    file_filter: Callable[[Path, str], bool] | None = None,
    config: ClineConfig | None = None,
) -> list[Conversation]:
    """Discover and parse every Cline session and task history.

    If ``file_filter`` is provided, it is called with ``(abs_path, rel_path)``
    for each discovered file; only files where the filter returns True are
    parsed.
    """
    all_files = discover_cline_files(cline_dir, config)

    conversations: list[Conversation] = []
    skipped = 0

    for abs_path, rel_path in all_files:
        if file_filter and not file_filter(abs_path, rel_path):
            skipped += 1
            continue

        session_id = abs_path.parent.name
        if rel_path.startswith(SESSIONS_PREFIX):
            conv = _parse_session(abs_path, session_id, rel_path)
        else:
            conv = _parse_task(abs_path, session_id, rel_path)
        if conv is not None:
            conversations.append(conv)

    logger.info(
        "Cline: found %d conversations (%d skipped)",
        len(conversations),
        skipped,
    )
    return conversations


def _discover_sessions(sessions_dir: Path) -> list[tuple[Path, str]]:
    """Return lead-session messages files, skipping subagent transcripts."""
    if not sessions_dir.is_dir():
        return []
    results: list[tuple[Path, str]] = []
    for session_dir in sorted(p for p in sessions_dir.iterdir() if p.is_dir()):
        messages_path = session_dir / f"{session_dir.name}{SESSION_MESSAGES_SUFFIX}"
        if not messages_path.is_file():
            continue
        rel = SESSIONS_PREFIX + messages_path.relative_to(sessions_dir).as_posix()
        results.append((messages_path, rel))
    return results


def _discover_tasks(tasks_dir: Path, prefix: str) -> list[tuple[Path, str]]:
    """Return task ``api_conversation_history.json`` files under ``tasks_dir``."""
    if not tasks_dir.is_dir():
        return []
    results: list[tuple[Path, str]] = []
    for task_dir in sorted(p for p in tasks_dir.iterdir() if p.is_dir()):
        history_path = task_dir / TASK_HISTORY_FILENAME
        if not history_path.is_file():
            continue
        relative = history_path.relative_to(tasks_dir)
        # The un-prefixed globalStorage key keeps its historical native form.
        rel = prefix + relative.as_posix() if prefix else str(relative)
        results.append((history_path, rel))
    return results


def _parse_session(path: Path, session_id: str, rel_path: str) -> Conversation | None:
    """Parse one Cline 4.x ``<id>.messages.json`` into a Conversation."""
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        logger.warning("Could not read %s: %s", path, exc)
        return None

    try:
        data = ClineSessionMessagesFile.model_validate_json(raw)
    except ValidationError as exc:
        logger.warning("Unexpected Cline session format in %s: %s", path, exc)
        return None

    messages = _to_messages(data.messages)
    if not messages:
        return None

    return Conversation(
        messages=messages,
        platform="cline",
        project=_session_workspace(path.parent / f"{session_id}.json"),
        session_id=data.sessionId or session_id,
        source_path=rel_path,
    )


def _parse_task(path: Path, task_id: str, rel_path: str) -> Conversation | None:
    """Parse one Cline api_conversation_history.json into a Conversation."""
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        logger.warning("Could not read %s: %s", path, exc)
        return None

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        logger.warning("Invalid JSON in %s: %s", path, exc)
        return None
    if not isinstance(data, list):
        logger.warning("Expected JSON array in %s, got %s", path, type(data).__name__)
        return None

    entries: list[ClineMessage] = []
    for raw_entry in data:
        if not isinstance(raw_entry, dict):
            continue
        try:
            entries.append(ClineMessage.model_validate(raw_entry))
        except ValidationError:
            continue

    messages = _to_messages(entries)
    if not messages:
        return None

    return Conversation(
        messages=messages,
        platform="cline",
        project=None,
        session_id=task_id,
        source_path=rel_path,
    )


def _to_messages(entries: list[ClineMessage] | list[ClineSessionMessage]) -> list[Message]:
    """Keep non-empty user/assistant text, dropping thinking and tool blocks."""
    messages: list[Message] = []
    for entry in entries:
        if entry.role not in RELEVANT_ROLES:
            continue
        text = extract_text(entry.content)
        if not text or not text.strip():
            continue
        messages.append(Message(role=entry.role, content=text))
    return messages


def _session_workspace(manifest_path: Path) -> str | None:
    """Return the workspace root (or cwd) recorded in a session manifest."""
    if not manifest_path.is_file():
        return None
    try:
        manifest = ClineSessionManifest.model_validate_json(
            manifest_path.read_text(encoding="utf-8")
        )
    except (OSError, ValidationError) as exc:
        logger.debug("Ignoring unreadable Cline session manifest %s: %s", manifest_path, exc)
        return None
    return manifest.workspace_root or manifest.cwd or None
