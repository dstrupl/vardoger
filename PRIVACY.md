# Privacy Policy

**Last updated:** 2026-12-21

This document describes how the vardoger project handles data. vardoger is a
free, open-source, Apache-2.0–licensed plugin for AI coding assistants
(Grok Build (formerly Cursor), Claude Code, OpenAI Codex, OpenClaw, GitHub
Copilot CLI, Devin, legacy Windsurf, Cline). This policy applies to the
vardoger CLI and every plugin published under
[github.com/dstrupl/vardoger](https://github.com/dstrupl/vardoger).

## TL;DR

The vardoger CLI reads and stores its state on your machine. The project does
**not** operate a backend, collect telemetry, or store your conversation
history on project servers. Analysis is performed by the host assistant you
invoke, however, so the conversation excerpts shown to that assistant are
processed under its model provider's data policy.

## What vardoger reads

When you run `vardoger prepare`, `vardoger analyze`, `vardoger status`, or
related commands, the CLI normally reads the local session files that your AI
assistant already stores on your own disk. OpenClaw 2.0 is the explicit
exception described below:

| Platform     | Path read                                                             |
| ------------ | --------------------------------------------------------------------- |
| Grok Build (formerly Cursor) | `~/.cursor/projects/<project>/agent-transcripts/*.jsonl` |
| Claude Code     | `~/.claude/projects/<project>/*.jsonl` (`$CLAUDE_CONFIG_DIR/projects/` when set) |
| Codex           | `~/.codex/sessions/**/*.jsonl` and `~/.codex/archived_sessions/*.jsonl` (`$CODEX_HOME` replaces `~/.codex` when set) |
| OpenClaw        | Legacy `~/.openclaw/agents/<agent>/sessions/*.jsonl`; current SQLite is never queried, and opt-in current history is delegated to official CLI read RPCs |
| GitHub Copilot CLI | `~/.copilot/session-state/*/events.jsonl` and legacy `*.jsonl`  |
| Devin Local     | Explicit ATIF exports under `~/.vardoger/imports/devin/*.json`    |
| Legacy Windsurf | `~/.codeium/windsurf/**/*.jsonl` (deprecated; Cascade was removed on 2026-09-08 and no new data is written there) |
| Pi (unreleased, 0.5.0) | `~/.pi/agent/sessions/**/*.jsonl` (`PI_CODING_AGENT_DIR`, `PI_CODING_AGENT_SESSION_DIR`, or an absolute `sessionDir` in `<agent dir>/settings.json` relocate it) |
| GitHub Copilot in VS Code (unreleased, 0.5.0) | Local-harness chat sessions in VS Code's `User/workspaceStorage/*/chatSessions/*.json[l]` and `User/globalStorage/emptyWindowChatSessions/` (stable and Insiders; `workspace.json` only for the folder path), plus "Export Chat" files you place in `~/.vardoger/imports/vscode/`; `VARDOGER_VSCODE_USER_DIRS` replaces the default roots |
| OpenCode V2 (unreleased, 0.5.0) | Opt-in only (`VARDOGER_OPENCODE_HISTORY=1`): session list and exports through the official `opencode` CLI (`opencode api session.list`, `opencode session export`). OpenCode's SQLite database, which also holds credentials, is never opened. |
| Cline           | Cline 4.x `~/.cline/data/sessions/<id>/<id>.messages.json` plus the sibling `<id>.json` manifest (workspace path only), pre-SDK `~/.cline/data/tasks/*/api_conversation_history.json`, and legacy VS Code `globalStorage/.../tasks/*/api_conversation_history.json`; `CLINE_DIR`, `CLINE_DATA_DIR`, and `CLINE_SESSION_DATA_DIR` relocate the `~/.cline` paths. The `sessions.db` index is never read. |

The Cline 4.x paths, Codex `archived_sessions/`, and the `CLAUDE_CONFIG_DIR`,
`CODEX_HOME`, and `CLINE_*` overrides are read since 0.4.1. Vardoger does not
read VS Code Copilot Chat history in released versions; the VS Code, pi, and
OpenCode rows above are on `main` for the 0.5.0 release.

These files are produced by the AI assistant itself; the Devin files require
the user to opt in with Devin CLI's `--export` flag. vardoger only reads them
and does not inspect Devin's private session store. OpenClaw current-history
access separately requires `VARDOGER_OPENCLAW_GATEWAY=1`; vardoger then invokes
the installed `openclaw` CLI for `sessions.list` and `chat.history` (and,
since 0.4.1, `chat.message.get` to re-read rows that `chat.history` marks as
truncated) without passing a URL, token, or password. All three are
`operator.read` calls. vardoger never reaches into the system
password store, browser state, SSH keys, or unrelated directories.

## What vardoger writes

vardoger writes to two locations on your machine:

1. **Checkpoint state.** `~/.vardoger/state.json` records which batches have
   been processed, timestamps, and feedback metadata. You can inspect it,
   copy it, or delete it at any time.
2. **The platform's personalization file**, e.g.
   `~/.codex/AGENTS.md`, `~/.claude/rules/vardoger.md`,
   `.cursor/rules/vardoger.mdc`,
   `~/.openclaw/skills/vardoger-personalization/SKILL.md`,
   `~/.copilot/copilot-instructions.md` (or the project-scoped
   `<project>/.github/copilot-instructions.md`),
   `~/.config/devin/AGENTS.md` (or the project-scoped
   `<project>/.devin/rules/vardoger.md`),
   the project-scoped `<project>/.windsurf/rules/vardoger.md` for the
   legacy `windsurf` target (since 0.4.1 its global scope writes the same
   Devin block in `~/.config/devin/AGENTS.md` instead of
   `~/.codeium/windsurf/memories/global_rules.md`, and clearing it also
   removes any old block from that file), or
   `~/Documents/Cline/Rules/vardoger.md` / `<project>/.cline/rules/vardoger.md`
   (or an existing `<project>/.clinerules` / `<project>/.clinerules/vardoger.md`).
   For Copilot, Devin's global `AGENTS.md`, and Cline's single-file mode
   vardoger only manages a section delimited by `<!-- vardoger:start -->` and
   `<!-- vardoger:end -->` so it never overwrites hand-authored
   instructions. This is the only on-disk output the host AI assistant
   will read back.

The checkpoint file is staged in a `.tmp` sibling and atomically renamed
into place, so a crashed run cannot corrupt it. Each generation of the
personalization is also recorded inside `state.json`, so you can roll back
to the previous version with `vardoger feedback reject`.

## What vardoger does **not** do

- vardoger's filesystem readers do not open network sockets. The explicitly
  enabled OpenClaw reader launches the official CLI, which connects to the
  user's configured Gateway and owns its authentication and transport.
- vardoger does not ship telemetry, usage analytics, crash reporting, or
  remote configuration fetchers.
- vardoger has no account system, no login, no license check, no "phone
  home" on first run.
- vardoger does not copy your conversation history into the repository, the
  CLI cache, or any other location outside the two paths listed above.

Normal installation traffic comes from `pipx install vardoger` / `uvx
vardoger`, which contacts [PyPI](https://pypi.org/project/vardoger/) to fetch
the wheel and is governed by the
[PyPI privacy policy](https://policies.python.org/pypi.org/Privacy-Notice/).
If the OpenClaw Gateway integration is explicitly enabled, the official
OpenClaw CLI also connects to its configured Gateway and returns visible
conversation history under OpenClaw's authentication and privacy boundary.

## How analysis actually happens

vardoger implements the "summarize each batch, then synthesize" workflow by
calling back into the **host AI assistant** (the one the user is already
chatting with). When you run `vardoger prepare --batch 1`, vardoger prints a
batch of your own conversation excerpts to stdout and the host assistant —
Claude Code, Grok Build (formerly Cursor), Codex, OpenClaw, GitHub Copilot
CLI, Devin, legacy Windsurf, or Cline — reads them in order to produce a
summary.

That means any model-side processing of your conversation data happens
under the **host assistant's** privacy policy, not under vardoger's. vardoger
does not introduce a new cloud relationship; it just lets the assistant you
are already using read your local history one batch at a time. Relevant
policies:

- **Claude Code / Cowork:**
  [anthropic.com/legal/privacy](https://www.anthropic.com/legal/privacy)
- **Grok Build (formerly Cursor):**
  [cursor.com/privacy](https://cursor.com/privacy)
- **OpenAI Codex:**
  [openai.com/policies/privacy-policy](https://openai.com/policies/privacy-policy)
- **OpenClaw:** refer to the OpenClaw project's published policy.
- **GitHub Copilot CLI:**
  [docs.github.com/site-policy/privacy-policies/github-general-privacy-statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement)
- **Devin:**
  [cognition.ai/privacy-policy](https://cognition.ai/privacy-policy)
- **Legacy Windsurf (Codeium):**
  [codeium.com/privacy-policy](https://codeium.com/privacy-policy)
- **Cline:** refer to the Cline project's published policy.

If you want stricter control, you can disable the relevant assistant's
cloud features (e.g., "Privacy Mode" in Cursor, enterprise settings in
Claude Code) before running vardoger. vardoger respects whatever the host
assistant is configured to do.

## Children's privacy

vardoger is a developer tool and is not directed at children under 13. The
project does not knowingly collect data from children.

## Log files

vardoger does not produce persistent log files by default. When invoked
with the `-v` / `--verbose` flag it writes human-readable status messages
to stderr; nothing is persisted unless you redirect the output yourself.

## Updates to this policy

Material changes to this policy will be noted in
[CHANGELOG.md](./CHANGELOG.md) and in the commit history of this file. The
"Last updated" date above always reflects the most recent change.

## Contact

For privacy questions or requests:

- Email: `dstrupl@gmail.com`
- Public issues (non-sensitive): [github.com/dstrupl/vardoger/issues](https://github.com/dstrupl/vardoger/issues)

For security-sensitive reports (data-exfiltration bugs, path-traversal,
etc.), please follow [SECURITY.md](./SECURITY.md) instead of filing a
public issue.
