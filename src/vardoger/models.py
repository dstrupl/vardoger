# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Pydantic models for all JSON I/O in vardoger.

Organised by domain:
  - Checkpoint / state.json
  - JSONL transcript entries (per platform)
  - Setup / config files
  - Staleness reporting
  - Hook output (Claude Code SessionStart)
"""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any, Literal, TypeVar

from pydantic import (
    BaseModel,
    Field,
    ValidationError,
    ValidatorFunctionWrapHandler,
    WrapValidator,
    model_validator,
)

# ---------------------------------------------------------------------------
# Group 0: Personalization output (confidence-scored rules)
# ---------------------------------------------------------------------------

ConfidenceLevel = Literal["high", "medium", "low"]


class RuleConfidence(BaseModel):
    id: str
    text: str
    category: str
    level: ConfidenceLevel
    supporting_batches: list[int] = []


class PersonalizationDoc(BaseModel):
    confidence: list[RuleConfidence] = []
    body: str


# ---------------------------------------------------------------------------
# Group 0b: Cross-host profile compilation
# ---------------------------------------------------------------------------

PreferenceState = Literal["active", "conflict", "superseded"]
RedactionPolicy = Literal["drop", "mask"]


class ProfileSourceSelection(BaseModel):
    """One explicitly selected generation from the checkpoint store."""

    platform: str
    generation: int | Literal["latest"] = "latest"


class ProfileGenerationSummary(BaseModel):
    """One available reviewed generation exposed for explicit selection."""

    platform: str
    generation: int
    generated_at: datetime
    conversations_analyzed: int
    output_path: str
    output_hash: str
    rule_count: int


class PreferenceEvidence(BaseModel):
    """Auditable provenance for one normalized preference."""

    platform: str
    generation: int
    generated_at: datetime
    output_path: str
    output_hash: str
    rule_id: str | None = None


class NormalizedPreference(BaseModel):
    """A deterministic preference derived from a reviewed generation."""

    id: str
    text: str
    category: str
    confidence: ConfidenceLevel
    observed_at: datetime
    age_days: int
    state: PreferenceState = "active"
    superseded_by: str | None = None
    evidence: list[PreferenceEvidence]


class ProfileConflict(BaseModel):
    """Opposing preferences withheld from active instructions."""

    key: str
    preference_ids: list[str]


class ProfileExclusion(BaseModel):
    """A rule removed by a user-selected retention or redaction control."""

    source: str
    reason: str


class ProfileCompileOptions(BaseModel):
    """Controls that affect deterministic profile compilation."""

    min_confidence: ConfidenceLevel = "low"
    max_age_days: int | None = Field(default=None, ge=0)
    redact_patterns: list[str] = []
    redaction_policy: RedactionPolicy = "drop"


class CompiledProfile(BaseModel):
    """Reviewable cross-host profile and its full decision record."""

    schema_version: int = 1
    reference_time: datetime
    sources: list[ProfileSourceSelection]
    preferences: list[NormalizedPreference]
    conflicts: list[ProfileConflict] = []
    exclusions: list[ProfileExclusion] = []


# ---------------------------------------------------------------------------
# Group 1: Checkpoint / state.json
# ---------------------------------------------------------------------------


class FileCheckpoint(BaseModel):
    sha256: str
    processed_at: str


class GenerationRecord(BaseModel):
    generated_at: str
    conversations_analyzed: int
    output_path: str
    output_hash: str = ""
    content: str = ""
    confidence: list[RuleConfidence] = []
    min_confidence_written: ConfidenceLevel = "low"


class FeedbackEvent(BaseModel):
    recorded_at: str
    kind: Literal["accept", "reject", "edit"]
    summary: str = ""


class FeedbackRecord(BaseModel):
    events: list[FeedbackEvent] = []
    kept_rules: list[str] = []
    removed_rules: list[str] = []
    added_rules: list[str] = []


class CheckpointState(BaseModel):
    version: int = 3
    checkpoints: dict[str, dict[str, FileCheckpoint]] = {}
    generations: dict[str, list[GenerationRecord]] = {}
    feedback: dict[str, FeedbackRecord] = {}


# ---------------------------------------------------------------------------
# Group 2: JSONL transcript entries
# ---------------------------------------------------------------------------


class ContentBlock(BaseModel, extra="ignore"):
    type: str = ""
    text: str = ""


class TranscriptMessage(BaseModel, extra="ignore"):
    """The ``message`` object of a Cursor or Claude Code transcript line.

    Only ``role`` and ``content`` are consumed. Every other key (``usage``,
    ``stop_reason``, ``stop_sequence``, ``container``, ``model``, ...) is
    ignored so new or nullable host fields never invalidate the whole line.
    """

    role: str = ""
    content: list[ContentBlock | str] | str = []


class CursorEntry(BaseModel, extra="ignore"):
    role: str = ""
    message: TranscriptMessage = TranscriptMessage()


class ClaudeCodeEntry(BaseModel, extra="ignore"):
    type: str = ""
    message: TranscriptMessage | None = None
    isMeta: bool = False
    isCompactSummary: bool = False


class CodexPayload(BaseModel, extra="ignore"):
    """Nested payload used by current Codex rollout entries."""

    id: str | None = None
    session_id: str | None = None
    cwd: str | None = None
    type: str = ""
    role: str = ""
    content: list[ContentBlock | str] | str = []


class CodexEntry(BaseModel, extra="ignore"):
    """A legacy flat or current payload-wrapped Codex rollout entry."""

    id: str | None = None
    timestamp: str | None = None
    type: str = ""
    role: str = ""
    content: list[ContentBlock | str] | str = []
    payload: CodexPayload = CodexPayload()


class SessionIndexEntry(BaseModel, extra="ignore"):
    fullPath: str | None = None
    sessionId: str = ""


class SessionIndex(BaseModel, extra="ignore"):
    entries: list[SessionIndexEntry] = []


class OpenClawMessageMetadata(BaseModel, extra="ignore"):
    userId: str = ""
    platform: str = ""
    model: str = ""


class OpenClawEntry(BaseModel, extra="ignore"):
    id: str = ""
    parentId: str | None = None
    role: str = ""
    content: str = ""
    timestamp: float = 0.0
    metadata: OpenClawMessageMetadata = OpenClawMessageMetadata()


class OpenClawGatewaySessionsParams(BaseModel):
    """Read-only ``sessions.list`` parameters used by Vardoger."""

    limit: int
    offset: int
    archived: str = "all"
    includeGlobal: bool = True
    includeUnknown: bool = False


class OpenClawGatewaySession(BaseModel, extra="ignore"):
    """Session identity returned by the supported Gateway projection."""

    key: str
    sessionId: str = ""
    agentId: str = ""


class OpenClawGatewaySessionsResult(BaseModel, extra="ignore"):
    """Page returned by ``sessions.list``."""

    sessions: list[OpenClawGatewaySession] = []
    total: int | None = None


class OpenClawGatewayHistoryParams(BaseModel):
    """Read-only ``chat.history`` parameters used by Vardoger."""

    sessionKey: str
    agentId: str | None = None
    limit: int
    offset: int
    maxChars: int


class OpenClawGatewayHistoryMetadata(BaseModel, extra="ignore"):
    """Stable metadata projected onto a Gateway history row."""

    id: str = ""
    seq: int | None = None
    kind: str = ""
    truncated: bool = False


class OpenClawGatewayMessage(BaseModel, extra="ignore"):
    """Display-normalized history message returned by ``chat.history``."""

    role: str = ""
    content: list[ContentBlock | str] | str = ""
    openclaw: OpenClawGatewayHistoryMetadata = Field(
        default_factory=OpenClawGatewayHistoryMetadata,
        alias="__openclaw",
    )


class OpenClawGatewayHistoryResult(BaseModel, extra="ignore"):
    """Normal paginated response from ``chat.history``."""

    messages: list[OpenClawGatewayMessage] = []
    hasMore: bool = False
    nextOffset: int | None = None
    sessionId: str = ""


class OpenClawGatewayMessageGetParams(BaseModel):
    """Read-only ``chat.message.get`` parameters used to recover truncated rows."""

    sessionKey: str
    agentId: str | None = None
    sessionId: str | None = None
    messageId: str
    maxChars: int


class OpenClawGatewayMessageGetResult(BaseModel, extra="ignore"):
    """Response from ``chat.message.get``; ``message`` is absent unless ``ok``."""

    ok: bool = False
    message: OpenClawGatewayMessage | None = None
    unavailableReason: str = ""


class CopilotEntryData(BaseModel, extra="ignore"):
    """Payload carried by a Copilot CLI session entry."""

    content: str = ""


class CopilotEntry(BaseModel, extra="ignore"):
    """One line of a Copilot CLI session ``events.jsonl`` file.

    Each line wraps a ``type`` (``user.message``, ``assistant.message``,
    ``session.start``, ``session.info``, etc.) with a nested ``data`` object.
    Only message types carry content we want to analyze.
    """

    type: str = ""
    id: str = ""
    timestamp: str = ""
    parentId: str | None = None
    data: CopilotEntryData = CopilotEntryData()


class WindsurfEntry(BaseModel, extra="ignore"):
    """One line of a Windsurf cascade conversation JSONL file.

    Windsurf stores turns under ``~/.codeium/windsurf/`` with a per-workspace
    layout. Schemas have shifted across releases, so we parse defensively:
    only ``role`` and ``content`` are required, and ``content`` may be either
    a plain string or a list of content blocks (Anthropic/OpenAI-style).
    """

    role: str = ""
    content: list[ContentBlock | str] | str = ""
    timestamp: str | float | None = None


class ClineMessage(BaseModel, extra="ignore"):
    """One entry of Cline's ``api_conversation_history.json``.

    Cline persists Anthropic-format message arrays per task. ``content`` is
    either a plain string or a list of content blocks.
    """

    role: str = ""
    content: list[ContentBlock | str] | str = ""


class ClineConversation(BaseModel, extra="ignore"):
    """The top-level JSON array of a Cline task's api_conversation_history file."""

    messages: list[ClineMessage] = []


