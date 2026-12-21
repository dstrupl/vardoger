# Marketplace status

Checked **2026-12-21**. [Vardoger 0.5.0 on PyPI](https://pypi.org/project/vardoger/0.5.0/)
is the current release. For the latest integration, install with
`pipx install vardoger` or upgrade with `pipx upgrade vardoger`, then run
`vardoger setup <platform>`. See the [supported platforms](./README.md#supported-platforms)
and [host compatibility checks](./HOST_COMPATIBILITY.md) for what each integration supports.

| Distribution | Current state | Next action |
| --- | --- | --- |
| [PyPI](https://pypi.org/project/vardoger/0.5.0/) and [GitHub Releases](https://github.com/dstrupl/vardoger/releases/tag/v0.5.0) | **0.5.0 live.** The public wheel passed the setup smoke test. | — |
| [Claude Code custom marketplace](./plugins/claude-code/README.md#install-from-the-vardoger-marketplace), [Codex custom marketplace](./plugins/codex/README.md), and [Copilot CLI custom marketplace](./plugins/copilot/README.md) | **0.5.0 in the repository manifests.** The 0.5.0 CLI installs separately from PyPI. | Refresh existing plugin installs and upgrade the CLI. |
| [Pi](./plugins/pi/README.md), [Copilot in VS Code](./plugins/copilot/README.md#github-copilot-in-vs-code), and [OpenCode](./plugins/opencode/README.md) | **0.5.0 direct setup verified.** The standalone `vardoger-pi` npm package is unpublished. | Use `vardoger setup` with `pi`, `vscode`, or `opencode`. Pi gallery publication is pending. |
| [Official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=vardoger&limit=10) | **0.4.1 live and marked latest.** The tracked [registry manifest](./plugins/mcp-registry/server.json) is ready at 0.5.0. | Publish the 0.5.0 registry entry and verify its live version. |
| [Claude Code community catalog](https://github.com/anthropics/claude-plugins-community/blob/main/.claude-plugin/marketplace.json) | **0.3.2 plugin pin** at `f813e9c`. The plugin calls the separately installed CLI, which can be upgraded independently. | Update the existing catalog entry to 0.5.0. Use the custom marketplace for the current plugin. |
| [Codex official directory](./plugins/codex/submission/README.md) | **Submission pending.** The 0.5.0 manifest passed package validation. The owner still needs to confirm the Skills-only path in the portal. | Rebuild the 0.5.0 archive, run reviewer tests, and submit through Skills only. |
| [Copilot CLI default marketplace](https://github.com/github/copilot-plugins/pull/56) | **PR #56 open.** Its proposed entry is at 0.4.1. | Refresh the submission for 0.5.0. |
| [GitHub awesome-copilot](https://github.com/github/awesome-copilot/blob/main/skills/vardoger-analyze/SKILL.md) | **Unversioned skill live.** It uses the separately installed Vardoger CLI. | Install or upgrade the CLI from PyPI. |
| [McpMux](https://github.com/mcpmux/mcp-servers/blob/main/servers/io.github-dstrupl-vardoger.json) | **Listing live.** It launches the installed `vardoger` CLI and carries no package version. [PR #461](https://github.com/mcpmux/mcp-servers/pull/461) is open. The live picker and PR both lack Pi, VS Code, and OpenCode. | Refresh the submitted host picker from the [tracked definition](./plugins/mcpmux/vardoger.json). |
| [Grok Build Marketplace](https://cursor.com/marketplace/vardoger) | **Public listing unavailable.** The recovery submission awaits a support response. | Follow up on the existing submission. Direct setup uses `vardoger setup cursor`. |
| [Docker MCP Registry](https://github.com/docker/mcp-registry/pull/2949) | **Blocked.** PR #2949 pins 0.4.1, and its upstream repository is archived. | Use the direct CLI or [build the Docker image locally](./plugins/docker-mcp/README.md). |
| [Cline Marketplace](https://github.com/cline/marketplace/pull/143) | **PR #143 open.** Cline 4.x support is available through direct setup. | Use `vardoger setup cline` while the marketplace PR awaits review. |
| [OpenClaw ClawHub](https://clawhub.ai/dstrupl/vardoger-analyze) | **Frozen at 0.3.2.** ClawHub requires MIT-0, and Vardoger retains Apache-2.0. | Use `vardoger setup openclaw` for current support. |
| [Devin Local and legacy Windsurf](./plugins/devin/README.md) | **Direct setup available.** The legacy `windsurf` target routes to Devin Local. Live Devin acceptance requires an account. | Use `vardoger setup devin`. |
| [claudemarketplaces.com](https://claudemarketplaces.com/marketplace/vardoger) | **Public Vardoger route returns 404.** | Use the Claude Code custom marketplace. |

First-party skills.sh discovery and marketplace work for deferred hosts remain
in the [PRD](./PRD.md#phase-8--host-coverage-refresh-2026-12-audit--).
See the [submission runbook](./MANUAL_SUBMISSION_RUNBOOK.md) for owner actions.
