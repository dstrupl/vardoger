# vardoger — Codex Plugin

A Codex plugin that analyzes your conversation history and generates personalized instructions.

## Prerequisites

- **Python 3.11+** and **pipx** — see [installation instructions](../../README.md#prerequisites) in the main README
- **OpenAI Codex CLI** — [github.com/openai/codex](https://github.com/openai/codex)

## Compatibility status (2026-12-21)

Audited against released Vardoger 0.4.0; full findings are in
[`HOST_COMPATIBILITY.md`](../../HOST_COMPATIBILITY.md#openai-codex).

- **Works:** history from `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`, rules
  in `~/.codex/AGENTS.md` and `<project>/AGENTS.md`, and the plugin.
- **Known issue:** text that Codex injects as "user" messages — `AGENTS.md`
  instruction wrappers, `<environment_context>`, and Vardoger's own fenced
  block — is counted as your input, so Vardoger can re-read its own output.
  Filtering is planned for 0.4.1.
- **Known gaps:** `CODEX_HOME` and `~/.codex/archived_sessions/` are not read.
  If an `AGENTS.override.md` exists at the same level, Codex uses it instead of
  `AGENTS.md`, so the Vardoger block there is not loaded.
- **Manifest layout changed:** OpenAI settings now belong under
  `extensions.com.openai` in the root `plugin.json`; `.codex-plugin/plugin.json`
  is a fallback. The checked-in package has not been migrated yet.

## Install

Two paths are supported. Pick one.

### Option A — Repository marketplace (recommended)

Register the vardoger repository marketplace with the current Codex CLI:

```bash
codex plugin marketplace add dstrupl/vardoger --ref main \
  --sparse .agents/plugins --sparse plugins/codex
codex plugin add vardoger@vardoger
pipx install vardoger   # installs the `vardoger` CLI the plugin shells out to
```

The first command registers the Git marketplace; the second installs vardoger
from it. Alternatively, restart the ChatGPT desktop app, open `/plugins`, pick
the **vardoger** marketplace, and install it there.

The repository catalog at `.agents/plugins/marketplace.json` points Codex to
`plugins/codex/`, which contains the plugin manifest and analyze skill. Codex
records the Git source in `$CODEX_HOME/config.toml`. Pull later releases with:

```bash
codex plugin marketplace upgrade vardoger
```

The repository marketplace is live and the `0.3.2` Git-source install has been
verified from a clean Codex home. Vardoger is not yet in OpenAI's universal
Plugin Directory; that separate submission is tracked in
[`MARKETPLACE_STATUS.md`](../../MARKETPLACE_STATUS.md) and follows OpenAI's
[plugin submission process](https://developers.openai.com/plugins/deploy/submission).
The reviewer-ready listing copy, production logo, release notes, synthetic
fixture, and exactly five positive plus three negative tests live in
[`submission/`](./submission/README.md).

The repository package now includes both the portable Agent Plugins 1.0 root
[`plugin.json`](./plugin.json) and the accepted
`.codex-plugin/plugin.json` compatibility manifest. Codex discovers the
`skills/` directory through the portable convention, while existing custom
marketplace and local installations can continue to use the compatibility
overlay. Current OpenAI docs place OpenAI-specific settings under
`extensions.com.openai` in the root `plugin.json` and treat
`.codex-plugin/plugin.json` as a fallback; moving the settings there, and
re-running the reviewer tests, are prerequisites for the official directory
retry.

### Option B — Local marketplace (`pipx` + `vardoger setup codex`, always works)

```bash
pipx install vardoger
vardoger setup codex
```

This creates the plugin directory at `~/.codex/plugins/vardoger/` and registers it in `~/.agents/plugins/marketplace.json`.

The generated local package intentionally retains the compatibility layout;
Codex continues to support that fallback. Use Option A or copy this repository's
`plugins/codex/` directory when testing the portable root manifest itself.

Then:

1. **Restart Codex** so it re-reads the marketplace file.
2. Run `/plugins`, switch the source to **Local Plugins**, and install vardoger.

> Codex resolves `source.path` relative to the parent of the `.agents/`
> directory holding `marketplace.json` — i.e. `$HOME` for the personal
> marketplace. That is why the entry points to `./.codex/plugins/vardoger`
> rather than `./vardoger`.

## Local Development Install

If you're developing vardoger from source, copy the plugin to
`~/.codex/plugins/vardoger/` and register it in `~/.agents/plugins/marketplace.json`:

```bash
mkdir -p ~/.codex/plugins
cp -R /path/to/vardoger/plugins/codex ~/.codex/plugins/vardoger
```

Then create or edit `~/.agents/plugins/marketplace.json`:

```json
{
  "name": "local",
  "interface": {
    "displayName": "Local Plugins"
  },
  "plugins": [
    {
      "name": "vardoger",
      "source": {
        "source": "local",
        "path": "./.codex/plugins/vardoger"
      },
      "policy": {
        "installation": "AVAILABLE",
        "authentication": "ON_INSTALL"
      },
      "category": "Productivity"
    }
  ]
}
```

Restart Codex and run `/plugins` to install from the local marketplace.

Make sure you have run `uv sync` ([install uv](https://docs.astral.sh/uv/getting-started/installation/)) in the vardoger repo root first so the CLI is available.

## Usage

Once installed, ask Codex to "analyze my conversation history" or use `@vardoger`.

### Relationship to Codex Memories

[Codex Memories](https://learn.chatgpt.com/docs/customization/memories) carry
useful context forward between chats. Vardoger does not read or write that
generated memory store. It promotes only stable, cross-project working
preferences into a reviewable fenced section of `AGENTS.md`, while its
platform-aware synthesis prompt drops episodic context, task status, and
repository facts that belong in Memories or project documentation. This keeps
the two layers complementary: Memories recall context; `AGENTS.md` supplies
durable instructions.

### Where the personalization lands

- **Default — user-global scope:** writes to `~/.codex/AGENTS.md` (or appends a `<!-- vardoger -->` block to it), which Codex auto-loads on every session unless an `~/.codex/AGENTS.override.md` exists, in which case Codex loads that file instead. `CODEX_HOME` is not honored yet.
- **Opt-in — project scope:** pass `project_path="<workspace root>"` (and `scope=project`) to land `<project>/AGENTS.md`. vardoger refuses to write project-scoped instructions into a directory that doesn't look like a real project (it requires `.git`, a language manifest, `AGENTS.md`, or an existing `.cursor/` in the path or one of its ancestors). Without that check, an MCP server launched from `$HOME` would silently drop rules into a location Codex would never load. Supply a real workspace root or drop the `project_path` argument to write user-globally.

## Uninstall

Remove the entry from `~/.agents/plugins/marketplace.json` and uninstall via `/plugins`.
