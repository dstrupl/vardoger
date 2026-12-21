# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Tests for the pi coding agent history adapter."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from vardoger.history.models import Conversation, Message
from vardoger.history.pi import discover_pi_files, read_pi_history

CWD = "/Users/me/projects/demo"
PROJECT_DIR = "--Users-me-projects-demo--"
T0 = 1_733_234_400_000  # 2024-12-03T14:00:00Z in epoch milliseconds


@pytest.fixture(autouse=True)
def _isolate_pi_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the developer's real ``~/.pi/agent`` out of adapter tests."""
    monkeypatch.setenv("PI_CODING_AGENT_DIR", str(tmp_path / "isolated-agent"))
    monkeypatch.delenv("PI_CODING_AGENT_SESSION_DIR", raising=False)


def test_reads_v3_session_with_string_and_block_content(tmp_path: Path) -> None:
    sessions = tmp_path / "sessions"
    path = _write_session(
        sessions,
        "2024-12-03T14-00-00-000Z_s1.jsonl",
        [
            _header("s1"),
            _message("m0", None, "system", "", sections={"preamble": "You are Pi"}),
            _message("m1", "m0", "user", "Refactor the parser", offset=1),
            _message(
                "m2",
                "m1",
                "assistant",
                [
                    {"type": "thinking", "thinking": "private reasoning"},
                    {"type": "text", "text": "Reading it now."},
                    {"type": "toolCall", "id": "c1", "name": "read", "arguments": {}},
                ],
                offset=2,
            ),
            _message(
                "m3",
                "m2",
                "toolResult",
                [{"type": "text", "text": "file body"}],
                offset=3,
                toolCallId="c1",
            ),
            _message(
                "m4",
                "m3",
                "user",
                [{"type": "text", "text": "Also add tests"}, {"type": "image", "data": "AA"}],
                offset=4,
            ),
        ],
    )

    assert read_pi_history(sessions_dir=sessions) == [
        Conversation(
            messages=[
                Message("user", "Refactor the parser", _at(1)),
                Message("assistant", "Reading it now.", _at(2)),
                Message("user", "Also add tests", _at(4)),
            ],
            platform="pi",
            project=CWD,
            session_id="s1",
            source_path=str(path.relative_to(sessions)),
        )
    ]


def test_non_message_entries_are_skipped(tmp_path: Path) -> None:
    sessions = tmp_path / "sessions"
    _write_session(
        sessions,
        "a_s1.jsonl",
        [
            _header("s1"),
            {"type": "model_change", "id": "e1", "parentId": None, "provider": "x"},
            {"type": "thinking_level_change", "id": "e2", "parentId": "e1"},
            _message("m1", "e2", "user", "keep me", offset=1),
            {"type": "compaction", "id": "e3", "parentId": "m1", "summary": "summary text"},
            {"type": "branch_summary", "id": "e4", "parentId": "m1", "summary": "branch"},
            {"type": "custom", "id": "e5", "parentId": "e4", "customType": "ext", "data": {}},
            {
                "type": "custom_message",
                "id": "e6",
                "parentId": "e5",
                "customType": "ext",
                "content": "Injected context",
                "display": True,
            },
            {"type": "label", "id": "e7", "parentId": "e6", "targetId": "m1", "label": "x"},
            {"type": "session_info", "id": "e8", "parentId": "e7", "name": "Named"},
            {"type": "usage", "id": "e9", "parentId": "e8", "kind": "cache_warm"},
            {"type": "context_edit", "id": "e10", "parentId": "e9", "targetId": "m1"},
            _message("m2", "e10", "custom", "extension role", offset=2),
            _message("m3", "m2", "bashExecution", "", offset=3, command="ls"),
        ],
    )

    [conversation] = read_pi_history(sessions_dir=sessions)

    assert conversation.messages == [Message("user", "keep me", _at(1))]


