# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for staleness detection."""

import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from vardoger.checkpoint import CheckpointStore
from vardoger.models import GenerationRecord, StalenessReport
from vardoger.staleness import _describe, check_staleness


def _write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def test_never_generated_is_stale():
    with tempfile.TemporaryDirectory() as tmp:
        state_dir = Path(tmp) / "state"
        store = CheckpointStore(state_dir=state_dir)

        with patch("vardoger.staleness._discover_files", return_value=[]):
            report = check_staleness("cursor", checkpoint=store)

        assert report.is_stale
        assert report.days_since_generation is None
        assert "never generated" in report.reason


def test_fresh_when_recently_generated_no_new_files():
    with tempfile.TemporaryDirectory() as tmp:
        state_dir = Path(tmp) / "state"
        store = CheckpointStore(state_dir=state_dir)
        store.record_generation("cursor", conversations_analyzed=5, output_path="/out")
        store.save()

        store2 = CheckpointStore(state_dir=state_dir)
        with patch("vardoger.staleness._discover_files", return_value=[]):
            report = check_staleness("cursor", checkpoint=store2)

        assert not report.is_stale
        assert report.days_since_generation == 0
        assert "fresh" in report.reason


def test_stale_when_many_new_conversations():
    with tempfile.TemporaryDirectory() as tmp:
        state_dir = Path(tmp) / "state"
        data_dir = Path(tmp) / "data"

        store = CheckpointStore(state_dir=state_dir)
        store.record_generation("cursor", conversations_analyzed=5, output_path="/out")
        store.save()

        files = []
        for i in range(6):
            f = data_dir / f"conv{i}.jsonl"
            _write_file(f, f"content {i}")
            files.append((f, f"conv{i}.jsonl"))

        store2 = CheckpointStore(state_dir=state_dir)
        with patch("vardoger.staleness._discover_files", return_value=files):
            report = check_staleness("cursor", checkpoint=store2, new_threshold=5)

        assert report.is_stale
        assert report.new_conversations == 6
        assert "stale" in report.reason


def test_stale_when_old_generation():
    with tempfile.TemporaryDirectory() as tmp:
        state_dir = Path(tmp) / "state"
        store = CheckpointStore(state_dir=state_dir)

        old_time = (datetime.now(UTC) - timedelta(days=10)).isoformat()
        store._state.generations["cursor"] = [
            GenerationRecord(
                generated_at=old_time,
                conversations_analyzed=5,
                output_path="/out",
            )
        ]
        store.save()

        store2 = CheckpointStore(state_dir=state_dir)
        with patch("vardoger.staleness._discover_files", return_value=[]):
            report = check_staleness("cursor", checkpoint=store2, days_threshold=7)

        assert report.is_stale
        assert report.days_since_generation == 10
        assert "stale" in report.reason


def test_fresh_below_threshold():
    with tempfile.TemporaryDirectory() as tmp:
        state_dir = Path(tmp) / "state"
        data_dir = Path(tmp) / "data"

        store = CheckpointStore(state_dir=state_dir)
        store.record_generation("cursor", conversations_analyzed=5, output_path="/out")
        store.save()

        files = []
        for i in range(3):
            f = data_dir / f"conv{i}.jsonl"
            _write_file(f, f"content {i}")
            files.append((f, f"conv{i}.jsonl"))

        store2 = CheckpointStore(state_dir=state_dir)
        with patch("vardoger.staleness._discover_files", return_value=files):
            report = check_staleness("cursor", checkpoint=store2, new_threshold=5)

        assert not report.is_stale
        assert report.new_conversations == 3
        assert "fresh" in report.reason


def test_changed_vs_new_conversations():
    """Changed files (already checkpointed) are counted separately from new files."""
    with tempfile.TemporaryDirectory() as tmp:
        state_dir = Path(tmp) / "state"
        data_dir = Path(tmp) / "data"

        store = CheckpointStore(state_dir=state_dir)

        existing = data_dir / "old.jsonl"
        _write_file(existing, "original content")
        store.record("cursor", "old.jsonl", existing)
        store.record_generation("cursor", conversations_analyzed=1, output_path="/out")
        store.save()

        existing.write_text("modified content")
        new_file = data_dir / "new.jsonl"
        _write_file(new_file, "brand new")

        files = [(existing, "old.jsonl"), (new_file, "new.jsonl")]

        store2 = CheckpointStore(state_dir=state_dir)
        with patch("vardoger.staleness._discover_files", return_value=files):
            report = check_staleness("cursor", checkpoint=store2, new_threshold=5)

        assert report.changed_conversations == 1
        assert report.new_conversations == 1


def test_describe_fresh_mentions_days_and_new_count():
    reason = _describe(is_stale=False, total_new=3, days_since=2, new_threshold=5)
    assert "fresh" in reason
    assert "2 days ago" in reason
    assert "3 new conversations" in reason


def test_describe_fresh_without_new_conversations_omits_count():
    reason = _describe(is_stale=False, total_new=0, days_since=1, new_threshold=5)
    assert reason == "fresh (last updated 1 day ago)"


