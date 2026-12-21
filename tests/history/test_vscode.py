# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for the VS Code (GitHub Copilot Chat local harness) history reader."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from vardoger.config import VSCodeConfig
from vardoger.history.models import Conversation, Message
from vardoger.history.vscode import (
    discover_vscode_files,
    read_vscode_history,
    resolve_vscode_file,
)

T1 = 1_760_000_000_000
T2 = 1_760_000_060_000


def _config(tmp_path: Path) -> VSCodeConfig:
    return VSCodeConfig(
        user_dirs=(tmp_path / "Code" / "User", tmp_path / "Code - Insiders" / "User"),
        import_dir=tmp_path / "imports",
    )


def _request(text: str, response: list[Any], timestamp: int = T1) -> dict[str, Any]:
    return {
        "requestId": f"request-{text}",
        "message": {"text": text, "parts": []},
        "response": response,
        "timestamp": timestamp,
        "agent": {"id": "github.copilot.editsAgent"},
        "result": {"metadata": {}, "timings": {}},
    }


def _session(session_id: str, requests: list[dict[str, Any]], last: int = T1) -> dict[str, Any]:
    return {
        "version": 3,
        "sessionId": session_id,
        "creationDate": T1,
        "lastMessageDate": last,
        "requests": requests,
    }


def _workspace(user_dir: Path, name: str, folder: str | None) -> Path:
    workspace = user_dir / "workspaceStorage" / name
    sessions = workspace / "chatSessions"
    sessions.mkdir(parents=True)
    if folder is not None:
        (workspace / "workspace.json").write_text(json.dumps({"folder": folder}))
    return sessions


def _write_log(path: Path, entries: list[dict[str, Any]]) -> None:
    path.write_text("".join(json.dumps(entry) + "\n" for entry in entries))


def _ts(epoch_ms: int) -> datetime:
    return datetime.fromtimestamp(epoch_ms / 1000, tz=UTC)


def test_reads_json_v3_session_with_markdown_and_workspace_project(tmp_path: Path) -> None:
    config = _config(tmp_path)
    sessions = _workspace(config.user_dirs[0], "abc", "file:///Users/me/My%20Project")
    path = sessions / "s1.json"
    response = [
        {"value": "I updated ", "supportThemeIcons": False},
        {"kind": "inlineReference", "inlineReference": {"path": "/x/app.py", "scheme": "file"}},
        {"kind": "toolInvocationSerialized", "invocationMessage": "Reading", "toolCallId": "t"},
        {"kind": "codeblockUri", "uri": {"path": "/x/app.py"}},
        {"kind": "textEditGroup", "uri": {}, "edits": []},
        {"value": " and the "},
        {"kind": "inlineReference", "inlineReference": {"name": "main", "location": {}}},
        {"value": " function.\n"},
        {"kind": "markdownContent", "content": {"value": "Done."}},
        {"kind": "progressTask", "content": {"value": "Working"}},
    ]
    path.write_text(json.dumps(_session("s1", [_request("Fix app.py", response)])))

    assert read_vscode_history(config) == [
        Conversation(
            messages=[
                Message(role="user", content="Fix app.py", timestamp=_ts(T1)),
                Message(
                    role="assistant",
                    content="I updated `app.py` and the `main` function.\nDone.",
                    timestamp=_ts(T1),
                ),
            ],
            platform="vscode",
            project="/Users/me/My Project",
            session_id="s1",
            source_path=str(path),
        )
    ]


def test_replays_jsonl_mutation_log(tmp_path: Path) -> None:
    config = _config(tmp_path)
    sessions = _workspace(config.user_dirs[0], "abc", "file:///work/repo")
    path = sessions / "s2.jsonl"
    _write_log(
        path,
        [
            {"kind": 1, "k": ["requests"], "v": "before snapshot is skipped"},
            {"kind": 0, "v": _session("s2", [])},
            {"kind": 1, "k": ["inputState", "selectedModel"], "v": {"id": "ignored"}},
            {"kind": 2, "k": ["requests"], "v": [_request("first", [])]},
            {"kind": 2, "k": ["requests", 0, "response"], "v": [{"value": "Partial"}]},
            {"kind": 2, "k": ["requests", 0, "response"], "v": [{"value": "Full answer"}], "i": 0},
            {"kind": 2, "k": ["requests"], "v": [_request("dropped", [])]},
            {"kind": 2, "k": ["requests"], "i": 1},
            {"kind": 2, "k": ["requests"], "v": [_request("second", [], T2)]},
            {"kind": 1, "k": ["requests", 1, "response"], "v": [{"value": "Answer two"}]},
            {"kind": 1, "k": ["requests", 1, "message", "text"], "v": "second, edited"},
            {"kind": 3, "k": ["requests", 1, "result"]},
            {"kind": 1, "k": ["missing", "path"], "v": "inapplicable entries are ignored"},
            {"kind": 2, "k": ["lastMessageDate"], "v": ["not an array"]},
            "not a mutation entry",
        ],
    )

    assert read_vscode_history(config) == [
        Conversation(
            messages=[
                Message(role="user", content="first", timestamp=_ts(T1)),
                Message(role="assistant", content="Full answer", timestamp=_ts(T1)),
                Message(role="user", content="second, edited", timestamp=_ts(T2)),
                Message(role="assistant", content="Answer two", timestamp=_ts(T2)),
            ],
            platform="vscode",
            project="/work/repo",
            session_id="s2",
            source_path=str(path),
        )
    ]


