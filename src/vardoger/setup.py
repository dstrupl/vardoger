# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Platform setup for vardoger.

Handles post-install registration for each supported platform:
  - Grok Build (formerly Cursor): registers MCP server in ~/.cursor/mcp.json
  - Claude Code: creates plugin directory and prints activation command
  - Codex: creates plugin directory and registers in marketplace.json
  - OpenClaw: installs analysis skill to ~/.openclaw/skills/vardoger/
  - Windsurf (legacy): prints a deprecation notice and runs the Devin setup
  - Cline: installs a native skill and prepares the global rules directory
  - Devin: installs a native skill and prepares supported ATIF imports/rules
  - Pi: installs a skill and /vardoger prompt template; prints the MCP command
  - GitHub Copilot in VS Code: installs a personal skill and prints the
    ``code --add-mcp`` registration command
  - OpenCode: installs a native skill and /vardoger command, prints the MCP
    registration command and the history opt-in instructions
"""

from __future__ import annotations

import shlex
import shutil
import sys
from pathlib import Path

from pydantic import ValidationError

from vardoger import __version__
from vardoger.config import ClineConfig, CopilotConfig, OpenCodeConfig, PiConfig, VSCodeConfig
from vardoger.legacy import WINDSURF_DEPRECATION_NOTICE
from vardoger.models import (
    ClaudePluginManifest,
    CodexMarketplace,
    CodexPluginInterface,
    CodexPluginManifest,
    CursorMcpConfig,
    MarketplaceInterface,
    MarketplacePlugin,
    MarketplacePluginPolicy,
    MarketplacePluginSource,
    McpServerConfig,
    PluginAuthor,
    VSCodeMcpServerDefinition,
)
from vardoger.prompts import analyze_skill_body, opencode_command_prompt, pi_vardoger_command
from vardoger.writers.cline import cline_global_rules_dir
from vardoger.writers.opencode import claude_fallback_notice
from vardoger.writers.windsurf import legacy_global_rules_path

CLAUDE_PLUGIN_MANIFEST = ClaudePluginManifest(
    name="vardoger",
    version=__version__,
    description=(
        "Personalizes your AI assistant from local conversation history "
        "using the active host model."
    ),
    author=PluginAuthor(name="David Strupl"),
    homepage="https://github.com/dstrupl/vardoger",
    repository="https://github.com/dstrupl/vardoger",
    license="Apache-2.0",
    keywords=["personalization", "productivity", "skills", "local-first"],
)

CODEX_PLUGIN_MANIFEST = CodexPluginManifest(
    name="vardoger",
    version=__version__,
    description=(
        "Personalizes your AI assistant from local conversation history "
        "using the active host model."
    ),
    author=PluginAuthor(name="David Strupl"),
    homepage="https://github.com/dstrupl/vardoger",
    repository="https://github.com/dstrupl/vardoger",
    license="Apache-2.0",
    keywords=["personalization", "productivity", "skills", "local-first"],
    interface=CodexPluginInterface(
        displayName="Vardoger",
        shortDescription="Personalize from your history",
        longDescription=(
            "Vardoger reads your Codex conversation history locally, extracts "
            "behavioral patterns, and generates a personalized AGENTS.md "
            "addition so the assistant adapts to how you actually work. "
            "Local history handling stays on your machine; model-side analysis "
            "follows your host assistant's data policy."
        ),
        developerName="David Strupl",
        category="Productivity",
        capabilities=["Read", "Write"],
        websiteURL="https://github.com/dstrupl/vardoger",
        privacyPolicyURL="https://github.com/dstrupl/vardoger/blob/main/PRIVACY.md",
        termsOfServiceURL="https://github.com/dstrupl/vardoger/blob/main/TERMS.md",
        defaultPrompt=[
            "Analyze my Codex history and personalize how you work with me.",
            "Show what you have learned about my working preferences.",
            "Refresh my Vardoger personalization from recent conversations.",
        ],
    ),
)


def _vardoger_plugin_dir() -> Path:
    return Path.home() / ".vardoger" / "plugins"


_PLATFORM_LABELS: dict[str, str] = {
    "claude-code": "Claude Code",
    "codex": "Codex",
    "openclaw": "OpenClaw",
    "cline": "Cline",
    "devin": "Devin Local",
    "pi": "Pi",
    "vscode": "GitHub Copilot in VS Code",
    "opencode": "OpenCode",
}

_PLATFORM_SKILL_NAMES: dict[str, str] = {
    "cline": "vardoger-analyze",
    "pi": "vardoger-analyze",
    "vscode": "vardoger-analyze",
    "opencode": "vardoger-analyze",
}

VSCODE_MCP_SERVER = VSCodeMcpServerDefinition(
    name="vardoger",
    command="vardoger",
    args=["mcp"],
    env={"VARDOGER_MCP_PLATFORM": "vscode"},
)


def _render_skill(platform: str) -> str:
    """Compose frontmatter + shared body into a full SKILL.md for a platform."""
    label = _PLATFORM_LABELS.get(platform, platform)
    skill_name = _PLATFORM_SKILL_NAMES.get(platform, "analyze")
    description = (
        f"Use when the user asks to personalize their assistant, to use vardoger, "
        f"or to analyze their {label} conversation history. Runs the vardoger CLI "
        f"to read past conversations and generate tailored instructions."
    )
    frontmatter = [f"name: {skill_name}", f'description: "{description}"']
    if platform == "openclaw":
        frontmatter.extend(
            (
                f'version: "{__version__}"',
                "license: Apache-2.0",
                'homepage: "https://github.com/dstrupl/vardoger"',
                "metadata:",
                "  openclaw:",
                "    requires:",
                "      bins:",
                "        - vardoger",
            )
        )
    return "\n".join(("---", *frontmatter, "---", analyze_skill_body(platform, label)))


def _write_skill(plugin_dir: Path, platform: str) -> None:
    """Write the SKILL.md file for a CLI-based platform."""
    skill_dir = plugin_dir / "skills" / "analyze"
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(_render_skill(platform), encoding="utf-8")


def setup_cursor() -> None:
    """Register the vardoger MCP server in ~/.cursor/mcp.json."""
    mcp_config_path = Path.home() / ".cursor" / "mcp.json"
    mcp_config_path.parent.mkdir(parents=True, exist_ok=True)

    if mcp_config_path.is_file():
        raw = mcp_config_path.read_text(encoding="utf-8")
        try:
            config = CursorMcpConfig.model_validate_json(raw)
        except ValidationError:
            config = CursorMcpConfig()
    else:
        config = CursorMcpConfig()

    config.mcpServers["vardoger"] = McpServerConfig(
        command=sys.executable,
        args=["-m", "vardoger.mcp_server"],
    )

    mcp_config_path.write_text(config.model_dump_json(indent=2) + "\n", encoding="utf-8")

    print(f"Registered vardoger MCP server in {mcp_config_path}")
    print("Project personalizations use `.cursor/rules/vardoger.mdc`.")
    print("Restart Grok Build (formerly Cursor) to activate.")
    print()
    _print_getting_started()


def setup_claude_code() -> None:
    """Create the Claude Code plugin directory and print activation command."""
    plugin_dir = _vardoger_plugin_dir() / "claude-code"

    manifest_dir = plugin_dir / ".claude-plugin"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    (manifest_dir / "plugin.json").write_text(
        CLAUDE_PLUGIN_MANIFEST.model_dump_json(indent=2, exclude_none=True) + "\n",
        encoding="utf-8",
    )

    _write_skill(plugin_dir, "claude-code")

    print(f"Created Claude Code plugin at {plugin_dir}")
    print()
    print("Activate by starting Claude Code with:")
    print(f"  claude --plugin-dir {plugin_dir}")
    print()
    _print_getting_started()


def setup_codex() -> None:
    """Create the Codex plugin directory and register in marketplace.json.

    Codex resolves each plugin's ``source.path`` relative to the *parent* of
    the ``.agents/`` directory that holds ``marketplace.json`` (e.g. ``$HOME``
    for the personal marketplace) — not the ``.agents/plugins/`` folder
    itself. We therefore install the plugin under ``~/.codex/plugins/vardoger``
    and reference it as ``./.codex/plugins/vardoger`` so Codex can locate the
    manifest and show the plugin with its display name, description, and an
    install button in ``/plugins``.
    """
    marketplace_path = Path.home() / ".agents" / "plugins" / "marketplace.json"
    marketplace_path.parent.mkdir(parents=True, exist_ok=True)
    plugin_rel_path = "./.codex/plugins/vardoger"
    plugin_dir = Path.home() / ".codex" / "plugins" / "vardoger"

    manifest_dir = plugin_dir / ".codex-plugin"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    (manifest_dir / "plugin.json").write_text(
        CODEX_PLUGIN_MANIFEST.model_dump_json(indent=2, exclude_none=True) + "\n",
        encoding="utf-8",
    )

    _write_skill(plugin_dir, "codex")

    if marketplace_path.is_file():
        raw = marketplace_path.read_text(encoding="utf-8")
        try:
            marketplace = CodexMarketplace.model_validate_json(raw)
        except ValidationError:
            marketplace = CodexMarketplace()
    else:
        marketplace = CodexMarketplace()

    if marketplace.interface is None:
        marketplace.interface = MarketplaceInterface(displayName="Local Plugins")

    marketplace.plugins = [p for p in marketplace.plugins if p.name != "vardoger"]
    marketplace.plugins.append(
        MarketplacePlugin(
            name="vardoger",
            source=MarketplacePluginSource(source="local", path=plugin_rel_path),
            policy=MarketplacePluginPolicy(
                installation="AVAILABLE",
                authentication="ON_INSTALL",
            ),
            category="Productivity",
        )
    )

    marketplace_path.write_text(
        marketplace.model_dump_json(indent=2, exclude_none=True) + "\n",
        encoding="utf-8",
    )

    print(f"Created Codex plugin at {plugin_dir}")
    print(f"Registered in {marketplace_path}")
    print("Restart Codex, run /plugins, pick the 'Local Plugins' marketplace, and install.")
    print()
    _print_getting_started()


def setup_openclaw() -> None:
    """Install the vardoger analysis skill into OpenClaw's user skill directory."""
    skill_dir = Path.home() / ".openclaw" / "skills" / "vardoger"
    skill_dir.mkdir(parents=True, exist_ok=True)

    _write_skill(skill_dir, "openclaw")

    print(f"Installed vardoger skill to {skill_dir}")
    print("OpenClaw will discover it automatically on the next session.")
    print()
    _print_getting_started()


