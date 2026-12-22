"""Select the agent host (Codex, Claude Code, or Antigravity) and its per-user paths.

Codex also exports ``CLAUDE_PLUGIN_ROOT`` aliases, so the environment cannot
identify Claude. Claude hook commands start through ``claude-py.sh``, which
sets ``ONEPERSONLABS_HOST=claude``; Antigravity hooks pass ``--host antigravity``
or set ``ONEPERSONLABS_HOST=antigravity``; every other caller is Codex.
"""

from __future__ import annotations

import os
from pathlib import Path

CODEX = "codex"
CLAUDE = "claude"
ANTIGRAVITY = "antigravity"


def host() -> str:
    value = os.environ.get("ONEPERSONLABS_HOST")
    if value == CLAUDE:
        return CLAUDE
    if value == ANTIGRAVITY:
        return ANTIGRAVITY
    return CODEX


def is_claude() -> bool:
    return host() == CLAUDE


def is_antigravity() -> bool:
    return host() == ANTIGRAVITY


def home() -> Path:
    """The host's per-user configuration directory."""
    if is_claude():
        variable, default = "CLAUDE_CONFIG_DIR", Path(".claude")
    elif is_antigravity():
        variable, default = "ANTIGRAVITY_CONFIG_DIR", Path(".gemini") / "config"
    else:
        variable, default = "CODEX_HOME", Path(".codex")
    configured = os.environ.get(variable)
    return Path(configured).expanduser().resolve() if configured else Path.home() / default


def plugin_root(fallback: Path) -> Path:
    variable = "CLAUDE_PLUGIN_ROOT" if is_claude() else "PLUGIN_ROOT"
    configured = os.environ.get(variable)
    return Path(configured).expanduser().resolve() if configured else fallback


def data_dir(codex_relative: str, claude_relative: str | None = None) -> Path:
    """Directory for durable plugin state.

    Codex keeps its historical per-script folder under ``CODEX_HOME``. Claude
    and Antigravity use their per-plugin data directory, falling back to their
    config directory under ``onepersonlabs``.
    """
    if is_claude():
        configured = os.environ.get("CLAUDE_PLUGIN_DATA")
        base = Path(configured).expanduser().resolve() if configured else home() / "onepersonlabs"
        return base / (claude_relative or codex_relative)
    if is_antigravity():
        configured = os.environ.get("PLUGIN_DATA")
        base = Path(configured).expanduser().resolve() if configured else home() / "onepersonlabs"
        return base / (claude_relative or codex_relative)
    return home() / codex_relative
