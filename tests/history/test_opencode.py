# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for the OpenCode V2 history reader (official CLI only)."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from vardoger.checkpoint import CheckpointStore
from vardoger.cli import _make_source_filter, _save_checkpoint
from vardoger.config import OpenCodeConfig
from vardoger.history.models import Conversation, HistorySource, Message
from vardoger.history.opencode import (
    HISTORY_DISABLED,
    REPEATED_CURSOR,
    UnsupportedOpenCodeHistoryError,
    discover_opencode_sources,
    read_opencode_history,
)

ENABLED = OpenCodeConfig(
    history_enabled=True, binary="opencode", server=None, config_dir=Path("/unused")
)
DISABLED = OpenCodeConfig(
    history_enabled=False, binary="opencode", server=None, config_dir=Path("/unused")
)
T0 = 1_766_000_000_000


def _session(session_id: str, updated: int = T0, **extra: Any) -> dict[str, Any]:
    return {
        "id": session_id,
        "projectID": "p1",
        "cost": 0,
        "tokens": {"input": 0, "output": 0},
        "time": {"created": T0, "updated": updated},
        "location": {"directory": f"/work/{session_id}"},
        **extra,
    }


def _page(sessions: list[dict[str, Any]], next_cursor: str | None = None) -> str:
    return json.dumps({"data": sessions, "cursor": {"next": next_cursor, "previous": None}})


def _export(session_id: str, messages: list[dict[str, Any]]) -> str:
    return json.dumps({"info": _session(session_id), "messages": messages})


def _user(text: str, created: int = T0) -> dict[str, Any]:
    return {"id": "m", "type": "user", "time": {"created": created}, "text": text}


def _assistant(*parts: dict[str, Any], created: int = T0 + 1000) -> dict[str, Any]:
    return {
        "id": "a",
        "type": "assistant",
        "agent": "build",
        "model": {"id": "m", "providerID": "p"},
        "time": {"created": created},
        "content": list(parts),
    }


class FakeCli:
    """Answers OpenCode CLI argv lists from canned responses and records calls."""

    def __init__(
        self,
        pages: dict[str | None, str],
        exports: dict[str, str] | None = None,
        version: str = "opencode v2.6.6\n",
    ) -> None:
        self.pages = pages
        self.exports = exports or {}
        self.version = version
        self.calls: list[list[str]] = []

    def __call__(self, args: Sequence[str]) -> str:
        argv = list(args)
        self.calls.append(argv)
        if argv == ["--version"]:
            return self.version
        if argv[:2] == ["api", "session.list"]:
            cursor = next(
                (value[len("cursor=") :] for value in argv if value.startswith("cursor=")), None
            )
            return self.pages[cursor]
        if argv[:2] == ["session", "export"]:
            return self.exports[argv[2]]
        raise AssertionError(argv)


def test_reads_user_text_and_assistant_text_parts_only() -> None:
    cli = FakeCli(
        pages={None: _page([_session("s1")])},
        exports={
            "s1": _export(
                "s1",
                [
                    {"id": "x", "type": "system", "time": {"created": T0}, "text": "sys"},
                    {"id": "y", "type": "synthetic", "time": {"created": T0}, "text": "syn"},
                    {"id": "z", "type": "idle", "time": {"created": T0}},
                    _user("Please refactor this"),
                    _assistant(
                        {"type": "reasoning", "text": "thinking"},
                        {"type": "tool", "id": "t", "name": "bash", "state": {"x": 1}},
                        {"type": "text", "text": "Done."},
                        {"type": "text", "text": "  "},
                    ),
                    _assistant({"type": "tool", "id": "t2", "name": "read"}),
                    _user("   "),
                ],
            )
        },
    )

    conversations = read_opencode_history(call=cli, config=ENABLED)

    assert conversations == [
        Conversation(
            messages=[
                Message(
                    role="user",
                    content="Please refactor this",
                    timestamp=datetime.fromtimestamp(T0 / 1000, tz=UTC),
                ),
                Message(
                    role="assistant",
                    content="Done.",
                    timestamp=datetime.fromtimestamp((T0 + 1000) / 1000, tz=UTC),
                ),
            ],
            platform="opencode",
            project="/work/s1",
            session_id="s1",
            source_path="opencode/session/s1",
            source_fingerprint=f"s1:{T0}",
        )
    ]


