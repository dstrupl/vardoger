# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Staleness detection for vardoger personalizations.

Determines whether a platform's generated personalization is out of date
by comparing the current conversation history against the checkpoint and
generation metadata stored in state.json.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import UTC, datetime

from vardoger.checkpoint import CheckpointStore
from vardoger.history.models import HistorySource
from vardoger.legacy import WINDSURF_LEGACY_LABEL
from vardoger.models import GenerationRecord, StalenessReport

logger = logging.getLogger(__name__)

PLATFORM_KEY = {
    "cursor": "cursor",
    "claude-code": "claude_code",
    "codex": "codex",
    "openclaw": "openclaw",
    "copilot": "copilot",
    "windsurf": "windsurf",
    "cline": "cline",
    "devin": "devin",
    "pi": "pi",
    "vscode": "vscode",
    "opencode": "opencode",
}

OPENCODE_NEVER_GENERATED_DISABLED = (
    "never generated — set VARDOGER_OPENCODE_HISTORY=1 to let vardoger read "
    "OpenCode history through the opencode CLI"
)
OPENCODE_DELTAS_DISABLED = (
    "; OpenCode conversation deltas unavailable while VARDOGER_OPENCODE_HISTORY is unset"
)

DEFAULT_NEW_CONVERSATION_THRESHOLD = 5
DEFAULT_DAYS_THRESHOLD = 7


def _discover_files(platform: str) -> list[tuple]:
    """Return (abs_path, rel_path) pairs for a platform's history files."""
    from vardoger.history.claude_code import discover_claude_code_files
    from vardoger.history.cline import discover_cline_files
    from vardoger.history.codex import discover_codex_files
    from vardoger.history.copilot import discover_copilot_files
    from vardoger.history.cursor import discover_cursor_files
    from vardoger.history.devin import discover_devin_files
    from vardoger.history.openclaw import discover_openclaw_files
    from vardoger.history.pi import discover_pi_files
    from vardoger.history.vscode import discover_vscode_files
    from vardoger.history.windsurf import discover_windsurf_files

    dispatch: dict[str, Callable[[], list[tuple]]] = {
        "cursor": discover_cursor_files,
        "claude-code": discover_claude_code_files,
        "codex": discover_codex_files,
        "openclaw": discover_openclaw_files,
        "copilot": discover_copilot_files,
        "windsurf": discover_windsurf_files,
        "cline": discover_cline_files,
        "devin": discover_devin_files,
        "pi": discover_pi_files,
        "vscode": discover_vscode_files,
    }
    discover = dispatch.get(platform)
    return discover() if discover is not None else []


def _discover_sources(platform: str) -> list[HistorySource]:
    """Return keyed sources for platforms whose history is served by a CLI/API."""
    discover = _keyed_source_discovery().get(platform)
    return discover() if discover is not None else []


def _keyed_source_discovery() -> dict[str, Callable[[], list[HistorySource]]]:
    """Map keyed-checkpoint platforms to their source discovery callables."""
    from vardoger.history.opencode import discover_opencode_sources

    return {"opencode": discover_opencode_sources}


def _count_new_and_changed(
    store: CheckpointStore,
    platform_key: str,
    files: list[tuple],
    sources: list[HistorySource] | None = None,
) -> tuple[int, int]:
    """Return (new_count, changed_count) across discovered files and keyed sources."""
    changes = [
        (rel_path, store.is_changed(platform_key, rel_path, abs_path))
        for abs_path, rel_path in files
    ]
    changes.extend(
        (source.key, store.is_changed_key(platform_key, source.key, source.fingerprint))
        for source in sources or []
    )
    new_count = 0
    changed_count = 0
    for key, is_changed in changes:
        if not is_changed:
            continue
        if store.get_checkpoint(platform_key, key) is not None:
            changed_count += 1
        else:
            new_count += 1
    return new_count, changed_count


def _describe(is_stale: bool, total_new: int, days_since: int, new_threshold: int) -> str:
    """Format the human-readable ``reason`` field for a staleness report."""
    if not is_stale:
        parts = [f"last updated {days_since} day{'s' if days_since != 1 else ''} ago"]
        if total_new > 0:
            parts.append(f"{total_new} new conversation{'s' if total_new != 1 else ''}")
        return "fresh (" + ", ".join(parts) + ")"
    if total_new >= new_threshold:
        return (
            f"stale ({total_new} new/changed conversation"
            f"{'s' if total_new != 1 else ''}"
            f", last updated {days_since} day{'s' if days_since != 1 else ''} ago)"
        )
    return f"stale (last updated {days_since} days ago)"


