#!/usr/bin/env python3
"""Report local OnePersonLabs instruction updates without injecting stock instructions."""

import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import onepersonlabs_host as agent_host

ROOT = agent_host.plugin_root(Path(__file__).resolve().parent.parent)
sys.path.insert(0, str(ROOT / "skills" / "update-instructions" / "scripts"))
from instructions import home_path, snapshot

# Skill invocation syntax differs by host.
SKILL = "/onepersonlabs:update-instructions" if agent_host.is_claude() else "$onepersonlabs:update-instructions"
HOST_FLAG = " with --host claude" if agent_host.is_claude() else ""


def main():
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError as error:
        raise ValueError(f"invalid hook input: {error}") from None
    if not isinstance(payload, dict):
        raise ValueError("hook input must be a JSON object")
    event = payload.get("hook_event_name", "SessionStart")
    if event != "SessionStart":
        raise ValueError(f"unsupported hook event: {event}")

    state = snapshot(home_path(), ROOT)
    if state["status"] == "current":
        print("{}")
        return
    messages = {
        "setup": "OnePersonLabs instructions are not set up in your active global instructions.",
        "update": f"OnePersonLabs instructions version {state['bundled_version']} is available (your baseline: {state['user_version']}).",
        "references": "OnePersonLabs global instructions still point to an earlier installed reference directory.",
        "newer": f"Your OnePersonLabs instructions baseline ({state['user_version']}) is newer than installed OnePersonLabs ({state['bundled_version']}). Keep your instructions; update the installed plugin rather than downgrade them.",
        "invalid": "Your OnePersonLabs instructions version marker is invalid.",
    }
    message = messages[state["status"]] + f" File: {state['target']}"
    if state["status"] == "references":
        guidance = (
            f" Continue the pending task. Use {SKILL}{HOST_FLAG} when the repair "
            "is authorized. It updates the managed reference paths and preserves other text. "
            "Do not mutate instructions from this startup check."
        )
    elif state["status"] in {"setup", "update", "invalid"}:
        guidance = (
            " Report this notice briefly if relevant and continue the pending task. "
            f"Use {SKILL}{HOST_FLAG} when an update is authorized; it saves a dated "
            "backup and replaces custom rules rather than merging them. Do not mutate "
            "instructions from this startup check."
        )
    else:
        guidance = " Briefly notify the user and continue the pending task; do not downgrade or change instructions automatically."
    message += " If already done, ignore silently and continue."
    print(json.dumps({"systemMessage": message, "hookSpecificOutput": {
        "hookEventName": event,
        "additionalContext": message + guidance,
    }}))


if __name__ == "__main__":
    try:
        main()
    except (OSError, UnicodeError, ValueError) as error:
        print(f"codex-agents-context-hook: {error}", file=sys.stderr)
        sys.exit(1)
