# Manual marketplace submission runbook

Last updated: **2026-12-21**

This is the owner-facing execution plan for actions that require a browser
login, attestation, license decision, force-push, or upstream review. It does
not authorize any external write by itself. Review the prepared change and
obtain explicit owner approval immediately before each submission or PR update.

Current listing state lives in [`MARKETPLACE_STATUS.md`](./MARKETPLACE_STATUS.md);
whether each integration still works on the current host lives in
[`HOST_COMPATIBILITY.md`](./HOST_COMPATIBILITY.md).

## Owner action list

As of 2026-12-21, after 0.4.1 was released and the follow-ups below were done:

1. **Grok Build (formerly Cursor):** follow up with support on the 2026-09-27
   recovery application. Do not submit a duplicate.
2. **Claude Code community catalog:** update the submission so the catalog pin
   moves from 0.3.2 to 0.4.1.
3. **Codex official directory:** rebuild the archive from the 0.4.1 release
   and submit through **Skills only**.
4. **Optional discovery:** a first-party skills.sh listing.

Done on 2026-12-21 and no longer owner actions: the 0.4.1 release (PyPI and
GitHub release), the Official MCP Registry 0.4.1 publish, the Copilot PR #56
bump to 0.4.1, the Docker PR #2949 re-pin, the McpMux update PR #461,
repository topics, and closing Cline issue #1394. Docker PR #2949 cannot
merge while `docker/mcp-registry` is archived. ClawHub stays frozen and Devin
live acceptance stays account-gated.

## Common preflight

- [ ] Work from clean public `main` at the 0.4.1 release commit or later
  (0.4.0 is `f189c2a824b795c1f5985c3f4a6729f2d645e348`).
- [ ] Confirm the intended release is on PyPI and every manifest carries the
  same version.
- [ ] Run `uv run ruff check .`, `uv run ruff format --check .`,
  `uv run mypy src/`, and `uv run pytest`.
- [ ] Use the GitHub account `dstrupl` for repository submissions.
- [ ] Record the submission URL or ID, date, exact source commit, and current
  review state in `MARKETPLACE_STATUS.md` before ending the session.

## 1. Grok Build (formerly Cursor) support follow-up

Cursor was renamed Grok Build on 2026-11-30. The marketplace is now the Grok
Build Marketplace but still lives at `cursor.com/marketplace`, and
`https://cursor.com/marketplace/vardoger` still shows **Marketplace Plugin Not
Found** despite returning HTTP 200.

The owner submitted the current recovery application on 2026-09-27 and Cursor
confirmed receipt. There has been no response for about three months, and the
publisher page is submit-only with no status view. Contact support, reference
the 2026-09-27 application for the public `dstrupl/vardoger` repository, and
ask for its status. Do not file another application through
`cursor.com/marketplace/publish`. The prepared
[listing copy and recovery checklist](plugins/cursor/submission/README.md)
still applies.

After any acceptance, test the MCP server and `.mdc` rule lifecycle from a
clean profile and verify the public route in a signed-out browser before
marking the row Live.

## 2. Claude Code community catalog update

The community catalog still pins `plugins/claude-code` at `f813e9ca…`, whose
plugin manifest is 0.3.2. The documented automatic re-pin did not happen for
0.4.0. 0.4.0 also drops assistant messages from Claude Code history, so wait
for 0.4.1 rather than moving the pin to 0.4.0.

After 0.4.1 is on PyPI and tagged:

1. Confirm `plugins/claude-code` and `.claude-plugin/marketplace.json` carry
   0.4.1 and `claude plugin validate --strict` passes.
2. From the claude.ai plugin-submissions dashboard, update or resubmit the
   existing Vardoger entry. Say it is a version update of an existing listing,
   not a new plugin, to avoid a duplicate row.
3. Check the pin after the next nightly sync:

   ```bash
   curl -sL https://raw.githubusercontent.com/anthropics/claude-plugins-community/main/.claude-plugin/marketplace.json \
     | python3 -c 'import json,sys;print([p for p in json.load(sys.stdin)["plugins"] if p["name"]=="vardoger"])'
   ```

## 3. Codex official directory (Skills only)

