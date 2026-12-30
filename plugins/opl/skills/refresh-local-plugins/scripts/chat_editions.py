"""Inspect local chat editions. Only the installer can change host preferences."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", choices=("codex", "claude", "antigravity"))
    parser.add_argument("mode", choices=("check",))
    parser.add_argument("--home", type=Path)
    parser.add_argument("--plugin", action="append", default=[])
    args = parser.parse_args()
    home = args.home or default_home(args.host)
    print(json.dumps(inspect(args.host, home, args.plugin)))
