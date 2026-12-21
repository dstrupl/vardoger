# vardoger — Codex Plugin

A Codex plugin that analyzes your conversation history and generates personalized instructions.

## Prerequisites

- **Python 3.11+** and **pipx** — see [installation instructions](../../README.md#prerequisites) in the main README
- **OpenAI Codex CLI** — [github.com/openai/codex](https://github.com/openai/codex)

## Compatibility status (2026-12-21)

The 0.4.1 patch addressed the issues found in the Vardoger 0.4.0 audit.
The fixes are included in 0.5.0. See
[`HOST_COMPATIBILITY.md`](../../HOST_COMPATIBILITY.md#openai-codex).

- **Works:** history from `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`, rules
  in `~/.codex/AGENTS.md` and `<project>/AGENTS.md`, and the plugin.
- **Fixed in 0.4.1 — host-injected text:** text that Codex injects as "user"
  messages (`# AGENTS.md instructions` wrappers, `<environment_context>`,
  `<external_*>`, `<skill>`, `<turn_aborted>`, and similar) and any text that
  embeds Vardoger's own fenced block are no longer counted as your input.
- **Since 0.4.1:** `~/.codex/archived_sessions/` is read, each conversation's
  project comes from the rollout's `session_meta` `cwd`, and `CODEX_HOME`
  replaces `~/.codex` for history and the global `AGENTS.md`.
- **Since 0.4.1 — override warning:** if an `AGENTS.override.md` exists next to
  the `AGENTS.md` Vardoger writes, Codex loads the override instead, so
  Vardoger now warns that its block will not be loaded.
- **Manifest updated in 0.4.1:** OpenAI settings live under
  `extensions.com.openai` in the root `plugin.json`, with
  `requires_local_executor: true` there and in the `.codex-plugin/plugin.json`
  fallback.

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

The repository marketplace points to the 0.5.1 plugin manifests. A previous
Git-source install was verified from a clean Codex home. Vardoger is not yet in OpenAI's universal
Plugin Directory; that separate submission is tracked in
[`MARKETPLACE_STATUS.md`](../../MARKETPLACE_STATUS.md) and follows OpenAI's
[plugin submission process](https://developers.openai.com/plugins/deploy/submission).
The reviewer-ready listing copy, production logo, release notes, synthetic
fixture, and exactly five positive plus three negative tests live in
[`submission/`](./submission/README.md).

The repository package includes both the portable Agent Plugins 1.0 root
[`plugin.json`](./plugin.json) and the accepted
`.codex-plugin/plugin.json` compatibility manifest. Codex discovers the
`skills/` directory through the portable convention, while existing custom
marketplace and local installations can continue to use the compatibility
overlay. Since 0.4.1 the root `plugin.json` carries the OpenAI listing under
`extensions.com.openai` with `requires_local_executor: true` (the skill runs
the local `vardoger` CLI, so the listing is desktop-only); the overlay sets
the same flag and an identical interface, and the submission builder rejects
any drift between the two. The 0.5.1 archive passed local validation and the
eight reviewer tests. Upload the ZIP through the Plugins portal to run
OpenAI's metadata checks.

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

- **Default — user-global scope:** writes to `~/.codex/AGENTS.md` (or appends a `<!-- vardoger -->` block to it), which Codex auto-loads on every session unless an `~/.codex/AGENTS.override.md` exists, in which case Codex loads that file instead and Vardoger warns (since 0.4.1). Since 0.4.1, `CODEX_HOME` replaces `~/.codex` when set.
- **Opt-in — project scope:** pass `project_path="<workspace root>"` (and `scope=project`) to land `<project>/AGENTS.md`. vardoger refuses to write project-scoped instructions into a directory that doesn't look like a real project (it requires `.git`, a language manifest, `AGENTS.md`, or an existing `.cursor/` in the path or one of its ancestors). Without that check, an MCP server launched from `$HOME` would silently drop rules into a location Codex would never load. Supply a real workspace root or drop the `project_path` argument to write user-globally.

## Uninstall

Remove the entry from `~/.agents/plugins/marketplace.json` and uninstall via `/plugins`.
