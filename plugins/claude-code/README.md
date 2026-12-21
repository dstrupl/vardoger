# vardoger — Claude Code Plugin

A Claude Code plugin that analyzes your conversation history and generates personalized rules.

## Prerequisites

- **Python 3.11+** and **pipx** — see [installation instructions](../../README.md#prerequisites) in the main README
- **Claude Code CLI** (`claude`) — [docs.anthropic.com/en/docs/claude-code](https://docs.anthropic.com/en/docs/claude-code/overview)

## Compatibility status (2026-12-21)

The 0.4.1 patch addressed the issues found in the Vardoger 0.4.0 audit.
The fixes are included in 0.5.0. See
[`HOST_COMPATIBILITY.md`](../../HOST_COMPATIBILITY.md#claude-code).

- **Fixed in 0.4.1 — assistant messages:** 0.4.0 dropped every assistant
  message while parsing `~/.claude/projects/<slug>/*.jsonl`, because current
  Claude Code lines carry fields its parser rejected. 0.4.1 parses them again
  (on the maintainer's data: 0 → 5,406 assistant messages). Upgrade to 0.5.0
  and re-run the analysis with `--full` if a 0.4.0 run only saw your own
  turns.
- **Fixed in 0.4.1 — host-injected turns:** system reminders, task
  notifications, slash-command plumbing, skill bodies, compaction summaries,
  interruption notices, meta lines, and any text that embeds Vardoger's own
  output are no longer treated as your messages (2,105 → 1,119 genuine user
  messages on the same data).
- **Since 0.4.1 — `CLAUDE_CONFIG_DIR`:** when set, Vardoger reads history from
  `$CLAUDE_CONFIG_DIR/projects/` and writes user-global rules to
  `$CLAUDE_CONFIG_DIR/rules/vardoger.md`. Since Claude Code 2.1.347, setting
  that variable stops `~/.claude` instructions from loading, so 0.4.0's rules
  were not read in that setup.
- **Works:** rules in `~/.claude/rules/vardoger.md` and
  `<project>/.claude/rules/vardoger.md`, the plugin, its `SessionStart` hook,
  and the custom marketplace (`claude plugin validate --strict` passes).
- **Catalog:** the community catalog still pins Vardoger 0.3.2 (commit
  `f813e9c`). The custom marketplace carries the 0.5.1 plugin.

## Install from the Claude Code community catalog (recommended)

```bash
pipx install vardoger
claude plugin marketplace add anthropics/claude-plugins-community
claude plugin install vardoger@claude-community
```

The catalog entry is public and installable, but it still pins the 0.3.2
plugin package (commit `f813e9c`). The separate `pipx` command installs
the current CLI for the bundled skill. Use the Vardoger marketplace below
for the 0.5.1 plugin package.

## Direct setup fallback

```bash
pipx install vardoger
vardoger setup claude-code
```

This creates the plugin directory at `~/.vardoger/plugins/claude-code/` and prints the activation command.

## Install from the vardoger marketplace

vardoger also ships a self-hosted Claude Code marketplace manifest at [`.claude-plugin/marketplace.json`](../../.claude-plugin/marketplace.json) in the repo root. From inside Claude Code:

```
/plugin marketplace add dstrupl/vardoger
/plugin install vardoger@vardoger
```

The first command registers this repo as a marketplace source; the second installs the plugin from it. You still need `pipx install vardoger` on your `$PATH` so the skill's CLI is available at runtime.

## Local Development Install

If you're developing vardoger from source, you can point Claude Code at the repo's plugin directory instead:

```bash
claude --plugin-dir /path/to/vardoger/plugins/claude-code
```

Make sure you have run `uv sync` ([install uv](https://docs.astral.sh/uv/getting-started/installation/)) in the vardoger repo root first so the CLI is available.

## Relationship to Claude Code's built-in memory

Claude Code's auto memory is on by default and writes per-project memory files to `~/.claude/projects/<encoded-path>/memory/` during a session; `/insights` offers another native view of past sessions. That overlap is high, so vardoger's role is narrower: cross-project, reviewable, user-global rules. It is complementary to auto memory, not a replacement:

- **Memory** is captured live, in one session at a time — it reflects whatever Claude noticed in the moment.
- **vardoger** reads your full on-disk session history in batches and extracts durable, cross-project behavioral preferences that are hard to see from any single conversation.

The two stay out of each other's way: vardoger discovers sessions via a non-recursive `*.jsonl` glob on each project directory and writes its output to `~/.claude/rules/vardoger.md` (or `<project>/.claude/rules/vardoger.md`), so it never reads from or writes to the `memory/` tree. Its synthesis prompt also drops repository facts, task state, and other episodic context that belongs in auto memory. Both layers are loaded side-by-side.

Typical reasons to keep running vardoger alongside memory:

- **Backfill** — memory only grows from the point you enabled it; vardoger mines the history that already exists on disk.
- **Cross-session aggregation** — patterns that only emerge across many conversations (not a single correction).
- **Global scope** — vardoger's default writes user-globally to `~/.claude/rules/vardoger.md`, so preferences apply across all projects. Memory is per-project.
- **Reviewable output** — one consolidated rules file you can read, edit, or diff, versus many small memory files accumulating silently.

## Usage

Once loaded, ask Claude Code to "analyze my conversation history" or "run the vardoger skill."

### Where the personalization lands

- **Default — user-global scope:** writes to `~/.claude/rules/vardoger.md` (or `$CLAUDE_CONFIG_DIR/rules/vardoger.md` when that variable is set, since 0.4.1), which Claude Code auto-loads on every session.
- **Opt-in — project scope:** pass `project_path="<workspace root>"` (and `scope=project`) to land `<project>/.claude/rules/vardoger.md`. vardoger refuses to write project-scoped rules into a directory that doesn't look like a real project (it requires `.git`, a language manifest, `AGENTS.md`, or an existing `.cursor/` in the path or one of its ancestors). This is intentional — without the check, an MCP server launched from `$HOME` would silently drop rules in a location Claude Code would never load. Supply a real workspace root or drop the `project_path` argument to write user-globally.

## Uninstall

Uninstall vardoger through Claude Code's plugin UI or CLI if you used a
marketplace. If you used `--plugin-dir`, simply stop passing that option.
Remove `~/.claude/rules/vardoger.md` separately if you also want to delete the
generated personalization.