def setup_copilot() -> None:
    """Prepare the GitHub Copilot CLI instructions path for vardoger output.

    Copilot CLI does have a plugin marketplace (see ``plugins/copilot/`` in
    this repo) but plugin installation goes through ``copilot plugin install``
    rather than a ``vardoger setup`` flow. This command focuses on the
    personalization surface: it ensures ``<copilot-home>/copilot-instructions.md``
    exists (creating a short placeholder when absent) so that
    ``vardoger analyze --platform copilot`` can write a fenced
    ``<!-- vardoger:start --> ... <!-- vardoger:end -->`` block without
    clobbering user-authored instructions.
    """
    instructions_path = CopilotConfig.from_env().instructions_path
    instructions_path.parent.mkdir(parents=True, exist_ok=True)

    if not instructions_path.is_file():
        instructions_path.write_text(
            "# Copilot CLI instructions\n\n"
            "This file is read by GitHub Copilot CLI. vardoger will manage a\n"
            "fenced section below marked by `<!-- vardoger:start -->` and\n"
            "`<!-- vardoger:end -->`. Everything outside that section is\n"
            "yours to edit.\n",
            encoding="utf-8",
        )

    print(f"Prepared Copilot instructions at {instructions_path}")
    print("Run `vardoger analyze --platform copilot` to generate a personalization.")
    print()
    print("Optional: install the analyze skill as a Copilot CLI plugin so you can")
    print("invoke it from inside Copilot.")
    print("  copilot plugin marketplace add dstrupl/vardoger:plugins/copilot")
    print("  copilot plugin install vardoger@vardoger")
    print()
    _print_getting_started()


