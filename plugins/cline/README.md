# vardoger — Cline Integration

This directory is the install reference for using [vardoger](../../README.md)
with [Cline](https://cline.bot/). Vardoger has three implemented
integration surfaces:

1. **Personalization writer** — `vardoger analyze --platform cline` writes
   user-global rules to `~/Documents/Cline/Rules/vardoger.md`. Explicit
   project scope writes `<project>/.cline/rules/vardoger.md`, or keeps an
   existing `<project>/.clinerules` layout.
2. **Skill** — since 0.4.1, `vardoger setup cline` installs the analyze skill
   at `~/.cline/skills/vardoger-analyze/SKILL.md`.
3. **MCP server** — vardoger ships an MCP server (`vardoger mcp`) that Cline
   can call from its chat UI.

## Compatibility status (2026-12-21)

Audited against released Vardoger 0.4.0; the fixes below ship in the upcoming
0.4.1 patch release. Full findings are in
[`HOST_COMPATIBILITY.md`](../../HOST_COMPATIBILITY.md#cline-4x).

- **Host change:** Replit acquired Cline on 2026-12-16
  ([notice](https://docs.cline.bot/joining-replit)). Hosted sign-ups are
  closed and Cline credits/ClinePass end on 2027-01-15. The open-source
  extension and CLI continue with your own provider keys.
- **Fixed in 0.4.1 — Cline 4.x history:** Vardoger 0.4.0 read only the pre-v4
  VS Code `globalStorage/saoudrizwan.claude-dev/tasks/` layout and found no
  Cline 4.x history. 0.4.1 reads, in order of preference:
  - Cline 4.x sessions at `~/.cline/data/sessions/<id>/<id>.messages.json`
    (subagent transcripts in the same folder are ignored; the project comes
    from the sibling `<id>.json` manifest's `workspace_root` or `cwd`);
  - pre-SDK tasks at `~/.cline/data/tasks/<id>/api_conversation_history.json`
    (CLI, JetBrains, VS Code 3.x);
  - legacy VS Code `globalStorage/saoudrizwan.claude-dev/tasks/` tasks.

  A session that appears in several layouts is read once. `CLINE_DIR`,
  `CLINE_DATA_DIR`, and `CLINE_SESSION_DATA_DIR` relocate the `~/.cline`
  paths as they do for Cline. Vardoger never reads Cline's
  `~/.cline/data/db/sessions.db` index.
- **Since 0.4.1 — project rules:** new projects get `.cline/rules/vardoger.md`,
  Cline's current location. Projects that already have a `.clinerules` file or
  directory (deprecated by Cline, still read) keep that layout.
- **Since 0.4.1 — skill:** `vardoger setup cline` installs
  `~/.cline/skills/vardoger-analyze/SKILL.md` (under `$CLINE_DIR/skills/`
  when set).
- **Works:** global rules in `~/Documents/Cline/Rules/vardoger.md` and the MCP
  server.
- **Marketplace:** [`cline/marketplace#143`](https://github.com/cline/marketplace/pull/143)
  is dormant; the catalog has had no merges since 2026-09-18.

## Prerequisites

- **Python 3.11+** and **pipx** — see the main
  [installation instructions](../../README.md#prerequisites).
- **Cline** — [cline.bot](https://cline.bot/) (the open-source VS Code
  extension, also usable in other VS Code-based editors, or the Cline CLI),
  with your own model provider key.

## Install

### 1. Install the vardoger CLI and prepare Cline rules

```bash
pipx install vardoger
vardoger setup cline
```

`vardoger setup cline` prepares Cline's documented user-global rules directory
and, since 0.4.1, installs the analyze skill at
`~/.cline/skills/vardoger-analyze/SKILL.md`. Running
`vardoger analyze --platform cline` writes a dedicated
`~/Documents/Cline/Rules/vardoger.md` file. To keep personalization inside one
workspace, pass `--scope project --project .`; Vardoger then writes
`.cline/rules/vardoger.md`, or — if the project already uses the legacy
layout — `.clinerules/vardoger.md` or a fenced section inside an existing
single-file `.clinerules`.

### 2. (Optional) Register vardoger as a Cline MCP server

If you want Cline to call into vardoger from its chat UI, add it to Cline's
MCP configuration. Open Cline's **MCP Servers** panel (or edit the JSON
directly) and add:

```json
{
  "mcpServers": {
    "vardoger": {
      "command": "vardoger",
      "args": ["mcp"],
      "env": {
        "VARDOGER_MCP_PLATFORM": "cline"
      },
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

The `VARDOGER_MCP_PLATFORM=cline` environment variable tells vardoger's
MCP server to default to your Cline history and user-global rules rather than
Cursor's rules. Pass `scope="project"` and `project_path="<workspace>"` to an
MCP write when the personalization should apply to only one project. Cline
will pick the change up on next reload.

### 3. Install via Cline's marketplace after approval

Cline's current [`cline/marketplace`](https://github.com/cline/marketplace)
catalog accepts validated pull requests for plugins, skills, and MCP servers.
Vardoger's current MCP entry is submitted as
[`cline/marketplace#143`](https://github.com/cline/marketplace/pull/143) and is
schema-validated; see the [submission package](./submission/README.md). The
catalog has had no merges since 2026-09-18, so treat the PR as dormant and use
the manual configuration in step 2 unless the entry becomes public.
The old [cline/mcp-marketplace issue #1394](https://github.com/cline/mcp-marketplace/issues/1394)
belongs to the superseded issue-based flow and is to be closed as superseded
by PR #143.

## Usage

- `vardoger analyze --platform cline` — writes user-wide personalization to
  `~/Documents/Cline/Rules/vardoger.md`.
- `vardoger analyze --platform cline --scope project --project .` — writes
  project-only personalization to `.cline/rules/vardoger.md` (or the existing
  `.clinerules` layout).
- Ask Cline to analyze your Cline conversation history (the
  `vardoger-analyze` skill handles this since 0.4.1), or invoke the vardoger
  MCP server once it is registered.

### Where the personalization lands

- **Global (default):** `~/Documents/Cline/Rules/vardoger.md`, Cline's
  documented default global rules directory. Vardoger owns this dedicated
  file, so it does not alter other global rule files.
- **Project:** `<project>/.cline/rules/vardoger.md` by default since 0.4.1
  (and whenever that file already exists). If the project already has a
  legacy `.clinerules` directory, Vardoger writes `.clinerules/vardoger.md`;
  if `.clinerules` is a file, it manages a fenced block inside it. Cline still
  reads `.clinerules` but has deprecated it in favor of `.cline/rules/`.
- **Project validation remains on.** Vardoger verifies that `project_path`
  lives inside a real project. If it refuses a project write, pass the real
  workspace root or use global scope.

## Uninstall

- Remove `~/Documents/Cline/Rules/vardoger.md` for global personalization.
- Remove the `~/.cline/skills/vardoger-analyze/` directory (installed by
  `vardoger setup cline` since 0.4.1).
- Remove `.cline/rules/vardoger.md` — or, in legacy layouts,
  `.clinerules/vardoger.md` or the fenced block in a single-file
  `.clinerules` — for project personalization.
- Remove the `"vardoger"` entry from your Cline MCP configuration if you added
  one.
- `pipx uninstall vardoger` to drop the CLI.
