# Manual marketplace submission runbook

Use the [marketplace status](./MARKETPLACE_STATUS.md) for current versions and
review states. These steps cover submissions that need a dashboard login,
identity verification, or a manual publication.

## Preflight

- Start from the intended published release tag. The current tag is
  [v0.5.1](https://github.com/dstrupl/vardoger/releases/tag/v0.5.1).
- Verify the release on PyPI and confirm the manifests match the package.
- Run the repo quality checks and the packaging or host tests for the
  submission. Use the personal GitHub account `dstrupl` for GitHub submissions.
- Record the submitted version or source commit, the public link, and the
  review state in [marketplace status](./MARKETPLACE_STATUS.md). Record a
  successful install separately from an accepted submission.

## Grok Build support follow-up

Contact support about the existing recovery application for
`dstrupl/vardoger` from 2026-09-27. Use the
[listing copy and recovery checklist](plugins/cursor/submission/README.md).
After acceptance, verify the [public listing](https://cursor.com/marketplace/vardoger)
signed out and test MCP and the `.mdc` rule lifecycle in a clean profile.

## Claude Code community catalog update

The [public catalog](https://github.com/anthropics/claude-plugins-community/blob/main/.claude-plugin/marketplace.json)
pins plugin 0.3.2 at `f813e9c`. The 0.5.1 release passed
`claude plugin validate --strict` and installed from the Vardoger marketplace
in a clean Claude Code profile.
The developer portal record shows **Needs changes** and points to the
repository root. The public entry points to `plugins/claude-code`.

On 2026-12-21, the owner requested that Anthropic reconcile the records and
review `v0.5.0:plugins/claude-code` for the existing entry. Anthropic Platform
Operations acknowledged receipt and marked the ticket **Submitted**. The
developer portal requires a paid plan to edit or publish the existing record.
After the catalog syncs, verify the pinned plugin manifest and installation.

## Codex official directory

Use the published 0.5.1 source and the
[submission materials](plugins/codex/submission/README.md). The root manifest
declares `extensions.com.openai.requires_local_executor: true`, and the builder
checks that the fallback manifest matches.

```bash
uv run python scripts/build-codex-submission.py --check
uv run python scripts/build-codex-submission.py
```

1. Check that the selected organization has **Apps Management: Write** and
   the verified individual identity.
2. Review the archive contents and SHA-256. Run the five positive and three
   negative [reviewer tests](plugins/codex/submission/TEST_CASES.md) with the
   synthetic fixture. Verify that the listing URLs work without authentication.
3. Use the ZIP upload flow in the selected organization. The 0.5.1 upload was
   rejected with **Skills-only plugins are not accepted** and saved no draft.
   Retry when OpenAI resumes acceptance.
4. Once a draft passes validation, review its listing and attestations.
   Submission and publication each require owner authorization. After
   publication, verify the public directory entry.

## Registry and other distribution updates

- **Official MCP Registry.** The public feed marks 0.5.1 active and latest.
  Follow the [publishing instructions](plugins/mcp-registry/README.md) for
  future releases.
- **Copilot and McpMux.** The live McpMux entry uses the installed CLI and
  [PR #461](https://github.com/mcpmux/mcp-servers/pull/461) awaits review for
  the expanded host picker. [Copilot #56](https://github.com/github/copilot-plugins/pull/56)
  remains at 0.5.0 in an archived repository. Use the Vardoger repository
  marketplace for 0.5.1.
- **Pi.** [`vardoger-pi` 0.5.1](https://www.npmjs.com/package/vardoger-pi/v/0.5.1)
  is live on npm and passed a clean Pi install. The gallery search returned
  no matches after publication.
- **skills.sh.** Track discovery in the
  [PRD](./PRD.md#phase-8--host-coverage-refresh-2026-12-audit--).
