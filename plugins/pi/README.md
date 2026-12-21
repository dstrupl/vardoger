# vardoger — Pi Integration

[`vardoger-pi`](https://www.npmjs.com/package/vardoger-pi) is the
[Pi package](https://pi.dev/packages) for [Vardoger](https://github.com/dstrupl/vardoger).
It bundles the analysis skill and the `/vardoger` prompt template.

Vardoger has three integration surfaces for Pi:

1. **Personalization writer** — `vardoger analyze --platform pi` writes a
   fenced `<!-- vardoger:pi:start -->` section into the context file Pi loads
   from its agent directory (`~/.pi/agent/AGENTS.md` by default). With
   `--scope project --project .` it writes `<project>/AGENTS.md` instead.
2. **Skill and prompt template** — `vardoger setup pi` installs the
   `vardoger-analyze` skill and a `/vardoger` prompt template.
3. **MCP server** — vardoger ships an MCP server that Pi's built-in MCP
   support can launch.

## Install

The skill calls the `vardoger` CLI, so install that first:

```bash
pipx install vardoger      # or: uv tool install vardoger
vardoger setup pi
```

`vardoger setup pi` writes:

- `~/.pi/agent/skills/vardoger-analyze/SKILL.md` (use `/skill:vardoger-analyze`)
- `~/.pi/agent/prompts/vardoger.md` (use `/vardoger`)

`PI_CODING_AGENT_DIR` relocates `~/.pi/agent`, as it does for Pi. Run
`/reload` in a running Pi session to pick up the new resources.

The setup command also prints the command that registers the MCP server. It
does not edit Pi's `mcp.json` itself:

```bash
pi mcp add vardoger --env VARDOGER_MCP_PLATFORM=pi -- /path/to/python -m vardoger.mcp_server
```

### Install from npm

Use this route to let Pi manage the skill and prompt template:

```bash
pipx install vardoger
pi install npm:vardoger-pi
```

The package provides the same skill and prompt template as
`vardoger setup pi`. The `vardoger` CLI must be on `PATH`. For a checkout of
this repository, install the package directory with `pi install ./plugins/pi`.

## What Vardoger reads

Pi sessions under `~/.pi/agent/sessions/` (or `PI_CODING_AGENT_SESSION_DIR`,
or an absolute `sessionDir` in `~/.pi/agent/settings.json`). Only the text of
user and assistant messages is analyzed. Thinking, tool calls, tool results,
system prompts, extension messages, and compaction or branch summaries are
skipped. Messages that a `/fork` or `/clone` copied from the parent session
are read only once.

## Where the personalization goes

Pi loads only the first existing file of `AGENTS.override.md`, `AGENTS.md`,
`AGENTS.MD`, `CLAUDE.md`, and `CLAUDE.MD` in each directory. Vardoger writes
into the `AGENTS.md`/`CLAUDE.md` file Pi already loads and creates `AGENTS.md`
only when none exists, so an existing `CLAUDE.md` is not shadowed. When
`AGENTS.override.md` exists, Vardoger warns because Pi would ignore the
section.

Pi's section uses its own markers, so it can sit in the same project
`AGENTS.md` as the `<!-- vardoger:start -->` section written for Codex.
