# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for the Codex history adapter."""

import json
import tempfile
from pathlib import Path

import pytest

from vardoger.history.codex import discover_codex_files, read_codex_history
from vardoger.history.models import Conversation, Message


def _write_rollout(base: Path, subpath: str, lines: list[dict]) -> None:
    rollout_path = base / subpath
    rollout_path.parent.mkdir(parents=True, exist_ok=True)
    with open(rollout_path, "w") as f:
        for entry in lines:
            f.write(json.dumps(entry) + "\n")


def test_reads_basic_rollout():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_rollout(
            base,
            "2026/04/15/rollout-test-abc.jsonl",
            [
                {"id": "abc", "timestamp": "2026-04-15T10:00:00Z"},
                {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "Hello"}],
                },
                {
                    "type": "message",
                    "role": "assistant",
                    "content": [{"type": "output_text", "text": "Hi"}],
                },
            ],
        )

        convos = read_codex_history(codex_dir=base)
        assert len(convos) == 1
        assert convos[0].platform == "codex"
        assert convos[0].session_id == "abc"
        assert convos[0].message_count == 2


def test_reads_current_payload_wrapped_rollout(tmp_path: Path) -> None:
    _write_rollout(
        tmp_path,
        "2026/07/09/rollout-current.jsonl",
        [
            {
                "timestamp": "2026-07-09T10:00:00Z",
                "type": "session_meta",
                "payload": {
                    "id": "current-abc",
                    "timestamp": "2026-07-09T10:00:00Z",
                    "cwd": "/tmp/project",
                },
            },
            {
                "timestamp": "2026-07-09T10:00:01Z",
                "type": "event_msg",
                "payload": {"type": "user_message", "message": "Hello"},
            },
            {
                "timestamp": "2026-07-09T10:00:01Z",
                "type": "response_item",
                "payload": {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "Hello"}],
                },
            },
            {
                "timestamp": "2026-07-09T10:00:02Z",
                "type": "response_item",
                "payload": {
                    "type": "message",
                    "role": "assistant",
                    "content": [{"type": "output_text", "text": "Hi"}],
                },
            },
            {
                "timestamp": "2026-07-09T10:00:03Z",
                "type": "response_item",
                "payload": {"type": "function_call", "name": "ignored"},
            },
        ],
    )

    assert read_codex_history(codex_dir=tmp_path) == [
        Conversation(
            messages=[
                Message(role="user", content="Hello"),
                Message(role="assistant", content="Hi"),
            ],
            platform="codex",
            project="/tmp/project",
            session_id="current-abc",
            source_path="2026/07/09/rollout-current.jsonl",
        )
    ]


def test_source_path_set():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_rollout(
            base,
            "2026/04/15/rollout-test-abc.jsonl",
            [
                {"id": "abc", "timestamp": "2026-04-15T10:00:00Z"},
                {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "Hello"}],
                },
            ],
        )

        convos = read_codex_history(codex_dir=base)
        assert len(convos) == 1
        assert convos[0].source_path == "2026/04/15/rollout-test-abc.jsonl"


def test_discover_files():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_rollout(
            base,
            "2026/04/15/rollout-a.jsonl",
            [
                {"id": "a", "timestamp": "2026-04-15T10:00:00Z"},
                {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "Hi"}],
                },
            ],
        )
        _write_rollout(
            base,
            "rollout-flat.jsonl",
            [
                {"id": "b", "timestamp": "2025-07-17T16:00:00Z"},
                {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "Hi"}],
                },
            ],
        )

        files = discover_codex_files(codex_dir=base)
        assert len(files) == 2
        rel_paths = [f[1] for f in files]
        assert "2026/04/15/rollout-a.jsonl" in rel_paths
        assert "rollout-flat.jsonl" in rel_paths


