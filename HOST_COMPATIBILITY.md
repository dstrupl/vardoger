# Host compatibility

Single source of truth for **whether each Vardoger integration still works
against the current host product**. Publication and listing state lives in
[`MARKETPLACE_STATUS.md`](./MARKETPLACE_STATUS.md); product direction lives in
[`PRD.md`](./PRD.md).

Last audited: **2026-12-21** against Vardoger **0.4.0**; statuses include the
fixes released the same day in **0.4.1** (Claude Code, Codex, Grok Build, and
Cline 4.x history; Windsurf → Devin routing; OpenClaw truncated-row
recovery). Version **0.5.0** adds Pi, GitHub Copilot in VS Code, and OpenCode V2.

Status vocabulary:

- **Valid** — matches current host docs/source and, where marked, local data.
- **Changed** — still works, but the host added or moved something we should
  follow.
- **Broken** — produces wrong or no results on current host versions.
- **Obsolete** — the host surface no longer exists or is no longer read.
- **Unverified** — documented, but not exercised on real data in this audit.

Evidence labels: *local* = verified on the maintainer's machine using
structure/counts only (never conversation content); *docs* = current official
documentation or upstream source on `main`.

## Summary

The published 0.5.1 wheel completed `vardoger setup` for all 11 platform
targets in isolated home directories on 2026-12-21. Clean profiles also
installed the 0.5.1 Claude Code, Codex, and Copilot CLI packages from the
repository and the Pi package from npm. The per-host notes below record
where history reads and host loading were exercised.

| Host (current name) | History read | Rules write | Skill / plugin / MCP | Overall |
| --- | --- | --- | --- | --- |
| Claude Code | Valid — fixed in 0.4.1 (0.4.0 dropped assistant turns) | Valid (`CLAUDE_CONFIG_DIR` honored since 0.4.1) | Valid | Works (0.4.1) |
| OpenAI Codex | Valid — host-injected text filtered since 0.4.1 | Valid (warns on `AGENTS.override.md` since 0.4.1) | Valid; manifest updated in 0.4.1 | Works (0.4.1) |
| Grok Build (formerly Cursor) | Valid — subagent transcripts skipped since 0.4.1 | Valid | Valid; marketplace renamed | Works (0.4.1) |
| GitHub Copilot CLI | Valid. Reads local legacy sessions and a native nested session created by CLI import | Valid | Valid | Works |
| Cline 4.x | Valid — v4 session store read since 0.4.1 | Valid (`.cline/rules/` for new projects since 0.4.1) | Valid (skill installed since 0.4.1) | Works (0.4.1) |
| Devin Local (Devin Desktop) | Valid (opt-in CLI `--export` only) | Valid | Valid | Works, narrow coverage |
| Legacy Windsurf / Cascade | **Obsolete** — Cascade removed 2026-09-08 (reader kept, deprecated) | Global routed to Devin `AGENTS.md` since 0.4.1; project rules still read by Devin | `setup windsurf` runs Devin setup since 0.4.1 | **Routed to Devin (0.4.1)** |
| OpenClaw | Valid (legacy JSONL + opt-in Gateway CLI; truncated rows recovered since 0.4.1) | Valid (project scope = agent workspace) | Valid; ClawHub frozen | Works |

