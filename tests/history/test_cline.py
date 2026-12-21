# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for the Cline history adapter."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest

from vardoger.config import ClineConfig
from vardoger.history.cline import (
    discover_cline_files,
    read_cline_history,
    resolve_cline_file,
)
from vardoger.history.models import Conversation, Message


@pytest.fixture(autouse=True)
def _isolate_cline_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the developer's real ``~/.cline`` out of adapter tests."""
    monkeypatch.setenv("CLINE_DIR", str(tmp_path / "isolated-cline"))
    monkeypatch.delenv("CLINE_DATA_DIR", raising=False)
    monkeypatch.delenv("CLINE_SESSION_DATA_DIR", raising=False)


def _write_task(base: Path, task_id: str, messages: list[dict]) -> Path:
    task_dir = base / task_id
    task_dir.mkdir(parents=True, exist_ok=True)
    history = task_dir / "api_conversation_history.json"
    history.write_text(json.dumps(messages))
    return history


def test_reads_basic_task():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_task(
            base,
            "1700000000000",
            [
                {"role": "user", "content": "Refactor this module"},
                {"role": "assistant", "content": "Will do"},
            ],
        )

        convos = read_cline_history(cline_dir=base)
        assert len(convos) == 1
        assert convos[0].platform == "cline"
        assert convos[0].session_id == "1700000000000"
        assert convos[0].message_count == 2
        assert convos[0].messages[0].content == "Refactor this module"


def test_reads_content_blocks():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_task(
            base,
            "task-blocks",
            [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Part 1"},
                        {"type": "text", "text": "Part 2"},
                    ],
                },
                {
                    "role": "assistant",
                    "content": [
                        {"type": "text", "text": "OK"},
                        {"type": "tool_use", "id": "t1", "name": "write"},
                    ],
                },
            ],
        )

        convos = read_cline_history(cline_dir=base)
        assert len(convos) == 1
        assert convos[0].messages[0].content == "Part 1\nPart 2"
        assert convos[0].messages[1].content == "OK"


def test_skips_system_role():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_task(
            base,
            "t",
            [
                {"role": "system", "content": "system prompt"},
                {"role": "user", "content": "Hi"},
            ],
        )

        convos = read_cline_history(cline_dir=base)
        assert len(convos) == 1
        assert [m.role for m in convos[0].messages] == ["user"]


def test_source_path_and_session_id():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_task(base, "abc-task", [{"role": "user", "content": "hi"}])
        convos = read_cline_history(cline_dir=base)
        assert convos[0].source_path == "abc-task/api_conversation_history.json"
        assert convos[0].session_id == "abc-task"


def test_discover_files():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_task(base, "one", [{"role": "user", "content": "hi"}])
        _write_task(base, "two", [{"role": "user", "content": "hey"}])
        (base / "not-a-task.txt").write_text("ignore me")

        files = discover_cline_files(cline_dir=base)
        rel_paths = sorted(f[1] for f in files)
        assert rel_paths == [
            "one/api_conversation_history.json",
            "two/api_conversation_history.json",
        ]


def test_file_filter_skips():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_task(base, "t", [{"role": "user", "content": "hi"}])

        convos = read_cline_history(
            cline_dir=base,
            file_filter=lambda _abs, _rel: False,
        )
        assert convos == []


def test_invalid_json_returns_empty():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        task_dir = base / "bad"
        task_dir.mkdir()
        (task_dir / "api_conversation_history.json").write_text("not json")
        assert read_cline_history(cline_dir=base) == []


def test_non_array_json_ignored():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        task_dir = base / "bad"
        task_dir.mkdir()
        (task_dir / "api_conversation_history.json").write_text('{"messages": []}')
        assert read_cline_history(cline_dir=base) == []


def test_missing_directory():
    assert read_cline_history(cline_dir=Path("/nonexistent")) == []


def test_empty_content_skipped():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        _write_task(
            base,
            "empty",
            [
                {"role": "user", "content": ""},
                {"role": "assistant", "content": "   "},
            ],
        )
        assert read_cline_history(cline_dir=base) == []


