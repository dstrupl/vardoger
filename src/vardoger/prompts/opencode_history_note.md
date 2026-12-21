## OpenCode history access

Vardoger reads OpenCode V2 history only through the official `opencode` CLI
(`opencode api session.list` and `opencode session export`), which talks to
the user's running OpenCode service. It never opens OpenCode's database, which
also stores credentials, and it never starts a private server.

Because those reads reach a running service, they are off by default. If
`vardoger status` or `vardoger prepare` reports that OpenCode history access
is disabled, ask the user before enabling it. With their approval, prefix each
`vardoger` command with `VARDOGER_OPENCODE_HISTORY=1`. If the `opencode` CLI is
not on `PATH`, also set `VARDOGER_OPENCODE_BIN` to its full path. Without that
approval, stop the workflow and explain how to opt in.

Only top-level sessions are analyzed: subagent sessions and archived sessions
are skipped. Incremental runs export only sessions updated since the previous
analysis.