def test_all_branches_are_read_in_file_order(tmp_path: Path) -> None:
    sessions = tmp_path / "sessions"
    _write_session(
        sessions,
        "a_s1.jsonl",
        [
            _header("s1"),
            _message("m1", None, "user", "first question", offset=1),
            _message("m2", "m1", "assistant", [{"type": "text", "text": "answer A"}], offset=2),
            {"type": "branch_summary", "id": "b1", "parentId": "m1", "summary": "tried A"},
            _message("m3", "b1", "user", "try another way", offset=3),
            _message("m4", "m3", "assistant", [{"type": "text", "text": "answer B"}], offset=4),
        ],
    )

    [conversation] = read_pi_history(sessions_dir=sessions)

    assert [m.content for m in conversation.messages] == [
        "first question",
        "answer A",
        "try another way",
        "answer B",
    ]


def test_forked_session_skips_messages_copied_from_parent(tmp_path: Path) -> None:
    sessions = tmp_path / "sessions"
    shared = [
        _message("m1", None, "user", "original question", offset=1),
        _message("m2", "m1", "assistant", [{"type": "text", "text": "original"}], offset=2),
    ]
    parent = _write_session(sessions, "a_parent.jsonl", [_header("parent"), *shared])
    _write_session(
        sessions,
        "b_child.jsonl",
        [
            _header("child", parentSession=str(parent)),
            *shared,
            _message("m3", "m2", "user", "follow-up in the fork", offset=3),
        ],
    )

    conversations = read_pi_history(sessions_dir=sessions)

    assert {c.session_id: [m.content for m in c.messages] for c in conversations} == {
        "parent": ["original question", "original"],
        "child": ["follow-up in the fork"],
    }


def test_fork_dedup_applies_when_only_the_child_is_read(tmp_path: Path) -> None:
    sessions = tmp_path / "sessions"
    shared = [_message("m1", None, "user", "original question", offset=1)]
    parent = _write_session(sessions, "a_parent.jsonl", [_header("parent"), *shared])
    _write_session(
        sessions,
        "b_child.jsonl",
        [
            _header("child", parentSession=str(parent)),
            *shared,
            _message("m2", "m1", "user", "new in child", offset=2),
        ],
    )

    [conversation] = read_pi_history(
        sessions_dir=sessions, file_filter=lambda _abs, rel: rel.endswith("b_child.jsonl")
    )

    assert conversation.messages == [Message("user", "new in child", _at(2))]


def test_fork_with_missing_parent_keeps_every_message(tmp_path: Path) -> None:
    sessions = tmp_path / "sessions"
    _write_session(
        sessions,
        "b_child.jsonl",
        [
            _header("child", parentSession=str(tmp_path / "deleted.jsonl")),
            _message("m1", None, "user", "copied question", offset=1),
        ],
    )

    [conversation] = read_pi_history(sessions_dir=sessions)

    assert conversation.messages == [Message("user", "copied question", _at(1))]


def test_same_entry_id_with_different_timestamp_is_not_treated_as_copied(
    tmp_path: Path,
) -> None:
    """Entry ids are short and only unique per file; the timestamp disambiguates."""
    sessions = tmp_path / "sessions"
    parent = _write_session(
        sessions, "a_parent.jsonl", [_header("parent"), _message("m1", None, "user", "p", 1)]
    )
    _write_session(
        sessions,
        "b_child.jsonl",
        [_header("child", parentSession=str(parent)), _message("m1", None, "user", "c", 9)],
    )

    conversations = read_pi_history(sessions_dir=sessions)

    assert [c.messages for c in conversations] == [
        [Message("user", "p", _at(1))],
        [Message("user", "c", _at(9))],
    ]


