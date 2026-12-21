# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Read OpenAI Codex session rollout JSONL files.

Codex stores session rollouts at:
  ~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl
  ~/.codex/sessions/rollout-*.jsonl  (older format, flat)
  ~/.codex/archived_sessions/rollout-*.jsonl  (sessions archived in Codex)
(``CODEX_HOME`` replaces ``~/.codex``.)

Codex inlines instruction files, environment context, app/page context, and
similar synthetic content as "user" turns; those are dropped so only text the
user actually wrote is analyzed.

Legacy files use flat header and message objects. Current files wrap session
metadata and messages in ``payload`` objects under ``session_meta`` and
``response_item`` entries.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterator
from pathlib import Path

from pydantic import ValidationError

from vardoger.config import CodexConfig
from vardoger.history.models import Conversation, Message, extract_text, is_host_injected
from vardoger.models import CodexEntry

logger = logging.getLogger(__name__)

CODEX_TEXT_TYPES = ("input_text", "output_text", "text")

# Openings of "user" turns that Codex synthesizes itself.
HOST_INJECTED_PREFIXES: tuple[str, ...] = (
    "# AGENTS.md instructions",
    "<user_instructions>",
    "<environment_context>",
    "<external_",
    "<recommended_plugins>",
    "<turn_aborted>",
    "<skill>",
    "<heartbeat>",
    "<codex_internal_context>",
    "<codex_delegation>",
    "<in-app-browser-context>",
)


def discover_codex_files(
    codex_dir: Path | None = None,
    archived_dir: Path | None = None,
) -> list[tuple[Path, str]]:
    """Return (absolute_path, relative_path) pairs for all rollout files.

    Active rollouts are keyed relative to the sessions directory. Archived
    rollouts live outside it and are keyed by absolute path, which
    ``Path(base) / key`` resolves back to the file. When ``codex_dir`` is given
    explicitly, archived rollouts are only read if ``archived_dir`` is too.
    """
    if codex_dir is None:
        config = CodexConfig.from_env()
        codex_dir = config.sessions_dir
        archived_dir = archived_dir or config.archived_sessions_dir

    results: list[tuple[Path, str]] = []
    if codex_dir.is_dir():
        for jsonl_file in sorted(codex_dir.rglob("rollout-*.jsonl")):
            results.append((jsonl_file, str(jsonl_file.relative_to(codex_dir))))
    if archived_dir is not None and archived_dir.is_dir():
        for jsonl_file in sorted(archived_dir.rglob("rollout-*.jsonl")):
            results.append((jsonl_file, str(jsonl_file)))
    return results


def _iter_entries(path: Path) -> Iterator[CodexEntry]:
    """Yield validated CodexEntry rows from a JSONL file, skipping bad lines."""
    try:
        with path.open(encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    yield CodexEntry.model_validate_json(stripped)
                except ValidationError:
                    continue
    except OSError as exc:
        logger.warning("Could not read %s: %s", path, exc)


def _entry_to_message_or_session(
    entry: CodexEntry, session_id: str | None
) -> tuple[Message | None, str | None]:
    """Return a message or updated session ID from either rollout schema."""
    if entry.id and entry.timestamp and not entry.type:
        return None, entry.id

    if entry.type == "session_meta":
        nested_id = entry.payload.id or entry.payload.session_id
        return None, nested_id or session_id

    if entry.type == "message":
        role = entry.role
        content = entry.content
    elif entry.type == "response_item" and entry.payload.type == "message":
        role = entry.payload.role
        content = entry.payload.content
    else:
        return None, session_id

    if role not in ("user", "assistant"):
        return None, session_id

    text = extract_text(content, text_types=CODEX_TEXT_TYPES)
    if not text.strip() or (role == "user" and is_host_injected(text, HOST_INJECTED_PREFIXES)):
        return None, session_id
    return Message(role=role, content=text), session_id


def _parse_rollout(path: Path, rel_path: str) -> Conversation | None:
    """Parse a single Codex rollout JSONL file."""
    messages: list[Message] = []
    session_id: str | None = None
    project: str | None = None

    for entry in _iter_entries(path):
        if entry.type == "session_meta" and entry.payload.cwd and project is None:
            project = entry.payload.cwd
        message, session_id = _entry_to_message_or_session(entry, session_id)
        if message is not None:
            messages.append(message)

    if not messages:
        return None

    return Conversation(
        messages=messages,
        platform="codex",
        project=project,
        session_id=session_id or path.stem,
        source_path=rel_path,
    )


def read_codex_history(
    codex_dir: Path | None = None,
    file_filter: Callable[[Path, str], bool] | None = None,
    archived_dir: Path | None = None,
) -> list[Conversation]:
    """Discover and parse Codex session rollout files.

    If file_filter is provided, it is called with (abs_path, rel_path) for
    each discovered file. Only files where the filter returns True are parsed.
    """
    all_files = discover_codex_files(codex_dir, archived_dir)

    conversations: list[Conversation] = []
    skipped = 0

    for abs_path, rel_path in all_files:
        if file_filter and not file_filter(abs_path, rel_path):
            skipped += 1
            continue

        conv = _parse_rollout(abs_path, rel_path)
        if conv is not None:
            conversations.append(conv)

    logger.info(
        "Codex: found %d conversations (%d skipped)",
        len(conversations),
        skipped,
    )
    return conversations