The custom repository marketplace remains live and is independent of this
submission. On 2026-09-27 the portal offered only **With MCP**, which must not
be used: Vardoger's MCP server is local stdio, not a public HTTPS endpoint, and
local stdio MCP needs a partner allowlist. OpenAI's
[submission docs](https://developers.openai.com/plugins/deploy/submission) now
describe a **Skills only** path, and skills that need local execution must set
`extensions.com.openai.requires_local_executor: true`.

Repository prerequisite (done for 0.4.1): the root `plugin.json` carries the
OpenAI listing under `extensions.com.openai` with
`requires_local_executor: true`, the `.codex-plugin/plugin.json` overlay sets
the same flag, and `scripts/build-codex-submission.py` rejects any drift
between the two. The previous 0.4.0 archive (`c193c9c4…`) lacks the flag, so
after 0.4.1 is on PyPI and tagged, rebuild the archive from the release commit
and record its SHA-256:

```bash
uv run python scripts/build-codex-submission.py --check
uv run python scripts/build-codex-submission.py
```

Owner steps once the rebuilt archive exists:

1. Confirm the organization grants **Apps Management: Write** and exposes the
   verified individual identity (verified on 2026-09-27).
2. Run `uv run python scripts/build-codex-submission.py --check` and inspect
   the archive's file list and SHA-256.
3. Re-run exactly five positive and three negative tests from
   `plugins/codex/submission/TEST_CASES.md` using the synthetic fixture.
4. Verify the website, support, privacy, and terms URLs without authentication.
5. Choose **Skills only**. If the portal still offers only **With MCP**, stop
   and record that the blocker persists.
6. Copy the prepared listing material, select the verified identity, review
   every attestation, and submit.
7. After approval, explicitly publish the approved version; approval alone
   does not make it visible in the directory.

## 4. Optional discovery

- **skills.sh:** verify `npx skills add dstrupl/vardoger` installs the shared
  skill, then pursue a first-party `dstrupl/vardoger` listing. skills.sh
  currently lists only the `awesome-copilot` copy and two third-party forks.

## Closed or superseded steps

- **0.4.1 release:** delivered 2026-12-21 (PR #45, tag `v0.4.1` peeling to
  `f4d46e1`, PyPI publish run `50773489013`); MCP Registry 0.4.1 published the
  same day.
- **Cline issue #1394:** closed 2026-12-21 as superseded by
  `cline/marketplace#143`, which stays open without further investment.
- **Docker MCP Registry PR #2949:** re-pinned to 0.4.1 on 2026-12-21 (head
  `19e6d232`, upstream validate and build pass), but the upstream repository
  is archived, so the PR cannot merge and its description cannot be edited.
- **McpMux:** update PR [#461](https://github.com/mcpmux/mcp-servers/pull/461)
  opened 2026-12-21; wait for review.
- **GitHub topics:** 14 topics added 2026-12-21.

- **Copilot default marketplace PR #56:** draft, refresh, and mark-ready steps
  are complete. Rebased 2026-12-21 onto upstream `b0216dbc` and bumped to
  0.4.1 (head `bf1bd897`); awaiting review. Respond only to reviewer feedback
  until the 0.5.0 bump.
- **ClawHub:** frozen on 2026-09-27. The owner declined mandatory MIT-0 terms
  and retained Apache-2.0. The listing shows 0.3.2 with a clean scan; do not
  publish 0.4.x. Direct OpenClaw installation remains supported.
- **Devin Local acceptance:** account-gated; the owner declined to register an
  account solely for validation. The `windsurf` target routes to `devin`
  since 0.4.1.
- **0.4.0 release:** delivered on 2026-09-27 (PR #37, tag `v0.4.0`, wheel
  `a364b910…`, sdist `ad3ddd53…`).

## Completion bookkeeping

For every action:

1. Update the at-a-glance row and the dated evidence in
   `MARKETPLACE_STATUS.md`.
2. Update the matching PRD checkbox or blocker.
3. Record runtime installation proof separately from submission, approval,
   publication, and marketplace discoverability.
4. Never call a row Live until a signed-out user can install it from the named
   public surface.
