# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Read pi coding agent session JSONL files.

pi stores one JSONL file per session at::

    <sessions>/--<cwd with / \\ : replaced by ->--/<timestamp>_<session-id>.jsonl

``<sessions>`` resolves like pi itself (see :class:`vardoger.config.PiConfig`):
``PI_CODING_AGENT_SESSION_DIR``, the absolute ``sessionDir`` setting, or
``~/.pi/agent/sessions`` (``PI_CODING_AGENT_DIR`` replaces ``~/.pi/agent``).

The first line is a ``session`` header with the session ``id``, its ``cwd``,
and, for sessions created by ``/fork`` or ``/clone``, the ``parentSession``
file path. Later lines are tree entries linked by ``id``/``parentId``.
Branching happens in place, so every ``message`` entry in the file is read in
file order regardless of which branch it belongs to.

Only ``user`` and ``assistant`` messages are kept, and only their ``text``
blocks: ``thinking`` and ``toolCall`` blocks, ``toolResult``/``system`` and
extension-defined roles, ``custom_message`` injections, and compaction or
branch summaries are dropped. Skill commands (``/skill:name``) are persisted
as the expanded skill file followed by the user's arguments; the skill body is
removed so only the arguments the user typed remain. ``@file`` CLI arguments
are inlined as ``<file name=...>`` blocks and removed the same way. The
expansion of Vardoger's own ``/vardoger`` prompt template is dropped.

``/fork`` and ``/clone`` copy the parent's entries verbatim (same ``id`` and
``timestamp``) into the new file. Messages a child file shares with its
``parentSession`` are skipped so forked history is analyzed once, even when
only the child file changed since the last checkpoint.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from pathlib import Path

from pydantic import ValidationError

from vardoger.config import PiConfig
from vardoger.history.models import Conversation, Message, extract_text, is_host_injected
from vardoger.models import PiSessionEntry

logger = logging.getLogger(__name__)

PI_TEXT_TYPES = ("text",)

# Openings of "user" turns that pi synthesizes itself and that could not be
# unwrapped down to the text the user typed (for example a truncated skill),
# plus the expansion of Vardoger's own ``/vardoger`` prompt template.
HOST_INJECTED_PREFIXES: tuple[str, ...] = (
    "<skill name=",
    "Personalize my assistant with Vardoger:",
)

# Mirrors pi's own parser for expanded ``/skill:name`` commands
# (``agent-session.js``): the skill block, then optional user arguments.
_SKILL_COMMAND = re.compile(
    r'<skill name="[^"]+" location="[^"]+">\n[\s\S]*?\n</skill>(?:\n\n(?P<args>[\s\S]+))?'
)
_FILE_BLOCK = re.compile(r'<file name="[^"]*">[\s\S]*?</file>\n?')

_EntryKey = tuple[str, str | None]


def discover_pi_files(sessions_dir: Path | None = None) -> list[tuple[Path, str]]:
    """Return (absolute_path, path relative to the sessions directory) pairs."""
    if sessions_dir is None:
        sessions_dir = PiConfig.from_env().sessions_dir
    if not sessions_dir.is_dir():
        return []
    return [
        (jsonl_file, str(jsonl_file.relative_to(sessions_dir)))
        for jsonl_file in sorted(sessions_dir.rglob("*.jsonl"))
        if jsonl_file.is_file()
    ]


def read_pi_history(
    sessions_dir: Path | None = None,
    file_filter: Callable[[Path, str], bool] | None = None,
) -> list[Conversation]:
    """Discover and parse pi session files.

    If file_filter is provided, it is called with (abs_path, rel_path) for
    each discovered file. Only files where the filter returns True are parsed.
    """
    parent_keys: dict[Path, frozenset[_EntryKey]] = {}
    conversations: list[Conversation] = []
    skipped = 0

    for abs_path, rel_path in discover_pi_files(sessions_dir):
        if file_filter and not file_filter(abs_path, rel_path):
            skipped += 1
            continue
        conv = _parse_session(abs_path, rel_path, parent_keys)
        if conv is not None:
            conversations.append(conv)

    logger.info("pi: found %d conversations (%d skipped)", len(conversations), skipped)
    return conversations


def _parse_session(
    path: Path,
    rel_path: str,
    parent_keys: dict[Path, frozenset[_EntryKey]],
) -> Conversation | None:
    """Parse one pi session file into a conversation."""
    messages: list[Message] = []
    session_id: str | None = None
    project: str | None = None
    inherited: frozenset[_EntryKey] = frozenset()
    seen_header = False

    for entry in _iter_entries(path):
        if entry.type == "session" and not seen_header:
            seen_header = True
            session_id = entry.id
            project = entry.cwd
            if entry.parentSession:
                inherited = _inherited_keys(Path(entry.parentSession), parent_keys)
            continue
        if entry.id is not None and (entry.id, entry.timestamp) in inherited:
            continue
        message = _entry_to_message(entry)
        if message is not None:
            messages.append(message)

    if not messages:
        return None
    return Conversation(
        messages=messages,
        platform="pi",
        project=project,
        session_id=session_id or path.stem.split("_", 1)[-1],
        source_path=rel_path,
    )


def _entry_to_message(entry: PiSessionEntry) -> Message | None:
    """Return the analyzable user/assistant message of an entry, if any."""
    if entry.type != "message" or entry.message is None:
        return None
    role = entry.message.role
    if role not in ("user", "assistant"):
        return None
    text = extract_text(entry.message.content, text_types=PI_TEXT_TYPES)
    if role == "user":
        text = _strip_host_wrappers(text)
        if is_host_injected(text, HOST_INJECTED_PREFIXES):
            return None
    if not text.strip():
        return None
    return Message(
        role=role,
        content=text,
        timestamp=_message_timestamp(entry.message.timestamp, entry.timestamp),
    )


def _strip_host_wrappers(text: str) -> str:
    """Remove pi-expanded skill bodies and inlined ``@file`` contents."""
    skill = _SKILL_COMMAND.fullmatch(text)
    if skill is not None:
        text = skill.group("args") or ""
    return _FILE_BLOCK.sub("", text)


def _inherited_keys(
    parent_path: Path,
    cache: dict[Path, frozenset[_EntryKey]],
) -> frozenset[_EntryKey]:
    """Return the (id, timestamp) keys of every entry in a parent session file."""
    if parent_path not in cache:
        cache[parent_path] = frozenset(
            (entry.id, entry.timestamp)
            for entry in _iter_entries(parent_path)
            if entry.type != "session" and entry.id is not None
        )
    return cache[parent_path]


def _iter_entries(path: Path) -> Iterator[PiSessionEntry]:
    """Yield validated entries from a JSONL file, skipping malformed lines."""
    if not path.is_file():
        return
    try:
        with path.open(encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    yield PiSessionEntry.model_validate_json(stripped)
                except ValidationError:
                    continue
    except (OSError, UnicodeDecodeError) as exc:
        logger.warning("Could not read %s: %s", path, exc)


def _message_timestamp(epoch_ms: float | None, iso: str | None) -> datetime | None:
    """Prefer the message's epoch-millisecond time, falling back to the entry's ISO time."""
    if epoch_ms is not None:
        try:
            return datetime.fromtimestamp(epoch_ms / 1000, tz=UTC)
        except (OverflowError, OSError, ValueError):
            pass
    if iso is None:
        return None
    try:
        parsed = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else parsed.replace(tzinfo=UTC)