class ClineSessionMessage(BaseModel, extra="ignore"):
    """One stored message of a Cline 4.x ``<sessionId>.messages.json`` file.

    The v1 contract always writes ``content`` as a list of Anthropic-native
    blocks (``text``, ``thinking``, ``tool_use``, ``tool_result``, ...), but a
    plain string is accepted defensively.
    """

    id: str = ""
    role: str = ""
    content: list[ContentBlock | str] | str = []
    ts: int | None = None


class ClineSessionMessagesFile(BaseModel, extra="ignore"):
    """Top-level shape of a Cline 4.x session ``messages.json`` (contract v1)."""

    version: int | None = None
    agent: str | None = None
    sessionId: str | None = None
    messages: list[ClineSessionMessage] = []


class ClineSessionManifest(BaseModel, extra="ignore"):
    """The subset of a Cline 4.x ``<sessionId>.json`` manifest vardoger uses."""

    session_id: str | None = None
    cwd: str | None = None
    workspace_root: str | None = None


class AtifContentPart(BaseModel, extra="ignore"):
    """One text/image/audio part from an ATIF trajectory message."""

    type: str = ""
    text: str = ""


class AtifStep(BaseModel, extra="ignore"):
    """One user, agent, or system step in an exported ATIF trajectory."""

    step_id: int
    timestamp: str | None = None
    source: Literal["system", "user", "agent"]
    message: list[AtifContentPart] | str
    is_copied_context: bool = False