def test_paginates_with_server_filters_then_cursor_only() -> None:
    cli = FakeCli(
        pages={
            None: _page([_session("s1")], next_cursor="c1"),
            "c1": _page([_session("s2")], next_cursor="c2"),
            "c2": _page([], next_cursor=None),
        }
    )

    sources = discover_opencode_sources(call=cli, config=ENABLED)

    assert ([source.key for source in sources], cli.calls) == (
        ["opencode/session/s1", "opencode/session/s2"],
        [
            ["--version"],
            [
                "api",
                "session.list",
                "--param",
                "limit=200",
                "--param",
                "parentID=null",
                "--param",
                "archived=false",
                "--param",
                "order=desc",
            ],
            ["api", "session.list", "--param", "limit=200", "--param", "cursor=c1"],
            ["api", "session.list", "--param", "limit=200", "--param", "cursor=c2"],
        ],
    )


def test_children_archived_and_duplicate_sessions_are_filtered_locally() -> None:
    cli = FakeCli(
        pages={
            None: _page(
                [
                    _session("root"),
                    _session("child", parentID="root"),
                    _session("old", time={"created": T0, "updated": T0, "archived": T0}),
                    _session("root"),
                ]
            )
        }
    )

    sources = discover_opencode_sources(call=cli, config=ENABLED)

    assert sources == [
        HistorySource(
            key="opencode/session/root",
            fingerprint=f"root:{T0}",
            modified_at=datetime.fromtimestamp(T0 / 1000, tz=UTC),
        )
    ]


def test_repeated_cursor_is_rejected() -> None:
    cli = FakeCli(
        pages={
            None: _page([_session("s1")], next_cursor="c1"),
            "c1": _page([_session("s2")], next_cursor="c1"),
        }
    )

    with pytest.raises(UnsupportedOpenCodeHistoryError, match="repeated a pagination cursor"):
        discover_opencode_sources(call=cli, config=ENABLED)
    assert "session.list" in REPEATED_CURSOR


def test_source_filter_limits_exports_to_changed_sessions(tmp_path: Path) -> None:
    store = CheckpointStore(state_dir=tmp_path)
    store.record_key("opencode", "opencode/session/s1", f"s1:{T0}")
    stats = {"skipped_mtime": 0, "skipped_hash": 0, "accepted": 0}
    cli = FakeCli(
        pages={None: _page([_session("s1"), _session("s2", updated=T0 + 5)])},
        exports={"s2": _export("s2", [_user("new work")])},
    )

    conversations = read_opencode_history(
        source_filter=_make_source_filter(store, "opencode", None, stats),
        call=cli,
        config=ENABLED,
    )

    assert (
        [conversation.session_id for conversation in conversations],
        [call for call in cli.calls if call[0] == "session"],
        stats,
    ) == (
        ["s2"],
        [["session", "export", "s2"]],
        {"skipped_mtime": 0, "skipped_hash": 1, "accepted": 1},
    )


def test_updated_session_is_exported_again_after_checkpoint(tmp_path: Path) -> None:
    store = CheckpointStore(state_dir=tmp_path)
    first = FakeCli(
        pages={None: _page([_session("s1")])}, exports={"s1": _export("s1", [_user("a")])}
    )
    _save_checkpoint(store, read_opencode_history(call=first, config=ENABLED), "opencode")
    stats = {"skipped_mtime": 0, "skipped_hash": 0, "accepted": 0}
    source_filter = _make_source_filter(store, "opencode", None, stats)
    unchanged = FakeCli(pages={None: _page([_session("s1")])})
    updated = FakeCli(
        pages={None: _page([_session("s1", updated=T0 + 60_000)])},
        exports={"s1": _export("s1", [_user("a"), _user("b")])},
    )

    counts = (
        len(read_opencode_history(source_filter=source_filter, call=unchanged, config=ENABLED)),
        len(read_opencode_history(source_filter=source_filter, call=updated, config=ENABLED)),
    )

    assert counts == (0, 1)


def test_injected_vardoger_output_in_user_turn_is_skipped() -> None:
    cli = FakeCli(
        pages={None: _page([_session("s1")])},
        exports={
            "s1": _export(
                "s1", [_user("<!-- vardoger:opencode:start -->\nrules\n"), _user("real")]
            )
        },
    )

    conversations = read_opencode_history(call=cli, config=ENABLED)

    assert [m.content for m in conversations[0].messages] == ["real"]


def test_sessions_without_dialogue_are_omitted() -> None:
    cli = FakeCli(
        pages={None: _page([_session("s1")])},
        exports={"s1": _export("s1", [{"id": "x", "type": "system", "text": "only"}])},
    )

    assert read_opencode_history(call=cli, config=ENABLED) == []


def test_disabled_flag_raises_without_running_the_cli() -> None:
    cli = FakeCli(pages={})

    with pytest.raises(UnsupportedOpenCodeHistoryError) as exc:
        read_opencode_history(call=cli, config=DISABLED)

    assert (str(exc.value), cli.calls) == (HISTORY_DISABLED, [])
    assert "VARDOGER_OPENCODE_HISTORY=1" in HISTORY_DISABLED


