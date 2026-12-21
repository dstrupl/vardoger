# Vardoger for Devin Local

This integration uses only Devin's documented extension and export surfaces:

- Devin CLI's `--export [PATH]` flag writes the conversation in ATIF format
  after each turn.
- `~/.config/devin/AGENTS.md` supplies global rules.
- `.devin/rules/*.md` supplies project rules.
- `~/.config/devin/skills/*/SKILL.md` supplies global skills.

Vardoger does **not** inspect Devin Desktop or Devin CLI private session
storage. History collection is therefore explicit and opt-in.

## Compatibility status (2026-12-21)

Audited against released Vardoger 0.4.0; full findings are in
[`HOST_COMPATIBILITY.md`](../../HOST_COMPATIBILITY.md#devin-local-devin-desktop).

- **Works:** ATIF history exported with `devin --export`, global rules in
  `~/.config/devin/AGENTS.md`, project rules in `.devin/rules/vardoger.md`,
  skills, the native plugin, and MCP in `~/.config/devin/mcp_config.json`.
- **Limitation:** Devin documents no export for Desktop sessions or for past
  sessions, so only Devin CLI sessions started with `--export` are
  collectable. Most Desktop history stays out of reach.
- **New host paths:** Devin also reads global rules from `~/.devin/rules/*.md`
  and `~/.devin/global_rules.md`. Vardoger keeps writing to
  `~/.config/devin/AGENTS.md`, which remains valid.
- **Live acceptance:** still account-gated; coverage is synthetic only.
- **Windsurf routes here since 0.4.1:** Cascade was removed from Devin
  Desktop on 2026-09-08. In the upcoming 0.4.1 release,
  `vardoger setup windsurf` prints a deprecation notice and runs
  `vardoger setup devin`, and `--platform windsurf --scope global` writes the
  same fenced block in `~/.config/devin/AGENTS.md` that `--platform devin`
  uses. Project rules for the legacy slug stay at
  `.windsurf/rules/vardoger.md` (with `trigger: always_on`), which Devin
  imports. Devin also still imports `~/.codeium/windsurf/skills` and
  `~/.codeium/windsurf/mcp_config.json`, but not
  `~/.codeium/windsurf/memories/global_rules.md`. See the
  [legacy Windsurf page](../windsurf/README.md) for cleanup of files from
  earlier setups.

To confirm which rule and skill files your Devin install loads, run:

```bash
devin rules paths
devin skills paths
```

## Discovery result

The official contracts were checked on 2026-09-27; the export, rules, and
customization contracts were re-confirmed on 2026-12-21:

- [`devin --export [PATH]`](https://docs.devin.ai/cli/reference/commands)
  exports a local conversation in ATIF format after each turn. This is the
  history contract used by the adapter.
- [Lifecycle hooks](https://docs.devin.ai/cli/extensibility/hooks/lifecycle-hooks)
  expose submitted user prompts and lifecycle metadata, but no complete
  assistant-response event. They cannot produce a faithful transcript and
  are not used for collection.
- Devin's authenticated HTTP APIs manage cloud sessions. They are not a
  documented accessor for Devin Local history and would introduce network,
  credential, and account requirements, so they remain outside this local
  integration.
- No supported default path or API for reading previously unexported Devin
  Local conversations was found. Vardoger therefore does not guess at private
  databases or caches.

## Install and collect history

Install the native plugin from this repository:

```bash
devin plugins install dstrupl/vardoger#plugins/devin
```

The plugin bundles the `/vardoger:analyze` skill and an optional Vardoger MCP
server. The Python CLI must still be installed on `PATH` (`pipx install
vardoger`). Direct setup without plugin installation is also supported:

```bash
vardoger setup devin
devin --export ~/.vardoger/imports/devin/my-session.json -- "your prompt"
```

Choose a distinct filename for each session you want Vardoger to learn from.
The export file is updated after each turn. Existing sessions that were not
started with `--export` are not automatically imported.

Then ask Devin to personalize the assistant, invoke `/vardoger:analyze` (or
`/analyze` after direct setup), or run:

```bash
vardoger analyze --platform devin --scope global
```

Global output is written as a fenced Vardoger section inside
`~/.config/devin/AGENTS.md`. Since 0.4.1 the legacy `windsurf` slug writes
the same section, so a global write, a clear, or a `feedback reject` with no
earlier generation to restore under either slug affects both; use `devin`
consistently. Project output uses the dedicated
`<project>/.devin/rules/vardoger.md` file with an `always_on` trigger:

```bash
vardoger analyze --platform devin --scope project --project /path/to/project
```

## Optional manual MCP registration

The native plugin includes `.mcp.json`. For a direct setup without the plugin,
Devin CLI can call Vardoger over MCP after adding a user-scoped stdio server:

```bash
devin mcp add -s user -e VARDOGER_MCP_PLATFORM=devin vardoger -- \
  python -m vardoger.mcp_server
```

Current Devin releases store user MCP configuration in
`~/.config/devin/mcp_config.json`.

## Product fit

Devin Local currently does not persist memories between sessions and
recommends skills for durable workflows. Vardoger is useful here as an
explicit, user-reviewed way to turn opted-in past sessions into portable
rules. It is not a transparent history scraper, and setup cannot retroactively
export sessions.
