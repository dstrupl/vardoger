# Copyright 2026 David Strupl
# SPDX-License-Identifier: Apache-2.0
"""Shared labels and notices for legacy platform targets.

Windsurf's Cascade agent was removed in Devin Desktop 3.9.19 (2026-09-08):
no new Cascade conversations can be started and old ones are no longer
opened. The ``windsurf`` platform slug stays accepted for backward
compatibility, but every surface routes new personalizations to Devin Local.
"""

from __future__ import annotations

WINDSURF_LEGACY_LABEL = "legacy Windsurf (Cascade removed; use devin)"

WINDSURF_DEPRECATION_NOTICE = (
    "The 'windsurf' platform is deprecated: Windsurf's Cascade agent was removed "
    "in Devin Desktop 3.9.19 (2026-09-08). Vardoger now targets Devin Local for "
    "this slug; use '--platform devin' going forward."
)
