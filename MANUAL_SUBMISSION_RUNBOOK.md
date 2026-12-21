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

1. **Grok Build (formerly Cursor):** follow up with support on the 2026-09-27
   recovery application. Do not submit a duplicate.
2. **Claude Code community catalog:** after 0.4.1 ships, update the
   submission so the catalog pin moves past 0.3.2.
3. **Codex official directory:** the manifest and builder are ready
   (`requires_local_executor` added for 0.4.1); after 0.4.1 is released,
   rebuild the archive and retry through **Skills only**.
4. **Cline:** close legacy issue `cline/mcp-marketplace#1394` as superseded by
   `cline/marketplace#143`.
5. **Docker MCP Registry:** wait; no action.
6. **0.4.1 release:** approve the patch release.
7. **Copilot PR #56:** after 0.4.1 is released, approve a follow-up commit
   that bumps the Vardoger entry from 0.4.0 to 0.4.1.
8. **Optional discovery:** add GitHub repository topics and a first-party
   skills.sh listing.

No owner action is needed for PyPI, the Official MCP Registry (until 0.4.1 is
published), the Claude custom marketplace, the Codex and Copilot custom
marketplaces, or the `awesome-copilot` skill. Copilot PR #56 was rebased on
2026-12-21 and waits only on required review until the 0.4.1 bump in step 7. ClawHub stays frozen and
Devin live acceptance stays account-gated.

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

## 4. Close legacy Cline issue #1394

[`cline/mcp-marketplace#1394`](https://github.com/cline/mcp-marketplace/issues/1394)
has had no comments since 2026-04-20, and upstream is bulk-closing legacy
submissions as “[Retired]”. With owner approval, close it with a one-line note
that the submission moved to
[`cline/marketplace#143`](https://github.com/cline/marketplace/pull/143).

Leave #143 open but invest no further effort: upstream has not merged
anything since 2026-09-18 and Cline was acquired by Replit on 2026-12-16. Its
2026-09-27 evidence (validation of all 204 entries, Cline CLI 3.0.65 install,
and MCP handshake with all nine tools) is recorded in
[`plugins/cline/submission/README.md`](plugins/cline/submission/README.md).

## 5. Docker MCP Registry: wait

[`docker/mcp-registry#2949`](https://github.com/docker/mcp-registry/pull/2949)
is open, mergeable, and review-required, refreshed on 2026-09-27 to the peeled
0.4.0 commit `f189c2a`. Upstream rarely merges new servers. Do not repost or
ping. 0.4.1 does change container behavior (Cline 4.x sessions under
`~/.cline/data/` become readable through the `$HOME` mount), so after release
consider refreshing `source.commit` and the Cline note in
`plugins/docker-mcp/server.yaml`; otherwise refresh only if a reviewer
responds.

## 6. Approve the 0.4.1 release

0.4.1 bumps certifi and PyJWT for 15 open Dependabot alerts (two critical)
and carries the host fixes listed in `HOST_COMPATIBILITY.md`. The owner
approves the merge, tag, GitHub release, and trusted PyPI publication. (Stale Dependabot
PR #36 was already closed on 2026-12-21.) After publication, bump and
republish `plugins/mcp-registry/server.json`, then do step 2.

## 7. Optional discovery

- **GitHub topics:** add a few repository topics (for example `mcp`,
  `claude-code`, `codex`, `copilot`, `ai-assistant`) from the repository
  settings.
- **skills.sh:** verify `npx skills add dstrupl/vardoger` installs the shared
  skill, then pursue a first-party `dstrupl/vardoger` listing. skills.sh
  currently lists only the `awesome-copilot` copy and two third-party forks.

## Closed or superseded steps

- **Copilot default marketplace PR #56:** draft, refresh, and mark-ready steps
  are complete. Rebased 2026-12-21 onto upstream `b0216dbc`; head `003631e1`;
  awaiting review. Respond only to reviewer feedback, apart from the 0.4.1
  version bump in owner action 7.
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
