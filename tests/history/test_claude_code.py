# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for the Claude Code history adapter."""

import json
import tempfile
from pathlib import Path

import pytest

from vardoger.history.claude_code import discover_claude_code_files, read_claude_code_history
from vardoger.history.models import Conversation, Message


def _write_session(base: Path, project_name: str, session_id: str, lines: list[dict]) -> None:
    project_dir = base / project_name
    project_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = project_dir / f"{session_id}.jsonl"
    with open(jsonl_path, "w") as f:
        for entry in lines:
            f.write(json.dumps(entry) + "\n")


def test_reads_basic_session():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_session(
            base,
            "-Users-test-proj",
            "abc-123",
            [
                {
                    "type": "user",
                    "message": {"role": "user", "content": [{"type": "text", "text": "Help me"}]},
                    "sessionId": "abc-123",
                },
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "text", "text": "Sure"}],
                    },
                    "sessionId": "abc-123",
                },
            ],
        )

        convos = read_claude_code_history(claude_dir=base)
        assert len(convos) == 1
        assert convos[0].platform == "claude_code"
        assert convos[0].message_count == 2


def test_source_path_set():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_session(
            base,
            "-Users-test-proj",
            "abc-123",
            [
                {
                    "type": "user",
                    "message": {"role": "user", "content": "Hello"},
                    "sessionId": "abc-123",
                },
            ],
        )

        convos = read_claude_code_history(claude_dir=base)
        assert len(convos) == 1
        assert convos[0].source_path == "-Users-test-proj/abc-123.jsonl"


def test_discover_files():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_session(
            base,
            "-proj-a",
            "s1",
            [
                {"type": "user", "message": {"role": "user", "content": "hi"}, "sessionId": "s1"},
            ],
        )
        _write_session(
            base,
            "-proj-b",
            "s2",
            [
                {"type": "user", "message": {"role": "user", "content": "hi"}, "sessionId": "s2"},
            ],
        )

        files = discover_claude_code_files(claude_dir=base)
        assert len(files) == 2
        rel_paths = [f[1] for f in files]
        assert "-proj-a/s1.jsonl" in rel_paths
        assert "-proj-b/s2.jsonl" in rel_paths


def test_file_filter_skips():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_session(
            base,
            "-proj",
            "sess-1",
            [
                {
                    "type": "user",
                    "message": {"role": "user", "content": "Hello"},
                    "sessionId": "sess-1",
                },
            ],
        )

        convos = read_claude_code_history(
            claude_dir=base,
            file_filter=lambda _abs, _rel: False,
        )
        assert len(convos) == 0


def test_filters_non_message_types():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_session(
            base,
            "-proj",
            "sess-1",
            [
                {"type": "file-history-snapshot", "messageId": "x", "snapshot": {}},
                {
                    "type": "user",
                    "message": {"role": "user", "content": "Hello"},
                    "sessionId": "sess-1",
                },
                {"type": "permission-mode", "mode": "auto"},
            ],
        )

        convos = read_claude_code_history(claude_dir=base)
        assert len(convos) == 1
        assert convos[0].message_count == 1


def test_missing_directory():
    convos = read_claude_code_history(claude_dir=Path("/nonexistent"))
    assert convos == []


def _realistic_assistant_line(text: str) -> dict:
    """An assistant line shaped like current Claude Code output."""
    return {
        "type": "assistant",
        "uuid": "a-1",
        "sessionId": "abc-123",
        "message": {
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": "claude-opus-5-5",
            "content": [
                {"type": "thinking", "thinking": "private reasoning", "signature": "sig"},
                {"type": "text", "text": text},
                {"type": "tool_use", "id": "tu_1", "name": "Bash", "input": {"cmd": "ls"}},
            ],
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "container": None,
            "usage": {"input_tokens": 10, "output_tokens": 5, "server_tool_use": {"web": 0}},
        },
    }


def _user_line(text: str, **extra: object) -> dict:
    return {
        "type": "user",
        "sessionId": "abc-123",
        "message": {"role": "user", "content": text},
        **extra,
    }


def test_reads_realistic_assistant_lines(tmp_path: Path) -> None:
    _write_session(
        tmp_path,
        "-Users-test-proj",
        "abc-123",
        [_user_line("Please refactor this"), _realistic_assistant_line("Done refactoring")],
    )

    assert read_claude_code_history(claude_dir=tmp_path) == [
        Conversation(
            messages=[
                Message(role="user", content="Please refactor this"),
                Message(role="assistant", content="Done refactoring"),
            ],
            platform="claude_code",
            project="-Users-test-proj",
            session_id="abc-123",
            source_path="-Users-test-proj/abc-123.jsonl",
        )
    ]


def test_skips_host_injected_user_turns(tmp_path: Path) -> None:
    _write_session(
        tmp_path,
        "-Users-test-proj",
        "abc-123",
        [
            _user_line("<system-reminder>Remember the plan</system-reminder>"),
            _user_line("<task-notification>Task finished</task-notification>"),
            _user_line("Base directory for this skill: /tmp/skill"),
            _user_line("This session is being continued from a previous conversation."),
            _user_line("[Request interrupted by user]"),
            _user_line("meta line", isMeta=True),
            _user_line("summary", isCompactSummary=True),
            _user_line("# Rules\n<!-- vardoger:start -->\nold\n<!-- vardoger:end -->"),
            _user_line("Real question"),
            _realistic_assistant_line("Real answer"),
        ],
    )

    [conversation] = read_claude_code_history(claude_dir=tmp_path)

    assert conversation.messages == [
        Message(role="user", content="Real question"),
        Message(role="assistant", content="Real answer"),
    ]


def test_defaults_to_claude_config_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config_dir = tmp_path / "claude-config"
    _write_session(config_dir / "projects", "proj", "s-1", [_user_line("Hi")])
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(config_dir))

    assert discover_claude_code_files() == [
        (config_dir / "projects" / "proj" / "s-1.jsonl", "proj/s-1.jsonl")
    ]