def test_describe_stale_new_threshold_branch():
    reason = _describe(is_stale=True, total_new=6, days_since=3, new_threshold=5)
    assert reason.startswith("stale (6 new/changed conversations")
    assert "3 days ago" in reason


def test_describe_stale_days_threshold_branch():
    reason = _describe(is_stale=True, total_new=0, days_since=10, new_threshold=5)
    assert reason == "stale (last updated 10 days ago)"


def test_check_staleness_covers_every_platform():
    """Every platform listed in ``PLATFORM_KEY`` must return a report."""
    from vardoger.staleness import PLATFORM_KEY

    with tempfile.TemporaryDirectory() as tmp:
        state_dir = Path(tmp) / "state"
        store = CheckpointStore(state_dir=state_dir)

        for platform in PLATFORM_KEY:
            with patch("vardoger.staleness._discover_files", return_value=[]):
                report = check_staleness(platform, checkpoint=store)
            assert report.platform == platform
            assert report.is_stale
            assert "never generated" in report.reason


def test_openclaw_sqlite_backend_is_reported_before_first_generation(tmp_path, monkeypatch):
    from vardoger.history.openclaw import UnsupportedOpenClawHistoryError

    store = CheckpointStore(state_dir=tmp_path / "state")
    message = "OpenClaw 2.0 SQLite history detected; use the supported accessor."

    def _unsupported(_platform: str) -> list[tuple]:
        raise UnsupportedOpenClawHistoryError(message)

    monkeypatch.setattr("vardoger.staleness._discover_files", _unsupported)

    report = check_staleness("openclaw", checkpoint=store)

    assert report == StalenessReport(
        platform="openclaw",
        is_stale=True,
        days_since_generation=None,
        new_conversations=0,
        changed_conversations=0,
        reason=f"unsupported history backend: {message}",
    )


def test_openclaw_gateway_status_uses_full_read_semantics(tmp_path, monkeypatch):
    monkeypatch.setenv("VARDOGER_OPENCLAW_GATEWAY", "1")
    store = CheckpointStore(state_dir=tmp_path / "state")

    with patch("vardoger.staleness._discover_files") as discover:
        first_report = check_staleness("openclaw", checkpoint=store)

    discover.assert_not_called()
    assert first_report.reason == (
        "never generated — run vardoger with --full to personalize through Gateway"
    )

    store.record_generation("openclaw", conversations_analyzed=3, output_path="/out")

    with patch("vardoger.staleness._discover_files") as discover:
        generated_report = check_staleness("openclaw", checkpoint=store)

    discover.assert_not_called()
    assert not generated_report.is_stale
    assert generated_report.new_conversations == 0
    assert generated_report.changed_conversations == 0
    assert generated_report.reason == (
        "fresh (last updated 0 days ago); Gateway conversation deltas unavailable "
        "— use --full to refresh"
    )


def test_discover_files_dispatches_for_new_platforms(monkeypatch):
    """``_discover_files`` must route Copilot/Windsurf/Cline to their adapters."""
    from vardoger.staleness import _discover_files

    called: dict[str, bool] = {}

    def make_discover(name: str):
        def _discover():
            called[name] = True
            return []

        return _discover

    monkeypatch.setattr(
        "vardoger.history.copilot.discover_copilot_files",
        make_discover("copilot"),
    )
    monkeypatch.setattr(
        "vardoger.history.windsurf.discover_windsurf_files",
        make_discover("windsurf"),
    )
    monkeypatch.setattr(
        "vardoger.history.cline.discover_cline_files",
        make_discover("cline"),
    )
    monkeypatch.setattr("vardoger.history.pi.discover_pi_files", make_discover("pi"))

    for platform in ("copilot", "windsurf", "cline", "pi"):
        assert _discover_files(platform) == []
    assert called == {"copilot": True, "windsurf": True, "cline": True, "pi": True}


def test_copilot_staleness_discovers_current_nested_event_log(tmp_path, monkeypatch):
    """Copilot staleness must count the current per-session event log."""
    from vardoger.staleness import _discover_files

    copilot_home = tmp_path / "custom-copilot"
    base = copilot_home / "session-state"
    event_log = base / "session-id" / "events.jsonl"
    _write_file(event_log, '{"type":"user.message","data":{"content":"Hi"}}\n')
    monkeypatch.setenv("COPILOT_HOME", str(copilot_home))

    assert _discover_files("copilot") == [(event_log, "session-id/events.jsonl")]


def test_report_dataclass_fields():
    report = StalenessReport(
        platform="cursor",
        is_stale=True,
        days_since_generation=None,
        new_conversations=0,
        changed_conversations=0,
        reason="never generated",
    )
    assert report.platform == "cursor"
    assert report.is_stale is True
    assert report.days_since_generation is None