def setup_windsurf() -> None:
    """Explain the Windsurf deprecation and set up Devin Local instead.

    Windsurf's Cascade agent was removed in Devin Desktop 3.9.19, so the old
    Windsurf skill and global rules locations are no longer prepared. Legacy
    artifacts from earlier setups are reported but never deleted: the old
    skill is still imported by Devin Local, where it would duplicate the
    Devin skill, and Devin Local does not read the old global rules file.
    """
    print(f"vardoger: {WINDSURF_DEPRECATION_NOTICE}")
    print("Setting up Devin Local instead.")
    print()
    setup_devin()

    legacy_skill = Path.home() / ".codeium" / "windsurf" / "skills" / "vardoger-analyze"
    if legacy_skill.is_dir():
        print()
        print(f"Note: an older Vardoger Windsurf skill exists at {legacy_skill}.")
        print("Devin Local imports it alongside the Devin skill; remove it to avoid")
        print("a duplicate skill.")
    legacy_rules = legacy_global_rules_path()
    if legacy_rules.is_file():
        print()
        print(f"Note: Devin Local does not read {legacy_rules}.")
        print("Any vardoger block in it is obsolete and can be removed.")


def setup_cline() -> None:
    """Install the Cline skill and prepare the user-global rules directory.

    Cline scans ``<cline-dir>/skills/<name>/SKILL.md`` for user skills
    (``CLINE_DIR`` relocates ``~/.cline``).
    """
    rules_dir = cline_global_rules_dir()
    rules_dir.mkdir(parents=True, exist_ok=True)

    skill_dir = ClineConfig.from_env().skills_dir / _PLATFORM_SKILL_NAMES["cline"]
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(_render_skill("cline"), encoding="utf-8")

    print(f"Prepared Cline global rules directory at {rules_dir}")
    print(f"Installed Cline skill at {skill_dir}")
    print("Run `vardoger analyze --platform cline` to generate a user-wide")
    print("personalization in `vardoger.md`.")
    print("For project-only rules, pass `--scope project --project .`; the writer")
    print("uses `.cline/rules/vardoger.md` unless the project already has a")
    print("legacy `.clinerules` file or directory, which it preserves.")
    print()
    _print_getting_started()


