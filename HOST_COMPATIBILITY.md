# Host compatibility

Single source of truth for **whether each Vardoger integration still works
against the current host product**. Publication and listing state lives in
[`MARKETPLACE_STATUS.md`](./MARKETPLACE_STATUS.md); product direction lives in
[`PRD.md`](./PRD.md).

Last audited: **2026-12-21** against released Vardoger **0.4.0**.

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

| Host (current name) | History read | Rules write | Skill / plugin / MCP | Overall |
| --- | --- | --- | --- | --- |
| Claude Code | **Broken** — assistant turns dropped | Valid (gap with `CLAUDE_CONFIG_DIR`) | Valid | **Broken until 0.4.1** |
| OpenAI Codex | Valid, quality issue (host-injected text) | Valid (gap with `AGENTS.override.md`) | Valid; manifest layout changed | Works, needs fixes |
| Grok Build (formerly Cursor) | Valid, quality issue (subagent transcripts) | Valid | Valid; marketplace renamed | Works, needs fixes |
| GitHub Copilot CLI | Valid (docs); only legacy flat files locally | Valid | Valid | Works |
| Cline 4.x | **Broken** — v4 session store not read | Valid (project dir deprecated) | Changed (skills now supported) | **Broken until 0.4.1** |
| Devin Local (Devin Desktop) | Valid (opt-in CLI `--export` only) | Valid | Valid | Works, narrow coverage |
| Legacy Windsurf / Cascade | **Obsolete** — Cascade removed 2026-09-08 | Global file obsolete; project rules still read by Devin | Valid via Devin import | **Migrating to Devin** |
| OpenClaw | Valid (legacy JSONL + opt-in Gateway CLI) | Valid (project scope = agent workspace) | Valid; ClawHub frozen | Works |

