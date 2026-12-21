# Vardoger for OpenCode V2

Install Vardoger and set up its OpenCode skill and `/vardoger` command.

```bash
pipx install vardoger
vardoger setup opencode
```

History access is opt-in. For a terminal invocation, set
`VARDOGER_OPENCODE_HISTORY=1` before running
`vardoger analyze --platform opencode`. To enable history for the skill and
command, follow the service configuration steps printed by setup.

Vardoger uses the official `opencode` CLI to list and export sessions. It can
find the CLI bundled with OpenCode Desktop on macOS, and
`VARDOGER_OPENCODE_BIN` selects a specific executable. The reader includes
top-level, non-archived sessions and skips ordinary subagent child sessions.
It leaves OpenCode's database untouched.

Generated instructions go in a Vardoger section in
`~/.config/opencode/AGENTS.md` or the project `AGENTS.md`. Setup warns
when a global write would change OpenCode's Claude instructions
fallback, and prints an optional MCP registration command.

OpenCode forks can repeat turns from the original session. Separate CLI
invocations can also repeat exports. The MCP server reuses the exports for
batch requests in the same process. See the
[compatibility notes](../../HOST_COMPATIBILITY.md) for what was verified.
