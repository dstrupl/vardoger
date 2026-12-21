# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Read GitHub Copilot Chat sessions stored by VS Code's local chat harness.

VS Code runs Copilot Chat on one of two harnesses:

* **Copilot harness** (the default in current releases) runs on the GitHub
  Copilot CLI engine. Its transcripts are written to
  ``<copilot-home>/session-state/<uuid>/events.jsonl`` (VS Code leaves a
  ``vscode.metadata.json`` marker next to them) and are therefore already
  analyzed by the ``copilot`` platform. This adapter deliberately does not
  read ``session-state`` so the same session is never counted twice.
* **Local harness** (deprecated; removal announced for February 2027)
  persists sessions in VS Code's user data directory, which this adapter
  reads::

      <user-dir>/workspaceStorage/<hash>/chatSessions/<sessionId>.json
      <user-dir>/workspaceStorage/<hash>/chatSessions/<sessionId>.jsonl
      <user-dir>/globalStorage/emptyWindowChatSessions/<sessionId>.json[l]

  ``<user-dir>`` is VS Code's ``User`` directory for the stable and Insiders
  builds on the current OS (see :class:`vardoger.config.VSCodeConfig`).
  ``workspaceStorage/<hash>/workspace.json`` maps the hash to the opened
  folder, which becomes the conversation's project.

