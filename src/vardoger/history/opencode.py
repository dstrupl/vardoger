# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Read OpenCode V2 history through the official ``opencode`` CLI.

OpenCode V2 keeps sessions in a local SQLite database that also stores
credentials (accounts, provider credentials, environment secrets). Vardoger
never opens, copies, or queries that database. History is read only through
the documented CLI, which talks to the user's running OpenCode service:

  - ``opencode api session.list`` (``GET /api/session``) lists sessions across
    every project, filtered server-side to root (non-subagent), non-archived
    sessions and paginated with opaque cursors. The OpenAPI operation ID is
    used because the CLI applies ``--param`` query parameters only to
    operation-ID requests; a raw ``get /api/session`` silently drops them.
  - ``opencode session export <id>`` returns one session's messages.

Reads are opt-in (``VARDOGER_OPENCODE_HISTORY=1``) because they reach a
running service, mirroring the OpenClaw Gateway reader. Vardoger never
passes ``--standalone`` (which would start a private server) and never
accepts a server password; the CLI resolves its own target and
authentication.

Each session becomes a keyed checkpoint source ``opencode/session/<id>``
fingerprinted by ``<id>:<time.updated>``, so incremental runs export only
sessions that changed since the last analysis.
"""

from __future__ import annotations

import logging
import re

# This adapter invokes a fixed OpenCode CLI argv and never enables a shell.
import subprocess  # nosec B404
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from vardoger.config import OpenCodeConfig
from vardoger.history.models import Conversation, HistorySource, Message, is_host_injected
from vardoger.models import (
    OpenCodeMessage,
    OpenCodeSessionExport,
    OpenCodeSessionInfo,
    OpenCodeSessionPage,
)

logger = logging.getLogger(__name__)

OpenCodeCall = Callable[[Sequence[str]], str]

SESSION_PAGE_SIZE = 200
CLI_TIMEOUT_SECONDS = 120
SOURCE_KEY_PREFIX = "opencode/session/"
MIN_MAJOR_VERSION = 2

# Wrapper openings OpenCode uses for host-written "user" turns. Instruction
# files and environment context are sent as system prompt sections, not user
# messages, so only Vardoger's own output markers (checked by
# ``is_host_injected``) need filtering today.
OPENCODE_INJECTED_PREFIXES: tuple[str, ...] = ()

HISTORY_DISABLED = (
    "OpenCode history access is disabled. Vardoger reads OpenCode history only "
    "through the official 'opencode' CLI, which talks to your running OpenCode "
    "service, so it requires an explicit opt-in: set VARDOGER_OPENCODE_HISTORY=1 "
    "and re-run. Vardoger never opens OpenCode's database."
)
CLI_TIMEOUT = (
    "The OpenCode CLI did not answer within {seconds} seconds. Check "
    "'opencode service status' and retry."
)
VERSION_UNKNOWN = (
    "Could not determine the OpenCode CLI version. Vardoger requires OpenCode V2; "
    "set VARDOGER_OPENCODE_BIN to a current 'opencode' CLI."
)
REPEATED_CURSOR = "OpenCode session.list repeated a pagination cursor; upgrade OpenCode and retry."

_VERSION_RE = re.compile(r"v?(\d+)\.(\d+)")
_ModelT = TypeVar("_ModelT", bound=BaseModel)


class UnsupportedOpenCodeHistoryError(RuntimeError):
    """Raised when OpenCode history cannot be read through the supported CLI."""


def discover_opencode_sources(
    call: OpenCodeCall | None = None,
    config: OpenCodeConfig | None = None,
) -> list[HistorySource]:
    """Return one keyed source per root, non-archived OpenCode session."""
    run = _prepare(call, config)
    return [_history_source(session) for session in _list_root_sessions(run)]


def read_opencode_history(
    source_filter: Callable[[HistorySource], bool] | None = None,
    call: OpenCodeCall | None = None,
    config: OpenCodeConfig | None = None,
) -> list[Conversation]:
    """Read root OpenCode sessions through ``opencode session export``.

    Subagent sessions (those with a ``parentID``) are skipped because their
    "user" turns are written by the parent model, not the user. Archived
    sessions are skipped too. When ``source_filter`` is provided it is called
    with each session's :class:`HistorySource`; only accepted sessions are
    exported.
    """
    run = _prepare(call, config)
    conversations: list[Conversation] = []
    skipped = 0
    for session in _list_root_sessions(run):
        source = _history_source(session)
        if source_filter is not None and not source_filter(source):
            skipped += 1
            continue
        export = _validate(
            OpenCodeSessionExport,
            run(["session", "export", session.id]),
            "session export",
        )
        conversation = _conversation(export.messages, session, source)
        if conversation is not None:
            conversations.append(conversation)
    logger.info("OpenCode: found %d conversations (%d skipped)", len(conversations), skipped)
    return conversations


def _prepare(call: OpenCodeCall | None, config: OpenCodeConfig | None) -> OpenCodeCall:
    """Enforce the opt-in flag and V2 requirement, returning the CLI caller."""
    cfg = config or OpenCodeConfig.from_env()
    if not cfg.history_enabled:
        raise UnsupportedOpenCodeHistoryError(HISTORY_DISABLED)
    run = call or _cli_caller(cfg)
    _require_v2(run(["--version"]))
    return run


def _require_v2(version_output: str) -> None:
    match = _VERSION_RE.search(version_output)
    if match is None:
        raise UnsupportedOpenCodeHistoryError(VERSION_UNKNOWN)
    if int(match.group(1)) < MIN_MAJOR_VERSION:
        raise UnsupportedOpenCodeHistoryError(_version_unsupported_message(match.group(0)))


def _list_root_sessions(run: OpenCodeCall) -> list[OpenCodeSessionInfo]:
    """Page through ``session.list`` across all projects.

    The server filters to root, non-archived sessions; the same conditions
    are re-checked locally so an older server that ignores a filter cannot
    leak subagent transcripts into the analysis.
    """
    sessions: list[OpenCodeSessionInfo] = []
    seen_ids: set[str] = set()
    seen_cursors: set[str] = set()
    params = [
        f"limit={SESSION_PAGE_SIZE}",
        "parentID=null",
        "archived=false",
        "order=desc",
    ]
    while True:
        page = _validate(OpenCodeSessionPage, run(_session_list_args(params)), "session.list")
        for session in page.data:
            if session.parentID or session.time.archived or session.id in seen_ids:
                continue
            seen_ids.add(session.id)
            sessions.append(session)
        cursor = page.cursor.next
        if not page.data or not cursor:
            break
        if cursor in seen_cursors:
            raise UnsupportedOpenCodeHistoryError(REPEATED_CURSOR)
        seen_cursors.add(cursor)
        # The cursor carries the first page's filters and order.
        params = [f"limit={SESSION_PAGE_SIZE}", f"cursor={cursor}"]
    return sessions


def _session_list_args(params: Sequence[str]) -> list[str]:
    args = ["api", "session.list"]
    for param in params:
        args.extend(("--param", param))
    return args


def _history_source(session: OpenCodeSessionInfo) -> HistorySource:
    updated = session.time.updated
    return HistorySource(
        key=f"{SOURCE_KEY_PREFIX}{session.id}",
        fingerprint=f"{session.id}:{updated}",
        modified_at=_from_millis(updated),
    )


def _conversation(
    messages: list[OpenCodeMessage],
    session: OpenCodeSessionInfo,
    source: HistorySource,
) -> Conversation | None:
    parsed: list[Message] = []
    for message in messages:
        text = _message_text(message)
        if not text:
            continue
        parsed.append(
            Message(role=message.type, content=text, timestamp=_from_millis(message.time.created))
        )
    if not parsed:
        return None
    return Conversation(
        messages=parsed,
        platform="opencode",
        project=session.location.directory or None,
        session_id=session.id,
        source_path=source.key,
        source_fingerprint=source.fingerprint,
    )


def _message_text(message: OpenCodeMessage) -> str:
    """Return user text or assistant text parts; reasoning and tools are dropped."""
    if message.type == "user":
        text = message.text.strip()
        if not text or is_host_injected(text, OPENCODE_INJECTED_PREFIXES):
            return ""
        return text
    if message.type == "assistant":
        return "\n".join(
            part.text for part in message.content if part.type == "text" and part.text.strip()
        ).strip()
    return ""


def _from_millis(value: float | None) -> datetime | None:
    if value is None:
        return None
    try:
        return datetime.fromtimestamp(value / 1000, tz=UTC)
    except (OverflowError, OSError, ValueError):
        return None


def _cli_caller(config: OpenCodeConfig) -> OpenCodeCall:
    """Return a caller that runs the configured OpenCode CLI with fixed argv."""

    def _call(args: Sequence[str]) -> str:
        command = [config.binary, *args]
        if config.server and "--version" not in args:
            command.extend(("--server", config.server))
        try:
            # The executable comes from configuration, every argument is built
            # internally, and shell=False remains in effect.
            result = subprocess.run(  # nosec B603
                command,
                check=False,
                capture_output=True,
                text=True,
                timeout=CLI_TIMEOUT_SECONDS,
            )
        except FileNotFoundError as exc:
            raise UnsupportedOpenCodeHistoryError(_cli_missing_message(config.binary)) from exc
        except subprocess.TimeoutExpired as exc:
            raise UnsupportedOpenCodeHistoryError(
                CLI_TIMEOUT.format(seconds=CLI_TIMEOUT_SECONDS)
            ) from exc
        except OSError as exc:
            raise UnsupportedOpenCodeHistoryError(
                _cli_unrunnable_message(config.binary, exc)
            ) from exc
        if result.returncode != 0:
            raise UnsupportedOpenCodeHistoryError(_call_failed_message(args, result.returncode))
        return result.stdout

    return _call


def _validate(model_type: type[_ModelT], raw: str, operation: str) -> _ModelT:
    try:
        return model_type.model_validate_json(raw)
    except ValidationError as exc:
        raise UnsupportedOpenCodeHistoryError(_invalid_response_message(operation)) from exc


def _cli_missing_message(binary: str) -> str:
    return (
        f"OpenCode history access is enabled, but the OpenCode CLI '{binary}' was "
        "not found. Install OpenCode V2 so 'opencode' is on PATH, set "
        "VARDOGER_OPENCODE_BIN to the full path of the CLI, or unset "
        "VARDOGER_OPENCODE_HISTORY."
    )


def _call_failed_message(args: Sequence[str], returncode: int) -> str:
    operation = " ".join(args[:2])
    return (
        f"OpenCode CLI command '{operation}' failed with exit code {returncode}. "
        "Check that the OpenCode service is running ('opencode service status'), "
        "then run the command directly for the CLI diagnostic."
    )


def _version_unsupported_message(version: str) -> str:
    return (
        f"OpenCode {version} detected, but Vardoger reads only OpenCode V2 history. "
        "Upgrade with 'opencode upgrade', or set VARDOGER_OPENCODE_BIN to an "
        "OpenCode V2 CLI."
    )


def _cli_unrunnable_message(binary: str, exc: OSError) -> str:
    return (
        f"Could not run the OpenCode CLI '{binary}': {exc.strerror or exc}. "
        "Set VARDOGER_OPENCODE_BIN to an executable OpenCode V2 CLI."
    )


def _invalid_response_message(operation: str) -> str:
    return (
        f"OpenCode {operation} returned an incompatible response. Upgrade OpenCode "
        "and Vardoger, or unset VARDOGER_OPENCODE_HISTORY."
    )