Hosts on the maintainer's
[December 2026 tool survey](https://dstrupl.github.io/coding-tools-and-models.html)
that are **not yet supported** (planned in [PRD Phase 8](./PRD.md#phase-8--host-coverage-refresh-2026-12-audit--)):

| Host | History source (feasibility) | Native instruction surface | Notes |
| --- | --- | --- | --- |
| Pi | `~/.pi/agent/sessions/**/*.jsonl` — documented, versioned (v3) | `~/.pi/agent/AGENTS.md`, project `AGENTS.md` | Skills (`~/.pi/agent/skills`), built-in MCP, pi packages. Easiest new host. |
| GitHub Copilot in VS Code | Copilot harness → `~/.copilot/session-state` (unconfirmed); Local harness `workspaceStorage/*/chatSessions/*.json[l]` (undocumented, removed 2027-02); "Export Chat" JSON (documented) | Same files the Copilot CLI writer already uses | Rules already reach VS Code's Copilot harness today; history does not. |
| OpenCode (V2) | Private SQLite (also stores credentials) — **never read directly**; use `opencode session export` + `opencode api get /api/session` | `~/.config/opencode/AGENTS.md`, project `AGENTS.md` | Requires key/fingerprint checkpoints. Global `AGENTS.md` disables OpenCode's `~/.claude/CLAUDE.md` fallback. |
| Google Antigravity | `~/.gemini/antigravity{,-cli,-ide}/brain/<id>/.system_generated/logs/transcript.jsonl` — path documented, line format not | `~/.gemini/config/rules/*.md` (`trigger: always_on`), `.agents/rules/` | Needs a sample transcript before an adapter is written. |
| JetBrains Junie / Air | `${JUNIE_HOME:-~/.junie}/sessions/*/events.jsonl` — path documented, schema not | `~/.junie/AGENTS.md`, `.junie/AGENTS.md` / `.junie/rules/` | Air also keeps separate agent homes (`Air/.codex`, `Air/.junie`). |
| Warp | Undocumented SQLite, cloud-synced by default | `~/.agents/AGENTS.md`, project `AGENTS.md`/`WARP.md` | Rules + skill first; history later or never. |
| `grok` terminal app (Grok Build) | `$GROK_HOME` (`~/.grok`) — format undocumented; `grok export` is Markdown | `~/.grok` global rules, `.grok/rules/*.md`; also reads `.cursor/rules`, `.claude/rules` | First file-based global rules surface for former Cursor users. |

Already-partial coverage: a project `AGENTS.md` written by the Codex target is
read by Pi, OpenCode, Antigravity, Junie, Warp, and the VS Code Copilot
harness. Because several hosts share that file, new targets must use
platform-qualified fence markers instead of the shared
`<!-- vardoger:start -->` block.

## Per-host findings

### Claude Code

Local: Claude Code 2.1.345. Docs: [memory](https://code.claude.com/docs/en/memory.md),
[hooks](https://code.claude.com/docs/en/hooks.md).

| Point | Status | Evidence |
| --- | --- | --- |
| History `~/.claude/projects/<slug>/*.jsonl` | **Broken** | *local*: 2,105 user / **0 assistant** messages parsed. Every assistant line fails `ClaudeCodeEntry` validation because `message` is typed `dict[str, list \| str]` while real lines carry `usage` (object) and `stop_sequence`/`container` (null). Fixtures lacked those fields, so tests never caught it. |
| `CLAUDE_CONFIG_DIR` | Changed | Not honored. Since 2.1.347, setting it stops `~/.claude` instructions from loading, so Vardoger would write rules nobody reads. |
| Rules `~/.claude/rules/vardoger.md`, `.claude/rules/` | Valid | *docs* |
| Plugin, `SessionStart`/`startup` hook, custom marketplace | Valid | *local*: `claude plugin validate --strict` passes for the plugin and repo root. |
| Native overlap | High | Auto memory (on by default) and `/insights`. Vardoger's role: cross-project, reviewable, user-global rules. |

Fix: typed `ClaudeCodeMessage` with `extra="ignore"`, realistic fixture,
`ClaudeCodeConfig.from_env()` for `CLAUDE_CONFIG_DIR`.

### OpenAI Codex

Local: Codex 0.172.0. Docs: [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md),
[plugins](https://developers.openai.com/plugins/build/plugins),
[memories](https://learn.chatgpt.com/docs/customization/memories).

| Point | Status | Evidence |
| --- | --- | --- |
| History `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` | Valid | *local*: 3,036 conversations, 32,457 user / 49,414 assistant messages. `thread_history_1.sqlite` is an index over rollouts, not a replacement. |
| Host-injected user text | **Quality issue** | *local*: ~4,600 "user" messages are host wrappers (`# AGENTS.md instructions`, `<environment_context>`, …); 12 contain Vardoger's own block, so Vardoger re-reads its own output. |
| `CODEX_HOME`, `archived_sessions/` | Changed | Neither is read. |
| Rules `~/.codex/AGENTS.md`, project `AGENTS.md` | Valid | `AGENTS.override.md`, when present, replaces `AGENTS.md`; 32 KiB default cap. |
| Plugin manifest | Changed | OpenAI settings now belong under `extensions.com.openai` in root `plugin.json`; `.codex-plugin/plugin.json` is a fallback. Skills-only directory listings that need local execution must set `requires_local_executor: true`. |
| Native overlap | High when Memories are enabled | Vardoger's role: distill into short, binding `AGENTS.md` rules. |

### Grok Build (formerly Cursor)

Cursor was renamed **Grok Build** on 2026-11-30
([announcement](https://grok.com/news/cursor-is-now-grok-build)); docs moved to
`docs.grok.com/build/`. Not installed locally, so nothing here is *local*.

| Point | Status | Evidence |
| --- | --- | --- |
| History `~/.cursor/projects/<slug>/agent-transcripts/**/*.jsonl` | Valid, quality issue | *docs/forum* (2026-12). Subagent transcripts at `agent-transcripts/<parent>/subagents/*.jsonl` are picked up as user conversations. |
| Rules `.cursor/rules/vardoger.mdc` (`alwaysApply: true`) | Valid | [rules](https://docs.grok.com/build/agents-window/rules.md); plain `.md` is still ignored; User Rules remain UI-only. |
| MCP `~/.cursor/mcp.json`, plugin manifests | Valid | [mcp](https://docs.grok.com/build/agents-window/mcp.md), [plugins](https://docs.grok.com/build/agents-window/reference/plugins.md). |
| Marketplace | Changed (renamed) | "Grok Build Marketplace", still at `cursor.com/marketplace`; Vardoger listing still missing. |
| `grok` terminal app | Not covered | `$GROK_HOME` (`~/.grok`); has dynamic memory on by default. |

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
an empty `~/.cline/data`.

| Point | Status | Evidence |
| --- | --- | --- |
| History | **Broken** | Cline 4.0 writes `~/.cline/data/sessions/<id>/<id>.messages.json` (index `~/.cline/data/db/sessions.db`; overrides `CLINE_DIR`, `CLINE_DATA_DIR`, `CLINE_SESSION_DATA_DIR`) per [messages-contract-v1](https://github.com/cline/cline/blob/main/sdk/packages/core/docs/messages-contract-v1.md). Vardoger reads only VS Code `globalStorage/saoudrizwan.claude-dev/tasks/` (pre-v4) and misses `~/.cline/data/tasks/`. |
| Global rules `~/Documents/Cline/Rules/vardoger.md` | Valid | Search order also includes `~/.cline/rules`, `~/Cline/Rules`, `~/.agents/AGENTS.md`. |
| Project rules `.clinerules` | Valid, deprecated | Current location is `.cline/rules/`. |
| Skills | Changed | `~/.cline/skills`, `~/.agents/skills`; Vardoger installs none yet. |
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
| History `~/.codeium/windsurf/**/*.jsonl` | **Obsolete** | No new data; real Cascade storage was likely protobuf, so this reader may never have matched. |
| Global rules `~/.codeium/windsurf/memories/global_rules.md` | **Obsolete** | Not on Devin's [import list](https://docs.devin.ai/cli/reference/configuration/read-config-from.md). |
| Project rules `.windsurf/rules/vardoger.md` | Valid | Still imported by Devin; should carry `trigger: always_on`. |
| Skill, MCP under `~/.codeium/windsurf/` | Valid | Imported by Devin. |

Decision (2026-12-21): migrate the `windsurf` target toward `devin`.

### OpenClaw

Very active (v2026.12.16 on 2026-12-19). Not installed locally.

| Point | Status | Evidence |
| --- | --- | --- |
| Gateway CLI `sessions.list` / `chat.history` params and paging | Valid | Closed schemas on `main` still accept every parameter Vardoger sends. |
| Truncated rows (`__openclaw.truncated`) | Gap | Included silently as partial text; official UI recovers them via `chat.message.get`. |
| Global skill `~/.openclaw/skills/<name>/SKILL.md` | Valid | |
| Project scope `<project>/skills/` | Changed meaning | Only applies when that directory is the agent workspace (default `~/.openclaw/workspace`). |
| Native overlap | High | `USER.md`, `MEMORY.md`, `memory session-backfill`, memory import from Codex/Claude Code. |

## Positioning

Every supported host now ships some native memory or instruction-improvement
loop. Vardoger's durable differentiation is:

1. **Local-only analysis plumbing** — no backend, no telemetry.
2. **One reviewable profile across hosts** (the profile compiler).
3. **Short, binding, user-owned rules** rather than an opaque memory store.

Vardoger must also avoid feeding host-injected memory or its own prior output
back into analysis.