def test_host_wrappers_are_removed_from_user_turns(tmp_path: Path) -> None:
    sessions = tmp_path / "sessions"
    skill_block = (
        '<skill name="pdf-tools" location="/skills/pdf-tools/SKILL.md">\n'
        "References are relative to /skills/pdf-tools.\n\n# PDF tools\n</skill>"
    )
    _write_session(
        sessions,
        "a_s1.jsonl",
        [
            _header("s1"),
            _message("m1", None, "user", skill_block, offset=1),
            _message("m2", "m1", "user", f"{skill_block}\n\nextract report.pdf", offset=2),
            _message(
                "m3",
                "m2",
                "user",
                '<file name="/tmp/a.txt">\nsecret file body\n</file>\nsummarize this',
                offset=3,
            ),
            _message(
                "m4",
                "m3",
                "user",
                "Personalize my assistant with Vardoger: follow the vardoger-analyze skill",
                offset=4,
            ),
            _message("m5", "m4", "user", "<!-- vardoger:pi:start -->\nold\n", offset=5),
            _message("m6", "m5", "user", '<skill name="broken" location="x">\nno end', offset=6),
        ],
    )

    [conversation] = read_pi_history(sessions_dir=sessions)

    assert conversation.messages == [
        Message("user", "extract report.pdf", _at(2)),
        Message("user", "summarize this", _at(3)),
    ]


def test_vardoger_prompt_template_expansion_is_filtered() -> None:
    """The /vardoger template must start with the prefix the reader drops."""
    from vardoger.history.pi import HOST_INJECTED_PREFIXES
    from vardoger.prompts import pi_vardoger_command

    body = pi_vardoger_command().split("---", 2)[2].lstrip()

    assert body.startswith(HOST_INJECTED_PREFIXES)


def test_timestamp_falls_back_to_entry_time(tmp_path: Path) -> None:
    sessions = tmp_path / "sessions"
    _write_session(
        sessions,
        "a_s1.jsonl",
        [
            _header("s1"),
            {
                "type": "message",
                "id": "m1",
                "parentId": None,
                "timestamp": "2024-12-03T14:00:05.000Z",
                "message": {"role": "user", "content": "no epoch"},
            },
            {"type": "message", "id": "m2", "message": {"role": "user", "content": "no time"}},
        ],
    )

    [conversation] = read_pi_history(sessions_dir=sessions)

    assert conversation.messages == [
        Message("user", "no epoch", datetime(2024, 12, 3, 14, 0, 5, tzinfo=UTC)),
        Message("user", "no time", None),
    ]


def test_unparseable_timestamps_become_none(tmp_path: Path) -> None:
    sessions = tmp_path / "sessions"
    _write_session(
        sessions,
        "a_s1.jsonl",
        [
            _header("s1"),
            {
                "type": "message",
                "id": "m1",
                "timestamp": "yesterday",
                "message": {"role": "user", "content": "odd", "timestamp": 1e300},
            },
        ],
    )

    [conversation] = read_pi_history(sessions_dir=sessions)

    assert conversation.messages == [Message("user", "odd", None)]


def test_malformed_lines_are_skipped_and_session_id_falls_back_to_filename(
    tmp_path: Path,
) -> None:
    sessions = tmp_path / "sessions"
    project = sessions / PROJECT_DIR
    project.mkdir(parents=True)
    path = project / "2024-12-03T14-00-00-000Z_abc-123.jsonl"
    good = json.dumps(_message("m1", None, "user", "still parsed", offset=1))
    path.write_text(
        "\n".join(["{not json", "[1, 2]", '{"type": "message", "message": 5}', "", good]) + "\n",
        encoding="utf-8",
    )
    (project / "empty.jsonl").write_text("", encoding="utf-8")

    assert read_pi_history(sessions_dir=sessions) == [
        Conversation(
            messages=[Message("user", "still parsed", _at(1))],
            platform="pi",
            project=None,
            session_id="abc-123",
            source_path=f"{PROJECT_DIR}/2024-12-03T14-00-00-000Z_abc-123.jsonl",
        )
    ]