# ---------------------------------------------------------------------------
# Cline 4.x SDK sessions and pre-SDK ~/.cline/data/tasks
# ---------------------------------------------------------------------------


def _write_session(
    sessions_dir: Path,
    session_id: str,
    messages: list[dict],
    *,
    stem: str | None = None,
) -> Path:
    session_dir = sessions_dir / session_id
    session_dir.mkdir(parents=True, exist_ok=True)
    path = session_dir / f"{stem or session_id}.messages.json"
    payload = {
        "version": 1,
        "updated_at": "2026-12-01T10:00:00.000Z",
        "agent": "lead" if stem is None else "subagent",
        "sessionId": session_id,
        "messages": messages,
    }
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def _config(tmp_path: Path) -> ClineConfig:
    return ClineConfig.from_env({"CLINE_DIR": str(tmp_path / ".cline")})


_SDK_TURN: list[dict] = [
    {
        "id": "msg_user_1",
        "role": "user",
        "content": [{"type": "text", "text": "Inspect the README and summarize it."}],
    },
    {
        "id": "msg_assistant_1",
        "role": "assistant",
        "ts": 1745343730123,
        "content": [
            {"type": "thinking", "thinking": "I should read the README first."},
            {
                "type": "tool_use",
                "id": "tool-call-1",
                "name": "read_files",
                "input": {"path": "/tmp/project/README.md"},
            },
        ],
    },
    {
        "id": "msg_user_2",
        "role": "user",
        "content": [
            {
                "type": "tool_result",
                "tool_use_id": "tool-call-1",
                "content": "# Project",
                "is_error": False,
            }
        ],
    },
    {
        "id": "msg_assistant_2",
        "role": "assistant",
        "ts": 1745343731456,
        "content": [{"type": "text", "text": "The README describes a small fixture."}],
    },
]


def test_reads_sdk_session_text_only(tmp_path: Path) -> None:
    config = _config(tmp_path)
    _write_session(config.sessions_dir, "sess-1", _SDK_TURN)

    convos = read_cline_history(cline_dir=tmp_path / "no-vscode", config=config)

    assert convos == [
        Conversation(
            messages=[
                Message(role="user", content="Inspect the README and summarize it."),
                Message(role="assistant", content="The README describes a small fixture."),
            ],
            platform="cline",
            project=None,
            session_id="sess-1",
            source_path="sessions/sess-1/sess-1.messages.json",
        )
    ]


def test_sdk_session_accepts_string_content_and_manifest_workspace(tmp_path: Path) -> None:
    config = _config(tmp_path)
    _write_session(
        config.sessions_dir,
        "sess-2",
        [
            {"id": "a", "role": "user", "content": "Plain string prompt"},
            {"id": "b", "role": "assistant", "content": [{"type": "text", "text": "Done"}]},
        ],
    )
    manifest = {"version": 1, "session_id": "sess-2", "cwd": "/w/sub", "workspace_root": "/w"}
    (config.sessions_dir / "sess-2" / "sess-2.json").write_text(json.dumps(manifest))

    convos = read_cline_history(cline_dir=tmp_path / "no-vscode", config=config)

    assert convos == [
        Conversation(
            messages=[
                Message(role="user", content="Plain string prompt"),
                Message(role="assistant", content="Done"),
            ],
            platform="cline",
            project="/w",
            session_id="sess-2",
            source_path="sessions/sess-2/sess-2.messages.json",
        )
    ]


def test_sdk_session_ignores_subagent_transcripts_and_manifests(tmp_path: Path) -> None:
    config = _config(tmp_path)
    lead = _write_session(config.sessions_dir, "sess-3", [{"role": "user", "content": "lead"}])
    _write_session(
        config.sessions_dir, "sess-3", [{"role": "user", "content": "child"}], stem="agent-9"
    )
    (config.sessions_dir / "sess-3" / "sess-3.json").write_text("{}")
    _write_session(config.sessions_dir, "only-sub", [{"role": "user", "content": "x"}], stem="a")

    files = discover_cline_files(cline_dir=tmp_path / "no-vscode", config=config)

    assert files == [(lead, "sessions/sess-3/sess-3.messages.json")]


