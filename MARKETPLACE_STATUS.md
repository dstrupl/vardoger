# Marketplace status

Tracking sheet for vardoger's presence on each AI-assistant marketplace. This
page is the single source of truth for external reviewers and for the
[Phase 4 PRD checkboxes](./PRD.md#phase-4--marketplace-publishing-in-progress) — flip a
row here when its state changes, then update the PRD in the same PR.

Status vocabulary:

- **Not started** — no submission has been opened.
- **Draft** — submission form started / local testing in progress.
- **Submitted** — submission form or CLI publish completed; waiting for the
  marketplace reviewer.
- **Changes requested** — reviewer has responded with feedback we need to
  address.
- **Unavailable** — a previously published route is no longer installable.
- **Superseded** — the submission still exists, but the vendor replaced its
  intake path.
- **Frozen** — a listing remains reachable but is intentionally not updated;
  use the documented supported alternative.
- **Live** — listing is public and installable.

Last refreshed: **2026-12-21** (UTC).

Whether each integration still works against the current host product is
tracked separately in [`HOST_COMPATIBILITY.md`](./HOST_COMPATIBILITY.md); this
page records publication and listing state only.

2026-12-21 (after the 0.4.1 release): distribution follow-ups.

1. **0.4.1 is live on PyPI and the Official MCP Registry.**
   [PR #45](https://github.com/dstrupl/vardoger/pull/45) was rebase merged;
   annotated tag `v0.4.1` peels to
   `f4d46e1ed2ce2bc5c1f31e9ccf357332d2e0e4e4`, and the
   [GitHub release](https://github.com/dstrupl/vardoger/releases/tag/v0.4.1)
   triggered trusted publishing (run `50773489013`). `mcp-publisher publish`
   then registered `io.github.dstrupl/vardoger@0.4.1`, which the registry
   reports as `active` with `isLatest=true` (0.3.1, 0.3.2 and 0.4.0 remain
   active with `isLatest=false`).
2. **Copilot PR #56 now carries 0.4.1.** The single “Add Vardoger plugin”
   commit was amended to version 0.4.1 and pushed with a lease; head
   `ad255dc60699` (committer identity then set to the public address used by
   the author field). Upstream `main` had not moved (`b0216db`). The entry matches
   `plugins/copilot/marketplace-entry.json`; GitHub reports it mergeable and
   blocked only on required review.
3. **docker/mcp-registry is archived.** The PR #2949 branch was rebased and
   re-pinned to `f4d46e1` (head `19e6d232`); the registry's own
   `cmd/validate` passed all 11 checks and `cmd/build` built
   `vardoger-0.4.1` with 9 tools. However, the upstream repository became
   read-only (archived) after 2026-12-16, so the PR description could not be
   edited and the PR cannot merge while it stays archived. The tracked
   `plugins/docker-mcp/server.yaml` now matches the pushed pin.
4. **McpMux update PR opened.**
   [mcpmux/mcp-servers#461](https://github.com/mcpmux/mcp-servers/pull/461)
   refreshes the description and adds the Devin Local option (head
   `02309b9`); upstream `validate`, `check-conflicts`, `npm test` (63 tests)
   and `check-provenance` pass locally. The result equals the tracked
   `plugins/mcpmux/vardoger.json` as of 0.4.1.
5. **Repository discovery.** The GitHub description was corrected and 14
   topics were added. Legacy `cline/mcp-marketplace#1394` was closed as
   superseded by `cline/marketplace#143`.
6. **Still owner-only:** the Claude community catalog re-pin, the Codex
   Skills-only submission, the Grok Build support follow-up, and an optional
   first-party skills.sh listing (see
   [`MANUAL_SUBMISSION_RUNBOOK.md`](./MANUAL_SUBMISSION_RUNBOOK.md)).

2026-12-21: Full publication audit after another idle quarter. No upstream
reviewer has acted on any open submission since 2026-09-27.

1. **Repository and release state are unchanged.** `main` is still `b20a0a1`;
   the latest release and tag remain `v0.4.0` (`f189c2a`). There are no open
   issues. Dependabot PR #36 (mcp 1.27 → 1.28.1) was stale and conflicting
   because `uv.lock` already resolves mcp 1.30.0; it was closed as superseded
   on 2026-12-21. Fifteen
   Dependabot alerts opened since 2026-10-01 without matching PRs: certifi
   2026.2.25 (critical GHSA-6q48-6c7w-9gw2, fixed in 2026.10.18) and PyJWT
   2.13.0 via mcp (14 alerts including critical GHSA-ffc3-869f-jxw9, fixed in
   2.14.0/2.15.0). The bumps to certifi 2026.11.20 and PyJWT 2.15.1 were
   merged on `main` in PR #44 and ship in the 0.4.1 patch release, which is
   being prepared. Code
   scanning is not configured and the repository has no GitHub topics.
2. **PyPI and the Official MCP Registry are unchanged.** PyPI still serves
   0.4.0 (2026-09-27) as latest; the registry reports 0.4.0 active with
   `isLatest=true`.
3. **Cursor is now Grok Build; the recovery has had no response.** Cursor was
   renamed Grok Build on 2026-11-30
   ([announcement](https://grok.com/news/cursor-is-now-grok-build)). The
   marketplace is now the Grok Build Marketplace but still lives at
   `cursor.com/marketplace`, with submission still at
   `cursor.com/marketplace/publish`. `cursor.com/marketplace/vardoger` still
   returns HTTP 200 titled “Marketplace Plugin Not Found | Cursor Plugins”, and
   `cursor/plugins` has no Vardoger entry. The 2026-09-27 recovery has had no
   response for about three months and there is no public status API, so the
   next step is an owner follow-up with support rather than a duplicate
   submission.
4. **Claude Code community catalog is live but one release behind.** The
   2,272-entry catalog still pins `plugins/claude-code` at `f813e9ca…`, whose
   `plugin.json` is 0.3.2, not 0.4.0. The entry survived the 2026-12-16
   removal sweep (#3134), but the expected automatic re-pin did not happen.
   The owner should update the submission from the claude.ai plugin dashboard
   so the pin moves to at least `v0.4.0` (`f189c2a`), preferably after 0.4.1
   because 0.4.0 has a Claude Code history defect that 0.4.1 fixes (see
   [`HOST_COMPATIBILITY.md`](./HOST_COMPATIBILITY.md#claude-code)). The curated
   `claude-plugins-official` directory still does not list Vardoger.
5. **Copilot default-marketplace PR #56 was rebased again.** Upstream merged
   #106 (Dataverse) on 2026-10-14, which left #56 conflicting. On 2026-12-21
   the branch was rebased with `--force-with-lease` onto upstream `main`
   `b0216dbc8f6f`; head `226217c42ac6` became `003631e14feb`. It remains a
   single “Add Vardoger plugin” commit with the same 26 added lines. The only
   conflict was `.github/plugin/marketplace.json`, where the Vardoger entry is
   now appended after Dataverse to match upstream insertion order; `README.md`
   applied cleanly. The JSON parses with 19 unique entries and unchanged
   upstream entries. GitHub reports it mergeable and blocked only on required
   review; no comment was posted. The `awesome-copilot` skill is unchanged
   since 2026-04-28. skills.sh lists `github/awesome-copilot/vardoger-analyze`
   (33 installs) plus two third-party forks, but no first-party
   `dstrupl/vardoger` listing.
6. **Docker PR #2949 is unchanged.** It is open, mergeable, and
   review-required, with no comments since 2026-09-27. Upstream has 248 open
   PRs and has merged few since October (last new-server merge 2026-11-03).
   Keep waiting.
7. **Cline changed owners and its marketplace looks dormant.** Replit acquired
   Cline on 2026-12-16; hosted sign-ups are closed and credits/ClinePass end
   2027-01-15, while the open-source extension and CLI continue with
   bring-your-own keys. `cline/marketplace#143` is still open, mergeable, and
   review-required with no comments, but 686 PRs are open and the last merge
   was #124 on 2026-09-18, so further investment stops. Legacy
   `cline/mcp-marketplace#1394` is still open with no comments while upstream
   bulk-closes legacy issues as “[Retired]” (129 since 2026-09-27); the owner
   should close it as superseded by #143. Cline 4.x history reading is broken
   in 0.4.0 and fixed in 0.4.1 (see
   [`HOST_COMPATIBILITY.md`](./HOST_COMPATIBILITY.md#cline-4x)).
8. **McpMux has drifted from the tracked copy.** The entry is still live (last
   upstream change #118 on 2026-04-24), but `plugins/mcpmux/vardoger.json` now
   carries a newer description and the `devin` platform option. An update PR to
   `mcpmux/mcp-servers` is planned.
9. **ClawHub record corrected.** The 2026-09-27 entry said the listing exposed
   0.3.1 with security status `Review`. The ClawHub API now shows
   `tags.latest` 0.3.2 (created 2026-07-09), a clean moderation verdict
   (2026-09-16), `isSuspicious=false`, license MIT-0, 1,389 downloads, and 17
   installs. The freeze decision stands: Apache-2.0 is retained and 0.4.x is
   not published there.
10. **The Codex official-directory blocker may be lifted.** OpenAI's docs now
    describe a Skills only submission path and a guide for submitting Claude
    Code plugins. Skills-only plugins that need local execution must set
    `extensions.com.openai.requires_local_executor: true`. Our 0.4.0 manifest
    did not set it; the 0.4.1 manifests now do, and the submission builder
    validates it (see [Codex — official directory](#codex--official-directory)).
    Local stdio MCP would still need a partner allowlist. The portal itself was not rechecked because it needs
    the owner's login. The custom marketplace remains valid; `vardoger setup
    codex` was re-run with 0.4.0 on the maintainer's machine.
11. **Legacy Windsurf is being retired in favor of Devin.** Cascade was
    removed in Devin Desktop 3.9.19 on 2026-09-08 and `windsurf.com` redirects
    to `devin.ai`. On 2026-12-21 the owner decided to migrate the `windsurf`
    target toward `devin`; the migration ships in 0.4.1, where
    `vardoger setup windsurf` runs the Devin setup and global rules go to
    `~/.config/devin/AGENTS.md`.
12. **New distribution surfaces were added as planned rows.** The pi package
    gallery, OpenCode community catalogs, the Google Antigravity Marketplace,
    JetBrains Junie extensions, a first-party skills.sh listing, and GitHub
    repository topics are now tracked as **Not started**, following PRD
    Phase 8. Host-backed surfaces wait on the matching host support.
    claudemarketplaces.com / CrossAI Tools was not rechecked.

2026-09-27 (0.4.0 release): [PR #37](https://github.com/dstrupl/vardoger/pull/37)
was rebase merged at `f189c2a824b795c1f5985c3f4a6729f2d645e348` after security
and Python 3.11-3.13 CI passed. Annotated tag `v0.4.0` and the
[GitHub release](https://github.com/dstrupl/vardoger/releases/tag/v0.4.0) are
live. Trusted-publishing run
[`36320726933`](https://github.com/dstrupl/vardoger/actions/runs/36320726933)
completed successfully; PyPI serves 0.4.0 with the locally validated wheel
SHA-256 `a364b910790dfad55f62efa811581ed0b8e668952bcd6a7c50d67bd709926021`
and sdist SHA-256
`ad3ddd536ae440c684ab35e363e6c7dbb6e43df6785b26136191716a32e199db`.

2026-09-27: Full marketplace and host-product refresh. The distribution
picture changed materially while the repository was idle.

1. **Cursor recovery is submitted.** `https://cursor.com/marketplace/vardoger` serves
   Cursor's explicit **Marketplace Plugin Not Found** page. The plugin is no
   longer publicly installable from the registry, even though the route still
   returns HTTP 200. Direct `pipx` setup remains available. Both supported
   manifests pass their current official schemas. On 2026-09-27 the owner
   submitted the current recovery application and Cursor displayed “Thanks for
   applying” / “We've received your submission.” Clean Cursor acceptance and
   publication remain separate gates.
2. **Claude Code caught up automatically.** The community catalog now pins
   Vardoger to current repository commit `f813e9c` (the 0.3.2 plugin), so the
   expired fallback refresh action is closed. The repo-root custom-marketplace
   manifest has also been synchronized to 0.3.2 in this refresh.
3. **Copilot is ready for review.** Default-marketplace PR #56 was rebased
   onto current upstream, reduced to the exact Vardoger marketplace object and
   README line, force-pushed with lease, and marked ready. Copilot CLI 1.0.88
   clean-installed and listed Vardoger 0.4.0; the PR is mergeable and blocked
   only on required review. The `awesome-copilot` skill remains live.
4. **Cline replaced the submission path.** Legacy issue #1394 is still open
   with no comments, but `cline/marketplace` is now the active PR-based catalog
   for plugins, skills, and MCP servers. The focused MCP entry is submitted as
   PR #143 and upstream validation passes all 204 entries. Cline CLI 3.0.65
   accepted the exact marketplace command and persisted
   `VARDOGER_MCP_PLATFORM=cline`; public Vardoger 0.4.0 then completed an MCP
   initialize/tools-list handshake with all nine tools. Keep the old issue only
   as historical evidence. Cline's macOS ARM64 package currently needs a local
   re-sign because its published binary fails code-signature validation, and
   the MCP installer ignores `--data-dir`; those are upstream host defects, not
   Vardoger failures.
5. **Windsurf became Devin Desktop.** Legacy Cascade paths remain readable.
   Vardoger now also has a separate first-class Devin Local target using only
   its documented, user-enabled ATIF exports plus documented global/project
   rules, skill, and MCP paths. It never inspects private Devin session state;
   clean-profile host acceptance remains account-gated. The owner declined to
   create a Devin account solely for this validation, so synthetic coverage is
   retained and no live acceptance claim is made.
6. **ClawHub is frozen.** The public owner-qualified listing currently reports
   version 0.3.1, security status `Review`, and the mandatory MIT-0 license.
   ClawHub's current skill format explicitly disallows per-skill license
   overrides. On 2026-09-27 the owner declined dual-licensing, retained
   Apache-2.0, and froze this distribution route. Direct OpenClaw installation
   remains supported; do not publish 0.4.0 to ClawHub.
7. **The shared registries remain healthy.** PyPI is now at 0.4.0; the
   official MCP Registry reports 0.4.0 active/latest at its current
   `registry.modelcontextprotocol.io` endpoint; McpMux still carries the
   Vardoger entry. Docker PR #2949 was rebased and refreshed to the peeled
   Vardoger 0.4.0 commit; it remains open, mergeable, and review-required.
8. **Runtime compatibility was re-audited separately from publication.** The
   current working tree fixes Cursor `.mdc` rule delivery, nested Copilot
   `events.jsonl` discovery, and Cline global rules. OpenClaw 2.0 canonical
   SQLite is never queried; an explicit full-read adapter now delegates only
   `sessions.list` and `chat.history` to the official Gateway CLI. Disposable
   clean-profile acceptance passed on OpenClaw 2026.9.6; incremental Gateway
   checkpoints remain intentionally disabled.
9. **The 0.4.0 release is published.** The SemVer minor bump
   reflects new public profile-compiler commands and host integrations without
   removing existing contracts. Package/manifests, generated skills, wheel,
   sdist, and Codex archive agree on 0.4.0; all eight setup targets pass from
   the built wheel. Commit, CI, tag, GitHub release, and trusted PyPI
   publication are complete; public registry updates and host-UI acceptance
   remain distinct gates.

2026-07-10: Added the owner-facing
[`MANUAL_SUBMISSION_RUNBOOK.md`](./MANUAL_SUBMISSION_RUNBOOK.md) with exact
Codex portal copy, Copilot PR review steps, Claude pin-refresh decision logic,
and post-submission verification. Live checks confirmed Copilot PR #56 remains
an untouched draft, Cline #1394 and Docker #2949 remain unchanged, and the
Claude community entry still pins 0.3.1 commit `4831c7a`. Current Anthropic
documentation now says approved entries are re-pinned automatically after
repository pushes and the public catalog syncs nightly. The latest public
catalog bump run preceded Vardoger's 2026-07-09 push, so the plan is to allow
two complete nightly cycles before using the fallback owner form.

2026-07-09: Full marketplace and product-compatibility refresh after the
project had been idle.

1. **Cursor is Live.** The public vardoger listing now resolves at
   [`cursor.com/marketplace/vardoger`](https://cursor.com/marketplace/vardoger).
   The exact approval date is not exposed; 2026-07-09 is the first recorded
   verification in this repository.
2. **Claude Code is Live again.** `vardoger` is present in the current
   [`anthropics/claude-plugins-community`](https://github.com/anthropics/claude-plugins-community)
   catalog after the 2026-05 removal and re-submission. The custom marketplace
   remains a second supported install path.
3. **Codex changed materially.** Current Codex expects the repository catalog
   at `.agents/plugins/marketplace.json`, uses `codex plugin marketplace ...`,
   and now has an [official directory submission process](https://developers.openai.com/plugins/deploy/submission).
   The repository marketplace repair shipped in `0.3.2` and was verified by a
   clean Git-source install. The official submission package is now complete;
   verified identity and owner portal submission remain outstanding.
4. **Another promotion path is available:** the public
   [`github/copilot-plugins`](https://github.com/github/copilot-plugins)
   default marketplace accepts contributions. Vardoger is already live as an
   `awesome-copilot` skill, and focused draft PR #56 now proposes the complete
   plugin to the default marketplace.
5. **Long-tail queues did not move.** Cline issue #1394 and Docker PR #2949
   remain open without reviewer activity. `claudemarketplaces.com` now redirects
   to CrossAI Tools and the former vardoger listing path returns 404.

2026-07-09 release propagation and distribution follow-up:

1. **Official MCP Registry updated to 0.3.2.** The publisher accepted
   `io.github.dstrupl/vardoger@0.3.2`; the public feed reports the new package
   as `status=active` and `isLatest=true`.
2. **ClawHub updated to 0.3.2.** `vardoger-analyze@0.3.2` is live under
   version id `k97bmm4d6dknnpcndy92csz3198a6ktj`, tagged `latest`, with a
   clean moderation verdict. ClawHub still assigns `MIT-0` to the listing
   despite the source skill's Apache-2.0 frontmatter.
3. **Claude remains one release behind.** The community catalog is live but
   still pins commit `4831c7a`, whose manifest is 0.3.1. A catalog refresh is
   worthwhile for 0.3.2; direct and custom installs already resolve current
   `main`.
4. **Issue #30 closed with CI evidence.** The pip-audit exception had already
   been removed in `bcf2390`; main workflow run `29046098418` passed without
   it before the issue was closed.
5. **Codex official submission materials completed.** Public terms, production
   logo, final listing copy, release notes, synthetic fixture, and exactly
   five positive plus three negative tests are tracked under
   `plugins/codex/submission/`.
6. **Copilot and Windsurf distribution advanced.** Draft
   [`github/copilot-plugins#56`](https://github.com/github/copilot-plugins/pull/56)
   adds Vardoger to the default marketplace, and current `main` now carries a
   native Windsurf skill installed by `vardoger setup windsurf`. The installer
   will reach PyPI in the next release after 0.3.2.

2026-05-21: Early probe before the planned 7-day re-check window. **No
marketplace state changed, and there is no useful owner action today.**

1. **Claude Code community catalog** is still waiting on Anthropic's next
   mirror sync. The public mirror still has 1,715 plugins and zero
   `vardoger` / `dstrupl` hits; latest commit remains the 2026-05-13
   bulk sync `2ec490e` that removed the entry. Because the 2026-05-16
   re-submission has not yet had a new mirror sync to ride, this is not a
   failure signal yet. Keep the first meaningful check at ~2026-05-23 and
   the 30-day escalation at ~2026-06-15.

2. **Cursor Plugin Registry** is still absent from all public surfaces:
   `cursor.com/marketplace/vardoger` and `/plugins/vardoger` both resolve
   to 404, and `gh api repos/cursor/plugins/contents/vardoger` still
   returns 404. The 2026-05-16 defense-in-depth re-submit is only five
   days old, so do not re-submit again today; the next useful action is
   the normal 7-day probe around 2026-05-23.

3. **claudemarketplaces.com** still shows 2,566 marketplace entries with
   zero `vardoger` hits, and `/marketplace/vardoger` still returns 404.
   The feedback form was posted 2026-05-16; no additional escalation
   channel exists, so wait through the same 7-day / 30-day window.

4. **Long-tail GitHub queues remain unchanged:** `cline/mcp-marketplace#1394`
   is still `OPEN` with no comments and `updatedAt=2026-04-25T17:46:20Z`;
   `docker/mcp-registry#2949` is still `OPEN`, `REVIEW_REQUIRED`,
   `MERGEABLE`, with no comments/reviews and
   `updatedAt=2026-04-25T17:46:59Z`. The 60-day polling cadence still
   applies; pinging either queue today would add noise without improving
   odds.

2026-05-16: Owner posted the three browser-only actions queued in the
2026-05-15 audit. Drafts in `/tmp/vardoger-marketplace-drafts/` (not
committed) carry the verbatim text used.

1. **Claude Code re-submission** — submitted via
   [`platform.claude.com/plugins/submit`](https://platform.claude.com/plugins/submit)
   with the "re-add request after PR #28 sync regression, not a version
   bump" framing recommended in draft `01`. Probe still returns absent
   the same day (`total=1715 vardoger_hits=0`) which is expected: the
   mirror has had **no new commits since PR #28 on 2026-05-13** (4-day
   quiet), and based on the recent cadence (PR #12 → #28 was 12 days)
   the next bulk sync is realistically 2026-05-20 to 2026-05-27. So the
   real check window opens ~2026-05-23 and closes ~2026-05-30. If still
   absent at 30 days post-submit (~2026-06-15), the escalation path is
   to file the optional `04` issue and contact Anthropic support.

2. **Cursor defense-in-depth re-submission** — submitted via
   [`cursor.com/marketplace/publish`](https://cursor.com/marketplace/publish)
   with the honest "no acknowledgement of 2026-04-20 submit, please
   deduplicate" framing from draft `02`. Public probes still 404 on
   2026-05-16 (`/marketplace/vardoger`, `/plugins/vardoger`,
   `gh api repos/cursor/plugins/contents/vardoger`) — expected; Cursor
   has no public reviewer cadence to anchor an ETA against. Check
   window opens ~2026-05-23 (7d) and closes ~2026-06-15 (30d). If still
   absent at 30 days, the realistic next step is emailing Anysphere
   support directly (no public escalation channel).

3. **claudemarketplaces.com `/feedback`** — submitted via the site's
   form with the neutral "0/2,566 hits, catalog count flat for 9+ days,
   anything we should adjust?" text from draft `03`. Aggregator probe
   still `total=2566 vardoger_hits=0` and per-URL probe still 404 on
   2026-05-16 — expected; the maintainer has to manually triage the
   feedback. Check window opens ~2026-05-23 (7d) and closes ~2026-06-15
   (30d). If still absent at 30 days, this row is genuinely stuck (no
   further escalation channel exists) and we accept that the
   aggregator-discovery path doesn't work for us — not a critical
   surface; no user-install path depends on it.

All other rows (Cline, Docker, curated directory) unchanged from the
2026-05-15 audit. No new mirror commits since PR #28; no Cline / Docker
reviewer movement; no curated-directory inclusion. The Cline / Docker
"60-day cadence" demotion stands.

2026-05-15: Polled every open / watch-only row plus the recently-Live Claude
Code community-catalog row. **One material regression**, three rows
unchanged at zero-activity, two rows still absent from public surfaces.

1. **Claude Code — community catalog: vardoger was removed from the upstream
   mirror in a 2026-05-13 bulk sync.** The probe
   `curl -sL …/anthropics/claude-plugins-community/main/.claude-plugin/marketplace.json`
   now returns 1,715 plugins (was 1,920 on 2026-05-06) and zero entries
   matching `vardoger` or `dstrupl`. Tracing the diff backwards: at commit
   [`7a773c6`](https://github.com/anthropics/claude-plugins-community/commit/7a773c6)
   (2026-05-01, *"sync: 1920 plugins (+0)"*) our entry was still present —
   `{"name": "vardoger", "source": {"source": "url", "url": "https://github.com/dstrupl/vardoger.git", "sha": "da14439…"}, "homepage": "…/plugins/claude-code"}` — and at
   [`2ec490e`](https://github.com/anthropics/claude-plugins-community/commit/2ec490e)
   (2026-05-13, [PR #28](https://github.com/anthropics/claude-plugins-community/pull/28),
   *"Bulk sync: 666 plugin entries (453 updated, 4 added, 209 cleaned up)"*)
   it was gone. PR #28's body breaks the 666 down as "453 existing entries
   updated, 4 new entries added, 209 entries removed (clean-up), 1149
   entries already in sync (no change)" — so we were one of the 209
   cleaned-up entries. The PR body provides no per-entry rationale and the
   diff is a single 561-add / 2647-delete edit to `marketplace.json` with no
   commit message detail. **Initial hypothesis disproved:** first guess was
   that Anthropic's new `scan-plugins` action (added 2026-05-04 in
   [PR #19](https://github.com/anthropics/claude-plugins-community/pull/19),
   which evaluates plugins against the
   [Anthropic Software Directory Policy](https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy))
   flagged the `analyze` skill for reading Claude session JSONLs under
   `~/.claude/projects/`, since policy clause 1.F prohibits "query[ing] or
   extract[ing] data from Claude's memory, chat history, conversation
   summaries, or user-generated or uploaded files." Disproved by sampling
   the surviving 1,715 entries: ~409 of them describe themselves as
   reading or persisting Claude session content — `remember`, `claude-cognis`,
   `munin-memory`, `notion-memory`, `shipwright-brain`, `agent-knowledge`
   ("Cross-session memory for AI coding agents"), `agent-recall`,
   `auto-memory`, and `ido4shape` (the very plugin from the
   [`anthropics/claude-code#45153`](https://github.com/anthropics/claude-code/issues/45153)
   sync-lag thread) all survived. Clause 1.F is being applied much more
   leniently in practice than its plain text suggests — local on-disk
   session JSONLs that the user explicitly grants access to are evidently
   considered out of scope. So scan-plugins is not the proximate cause.
   The I1–I11 invariants are also not the cause — name `vardoger` matches
   I11, no hidden Unicode (I10), `https://` URL on the `github.com`
   allowlist (I4), well-formed 40-char SHA (I5), description above 10
   chars (I3); the manifest at SHA `da14439` is structurally identical to
   current `main` (only `version: "0.3.0" → "0.3.1"` differs).

   **Sync-regression hypothesis (current best).** Sampling the 209 removed
   entries by hand: they include `claude-skills` (*"205 production-ready
   Claude Code skills … the most comprehensive open-source library"*),
   `claude-flow` (9-skill cognition framework), `figma-to-flutter`,
   `dora-compliance` / `eu-ai-act-compliance` / `hipaa-compliance`,
   `pdf-forge`, `slack-enterprise`, even `socials` (whose description
   begins *"Official Claude Code plugin for Socials (Brainrot
   Creations)"*) — none of these read like accidental admissions that
   should be culled on quality grounds. The single largest removal group
   was `CSOAI-ORG` losing 16 entries from one author at once, which looks
   author-scoped rather than per-plugin-quality-scoped. Combined with the
   sync's anomalously small "+4 added" (vs PR #12 which added 285 and
   typical recent syncs which add tens), this looks much more like a
   regression in Anthropic's internal sync pipeline than a deliberate
   quality / policy decision against any individual entry. We're caught
   in collateral damage, not flagged for cause.

   **Recovery path is unchanged but the rationale is stronger.** Re-submit
   via [`platform.claude.com/plugins/submit`](https://platform.claude.com/plugins/submit)
   (the README's `clau.de/plugin-directory-submission` URL is NXDOMAIN —
   confirmed in closed
   [issue #22](https://github.com/anthropics/claude-plugins-community/issues/22)
   on 2026-05-05). The mirror has no scheduled cron workflow — checked
   `/repos/anthropics/claude-plugins-community/actions/workflows`, which
   lists only `Close External PRs`, `Policy Fixtures`, and `Validate
   Plugins` as active. Bulk syncs like PR #28 are manually pushed by
   Anthropic's internal pipeline (Tobin South authored the merge commit),
   so there is no auto-recovery path; re-submission via the form is the
   only owner-side action. **One material risk:** active bug
   [`anthropics/claude-code#45051`](https://github.com/anthropics/claude-code/issues/45051)
   ("Plugin marketplace serves oldest version instead of latest when
   multiple submissions exist") documents that re-submitting the same
   plugin name creates a second `Published` dashboard row instead of
   superseding the first, and the Claude Code resolver picks the
   *oldest* row. For us, the original `Published` row may still exist on
   the dashboard even though our `marketplace.json` entry was culled, so
   re-submission could create a duplicate. The author of issue #29
   (`manuelschipper/nah`, opened 2026-05-15) explicitly avoids re-submitting
   their plugin because of #45051. Mitigation when re-submitting: in the
   form's free-text fields (if any), note that the prior submission was
   culled in PR #28 and we're requesting a re-add (not a version bump),
   so Anthropic's reviewer can deduplicate manually. If two rows end up
   coexisting and the resolver serves the stale one, in-product
   `/plugin install vardoger` will install at SHA `da14439` (v0.3.0-ish) —
   acceptable degraded behaviour; `pipx install vardoger` and the
   self-hosted custom marketplace below remain accurate fallbacks.

   The custom-marketplace row immediately below is unaffected (the
   `.claude-plugin/marketplace.json` we host at the repo root is
   self-served — `/plugin marketplace add dstrupl/vardoger` →
   `/plugin install vardoger@vardoger` still works without involving
   Anthropic's pipeline).

2. **Cline #1394 and Docker #2949 — both rows look "submitted, awaiting
   review" on paper but the underlying queues are effectively
   unprocessed.** Two new pieces of evidence push these rows from "polite
   wait" to "practically blocked indefinitely":

   - **Cline marketplace**:
     [`search/issues?q=repo:cline/mcp-marketplace+is:issue+is:open`](https://api.github.com/search/issues?q=repo:cline/mcp-marketplace+is:issue+is:open)
     reports **1,377 open issues** total, of which **1,230 are older than
     our #1394 (created 2026-04-20)**. The recent surface-level activity
     (~20 issues batch-closed on 2026-05-03 as `COMPLETED`) is misleading:
     all 20 in that batch were closed within a ~30-second window
     (`closedAt` 2026-05-03T09:47:16Z–09:47:53Z) which reads as a manual
     mass-close of duplicates / withdrawn entries, not steady reviewer
     triage. Comment on one (#1471, "Workflow Connector MCP") confirms
     it: the submitter posted *"项目已转为私有商用"* (project transferred
     to private commercial use, no longer publicly distributed) so the
     close was a self-withdrawal. The newer issues that got closed in
     that batch were 3–9 days old at close time; ours is 25 days old and
     has been skipped over entirely. Net: ours is buried in a long-tail
     queue that hasn't seen genuine triage activity reach it. Pinging
     would not move it; the marketplace process is functionally broken
     for plugins that aren't in the latest few weeks of submissions.

   - **Docker MCP Registry**: [`gh pr list --repo docker/mcp-registry --state merged --limit 200`](https://github.com/docker/mcp-registry/pulls?state=closed)
     shows **199 of the last 200 merged PRs** are automated `chore:
     update pin for X` bot commits (12 of them merged today alone). The
     **single** non-chore PR in the last 200 merges was
     [PR #3341](https://github.com/docker/mcp-registry/pull/3341)
     (*"Fix astro-docs tools json and add validation"*, merged 2026-05-11
     — a bug fix to an existing entry, not a new server add). Open backlog
     of non-chore PRs is **185**, of which **150 are older than our
     #2949** (some dating back to 2026-02-12, ~3 months ago). So Docker's
     review pipeline currently merges new server submissions at a rate of
     ~zero per 200 merges; the registry is functionally an
     auto-bumped-pins pipeline with new submissions accumulating in a
     reviewer queue that does not appear to drain. Same conclusion as
     Cline: pinging is counterproductive.

   - **Cursor public probes**: `cursor.com/marketplace/vardoger` → 404,
     `cursor.com/plugins/vardoger` → 308 → 404,
     `gh api repos/cursor/plugins/contents/vardoger` → 404 all still
     return absent on 2026-05-15. The 2026-05-04 defense-in-depth
     re-submission window has been open for 11 days with no signal from
     the original 2026-04-20 form submit; the row stays in the
     owner-only re-submission bucket alongside the new Claude Code
     action.

   **Operational implication for the next session:** demote both Cline
   and Docker from "poll reviewer queues" to "long-tail / indefinite —
   re-check at 60 days, not 30". Time spent pinging or polling either is
   strictly wasted. If we want to expand actual reach in the meantime,
   the productive directions are (a) getting the Claude Code community
   catalog re-submitted (owner-only), (b) any new marketplace surface
   that appears in the ecosystem, or (c) accepting that the custom-marketplace
   / `pipx install` paths are the realistic distribution mechanism for
   2026.

3. **claudemarketplaces.com aggregator — still 0 hits across 2,566 entries.**
   18 days after our `.claude-plugin/marketplace.json` landed on `main`
   (2026-04-27), the aggregator's daily GitHub crawl has not picked us up
   (nor has the catalog grown, which suggests the crawl is running but
   filtering us out, not just stalled). Per-URL probe
   `https://claudemarketplaces.com/marketplace/vardoger` still 404. Backing
   repo (`noobsaire/claudemarketplaces`) has issues disabled, so the only
   contact channel is the site's `/feedback` form — owner action, draft
   text already prepared in the row body below.

4. **All Live rows verified clean against vardoger 0.3.1.** PyPI listing
   `0.3.1`; Official MCP Registry feed `version: 0.3.1`, `packages[0].version: 0.3.1`,
   `status: active`, `isLatest: true`; McpMux still tracked at
   [`495adbc`](https://github.com/mcpmux/mcp-servers/commit/495adbc131a7ea2acd8df29869b391cc2cb05cbe);
   awesome-copilot still publishing the skill at
   `raw.githubusercontent.com/github/awesome-copilot/main/skills/vardoger-analyze/SKILL.md`;
   Claude Code, Codex, Copilot self-hosted custom marketplaces unchanged.
   `pyproject.toml` still at `version = "0.3.1"`, `git describe`
   `v0.3.1`, repo HEAD `1e0bc8f` (two commits past the v0.3.1 tag, both
   doc-only). Net: no version-freshness defects this pass.

2026-05-06: Audited the five overdue / routine rows. Three material findings:

1. **Claude Code catalog: we were polling the wrong repo.** The `2026-04-27` pass assumed `anthropics/claude-plugins-official` is the catalog Claude Code clients read and kept downgrading the row while waiting for vardoger to land in its `external_plugins/`. In fact that repo is described as *"Official, Anthropic-managed directory of high quality Claude Code Plugins"* — a curated tier-2 list, not the discovery catalog. The repo Claude Code clients actually read (and which `clau.de/plugin-directory-submission` feeds) is `anthropics/claude-plugins-community`: *"Read-only mirror — submit plugins at clau.de/plugin-directory-submission"*, 1,920 plugins at HEAD. Vardoger has been in that mirror since the [2026-04-28 sync `4749e7a`](https://github.com/anthropics/claude-plugins-community/commit/4749e7a) (*"sync: 1921 plugins (+285)"*), pinned at our SHA [`da14439`](https://github.com/dstrupl/vardoger/commit/da14439) (the 2026-04-23 McpMux review fix), homepage `https://github.com/dstrupl/vardoger/tree/main/plugins/claude-code`. So the plugin-submissions dashboard's **Published** badge on 2026-04-25 *was* the real "your plugin is now in the catalog Claude Code clients read" signal after all — the 2026-04-27 revert was based on a wrong premise. Corrected here by splitting the single row into two: **Claude Code — community catalog** (Live, 2026-04-28) and **Claude Code — curated directory** (Not started, tier-2, no SLA, no escalation channel — watch-only). One follow-on observation worth recording for future rows: our pinned SHA in the mirror (`da14439`, 2026-04-23) is six days behind our current `main` HEAD ([`60a0bf4`](https://github.com/dstrupl/vardoger/commit/60a0bf4), 2026-04-29). The mirror re-syncs capture new plugins but do not bump existing `source: url` entries to a newer SHA — [`anthropics/claude-code#45153`](https://github.com/anthropics/claude-code/issues/45153) (comment 2026-04-25 by `b-coman`) documents the same lag for `ido4shape` and reports no working "update existing submission" dashboard flow. So the `v0.3.1` release is reachable today via the custom marketplace row below and `pipx install vardoger`, but users discovering via the Claude Code `/plugin` Discover tab currently get the 0.3.0 tree; a refresh will require whatever update mechanism Anthropic builds into the submissions dashboard (tracked under that upstream issue, not here).

2. **claudemarketplaces.com ownership was wrong in the 2026-04-27 note.** The row attributed the site to `@mertduzgun` at `mertbuilds/claudemarketplaces.com`, but `mertbuilds/claudemarketplaces.com` does not exist and `@mertduzgun` has 0 public repos. The actual maintainer is `@noobsaire` (Marvih Ray) at [`noobsaire/claudemarketplaces`](https://github.com/noobsaire/claudemarketplaces) — same README wording (*"automatically searches GitHub daily to discover repositories with `.claude-plugin/marketplace.json` files"*), same "independent project, not affiliated with Anthropic" disclaimer on the site. **Issues are disabled on the real repo**, so the fallback escalation path described in the 2026-04-27 note ("open an issue or use the /feedback page") is incorrect — only the `/feedback` page is available. Probed the site's public catalog endpoint `https://claudemarketplaces.com/api/marketplaces` (JSON array of 2,566 marketplaces): `grep -c vardoger` → 0, so we're definitively not indexed yet, and the crawl has had nine days to pick us up since the manifest landed on 2026-04-27. Net: attribution corrected below, escalation path narrowed to `/feedback` only, decision deferred pending owner action (requires a browser — not something this session can do).

3. **Cursor, Cline MCP, and Docker MCP all unchanged.** `gh pr view 2949 --repo docker/mcp-registry` still `OPEN` / `REVIEW_REQUIRED`, zero comments (last updated 2026-04-25); `gh issue view 1394 --repo cline/mcp-marketplace` still `OPEN`, zero comments (last updated 2026-04-25); Cursor public probes (`cursor.com/marketplace/vardoger` → 404, `cursor.com/plugins/vardoger` → 308 → 404, `gh api repos/cursor/plugins/contents/vardoger` → 404) all still absent. The defense-in-depth re-submission window for the Cursor form opened 2026-05-04 (two weeks after the original submit) — flagged in the Cursor row below for the next owner session.

2026-04-28 (Cursor): **The `cursor.com/marketplace/publish` page is submit-only — it does not expose a my-submissions list, despite the doc previously implying otherwise.** Verified by the project owner logging into the dashboard: the URL is purely a submission form, with no view of items already submitted. So our **Submitted | 2026-04-20** status is unverifiable from the publisher side. Switched to public-surface probes: `curl -sI https://cursor.com/marketplace/vardoger` returns `HTTP/2 404`; `curl -sI https://cursor.com/plugins/vardoger` returns `HTTP/2 308` redirecting to `/marketplace/vardoger` (i.e. a slug-resolver redirect that 404s on the next hop, confirming no listing); searching `cursor.com/marketplace?search=vardoger` returns HTTP 200 but `vardoger` only appears in the page's Next.js router state echo (the search query itself), no listing card. Also evaluated [`github.com/cursor/plugins`](https://github.com/cursor/plugins) as a possible parallel path (Cursor's official plugin spec + curated catalog repo, schema docs at `docs/`, individual plugin folders at the root mirroring our `plugins/cursor/` layout one-for-one). **Not viable today**: 15 open community plugin PRs (e.g. `#27` Initial project setup `2026-02-23`, `#29` Excalidraw `2026-02-25`, `#32` continual-learning fix `2026-02-28`, … `#59` mem-forever `2026-04-26`), every one of them carrying `reviewDecision: -` (no review at all), no labels, no triage; the only merged PRs in the trailing 20 are by `maloneya` and `ericzakariasson` (Cursor employees). Community submissions there sit even longer than the form, so opening one for vardoger is a strictly worse copy of the path we're already on. Net for the row: keeping the status at **Submitted** (we can neither confirm nor disprove the 2026-04-20 form submission), updated the per-marketplace section with the actual verification probes, dropped the "log into the dashboard and check" instruction from "Next session pickup" (it isn't possible), and replaced it with the two public probes plus a fallback re-submission note in case the original form submit silently failed.

2026-04-28 (awesome-copilot): **`github/awesome-copilot#1461` merged.** [`aaronpowell`](https://github.com/aaronpowell) (one of the two maintainers we pinged in the 2026-04-27 stale-review comment) approved the PR at 03:45:35Z and merged it 29 seconds later at [03:46:04Z](https://github.com/github/awesome-copilot/pull/1461) into `staged` as merge commit [`2f4f41b8`](https://github.com/github/awesome-copilot/commit/2f4f41b8bdeae0a96a4370f9d77358eafec4fe8f). The maintainer never bothered dismissing the stale `github-actions` `CHANGES_REQUESTED` review (`PRR_kwDOO6BQUc73Iv1W`) we asked about — they just stacked an `APPROVED` review on top, which GitHub treats as overriding the prior block. Side effect: `gh pr view` still reports `reviewDecision: CHANGES_REQUESTED` even though `state: MERGED`, so any future poll-by-`reviewDecision` check needs to also look at `state` to avoid a false "still blocked" reading. Verified the publish pipeline already ran end-to-end — `https://raw.githubusercontent.com/github/awesome-copilot/main/skills/vardoger-analyze/SKILL.md` returns `HTTP/2 200` and the `docs/README.skills.md` index on `main` carries the `vardoger-analyze` row with the install snippet `gh skills install github/awesome-copilot vardoger-analyze`. (Worth recording for future submissions: skills that ship under `skills/` do *not* get an entry in `.github/plugin/marketplace.json` — that file's `plugins[]` array is for plugin *bundles* only, currently 73 entries, and individual skills are intentionally absent. Discovery for skill submissions happens via `docs/README.skills.md` + the `gh skills install` CLI, so seeing zero `vardoger` mentions in `marketplace.json` after the merge is correct, not a publish gap.) Row flipped from **Submitted** → **Live**; matching `[ ]` ticked in `PRD.md` Phase 4. Removed the `awesome-copilot` bullet from the "Next session pickup → Poll reviewer queues" list. No further maintenance until vardoger ships a breaking change to the `analyze` skill or the Copilot session-state path.

2026-04-27: Discovered the **Claude Code Plugins** row had been flipped to **Live** prematurely on 2026-04-25 — the `Published` badge on the [claude.ai plugin-submissions dashboard](https://claude.ai/settings/plugins/submissions) only means "submission accepted and validated by Anthropic," it does NOT mean the plugin is merged into the `anthropics/claude-plugins-official` catalog that Claude Code clients actually read. Verified against [`https://raw.githubusercontent.com/anthropics/claude-plugins-official/main/.claude-plugin/marketplace.json`](https://raw.githubusercontent.com/anthropics/claude-plugins-official/main/.claude-plugin/marketplace.json): as of 2026-04-27 the catalog contains 160 plugins (15 under `external_plugins/` — `asana`, `context7`, `discord`, `fakechat`, `firebase`, `github`, `gitlab`, `greptile`, `imessage`, `laravel-boost`, `linear`, `playwright`, `serena`, `telegram`, `terraform`) and **vardoger is not among them**, confirming the in-product `/plugin` Discover tab's report. Split the single Claude Code row into two parallel rows (matching the Codex and Copilot patterns): **Claude Code — official directory** (re-downgraded to **Submitted** — awaiting catalog merge) and **Claude Code — custom** (new, **Live (self-served)**). Added `.claude-plugin/marketplace.json` at the repo root — schema matches the Anthropic-published file (string `source: "./plugins/claude-code"`, keys limited to the vocabulary actually used across the 160 official entries: `name`, `description`, `version`, `author`, `category: productivity`, `keywords`, `source`, `homepage`, `license`). Users install via `/plugin marketplace add dstrupl/vardoger` then `/plugin install vardoger@vardoger`. Monorepo layout is fine: the marketplace root is the repo root, plugin root is `./plugins/claude-code` relative to it (pattern mirrors Anthropic's own `./plugins/agent-sdk-dev` etc.). Documented the new install path in `plugins/claude-code/README.md`. Matching Phase 4 checkbox updated in `PRD.md`. Also added a new row for [**claudemarketplaces.com**](#claudemarketplacescom) — a third-party community aggregator that crawls GitHub daily for repos containing `.claude-plugin/marketplace.json` files and lists them automatically (no submission, no PR). Row seeded at **Pending ingestion (auto)**; the same manifest commit that served the custom row above is all the action needed — next poll ~2026-04-29 confirms the crawl picked us up.

Pass 3 (2026-04-25 late PM): Followed through on `github/awesome-copilot#1461` to get every pre-merge check green. Addressed the `skill-check` validator warning "No numbered workflow steps" by inspecting the validator source at [`dotnet/skills` `eng/skill-validator/src/Check/SkillProfiler.cs`](https://github.com/dotnet/skills/blob/main/eng/skill-validator/src/Check/SkillProfiler.cs) (regex is `^\d+\.\s`, multiline) and adding a numbered workflow overview section to `skills/vardoger-analyze/SKILL.md` that mirrors the existing detailed `## Steps` section. Then rebased the branch onto `upstream/staged` so the PR diff only touches the files the PR actually introduces — the old base (`63d08d5 chore: publish from staged` on `main`) had drifted far enough from current `staged` that the PR appeared to touch ~750 unrelated files. Post-rebase the PR shows a single file (`skills/vardoger-analyze/SKILL.md`) across four commits: `35db99f` (initial add), `b7a7c5a` (Copilot session-state path fix — was `1c7b29d` before the rebase rewrote it), `a7ab430` (numbered workflow overview), and `1776546` (regenerated `docs/README.skills.md` to include the new row — required by the `validate-readme` CI job which runs `npm start` and fails on any diff). One rabbit-hole worth recording: the first `validate-readme` recovery attempt also committed an "edit" to `docs/README.agents.md` that had been silently produced by running `npm start` offline — the generator drops the MCP catalog link column (`[apify](https://github.com/mcp/…)` → bare `apify`) when it can't reach GitHub's MCP catalog at runtime, so an offline regen looks like a real diff but is actually a network-dependent false positive; reverted the commit once the with-network regen produced the identical bytes already on `staged`. Final state: `validate-readme`, `skill-check`, `codespell`, and `check-line-endings` all pass. PR is still `BLOCKED` from merge by the same stale `github-actions` `CHANGES_REQUESTED` review (`PRR_kwDOO6BQUc73Iv1W`) left behind when the PR originally targeted `main` — the `check-pr-target` workflow only triggers on `opened` events so it never dismissed itself after the `staged` retarget. Posted a comment on the PR explaining the situation and pinging `@aaronpowell` and `@dvelton` asking a maintainer to dismiss the stale review ([issuecomment-4320268413](https://github.com/github/awesome-copilot/pull/1461#issuecomment-4320268413)).

Pass 2 (2026-04-25 PM): Audited every open submission and every Live listing for version-freshness vs. `vardoger 0.3.1`. Fixed four real defects that would otherwise surface to reviewers or end users:

- **`github/awesome-copilot#1461`**: PR description said "verified against `vardoger 0.2.1`" and "PyPI current version 0.2.1" (stale from the 2026-04-21 submission). The submitted `SKILL.md` also referenced `~/.copilot/history-session-state/`, which does not exist — the real CLI path is `~/.copilot/session-state/` (see `src/vardoger/history/copilot.py`). Edited the PR body to reference 0.3.1 and the correct path; pushed a fix to `dstrupl:add-vardoger-analyze-skill` correcting both places in the submitted `SKILL.md` (this commit was originally `1c7b29d`; the Pass 3 rebase onto `upstream/staged` rewrote it to [`b7a7c5a`](https://github.com/dstrupl/awesome-copilot/commit/b7a7c5a), which is the SHA reachable on the PR branch now). Also fixed the mirrored typo on line 59 of `plugins/copilot/README.md` in this repo.
- **`cline/mcp-marketplace#1394`**: issue body had the same stale "PyPI current version 0.2.1" line (submitted 2026-04-20 when PyPI was 0.2.1). Edited to 0.3.1.
- **`docker/mcp-registry#2949`**: `source.commit` was pinned to `1090cf27ee75bec233b78c7234c56d68b30f6651`, which is the **annotated tag object SHA** of `v0.3.1`, not the peeled commit SHA. The validator only does a regex check (`^[a-f0-9]{40}$`) so it passed, but `source.commit` is supposed to be a commit SHA. Fixed to `98c9006f87880d907944557d343028f2b53cf635` (`git rev-list -1 v0.3.1`) in both `plugins/docker-mcp/server.yaml` and the submission branch (pushed [`ca30a5d`](https://github.com/dstrupl/mcp-registry/commit/ca30a5d) to `dstrupl:add-vardoger`); updated the PR description to explain the correction. Also corrected `plugins/docker-mcp/README.md` step 2 to recommend `git rev-list -1 v0.3.1` (or `git rev-parse v0.3.1^{}`) instead of `git rev-parse v0.3.1` (which returns the tag object SHA for annotated tags).
- **McpMux tracked copy**: re-fetched the file at [`mcpmux/mcp-servers@main:servers/io.github-dstrupl-vardoger.json`](https://github.com/mcpmux/mcp-servers/blob/main/servers/io.github-dstrupl-vardoger.json). Upstream post-merge renamed the field `icon: "🪞"` → `logo: "https://avatars.githubusercontent.com/u/4134230?v=4"` (the `dstrupl` GitHub avatar — verified via the GitHub users API) and reformatted compact arrays/objects to multi-line. Overwrote `plugins/mcpmux/vardoger.json` with the upstream-current bytes so our tracked copy matches what's actually live.

**ClawHub findings (not fixable by republishing)**: the listing shows `latestVersion.license: "MIT-0"` despite our `SKILL.md` frontmatter carrying `license: Apache-2.0` (uploaded verbatim — the published `SKILL.md` sha256 `1bba696e…` matches the local file byte-for-byte). Inspected the CLI (`npx clawhub publish --help`, ClawHub CLI `v0.9.0 (4cc8e7d9)`): **there is no `--license` flag on `publish` or `sync`**, and ClawHub does not honor frontmatter `license:` — the listing was auto-assigned MIT-0. Additionally, the post-publish security scan has resolved (not "pending"): moderation verdict is `suspicious` with reason codes `suspicious.llm_suspicious` + `suspicious.vt_suspicious`. Reading the scan output, both scanners correctly describe the skill's real behavior — "high-privilege access to private data and the requirement to bypass sandbox protections for global file writes represent significant security and privacy risks" — and the rating is informational, not a hide. Republishing will not change either field. Resolving the license requires either a ClawHub support ticket or an owner-dashboard setting; the "suspicious" flag is ClawHub's honest assessment of a skill that legitimately needs broad `$HOME` read/write. Documented both facts on the ClawHub row.

**Clean submissions verified against 0.3.1** (no change needed): PyPI (`0.3.1` live; `mcp-name: io.github.dstrupl/vardoger` marker present in the long_description); Official MCP Registry (`curl …?search=vardoger` → `version: 0.3.1`, `packages[0].version: 0.3.1`, `status: active`, `isLatest: true`); McpMux (no version pin; runtime uses `vardoger` on PATH); Codex + Copilot custom marketplaces (both `source: "."` / `"local"`, install from `main@0.3.1`); Cursor Plugin Registry and Claude Code Plugins (manifests on `main` are `0.3.1`; runtime uses `uvx vardoger mcp` / git-clone of our repo, so end-users get 0.3.1 regardless of what the listing metadata snapshotted).

Pass 1 (2026-04-25 AM): **Claude Code Plugins** flipped to **Live** — the [claude.ai plugin-submissions dashboard](https://claude.ai/settings/plugins/submissions) now shows the Vardoger listing with a **Published** badge (submitted 2026-04-20, went live 2026-04-25). Row flipped from **Submitted** to **Live**; matching Phase 4 checkbox ticked in `PRD.md`. Also polled the remaining reviewer queues to re-verify their states: `github/awesome-copilot#1461` still OPEN with `reviewDecision=CHANGES_REQUESTED` (the lingering bot review) and no new human comments since 2026-04-21; `cline/mcp-marketplace#1394` still OPEN with zero comments; `docker/mcp-registry#2949` still OPEN with `reviewDecision=REVIEW_REQUIRED` and no comments. "Last checked" dates bumped to 2026-04-25 for those three rows; Cursor Plugin Registry has no public review API so its "Last checked" stays at 2026-04-22. Pruned the stale "Ready-to-publish — owner action required" pickup section — all three of its items (Official MCP Registry, Docker MCP Registry, ClawHub) were completed in the 2026-04-24 sweep and are already reflected in the table above.

Previous refresh (2026-04-24): Cut `vardoger 0.3.1` on PyPI and used the release to unblock the remaining MCP-registry surfaces in a single sweep: (1) published to the **Official MCP Registry** as `io.github.dstrupl/vardoger@0.3.1` — row flipped from **Not started — prep complete** to **Live**; (2) opened the **Docker MCP Registry** PR ([docker/mcp-registry#2949](https://github.com/docker/mcp-registry/pull/2949)) with `source.commit` pinned to the `v0.3.1` release SHA `1090cf27` and both `go run ./cmd/validate` + `go run ./cmd/build --tools vardoger` passing locally (9 tools discovered) — row flipped to **Submitted**; (3) republished the OpenClaw skill as `vardoger-analyze@0.3.1` (publish id `k97ak6n0cc882ajv2x9tb9s7gs85ekp4`) so the listing carries the explicit `license: Apache-2.0` — row's "Live on" date rolled forward. Earlier: added a runtime `Dockerfile` + `.dockerignore` at the repo root plus tracked `plugins/docker-mcp/server.yaml` / `README.md`; McpMux [PR #113](https://github.com/mcpmux/mcp-servers/pull/113) merged as [`495adbc`](https://github.com/mcpmux/mcp-servers/commit/495adbc131a7ea2acd8df29869b391cc2cb05cbe) — row flipped to **Live**; vardoger now reaches Cursor, Claude Desktop, VS Code, and Windsurf via the McpMux desktop gateway.

Earlier (2026-04-23): addressed @its-mash's review on PR #113 by switching the `VARDOGER_MCP_PLATFORM` input from free-text to a `select` with explicit options (seven supported platforms plus an "Auto-detect (default)" empty-value entry); mirrored the change in our tracked copy at `plugins/mcpmux/vardoger.json`.

Earlier (2026-04-22): ClawHub flipped to **Live (self-served)** the same day as `vardoger-analyze@0.3.0`; Windsurf re-verified (still no public submission); three cross-vendor MCP registry rows added (`modelcontextprotocol/registry`, McpMux, Docker MCP Registry); McpMux PR opened ([mcpmux/mcp-servers#113](https://github.com/mcpmux/mcp-servers/pull/113)) — row flipped to **Submitted**.

At-a-glance table — click any marketplace name for the full submission
history, surface details, and "last checked" context.

| Marketplace | Plugin root | Status | Submitted | Live on | Link |
| --- | --- | --- | --- | --- | --- |
| [**PyPI**](#pypi) | (repo root) | Live | 2026-04-20 | See PyPI release history | [pypi.org/project/vardoger](https://pypi.org/project/vardoger/) |
| [**Grok Build (formerly Cursor) Plugin Registry**](#cursor-plugin-registry) | `plugins/cursor/` | Submitted — recovery unanswered ~3 months; support follow-up due | 2026-04-20 (orig); 2026-05-16; 2026-09-27 (current recovery) | Formerly live by 2026-07-09; missing since 2026-09-27 | [public route](https://cursor.com/marketplace/vardoger) |
| [**Claude Code — community catalog**](#claude-code--community-catalog) | `plugins/claude-code/` | Live — stale pin (0.3.2); owner re-pin to 0.4.1 due | 2026-04-20 (orig); 2026-05-16 (re-submit) | Re-add verified 2026-07-09 | [catalog](https://github.com/anthropics/claude-plugins-community/blob/main/.claude-plugin/marketplace.json) |
| [**Claude Code — curated directory**](#claude-code--curated-directory) | `plugins/claude-code/` | Not started (watch-only) | — | — | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) |
| [**Claude Code — custom**](#claude-code--custom) | `plugins/claude-code/` | Live (self-served; 0.4.1 on main) | 2026-04-27 | 2026-04-27 | `/plugin marketplace add dstrupl/vardoger` |
| [**Codex — custom**](#codex--custom) | `.agents/plugins/` + `plugins/codex/` | Live (self-served) | 2026-07-09 | 2026-07-09 | `codex plugin marketplace add …` |
| [**Codex — official directory**](#codex--official-directory) | `plugins/codex/` | Blocker may be lifted — 0.4.1 manifest released; owner Skills-only submission pending | — | — | [submission package](plugins/codex/submission/README.md) |
| [**GitHub Copilot CLI — custom**](#github-copilot-cli--custom) | `plugins/copilot/` | Live (self-served) | 2026-04-20 | 2026-04-20 | `copilot plugin marketplace add …` |
| [**GitHub Copilot CLI — `awesome-copilot`**](#github-copilot-cli--awesome-copilot) | `plugins/copilot/` | Live | 2026-04-21 | 2026-04-28 | [PR #1461](https://github.com/github/awesome-copilot/pull/1461) |
| [**GitHub Copilot CLI — default marketplace**](#github-copilot-cli--default-marketplace) | `plugins/copilot/` | Ready for review — mergeable; entry bumped to 0.4.1 (2026-12-21) | 2026-07-09 | — | [PR #56](https://github.com/github/copilot-plugins/pull/56) |
| [**Devin Local / legacy Windsurf**](#windsurf-mcp-store) | `plugins/devin/` + `plugins/windsurf/` | Direct integration released; Cascade removed, `windsurf` target routed to `devin` in 0.4.1; live Devin acceptance account-gated | — | — | [Devin guide](plugins/devin/README.md) / [legacy guide](plugins/windsurf/README.md) |
| [**Official MCP Registry**](#official-mcp-registry) | `plugins/mcp-registry/` | Live (0.4.1 latest) | 2026-04-24 | 2026-12-21 (current release) | [registry feed](https://registry.modelcontextprotocol.io/v0.1/servers?search=vardoger&limit=10) |
| [**McpMux community registry**](#mcpmux-community-registry) | `plugins/mcpmux/` | Live — update PR #461 open | 2026-04-22 | 2026-04-24 | [PR #113](https://github.com/mcpmux/mcp-servers/pull/113) / [PR #461](https://github.com/mcpmux/mcp-servers/pull/461) |
| [**Docker MCP Registry**](#docker-mcp-registry) | `plugins/docker-mcp/` | Blocked — upstream repo archived; PR refreshed to 0.4.1 | 2026-04-24 | — | [PR #2949](https://github.com/docker/mcp-registry/pull/2949) |
| [**Cline legacy MCP queue**](#cline-mcp-marketplace) | `plugins/cline/` | Closed as superseded (2026-12-21) | 2026-04-20 | — | [issue #1394](https://github.com/cline/mcp-marketplace/issues/1394) |
| [**Cline current marketplace**](#cline-mcp-marketplace) | `plugins/cline/` | Submitted — upstream dormant; no further investment | 2026-09-27 | — | [PR #143](https://github.com/cline/marketplace/pull/143) |
| [**OpenClaw ClawHub**](#openclaw-clawhub) | `plugins/openclaw/skills/analyze/` | Frozen at 0.3.2 (clean scan, MIT-0); direct install supported | 2026-04-22 | Freeze decision 2026-09-27 | [public listing](https://clawhub.ai/dstrupl/vardoger-analyze) |
| [**claudemarketplaces.com / CrossAI Tools**](#claudemarketplacescom) | `.claude-plugin/marketplace.json` | Unavailable (redirect + 404) | 2026-04-27 (manifest); 2026-05-16 (/feedback) | — | [crossaitools.com](https://crossaitools.com) |
| [**skills.sh — first-party listing**](#skillssh--first-party-listing) | (repository skills) | Not started (planned) | — | — | `npx skills add dstrupl/vardoger` |
| [**GitHub repository topics**](#github-repository-topics) | (repo settings) | Done (14 topics, 2026-12-21) | — | — | [repository](https://github.com/dstrupl/vardoger) |
| [**pi package gallery**](#pi-package-gallery) | `plugins/pi/` | Not started — package skeleton on `main`; publish after 0.5.0 | — | — | [pi.dev/packages](https://pi.dev/packages) |
| [**OpenCode community catalogs**](#opencode-community-catalogs) | — (pending OpenCode support) | Not started (planned) | — | — | — |
| [**Google Antigravity Marketplace**](#google-antigravity-marketplace) | — (pending Antigravity support) | Not started (planned) | — | — | — |
| [**JetBrains Junie extensions**](#jetbrains-junie-extensions) | — (pending Junie support) | Not started (planned) | — | — | [junie-extensions](https://github.com/JetBrains/junie-extensions) |

## Per-marketplace details

### PyPI

- **Surface:** `pipx install vardoger`
- **Plugin root:** repo root

See [PyPI release history](https://pypi.org/project/vardoger/#history) for
published package versions. The 0.5.0 release adds Pi, GitHub Copilot in VS Code,
and OpenCode V2. Release notes:
[v0.1.0](https://github.com/dstrupl/vardoger/releases/tag/v0.1.0) ·
[v0.2.0](https://github.com/dstrupl/vardoger/releases/tag/v0.2.0) ·
[v0.2.1](https://github.com/dstrupl/vardoger/releases/tag/v0.2.1) ·
[v0.2.2](https://github.com/dstrupl/vardoger/releases/tag/v0.2.2) ·
[v0.3.0](https://github.com/dstrupl/vardoger/releases/tag/v0.3.0) ·
[v0.3.1](https://github.com/dstrupl/vardoger/releases/tag/v0.3.1) ·
[v0.3.2](https://github.com/dstrupl/vardoger/releases/tag/v0.3.2) ·
[v0.4.0](https://github.com/dstrupl/vardoger/releases/tag/v0.4.0) ·
[v0.4.1](https://github.com/dstrupl/vardoger/releases/tag/v0.4.1) ·
[v0.5.0](https://github.com/dstrupl/vardoger/releases/tag/v0.5.0).
Listing at [pypi.org/project/vardoger](https://pypi.org/project/vardoger/).

<a id="cursor-plugin-registry"></a>

### Grok Build (formerly Cursor) Plugin Registry

- **Surface:** [cursor.com/marketplace/publish](https://cursor.com/marketplace/publish)
  (now the Grok Build Marketplace)
- **Plugin root:** `plugins/cursor/`

**Current status (verified 2026-12-21): recovery submitted 2026-09-27; no
response after about three months; owner support follow-up due.** Cursor was
renamed Grok Build on 2026-11-30
([announcement](https://grok.com/news/cursor-is-now-grok-build)). The
marketplace is now called the Grok Build Marketplace but still lives at
`cursor.com/marketplace`, and submission is still
`cursor.com/marketplace/publish`. `cursor.com/marketplace/vardoger` still
returns HTTP 200 with the title “Marketplace Plugin Not Found | Cursor
Plugins”, and `cursor/plugins` has no Vardoger entry. There is no public status
API, so the owner should follow up with support about the 2026-09-27
application rather than submit a duplicate. Host-side changes from the rename
are tracked in
[`HOST_COMPATIBILITY.md`](./HOST_COMPATIBILITY.md#grok-build-formerly-cursor).

Portable manifest at `plugins/cursor/plugin.json`, with
`plugins/cursor/.cursor-plugin/plugin.json` retained for compatibility;
`mcp.json` boots via `uvx vardoger mcp`. Logotype URL in the form:
`https://raw.githubusercontent.com/dstrupl/vardoger/main/plugins/cursor/assets/logo.svg`.
Submitted via the form on 2026-04-20. Current listing copy, recovery context,
and owner gates are collected in the
[Cursor recovery package](plugins/cursor/submission/README.md).

**Status 2026-09-27: recovery submitted; awaiting review.**
The former public URL now renders Cursor's explicit **Marketplace Plugin Not
Found** page. This is a real regression rather than an HTTP-only false alarm:
the route returns HTTP 200 but its title and rendered body both identify the
missing listing. Cursor's current documentation still accepts public Git
repositories through `cursor.com/marketplace/publish` and supports both the
Cursor-specific manifest and the Agent Plugins 1.0 root manifest. The portable
manifest consolidation is complete. The owner submitted the refreshed publisher
application from `cursor.com/marketplace/publish` on 2026-09-27 using the public
Vardoger repository, current logo, and local-first privacy copy. Cursor
confirmed “Thanks for applying” and “We've received your submission.” The
historical submission investigation below is retained for provenance; do not
submit another duplicate while this recovery is under review.

**Local readiness evidence (2026-09-27):** the compatibility manifest passed
Cursor's official Draft 7 schema at `cursor/plugins` commit
`ecc249f1e306fc64ddf83c7bed16cacf7c2239db`; the root `plugin.json` and
`mcp.json` passed the Agent Plugins 1.0 schemas; and both relative paths in the
compatibility manifest resolve inside the package. This is schema evidence,
not clean-profile runtime or marketplace acceptance evidence.

**2026-04-28 dashboard finding:** the publisher page at
`cursor.com/marketplace/publish` is **submit-only** — it serves a form for
new applications and does not expose a my-submissions list (verified by the
project owner logging in). So once a form is submitted, the only signals
available to track its state are public ones, plus whatever email Anysphere
chooses to send. Our row stays at **Submitted** because we can neither
confirm nor disprove the 2026-04-20 submission persisted.

**Verifiable public probes** (replace the prior "log into the dashboard"
instruction):

```
curl -sI https://cursor.com/marketplace/vardoger | head -1     # expect HTTP/2 404 today, 200 once listed
curl -sI https://cursor.com/plugins/vardoger     | head -1     # 308 → /marketplace/vardoger (then 404)
gh api repos/cursor/plugins/contents/vardoger?ref=main          # expect 404 today (vardoger absent from official catalog)
```

Last run 2026-05-15: all three still return "absent" — vardoger is not
yet in the public marketplace and not yet in the `cursor/plugins` GitHub
catalog. Submitted 2026-04-20 (25 days ago); the defense-in-depth
re-submission window opened 2026-05-04 (now 11 days open), so this row is
in the "re-fill the form from a fresh session" escalation bucket — see
the Re-submission fallback paragraph below.

**Why not also open a PR against `github.com/cursor/plugins`?** That repo
is Cursor's official plugin spec + curated-catalog source (schema at
`schemas/`, top-level plugin directories `agent-compatibility`,
`cli-for-agent`, `continual-learning`, `create-plugin`, `cursor-team-kit`,
`docs-canvas`, `pr-review-canvas`, `ralph-loop`, `teaching` — all
authored by Cursor employees per the README's "Author" column). Polled
2026-04-28: 15 open community plugin PRs (`#27` Initial project setup
opened 2026-02-23 through `#59` mem-forever opened 2026-04-26), every
single one of them with `reviewDecision: -` (no review whatsoever), no
labels, no triage. Recent merges are exclusively from `maloneya` and
`ericzakariasson` (Cursor staff). So community submissions in that repo
sit even longer than the form does — strictly worse parallel path, not
worth opening.

**Re-submission completed 2026-05-16 (defense-in-depth).** Owner
re-filled the form at `cursor.com/marketplace/publish` using the honest
"no acknowledgement of 2026-04-20 submit through the publisher
dashboard, please deduplicate against this resubmit" framing from
draft `02-cursor-resubmit.md`. All three public probes still 404 the
same day — expected; Cursor has no public reviewer cadence to anchor
an ETA against. Check window opens ~2026-05-23 (7d post-submit) and
closes ~2026-06-15 (30d). If still 404 at 30 days, the realistic
next step is emailing Anysphere support directly — no public
escalation channel exists.

### Claude Code — community catalog

- **Surface:** [clau.de/plugin-directory-submission](https://clau.de/plugin-directory-submission) (submission) → [`anthropics/claude-plugins-community`](https://github.com/anthropics/claude-plugins-community) (read-only mirror)
- **Plugin root:** `plugins/claude-code/`

**Current status (verified 2026-12-21): Live, but the pin is stale at 0.3.2;
owner update due after 0.4.1.** The 2,272-entry catalog still pins
`plugins/claude-code` at `f813e9ca00a39371d55994dcfdc75ae6172f26c6`, whose
`plugin.json` is 0.3.2, not 0.4.0. The entry survived the 2026-12-16 removal
sweep (#3134), but the automatic re-pin described below did not happen for the
0.4.0 release. The owner should update the submission from the claude.ai
plugin-submissions dashboard so the pin moves to at least `v0.4.0` (`f189c2a`).
Doing this after 0.4.1 ships is better, because 0.4.0 drops assistant messages
from Claude Code history, which 0.4.1 fixes (see
[`HOST_COMPATIBILITY.md`](./HOST_COMPATIBILITY.md#claude-code)). Direct and
custom-marketplace installs already resolve current `main`.

**Status 2026-09-27: Live, pinned to current 0.3.2
commit.** The community catalog contains a `vardoger` entry pointing at
`plugins/claude-code/` on commit
`f813e9ca00a39371d55994dcfdc75ae6172f26c6`, the current repository head. The
automatic updater therefore worked and the July fallback refresh action is
closed. This refresh also synchronizes `.claude-plugin/marketplace.json` to
0.3.2, matching the plugin manifest and package. The removal and re-submission
timeline below explains the temporary 2026-05 regression.

Submitted 2026-04-20 via the `claude.ai/settings/plugins/submit` form (personal-
account path; `platform.claude.com` is the org-account alternative and feeds
the same marketplace). Privacy Policy URL:
`https://github.com/dstrupl/vardoger/blob/main/PRIVACY.md`. Platforms
selected: Claude Code only (Cowork excluded — no `cowork` adapter and audience
is non-developer). The claude.ai plugin-submissions dashboard flipped to
**Published** on 2026-04-25.

**Status 2026-05-15: REMOVED in upstream bulk sync — re-submission
required (owner-only).** Vardoger was Live in the mirror from
[sync `4749e7a`](https://github.com/anthropics/claude-plugins-community/commit/4749e7a)
(2026-04-28, *"sync: 1921 plugins (+285)"*) through
[`7a773c6`](https://github.com/anthropics/claude-plugins-community/commit/7a773c6)
(2026-05-01, *"sync: 1920 plugins (+0)"* — last confirmed-present sync) with
the entry
`{"name": "vardoger", "source": {"source": "url", "url": "https://github.com/dstrupl/vardoger.git", "sha": "da14439fd5862bdb9bef1b77f552892844ca8839"}, "homepage": "https://github.com/dstrupl/vardoger/tree/main/plugins/claude-code"}`.
At [`2ec490e`](https://github.com/anthropics/claude-plugins-community/commit/2ec490e)
(2026-05-13, [PR #28](https://github.com/anthropics/claude-plugins-community/pull/28),
*"Bulk sync: 666 plugin entries (453 updated, 4 added, 209 cleaned up)"*)
the entry was removed along with 208 others. The PR body provides no
per-entry rationale. The plugin manifest at our pinned SHA is structurally
identical to what's on `main` today (`name`, `author`, `license: Apache-2.0`,
`keywords`, `skills`, `hooks`) and clears every public I1–I11 invariant in
the mirror's `validate-plugins/test-invariants.sh` suite. After auditing
the surviving 1,715 entries — ~409 of which describe themselves as reading
or persisting Claude session content (`remember`, `claude-cognis`,
`munin-memory`, `agent-knowledge`, `ido4shape`, etc., all still listed) —
the cull does not appear to be a policy verdict against the analyze
skill's `~/.claude/projects/` access. The 209 removals also include
plainly legitimate entries like `claude-skills` (205-skill library),
`claude-flow`, `figma-to-flutter`, `dora-compliance`,
`eu-ai-act-compliance`, `hipaa-compliance`, `pdf-forge`,
`slack-enterprise`, even `socials` whose description begins *"Official
Claude Code plugin for Socials (Brainrot Creations)"*. The single largest
removal group was `CSOAI-ORG` losing 16 entries from one author at once.
This pattern reads as a regression in Anthropic's internal sync pipeline
(amplified by the anomalously small "+4 added" in the same PR — vs PR #12
which added 285), not a quality / policy decision. We're caught in
collateral damage. See the dated audit at the top of this file for the
full reasoning chain.

**Re-submission completed 2026-05-16.** Owner re-filed the form at
[`platform.claude.com/plugins/submit`](https://platform.claude.com/plugins/submit)
using draft `01-claude-code-resubmit.md` (free-text framed as "re-add
request after PR #28 sync regression, not a version bump" to mitigate
the active [`anthropics/claude-code#45051`](https://github.com/anthropics/claude-code/issues/45051)
duplicate-Published bug). Catalog probe the same day returns
`total=1715 vardoger_hits=0` — expected; the mirror has had no new
commits since PR #28 on 2026-05-13 and the next bulk sync is needed to
potentially pick up the re-submit. Based on recent cadence
(PR #12 → PR #28 was 12 days; PR #15 → PR #28 was 12 days), next sync
is realistically 2026-05-20 to 2026-05-27. **Check window opens
~2026-05-23 and closes ~2026-06-15 (30d post-submit).** If still
absent at 30 days, the escalation path is to file the optional
`04-anthropic-mirror-issue.md` issue and contact Anthropic support.

The path is not one-shot guaranteed: README's
`clau.de/plugin-directory-submission` is NXDOMAIN (documented in
closed [issue #22](https://github.com/anthropics/claude-plugins-community/issues/22),
2026-05-05); direct PRs against the mirror are auto-closed by
`close-external-prs.yml`; and several users on
[issue #14](https://github.com/anthropics/claude-plugins-community/issues/14)
report that even "Published"-badged submissions do not always make it
into later syncs (no Anthropic response since 2026-04-23).

**Empty-result probe** (run before / after re-submission):

```
curl -sL https://raw.githubusercontent.com/anthropics/claude-plugins-community/main/.claude-plugin/marketplace.json \
  | python3 -c 'import json,sys; d=json.load(sys.stdin); print(len([p for p in d["plugins"] if p["name"]=="vardoger"]))'
```

Expected `0` until re-submission lands; expected `1` once a sync re-includes
us. The mirror was at 1,715 plugins on 2026-05-15 (down from 1,920 on
2026-05-06) — the next bulk sync after re-submit is likely to be the
re-add signal, not a per-row delta.

**Original verification recipe** (still useful for ad-hoc lookups):

```
curl -sL https://raw.githubusercontent.com/anthropics/claude-plugins-community/main/.claude-plugin/marketplace.json \
  | python3 -c 'import json,sys;print([p for p in json.load(sys.stdin)["plugins"] if p["name"]=="vardoger"])'
```

**Correction history:** 2026-04-25 flipped to **Live** on the Published badge
alone → 2026-04-27 reverted to **Submitted** after checking
[`anthropics/claude-plugins-official/.claude-plugin/marketplace.json`](https://raw.githubusercontent.com/anthropics/claude-plugins-official/main/.claude-plugin/marketplace.json)
and finding vardoger absent from its `external_plugins/` section → 2026-05-06
re-flipped to **Live** after realising the 2026-04-27 check was against the
wrong repo (`claude-plugins-official` is a curated tier-2 directory, not the
discovery catalog clients read; the community mirror above is) → 2026-05-15
flipped to **Removed in upstream sync — re-submission required** after the
2026-05-13 bulk sync (PR #28) cleaned up 209 entries including ours.

**2026-07-10 correction to the old sync-freshness assumption.** Anthropic's
current plugin documentation now explicitly says approved community entries
are pinned to a commit and CI updates that pin automatically when the source
repository advances. The public catalog then syncs nightly. That supersedes
the earlier plan to re-submit every release. Use the automatic-update probe in
[`MANUAL_SUBMISSION_RUNBOOK.md`](./MANUAL_SUBMISSION_RUNBOOK.md) first and
submit a refresh only if the pin remains stale after two full nightly cycles.

### Claude Code — curated directory

- **Surface:** [`anthropics/claude-plugins-official`](https://github.com/anthropics/claude-plugins-official) (no public submission flow)
- **Plugin root:** `plugins/claude-code/`

Anthropic's second, curated tier of the Claude Code plugin ecosystem. Repo
description: *"Official, Anthropic-managed directory of high quality Claude
Code Plugins."* As of 2026-05-15 the manifest lists 172 plugins (up from
160 on 2026-05-06 — Anthropic continues to add curated entries at roughly
1–2/day). The `external_plugins/` section still hosts the same major
third-party vendors (asana, context7, discord, fakechat, firebase, github,
gitlab, greptile, imessage, laravel-boost, linear, playwright, serena,
telegram, terraform). There is still no submission form, no publicly
documented selection criteria, and no documented SLA; community PRs against
the repo are not a known path (no external plugin PRs merged as of
2026-05-15).

**Re-checked 2026-12-21:** Vardoger is still absent. A third-party article
says submissions made through `claude.ai/directory` sync into this catalog as
`<name>@synced`; that claim is unverified and no such entry exists for
Vardoger.

**Status: Not started (watch-only).** Nothing to submit, nothing to chase.
This is a "maybe someday" row, not an overdue-follow-up row. Revisit only if
Anthropic publishes a submission flow for external plugins, OR if vardoger
hits a scale / profile where an unsolicited curation invite is plausible.

Monitoring probe for future passes:

```
curl -sL https://raw.githubusercontent.com/anthropics/claude-plugins-official/main/.claude-plugin/marketplace.json \
  | grep -c '"name": "vardoger"'
```

(expect `0` indefinitely under current policy; `1` = Anthropic curated us in,
which would be news).

### Claude Code — custom

- **Surface:** `/plugin marketplace add dstrupl/vardoger`
- **Plugin root:** `plugins/claude-code/`

Self-hosted marketplace manifest at `.claude-plugin/marketplace.json` in the
repo root. Users add this repo as a marketplace source and install from it:

```
/plugin marketplace add dstrupl/vardoger
/plugin install vardoger@vardoger
```

Added 2026-04-27 after confirming (a) the official-directory submission is
stuck at tier 1 with no documented timeline and (b) Claude Code's docs
explicitly support user-hosted marketplaces via a `.claude-plugin/marketplace.json`
file ([plugin-marketplaces reference](https://code.claude.com/docs/en/plugin-marketplaces.md)).
Monorepo-compatible: the manifest uses `"source": "./plugins/claude-code"`
(a relative string source resolved against the marketplace root, which is
the repo root) — the same pattern Anthropic's own plugins use (e.g.
`"source": "./plugins/agent-sdk-dev"` in the official catalog). Schema
fields used (`name`, `description`, `version`, `author`, `category`,
`keywords`, `source`, `homepage`, `license`) were selected by surveying
which keys actually appear across the 160 plugins in the official
`marketplace.json`, so the manifest is a drop-in if Anthropic ever merges
`vardoger` into `external_plugins/` using this entry verbatim.

No central registry to submit to — the manifest in our repo *is* the
marketplace, same as our Codex and Copilot custom marketplace rows. No
further maintenance required beyond bumping the two `version` fields
(top-level `metadata.version` and the per-plugin `version`) in lock-step
with each vardoger release.

### Codex — custom

- **Surface:** `codex plugin marketplace add …`
- **Plugin root:** `plugins/codex/`

Current Codex expects the repository marketplace at
`.agents/plugins/marketplace.json`. This working tree now carries that catalog,
pointing to `plugins/codex/`, and both the manifest validator and Codex CLI
accept it. After the repair is merged, users can register the Git source with:

```bash
codex plugin marketplace add dstrupl/vardoger --ref main \
  --sparse .agents/plugins --sparse plugins/codex
```

The previous `plugins/codex/marketplace.json` location and legacy
`codex marketplace add` command are obsolete. The repair shipped in `0.3.2`;
a clean remote fetch on 2026-09-27 using Codex CLI 0.146.0 and
`codex plugin add vardoger@vardoger` resolved and installed plugin version
`0.4.0`. Status is **Live (self-served)**; still valid on 2026-12-21, when
`vardoger setup codex` was re-run with 0.4.0 on the maintainer's machine.

### Codex — official directory

- **Surface:** [OpenAI plugin submission](https://developers.openai.com/plugins/deploy/submission)
- **Plugin root:** `plugins/codex/`

**Current status (verified from docs 2026-12-21): blocker may be lifted;
manifest ready, owner retry pending.** OpenAI's submission docs now describe a
**Skills only** path and a separate guide for submitting a Claude Code plugin
to OpenAI. Skills-only plugins that need local execution must set
`extensions.com.openai.requires_local_executor: true`. The 0.4.0 manifest did
not; for 0.4.1 the root `plugin.json` carries the OpenAI listing under
`extensions.com.openai` with that flag, the `.codex-plugin` overlay sets it
too, and `scripts/build-codex-submission.py` rejects drift between them. The
archive must be rebuilt after 0.4.1 is released. Local stdio MCP would still need a partner
allowlist, so the MCP server stays out of this submission. Whether the portal
now offers Skills only was not rechecked because it needs the owner's login.

The former upstream block is gone. OpenAI now documents submission to the
universal Plugins Directory for verified developers and businesses. The
current process requires Apps Management write access, a verified identity,
five positive tests, and three negative tests. The reviewer-ready package
under `plugins/codex/submission/` now includes final listing copy, the 400×400
production logo, public privacy and terms URLs, three starter prompts, release
notes, a synthetic fixture, and exactly five positive plus three negative test
cases. The plugin manifest references the packaged logo, support, privacy, and
terms URLs and passes the local final-directory limits. The previous
57-character short description exceeded OpenAI's 30-character final-submission
limit; it is now corrected. `scripts/build-codex-submission.py` validates the
portable root plus OpenAI overlay and creates a deterministic four-file upload.
A clean disposable `CODEX_HOME` on Codex CLI 0.146.0 installed the public
marketplace package as Vardoger 0.4.0. The deterministic four-file archive
`vardoger-codex-submission-0.4.0.zip` has SHA-256
`c193c9c4ee119d4283baf11099c282cc990279c075e8a3cb65289bf33ff6861d`.
The owner must still run the eight reviewer cases in the portal review context
and confirm that the portal accepts the declared external `vardoger` CLI
dependency before attesting, selecting a verified identity, and submitting.
Approval does not publish automatically; the owner must publish the approved
version from the portal.

**Portal blocker verified 2026-09-27:** the `Personal` organization now shows
individual identity status **Verified**, and the owner can open the Plugins
submission portal. However, both before and after verification, the `Create
plugin` menu exposes only **With MCP**; the documented **Skills only** choice is
absent. Vardoger must not use the available path because its MCP server is
local stdio, while OpenAI requires a stable public HTTPS MCP endpoint for
`With MCP`. Repository preparation is complete; the next action is to obtain
OpenAI access/support for the missing Skills-only upload path, not to create a
misclassified MCP draft.

### GitHub Copilot CLI — custom

- **Surface:** `copilot plugin marketplace add dstrupl/vardoger:plugins/copilot`
- **Plugin root:** `plugins/copilot/`

Copilot CLI ships two default marketplaces (`copilot-plugins`,
`awesome-copilot`) and lets users register any GitHub repo as an additional
custom marketplace — there is no separate central registry to submit to. Our
public marketplace manifest at `plugins/copilot/marketplace.json` (plus the
plugin manifest at `plugins/copilot/.github/plugin/plugin.json` with a single
`analyze` skill) is installable today via
`copilot plugin marketplace add dstrupl/vardoger:plugins/copilot` or the
one-line alternative `copilot plugin install dstrupl/vardoger:plugins/copilot`.
The `awesome-copilot` listing is tracked as a separate row below. Flipped to
**Live** on 2026-04-22.

### GitHub Copilot CLI — `awesome-copilot`

- **Surface:** [PR #1461](https://github.com/github/awesome-copilot/pull/1461)
- **Plugin root:** `plugins/copilot/`

**Current status (verified 2026-12-21): Live, unchanged since 2026-04-28.**
skills.sh indexes it as `github/awesome-copilot/vardoger-analyze` (33
installs) alongside two third-party forks; a first-party listing is tracked in
[skills.sh — first-party listing](#skillssh--first-party-listing).

PR opened 2026-04-21 as `add-vardoger-analyze-skill`. Initial submission
targeted `main`; the `github-actions` bot requested a retarget to the
`staged` branch (auto-published to `main`), and the PR was re-pointed at
`staged` the same day.

2026-04-25 (Pass 2 — PM): edited the PR description to reference
`vardoger 0.3.1` (was stale at 0.2.1) and fixed the Copilot session-state path
in the submitted `SKILL.md` from `~/.copilot/history-session-state/` to
`~/.copilot/session-state/` (the real path our CLI reads; see
`src/vardoger/history/copilot.py`). Originally pushed as `1c7b29d`; the Pass 3
rebase rewrote it to
[`b7a7c5a`](https://github.com/dstrupl/awesome-copilot/commit/b7a7c5a).

2026-04-25 (Pass 3 — late PM): drove the remaining pre-merge checks to green.

1. **`skill-check` validator warning** "No numbered workflow steps" — traced
   to the regex `^\d+\.\s` (multiline) in [`dotnet/skills`
   `eng/skill-validator/src/Check/SkillProfiler.cs`](https://github.com/dotnet/skills/blob/main/eng/skill-validator/src/Check/SkillProfiler.cs).
   Added a numbered workflow overview section to `SKILL.md`
   ([`a7ab430`](https://github.com/dstrupl/awesome-copilot/commit/a7ab430))
   that restates the existing `## Steps` section as an ordered list at the
   top.
2. **Noisy PR diff** (user reported seeing ~750 unrelated files touched) —
   root cause was that the branch was originally opened against `main` at
   base commit `63d08d5` and then retargeted to `staged` without a rebase,
   so GitHub computed the diff against a very stale merge-base. Rebased
   `add-vardoger-analyze-skill` onto current `upstream/staged` (our three
   relevant commits replayed cleanly) and force-pushed with
   `--force-with-lease`. PR now shows a single file —
   `skills/vardoger-analyze/SKILL.md` — across four commits.
3. **`validate-readme` CI failure** — the workflow runs `npm start`
   (regenerates `README.md`, `docs/README.agents.md`, `docs/README.skills.md`,
   and `.github/plugin/marketplace.json`) then fails on any `git diff`. Ran
   `npm start` locally and committed the updated `docs/README.skills.md`
   row for vardoger-analyze
   ([`1776546`](https://github.com/dstrupl/awesome-copilot/commit/1776546)).
   Briefly committed an "edit" to `docs/README.agents.md` as well, then
   reverted — the generator is network-dependent (fetches the GitHub MCP
   catalog at runtime to render the table's link column), so an offline
   `npm start` produces a file that looks changed but is actually a
   network-dependent false positive. Re-running with network access
   produced the identical bytes already on `staged`, so that file no
   longer needs a commit.

All four CI jobs (`validate-readme`, `skill-check`, `codespell`,
`check-line-endings`) pass as of this pass.

2026-04-28 (Pass 4 — merge): [`aaronpowell`](https://github.com/aaronpowell)
(one of the two maintainers pinged in the stale-review comment) approved at
03:45:35Z and merged 29 seconds later at 03:46:04Z as merge commit
[`2f4f41b8`](https://github.com/github/awesome-copilot/commit/2f4f41b8bdeae0a96a4370f9d77358eafec4fe8f).
The maintainer never dismissed the stale `github-actions`
`CHANGES_REQUESTED` review (`PRR_kwDOO6BQUc73Iv1W`) — they stacked an
`APPROVED` review on top, which GitHub treats as overriding the prior
block. Quirk worth recording: `gh pr view 1461 --json state,reviewDecision`
now returns `state: MERGED` but `reviewDecision: CHANGES_REQUESTED`, so any
future poll based on `reviewDecision` alone would falsely read "still
blocked"; check `state` first.

Verified the auto-publish from `staged` → `main` already ran end-to-end:
`curl -sI https://raw.githubusercontent.com/github/awesome-copilot/main/skills/vardoger-analyze/SKILL.md`
returns `HTTP/2 200`, and the `docs/README.skills.md` index on `main` carries
the `vardoger-analyze` row with the install snippet
`gh skills install github/awesome-copilot vardoger-analyze`. Note for future
skill submissions: the `.github/plugin/marketplace.json` file's `plugins[]`
array (73 entries on `main` post-merge) is for plugin *bundles* only and
intentionally does not list individual skills — discovery for skills happens
via `docs/README.skills.md` plus the `gh skills install` CLI. Zero
`vardoger` mentions in `marketplace.json` is correct, not a publish gap.

Row flipped to **Live**. No further maintenance expected until vardoger
ships a breaking change to the `analyze` skill or the Copilot session-state
path.

### GitHub Copilot CLI — default marketplace

- **Surface:** [`github/copilot-plugins`](https://github.com/github/copilot-plugins)
- **Plugin root:** `plugins/copilot/`

**Current status (verified 2026-12-21): entry bumped to 0.4.1; awaiting
review.** After the 0.4.1 release the single commit was amended to version
0.4.1 and pushed with a lease (head `ad255dc606990fdd6af4e1180a33413d36e33e93`;
upstream `main` unchanged at `b0216db`). Earlier the same day:
Upstream merged #106 (Dataverse) on 2026-10-14, which left #56 conflicting.
The branch was rebased with `--force-with-lease` onto upstream `main`
`b0216dbc8f6f7ac1cfce85e925dfa5d5e423876a` (the #106 merge); head
`226217c42ac68e4169c6919d9a0a06e2e9f7dc8c` became
`003631e14febcd9324902a9035e3173532f5bed1`. It is still a single “Add Vardoger
plugin” commit with the same 26 added lines. `.github/plugin/marketplace.json`
was the only conflict: the Vardoger entry is now appended after Dataverse,
matching upstream insertion order. `README.md` applied cleanly. Locally the
JSON parses, holds 19 unique entries, and leaves upstream entries unchanged.
GitHub reports `MERGEABLE`, merge state `BLOCKED`, and review decision
`REVIEW_REQUIRED`, so the only remaining gate is required review. No comment
was posted. The entry names Vardoger 0.4.0; once 0.4.1 is released the PR
needs a follow-up commit bumping it to 0.4.1.

The default Copilot CLI plugin marketplace is public and accepts contributed
plugins through pull requests. Focused
[`github/copilot-plugins#56`](https://github.com/github/copilot-plugins/pull/56)
was opened from `dstrupl:add-vardoger` on 2026-07-09. It adds an externally
hosted Vardoger entry to `.github/plugin/marketplace.json` and one README
discovery link; the compatibility `.claude-plugin/marketplace.json` path is a
symlink to that manifest. JSON parsing, source path/version checks, and
`git diff --check` passed when it was opened.

On 2026-09-27 the branch was rebased onto upstream `fbf7c536a5c7`. Both
conflicted files were restored from upstream before applying only the exact
Vardoger object and discovery line; the resulting commit `226217c42ac6` was
force-pushed with lease. Copilot CLI 1.0.88 installed the public source package
in a clean temporary profile and listed Vardoger 0.4.0 as enabled. The PR body
was refreshed and the draft was marked ready. GitHub now reports the PR
mergeable and blocked only on required review, with no checks currently
reported. Future work is reviewer response, not another unsolicited refresh.

### Windsurf MCP Store

- **Surface:** (no public submission form)
- **Plugin root:** `plugins/windsurf/`

**Current status (verified 2026-12-21): Cascade is gone; the `windsurf`
target routes to `devin` in 0.4.1.** Devin Desktop 3.9.19 removed Cascade on
2026-09-08, and `windsurf.com` now redirects to `devin.ai`. On 2026-12-21 the
owner decided to migrate the `windsurf` target toward `devin`; in 0.4.1
`vardoger setup windsurf` prints a deprecation notice and runs the Devin
setup, and global rules go to `~/.config/devin/AGENTS.md`. There is still
no public third-party submission flow, and live Devin acceptance remains
account-gated. Which legacy paths still matter is tracked in
[`HOST_COMPATIBILITY.md`](./HOST_COMPATIBILITY.md#legacy-windsurf--cascade--devin).

**Status 2026-09-27: the product is now Devin Desktop, and
Vardoger 0.4.0 supports both its documented Devin Local surfaces and legacy
Cascade compatibility.** The first-class `devin` target consumes only the
documented Devin CLI ATIF `--export` contract. Legacy `.windsurf/skills`
and `~/.codeium/windsurf/skills` paths remain readable, so the existing
`vardoger setup windsurf` flow still works for Cascade. New tabs default to
Devin Local, however, which prefers workspace `.devin/skills` and
`.devin/rules` plus shared `~/.config/devin/skills`; its MCP configuration is
`~/.config/devin/mcp_config.json`. The new setup installs a native skill,
prepares explicit ATIF imports and global rules, and retains `windsurf` as the
legacy compatibility alias. It deliberately does not inspect private session
storage or retroactively import unexported sessions.

The [current MCP documentation](https://docs.devin.ai/desktop/cascade/mcp)
describes the legacy Cascade surface and still provides no public third-party
submission flow. Devin Local has an in-product marketplace, but no external
catalog submission contract suitable for this repository was identified.
Direct setup and the Official MCP Registry therefore remain the supported
distribution paths while the host migration is implemented.

The official Devin CLI 3000.11.3 was installed on 2026-09-27, but live use
requires a registered Devin account. The owner chose not to create an account
solely for Vardoger validation. Clean-profile ATIF export, plugin discovery,
and rules/skills acceptance therefore remain explicitly account-gated; the
fixture-backed adapter, writer, setup, and package tests are not presented as
live host evidence.

### Official MCP Registry

- **Surface:** `mcp-publisher publish` against `registry.modelcontextprotocol.io`
- **Plugin root:** `plugins/mcp-registry/`

**Current status (verified 2026-12-21): Live; 0.4.1 active with
`isLatest=true`.** Published 2026-12-21 after the 0.4.1 PyPI release.

Published 2026-04-24 as `io.github.dstrupl/vardoger@0.3.1`, updated on
2026-07-09 to `0.3.2`, and updated again on 2026-09-27 to `0.4.0` via the
current `mcp-publisher` against
`registry.modelcontextprotocol.io` (GitHub OAuth device-flow login as
`dstrupl`; tracked `server.json` lives at `plugins/mcp-registry/server.json`).
Ownership is established by the
`<!-- mcp-name: io.github.dstrupl/vardoger -->` marker in the repo-root
`README.md`, which the PyPI package description carries.

Re-verified after the 0.4.0 publication via
`https://registry.modelcontextprotocol.io/v0.1/servers?search=vardoger&limit=10`:
the historical 0.3.1 and 0.3.2 rows have `isLatest=false`, while 0.4.0 reports
`status=active`, `isLatest=true`, and package `vardoger@0.4.0`; stdio transport
and the lone `VARDOGER_MCP_PLATFORM` env var are surfaced. The
[MCP Registry preview](https://registry.modelcontextprotocol.io/docs) feed
is ingested by Docker Desktop's MCP Toolkit, VS Code's MCP picker, Windsurf's
enterprise Internal MCP Registry feature, and any host that syncs it.

For the next release, bump `version` in `plugins/mcp-registry/server.json` (both
top-level and `packages[0]`) in lock-step with the PyPI release and re-run
`mcp-publisher publish`. Before each publish, re-run `mcp-publisher init` in
a scratch dir and diff against the tracked file to catch any
`packageArguments` schema drift (see `plugins/mcp-registry/README.md`).

### McpMux community registry

- **Surface:** [PR #113](https://github.com/mcpmux/mcp-servers/pull/113)
- **Plugin root:** `plugins/mcpmux/`

**Current status (verified 2026-12-21): Live; update PR
[#461](https://github.com/mcpmux/mcp-servers/pull/461) open.** The PR
(branch `dstrupl:update-vardoger-0.4.1`, head `02309b9`, DCO signed off)
brings upstream in line with the 0.4.1 tracked copy: newer description and
the `devin` / “Devin Local” option. `windsurf` keeps its label and is
explained as a legacy target that routes to Devin. Upstream `validate`,
`check-conflicts`, `npm test` (63 tests) and `check-provenance` pass
locally. Platforms added after 0.4.1 (for example `pi`, `vscode`) need a
further update after 0.5.0.

[McpMux](https://mcpmux.com) is a desktop MCP gateway that proxies tools into
Cursor, Claude Desktop, VS Code, and Windsurf through one endpoint; one merged
PR lands vardoger in every McpMux client. Tracked server definition lives at
`plugins/mcpmux/vardoger.json` (schema version `2.1`, stdio transport invoking
`vardoger mcp`, categories `developer-tools` / `productivity` / `ai-ml`,
`platforms: ["all"]`).

PR #113 opened 2026-04-22 against `mcpmux/mcp-servers` from
`dstrupl:add-vardoger` with DCO sign-off; `node scripts/validate.js` reports
`PASS` + no ID/alias conflicts across the 106-server baseline. 2026-04-23:
addressed @its-mash's review (pushed
[80e6cb2](https://github.com/mcpmux/mcp-servers/commit/80e6cb2)) by switching
`VARDOGER_MCP_PLATFORM` from `text` to `select` with explicit options for each
supported platform plus an "Auto-detect (default)" empty-value entry;
`npm run validate:all` still reported 106 PASS / 0 FAIL and
`npm run check-conflicts` clean. 2026-04-24: @its-mash approved and merged as
[`495adbc`](https://github.com/mcpmux/mcp-servers/commit/495adbc131a7ea2acd8df29869b391cc2cb05cbe)
at 17:03 UTC. The McpMux bundle refreshes from `main` within ~an hour, so
desktop clients pick up the entry automatically from that point. No further
maintenance until vardoger ships a breaking MCP-tool or CLI change.

### Docker MCP Registry

- **Surface:** [PR #2949](https://github.com/docker/mcp-registry/pull/2949)
- **Plugin root:** `plugins/docker-mcp/`

**Current status (verified 2026-12-21): blocked — upstream repository
archived.** After the 0.4.1 release the PR branch was rebased onto upstream
`main` and re-pinned to `f4d46e1` (head `19e6d232`, author identity kept on
the public address used by earlier commits). `cmd/validate --name vardoger`
passed all 11 checks and `cmd/build --tools vardoger` built `vardoger-0.4.1`
with 9 tools (both run in a `golang:1.24` container). Editing the PR
description failed with “Repository was archived so is read-only”;
`docker/mcp-registry` was archived after its last push on 2026-12-16, with no
notice in its README. The prepared description update (0.4.1 refresh) was not
applied. Watch for an announced successor catalog; the Official MCP Registry
already reaches Docker Desktop users.

Before the archive (verified earlier on 2026-12-21): no comments since the
2026-09-27 refresh. Upstream has 248
open PRs and has merged few since October; the last new-server merge was on
2026-11-03. Keep this on low-frequency monitoring; the Official MCP Registry
already reaches Docker Desktop users.

Docker's catalog (surfaces at [hub.docker.com/mcp](https://hub.docker.com/mcp)
and inside Docker Desktop's MCP Toolkit) requires a working Docker image.
Decision 2026-04-24: let Docker build and sign the image for us
(`mcp/vardoger` on Docker Hub). Landed the runtime `Dockerfile` at the repo
root (multi-stage, non-root UID 1000, builds vardoger from the pinned source
commit, stdio `ENTRYPOINT ["vardoger","mcp"]`, expects the caller's host
`$HOME` bind-mounted at `/host-home`), plus `.dockerignore`, a tracked
`plugins/docker-mcp/server.yaml` (`category: productivity`, one parameterised
`home_path` volume, optional `VARDOGER_MCP_PLATFORM` env), and
`plugins/docker-mcp/README.md` with the submission steps. Cline history is
not accessible from the containerized build (depends on host-OS VS Code
globalStorage layout) — documented in both the `server.yaml` description and
the README; Cline users should continue to install via `pipx`.

Submission:
[`docker/mcp-registry#2949`](https://github.com/docker/mcp-registry/pull/2949)
from `dstrupl:add-vardoger` with `about.title` capitalized to `Vardoger`
(registry validator requires title-cased words). Pre-submit checks:
`go run ./cmd/validate --name vardoger` passed all 11 checks (name /
directory / title / YAML / commit / secrets / env / license / icon / remote /
OAuth) and `go run ./cmd/build --tools vardoger` produced `mcp/vardoger`
locally with 9 tools discovered.

2026-04-25: fixed `source.commit` — was pinned to
`1090cf27ee75bec233b78c7234c56d68b30f6651`, which is the annotated tag object
SHA of `v0.3.1`, not the peeled commit SHA. Docker's validator only runs a
`^[a-f0-9]{40}$` regex check so it passed, but `source.commit` is supposed to
be a commit SHA. Corrected to `98c9006f87880d907944557d343028f2b53cf635`
(`git rev-list -1 v0.3.1`) in both the tracked file and the submission
branch — pushed
[`ca30a5d`](https://github.com/dstrupl/mcp-registry/commit/ca30a5d). PR
description updated with the correction note. Also corrected
`plugins/docker-mcp/README.md` step 2 to recommend `git rev-list -1 v0.3.1`
(or `git rev-parse v0.3.1^{}`) instead of `git rev-parse v0.3.1`, which
returns the annotated tag object SHA.

2026-09-27: rebased the submission branch onto current upstream and refreshed
the entry to peeled Vardoger 0.4.0 commit
`f189c2a824b795c1f5985c3f4a6729f2d645e348`. Added the released `devin`
platform, clarified that Vardoger's backend/storage remain local while the
calling host assistant performs analysis under that host's model/data policy,
and retained the documented Cline container limitation. The one-file YAML diff
parses successfully. Go, Task, and Docker are unavailable on this machine, so
the previously successful 11-check validation and nine-tool image discovery
were not rerun. Commit `822a4524` was force-pushed with lease and the PR body
was updated to make that validation boundary explicit.

Last checked 2026-05-15: still `OPEN` / `REVIEW_REQUIRED`, mergeable, zero
reviewer comments. PR last updated **2026-04-25T17:46:59Z** — 20 days flat
in the reviewer queue with no interaction at all.

**Defensive re-validation 2026-05-15:** ran
`go run ./cmd/validate --name vardoger` against a fresh clone of
`docker/mcp-registry@main` with our submission's `server.yaml` copied in.
All 11 checks still pass (`Name`, `Directory`, `Title`, `YAML formatting`,
`Commit is pinned`, `Secrets`, `Config env`, `License`, `Icon`, `Remote
validation skipped (not a remote server)`, `OAuth dynamic configuration`).
So the submission has not bit-rotted in the 20 days since `ca30a5d`; if
a reviewer ever picks it up, it will still validate clean against the
registry's current rules.

**Reviewer-queue reality (2026-05-15 audit):** Docker MCP Registry is
currently merging at a rate of ~zero new server submissions per 200
merges. **199 of the last 200 merged PRs were automated `chore: update
pin for X` bot commits** (12 merged today alone — the bot is keeping
existing entries fresh). The single non-chore merge in that window was
[PR #3341](https://github.com/docker/mcp-registry/pull/3341) ("Fix
astro-docs tools json and add validation" merged 2026-05-11, a bug fix
on an existing entry). Open backlog of non-chore PRs is **185**, of
which **150 are older than our #2949** — some dating back to
2026-02-12 (3+ months ago). This isn't a "wait your turn" backlog; the
pipeline that would merge new server adds is not currently draining.
Same conclusion as Cline: pinging is counterproductive. Recommend
deprioritizing this row to "re-check at 60 days, not 30", and letting
the Official MCP Registry surface (already Live) carry the
Docker-Desktop-MCP-Toolkit user surface in the meantime — the Toolkit
ingests the modelcontextprotocol.io feed in addition to its own catalog,
so vardoger is reachable from Docker Desktop today via that path even
without #2949 merging.

### Cline MCP Marketplace

- **Surface:** [issue #1394](https://github.com/cline/mcp-marketplace/issues/1394)
- **Plugin root:** `plugins/cline/`

**Current status (verified 2026-12-21): PR #143 is open but upstream looks
dormant, so investment stops; legacy issue #1394 was closed as superseded on
2026-12-21.** Replit acquired Cline on 2026-12-16. Hosted sign-ups are closed
and credits/ClinePass end 2027-01-15; the open-source extension and CLI
continue with bring-your-own keys.
[`cline/marketplace#143`](https://github.com/cline/marketplace/pull/143) is
still open, mergeable, and review-required with no comments, but 686 PRs are
open and the last merge was #124 on 2026-09-18. Leave it open without further
work. Legacy
[`cline/mcp-marketplace#1394`](https://github.com/cline/mcp-marketplace/issues/1394)
is still open with no comments while upstream bulk-closes legacy submissions as
“[Retired]” (129 closed since 2026-09-27); the owner should close it as
superseded by #143. Cline 4.x history reading is broken in 0.4.0 (see
[`HOST_COMPATIBILITY.md`](./HOST_COMPATIBILITY.md#cline-4x)).

**Status 2026-09-27: the legacy issue remains open with no
comments, but its intake path has been superseded.** The active
[`cline/marketplace`](https://github.com/cline/marketplace) catalog accepts
validated pull requests for plugins, skills, and MCP servers. The current
[submission package](plugins/cline/submission/README.md) contains a focused
`registry/mcps/vardoger/entry.json` and owner-review PR copy. In a clean
snapshot of `cline/marketplace` commit
`6969aa8505f2be81bb3627e47ab0037d234aeaf7`, upstream `npm run validate`
passed all 204 entries. Do not refile or ping legacy issue #1394; retain it as
historical evidence.

Current Cline also has user-global rules (`~/Documents/Cline/Rules`, with
`~/.cline/rules` and `~/Cline/Rules` compatibility paths) and reads
`~/.agents/AGENTS.md`. The current working tree now writes a dedicated
`~/Documents/Cline/Rules/vardoger.md` by default while retaining explicit
project-scoped `.clinerules` delivery. Vardoger 0.4.0 publishes that support.

On 2026-09-27 the focused entry was submitted as
[`cline/marketplace#143`](https://github.com/cline/marketplace/pull/143) from
fork commit `536c66c`. The PR is open, mergeable, and awaiting review. Upstream
`npm run validate` passed all 204 entries. Cline CLI 3.0.65 then accepted the
submitted `cline mcp install vardoger -- uvx vardoger mcp` command and persisted
the required `VARDOGER_MCP_PLATFORM=cline` environment variable. The public
`uvx vardoger mcp` package completed protocol `2025-06-18` initialization and
returned all nine tools. The temporary Vardoger MCP entry was removed after
the test and the pre-existing Cline profile was restored.

Two host defects limit how this evidence should be described. The official
macOS ARM64 npm binary is currently killed by macOS with `CODESIGNING / Invalid
Page`; the integrity-checked temporary binary had to be locally ad-hoc signed
before it would start. Also, `cline --data-dir <temporary> mcp install ...`
ignored the isolated directory and wrote to `~/.cline/data/settings` instead.
Those defects belong to Cline, while Vardoger's install metadata, persisted
configuration, public package startup, MCP negotiation, and tool discovery all
passed. A marketplace-card click-through remains unavailable until PR #143 is
merged.

Server submission issue
`[Server Submission]: vardoger — personalize AI assistants from local history`
opened 2026-04-20 at cline/mcp-marketplace. Install guidance for the
LLM-driven install flow at `plugins/cline/llms-install.md`; user-facing
readme at `plugins/cline/README.md`.

2026-04-25: edited the issue body to reference `vardoger 0.3.1` (was stale at
0.2.1 from the 2026-04-20 submission). Last checked 2026-05-15: still `OPEN`,
zero comments. Issue last updated **2026-04-25T17:46:20Z** — 20 days of
silence.

**Reviewer-queue reality (2026-05-15 audit):** Cline marketplace currently
has **1,377 open issues**, of which **1,230 are older than our #1394**.
Surface-level activity is misleading: the most recent visible "triage" was
a batch close of ~20 issues on 2026-05-03 within a 30-second window, which
inspecting the comments turns out to be self-withdrawals
(e.g. [`#1471`](https://github.com/cline/mcp-marketplace/issues/1471):
*"项目已转为私有商用"* — submitter pulled out) rather than steady
reviewer triage. Newer issues (3–9 days old at close) are getting
processed before our 25-day-old one is even reached. Conclusion: the
review pipeline is effectively broken for anything outside the latest few
weeks of submissions; pinging won't help, and re-filing under a different
title would just add to the duplicate backlog. Recommend deprioritizing
this row to "re-check at 60 days, not 30". The Cline marketplace path
remains a real-but-blocked Phase 4 deliverable; users can still install
vardoger by following the `llms-install.md` guidance manually.

### OpenClaw ClawHub

- **Surface:** `clawhub skill publish …` (after `clawhub login` — GitHub browser OAuth)
- **Plugin root:** `plugins/openclaw/skills/analyze/`

**Current status (verified 2026-12-21; frozen since 2026-09-27): the public
owner-qualified listing exposes 0.3.2 with a clean moderation verdict and the
mandatory MIT-0 license.** The ClawHub API
(`clawhub.ai/api/v1/skills/vardoger-analyze`) reports `tags.latest` 0.3.2
(created 2026-07-09), moderation verdict `clean` (2026-09-16),
`isSuspicious=false`, license MIT-0, 1,389 downloads, and 17 installs. The
freeze decision is unchanged: Apache-2.0 is retained and no 0.4.x version is
published to ClawHub.

**Correction (2026-12-21) to the 2026-09-27 record:** that record said the
listing exposed 0.3.1 with security status `Review` and that the 0.3.2
publication was no longer the public latest version. The API now shows 0.3.2
(created 2026-07-09) as the latest tag, with a clean verdict dated 2026-09-16,
which predates that record; treat the 2026-09-27 reading as incorrect. The
current ClawHub skill-format contract says every published skill
is MIT-0 and explicitly prohibits conflicting per-skill license terms. The
owner declined dual-licensing and retained Apache-2.0. Do not publish another
ClawHub version; use the supported direct OpenClaw installation instead.

The working tree now has a supported-protocol compatibility path for current
OpenClaw history: after explicit `VARDOGER_OPENCLAW_GATEWAY=1` enablement, a
`--full` analysis delegates only `sessions.list` and `chat.history` to the
official OpenClaw CLI and never queries SQLite. Fixture-backed tests pass. On
2026-09-27, OpenClaw 2026.9.6 also passed live acceptance in a disposable,
loopback-only profile: Vardoger read one synthetic session, excluded an
internal failure row, rejected a rotated-out Gateway credential, and read the
same intact session with the replacement credential. Current direct loopback
CLI calls use OpenClaw's shared-credential backend path rather than a paired
device, so credential rotation is the applicable revocation control.

The public route is
[`clawhub.ai/dstrupl/vardoger-analyze`](https://clawhub.ai/dstrupl/vardoger-analyze),
not the older unqualified `/skills/vardoger-analyze` form.

ClawHub's current command is `clawhub skill publish`; the older flat
`clawhub publish` form below is historical. During this release, npm packages
0.23.0 and 0.23.1 were missing the compiled
`dist/cli/clawdbotConfig.js` module needed by the CLI entrypoint. The release
was dry-run and published through the same current official source
`cmdPublish` implementation. Retry the packaged current CLI before the next
release and use the source path only while that upstream packaging regression
persists.

Originally published 2026-04-22 as `vardoger-analyze@0.3.0` (publish id
`k9796s5r5hk5ea46kxbpwk49dd85axz8`) with no `license:` field — ClawHub
defaulted to MIT-0. Republished 2026-04-24 as `vardoger-analyze@0.3.1`
(publish id `k97ak6n0cc882ajv2x9tb9s7gs85ekp4`) via
`bunx --bun clawhub publish plugins/openclaw/skills/analyze/ --slug vardoger-analyze --name "vardoger — Analyze History" --version 0.3.1 --tags latest --changelog "Add explicit Apache-2.0 license"`
so the uploaded skill carried explicit Apache-2.0 frontmatter matching the
repo; the platform nevertheless continued assigning MIT-0 to the listing.
Post-publish `bunx --bun clawhub inspect vardoger-analyze` temporarily returns
`Skill is hidden while security scan is pending` — this is ClawHub's standard
quarantine window and clears automatically once the scan completes. Future
refreshes: bump `version:` in `plugins/openclaw/skills/analyze/SKILL.md`
(mirrored from the release tag) and re-run the same `clawhub publish` command
with the new version + changelog.

2026-04-25 audit: the live listing still shows `latestVersion.license: "MIT-0"`
despite the `license: Apache-2.0` frontmatter we re-submitted on 2026-04-24 —
inspected the CLI (`npx clawhub publish --help`, v0.9.0) and **ClawHub's
`publish`/`sync` commands have no `--license` flag** and the platform does
not honor frontmatter `license:`, so the MIT-0 label is platform-assigned and
not fixable by another republish. The post-publish security scan has also
resolved (no longer "pending"): moderation verdict is `suspicious` with
reasons `llm_suspicious` + `vt_suspicious`. The scan output correctly
describes the skill's real behavior ("high-privilege access to private data
and the requirement to bypass sandbox protections for global file writes") —
this is an accurate rating of vardoger's scope, not a false positive, and
the listing remains reachable. Decision: do not republish; document the state
and revisit if ClawHub adds a `--license` flag or a maintainer-appeal path.

### claudemarketplaces.com

- **Surface:** [claudemarketplaces.com](https://claudemarketplaces.com)
- **Plugin root:** `.claude-plugin/marketplace.json` (the repo-root manifest we
  added in the 2026-04-27 PR)

**Current status (verified 2026-07-09): unavailable.** The domain redirects to
CrossAI Tools, and the vardoger marketplace path returns 404. Treat this as a
dead, low-priority discovery path; no supported install route depends on it.

Third-party community aggregator of Claude Code plugin marketplaces. Built
and maintained by `@noobsaire` (Marvih Ray) at
[`noobsaire/claudemarketplaces`](https://github.com/noobsaire/claudemarketplaces).
Explicitly "independent project, not affiliated with Anthropic."

**2026-05-06 attribution correction:** the 2026-04-27 note attributed the site
to `@mertduzgun` at `mertbuilds/claudemarketplaces.com`, but `mertbuilds/claudemarketplaces.com`
does not exist (the GitHub user `@mertduzgun` has 0 public repositories). The
real backing repo is `noobsaire/claudemarketplaces` (same README, same
aggregator wording). **Issues are disabled on the real repo**, so the prior
note's fallback escalation ("open an issue at `mertbuilds/claudemarketplaces.com`")
is not a path that exists. The only remaining contact channel is the site's
`/feedback` page, which requires a browser session to submit.

**Registration:** none. Per the project README: *"The site automatically
searches GitHub daily to discover repositories with
`.claude-plugin/marketplace.json` files. All valid marketplaces are
automatically listed — no submission required."* So the same PR that
merged `.claude-plugin/marketplace.json` onto `main` (2026-04-27) is all
the action we need; the aggregator's crawl is expected to pick it up on
its next pass.

**Status 2026-05-15 (18 days after manifest landed):** still not indexed.
Re-probed the aggregator's public catalog endpoint
`https://claudemarketplaces.com/api/marketplaces` — still returns 2,566
marketplace entries (no growth from 2026-05-06; the crawler is either
running but filtering us out, or batch-updating the catalog at lower
frequency than the README's "daily" claim), 0 of which mention vardoger or
dstrupl. The per-URL probe
`curl -sI https://claudemarketplaces.com/marketplace/vardoger | head -1`
still returns `HTTP/2 404`.

**Feedback submitted 2026-05-16.** Owner posted via the site's
`/feedback` form using draft `03-claudemarketplaces-feedback.md` — neutral
"0/2,566 hits, catalog count flat for 9+ days, anything we should adjust?"
framing. Probes still 0 hits / 404 the same day — expected; maintainer
has to manually triage the feedback (no API, no PR path — issues are
disabled on the backing repo). **Check window opens ~2026-05-23 (7d)
and closes ~2026-06-15 (30d).** If still absent at 30 days, this row
is genuinely stuck (no further escalation channel) and we accept that
aggregator-discovery doesn't work for us — not a critical surface;
no user-install path depends on it.

**Historical context** for the prior "next action" note (now superseded):
after 18 days without a crawl hit, we assumed the aggregator's discovery
was either slower than the README's "daily" claim or failing silently on
our manifest. Since the repo
has issues disabled, the only way to flag this to the maintainer is the
site's `/feedback` form. Draft the following into the form from a browser:

> Hi — I noticed
> `https://github.com/dstrupl/vardoger` has had a
> `.claude-plugin/marketplace.json` on `main` since 2026-04-27 but is not
> yet listed in the aggregator (checked via `/api/marketplaces`, 0 hits
> across 2,566 entries as of 2026-05-15 — that catalog count has been flat
> for at least 9 days, which suggests the crawl is either filtering us out
> or running at lower frequency than the README's "daily" claim). Is there
> anything I should adjust on our side to help the crawl pick it up? The
> manifest validates against the schema used by the entries already in
> your catalog (same fields as Anthropic's own official manifest). Thanks!

This is the only available escalation path — Claude cannot submit the form
on behalf of the project owner.

### Planned surfaces (added 2026-12-21)

These rows were added after the 2026-12-21 audit as part of the distribution
plan in [PRD Phase 8](./PRD.md#phase-8--host-coverage-refresh-2026-12-audit--).
All are **Not started**. The four host-backed surfaces wait on the matching
host support described in
[`HOST_COMPATIBILITY.md`](./HOST_COMPATIBILITY.md#summary); the two discovery
items need only owner action.

### skills.sh — first-party listing

- **Surface:** [skills.sh](https://skills.sh) (`npx skills add dstrupl/vardoger`)
- **Plugin root:** repository skills

skills.sh already indexes `github/awesome-copilot/vardoger-analyze` (33
installs) and two third-party forks, but has no first-party `dstrupl/vardoger`
listing. Optional owner action; no host work required.

### GitHub repository topics

- **Surface:** repository settings for
  [`dstrupl/vardoger`](https://github.com/dstrupl/vardoger)
- **Plugin root:** —

Done 2026-12-21: the repository description was corrected and 14 topics
were added for topic-based discovery.

### pi package gallery

- **Surface:** [pi.dev/packages](https://pi.dev/packages) (npm packages with
  the `pi-package` keyword)
- **Plugin root:** `plugins/pi/` (package skeleton, unpublished)

pi support (history reader, writer, skill, `/vardoger` prompt template) is on
`main` for 0.5.0. `plugins/pi/package.json` (`vardoger-pi`, keyword
`pi-package`) is not published to npm yet; npm name availability is
unchecked. pi git sources cannot install a repository subdirectory, so until
the npm package exists the README documents `vardoger setup pi` or
`pi install ./vardoger/plugins/pi` from a local clone.

### OpenCode community catalogs

- **Surface:** community catalogs only; OpenCode has no official marketplace
- **Plugin root:** — (pending OpenCode support)

### Google Antigravity Marketplace

- **Surface:** curated Google Antigravity Marketplace
- **Plugin root:** — (pending Antigravity support)

### JetBrains Junie extensions

- **Surface:** [`JetBrains/junie-extensions`](https://github.com/JetBrains/junie-extensions)
- **Plugin root:** — (pending Junie support)

Junie accepts `.claude-plugin/marketplace.json`, so the existing repo-root
Claude Code marketplace manifest may be reusable once Junie support exists.

## How to update this table

1. When you open a submission, move the row to **Submitted** and fill in the
   "Submitted" date (UTC).
2. When a marketplace reviewer responds, either move the row to
   **Changes requested** or **Live** (and fill in "Live on"). Add the
   feedback / merge notes to that marketplace's subsection under
   [Per-marketplace details](#per-marketplace-details).
3. In the same PR, check the matching box under
   [PRD §5 Platform integrations](./PRD.md#phase-4--marketplace-publishing-in-progress)
   so both files stay in sync.
4. Bump the "Last refreshed" date at the top of this file, and refresh the
   per-row "Last checked" notes for any rows you verified.

## Why each submission matters

- **Grok Build (formerly Cursor) registry** — removes the `pipx install`
  prerequisite for Grok Build users; they can install directly from the in-app
  marketplace.
- **Claude Code directory** — same story for Claude Code; also enables
  discoverability and the `/plugin` install UX.
- **Codex custom + official** — the repaired custom marketplace is the direct
  install route; the now-available official directory is the primary new
  native discovery opportunity.
- **Copilot CLI custom + `awesome-copilot`** — GitHub's plugin marketplace
  lets users register our repo as a source directly; `awesome-copilot` is
  supplementary for discoverability.
- **Windsurf** — no public submission form today; direct MCP configuration and
  a native `.windsurf/skills/` package are the practical install paths.
- **Cline MCP marketplace** — single-click install for Cline users once
  merged; the `llms-install.md` file guides Cline through the install.
- **ClawHub** — the legacy listing remains discoverable but is frozen because
  its mandatory MIT-0 terms conflict with Vardoger's retained Apache-2.0
  license. Direct setup is the supported OpenClaw install path.
- **Official MCP Registry** — `registry.modelcontextprotocol.io` is the
  canonical cross-vendor MCP feed, ingested by Docker Desktop's MCP Toolkit,
  VS Code's MCP picker, Windsurf's enterprise Internal MCP Registry feature,
  and any other MCP host that syncs it. One submission here radiates vardoger
  out to multiple hosts without per-vendor work — including the only
  Windsurf-reachable path for enterprise users.
- **McpMux** — single entry point into Cursor, Claude Desktop, VS Code, and
  Windsurf for users who run the McpMux desktop gateway; low-friction PR
  submission reaches all four clients at once.
- **Docker MCP Registry** — Docker Desktop's MCP Toolkit is a large
  distribution surface for containerized MCP servers; requires a Dockerfile
  and therefore depends on a separate decision to containerize vardoger.

## Next session pickup

For owner-only click-through instructions and post-submission verification,
see [`MANUAL_SUBMISSION_RUNBOOK.md`](./MANUAL_SUBMISSION_RUNBOOK.md).

As of 2026-12-21 (after the 0.4.1 release and distribution follow-ups):

1. Owner: update the Claude Code community catalog submission so the pin
   moves from 0.3.2 to 0.4.1.
2. Owner: rebuild the Codex archive (`uv run python
   scripts/build-codex-submission.py`) and submit through **Skills only**.
3. Owner: follow up with Grok Build (formerly Cursor) support on the
   2026-09-27 recovery application; do not submit a duplicate.
4. Wait on Copilot PR #56 (0.4.1) and McpMux PR #461 without pinging.
   Docker PR #2949 is stuck while `docker/mcp-registry` is archived.
5. Leave `cline/marketplace#143` open without further investment; ClawHub
   stays frozen and Devin live acceptance stays account-gated.
6. After 0.5.0: republish the MCP Registry entry, bump Copilot PR #56 and
   McpMux with the new platforms, and publish the pi package.
7. Optional owner discovery: a first-party skills.sh listing.

## Superseded 2026-05 pickup plan

Retained below as historical submission evidence; its dates and actions are no
longer the current plan.

### 1. Verify-after-posting probes (all three owner actions in flight)

The three owner-only browser actions from the 2026-05-15 audit were all
posted 2026-05-16. Drafts used live at `/tmp/vardoger-marketplace-drafts/`
(not committed). Each has a check window: the 7-day mark opens
~2026-05-23, the 30-day deadline is ~2026-06-15. If a row hasn't flipped
by its 30-day deadline, the per-row escalation path is documented in the
row's body (file an issue / email support / accept defeat).

- **[Claude Code — community catalog](#claude-code--community-catalog)** —
  re-submitted via `platform.claude.com/plugins/submit` with the
  "re-add request, not version bump" framing. Probe (run after any new
  mirror commit — next bulk sync ETA 2026-05-20 to 2026-05-27 based on
  cadence):
  ```bash
  curl -sL https://raw.githubusercontent.com/anthropics/claude-plugins-community/main/.claude-plugin/marketplace.json \
    | python3 -c 'import json,sys; print(len([p for p in json.load(sys.stdin)["plugins"] if p["name"]=="vardoger"]))'
  ```
  Expect `0` until the next sync includes us; `1` is success. 30-day
  escalation: file the optional `04-anthropic-mirror-issue.md` draft and
  contact Anthropic support.
- **[Cursor Plugin Registry](#cursor-plugin-registry)** — defense-in-depth
  resubmit via `cursor.com/marketplace/publish`. Probes:
  ```bash
  curl -sI https://cursor.com/marketplace/vardoger | head -1   # expect HTTP/2 200
  curl -sI https://cursor.com/plugins/vardoger     | head -1   # expect 308 → 200
  gh api repos/cursor/plugins/contents/vardoger?ref=main        # expect non-404
  ```
  30-day escalation: email Anysphere support directly (no public channel).
- **[claudemarketplaces.com](#claudemarketplacescom)** — `/feedback` form
  posted. Probes:
  ```bash
  curl -sL https://claudemarketplaces.com/api/marketplaces | python3 -c \
    'import json,sys; d=json.load(sys.stdin); print(len([m for m in d if "vardoger" in __import__("json").dumps(m).lower()]))'
  curl -sI https://claudemarketplaces.com/marketplace/vardoger | head -1
  ```
  Expect `>=1` and `200` once aggregator picks us up. 30-day escalation:
  none (accept the row as stuck; not a critical surface).

### 2. Long-tail rows — deprioritized to 60-day polling cadence

The 2026-05-15 audit revealed both reviewer queues are functionally
broken, not just slow: pinging or polling more frequently than every
60 days is wasted effort. Both rows stay open / submitted, but bumped
out of the "every-session check" loop.

- **[Cline MCP Marketplace issue #1394](#cline-mcp-marketplace)** —
  marketplace has 1,377 open issues, 1,230 of them older than ours.
  Surface "triage" is misleading (the recent batch close was
  self-withdrawals). Re-check 2026-07-14 (60d) unless something obvious
  changes upstream. Probe:
  `gh issue view 1394 --repo cline/mcp-marketplace --json state,comments,updatedAt`.
- **[Docker MCP Registry PR #2949](#docker-mcp-registry)** — 199 of last
  200 merged PRs were automated bot pin updates; new submissions are
  effectively not draining (150 non-chore PRs older than ours in
  backlog, oldest from 2026-02-12). Re-check 2026-07-14 (60d). Probe:
  `gh pr view 2949 --repo docker/mcp-registry --json state,reviewDecision,comments,updatedAt,mergeable`.
  Note: vardoger is already reachable from Docker Desktop's MCP Toolkit
  via the Official MCP Registry feed, which the Toolkit ingests in
  parallel with its own catalog — so this row's user-impact is currently
  zero, only the listing-presence is missing.
- **[Claude Code — curated directory](#claude-code--curated-directory)** —
  watch-only row. Probe:
  `curl -sL https://raw.githubusercontent.com/anthropics/claude-plugins-official/main/.claude-plugin/marketplace.json | grep -c '"name": "vardoger"'`
  (expect `0` indefinitely; `1` would mean Anthropic curated us in
  unsolicited). The catalog has grown from 160 → 172 entries between
  2026-05-06 and 2026-05-15 (Anthropic continues to add curated plugins),
  but no community-submitted entries among the new arrivals. No action
  required unless this flips.

2026-05-15: Claude Code community catalog row regressed from **Live** to
**Removed in upstream sync** after the 2026-05-13 bulk sync cleaned up our
entry. Added to the owner-only list above as the highest-priority item
(returning a Live row to Live is more valuable than chasing a never-Live
row).

McpMux PR #113 dropped off on 2026-04-24 — merged as
[`495adbc`](https://github.com/mcpmux/mcp-servers/commit/495adbc131a7ea2acd8df29869b391cc2cb05cbe);
row is now **Live**. `awesome-copilot` PR #1461 dropped off on 2026-04-28 —
merged as
[`2f4f41b8`](https://github.com/github/awesome-copilot/commit/2f4f41b8bdeae0a96a4370f9d77358eafec4fe8f)
into `staged`, auto-published to `main`; row is now **Live**.

If any of the remaining rows flip, update the row's Status / Live on, add
merge notes to the corresponding
[per-marketplace subsection](#per-marketplace-details), and bump "Last
refreshed" at the top of this file in the same commit.

### 3. Not actionable today — revisit only on upstream change

- **Windsurf MCP Store** — re-verified 2026-04-22; still curated, no public
  submission endpoint. Revisit only if Windsurf announces a self-serve flow
  or makes the `windsurf-mcp-registry://` deeplink target third-party
  manifests. The Enterprise internal-registry path is covered by the
  **Official MCP Registry** row in the table above.
- **Historical Codex note:** the directory was blocked upstream in 2026-05;
  that block has since been removed. Follow the current submission plan above.
