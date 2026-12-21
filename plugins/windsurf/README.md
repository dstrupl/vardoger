# vardoger — Devin Desktop / legacy Windsurf integration

> **Deprecated — use the [Devin integration](../devin/README.md) instead.**
> Cascade was removed in Devin Desktop 3.9.19 on 2026-09-08: it no longer
> starts or opens Cascade conversations, and `windsurf.com` now redirects to
> `devin.ai`. On 2026-12-21 the decision was made to migrate the `windsurf`
> target toward `devin`. The `windsurf` platform still exists in Vardoger
> 0.4.0, but there is no new history for it to read and its global rules file
> is no longer loaded by any live agent. New installs should follow
> [`plugins/devin/`](../devin/README.md).

## Compatibility status (2026-12-21)

Audited against released Vardoger 0.4.0; full findings are in
[`HOST_COMPATIBILITY.md`](../../HOST_COMPATIBILITY.md#legacy-windsurf--cascade--devin).

- **Obsolete:** history under `~/.codeium/windsurf/` (Cascade produces no new
  data) and the global rules file
  `~/.codeium/windsurf/memories/global_rules.md`, which Devin does not import.
- **Still read by Devin:** project rules in `.windsurf/rules/*.md`, skills in
  `~/.codeium/windsurf/skills/`, and `~/.codeium/windsurf/mcp_config.json`.
- **Known gap:** Devin expects project rules to carry `trigger: always_on`;
  the 0.4.0 writer does not add it to `.windsurf/rules/vardoger.md`.
- **Migration:** use `vardoger setup devin` and `--platform devin`, documented
  in [`plugins/devin/README.md`](../devin/README.md).

## Background

This directory documents the integration originally built for
Windsurf, now named **Devin Desktop**. Vardoger 0.3.2 added support for the
legacy Cascade surfaces listed below. New Devin Desktop tabs default to Devin
Local, whose preferred `.devin/*` and `~/.config/devin/*` paths are handled by
the separate [first-class Devin integration](../devin/README.md); `windsurf`
remains the legacy compatibility name.

1. **Native skill** — `vardoger setup windsurf` installs
   `~/.codeium/windsurf/skills/vardoger-analyze/SKILL.md`, which Cascade can
   invoke automatically or as `@vardoger-analyze`.
2. **Personalization writer** — `vardoger analyze --platform windsurf` writes
   personalized rules to `~/.codeium/windsurf/memories/global_rules.md`
   (global; no longer read by any live agent) or
   `<project>/.windsurf/rules/vardoger.md` (project; still imported by Devin).
3. **MCP server** — vardoger also ships an MCP server (`vardoger mcp`) that
   Windsurf can talk to from Cascade.

The checked-in native package lives at `plugins/windsurf/skills/vardoger-analyze/`.
Windsurf also discovers project-scoped skills under `.windsurf/skills/` if a
team prefers to vendor it into a repository.

## Prerequisites

- **Python 3.11+** and **pipx** — see the main
  [installation instructions](../../README.md#prerequisites).
- **Devin Desktop** — [devin.ai](https://devin.ai/). Legacy Cascade mode, which
  the steps below were written for, was removed in Devin Desktop 3.9.19.

## Legacy install (kept for existing setups)

The steps below describe the legacy `windsurf` target. Prefer the
[Devin integration](../devin/README.md) for new installs.

### 1. Install the vardoger CLI, native skill, and rules path

```bash
pipx install --force 'git+https://github.com/dstrupl/vardoger.git@main'
vardoger setup windsurf
```

`vardoger setup windsurf` installs the native skill under
`~/.codeium/windsurf/skills/vardoger-analyze/` and prepares the global
`memories/` path. Running `vardoger analyze --platform windsurf` later writes
the personalization inside a `<!-- vardoger:start --> ... <!-- vardoger:end -->`
fenced section so existing rules you maintain by hand are preserved. Restart
Windsurf or start a new Cascade conversation after the first setup.

These paths were written for legacy Cascade, which no longer runs. Devin still
imports the skill and project rules, but not `memories/global_rules.md`. Use
`vardoger setup devin` and the explicit ATIF export flow documented in
[`plugins/devin/`](../devin/README.md) instead.

### 2. (Optional) Register vardoger as a Windsurf MCP server

If you want legacy Cascade to call into vardoger, add it to the legacy MCP
configuration:

**macOS / Linux:** `~/.codeium/windsurf/mcp_config.json`
**Windows:** `%USERPROFILE%\.codeium\windsurf\mcp_config.json`

```json
{
  "mcpServers": {
    "vardoger": {
      "command": "vardoger",
      "args": ["mcp"],
      "env": {
        "VARDOGER_MCP_PLATFORM": "windsurf"
      }
    }
  }
}
```

The `VARDOGER_MCP_PLATFORM=windsurf` environment variable tells vardoger's
MCP server to default to your Windsurf history and rules locations rather
than Cursor's.

If the file already exists, merge the `"vardoger"` entry into the existing
`"mcpServers"` object rather than overwriting the file. Devin still imports
this legacy file, but with `VARDOGER_MCP_PLATFORM=windsurf` the server targets
the obsolete Windsurf history and global rules.

Devin Local natively uses `~/.config/devin/mcp_config.json` and its own
`vardoger setup devin` flow, which is the recommended replacement.

## Usage

- `vardoger analyze --platform windsurf --scope global` — writes personalization
  to `~/.codeium/windsurf/memories/global_rules.md`.
- `vardoger analyze --platform windsurf --scope project` — writes personalization
  to `<project>/.windsurf/rules/vardoger.md`.

Cascade, which used to run `@vardoger-analyze` or the MCP server against
Windsurf history, no longer exists, and no new Cascade conversations are
recorded. Real Cascade storage was likely not the JSONL this reader expects, so
older history may not be found either.

### Where the personalization lands

- **Default — user-global scope:** writes/updates the fenced `<!-- vardoger:start --> ... <!-- vardoger:end -->` block inside `~/.codeium/windsurf/memories/global_rules.md`. Cascade used to auto-load this file for every workspace; since Cascade's removal no live agent reads it, so use the Devin target for global rules.
- **Opt-in — project scope:** pass `project_path="<workspace root>"` (and `scope=project`) to land `<project>/.windsurf/rules/vardoger.md`. vardoger refuses to write project-scoped rules into a directory that doesn't look like a real project (it requires `.git`, a language manifest, `AGENTS.md`, or an existing `.cursor/` in the path or one of its ancestors). Without that check, an MCP server launched from `$HOME` would silently drop rules under `~/.windsurf/rules/vardoger.md`, which Windsurf never reads as project scope. Supply a real workspace root or drop the `project_path` argument to write user-globally.

## Uninstall

- Remove the fenced `<!-- vardoger:start --> ... <!-- vardoger:end -->` section
  from `global_rules.md` and any `.windsurf/rules/vardoger.md` files.
- Remove `~/.codeium/windsurf/skills/vardoger-analyze/`.
- Remove the `"vardoger"` entry from `mcp_config.json` if you added one.
- `pipx uninstall vardoger` to drop the CLI.