def test_discover_and_file_filter_use_paths_relative_to_sessions_dir(tmp_path: Path) -> None:
    sessions = tmp_path / "sessions"
    first = _write_session(
        sessions, "a_s1.jsonl", [_header("s1"), _message("m", None, "user", "x")]
    )
    second = _write_session(
        sessions, "b_s2.jsonl", [_header("s2"), _message("m", None, "user", "y")]
    )
    seen: list[str] = []

    def _only_second(_abs: Path, rel: str) -> bool:
        seen.append(rel)
        return rel.endswith("b_s2.jsonl")

    conversations = read_pi_history(sessions_dir=sessions, file_filter=_only_second)

    rel_first = f"{PROJECT_DIR}/a_s1.jsonl"
    rel_second = f"{PROJECT_DIR}/b_s2.jsonl"
    assert discover_pi_files(sessions) == [(first, rel_first), (second, rel_second)]
    assert seen == [rel_first, rel_second]
    assert [c.session_id for c in conversations] == ["s2"]


def test_missing_sessions_dir_yields_nothing(tmp_path: Path) -> None:
    assert discover_pi_files(tmp_path / "absent") == []
    assert read_pi_history(sessions_dir=tmp_path / "absent") == []


def test_default_location_follows_agent_dir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    agent_dir = tmp_path / "agent"
    monkeypatch.setenv("PI_CODING_AGENT_DIR", str(agent_dir))
    _write_session(agent_dir / "sessions", "a_s1.jsonl", [_header("s1"), _user("hi")])

    assert [c.session_id for c in read_pi_history()] == ["s1"]


def test_default_location_honors_settings_session_dir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    agent_dir = tmp_path / "agent"
    agent_dir.mkdir()
    custom = tmp_path / "elsewhere"
    (agent_dir / "settings.json").write_text(json.dumps({"sessionDir": str(custom)}))
    monkeypatch.setenv("PI_CODING_AGENT_DIR", str(agent_dir))
    _write_session(agent_dir / "sessions", "a_ignored.jsonl", [_header("ignored"), _user("x")])
    _write_session(custom, "a_s1.jsonl", [_header("s1"), _user("hi")])

    assert [c.session_id for c in read_pi_history()] == ["s1"]


def test_default_location_honors_session_dir_env(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    custom = tmp_path / "env-sessions"
    monkeypatch.setenv("PI_CODING_AGENT_SESSION_DIR", str(custom))
    _write_session(custom, "a_s1.jsonl", [_header("s1"), _user("hi")])

    assert [c.session_id for c in read_pi_history()] == ["s1"]


def _at(offset: int) -> datetime:
    return datetime.fromtimestamp((T0 + offset * 1000) / 1000, tz=UTC)


def _header(session_id: str, **extra: Any) -> dict[str, Any]:
    return {
        "type": "session",
        "version": 3,
        "id": session_id,
        "timestamp": "2024-12-03T14:00:00.000Z",
        "cwd": CWD,
        **extra,
    }


def _message(
    entry_id: str,
    parent_id: str | None,
    role: str,
    content: Any,
    offset: int = 0,
    **extra: Any,
) -> dict[str, Any]:
    timestamp = T0 + offset * 1000
    return {
        "type": "message",
        "id": entry_id,
        "parentId": parent_id,
        "timestamp": datetime.fromtimestamp(timestamp / 1000, tz=UTC).isoformat(),
        "message": {"role": role, "content": content, "timestamp": timestamp, **extra},
    }


def _user(text: str) -> dict[str, Any]:
    return _message("u1", None, "user", text)


def _write_session(sessions: Path, name: str, entries: list[dict[str, Any]]) -> Path:
    project = sessions / PROJECT_DIR
    project.mkdir(parents=True, exist_ok=True)
    path = project / name
    path.write_text("\n".join(json.dumps(entry) for entry in entries) + "\n", encoding="utf-8")
    return path