def test_later_snapshot_replaces_state(tmp_path: Path) -> None:
    config = _config(tmp_path)
    sessions = _workspace(config.user_dirs[0], "abc", None)
    _write_log(
        sessions / "s.jsonl",
        [
            {"kind": 0, "v": _session("s", [_request("old", [])])},
            {"kind": 0, "v": _session("s", [_request("compacted", [])])},
        ],
    )

    [conversation] = read_vscode_history(config)

    assert [m.content for m in conversation.messages] == ["compacted"]
    assert conversation.project is None


def test_jsonl_supersedes_json_with_fallback_when_log_is_unusable(tmp_path: Path) -> None:
    config = _config(tmp_path)
    good = _workspace(config.user_dirs[0], "good", None)
    (good / "a.json").write_text(json.dumps(_session("a", [_request("stale", [])])))
    _write_log(good / "a.jsonl", [{"kind": 0, "v": _session("a", [_request("fresh", [])])}])
    broken = _workspace(config.user_dirs[0], "broken", None)
    (broken / "b.json").write_text(json.dumps(_session("b", [_request("flat", [])])))
    _write_log(broken / "b.jsonl", [{"kind": 1, "k": ["requests"], "v": []}])

    conversations = read_vscode_history(config)

    assert [p.name for p, _key in discover_vscode_files(config)] == ["b.jsonl", "a.jsonl"]
    assert {c.session_id: c.messages[0].content for c in conversations} == {
        "a": "fresh",
        "b": "flat",
    }


def test_duplicate_session_ids_keep_most_recent_activity(tmp_path: Path) -> None:
    config = _config(tmp_path)
    stable = _workspace(config.user_dirs[0], "w", None)
    insiders = _workspace(config.user_dirs[1], "w", None)
    (stable / "dup.json").write_text(json.dumps(_session("dup", [_request("older", [])], T1)))
    newer = _session("dup", [_request("newer", [], T2)], T2)
    (insiders / "dup.json").write_text(json.dumps(newer))

    [conversation] = read_vscode_history(config)

    assert (conversation.messages[0].content, conversation.source_path) == (
        "newer",
        str(insiders / "dup.json"),
    )


def test_reads_empty_window_sessions_and_chat_exports(tmp_path: Path) -> None:
    config = _config(tmp_path)
    empty_window = config.user_dirs[0] / "globalStorage" / "emptyWindowChatSessions"
    empty_window.mkdir(parents=True)
    (empty_window / "e.json").write_text(json.dumps(_session("e", [_request("hello", [])])))
    export = config.import_dir / "nested" / "my-chat.json"
    export.parent.mkdir(parents=True)
    export.write_text(
        json.dumps(
            {
                "initialLocation": "panel",
                "responderUsername": "GitHub Copilot",
                "requests": [_request("exported", [{"value": "reply"}])],
            }
        )
    )

    conversations = read_vscode_history(config)

    assert [(c.session_id, c.project, c.message_count) for c in conversations] == [
        ("e", None, 1),
        ("my-chat", None, 2),
    ]


