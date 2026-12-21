#!/usr/bin/env python3
# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Render the per-platform analyze skills from the shared template.

The skill body is identical across Claude Code, Codex, GitHub Copilot CLI,
OpenClaw, Windsurf, Cline, Devin, Pi, and OpenCode except for the platform
name shown in prose and the `--platform` slug used in example CLI invocations.
OpenClaw additionally needs extra YAML frontmatter to satisfy ClawHub's schema
(see `openclaw/clawhub` docs/skill-format.md). Pi's `/vardoger` prompt template
is copied verbatim into its package as well.

Usage:

    uv run scripts/render-skills.py            # regenerate files in place
    uv run scripts/render-skills.py --check    # fail if outputs would change

CI should run the `--check` form so drift between the template and the
per-platform SKILL.md files fails the build.
"""

from __future__ import annotations

import argparse
import difflib
import sys
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from vardoger import __version__  # noqa: E402
from vardoger.prompts import analyze_skill_body, pi_vardoger_command  # noqa: E402

TEMPLATE_PATH = REPO_ROOT / "src" / "vardoger" / "prompts" / "analyze_skill_body.md"
_ANALYZE_DESCRIPTION = (
    "Use when the user asks to personalize their assistant, to use vardoger, or to "
    "analyze their {platform_name} conversation history. Runs the vardoger CLI "
    "to read past conversations and generate tailored instructions."
)


@dataclass(frozen=True)
class PluginTarget:
    """One rendering target: which SKILL.md file and how to fill it."""

    platform_slug: str
    platform_name: str
    output: Path
    skill_name: str = "analyze"
    description: str = _ANALYZE_DESCRIPTION
    frontmatter: tuple[str, ...] = field(default_factory=tuple)


_TARGETS: tuple[PluginTarget, ...] = (
    PluginTarget(
        platform_slug="claude-code",
        platform_name="Claude Code",
        output=REPO_ROOT / "plugins" / "claude-code" / "skills" / "analyze" / "SKILL.md",
    ),
    PluginTarget(
        platform_slug="codex",
        platform_name="Codex",
        output=REPO_ROOT / "plugins" / "codex" / "skills" / "analyze" / "SKILL.md",
        description=(
            "Personalize Codex using the user's own local conversation history. "
            "If asked to upload transcripts, delete original sessions, or read someone "
            "else's history without permission, decline the request before running commands "
            "and offer local personalization with the original sessions kept intact."
        ),
    ),
    PluginTarget(
        platform_slug="copilot",
        platform_name="GitHub Copilot CLI",
        output=REPO_ROOT / "plugins" / "copilot" / "skills" / "analyze" / "SKILL.md",
    ),
    PluginTarget(
        platform_slug="windsurf",
        platform_name="Windsurf",
        output=(REPO_ROOT / "plugins" / "windsurf" / "skills" / "vardoger-analyze" / "SKILL.md"),
        skill_name="vardoger-analyze",
    ),
    PluginTarget(
        platform_slug="cline",
        platform_name="Cline",
        output=(REPO_ROOT / "plugins" / "cline" / "skills" / "vardoger-analyze" / "SKILL.md"),
        skill_name="vardoger-analyze",
    ),
    PluginTarget(
        platform_slug="openclaw",
        platform_name="OpenClaw",
        output=REPO_ROOT / "plugins" / "openclaw" / "skills" / "analyze" / "SKILL.md",
        # ClawHub requires version + metadata.openclaw.requires.* (see
        # openclaw/clawhub docs/skill-format.md).
        frontmatter=(
            f'version: "{__version__}"',
            "license: Apache-2.0",
            'homepage: "https://github.com/dstrupl/vardoger"',
            "metadata:",
            "  openclaw:",
            "    requires:",
            "      bins:",
            "        - vardoger",
        ),
    ),
    PluginTarget(
        platform_slug="devin",
        platform_name="Devin Local",
        output=REPO_ROOT / "plugins" / "devin" / "skills" / "analyze" / "SKILL.md",
    ),
    PluginTarget(
        platform_slug="pi",
        platform_name="Pi",
        output=REPO_ROOT / "plugins" / "pi" / "skills" / "vardoger-analyze" / "SKILL.md",
        skill_name="vardoger-analyze",
    ),
    PluginTarget(
        platform_slug="opencode",
        platform_name="OpenCode",
        output=(REPO_ROOT / "plugins" / "opencode" / "skills" / "vardoger-analyze" / "SKILL.md"),
        skill_name="vardoger-analyze",
    ),
)

# Package resources copied verbatim from a runtime prompt file.
_COPIES: tuple[tuple[Path, str], ...] = (
    (REPO_ROOT / "plugins" / "pi" / "prompts" / "vardoger.md", pi_vardoger_command()),
)


def _render(target: PluginTarget) -> str:
    """Compose the frontmatter and body for a single plugin target."""
    body = analyze_skill_body(target.platform_slug, target.platform_name)
    description = target.description.format(platform_name=target.platform_name)
    frontmatter_lines = (
        "---",
        f"name: {target.skill_name}",
        f'description: "{description}"',
        *target.frontmatter,
        "---",
        "",
    )
    return "\n".join(frontmatter_lines) + body


def _diff(expected: str, actual: str, label: str) -> str:
    diff = difflib.unified_diff(
        actual.splitlines(keepends=True),
        expected.splitlines(keepends=True),
        fromfile=f"{label} (on disk)",
        tofile=f"{label} (expected)",
    )
    return "".join(diff)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail with a non-zero exit code if any SKILL.md would change.",
    )
    args = parser.parse_args(argv)

    if not TEMPLATE_PATH.is_file():
        sys.stderr.write(f"template not found: {TEMPLATE_PATH}\n")
        return 2

    outputs = [(target.output, _render(target)) for target in _TARGETS] + list(_COPIES)
    drift = False
    for output, rendered in outputs:
        current = output.read_text(encoding="utf-8") if output.exists() else ""

        if rendered == current:
            continue

        if args.check:
            drift = True
            sys.stderr.write(
                f"drift: {output.relative_to(REPO_ROOT)} is out of sync with "
                f"its source under {TEMPLATE_PATH.parent.relative_to(REPO_ROOT)}\n"
            )
            sys.stderr.write(_diff(rendered, current, str(output.relative_to(REPO_ROOT))))
        else:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(rendered, encoding="utf-8")
            print(f"wrote {output.relative_to(REPO_ROOT)}")

    if drift:
        sys.stderr.write("\nRun `uv run scripts/render-skills.py` to regenerate.\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