class AtifAgent(BaseModel, extra="ignore"):
    """Agent identity required by the ATIF interchange format."""

    name: str
    version: str


class AtifTrajectory(BaseModel, extra="ignore"):
    """Supported Devin CLI ``--export`` conversation representation."""

    schema_version: str
    session_id: str | None = None
    trajectory_id: str | None = None
    agent: AtifAgent
    steps: list[AtifStep]


class PiMessage(BaseModel, extra="ignore"):
    """The ``message`` (an ``AgentMessage``) of a pi session ``message`` entry.

    ``role`` is ``user``, ``assistant``, ``system``, ``toolResult``, or an
    extension-defined role. User content is a string or a list of text/image
    blocks; assistant content lists ``text``, ``thinking``, and ``toolCall``
    blocks. ``timestamp`` is Unix epoch milliseconds.
    """

    role: str = ""
    content: list[ContentBlock | str] | str = []
    timestamp: float | None = None


class PiSessionEntry(BaseModel, extra="ignore"):
    """One line of a pi session JSONL file (format version 3).

    The first line is the ``session`` header carrying ``id``, ``cwd``, and an
    optional ``parentSession`` path; every later entry has ``id``,
    ``parentId``, and an ISO-8601 ``timestamp``. Only ``message`` entries
    carry a ``message`` payload.
    """

    type: str = ""
    id: str | None = None
    parentId: str | None = None
    timestamp: str | None = None
    version: int | None = None
    cwd: str | None = None
    parentSession: str | None = None
    message: PiMessage | None = None


def _drop_invalid_items(value: object, handler: ValidatorFunctionWrapHandler) -> list[Any]:
    """Validate list items one by one, dropping items that do not fit the schema.

    VS Code's chat schema grows new response-part and request shapes between
    releases; one unexpected item must not discard a whole session.
    """
    if not isinstance(value, list):
        return []
    items: list[Any] = []
    for item in value:
        try:
            items.extend(handler([item]))
        except ValidationError:
            continue
    return items


