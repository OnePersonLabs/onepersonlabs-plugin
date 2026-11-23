"""Select the agent host (Codex or Claude Code) and its per-user paths.

Codex also exports ``CLAUDE_PLUGIN_ROOT`` aliases, so the environment cannot
identify Claude. Claude hook commands start through ``claude-py.sh``, which
sets ``ONEPERSONLABS_HOST=claude``; every other caller is Codex.
"""

from __future__ import annotations

import os
from pathlib import Path

CODEX = "codex"
CLAUDE = "claude"


def host() -> str:
    return CLAUDE if os.environ.get("ONEPERSONLABS_HOST") == CLAUDE else CODEX


def is_claude() -> bool:
    return host() == CLAUDE


def home() -> Path:
    """The host's per-user configuration directory."""
    variable, default = ("CLAUDE_CONFIG_DIR", ".claude") if is_claude() else ("CODEX_HOME", ".codex")
    configured = os.environ.get(variable)
    return Path(configured).expanduser().resolve() if configured else Path.home() / default


def plugin_root(fallback: Path) -> Path:
    variable = "CLAUDE_PLUGIN_ROOT" if is_claude() else "PLUGIN_ROOT"
    configured = os.environ.get(variable)
    return Path(configured).expanduser().resolve() if configured else fallback


def data_dir(codex_relative: str, claude_relative: str | None = None) -> Path:
    """Directory for durable plugin state.

    Codex keeps its historical per-script folder under ``CODEX_HOME``. Claude
    uses its per-plugin data directory, falling back to ``~/.claude``.
    """
    if not is_claude():
        return home() / codex_relative
    configured = os.environ.get("CLAUDE_PLUGIN_DATA")
    base = Path(configured).expanduser().resolve() if configured else home() / "onepersonlabs"
    return base / (claude_relative or codex_relative)