def check_staleness(
    platform: str,
    checkpoint: CheckpointStore | None = None,
    new_threshold: int = DEFAULT_NEW_CONVERSATION_THRESHOLD,
    days_threshold: int = DEFAULT_DAYS_THRESHOLD,
) -> StalenessReport:
    """Check whether a platform's personalization needs refreshing.

    A personalization is stale when:
    - It was never generated, OR
    - At least ``new_threshold`` conversation files are new/changed, OR
    - At least ``days_threshold`` days have passed since the last generation.
    """
    report = _check_staleness(platform, checkpoint, new_threshold, days_threshold)
    if platform == "windsurf":
        return report.model_copy(update={"reason": f"{report.reason}; {WINDSURF_LEGACY_LABEL}"})
    return report


def _check_staleness(
    platform: str,
    checkpoint: CheckpointStore | None,
    new_threshold: int,
    days_threshold: int,
) -> StalenessReport:
    """Compute the staleness report without platform-specific labels."""
    store = checkpoint or CheckpointStore()
    platform_key = PLATFORM_KEY.get(platform, platform)
    generation = store.get_generation(platform_key)
    gateway_full_read = False

    # OpenClaw 2.0 replaced the legacy JSONL transcript layout with a
    # canonical SQLite store. Detect that incompatibility even before a first
    # generation so ``vardoger status`` does not misleadingly suggest that a
    # normal refresh can proceed.
    discovered_files: list[tuple] | None = None
    if platform == "openclaw":
        from vardoger.config import OpenClawConfig
        from vardoger.history.openclaw import UnsupportedOpenClawHistoryError

        gateway_full_read = OpenClawConfig.from_env().gateway_enabled
        if gateway_full_read:
            discovered_files = []
        else:
            try:
                discovered_files = _discover_files(platform)
            except UnsupportedOpenClawHistoryError as exc:
                return _unsupported_report(platform, _days_since(generation), exc)

    # OpenCode history is reachable only through its CLI after an explicit
    # opt-in; without it, status must not spawn the CLI at all.
    opencode_disabled = platform == "opencode" and not _opencode_history_enabled()

    if generation is None:
        reason = "never generated — run vardoger to personalize"
        if gateway_full_read:
            reason = "never generated — run vardoger with --full to personalize through Gateway"
        elif opencode_disabled:
            reason = OPENCODE_NEVER_GENERATED_DISABLED
        return StalenessReport(
            platform=platform,
            is_stale=True,
            days_since_generation=None,
            new_conversations=0,
            changed_conversations=0,
            reason=reason,
        )

    days_since = _days_since(generation) or 0

    from vardoger.history.opencode import UnsupportedOpenCodeHistoryError

    try:
        new_count, changed_count = _count_platform_changes(
            store, platform, discovered_files, skip_keyed_discovery=opencode_disabled
        )
    except UnsupportedOpenCodeHistoryError as exc:
        return _unsupported_report(platform, days_since, exc)
    total_new = new_count + changed_count
    is_stale = total_new >= new_threshold or days_since >= days_threshold

    reason = _describe(is_stale, total_new, days_since, new_threshold)
    if gateway_full_read:
        reason += "; Gateway conversation deltas unavailable — use --full to refresh"
    if opencode_disabled:
        reason += OPENCODE_DELTAS_DISABLED

    return StalenessReport(
        platform=platform,
        is_stale=is_stale,
        days_since_generation=days_since,
        new_conversations=new_count,
        changed_conversations=changed_count,
        reason=reason,
    )


def _count_platform_changes(
    store: CheckpointStore,
    platform: str,
    discovered_files: list[tuple] | None,
    *,
    skip_keyed_discovery: bool,
) -> tuple[int, int]:
    """Count new/changed history using keyed sources or files, as the platform needs."""
    platform_key = PLATFORM_KEY.get(platform, platform)
    if platform in _keyed_source_discovery():
        sources = [] if skip_keyed_discovery else _discover_sources(platform)
        return _count_new_and_changed(store, platform_key, [], sources)
    files = discovered_files if discovered_files is not None else _discover_files(platform)
    return _count_new_and_changed(store, platform_key, files)


def _days_since(generation: GenerationRecord | None) -> int | None:
    """Return whole days since ``generation`` was written, or None if absent."""
    if generation is None:
        return None
    generated_at = datetime.fromisoformat(generation.generated_at)
    return (datetime.now(UTC) - generated_at).days


def _unsupported_report(
    platform: str, days_since_generation: int | None, exc: Exception
) -> StalenessReport:
    """Report a history backend that cannot be read as stale with its reason."""
    return StalenessReport(
        platform=platform,
        is_stale=True,
        days_since_generation=days_since_generation,
        new_conversations=0,
        changed_conversations=0,
        reason=f"unsupported history backend: {exc}",
    )


def _opencode_history_enabled() -> bool:
    from vardoger.config import OpenCodeConfig

    return OpenCodeConfig.from_env().history_enabled
