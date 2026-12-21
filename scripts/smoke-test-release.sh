#!/usr/bin/env bash
#
# Smoke test an installed Vardoger package in an isolated pipx environment.
# Usage: bash scripts/smoke-test-release.sh [version-or-wheel]
# With no argument, use the latest release on PyPI. A local wheel exercises
# the current setup targets even before its version is bumped for release.

set -euo pipefail

RELEASE="${1:-}"

if ! command -v pipx >/dev/null 2>&1; then
    echo "pipx is required: https://pipx.pypa.io/stable/installation/" >&2
    exit 1
fi

TMP_ROOT="$(mktemp -d)"
trap 'rm -rf "$TMP_ROOT"' EXIT
SMOKE_HOME="$TMP_ROOT/home"
mkdir -p "$SMOKE_HOME"

export PIPX_HOME="$TMP_ROOT/pipx"
export PIPX_BIN_DIR="$TMP_ROOT/bin"
export PIPX_MAN_DIR="$TMP_ROOT/man"

case "$RELEASE" in
    "") INSTALL_TARGET="vardoger" ;;
    *.whl) INSTALL_TARGET="$RELEASE" ;;
    *) INSTALL_TARGET="vardoger==$RELEASE" ;;
esac

echo "[install] $INSTALL_TARGET"
pipx install "$INSTALL_TARGET" >/dev/null
INSTALLED_VERSION="$(pipx runpip vardoger show vardoger | awk '/^Version:/ {print $2}')"
echo "[version] $INSTALLED_VERSION"

setup_platforms() {
    local platform
    for platform in "$@"; do
        echo "[setup] $platform"
        env -i HOME="$SMOKE_HOME" PATH="$PATH" "$PIPX_BIN_DIR/vardoger" setup "$platform" >/dev/null
    done
}

setup_platforms cursor claude-code codex openclaw
if [[ "$RELEASE" == *.whl || ! "$INSTALLED_VERSION" =~ ^0\.[0-4]([^0-9]|$) ]]; then
    setup_platforms pi vscode opencode
    for artifact in \
        .pi/agent/skills/vardoger-analyze/SKILL.md \
        .pi/agent/prompts/vardoger.md \
        .copilot/skills/vardoger-analyze/SKILL.md \
        .config/opencode/skills/vardoger-analyze/SKILL.md \
        .config/opencode/commands/vardoger.md; do
        if [[ ! -s "$SMOKE_HOME/$artifact" ]]; then
            echo "Setup did not write $artifact" >&2
            exit 1
        fi
    done
    test -d "$SMOKE_HOME/.vardoger/imports/vscode"
fi

echo "[artifacts] Setup output under temp HOME"
find "$SMOKE_HOME" -maxdepth 6 \( -name "mcp.json" -o -name "plugin.json" -o -name "SKILL.md" -o -name "marketplace.json" \) | sort
echo "Smoke test passed"
