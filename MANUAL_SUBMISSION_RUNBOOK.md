# Manual marketplace submission runbook

Use the [marketplace status](./MARKETPLACE_STATUS.md) for current versions and
review states. These steps cover submissions that need a dashboard login,
identity verification, or a manual publication.

## Preflight

- Start from the intended published release tag. The current tag is
  [v0.5.0](https://github.com/dstrupl/vardoger/releases/tag/v0.5.0).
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

Request an update to the existing Vardoger entry through the Claude plugin
submissions dashboard. The catalog currently pins plugin 0.3.2 at `f813e9c`.
Target the 0.5.0 release and confirm that
`claude plugin validate --strict plugins/claude-code` passes. After the catalog
syncs, inspect the [public catalog](https://github.com/anthropics/claude-plugins-community/blob/main/.claude-plugin/marketplace.json)
and verify the pinned plugin manifest and installation.

## Codex official directory

Use the published 0.5.0 source and the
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
3. Select **Skills only**. If the portal offers only **With MCP**, record the
   blocker. The Vardoger MCP server uses local stdio.
4. Review the listing and attestations, then submit. Publish the approved
   version in the portal and verify that it appears in the public directory.

## Registry and other distribution updates

- **Official MCP Registry.** Use the [publishing instructions](plugins/mcp-registry/README.md)
  to publish the prepared 0.5.0 manifest. Verify the 0.5.0 row is active and
  marked latest in the public feed.
- **Copilot and McpMux.** Refresh the existing Copilot default-marketplace
  and McpMux PRs using the tracked 0.5.0 metadata. Review their exact diffs and
  current base branches before updating.
- **Pi and skills.sh.** Track standalone npm publication and first-party
  discovery in the [PRD](./PRD.md#phase-8--host-coverage-refresh-2026-12-audit--).
  `vardoger setup pi` is available through the PyPI release.
