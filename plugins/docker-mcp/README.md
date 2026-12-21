# vardoger — Docker MCP Registry submission

Tracked copy of the [`docker/mcp-registry`](https://github.com/docker/mcp-registry)
entry that publishes `mcp/vardoger` on Docker Hub and lists vardoger in Docker
Desktop's MCP Toolkit.

Submission [PR #2949](https://github.com/docker/mcp-registry/pull/2949) remains
open and, as of 2026-12-21, is still awaiting review. On 2026-09-27 its branch
was rebased onto current upstream and both the submitted and tracked entries
were pinned to the peeled `0.4.0` release commit
`f189c2a824b795c1f5985c3f4a6729f2d645e348`.

## What's in this folder

- [`server.yaml`](./server.yaml) — the registry metadata Docker's
  `task create` wizard emits, pinned to a specific vardoger release commit so
  Docker's build pipeline produces a reproducible `mcp/vardoger:<tag>` image.

## Runtime contract

The runtime image lives at [`../../Dockerfile`](../../Dockerfile) in the
repository root. It:

- Builds vardoger from the pinned source commit (multi-stage Python 3.12 slim).
- Runs as a non-root user (UID 1000).
- Exposes `vardoger mcp` as the `ENTRYPOINT` so the MCP host drives it over
  stdio, identical to `pipx`-installed deployments.
- Expects the caller's host `$HOME` to be bind-mounted at `/host-home` and
  sets `HOME=/host-home` so `Path.home()` resolves against real host paths
  (`~/.cursor`, `~/.claude`, `~/.codex`, `~/.openclaw`, `~/.copilot`,
  `~/.codeium/windsurf`, `~/.config/devin`, `~/.cline`, `~/.vardoger`).
- Does not inherit host environment variables such as `CLAUDE_CONFIG_DIR`,
  `CODEX_HOME`, `CLINE_DIR`, `CLINE_DATA_DIR`, or `CLINE_SESSION_DATA_DIR`
  (honored since 0.4.1). If you relocated a host's data outside `$HOME`, mount
  that directory too and pass the matching variable with its container path.

### Cline coverage

- **Cline 4.x (since 0.4.1):** sessions under
  `~/.cline/data/sessions/<id>/<id>.messages.json` and pre-SDK tasks under
  `~/.cline/data/tasks/` are read from the container once the image is built
  from a 0.4.1 or later commit. With the default `$HOME:/host-home` mount
  they resolve automatically; if Cline's data lives elsewhere, mount it
  (for example `-v "$CLINE_DATA_DIR:/cline-data"`) and set
  `CLINE_DATA_DIR=/cline-data` inside the container. The currently pinned
  0.4.0 image does not read these paths.
- **Not covered — legacy VS Code tasks:** pre-v4 Cline task history under VS
  Code's `globalStorage` lives at different host paths on macOS
  (`~/Library/Application Support/Code/...`), Linux (`~/.config/Code/...`),
  and Windows (`%APPDATA%\Code\...`). vardoger's Cline adapter resolves that
  path from `sys.platform` at runtime, which inside a Linux container always
  reports `linux`, so only Linux hosts' legacy tasks are found. Users with
  legacy VS Code Cline history on macOS or Windows should install via
  `pipx install vardoger` instead of the Docker image. See
  [`HOST_COMPATIBILITY.md`](../../HOST_COMPATIBILITY.md#cline-4x).

After 0.4.1 is released, re-pin `source.commit` in
[`server.yaml`](./server.yaml) and update its Cline note, which still
describes the 0.4.0 limitation.

## Before submitting (one-time prep)

1. **Cut a PyPI release.** `server.yaml` points at a specific commit in
   `dstrupl/vardoger`. Cut the release (for example, `vX.Y.Z`) and let the
   [`publish.yml`](../../.github/workflows/publish.yml) workflow push the new
   wheel to PyPI. The Docker Hub image tag Docker builds for us tracks the
   tag plus `latest`, so a bump here means a bump on Docker Hub after the
   registry merges the PR.
2. **Pin `source.commit`.** Replace the `TBD` placeholder in
   [`server.yaml`](./server.yaml) with the commit SHA of the release tag.
   Use `git rev-list -1 vX.Y.Z` (or `git rev-parse vX.Y.Z^{}`) — **not**
   plain `git rev-parse vX.Y.Z`, which returns the annotated tag object SHA and
   is not what Docker's `source.commit` expects.
3. **Smoke-test the image locally.** From a checkout at that commit:

   ```bash
   docker build -t mcp/vardoger:dev .
   docker run --rm -i \
     -e VARDOGER_MCP_PLATFORM=cursor \
     -v "$HOME:/host-home" \
     mcp/vardoger:dev
   # (stdio — the process stays attached; exit with Ctrl-D / SIGINT)
   ```

   The container should start, read `$HOME/.cursor/...`, and respond on
   stdio. Any `PermissionError` against `/host-home/.vardoger/state.tmp`
   means the bind mount is not writable for UID 1000; re-run with
   `--user $(id -u):$(id -g)`.

## Submitting the PR

Docker's contributor flow (see
[`docker/mcp-registry/CONTRIBUTING.md`](https://github.com/docker/mcp-registry/blob/main/CONTRIBUTING.md))
expects the entry under `servers/<name>/server.yaml`. From a fresh clone of
that repo on a machine with Go 1.24+, Docker Desktop, and
[Task](https://taskfile.dev/):

```bash
# Option A — let Docker's wizard populate the file from the pinned repo+commit:
task wizard   # follow the prompts; point it at github.com/dstrupl/vardoger

# Option B — scaffold from scratch and then overwrite with our tracked copy:
task create -- --category productivity https://github.com/dstrupl/vardoger
cp <vardoger-workspace>/plugins/docker-mcp/server.yaml servers/vardoger/server.yaml

# Either way, run both checks before opening the PR:
task validate -- --name vardoger
task build    -- --tools  vardoger
```

Both commands must exit green — the pipeline builds `mcp/vardoger` from the
pinned commit, runs it, and verifies `tools/list` returns vardoger's MCP
tools. File the PR against
[`docker/mcp-registry`](https://github.com/docker/mcp-registry) using
`.github/PULL_REQUEST_TEMPLATE.md`.

After the PR merges, Docker builds and signs `mcp/vardoger` on Docker Hub,
and the entry becomes installable from Docker Desktop's MCP Toolkit. Update
[`../../MARKETPLACE_STATUS.md`](../../MARKETPLACE_STATUS.md) to flip the row
to **Live** and tick the matching Phase 4 checkbox in
[`../../PRD.md`](../../PRD.md).