def test_file_filter_skips():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_rollout(
            base,
            "rollout-test.jsonl",
            [
                {"id": "x", "timestamp": "2026-04-15T10:00:00Z"},
                {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "Hi"}],
                },
            ],
        )

        convos = read_codex_history(
            codex_dir=base,
            file_filter=lambda _abs, _rel: False,
        )
        assert len(convos) == 0


def test_reads_flat_rollout():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_rollout(
            base,
            "rollout-flat-test.jsonl",
            [
                {"id": "flat-1", "timestamp": "2025-07-17T16:00:00Z"},
                {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "Test"}],
                },
            ],
        )

        convos = read_codex_history(codex_dir=base)
        assert len(convos) == 1


def test_missing_directory():
    convos = read_codex_history(codex_dir=Path("/nonexistent"))
    assert convos == []


def _user_item(text: str) -> dict:
    return {
        "type": "response_item",
        "payload": {
            "type": "message",
            "role": "user",
            "content": [{"type": "input_text", "text": text}],
        },
    }


def _assistant_item(text: str) -> dict:
    return {
        "type": "response_item",
        "payload": {
            "type": "message",
            "role": "assistant",
            "content": [{"type": "output_text", "text": text}],
        },
    }


def test_skips_host_injected_user_turns(tmp_path: Path) -> None:
    _write_rollout(
        tmp_path,
        "2026/12/20/rollout-x.jsonl",
        [
            {"type": "session_meta", "payload": {"id": "s-1", "cwd": "/work/app"}},
            _user_item("# AGENTS.md instructions for /work/app\n\n<INSTRUCTIONS>..."),
            _user_item("<environment_context>\n  <cwd>/work/app</cwd>\n</environment_context>"),
            _user_item("<external_codex_apps_open_page>page</external_codex_apps_open_page>"),
            _user_item("<turn_aborted>interrupted</turn_aborted>"),
            _user_item("<skill>\n<name>pdf</name>\n</skill>"),
            _user_item("note\n<!-- vardoger:start -->\nold rules\n<!-- vardoger:end -->"),
            _user_item("Fix the failing test"),
            _assistant_item("Fixed"),
        ],
    )

    assert read_codex_history(codex_dir=tmp_path) == [
        Conversation(
            messages=[
                Message(role="user", content="Fix the failing test"),
                Message(role="assistant", content="Fixed"),
            ],
            platform="codex",
            project="/work/app",
            session_id="s-1",
            source_path="2026/12/20/rollout-x.jsonl",
        )
    ]


def test_reads_archived_sessions_with_absolute_keys(tmp_path: Path) -> None:
    sessions = tmp_path / "sessions"
    archived = tmp_path / "archived_sessions"
    _write_rollout(sessions, "2026/12/20/rollout-a.jsonl", [_user_item("active")])
    _write_rollout(archived, "rollout-b.jsonl", [_user_item("archived")])

    assert discover_codex_files(sessions, archived) == [
        (sessions / "2026/12/20/rollout-a.jsonl", "2026/12/20/rollout-a.jsonl"),
        (archived / "rollout-b.jsonl", str(archived / "rollout-b.jsonl")),
    ]
    # The checkpoint store rebuilds paths as ``base / key``; absolute keys must survive it.
    assert sessions / str(archived / "rollout-b.jsonl") == archived / "rollout-b.jsonl"


def test_defaults_follow_codex_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    codex_home = tmp_path / "codex-home"
    _write_rollout(codex_home / "sessions", "rollout-a.jsonl", [_user_item("hi")])
    _write_rollout(codex_home / "archived_sessions", "rollout-b.jsonl", [_user_item("old")])
    monkeypatch.setenv("CODEX_HOME", str(codex_home))

    assert discover_codex_files() == [
        (codex_home / "sessions" / "rollout-a.jsonl", "rollout-a.jsonl"),
        (
            codex_home / "archived_sessions" / "rollout-b.jsonl",
            str(codex_home / "archived_sessions" / "rollout-b.jsonl"),
        ),
    ]