_ItemT = TypeVar("_ItemT")

LenientList = Annotated[list[_ItemT], WrapValidator(_drop_invalid_items)]


class VSCodeMarkdownString(BaseModel, extra="ignore"):
    """VS Code ``IMarkdownString``; only the markdown source is used."""

    value: str = ""


class VSCodeInlineReference(BaseModel, extra="ignore"):
    """Target of an ``inlineReference`` response part (a symbol or a URI)."""

    name: str | None = None
    path: str | None = None
    fsPath: str | None = None


class VSCodeResponsePart(BaseModel, extra="ignore"):
    """One serialized part of a VS Code chat response.

    Plain markdown is stored as a bare ``IMarkdownString`` without ``kind``;
    other parts (tool invocations, edits, code-block URIs, ...) carry a
    ``kind`` discriminator.
    """

    kind: str | None = None
    value: str | None = None
    content: VSCodeMarkdownString | None = None
    inlineReference: VSCodeInlineReference | None = None


class VSCodeChatMessage(BaseModel, extra="ignore"):
    """The parsed user prompt of a VS Code chat request."""

    text: str = ""


class VSCodeChatRequest(BaseModel, extra="ignore"):
    """One request/response turn of a VS Code chat session (schema version 3)."""

    requestId: str | None = None
    message: VSCodeChatMessage | str = Field(default_factory=VSCodeChatMessage)
    response: LenientList[VSCodeResponsePart] = []
    timestamp: float | None = None
    modelId: str | None = None


class VSCodeChatSession(BaseModel, extra="ignore"):
    """A VS Code chat session file, a replayed ``.jsonl`` log, or a chat export.

    Exports written by "Chat: Export Chat..." contain ``requests`` but no
    ``sessionId`` or dates.
    """

    version: int | None = None
    sessionId: str | None = None
    creationDate: float | None = None
    lastMessageDate: float | None = None
    requests: LenientList[VSCodeChatRequest] = []


class VSCodeMutationEntry(BaseModel, extra="ignore"):
    """One line of a VS Code ``chatSessions/*.jsonl`` append-only mutation log.

    ``kind`` is 0 (initial snapshot in ``v``), 1 (set ``v`` at path ``k``),
    2 (push items ``v`` onto the array at ``k`` after truncating it to ``i``
    when given), or 3 (delete the property at ``k``).
    """

    kind: int
    k: list[str | int] = []
    v: Any = None
    i: int | None = None


class VSCodeWorkspace(BaseModel, extra="ignore"):
    """``workspaceStorage/<hash>/workspace.json``: the folder or workspace URI."""

    folder: str | None = None
    workspace: str | None = None


class OpenCodeSessionTime(BaseModel, extra="ignore"):
    """Millisecond timestamps on an OpenCode V2 ``Session.Info``."""

    created: int | float | None = None
    updated: int | float | None = None
    archived: int | float | None = None


class OpenCodeLocation(BaseModel, extra="ignore"):
    """Workspace location of an OpenCode V2 session."""

    directory: str = ""


class OpenCodeSessionInfo(BaseModel, extra="ignore"):
    """The subset of OpenCode V2 ``Session.Info`` that Vardoger uses."""

    id: str
    parentID: str | None = None
    time: OpenCodeSessionTime = Field(default_factory=OpenCodeSessionTime)
    location: OpenCodeLocation = Field(default_factory=OpenCodeLocation)


class OpenCodeSessionCursor(BaseModel, extra="ignore"):
    """Opaque pagination cursors returned by ``session.list``."""

    next: str | None = None
    previous: str | None = None


class OpenCodeSessionPage(BaseModel, extra="ignore"):
    """One page of ``session.list`` / ``GET /api/session`` (``SessionsResponse``)."""

    data: list[OpenCodeSessionInfo]
    cursor: OpenCodeSessionCursor = Field(default_factory=OpenCodeSessionCursor)


class OpenCodeMessageTime(BaseModel, extra="ignore"):
    """Creation time (milliseconds) of an exported OpenCode V2 message."""

    created: int | float | None = None


class OpenCodeContentPart(BaseModel, extra="ignore"):
    """One assistant content part: ``text``, ``reasoning``, or ``tool``."""

    type: str = ""
    text: str = ""