def test_windsurf_status_is_labelled_legacy(tmp_path):
    from vardoger.legacy import WINDSURF_LEGACY_LABEL

    store = CheckpointStore(state_dir=tmp_path / "state")
    with patch("vardoger.staleness._discover_files", return_value=[]):
        report = check_staleness("windsurf", checkpoint=store)

    assert report == StalenessReport(
        platform="windsurf",
        is_stale=True,
        days_since_generation=None,
        new_conversations=0,
        changed_conversations=0,
        reason=f"never generated — run vardoger to personalize; {WINDSURF_LEGACY_LABEL}",
    )


def test_keyed_sources_count_new_and_changed(tmp_path, monkeypatch):
    from vardoger.history.models import HistorySource

    store = CheckpointStore(state_dir=tmp_path)
    store.record_key("codex", "keyed/unchanged", "a:1")
    store.record_key("codex", "keyed/changed", "b:1")
    store.record_generation("codex", conversations_analyzed=2, output_path="/out")
    sources = [
        HistorySource(key="keyed/unchanged", fingerprint="a:1"),
        HistorySource(key="keyed/changed", fingerprint="b:2"),
        HistorySource(key="keyed/new", fingerprint="c:1"),
    ]
    monkeypatch.setattr(
        "vardoger.staleness._keyed_source_discovery", lambda: {"codex": lambda: sources}
    )

    report = check_staleness("codex", checkpoint=store)

    assert (report.new_conversations, report.changed_conversations) == (1, 1)


def test_opencode_disabled_never_generated_explains_opt_in(tmp_path, monkeypatch):
    monkeypatch.delenv("VARDOGER_OPENCODE_HISTORY", raising=False)

    def _fail():
        message = "must not run the OpenCode CLI"
        raise AssertionError(message)

    monkeypatch.setattr("vardoger.staleness._keyed_source_discovery", lambda: {"opencode": _fail})

    report = check_staleness("opencode", checkpoint=CheckpointStore(state_dir=tmp_path))

    assert report == StalenessReport(
        platform="opencode",
        is_stale=True,
        days_since_generation=None,
        new_conversations=0,
        changed_conversations=0,
        reason=(
            "never generated — set VARDOGER_OPENCODE_HISTORY=1 to let vardoger read "
            "OpenCode history through the opencode CLI"
        ),
    )


def test_opencode_disabled_after_generation_skips_cli(tmp_path, monkeypatch):
    monkeypatch.delenv("VARDOGER_OPENCODE_HISTORY", raising=False)
    store = CheckpointStore(state_dir=tmp_path)
    store.record_generation("opencode", conversations_analyzed=1, output_path="/out")

    def _fail():
        message = "must not run the OpenCode CLI"
        raise AssertionError(message)

    monkeypatch.setattr("vardoger.staleness._keyed_source_discovery", lambda: {"opencode": _fail})

    report = check_staleness("opencode", checkpoint=store)

    assert report.reason == (
        "fresh (last updated 0 days ago); OpenCode conversation deltas unavailable "
        "while VARDOGER_OPENCODE_HISTORY is unset"
    )


def test_opencode_enabled_counts_keyed_sessions(tmp_path, monkeypatch):
    from vardoger.history.models import HistorySource

    monkeypatch.setenv("VARDOGER_OPENCODE_HISTORY", "1")
    store = CheckpointStore(state_dir=tmp_path)
    store.record_key("opencode", "opencode/session/a", "a:1")
    store.record_generation("opencode", conversations_analyzed=1, output_path="/out")
    sources = [
        HistorySource("opencode/session/a", "a:2"),
        HistorySource("opencode/session/b", "b:1"),
    ]
    monkeypatch.setattr(
        "vardoger.staleness._keyed_source_discovery", lambda: {"opencode": lambda: sources}
    )

    report = check_staleness("opencode", checkpoint=store)

    assert (report.new_conversations, report.changed_conversations) == (1, 1)


def test_opencode_cli_failure_is_reported_as_unsupported_backend(tmp_path, monkeypatch):
    from vardoger.history.opencode import UnsupportedOpenCodeHistoryError

    monkeypatch.setenv("VARDOGER_OPENCODE_HISTORY", "1")
    store = CheckpointStore(state_dir=tmp_path)
    store.record_generation("opencode", conversations_analyzed=1, output_path="/out")

    def _broken():
        message = "OpenCode CLI missing."
        raise UnsupportedOpenCodeHistoryError(message)

    monkeypatch.setattr(
        "vardoger.staleness._keyed_source_discovery", lambda: {"opencode": _broken}
    )

    report = check_staleness("opencode", checkpoint=store)

    assert report == StalenessReport(
        platform="opencode",
        is_stale=True,
        days_since_generation=0,
        new_conversations=0,
        changed_conversations=0,
        reason="unsupported history backend: OpenCode CLI missing.",
    )


def test_keyed_source_discovery_registers_opencode():
    from vardoger.history.opencode import discover_opencode_sources
    from vardoger.staleness import _keyed_source_discovery

    assert _keyed_source_discovery() == {"opencode": discover_opencode_sources}
