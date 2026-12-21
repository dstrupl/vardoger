# Changelog

All notable changes to this project are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Documentation

- Record disposable-profile acceptance of the OpenClaw 2026.9.6 Gateway
  reader, including synthetic history filtering and authentication-rotation
  behavior, and freeze the legacy ClawHub route after the owner declined its
  mandatory MIT-0 distribution terms in favor of retaining Apache-2.0.
- Record the 2026-12-21 host-compatibility audit of released 0.4.0 in a new
  `HOST_COMPATIBILITY.md`, the source of truth for whether each integration
  still works against the current host product, and plan the fixes and new
  hosts as PRD Phase 8 (0.4.1 patch, 0.5.0 new hosts).
- Document Cursor's 2026-11-30 rename to Grok Build (the `cursor` CLI slug is
  unchanged), the removal of Cascade from Devin Desktop on 2026-09-08, and
  Replit's 2026-12-16 acquisition of Cline (the open-source extension and CLI
  continue).
- Correct the ClawHub record: the frozen listing exposes 0.3.2 with a clean
  moderation verdict, not a 0.3.1 regression; the MIT-0 conflict remains.

### Known issues (0.4.0)

- Claude Code: assistant messages are dropped because real transcript lines
  fail entry validation; only user messages reach analysis.
- Cline: history written by Cline 4.x under `~/.cline/data/` is not read.
- Codex: host-injected text (`AGENTS.md` instruction wrappers,
  `<environment_context>`, and Vardoger's own block) is counted as user input.
- Grok Build (formerly Cursor): subagent transcripts are counted as user
  conversations.
- Legacy Windsurf: the global `~/.codeium/windsurf/memories/global_rules.md`
  target is obsolete; Devin does not import it.
- Open Dependabot alerts for certifi and PyJWT.

## [0.4.0] — 2026-09-27

This is a minor release because it adds new public CLI commands and supported
host integrations while preserving the existing command and plugin contracts.

### Added

- Add a review-first cross-host profile compiler that deterministically
  combines explicitly selected Vardoger generations, records provenance,
  recency, confidence, supersession, conflicts, and exclusions, and emits a
  portable fenced `AGENTS.md` block. Preview and JSON audit are read-only;
  writes require `profile write --apply` and preserve non-Vardoger content.
- Add compiler confidence/retention controls and regex-based drop or mask
  redaction before portable profile rendering.
- Ship a native Windsurf `vardoger-analyze` skill and install it through
  `vardoger setup windsurf` alongside the existing rules and MCP integration.
- Add portable Agent Plugins 1.0 root manifests for Cursor, Codex, and Copilot
  while preserving their existing compatibility manifests and marketplaces.
- Add Cline user-global personalization at
  `~/Documents/Cline/Rules/vardoger.md` while retaining both legacy project
  `.clinerules` layouts.
- Add a first-class Devin Local target backed by Devin CLI's documented,
  user-enabled ATIF `--export` files, native global/project rules, and an
  installed analysis skill; private Devin session storage remains out of scope.
- Add an explicit full-read OpenClaw 2.0 adapter through the official
  `openclaw gateway call` CLI. It invokes only `sessions.list` and
  `chat.history`, never queries private SQLite tables, and accepts no Gateway
  endpoint or credential arguments.
- Add a deterministic Codex skills-only submission builder and validator that
  packages only the portable manifest, OpenAI overlay, analyze skill, and logo.
- Add a focused refresh kit for conflicting Copilot default-marketplace PR #56,
  including the exact catalog object, README entry, PR body, and safe rebase
  validation steps.

### Fixed

- Constrain the MCP Python SDK to the compatible 1.x API so a clean install
  cannot resolve MCP 2.x, where Vardoger's `FastMCP` import no longer exists.
- Refresh the lockfile to patched AnyIO 4.15.1, Click 8.5.0,
  Cryptography 50.0.1, and MCP 1.30.0 releases after the release audit found
  newly disclosed advisories in the previous locked versions.
- Discover current Copilot CLI transcripts under
  `~/.copilot/session-state/<session-id>/events.jsonl`, retain legacy flat-file
  compatibility, and avoid double-counting sessions present in both layouts.
- Write Cursor project personalization to the required
  `.cursor/rules/vardoger.mdc` path with valid frontmatter. Preserve
  pre-0.4.0 `vardoger.md` files as a read-only migration fallback instead of
  overwriting or deleting them.
- Bring the Codex public-listing metadata within OpenAI's final-directory text
  limits and add its public support URL.

### Documentation

- Re-audit every supported product and distribution surface: record the
  missing Cursor listing, current Claude pin, conflicting Copilot PR, new
  Cline catalog, Windsurf-to-Devin transition, ClawHub version/license
  regression, and healthy shared registries; add a sequenced Phase 6 recovery
  plan and replace the owner runbook with current submission steps.
- Synchronize the self-hosted Claude Code marketplace metadata with the 0.3.2
  plugin and package release.
- Clarify the privacy boundary: Vardoger's filesystem handling and state are
  local and it operates no backend, while analysis excerpts follow the
  selected host model's data policy.
- Document how the Copilot integration complements native Copilot Memory for
  durable, reviewable, and cross-assistant personalization.
- Add public terms and a reviewer-ready Codex directory submission package
  with production artwork, listing copy, release notes, a synthetic fixture,
  and the required five positive and three negative test cases.

## [0.3.2] — 2026-07-09

### Fixed

- Parse current Codex rollout files whose session metadata and messages are
  nested under `session_meta.payload` and `response_item.payload`, while
  preserving support for legacy flat rollout files.
- Move the repository Codex marketplace catalog to
  `.agents/plugins/marketplace.json`, update its install commands for the
  current `codex plugin marketplace` CLI, and add the interface metadata and
  starter prompts required by the current plugin manifest schema.
- Isolate the Claude Code global-writer test from the developer's real home
  directory.

### Changed

- Remove the obsolete `CVE-2026-3219` pip-audit exception now that the audit
  passes without it.
- Refresh the locked MCP transitive dependencies to patched releases after the
  project-environment audit found advisories in `cryptography`, `idna`,
  `pydantic-settings`, `PyJWT`, `python-multipart`, and `starlette`.
- Track `uv.lock` and include it in CI dependency-cache invalidation.
- Bump the Python package and platform plugin metadata to `0.3.2`.

## [0.3.1] — 2026-04-24

### Added

- Dockerfile and `plugins/docker-mcp/` scaffolding for the Docker MCP
  Registry. The multi-stage `python:3.12-slim` image runs `vardoger mcp`
  on stdio as the non-root `vardoger` user and resolves every platform
  history directory through `HOME=/host-home` plus a caller-supplied
  `$HOME` bind mount. Tracked `plugins/docker-mcp/server.yaml`
  (`category: productivity`, parameterised `home_path` volume, optional
  `VARDOGER_MCP_PLATFORM`) plus a submission-ready README with the
  `task wizard` / `task create` / `task validate` /
  `task build -- --tools vardoger` walkthrough. Cline history is
  documented as unsupported in the containerised build (depends on the
  host-OS VS Code `globalStorage` layout) — Cline users should continue
  to install via `pipx`.
- Explicit `license: Apache-2.0` frontmatter on
  `plugins/openclaw/skills/analyze/SKILL.md`. The 0.3.0 ClawHub
  submission declared no license field and the registry fell back to
  MIT-0; the next republish as `vardoger-analyze@0.3.1` now mirrors the
  repository license.

### Changed

- Plugin-manifest versions (cursor, claude-code, codex, copilot, the
  Codex/Claude manifests emitted from `src/vardoger/setup.py`, the
  OpenClaw skill frontmatter, and `plugins/cline/llms-install.md`
  minimum-version snippet) bumped to `0.3.1` in lock-step with the
  Python package.
- `plugins/mcp-registry/server.json` version + packages[0] PyPI pointer
  bumped to `0.3.1` so the Official MCP Registry submission ingests the
  new wheel once it lands on PyPI.

## [0.3.0] — 2026-04-22

### Changed (**breaking** for MCP callers of every non-Cursor writer)

- `vardoger_write` for Cursor no longer silently falls back to
  `Path.cwd() / ".cursor/rules/vardoger.md"` when the caller omits
  `project_path`. Because the Cursor MCP server is launched by Cursor with
  `cwd=$HOME`, the previous behaviour dropped the personalization at
  `~/.cursor/rules/vardoger.md` — a path Cursor never reads — making the
  whole orchestration a silent no-op. New behaviour:
  - Omit `project_path` → vardoger saves the rendered block to a
    convenience copy-source file at
    `~/.vardoger/cursor-user-rules.md` and returns a response that leads
    with that absolute path (Cursor renders it as a cmd+click link, so
    users no longer have to dig for the block inside a collapsed
    "Ran Vardoger Write in vardoger" tool-call card). The same block is
    also inlined in the response as a fallback. The intended destination
    is *Cursor Settings → Rules → User Rules* (the correct home for a
    personalization derived from *global* conversation history); the
    copy-source file is **not** loaded by Cursor — it only exists as a
    copy source. Re-running `vardoger_write` overwrites it with the
    latest generation; `vardoger_feedback reject` rewrites it with the
    previous generation (if any) or deletes it otherwise. If the file
    cannot be written (sandboxed shell, read-only FS, …) vardoger logs a
    warning and falls back to an inline-only response so the user still
    gets the block.
  - Pass `project_path=<workspace>` → vardoger now validates that the
    target (or one of its ancestors) contains a project marker
    (`.git`, a language manifest, `AGENTS.md`, or `.cursor/`) and
    refuses to write otherwise. `write_cursor_rules` raises
    `NotAProjectError` for non-project paths.
  ([#18](https://github.com/dstrupl/vardoger/issues/18))
- Project-scope writes for the six non-Cursor writers (`claude-code`,
  `codex`, `openclaw`, `copilot`, `windsurf`, `cline`) now enforce the
  same project-marker check. Before this release, calling
  `vardoger_write(platform=X, scope="project")` without a `project_path`
  from an MCP server launched with `cwd=$HOME` silently dropped rules
  into locations the target tool does not read (e.g. `~/AGENTS.md` for
  Codex, `~/.github/copilot-instructions.md` for Copilot,
  `~/.windsurf/rules/vardoger.md` for Windsurf, `~/.clinerules/vardoger.md`
  for Cline). The shared `writers/_projects.py` module now centralises
  `PROJECT_MARKERS`, `NotAProjectError`, `find_project_root`, and
  `ensure_project`, and every writer calls `ensure_project(...)` on the
  project-scope branch. Cline validates unconditionally — it has no
  global scope, so even the default no-`project_path` call now refuses
  when cwd is not a project. `vardoger_write` and `vardoger_feedback`
  translate `NotAProjectError` into platform-appropriate actionable
  messages (everyone else is told to retry with `scope=global`; Cline
  is told to pass a real `project_path` because it has no global
  fallback).
  ([#21](https://github.com/dstrupl/vardoger/issues/21))

### Added

- `vardoger_import(paths=[...])` MCP tool: given a list of candidate
  workspace roots, returns the contents of any
  `<workspace>/.cursor/rules/vardoger.md` it finds so the orchestrating
  model can offer to reuse or merge an existing personalization instead
  of regenerating from scratch. The tool deliberately avoids filesystem
  scanning — the agent supplies the candidate list from its own context.
- `vardoger_personalize` orchestration walkthrough updated to (a) call
  `vardoger_import` before generation when other workspaces are known,
  and (b) default the final delivery to User Rules with the project-file
  path as an explicit opt-in.
- "Where the personalization lands" section on every plugin README
  (`cursor`, `claude-code`, `codex`, `openclaw`, `copilot`, `windsurf`,
  `cline`) explaining the refusal behaviour, the marker requirements,
  and the per-platform recovery path.

### Changed

- Bumped plugin manifest versions (`plugins/{cursor,claude-code,codex,copilot}`
  plugin.json, `plugins/copilot/marketplace.json`, and the OpenClaw SKILL
  frontmatter) to `0.3.0` in lock-step with the Python package.

## [0.2.2] — 2026-04-21

### Fixed

- MCP server (`vardoger mcp`) no longer hardcodes the `cursor` platform.
  Every `@mcp.tool` gained an optional `platform` argument covering all
  seven supported platforms (cursor, claude-code, codex, openclaw,
  copilot, windsurf, cline). When omitted, the server resolves the
  default from the `VARDOGER_MCP_PLATFORM` environment variable, falling
  back to `cursor` for backwards compatibility. Tool docstrings no longer
  say "Cursor" by name, so non-Cursor clients (Cline, Windsurf, ...) see
  accurate descriptions in their MCP tool picker. `vardoger_write` and
  `vardoger_feedback` now also accept an optional `scope` argument and
  pick the platform-appropriate default (`project` for Cline, `global`
  otherwise). ([#12](https://github.com/dstrupl/vardoger/issues/12))
- Plugin install snippets for Cline (`plugins/cline/README.md`,
  `plugins/cline/llms-install.md`) and Windsurf (`plugins/windsurf/README.md`)
  now set `VARDOGER_MCP_PLATFORM` in the MCP server `env` block so those
  clients analyze their own history and write to their own rules location.
- MCP `initialize` handshake now reports vardoger's own version in
  `serverInfo.version` instead of the bundled FastMCP SDK version
  (previously `"1.27.0"`). Clients that surface the connected server's
  version in their MCP panel can now trust the number they see.
  ([#13](https://github.com/dstrupl/vardoger/issues/13))

### Changed

- Bumped plugin manifest versions (`plugins/{cursor,claude-code,codex,copilot}`
  plugin.json, `plugins/copilot/marketplace.json`, and the OpenClaw SKILL
  frontmatter) to `0.2.2` in lock-step with the Python package. No
  runtime behavior changed on top of the bug fixes above.

## [0.2.1] — 2026-04-20

### Added

- GitHub Copilot CLI plugin directory at `plugins/copilot/`, with a
  marketplace manifest (`marketplace.json`) and plugin manifest
  (`.github/plugin/plugin.json`) installable via
  `copilot plugin marketplace add dstrupl/vardoger:plugins/copilot` or the
  one-line direct install `copilot plugin install dstrupl/vardoger:plugins/copilot`.
  `scripts/render-skills.py` gained a Copilot target so the shared skill
  template emits `plugins/copilot/skills/analyze/SKILL.md` alongside the
  other platforms.
- Windsurf install reference at `plugins/windsurf/README.md` with a
  ready-to-merge `mcp_config.json` snippet.
- Cline install reference at `plugins/cline/README.md` plus a
  `plugins/cline/llms-install.md` tailored to the Cline MCP marketplace's
  LLM-driven install flow.
- `MARKETPLACE_STATUS.md` (then `docs/marketplace-status.md`) now tracks Copilot CLI (custom + the
  `awesome-copilot` list), Windsurf, and Cline rows, and refreshes the
  PyPI row with the 0.2.0 / 0.2.1 release tags.

### Changed

- Bumped plugin manifest versions (`plugins/{cursor,claude-code,codex,copilot}`
  plugin.json and the OpenClaw SKILL frontmatter) to `0.2.1` in lock-step
  with the Python package.
- `setup_copilot()` docstring and console prose now point users at the new
  Copilot plugin marketplace entry; the existing
  `~/.copilot/copilot-instructions.md` behavior is unchanged, so 0.1.0 and
  0.2.0 users do not need to upgrade.

## [0.2.0] — 2026-04-20

### Added

- Phase 5 Tier 1 platform expansion: GitHub Copilot CLI, Windsurf, and
  Cline are now first-class platforms. Each ships a history adapter
  (`src/vardoger/history/{copilot,windsurf,cline}.py`) that parses the
  platform's native local session storage, a prompt writer
  (`src/vardoger/writers/{copilot,windsurf,cline}.py`) that emits an
  idempotent fenced section (or dedicated file, where the platform
  prefers that) so hand-authored instructions are never overwritten,
  and a `vardoger setup <platform>` flow. Checkpointing, staleness,
  feedback, and A/B quality comparison all treat the three new
  platforms the same as the original four. Project-scope only for
  Cline (it does not define a global rules location).
- `PRIVACY.md` documenting what vardoger reads, writes, and does not
  transmit. Linked from `README.md` and `SECURITY.md`. Needed for the
  Claude Code plugin directory submission ("Privacy Policy URL" is
  required for Anthropic-verified listings).
- Public Codex custom-marketplace manifest at `plugins/codex/marketplace.json`,
  installable with `codex marketplace add https://github.com/dstrupl/vardoger.git --sparse plugins/codex`
  ([openai/codex#17087](https://github.com/openai/codex/pull/17087)).
- Instructions for the new install path in `plugins/codex/README.md`.

### Changed

- Bumped plugin manifest versions (`plugins/{cursor,claude-code,codex}`
  plugin.json and the OpenClaw SKILL frontmatter) to `0.2.0` in lock-step
  with the Python package.
- `analyze.py` now reads its "Generated by vardoger" banner from
  `vardoger.__version__` so future bumps only touch one string.

### Fixed

- `scripts/smoke-test-release.sh` no longer invokes the unsupported
  `vardoger --version`; reports the installed version via `pipx runpip show`.

## [0.1.0] — 2026-04-20

### Added

- Phase 4 marketplace-ready release.
- Plugin manifests for all four platforms carry consistent metadata (`name`,
  `version`, `description`, `author`, `homepage`, `repository`, `license`,
  `keywords`).
- Cursor native plugin layout: `.cursor-plugin/plugin.json` and a self-bootstrapping
  `mcp.json` that launches the CLI via `uvx` with a `pipx run` fallback.
- OpenClaw SKILL frontmatter now matches the ClawHub schema
  (`version`, `metadata.openclaw.requires.bins`, `homepage`).
- Shared analyze-skill template under `plugins/_shared/` with `scripts/render-skills.py`
  to keep the three per-platform `SKILL.md` files in sync.
- Repo-level `SECURITY.md`, `CHANGELOG.md`, and committed `assets/logo.svg`.
- Public `plugins/codex/marketplace.json` so users can install via Codex's
  custom-marketplace flow without cloning the repo.

### Changed

- `Development Status` classifier bumped from `3 - Alpha` to `4 - Beta`.
- README install instructions default to the stable `pipx install vardoger` path;
  the `--pre` / `uvx vardoger@...` flow is kept under "Previous pre-releases."
- PRD Phase 1 checkboxes for OpenClaw history adapter and local skill install
  flipped to match reality.

### Removed

- Stale pre-release wheel and sdist artifacts from `dist/`.

## [0.1.0b3] — 2026-04-17

### Fixed

- Codex plugin registration path and sandbox-aware CLI invocation (#3).
- `prepare` now only checkpoints after the final batch to avoid premature commits.

### Added

- YAML frontmatter emitted in generated `SKILL.md` outputs.

## [0.1.0b2] — 2026-04-17

### Changed

- Pinned `astral-sh/setup-uv` to `v8.1.0` for reproducible CI installs.
- Documented the beta install path (`pipx install --pre vardoger`).
- Bumped CI action versions.

## [0.1.0b1] — 2026-04-17

### Added

- First public beta on PyPI via trusted-publisher release workflow.
- Cross-platform core: Cursor, Claude Code, OpenAI Codex, and OpenClaw.
- Phase 1 — history readers, platform-native prompt writers, `vardoger setup`.
- Phase 2 — skill-driven analysis pipeline (`prepare`/`synthesize`/`write`).
- Phase 3 — staleness detection, feedback accept/reject with auto-revert,
  confidence scoring, and A/B comparison.
- 80% combined test-coverage floor enforced in CI plus `bandit` + `pip-audit`
  security job.