def test_disabled_flag_is_read_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("VARDOGER_OPENCODE_HISTORY", raising=False)

    with pytest.raises(UnsupportedOpenCodeHistoryError, match="disabled"):
        read_opencode_history(call=FakeCli(pages={}))


@pytest.mark.parametrize("version", ["opencode v1.14.2", "1.0.0"])
def test_v1_cli_is_rejected(version: str) -> None:
    cli = FakeCli(pages={}, version=version)

    with pytest.raises(UnsupportedOpenCodeHistoryError, match="reads only OpenCode V2"):
        read_opencode_history(call=cli, config=ENABLED)
    assert cli.calls == [["--version"]]


def test_unparseable_version_is_rejected() -> None:
    with pytest.raises(UnsupportedOpenCodeHistoryError, match="Could not determine"):
        read_opencode_history(call=FakeCli(pages={}, version="opencode"), config=ENABLED)


def test_invalid_session_list_json_is_actionable() -> None:
    cli = FakeCli(pages={None: "not json"})

    with pytest.raises(UnsupportedOpenCodeHistoryError, match=r"session\.list returned"):
        read_opencode_history(call=cli, config=ENABLED)


def test_invalid_export_json_is_actionable() -> None:
    cli = FakeCli(pages={None: _page([_session("s1")])}, exports={"s1": '{"messages": []}'})

    with pytest.raises(UnsupportedOpenCodeHistoryError, match="session export returned"):
        read_opencode_history(call=cli, config=ENABLED)


def test_cli_missing_is_actionable(monkeypatch: pytest.MonkeyPatch) -> None:
    def _missing(*_args: object, **_kwargs: object) -> None:
        raise FileNotFoundError

    monkeypatch.setattr("vardoger.history.opencode.subprocess.run", _missing)

    with pytest.raises(UnsupportedOpenCodeHistoryError, match="VARDOGER_OPENCODE_BIN"):
        read_opencode_history(config=ENABLED)


def test_cli_timeout_is_actionable(monkeypatch: pytest.MonkeyPatch) -> None:
    def _timeout(command: list[str], **_kwargs: object) -> None:
        raise subprocess.TimeoutExpired(command, 1)

    monkeypatch.setattr("vardoger.history.opencode.subprocess.run", _timeout)

    with pytest.raises(UnsupportedOpenCodeHistoryError, match="did not answer"):
        read_opencode_history(config=ENABLED)


def test_cli_not_executable_is_actionable(monkeypatch: pytest.MonkeyPatch) -> None:
    def _denied(*_args: object, **_kwargs: object) -> None:
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr("vardoger.history.opencode.subprocess.run", _denied)

    with pytest.raises(UnsupportedOpenCodeHistoryError, match="Permission denied"):
        read_opencode_history(config=ENABLED)


def test_nonzero_exit_names_the_operation(monkeypatch: pytest.MonkeyPatch) -> None:
    responses = iter(
        [
            subprocess.CompletedProcess(["opencode"], 0, stdout="opencode v2.6.6", stderr=""),
            subprocess.CompletedProcess(["opencode"], 1, stdout="", stderr="secret detail"),
        ]
    )
    monkeypatch.setattr(
        "vardoger.history.opencode.subprocess.run", lambda *_a, **_k: next(responses)
    )

    with pytest.raises(UnsupportedOpenCodeHistoryError) as exc:
        read_opencode_history(config=ENABLED)

    assert (
        "'api session.list' failed with exit code 1" in str(exc.value),
        "secret detail" in str(exc.value),
    ) == (True, False)


def test_real_cli_argv_uses_binary_server_and_never_standalone(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    commands: list[list[str]] = []
    outputs = iter(["opencode v2.6.6", _page([])])

    def _run(command: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        commands.append(command)
        assert kwargs.get("shell") is None
        return subprocess.CompletedProcess(command, 0, stdout=next(outputs), stderr="")

    monkeypatch.setattr("vardoger.history.opencode.subprocess.run", _run)
    config = OpenCodeConfig(
        history_enabled=True,
        binary="/opt/opencode-cli",
        server="http://127.0.0.1:4096",
        config_dir=Path("/unused"),
    )

    discover_opencode_sources(config=config)

    assert commands == [
        ["/opt/opencode-cli", "--version"],
        [
            "/opt/opencode-cli",
            "api",
            "session.list",
            "--param",
            "limit=200",
            "--param",
            "parentID=null",
            "--param",
            "archived=false",
            "--param",
            "order=desc",
            "--server",
            "http://127.0.0.1:4096",
        ],
    ]
    assert not any("--standalone" in command for command in commands)
