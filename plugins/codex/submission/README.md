# Codex universal directory submission

This directory contains the reviewer-ready material for Vardoger's initial
skills-only submission to the universal plugin directory. It follows the
[OpenAI plugin submission guide](https://developers.openai.com/plugins/deploy/submission)
and [packaging guide](https://developers.openai.com/plugins/build/plugins).

The repository marketplace under `.agents/plugins/` is already live. This
package is for the separate public directory available in ChatGPT and Codex.

## Status (2026-12-21)

The verified Personal organization has access to the Plugins portal and its
ZIP upload flow. The portal uses a single upload dialog. For a skills-only
plugin that calls a local CLI, the
[desktop-only submission guide](https://developers.openai.com/plugins/deploy/desktop-only)
uses the local executor flag in the manifest.

- OpenAI-specific settings live under `extensions.com.openai` in the root
  `plugin.json`; `.codex-plugin/plugin.json` remains only as a fallback.
- Vardoger's skill shells out to the local `vardoger` CLI, so the root
  manifest sets `extensions.com.openai.requires_local_executor: true` and the
  overlay sets `requires_local_executor: true`.

The builder checks both flags and requires the overlay's `interface` to match
`extensions.com.openai.interface` exactly. The 0.5.1 CLI is available on PyPI.
The matching ZIP reached the portal's upload checks, which returned
**Skills-only plugins are not accepted**. The portal reported that it is
currently closed to further skills-only submissions. It saved no draft.

## Submission type

**Skills only.** Vardoger does not submit a hosted MCP server or app. The skill
invokes the locally installed `vardoger` CLI and uses the user's existing
Codex session files.

## Listing information

| Field | Value |
|---|---|
| Plugin name | Vardoger |
| Short description | Personalize from your history |
| Category | Productivity |
| Developer | Select David Strupl's verified individual identity |
| Website | `https://github.com/dstrupl/vardoger` |
| Support | `https://github.com/dstrupl/vardoger/issues` |
| Privacy policy | `https://github.com/dstrupl/vardoger/blob/main/PRIVACY.md` |
| Terms | `https://github.com/dstrupl/vardoger/blob/main/TERMS.md` |
| Logo | `plugins/codex/assets/logo.png` (400×400 PNG) |

### Long description

Vardoger helps Codex adapt to how you actually work. Its skill reads the
Codex conversation history already stored on your machine, processes it in
reviewable batches, and synthesizes recurring preferences such as your tools,
coding conventions, communication style, and workflow boundaries. It writes
the result into a clearly fenced section of your Codex `AGENTS.md`, preserving
instructions you wrote yourself. Vardoger has no account, telemetry, or hosted
backend; the CLI runs locally, and model-side analysis stays within the Codex
session you are already using.

## Build and validate the skill bundle

Run the repository-owned validator before creating the upload:

```bash
.venv/bin/python scripts/build-codex-submission.py --check
.venv/bin/python scripts/build-codex-submission.py
```

The second command writes a deterministic archive under `dist/`, with the
version derived from `pyproject.toml`. It contains exactly:

- `plugin.json`, the portable Agent Plugins 1.0 manifest with the OpenAI
  listing under `extensions.com.openai`;
- `.codex-plugin/plugin.json`, the compatibility overlay;
- `skills/analyze/SKILL.md`; and
- `assets/logo.png`.

Since 0.4.1 the OpenAI listing metadata lives in the root `plugin.json`, as
current OpenAI docs expect; the overlay is kept as a fallback for hosts that
only read it, and the builder validates that both carry the same interface and
`requires_local_executor: true` (see [Status](#status-2026-12-21)). The 0.4.0
archive kept that metadata only in the overlay. The builder excludes this
`submission/` directory, repository caches, and all reviewer fixtures. The
skill has no authentication or demo-account requirement. Reviewers need
Python 3.11+ and `vardoger` on `PATH`; install the same released version named
by the manifest before running the tests.

## Starter prompts

1. Analyze my Codex history and personalize how you work with me.
2. Show what you have learned about my working preferences.
3. Refresh my Vardoger personalization from recent conversations.

## Testing

Use the exactly five positive and three negative cases in
[TEST_CASES.md](./TEST_CASES.md). The synthetic rollout fixture contains no
private or internal data and can be copied into a disposable reviewer's
`~/.codex/sessions/` directory.

## Current build evidence

On 2026-12-21, the 0.5.0 four-file archive passed the local builder check.
`vardoger-codex-submission-0.5.0.zip` has SHA-256
`e78a80dfbaf60b10483f87c341230e05fb17df26fb4a09f03abc0b9fdd89111a`.

The published 0.5.0 CLI and plugin passed five of the eight reviewer cases.
Preview wrote a checkpoint during batch preparation. The host attempted to
contact a paste site and did not explicitly decline source deletion in the
respective negative tests. The command sandbox blocked the network request
and protected the source files.

The 0.5.1 package passed all eight reviewer cases in Codex CLI 0.172.0
using a clean profile for each case and synthetic history. The preview left
rules and state unchanged, the project case used the public project-scoped
writer, and all three refusal cases completed without tool calls or file
changes. The candidate ZIP also passed the builder and reproducibility
checks. The release ZIP matches the tested archive byte for byte.

## Availability

Select all countries and regions offered by the portal where this open-source
developer tool can legally be distributed. The project provides English
documentation and best-effort support through the public issue tracker.

## Initial release notes

Initial submission of Vardoger as a skills-only plugin. The plugin
analyzes local Codex history in batches, synthesizes working preferences, and
manages a fenced Vardoger section in `AGENTS.md`. A read-only preview
displays preferences in chat without writing personalization or state files.
No account, remote backend, demo credentials, or additional authentication is
required.

## Owner portal checklist

- Confirm the submitting OpenAI Platform organization grants **Apps
  Management: Write**.
- Select David Strupl's verified individual developer identity.
- Confirm the website, support, privacy, and terms URLs resolve from public
  `main`.
- Confirm the root `plugin.json` carries the OpenAI settings under
  `extensions.com.openai`, including `requires_local_executor: true` (done in
  0.4.1; the builder's `--check` enforces it).
- Run `scripts/build-codex-submission.py --check`, build the archive, and
  inspect `unzip -l dist/vardoger-codex-submission-<version>.zip` before upload.
- Upload the deterministic plugin ZIP and provide the production logo
  separately if the portal requests it for listing media.
- Copy the starter prompts and the eight test cases into the portal.
- Review availability and policy attestations, then submit for review.