def test_sdk_session_malformed_files_are_skipped(tmp_path: Path) -> None:
    config = _config(tmp_path)
    broken = config.sessions_dir / "bad"
    broken.mkdir(parents=True)
    (broken / "bad.messages.json").write_text("not json")
    _write_session(config.sessions_dir, "empty", [{"role": "assistant", "content": []}])
    _write_session(config.sessions_dir, "bad-manifest", [{"role": "user", "content": "ok"}])
    (config.sessions_dir / "bad-manifest" / "bad-manifest.json").write_text("not json")

    convos = read_cline_history(cline_dir=tmp_path / "no-vscode", config=config)

    assert [(c.session_id, c.project) for c in convos] == [("bad-manifest", None)]


def test_reads_pre_sdk_data_tasks(tmp_path: Path) -> None:
    config = _config(tmp_path)
    _write_task(config.legacy_tasks_dir, "1700000000001", [{"role": "user", "content": "hi"}])

    convos = read_cline_history(cline_dir=tmp_path / "no-vscode", config=config)

    assert convos == [
        Conversation(
            messages=[Message(role="user", content="hi")],
            platform="cline",
            project=None,
            session_id="1700000000001",
            source_path="tasks/1700000000001/api_conversation_history.json",
        )
    ]


def test_dedupes_by_id_preferring_newest_layout(tmp_path: Path) -> None:
    config = _config(tmp_path)
    vscode = tmp_path / "globalStorage" / "tasks"
    _write_session(config.sessions_dir, "shared", [{"role": "user", "content": "sdk"}])
    _write_task(config.legacy_tasks_dir, "shared", [{"role": "user", "content": "data"}])
    _write_task(vscode, "shared", [{"role": "user", "content": "vscode"}])
    _write_task(config.legacy_tasks_dir, "older", [{"role": "user", "content": "data"}])
    _write_task(vscode, "older", [{"role": "user", "content": "vscode"}])
    _write_task(vscode, "oldest", [{"role": "user", "content": "vscode only"}])

    files = discover_cline_files(cline_dir=vscode, config=config)

    assert [rel for _abs, rel in files] == [
        "sessions/shared/shared.messages.json",
        "tasks/older/api_conversation_history.json",
        "oldest/api_conversation_history.json",
    ]
    convos = read_cline_history(cline_dir=vscode, config=config)
    assert [c.messages[0].content for c in convos] == ["sdk", "data", "vscode only"]


def test_resolve_cline_file_maps_each_source(tmp_path: Path) -> None:
    config = ClineConfig.from_env(
        {
            "CLINE_DATA_DIR": str(tmp_path / "data"),
            "CLINE_SESSION_DATA_DIR": str(tmp_path / "sessions-elsewhere"),
        }
    )
    vscode = tmp_path / "vscode"
    paths = [
        _write_session(config.sessions_dir, "s", [{"role": "user", "content": "a"}]),
        _write_task(config.legacy_tasks_dir, "t", [{"role": "user", "content": "b"}]),
        _write_task(vscode, "v", [{"role": "user", "content": "c"}]),
    ]

    files = discover_cline_files(cline_dir=vscode, config=config)

    assert [abs_path for abs_path, _rel in files] == paths
    assert [resolve_cline_file(rel, cline_dir=vscode, config=config) for _a, rel in files] == paths


def test_defaults_follow_cline_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLINE_DIR", str(tmp_path / "env-cline"))
    session = _write_session(
        tmp_path / "env-cline" / "data" / "sessions", "e", [{"role": "user", "content": "x"}]
    )

    files = discover_cline_files(cline_dir=tmp_path / "no-vscode")

    assert files == [(session, "sessions/e/e.messages.json")]
    assert resolve_cline_file("sessions/e/e.messages.json") == session