def setup_devin() -> None:
    """Install Devin's skill and prepare supported export and rule paths."""
    import_dir = Path.home() / ".vardoger" / "imports" / "devin"
    import_dir.mkdir(parents=True, exist_ok=True)

    rules_path = Path.home() / ".config" / "devin" / "AGENTS.md"
    rules_path.parent.mkdir(parents=True, exist_ok=True)
    if not rules_path.is_file():
        rules_path.write_text(
            "# Devin global rules\n\n"
            "Vardoger manages only the fenced section marked by "
            "`<!-- vardoger:start -->` and `<!-- vardoger:end -->`.\n",
            encoding="utf-8",
        )

    skill_dir = Path.home() / ".config" / "devin" / "skills" / "analyze"
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(_render_skill("devin"), encoding="utf-8")

    print(f"Prepared Devin ATIF import directory at {import_dir}")
    print(f"Prepared Devin global rules at {rules_path}")
    print(f"Installed Devin skill at {skill_dir}")
    print("Enable a supported transcript for each new CLI session with:")
    print(f"  devin --export {import_dir}/<session-name>.json -- <prompt>")
    print("Then run `vardoger analyze --platform devin`.")
    print()
    _print_getting_started()


def setup_pi() -> None:
    """Install pi's skill and ``/vardoger`` prompt template; print the MCP command.

    pi scans ``<agent-dir>/skills/<name>/SKILL.md`` and exposes
    ``<agent-dir>/prompts/*.md`` as slash commands (``PI_CODING_AGENT_DIR``
    relocates ``~/.pi/agent``). Registering the MCP server edits pi's own
    ``mcp.json``, so the ``pi mcp add`` command is printed rather than run.
    """
    config = PiConfig.from_env()
    skill_name = _PLATFORM_SKILL_NAMES["pi"]
    skill_dir = config.skills_dir / skill_name
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(_render_skill("pi"), encoding="utf-8")

    command_path = config.prompts_dir / "vardoger.md"
    command_path.parent.mkdir(parents=True, exist_ok=True)
    command_path.write_text(pi_vardoger_command(), encoding="utf-8")

    mcp_command = shlex.join(
        [
            "pi",
            "mcp",
            "add",
            "vardoger",
            "--env",
            "VARDOGER_MCP_PLATFORM=pi",
            "--",
            sys.executable,
            "-m",
            "vardoger.mcp_server",
        ]
    )
    print(f"Installed pi skill at {skill_dir}")
    print(f"Installed pi prompt template at {command_path}")
    print(f"Run /reload in pi, then use /skill:{skill_name} or /vardoger.")
    print("Or run `vardoger analyze --platform pi` to write a personalization into")
    print(f"the context file pi loads from {config.agent_dir} (AGENTS.md by default).")
    print()
    print("Optional: expose the vardoger MCP tools to pi with:")
    print(f"  {mcp_command}")