def test_skips_malformed_empty_and_injected_content(tmp_path: Path) -> None:
    config = _config(tmp_path)
    sessions = _workspace(config.user_dirs[0], "w", "vscode-remote://ssh-remote+host/srv/app")
    (sessions / "bad.json").write_text("{not json")
    (sessions / "list.json").write_text("[]")
    (sessions / "empty.json").write_text(json.dumps(_session("empty", [])))
    (sessions / "empty.jsonl").write_text("\n\n")
    (sessions / "notes.txt").write_text("ignored")
    requests = [
        _request("<!-- vardoger:start -->\nold personalization", []),
        {"message": "legacy string prompt", "response": None, "timestamp": None},
        {"message": {"text": "kept"}, "response": [{"kind": "thinking", "value": ["x"]}, 7]},
        "not a request",
    ]
    (sessions / "mixed.json").write_text(json.dumps(_session("mixed", requests)))

    assert read_vscode_history(config) == [
        Conversation(
            messages=[
                Message(role="user", content="legacy string prompt"),
                Message(role="user", content="kept", timestamp=None),
            ],
            platform="vscode",
            project=None,
            session_id="mixed",
            source_path=str(sessions / "mixed.json"),
        )
    ]


def test_keys_are_absolute_paths_that_resolve_back(tmp_path: Path) -> None:
    config = _config(tmp_path)
    sessions = _workspace(config.user_dirs[0], "w", None)
    (sessions / "s.json").write_text(json.dumps(_session("s", [_request("hi", [])])))
    config.import_dir.mkdir()
    (config.import_dir / "x.json").write_text(json.dumps({"requests": []}))

    files = discover_vscode_files(config)

    assert [(resolve_vscode_file(key), key) for _path, key in files] == [
        (path, str(path)) for path, _key in files
    ]
    assert all(Path(key).is_absolute() for _path, key in files)


def test_file_filter_skips_files(tmp_path: Path) -> None:
    config = _config(tmp_path)
    sessions = _workspace(config.user_dirs[0], "w", None)
    (sessions / "s.json").write_text(json.dumps(_session("s", [_request("hi", [])])))

    assert read_vscode_history(config, file_filter=lambda _path, _key: False) == []


def test_missing_roots_yield_nothing(tmp_path: Path) -> None:
    assert discover_vscode_files(_config(tmp_path)) == []


def test_defaults_come_from_environment(fake_home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    user_dir = fake_home / "portable" / "User"
    sessions = _workspace(user_dir, "w", None)
    (sessions / "s.json").write_text(json.dumps(_session("s", [_request("hi", [])])))
    monkeypatch.setenv("VARDOGER_VSCODE_USER_DIRS", str(user_dir))

    assert [c.session_id for c in read_vscode_history()] == ["s"]


def test_mutation_log_edge_cases_follow_javascript_semantics(tmp_path: Path) -> None:
    config = _config(tmp_path)
    user_dir = config.user_dirs[0]
    sessions = _workspace(user_dir, "multi", None)
    (sessions.parent / "workspace.json").write_text(
        json.dumps({"workspace": "file:///work/team/app.code-workspace"})
    )
    path = sessions / "edge.jsonl"
    _write_log(
        path,
        [
            {"kind": 0, "v": {"version": 3, "sessionId": "edge"}},
            {"kind": 2, "k": ["requests"], "v": [_request("a", [])]},
            {"kind": 1, "k": ["requests", 2], "v": _request("c", [], 1e20)},
            {"kind": 2, "k": ["requests"], "v": [_request("d", [])]},
            {"kind": 3, "k": ["requests", 3]},
            {"kind": 1, "k": [], "v": "root replacement is ignored"},
            {"kind": 1, "k": ["sessionId", "x"], "v": "cannot index a string"},
            {"kind": 2, "k": ["sessionId", "x"], "v": []},
            {"kind": 3, "k": ["sessionId", "x"]},
            {"kind": 9, "k": ["requests"], "v": []},
        ],
    )
    (sessions / "invalid.jsonl").write_text(json.dumps({"kind": 0, "v": {"version": "v3"}}))

    assert read_vscode_history(config) == [
        Conversation(
            messages=[
                Message(role="user", content="a", timestamp=_ts(T1)),
                Message(role="user", content="c", timestamp=None),
            ],
            platform="vscode",
            project="/work/team",
            session_id="edge",
            source_path=str(path),
        )
    ]


def test_unreadable_workspace_metadata_leaves_project_unset(tmp_path: Path) -> None:
    config = _config(tmp_path)
    sessions = _workspace(config.user_dirs[0], "w", None)
    (sessions.parent / "workspace.json").write_text(json.dumps({"configuration": {}}))
    (sessions / "s.json").write_text(json.dumps(_session("s", [_request("hi", [])])))
    sessions_2 = _workspace(config.user_dirs[0], "x", "file://")
    (sessions_2 / "t.json").write_text(json.dumps(_session("t", [_request("hi", [])])))

    assert [c.project for c in read_vscode_history(config)] == [None, None]