Hosts added in **0.5.0** (verified 2026-12-21 on the
maintainer's machine with counts only):

| Host | History read | Rules write | Skill / plugin / MCP | Local evidence |
| --- | --- | --- | --- | --- |
| Pi 1.10.0 | `~/.pi/agent/sessions/**/*.jsonl` v3; user/assistant text only; fork copies deduplicated by `(id, timestamp)` against `parentSession` | `vardoger:pi` section in the first context file pi loads per directory (`AGENTS.md`, else an existing `CLAUDE.md`); warns on `AGENTS.override.md` | Skill `~/.pi/agent/skills/vardoger-analyze`, `/vardoger` prompt template; `pi mcp add` printed; [`vardoger-pi` 0.5.1](https://www.npmjs.com/package/vardoger-pi/v/0.5.1) installed from npm and loaded both commands in a clean profile | 4 conversations, 15 user / 21 assistant messages |
| GitHub Copilot in VS Code 1.146 | Local harness `workspaceStorage/*/chatSessions/*.json` + replayed `*.jsonl` (kinds 0–3), empty-window sessions, `~/.vardoger/imports/vscode/` exports. Default Copilot harness sessions live in `~/.copilot/session-state` and are read by `--platform copilot` (locally only empty placeholders) | Shares the Copilot CLI block (`~/.copilot/copilot-instructions.md`, `.github/copilot-instructions.md`) | Shared Copilot skill in `~/.copilot/skills/vardoger-analyze` with history source selection; `code --add-mcp` printed | 89 sessions, 304 user / 299 assistant messages, 7 projects |
| OpenCode V2 (CLI 2.6.6) | Opt-in `VARDOGER_OPENCODE_HISTORY=1`; `opencode api session.list` (the `get /api/session --param` form ignores params on 2.6.6) + `opencode session export`; top-level, non-archived only; keyed fingerprint checkpoints; database never opened | `vardoger:opencode` section in `~/.config/opencode/AGENTS.md` (warns about the `~/.claude/CLAUDE.md` fallback) or project `AGENTS.md` | Skill `~/.config/opencode/skills/vardoger-analyze`, `/vardoger` command; `opencode mcp add` printed | 2 top-level sessions (16 subagent children skipped), 16 user / 131 assistant messages |

The [VS Code skill reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference)
lists `~/.copilot/skills` for both harnesses. The shared skill selects the
history source before analysis. VS Code 1.146 omits the session ID from chat
exports, so a saved Local session and an export of that session can both
be counted. Remote (`vscode-remote://`) workspace support remains open.

OpenCode Desktop 2.6.6 on macOS ships a bundled CLI that Vardoger can use
when `opencode` is absent from `PATH`. A disposable OpenCode profile
discovered the skill and `/vardoger`. In a synthetic history run, Vardoger
skipped an ordinary child session and read a fork reported as a root.
Checkpoints skipped unchanged sessions with readable messages on the next run.
The MCP metadata call exported three candidate sessions, and a batch request
in the same process reused the results without another export. Separate CLI
metadata and batch invocations each exported the three candidates.

Hosts on the maintainer's
[December 2026 tool survey](https://dstrupl.github.io/coding-tools-and-models.html)
that are **not yet supported** (planned in [PRD Phase 8](./PRD.md#phase-8--host-coverage-refresh-2026-12-audit--)).
The local verification session focuses on installed hosts. Antigravity,
Junie/Air, Warp, and the `grok` terminal app are deferred until an install
is available for testing.

| Host | History source (feasibility) | Native instruction surface | Notes |
| --- | --- | --- | --- |
| Google Antigravity | `~/.gemini/antigravity{,-cli,-ide}/brain/<id>/.system_generated/logs/transcript.jsonl` — path documented, line format not | `~/.gemini/config/rules/*.md` (`trigger: always_on`), `.agents/rules/` | Needs a sample transcript before an adapter is written. |
| JetBrains Junie / Air | `${JUNIE_HOME:-~/.junie}/sessions/*/events.jsonl` — path documented, schema not | `~/.junie/AGENTS.md`, `.junie/AGENTS.md` / `.junie/rules/` | Air also keeps separate agent homes (`Air/.codex`, `Air/.junie`). |
| Warp | Undocumented SQLite, cloud-synced by default | `~/.agents/AGENTS.md`, project `AGENTS.md`/`WARP.md` | Rules + skill first; history later or never. |
| `grok` terminal app (Grok Build) | `$GROK_HOME` (`~/.grok`) — format undocumented; `grok export` is Markdown | `~/.grok` global rules, `.grok/rules/*.md`; also reads `.cursor/rules`, `.claude/rules` | First file-based global rules surface for former Cursor users. |

Already-partial coverage: a project `AGENTS.md` written by the Codex target is
read by Pi, OpenCode, Antigravity, Junie, Warp, and the VS Code Copilot
harness. Because several hosts share that file, targets added in 0.5.0 use
platform-qualified fence markers (`<!-- vardoger:pi:start -->`,
`<!-- vardoger:opencode:start -->`) instead of the shared
`<!-- vardoger:start -->` block, through the shared `FencedSection` helper.

## Per-host findings

### Claude Code

Local: Claude Code 2.1.345. Docs: [memory](https://code.claude.com/docs/en/memory.md),
[hooks](https://code.claude.com/docs/en/hooks.md).

| Point | Status | Evidence |
| --- | --- | --- |
| History `~/.claude/projects/<slug>/*.jsonl` | Valid — fixed in 0.4.1 | *local*: 0.4.0 parsed 2,105 user / **0 assistant** messages. Every assistant line failed `ClaudeCodeEntry` validation because `message` was typed `dict[str, list \| str]` while real lines carry `usage` (object) and `stop_sequence`/`container` (null); fixtures lacked those fields. 0.4.1 parses **5,406** assistant and **1,119** genuine user messages on the same data. |
| Host-injected user text | Valid — filtered since 0.4.1 | System reminders, task notifications, slash-command plumbing, skill bodies, compaction summaries, interruption notices, `isMeta`/`isCompactSummary` lines, and any text embedding Vardoger's own output are dropped. |
| `CLAUDE_CONFIG_DIR` | Valid — honored since 0.4.1 | History and user-global rules follow it. Since 2.1.347, setting it stops `~/.claude` instructions from loading, so 0.4.0 wrote rules nobody read. |
| Rules `~/.claude/rules/vardoger.md`, `.claude/rules/` | Valid | *docs* |
| Plugin, `SessionStart`/`startup` hook, custom marketplace | Valid | *local*: `claude plugin validate --strict` passes for the plugin and repo root. |
| Native overlap | High | Auto memory (on by default) and `/insights`. Vardoger's role: cross-project, reviewable, user-global rules. |

Fixed in 0.4.1: typed message model with `extra="ignore"`, realistic fixture,
`ClaudeCodeConfig.from_env()` for `CLAUDE_CONFIG_DIR`.

### OpenAI Codex

Local: Codex 0.172.0. Docs: [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md),
[plugins](https://developers.openai.com/plugins/build/plugins),
[memories](https://learn.chatgpt.com/docs/customization/memories).

| Point | Status | Evidence |
| --- | --- | --- |
| History `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` | Valid | *local*: 3,036 conversations, 32,457 user / 49,414 assistant messages. `thread_history_1.sqlite` is an index over rollouts, not a replacement. |
| Host-injected user text | Valid — filtered since 0.4.1 | *local*: in 0.4.0 ~4,600 "user" messages were host wrappers (`# AGENTS.md instructions`, `<environment_context>`, `<external_*>`, `<skill>`, `<turn_aborted>`, …) and 12 contained Vardoger's own block. 0.4.1 drops these and any text embedding Vardoger's output. |
| `CODEX_HOME`, `archived_sessions/` | Valid — read since 0.4.1 | Each conversation's project now comes from the rollout's `session_meta` `cwd`. |
| Rules `~/.codex/AGENTS.md`, project `AGENTS.md` | Valid | `AGENTS.override.md`, when present, replaces `AGENTS.md`; since 0.4.1 Vardoger warns when it hides the Vardoger section. 32 KiB default cap. |
| Plugin manifest | Valid — updated in 0.4.1 | OpenAI settings live under `extensions.com.openai` in root `plugin.json`, with `requires_local_executor: true` there and in the `.codex-plugin/plugin.json` fallback, as the Skills-only desktop listing requires; the submission builder rejects drift between the two. |
| Native overlap | High when Memories are enabled | Vardoger's role: distill into short, binding `AGENTS.md` rules. |

### Grok Build (formerly Cursor)

Cursor was renamed **Grok Build** on 2026-11-30
([announcement](https://grok.com/news/cursor-is-now-grok-build)); docs moved to
`docs.grok.com/build/`. Not installed locally, so nothing here is *local*.

| Point | Status | Evidence |
| --- | --- | --- |
| History `~/.cursor/projects/<slug>/agent-transcripts/**/*.jsonl` | Valid — fixed in 0.4.1 | *docs/forum* (2026-12). 0.4.0 picked up subagent transcripts at `agent-transcripts/<parent>/subagents/*.jsonl` as user conversations; 0.4.1 skips them and labels the target "Grok Build (formerly Cursor)". |
| Rules `.cursor/rules/vardoger.mdc` (`alwaysApply: true`) | Valid | [rules](https://docs.grok.com/build/agents-window/rules.md); plain `.md` is still ignored; User Rules remain UI-only. |
| MCP `~/.cursor/mcp.json`, plugin manifests | Valid | [mcp](https://docs.grok.com/build/agents-window/mcp.md), [plugins](https://docs.grok.com/build/agents-window/reference/plugins.md). |
| Marketplace | Changed (renamed) | "Grok Build Marketplace", still at `cursor.com/marketplace`; Vardoger listing still missing. |
| `grok` terminal app | Deferred | `$GROK_HOME` (`~/.grok`). Coverage awaits local verification. |

### GitHub Copilot CLI

Local: Copilot CLI 1.0.88 (latest 1.0.129). Docs:
[session data](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/chronicle),
[instructions](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions),
[plugins](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference).

| Point | Status | Evidence |
| --- | --- | --- |
| History `session-state/<id>/events.jsonl` + legacy flat JSONL | Valid (docs) | *local*: only two legacy flat files exist. |
| Rules `~/.copilot/copilot-instructions.md`, `.github/copilot-instructions.md` | Valid | Option: `~/.copilot/instructions/**/*.instructions.md` as a dedicated file. |
| Plugin + marketplace | Valid | Root Agent Plugins manifest takes precedence. |
| Native overlap | Highest | Copilot Memory, `/chronicle improve`, Dreaming (preview). Vardoger's role: local-only, user-global, cross-host. |
| Scope | — | Copilot CLI only. VS Code Copilot Chat history is not read (see table above). |

### Cline 4.x

Replit acquired Cline on **2026-12-16**; hosted sign-ups closed and credits end
2027-01-15. The Apache-2.0 extension and CLI continue with BYO keys
([notice](https://docs.cline.bot/joining-replit)). Not installed locally beyond
an empty `~/.cline/data`, so the 0.4.1 reader is verified against the upstream
contract and synthetic fixtures only.

| Point | Status | Evidence |
| --- | --- | --- |
| History | Valid — fixed in 0.4.1 | Cline 4.0 writes `~/.cline/data/sessions/<id>/<id>.messages.json` per [messages-contract-v1](https://github.com/cline/cline/blob/main/sdk/packages/core/docs/messages-contract-v1.md); 0.4.0 read only VS Code `globalStorage/saoudrizwan.claude-dev/tasks/`. 0.4.1 reads v4 sessions (subagent files ignored; project from the `<id>.json` manifest `workspace_root`/`cwd`), pre-SDK `~/.cline/data/tasks/<id>/api_conversation_history.json`, and legacy globalStorage tasks, deduplicated by id. It honors `CLINE_DIR`, `CLINE_DATA_DIR`, `CLINE_SESSION_DATA_DIR` and never reads the `~/.cline/data/db/sessions.db` index. |
| Global rules `~/Documents/Cline/Rules/vardoger.md` | Valid | Search order also includes `~/.cline/rules`, `~/Cline/Rules`, `~/.agents/AGENTS.md`. |
| Project rules `.cline/rules/vardoger.md` | Valid — default since 0.4.1 | Existing `.clinerules` file or directory layouts (deprecated by Cline) are kept when present. |
| Skills | Valid — since 0.4.1 | `vardoger setup cline` installs `~/.cline/skills/vardoger-analyze/SKILL.md` (Cline also scans `~/.agents/skills`). |
| Marketplace | Dormant | `cline/marketplace` had no merges since 2026-09-18. |

### Devin Local (Devin Desktop)

Docs: [commands](https://docs.devin.ai/cli/reference/commands),
[rules](https://docs.devin.ai/cli/extensibility/rules.md),
[customizations](https://docs.devin.ai/desktop/devin-local/customizations.md).

| Point | Status | Evidence |
| --- | --- | --- |
| History: opt-in `devin --export` ATIF under `~/.vardoger/imports/devin/` | Valid | No documented export exists for Desktop or past sessions, so most Desktop history is not collectable. |
| Rules `~/.config/devin/AGENTS.md`, `.devin/rules/vardoger.md` | Valid | New alternatives: `~/.devin/rules/*.md`, `~/.devin/global_rules.md`. |
| Skill `~/.config/devin/skills/`, plugins, MCP `~/.config/devin/mcp_config.json` | Valid | |
| Live acceptance | Account-gated | Unchanged; synthetic coverage only. |

### Legacy Windsurf / Cascade → Devin

Cascade was removed in Devin Desktop 3.9.19 (**2026-09-08**): it no longer
starts or opens Cascade conversations ([cascade](https://docs.devin.ai/desktop/cascade)).
`windsurf.com` redirects to `devin.ai`.

| Point | Status | Evidence |
| --- | --- | --- |
| History `~/.codeium/windsurf/**/*.jsonl` | **Obsolete** | No new data; real Cascade storage was likely protobuf, so this reader may never have matched. Kept in 0.4.1, but it logs a deprecation warning. |
| Global rules `~/.codeium/windsurf/memories/global_rules.md` | **Obsolete** | Not on Devin's [import list](https://docs.devin.ai/cli/reference/configuration/read-config-from.md). Since 0.4.1 global writes go to the Devin block in `~/.config/devin/AGENTS.md` (shared with `--platform devin`); a global clear also removes the old block here. |
| Project rules `.windsurf/rules/vardoger.md` | Valid — fixed in 0.4.1 | Still imported by Devin; carries `trigger: always_on` frontmatter since 0.4.1. |
| Skill, MCP under `~/.codeium/windsurf/` | Valid | Imported by Devin. Since 0.4.1 `vardoger setup windsurf` prints a deprecation notice and runs the Devin setup; it points out an old `~/.codeium/windsurf/skills/vardoger-analyze` skill (a duplicate under Devin) but deletes nothing. |

Decision (2026-12-21): migrate the `windsurf` target toward `devin` — done in
0.4.1. The `windsurf` slug stays accepted, labeled "legacy Windsurf (Cascade
removed; use devin)".

### OpenClaw

Very active (v2026.12.16 on 2026-12-19). Not installed locally.

| Point | Status | Evidence |
| --- | --- | --- |
| Gateway CLI `sessions.list` / `chat.history` params and paging | Valid | Closed schemas on `main` still accept every parameter Vardoger sends. |
| Truncated rows (`__openclaw.truncated`) | Valid — fixed in 0.4.1 | Recovered through `openclaw gateway call chat.message.get` (same `operator.read` scope), as the official UI does. On refusal or failure the partial text is kept with a counts-only warning, and recovery stops after the first failed call. |
| Global skill `~/.openclaw/skills/<name>/SKILL.md` | Valid | |
| Project scope `<project>/skills/` | Valid (documented in 0.4.1) | Only applies when that directory is the agent workspace (default `~/.openclaw/workspace`). |
| Native overlap | High | `USER.md`, `MEMORY.md`, `memory session-backfill`, memory import from Codex/Claude Code. |

## Positioning

Every supported host now ships some native memory or instruction-improvement
loop. Vardoger's durable differentiation is:

1. **Local-only analysis plumbing** — no backend, no telemetry.
2. **One reviewable profile across hosts** (the profile compiler).
3. **Short, binding, user-owned rules** rather than an opaque memory store.

Vardoger must also avoid feeding host-injected memory or its own prior output
back into analysis.
