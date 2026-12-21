# vardoger — Devin Desktop / legacy Windsurf integration

> **Deprecated — use the [Devin integration](../devin/README.md) instead.**
> Cascade was removed in Devin Desktop 3.9.19 on 2026-09-08: it no longer
> starts or opens Cascade conversations, and `windsurf.com` now redirects to
> `devin.ai`. On 2026-12-21 the decision was made to migrate the `windsurf`
> target toward `devin`, and since Vardoger 0.4.1 the `windsurf` slug routes to
> Devin Local. It is still accepted for backward compatibility and is labeled
> "legacy Windsurf (Cascade removed; use devin)". New installs should follow
> [`plugins/devin/`](../devin/README.md).

## Compatibility status (2026-12-21)

Audited against released Vardoger 0.4.0; the routing below ships in the
upcoming 0.4.1 patch release. Full findings are in
[`HOST_COMPATIBILITY.md`](../../HOST_COMPATIBILITY.md#legacy-windsurf--cascade--devin).

- **Obsolete:** history under `~/.codeium/windsurf/` (Cascade produces no new
  data) and the global rules file
  `~/.codeium/windsurf/memories/global_rules.md`, which Devin does not import.
- **Since 0.4.1 — setup:** `vardoger setup windsurf` prints a deprecation
  notice and runs `vardoger setup devin`. It no longer installs the Windsurf
  skill or prepares `global_rules.md`. If it finds files from an earlier
  setup, it tells you about them but deletes nothing (see
  [Clean up files from 0.4.0 and earlier](#clean-up-files-from-040-and-earlier)).
- **Since 0.4.1 — global rules:** `--platform windsurf --scope global` writes
  the Devin block in `~/.config/devin/AGENTS.md`, which Devin Local loads.
- **Since 0.4.1 — project rules:** `.windsurf/rules/vardoger.md` stays where it
  was (Devin still imports `.windsurf/rules/*.md`) and now carries
  `trigger: always_on` frontmatter.
- **Since 0.4.1 — history:** the Windsurf reader is kept for leftover
  transcripts but logs a deprecation warning.
- **Still read by Devin:** project rules in `.windsurf/rules/*.md`, skills in
  `~/.codeium/windsurf/skills/`, and `~/.codeium/windsurf/mcp_config.json`.
- **Migration:** use `vardoger setup devin` and `--platform devin`, documented
  in [`plugins/devin/README.md`](../devin/README.md).

## Background

This directory documents the integration originally built for
Windsurf, now named **Devin Desktop**. Vardoger 0.3.2 added support for the
legacy Cascade surfaces, and 0.4.0 still targeted them: a native skill in
`~/.codeium/windsurf/skills/vardoger-analyze/`, a fenced block in
`~/.codeium/windsurf/memories/global_rules.md`, project rules in
`.windsurf/rules/vardoger.md`, and an MCP server configured with
`VARDOGER_MCP_PLATFORM=windsurf`.

New Devin Desktop tabs default to Devin Local, whose preferred `.devin/*` and
`~/.config/devin/*` paths are handled by the separate
[first-class Devin integration](../devin/README.md). Since 0.4.1 the
`windsurf` target is only a compatibility alias:

1. **Setup** — `vardoger setup windsurf` runs the Devin setup (Devin skill,
   ATIF import directory, and `~/.config/devin/AGENTS.md`).
2. **Personalization writer** — `vardoger analyze --platform windsurf` writes
   global rules to the Devin block in `~/.config/devin/AGENTS.md`, or project
   rules to `<project>/.windsurf/rules/vardoger.md`.
3. **MCP server** — `VARDOGER_MCP_PLATFORM=windsurf` still works, but writes
   follow the same routing and responses include the deprecation notice.

The checked-in native package at `plugins/windsurf/skills/vardoger-analyze/`
is kept for existing vendored copies; `vardoger setup windsurf` no longer
installs it.

## Prerequisites

- **Python 3.11+** and **pipx** — see the main
  [installation instructions](../../README.md#prerequisites).
- **Devin Desktop** — [devin.ai](https://devin.ai/). Legacy Cascade mode was
  removed in Devin Desktop 3.9.19.

## Setup (0.4.1 and later)

```bash
pipx install vardoger
vardoger setup windsurf   # same as `vardoger setup devin`, plus a deprecation notice
```

Prefer running `vardoger setup devin` directly and using `--platform devin`.
The `windsurf` slug remains for scripts and MCP configurations written for
earlier releases.

### Shared global block

`--platform windsurf` and `--platform devin` write the **same** fenced
`<!-- vardoger:start --> ... <!-- vardoger:end -->` block in
`~/.config/devin/AGENTS.md`. Consequences:

- A global write with either slug replaces the block written by the other.
- `vardoger feedback reject --platform windsurf` with no earlier `windsurf`
  generation to restore removes that shared block, including one written with
  `--platform devin`.
- Clearing the `windsurf` global personalization removes the shared Devin
  block and also any obsolete block left in
  `~/.codeium/windsurf/memories/global_rules.md`.

Pick one slug — preferably `devin` — and use it consistently.

### (Optional) Legacy MCP configuration

An existing entry in `~/.codeium/windsurf/mcp_config.json` (Windows:
`%USERPROFILE%\.codeium\windsurf\mcp_config.json`) with
`VARDOGER_MCP_PLATFORM=windsurf` keeps working because Devin still imports
that file, but the recommended replacement is Devin Local's native
`~/.config/devin/mcp_config.json` with `VARDOGER_MCP_PLATFORM=devin`, as
described in the [Devin integration](../devin/README.md#optional-manual-mcp-registration).

## Usage

- `vardoger analyze --platform windsurf --scope global` — writes
  personalization to the Devin block in `~/.config/devin/AGENTS.md` (since
  0.4.1; 0.4.0 wrote `~/.codeium/windsurf/memories/global_rules.md`).
- `vardoger analyze --platform windsurf --scope project` — writes
  personalization to `<project>/.windsurf/rules/vardoger.md` with
  `trigger: always_on`.

Cascade no longer exists and records no new conversations. Real Cascade
storage was likely not the JSONL this reader expects, so older history may not
be found either; for current history, use Devin's explicit `--export` flow.

### Where the personalization lands

- **Default — user-global scope:** writes/updates the fenced `<!-- vardoger:start --> ... <!-- vardoger:end -->` block inside `~/.config/devin/AGENTS.md`, shared with `--platform devin` (see [Shared global block](#shared-global-block)). For edit detection, Vardoger still reads an old block from `~/.codeium/windsurf/memories/global_rules.md` when the Devin file has none.
- **Opt-in — project scope:** pass `project_path="<workspace root>"` (and `scope=project`) to land `<project>/.windsurf/rules/vardoger.md`. vardoger refuses to write project-scoped rules into a directory that doesn't look like a real project (it requires `.git`, a language manifest, `AGENTS.md`, or an existing `.cursor/` in the path or one of its ancestors). Without that check, an MCP server launched from `$HOME` would silently drop rules under `~/.windsurf/rules/vardoger.md`, which is never read as project scope. Supply a real workspace root or drop the `project_path` argument to write user-globally.

## Clean up files from 0.4.0 and earlier

Vardoger never deletes these for you; `vardoger setup windsurf` only points
them out.

- **Old global rules block:** remove the fenced
  `<!-- vardoger:start --> ... <!-- vardoger:end -->` section from
  `~/.codeium/windsurf/memories/global_rules.md` (delete the file if nothing
  else remains). Devin Local does not read this file. Clearing the `windsurf`
  global personalization also removes it, but that clears the shared Devin
  block too.
- **Old Windsurf skill:** remove
  `~/.codeium/windsurf/skills/vardoger-analyze/`. Devin Local imports it
  alongside the Devin skill installed by `vardoger setup devin`, which leaves
  you with a duplicate skill.

## Uninstall

- Remove the fenced `<!-- vardoger:start --> ... <!-- vardoger:end -->` section
  from `~/.config/devin/AGENTS.md` (shared with the Devin target) and, if
  present, from `~/.codeium/windsurf/memories/global_rules.md`.
- Remove any `.windsurf/rules/vardoger.md` files.
- Remove `~/.codeium/windsurf/skills/vardoger-analyze/` if an earlier setup
  installed it, and the Devin skill and import directory described in the
  [Devin integration](../devin/README.md) if you no longer want them.
- Remove the `"vardoger"` entry from `mcp_config.json` if you added one.
- `pipx uninstall vardoger` to drop the CLI.
