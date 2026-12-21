# Marketplace status

Checked **2026-12-21**. [Vardoger 0.5.1 on PyPI](https://pypi.org/project/vardoger/0.5.1/)
is the current release. For the latest integration, install with
`pipx install vardoger` or upgrade with `pipx upgrade vardoger`, then run
`vardoger setup <platform>`. See the [supported platforms](./README.md#supported-platforms)
and [host compatibility checks](./HOST_COMPATIBILITY.md) for what each integration supports.

| Distribution | Current state | Next action |
| --- | --- | --- |
| [PyPI](https://pypi.org/project/vardoger/0.5.1/) and [GitHub Releases](https://github.com/dstrupl/vardoger/releases/tag/v0.5.1) | **0.5.1 live.** The public wheel passed the clean setup smoke test. | — |
| [Claude Code custom marketplace](./plugins/claude-code/README.md#install-from-the-vardoger-marketplace), [Codex custom marketplace](./plugins/codex/README.md), and [Copilot CLI custom marketplace](./plugins/copilot/README.md) | **0.5.1 live from GitHub.** Claude Code and Codex installed from the repository marketplace. Copilot CLI installed from the Git subdirectory and from a local checkout registered as a marketplace. | Refresh the installed plugin and upgrade the CLI. |
| [Pi](./plugins/pi/README.md) | **[`vardoger-pi` 0.5.1 live on npm.](https://www.npmjs.com/package/vardoger-pi/v/0.5.1)** Pi 1.10.0 installed it in a clean profile and discovered both the skill and the prompt template. An exact gallery search returned no matches after publication. | Install with `pi install npm:vardoger-pi` after installing the Vardoger CLI. |
| [Copilot in VS Code](./plugins/copilot/README.md#github-copilot-in-vs-code) and [OpenCode](./plugins/opencode/README.md) | **0.5.1 direct setup verified.** | Use `vardoger setup vscode` or `vardoger setup opencode`. |
| [Official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=vardoger&limit=10) | **0.5.1 active and marked latest.** A clean PyPI install selected Codex from `VARDOGER_MCP_PLATFORM` and honored an explicit Pi tool argument. | Set `VARDOGER_MCP_PLATFORM` for the intended host. The default is `cursor`. |
| [Claude Code community catalog](https://github.com/anthropics/claude-plugins-community/blob/main/.claude-plugin/marketplace.json) | **0.3.2 plugin pin** at `f813e9c`. The 0.5.1 plugin passed strict validation and clean installation. The existing update ticket was acknowledged. The developer portal requires a paid plan to edit or publish. | Await Anthropic’s review. Use the custom marketplace for the current plugin. |
| [Codex official directory](./plugins/codex/submission/README.md) | **Publication on hold.** The 0.5.1 archive passed all eight local reviewer cases. The Personal portal rejected the ZIP with “Skills-only plugins are not accepted” and saved no draft. | Install from the [Vardoger repository marketplace](./plugins/codex/README.md#install). |
| [Copilot CLI marketplace](https://github.com/github/copilot-plugins/pull/56) | **PR #56 shows 0.5.0 at `02c5f1e`.** The upstream repository is archived and the PR is read-only. Clean installation passed on Copilot CLI 1.0.129. | Use the [Vardoger repository marketplace](./plugins/copilot/README.md) for plugin installation. |
| [GitHub awesome-copilot](https://github.com/github/awesome-copilot/blob/main/skills/vardoger-analyze/SKILL.md) | **Unversioned skill live.** It uses the separately installed Vardoger CLI. | Install or upgrade the CLI from PyPI. |
| [McpMux](https://github.com/mcpmux/mcp-servers/blob/main/servers/io.github-dstrupl-vardoger.json) | **Listing live.** It launches the installed `vardoger` CLI. [PR #461](https://github.com/mcpmux/mcp-servers/pull/461) proposes the corrected 11-target picker at `4746d92`. | Await upstream review, then verify the published picker. |
| [Grok Build Marketplace](https://cursor.com/marketplace/vardoger) | **Public listing unavailable.** The recovery submission awaits a support response. | Follow up on the existing submission. Direct setup uses `vardoger setup cursor`. |
| [Docker MCP Registry](https://github.com/docker/mcp-registry/pull/2949) | **Blocked.** PR #2949 pins 0.4.1, and its upstream repository is archived. | Use the direct CLI or [build the Docker image locally](./plugins/docker-mcp/README.md). |
| [Cline Marketplace](https://github.com/cline/marketplace/pull/143) | **PR #143 open.** Cline 4.x support is available through direct setup. | Use `vardoger setup cline` while the marketplace PR awaits review. |
| [OpenClaw ClawHub](https://clawhub.ai/dstrupl/vardoger-analyze) | **Frozen at 0.3.2.** ClawHub requires MIT-0, and Vardoger retains Apache-2.0. | Use `vardoger setup openclaw` for current support. |
| [Devin Local and legacy Windsurf](./plugins/devin/README.md) | **Direct setup available.** The legacy `windsurf` target routes to Devin Local. Live Devin acceptance requires an account. | Use `vardoger setup devin`. |
| [claudemarketplaces.com](https://claudemarketplaces.com/marketplace/vardoger) | **Public Vardoger route returns 404.** | Use the Claude Code custom marketplace. |

First-party skills.sh discovery and marketplace work for deferred hosts remain
in the [PRD](./PRD.md#phase-8--host-coverage-refresh-2026-12-audit--).
See the [submission runbook](./MANUAL_SUBMISSION_RUNBOOK.md) for owner actions.
