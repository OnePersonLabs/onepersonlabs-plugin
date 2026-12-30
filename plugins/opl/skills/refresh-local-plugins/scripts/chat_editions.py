"""Inspect local chat editions. Only the installer can change host preferences."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tomllib


EDITIONS = json.loads(Path(__file__).with_name("chat-editions.json").read_text(encoding="utf-8"))


def default_home(host):
    if host == "antigravity":
        return Path(os.environ.get("ANTIGRAVITY_CONFIG_DIR") or Path.home() / ".gemini" / "config")
    variable = "CODEX_HOME" if host == "codex" else "CLAUDE_CONFIG_DIR"
    return Path(os.environ.get(variable) or Path.home() / ("." + host))


def settings(path):
    if not path.is_file():
        return {}
    text = path.read_text(encoding="utf-8-sig")
    return tomllib.loads(text) if path.suffix == ".toml" else json.loads(text)


def skills(root):
    if not root.is_dir():
        return []
    return [entry for version in root.iterdir() if version.is_dir()
            for entry in (version / "skills").glob("*/SKILL.md")
            if re.fullmatch("[a-z0-9-]+", entry.parent.name)]


def inspect(host, home, selected=()):
    """Read only the paired user installations and their exact namespaces."""
    files = {"codex": "config.toml", "claude": "settings.json", "antigravity": "config.json"}
    config = settings(home / files[host])
    enabled = config.get("enabledPlugins" if host == "claude" else "plugins", {})
    cache = home / "plugins" / "cache"
    missing = set()
    synced_claude = None
    for name, spec in EDITIONS.items():
        market = spec["marketplace"]
        native = f"{name}@{market}"
        if selected and native not in selected and "opl@onepersonlabs" not in selected:
            continue
        chat = name + "-chat"
        if host == "antigravity":
            if all((home / "plugins" / key / "plugin.json").is_file()
                   and enabled.get(key, {}).get("enabled", True) for key in (name, chat)):
                missing.add(chat)
        elif host == "claude":
            key = chat + "@synced"
            if enabled.get(native) is not True or enabled.get(key) is False:
                continue
            if not selected and key not in enabled:
                if synced_claude is None:
                    synced_claude = {item.get("name")
                                     for file in (home / "plugins/synced").glob("*/manifest.json")
                                     for item in settings(file).get("plugins", [])}
                if chat not in synced_claude:
                    continue
            missing.add(key)
        elif enabled.get(native, {}).get("enabled") is True:
            native_root = cache / market / name
            if not native_root.is_dir() or not any(native_root.glob("*/.codex-plugin/plugin.json")):
                continue
            # The remote catalog can still activate skills despite a local plugin-level toggle.
            synced = skills(cache / "created-by-me-remote" / chat)
            if not synced and not selected:
                continue
            names = {path.parent.name for path in synced}
            if selected:
                # A refresh can precede the upload of the next chat version.
                for path in skills(native_root):
                    if re.search(r"(?m)^hidden: true$", path.read_text(encoding="utf-8").split("\n---", 1)[0]):
                        continue
                    key = path.parent.name
                    names.add(f"{name}-{key}" if key in spec["rename"] else key)
            missing.update(f"{chat}:{key}" for key in names)
    if host == "codex":
        for item in config.get("skills", {}).get("config", []):
            if item.get("enabled") is False:
                missing.discard(item.get("name"))
    return sorted(missing)


def already_reported(home, session, missing):
    """Bound the prompt notice cache. Startup and subagent hooks never write it."""
    if not session:
        return False
    token = hashlib.sha256(str(session).encode()).hexdigest()
    file = home / "onepersonlabs" / "chat-notices" / (token[:2] + ".txt")
    digest = hashlib.sha256(json.dumps([token, missing]).encode()).hexdigest()
    try:
        if file.is_file() and file.read_text(encoding="ascii") == digest:
            return True
        file.parent.mkdir(parents=True, exist_ok=True)
        if not file.is_symlink():
            file.write_text(digest, encoding="ascii")
    except (OSError, UnicodeError):
        pass
    return False


def hook(host, home, payload):
    event = payload.get("hook_event_name") or payload.get("hookEventName")
    if event not in ("SessionStart", "SubagentStart", "UserPromptSubmit", "PreInvocation"):
        return {}
    if event == "SubagentStart":
        message = ("Use enabled native OPL, Conceptor and Conductor plugins. Ignore each native "
                   "plugin's -chat edition, including when a native capability is unavailable.")
        return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": message}}
    missing = inspect(host, home)
    if not missing:
        return {}
    session = payload.get("session_id") or payload.get("conversationId")
    if event in ("UserPromptSubmit", "PreInvocation") and already_reported(home, session, missing):
        return {}
    editions = sorted({item.split(":")[0].split("@")[0] for item in missing})
    message = ("Local chat exclusions missing for " + ", ".join(editions)
               + ". Use the corresponding native plugins, including for delegation and recovery. "
               "Ignore those chat editions. Continue the task without changing settings.")
    if host == "antigravity":
        return {"injectSteps": [{"systemMessage": {"systemMessage": message}}]}
    return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": message}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", choices=("codex", "claude", "antigravity"))
    parser.add_argument("mode", choices=("hook", "check"))
    parser.add_argument("--home", type=Path)
    parser.add_argument("--plugin", action="append", default=[])
    args = parser.parse_args()
    home = args.home or default_home(args.host)
    if args.mode == "check":
        print(json.dumps(inspect(args.host, home, args.plugin)))
    else:
        try:
            print(json.dumps(hook(args.host, home, json.load(sys.stdin))))
        except (OSError, ValueError, TypeError, AttributeError) as error:
            print(f"Cannot inspect local chat editions ({type(error).__name__})", file=sys.stderr)
            print("{}")