A ``.json`` file is a complete ``{version: 3, sessionId, requests: [...]}``
document. Newer releases instead write a ``.jsonl`` append-only mutation log
(VS Code's ``ObjectMutationLog``): a kind-0 line holds a full snapshot, and
later lines set (1), push onto (2, optionally truncating to index ``i``
first) or delete (3) the value at an object path ``k``. The log is replayed in
order to recover the final session. When both representations of a session
exist, the ``.jsonl`` log wins, mirroring VS Code, and the ``.json`` file is
used only if the log cannot be replayed.

Users can additionally save sessions with VS Code's documented "Chat: Export
Chat..." command into ``~/.vardoger/imports/vscode/`` (same request schema).

Each request contributes the user prompt (``message.text``) and the
assistant's markdown response; tool invocations, edits, code-block URIs, and
other non-prose parts are dropped.

Checkpoint keys are absolute file paths because sessions come from several
independent roots; :func:`resolve_vscode_file` maps them back.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlparse
from urllib.request import url2pathname

from pydantic import ValidationError

from vardoger.config import VSCodeConfig
from vardoger.history.models import Conversation, Message, is_host_injected
from vardoger.models import (
    VSCodeChatRequest,
    VSCodeChatSession,
    VSCodeMutationEntry,
    VSCodeResponsePart,
    VSCodeWorkspace,
)

logger = logging.getLogger(__name__)

# No host-generated "user" request wrappers have been observed in local
# harness sessions; the filter still drops requests embedding Vardoger output.
_HOST_INJECTED_PREFIXES: tuple[str, ...] = ()

# Response parts carrying an ``IMarkdownString`` in ``content``.
_MARKDOWN_CONTENT_KINDS = frozenset({"markdownContent", "markdownVuln"})

_LOG_INITIAL = 0
_LOG_SET = 1
_LOG_PUSH = 2
_LOG_DELETE = 3

_SESSION_DIR_NAME = "chatSessions"


def discover_vscode_files(config: VSCodeConfig | None = None) -> list[tuple[Path, str]]:
    """Return ``(absolute_path, key)`` pairs for every VS Code chat session file.

    The key is the absolute path. When ``<id>.jsonl`` and ``<id>.json`` share a
    directory only the log is returned (it supersedes the flat file).
    """
    cfg = config or VSCodeConfig.from_env()
    paths: list[Path] = []
    for user_dir in cfg.user_dirs:
        workspace_root = user_dir / "workspaceStorage"
        if workspace_root.is_dir():
            for workspace_dir in sorted(p for p in workspace_root.iterdir() if p.is_dir()):
                paths.extend(_session_files(workspace_dir / _SESSION_DIR_NAME))
        paths.extend(_session_files(user_dir / "globalStorage" / "emptyWindowChatSessions"))
    if cfg.import_dir.is_dir():
        paths.extend(p for p in sorted(cfg.import_dir.rglob("*.json")) if p.is_file())
    return [(path, str(path)) for path in paths]


def resolve_vscode_file(key: str) -> Path:
    """Map a key from :func:`discover_vscode_files` back to its file."""
    return Path(key)


def read_vscode_history(
    config: VSCodeConfig | None = None,
    file_filter: Callable[[Path, str], bool] | None = None,
) -> list[Conversation]:
    """Discover and parse VS Code local-harness chat sessions and chat exports.

    If ``file_filter`` is provided, it is called with ``(abs_path, key)`` for
    each discovered file; only files where it returns True are parsed. A
    session ID seen in several files (for example a session copied into the
    import directory) is kept once, preferring the most recent activity.
    """
    conversations: dict[str, tuple[float, Conversation]] = {}
    skipped = 0
    for abs_path, key in discover_vscode_files(config):
        if file_filter and not file_filter(abs_path, key):
            skipped += 1
            continue
        parsed = _parse_file(abs_path, key)
        if parsed is None:
            continue
        session, conversation = parsed
        dedupe_key = session.sessionId or key
        last_activity = _last_activity(session)
        existing = conversations.get(dedupe_key)
        if existing is None or last_activity > existing[0]:
            conversations[dedupe_key] = (last_activity, conversation)

    logger.info(
        "VS Code: found %d conversations (%d skipped)",
        len(conversations),
        skipped,
    )
    return [conversation for _activity, conversation in conversations.values()]


def _session_files(directory: Path) -> list[Path]:
    """Return one session file per stem in ``directory``, preferring ``.jsonl``."""
    if not directory.is_dir():
        return []
    by_stem: dict[str, Path] = {}
    for path in sorted(directory.iterdir()):
        if not path.is_file() or path.suffix not in {".json", ".jsonl"}:
            continue
        current = by_stem.get(path.stem)
        if current is None or path.suffix == ".jsonl":
            by_stem[path.stem] = path
    return [by_stem[stem] for stem in sorted(by_stem)]


def _parse_file(path: Path, key: str) -> tuple[VSCodeChatSession, Conversation] | None:
    """Parse one session/export file into its session model and Conversation."""
    session = _load_session(path)
    if session is None:
        return None

    messages: list[Message] = []
    for request in session.requests:
        messages.extend(_request_messages(request))
    if not messages:
        return None

    project = None
    if path.parent.name == _SESSION_DIR_NAME:
        project = _workspace_project(path.parent.parent / "workspace.json")
    conversation = Conversation(
        messages=messages,
        platform="vscode",
        project=project,
        session_id=session.sessionId or path.stem,
        source_path=key,
    )
    return session, conversation


def _load_session(path: Path) -> VSCodeChatSession | None:
    """Load a flat session/export, or replay a mutation log with ``.json`` fallback."""
    if path.suffix == ".jsonl":
        session = _replay_log(path)
        fallback = path.with_suffix(".json")
        if session is None and fallback.is_file():
            return _load_flat(fallback)
        return session
    return _load_flat(path)


def _load_flat(path: Path) -> VSCodeChatSession | None:
    try:
        return VSCodeChatSession.model_validate_json(path.read_text(encoding="utf-8"))
    except (OSError, ValidationError) as exc:
        logger.debug("Ignoring unreadable VS Code chat file %s: %s", path, exc)
        return None


def _replay_log(path: Path) -> VSCodeChatSession | None:
    """Rebuild the final session state from a ``.jsonl`` mutation log.

    Mutations before the first snapshot are skipped and a later snapshot
    replaces the state, as VS Code does. A mutation whose path does not exist
    is ignored instead of discarding the session.
    """
    state: Any = None
    try:
        with path.open(encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    entry = VSCodeMutationEntry.model_validate_json(stripped)
                except ValidationError:
                    continue
                if entry.kind == _LOG_INITIAL:
                    state = entry.v
                elif state is not None:
                    _apply_mutation(state, entry)
    except OSError as exc:
        logger.warning("Could not read %s: %s", path, exc)
        return None

    if not isinstance(state, dict):
        return None
    try:
        return VSCodeChatSession.model_validate(state)
    except ValidationError:
        return None


def _apply_mutation(state: Any, entry: VSCodeMutationEntry) -> None:
    """Apply one set/push/delete entry to ``state`` in place."""
    if not entry.k:
        return
    try:
        parent = state
        for step in entry.k[:-1]:
            parent = _child(parent, step)
        last = entry.k[-1]
        if entry.kind == _LOG_SET:
            _assign(parent, last, entry.v)
        elif entry.kind == _LOG_DELETE:
            _delete(parent, last)
        elif entry.kind == _LOG_PUSH:
            items = _existing(parent, last) or []
            if not isinstance(items, list):
                return
            if entry.i is not None:
                del items[entry.i :]
            if isinstance(entry.v, list):
                items.extend(entry.v)
            _assign(parent, last, items)
    except (KeyError, IndexError, TypeError, ValueError):
        logger.debug("Ignoring inapplicable VS Code chat log entry at %s", entry.k)


def _child(container: Any, step: str | int) -> Any:
    """Return ``container[step]`` for a JSON object or array."""
    if isinstance(container, list):
        return container[int(step)]
    if isinstance(container, dict):
        return container[str(step)]
    raise TypeError(type(container).__name__)


def _existing(container: Any, step: str | int) -> Any:
    """Return ``container[step]``, or None when the key/index is absent."""
    try:
        return _child(container, step)
    except (KeyError, IndexError):
        return None


def _assign(container: Any, step: str | int, value: Any) -> None:
    """Set ``container[step] = value``, growing arrays like JavaScript does."""
    if isinstance(container, list):
        index = int(step)
        if index >= len(container):
            container.extend([None] * (index + 1 - len(container)))
        container[index] = value
    elif isinstance(container, dict):
        container[str(step)] = value
    else:
        raise TypeError(type(container).__name__)


def _delete(container: Any, step: str | int) -> None:
    if isinstance(container, list):
        container[int(step)] = None
    elif isinstance(container, dict):
        container.pop(str(step), None)
    else:
        raise TypeError(type(container).__name__)


def _request_messages(request: VSCodeChatRequest) -> list[Message]:
    """Return the user prompt and assistant reply of one request."""
    timestamp = _timestamp(request.timestamp)
    messages: list[Message] = []
    message = request.message
    user_text = message if isinstance(message, str) else message.text
    if user_text.strip() and not is_host_injected(user_text, _HOST_INJECTED_PREFIXES):
        messages.append(Message(role="user", content=user_text, timestamp=timestamp))
    assistant_text = "".join(_part_text(part) for part in request.response).strip()
    if assistant_text:
        messages.append(Message(role="assistant", content=assistant_text, timestamp=timestamp))
    return messages


def _part_text(part: VSCodeResponsePart) -> str:
    """Return the prose contributed by one response part ("" for non-prose parts)."""
    if part.kind is None:
        return part.value or ""
    if part.kind in _MARKDOWN_CONTENT_KINDS and part.content is not None:
        return part.content.value
    if part.kind == "inlineReference" and part.inlineReference is not None:
        reference = part.inlineReference
        name = reference.name or PurePosixPath(reference.path or reference.fsPath or "").name
        return f"`{name}`" if name else ""
    return ""


def _workspace_project(workspace_json: Path) -> str | None:
    """Return the local folder a ``workspaceStorage`` entry belongs to."""
    try:
        workspace = VSCodeWorkspace.model_validate_json(workspace_json.read_text(encoding="utf-8"))
    except (OSError, ValidationError):
        return None
    if workspace.folder:
        return _file_uri_path(workspace.folder)
    if workspace.workspace:
        workspace_file = _file_uri_path(workspace.workspace)
        return str(Path(workspace_file).parent) if workspace_file else None
    return None


def _file_uri_path(uri: str) -> str | None:
    """Decode a ``file://`` URI to a local path; other schemes (remote) yield None."""
    parsed = urlparse(uri)
    if parsed.scheme != "file":
        return None
    return url2pathname(parsed.path) if parsed.path else None


def _timestamp(epoch_ms: float | None) -> datetime | None:
    if epoch_ms is None:
        return None
    try:
        return datetime.fromtimestamp(epoch_ms / 1000, tz=UTC)
    except (OverflowError, OSError, ValueError):
        return None


def _last_activity(session: VSCodeChatSession) -> float:
    """Return the session's last activity in epoch ms (0 when unknown)."""
    timestamps = [r.timestamp for r in session.requests if r.timestamp is not None]
    return max([session.lastMessageDate or 0, *timestamps])
