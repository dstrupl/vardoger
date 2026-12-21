# Shared plugin sources

The analyze skill body is a single template shipped as a package resource at
[`src/vardoger/prompts/analyze_skill_body.md`](../../src/vardoger/prompts/analyze_skill_body.md).
It is consumed by two paths:

- Build time — [`scripts/render-skills.py`](../../scripts/render-skills.py) writes
  the rendered `SKILL.md` into each `plugins/<platform>/skills/analyze/`
  (`claude-code`, `codex`, `copilot`, `openclaw`, `devin`) and into
  `plugins/{windsurf,cline,pi,opencode}/skills/vardoger-analyze/`, so the
  marketplace-shipped plugins stay in lock-step. It also copies Pi's
  `/vardoger` prompt template from
  [`src/vardoger/prompts/pi_vardoger_command.md`](../../src/vardoger/prompts/pi_vardoger_command.md)
  to `plugins/pi/prompts/vardoger.md`.
- Runtime — `vardoger setup {claude-code|codex|openclaw|windsurf|devin|cline|pi|vscode|opencode}`
  calls `vardoger.prompts.analyze_skill_body()` and writes the same rendered
  file under each platform's install root: `~/.vardoger/plugins/claude-code/`,
  `~/.codex/plugins/vardoger/`, `~/.openclaw/skills/vardoger/`,
  `~/.config/devin/skills/analyze/`, `~/.cline/skills/vardoger-analyze/`,
  `~/.pi/agent/skills/vardoger-analyze/`, `~/.copilot/skills/vardoger-analyze/`,
  and `~/.config/opencode/skills/vardoger-analyze/`.

## Regenerate

From the repo root:

```bash
uv run scripts/render-skills.py
```

CI runs the same command with `--check` to fail if the rendered outputs drift
from the template (see [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)).