def setup_vscode() -> None:
    """Install the analyze skill for Copilot Chat in VS Code and print MCP setup.

    VS Code discovers personal skills in ``<copilot-home>/skills/<name>/SKILL.md``
    (``COPILOT_HOME`` relocates ``~/.copilot``); Copilot CLI scans the same
    directory. Vardoger never edits VS Code settings: the MCP registration
    command is printed for the user to run.
    """
    skill_dir = CopilotConfig.from_env().skills_dir / _PLATFORM_SKILL_NAMES["vscode"]
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(_render_skill("vscode"), encoding="utf-8")

    import_dir = VSCodeConfig.from_env().import_dir
    import_dir.mkdir(parents=True, exist_ok=True)

    print(f"Installed VS Code skill at {skill_dir}")
    print(f"Prepared VS Code chat import directory at {import_dir}")
    print("Run `vardoger analyze --platform vscode` to generate a personalization in")
    print("the Copilot instructions block shared with `--platform copilot`.")
    print()
    print("Sessions run with VS Code's default Copilot harness are stored by the")
    print("Copilot CLI engine and are analyzed with `--platform copilot`.")
    print("`--platform vscode` reads Local-harness sessions and chats you save with")
    print(f'"Chat: Export Chat..." into {import_dir}.')
    print()
    print("Optional: register the vardoger MCP server with VS Code:")
    print(f"  code --add-mcp '{VSCODE_MCP_SERVER.model_dump_json()}'")
    print()
    _print_getting_started()


def setup_opencode() -> None:
    """Install OpenCode's skill and command; print MCP and history opt-in steps.

    Nothing is registered by running the OpenCode CLI: the MCP command is
    printed for the user to run, and the global ``AGENTS.md`` is left alone
    because creating it disables OpenCode's ``~/.claude/CLAUDE.md`` fallback.
    """
    config = OpenCodeConfig.from_env()
    skill_dir = config.skills_dir / _PLATFORM_SKILL_NAMES["opencode"]
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(_render_skill("opencode"), encoding="utf-8")

    command_path = config.commands_dir / "vardoger.md"
    command_path.parent.mkdir(parents=True, exist_ok=True)
    command_path.write_text(opencode_command_prompt(), encoding="utf-8")

    binary_found = shutil.which(config.binary) is not None
    binary = config.binary if binary_found else "opencode"
    mcp_env = ["--env", "VARDOGER_MCP_PLATFORM=opencode", "--env", "VARDOGER_OPENCODE_HISTORY=1"]
    if config.binary != "opencode":
        mcp_env.extend(("--env", f"VARDOGER_OPENCODE_BIN={config.binary}"))
    mcp_command = shlex.join(
        [
            binary,
            "mcp",
            "add",
            "vardoger",
            "--global",
            *mcp_env,
            "--",
            sys.executable,
            "-m",
            "vardoger.mcp_server",
        ]
    )

    print(f"Installed OpenCode skill at {skill_dir}")
    print(f"Installed OpenCode /vardoger command at {command_path}")
    print()
    print("History access is opt-in: Vardoger reads OpenCode history only through")
    print("the official `opencode` CLI, which talks to your running OpenCode service.")
    print("It never opens OpenCode's database. To allow it, set:")
    print("  export VARDOGER_OPENCODE_HISTORY=1")
    if not binary_found:
        print(f"The OpenCode CLI '{config.binary}' is not on PATH; also set:")
        print("  export VARDOGER_OPENCODE_BIN=/full/path/to/opencode")
    print("For the skill and /vardoger command, the OpenCode service must see the")
    print("same variables; persist them and restart the service:")
    service = shlex.join([binary, "service"])
    print(f"  {service} set env VARDOGER_OPENCODE_HISTORY 1")
    if binary != "opencode":
        print(f"  {service} set env VARDOGER_OPENCODE_BIN {shlex.quote(binary)}")
    print(f"  {service} restart")
    print()
    print("Optional: register the Vardoger MCP server globally (omit the")
    print("VARDOGER_OPENCODE_HISTORY env to keep history access off):")
    print(f"  {mcp_command}")
    notice = claude_fallback_notice(config)
    if notice is not None:
        print()
        print(f"Note: {notice}")
    print()
    print("Then run `vardoger analyze --platform opencode` or use /vardoger in OpenCode.")
    print()
    _print_getting_started()


def _print_getting_started() -> None:
    print('Getting started: say "personalize my assistant" to your AI assistant.')
