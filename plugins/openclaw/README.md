# vardoger — OpenClaw integration

An OpenClaw skill that analyzes legacy JSONL or opt-in Gateway conversation
history and generates personalized instructions.

## Compatibility status (2026-12-21)

Audited against released Vardoger 0.4.0 and OpenClaw v2026.12.16; the fix
below ships in the upcoming 0.4.1 patch release. Full findings are in
[`HOST_COMPATIBILITY.md`](../../HOST_COMPATIBILITY.md#openclaw).

- **Works:** legacy JSONL history; the opt-in Gateway route, whose
  `sessions.list` / `chat.history` parameters and paging still match the
  current closed schemas; and the global skill in
  `~/.openclaw/skills/<name>/SKILL.md`.
- **Fixed in 0.4.1 — truncated rows:** 0.4.0 included history rows flagged
  `__openclaw.truncated` as partial text. 0.4.1 recovers the full message
  through `openclaw gateway call chat.message.get`, as the official UI does.
  If the Gateway refuses or the call fails, Vardoger keeps the partial text,
  logs a warning with counts only, and stops attempting recovery for the rest
  of the read.
- **Project scope:** OpenClaw reads `<project>/skills/` only when that
  directory is the agent workspace (default `~/.openclaw/workspace`), so a
  project-scoped write elsewhere is not loaded.
- **Native overlap:** high — `USER.md`, `MEMORY.md`, `memory
  session-backfill`, and memory import from Codex and Claude Code.
- **ClawHub:** the listing exposes 0.3.2 with a clean moderation verdict under
  MIT-0, and remains frozen by owner decision (see [Install](#install)).

## Current compatibility

OpenClaw 2.0 moved canonical sessions and transcripts to per-agent SQLite
databases. Vardoger never queries those private tables. Current history is read
only through the official `openclaw gateway call` CLI, using the read-only
`sessions.list` and `chat.history` RPCs, plus (since 0.4.1) `chat.message.get`
for rows that `chat.history` marks as truncated. All three need only the
`operator.read` scope. This route is opt-in and currently
requires a full read because Vardoger's file-hash checkpoints have not yet been
migrated to Gateway message anchors:

```bash
VARDOGER_OPENCLAW_GATEWAY=1 vardoger prepare --platform openclaw --full
```

Vardoger does not accept a Gateway URL, token, or password. The official CLI
resolves its own configured target and authentication. Without the opt-in flag,
Vardoger detects current SQLite and stops with an actionable error rather than
silently analyzing stale JSONL left after migration. Pre-2.0 JSONL remains
supported locally.

Generated `vardoger-personalization` skills remain valid: Vardoger writes the
required `name` and `description` YAML frontmatter. Generating one from current
history requires the explicit full Gateway workflow above.

For OpenClaw-only personalization, prefer OpenClaw's native
[`USER.md` and memory workflow](https://docs.openclaw.ai/concepts/memory).
OpenClaw already defines `USER.md` for stable preferences and working context,
keeps `MEMORY.md`, can backfill retained sessions into its native memory system
(`memory session-backfill`), and can import memory from Codex and Claude Code. Vardoger is
still useful for legacy OpenClaw installs; its strongest future role here is
likely importing preferences learned from other supported assistants.

References: [session storage](https://docs.openclaw.ai/reference/session-management-compaction/store),
[skill format](https://docs.openclaw.ai/tools/creating-skills),
[Gateway history access](https://docs.openclaw.ai/gateway/clients), and
[Gateway CLI calls](https://docs.openclaw.ai/cli/gateway/query).

## Prerequisites

- **Python 3.11+** and **pipx** — see [installation instructions](../../README.md#prerequisites) in the main README
- **OpenClaw** with its currently supported Node.js runtime — [github.com/OpenClaw/OpenClaw](https://github.com/OpenClaw/OpenClaw)

## Install

The direct setup path tracks the current PyPI release for legacy and Gateway
workflows:

```bash
pipx install vardoger
vardoger setup openclaw
```

This installs the vardoger analysis skill to `~/.openclaw/skills/vardoger/`. OpenClaw discovers it automatically on the next session.

Vardoger is also listed on
[ClawHub as `vardoger-analyze`](https://clawhub.ai/dstrupl/vardoger-analyze),
but the public listing exposes 0.3.2 (checked 2026-12-21; earlier notes
recorded 0.3.1 with status `Review`) with a clean moderation verdict and
mandatory MIT-0 terms. On 2026-09-27 the owner declined dual-licensing and
retained Apache-2.0, so the ClawHub route is intentionally frozen. Do not use
that listing for a new install or publish another version. The direct setup
above remains supported, and its Gateway runtime path passed disposable-profile
live acceptance on 2026-09-27.

## Usage

On a legacy JSONL installation, ask OpenClaw to "analyze my conversation
history" or "run the vardoger skill." On OpenClaw 2.0, explicitly opt in to
the full Gateway workflow above. For OpenClaw-only personalization, native
memory remains the simpler default.

### Where the personalization lands

- **Default — user-global scope:** writes to `~/.openclaw/skills/vardoger-personalization/SKILL.md`, which OpenClaw auto-discovers on every session.
- **Opt-in — project scope:** pass `project_path="<workspace root>"` (and `scope=project`) to land `<project>/skills/vardoger-personalization/SKILL.md`. OpenClaw loads it only when `<project>` is the agent workspace (default `~/.openclaw/workspace`). vardoger refuses to write project-scoped skills into a directory that doesn't look like a real project (it requires `.git`, a language manifest, `AGENTS.md`, or an existing `.cursor/` in the path or one of its ancestors). Without that check, an MCP server launched from `$HOME` would silently drop skills into a location OpenClaw would never read. Supply a real workspace root or drop the `project_path` argument to write user-globally.

## Uninstall

Remove the `~/.openclaw/skills/vardoger/` directory.