class OpenCodeMessage(BaseModel, extra="ignore"):
    """One exported OpenCode V2 message.

    Only ``user`` (plain ``text``) and ``assistant`` (``content`` parts)
    messages are consumed. Every other message type (system, synthetic,
    skill, shell, compaction, ...) is reduced to its ``type`` before
    validation so new or differently shaped variants never invalidate an
    entire export.
    """

    type: str = ""
    time: OpenCodeMessageTime = Field(default_factory=OpenCodeMessageTime)
    text: str = ""
    content: list[OpenCodeContentPart] = []

    @model_validator(mode="before")
    @classmethod
    def _reduce_unconsumed_types(cls, data: Any) -> Any:
        if isinstance(data, dict) and data.get("type") not in ("user", "assistant"):
            kind = data.get("type")
            return {"type": kind if isinstance(kind, str) else ""}
        return data


class OpenCodeSessionExport(BaseModel, extra="ignore"):
    """Output of ``opencode session export <id>`` (``SessionTransfer.Data``)."""

    info: OpenCodeSessionInfo
    messages: list[OpenCodeMessage] = []


# ---------------------------------------------------------------------------
# Group 3: Setup / config models
# ---------------------------------------------------------------------------


class McpServerConfig(BaseModel, extra="allow"):
    command: str
    args: list[str] = []
    env: dict[str, str] = {}


class VSCodeMcpServerDefinition(BaseModel):
    """Server definition accepted by VS Code's ``code --add-mcp <json>`` CLI."""

    name: str
    command: str
    args: list[str] = []
    env: dict[str, str] = {}


class CursorMcpConfig(BaseModel, extra="allow"):
    mcpServers: dict[str, McpServerConfig] = {}


class PluginAuthor(BaseModel):
    name: str


class ClaudePluginManifest(BaseModel):
    name: str
    description: str
    author: PluginAuthor
    version: str | None = None
    homepage: str | None = None
    repository: str | None = None
    license: str | None = None
    keywords: list[str] = []
    skills: str | None = None
    hooks: str | None = None


class CodexPluginInterface(BaseModel):
    displayName: str
    shortDescription: str
    longDescription: str
    developerName: str
    category: str = "Productivity"
    capabilities: list[str] = []
    websiteURL: str | None = None
    privacyPolicyURL: str | None = None
    termsOfServiceURL: str | None = None
    defaultPrompt: list[str] = []


class CodexPluginManifest(BaseModel):
    name: str
    version: str
    description: str
    author: PluginAuthor
    homepage: str | None = None
    repository: str | None = None
    license: str | None = None
    keywords: list[str] = []
    skills: str = "./skills/"
    interface: CodexPluginInterface | None = None


class MarketplacePluginSource(BaseModel):
    source: str
    path: str


class MarketplacePluginPolicy(BaseModel):
    installation: str = "AVAILABLE"
    authentication: str = "ON_INSTALL"


class MarketplacePlugin(BaseModel, extra="ignore"):
    name: str
    source: MarketplacePluginSource | None = None
    policy: MarketplacePluginPolicy | None = None
    category: str | None = None


class MarketplaceInterface(BaseModel):
    displayName: str


class PiSettings(BaseModel, extra="ignore"):
    """The subset of pi's ``<agent_dir>/settings.json`` Vardoger reads."""

    sessionDir: str | None = None


class CodexMarketplace(BaseModel, extra="allow"):
    name: str = "local"
    interface: MarketplaceInterface | None = None
    plugins: list[MarketplacePlugin] = []


# ---------------------------------------------------------------------------
# Group 4: Staleness reporting
# ---------------------------------------------------------------------------


class StalenessReport(BaseModel):
    platform: str
    is_stale: bool
    days_since_generation: int | None
    new_conversations: int
    changed_conversations: int
    reason: str


# ---------------------------------------------------------------------------
# Group 4b: Quality comparison (A/B before/after personalization)
# ---------------------------------------------------------------------------


class QualityMetrics(BaseModel):
    correction_rate: float
    pushback_length: float
    satisfaction_signal: float
    restart_rate: float
    emoji_rate: float
    sample_conversations: int
    sample_messages: int


class QualityComparison(BaseModel):
    platform: str
    cutoff: str | None
    before: QualityMetrics | None
    after: QualityMetrics | None
    delta_notes: list[str] = []
    caveats: list[str] = []


# ---------------------------------------------------------------------------
# Group 5: Hook output (Claude Code SessionStart)
# ---------------------------------------------------------------------------


class SessionStartContext(BaseModel):
    hookEventName: str = "SessionStart"
    additionalContext: str


class HookOutput(BaseModel):
    hookSpecificOutput: SessionStartContext
