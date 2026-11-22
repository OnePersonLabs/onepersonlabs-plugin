#!/usr/bin/env python3
"""Check and fill OnePersonLabs-managed Claude Code settings.

Claude Code is the counterpart of codex-config-check.py. Claude discovers plugin
agents, skills and hooks from the installed plugin, so the only managed policy
is the set of defaults in config.defaults.claude.json. A default is filled only
when the user has not set that key; existing values are never overwritten.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import sys
import tempfile
from typing import Any

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import onepersonlabs_host as agent_host  # noqa: E402


class ConfigCheckError(ValueError):
    """A settings issue that must not result in a partial repair."""


def default_home() -> Path:
    configured = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(configured).expanduser() if configured else Path.home() / ".claude"


def default_plugin_root() -> Path:
    return agent_host.plugin_root(Path(__file__).resolve().parent.parent) if agent_host.is_claude() else Path(
        os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parent.parent)


def load_defaults(plugin_root: Path) -> dict[str, dict[str, str]]:
    path = plugin_root / "config.defaults.claude.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ConfigCheckError(f"Cannot read OnePersonLabs Claude defaults: {error}") from error
    env = data.get("env", {}) if isinstance(data, dict) else None
    if not isinstance(env, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in env.items()):
        raise ConfigCheckError(f"{path}: env must map names to strings")
    return {"env": env}


def read_settings(home: Path) -> tuple[bytes | None, dict[str, Any]]:
    path = home / "settings.json"
    try:
        if not path.exists():
            return None, {}
        if not path.is_file() or path.is_symlink():
            raise ConfigCheckError(f"settings.json must be a regular file: {path}")
        raw = path.read_bytes()
        parsed = json.loads(raw.decode("utf-8-sig") or "{}")
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ConfigCheckError(f"Cannot read settings.json: {error}") from error
    if not isinstance(parsed, dict):
        raise ConfigCheckError("settings.json must contain a JSON object")
    return raw, parsed


def evaluate(settings: dict[str, Any], defaults: dict[str, dict[str, str]]) -> dict[str, Any]:
    env = settings.get("env", {})
    if env is not None and not isinstance(env, dict):
        raise ConfigCheckError("settings.json env must be an object")
    findings = [{"code": "setting_missing", "path": f"env.{key}", "expected": value, "actual": None}
                for key, value in sorted(defaults["env"].items()) if not isinstance((env or {}).get(key), str)]
    return {"compliant": not findings, "findings": findings}


def command_check(home: Path, plugin_root: Path) -> tuple[dict[str, Any], int]:
    _raw, settings = read_settings(home)
    report = evaluate(settings, load_defaults(plugin_root))
    return report, 0 if report["compliant"] else 1


def command_fix(home: Path, plugin_root: Path) -> tuple[dict[str, Any], int]:
    raw, settings = read_settings(home)
    defaults = load_defaults(plugin_root)
    report = evaluate(settings, defaults)
    if report["compliant"]:
        return report, 0
    env = settings.setdefault("env", {}) if isinstance(settings.get("env"), dict) or "env" not in settings else {}
    for finding in report["findings"]:
        env[finding["path"].split(".", 1)[1]] = finding["expected"]
    settings["env"] = env
    home.mkdir(parents=True, exist_ok=True)
    target = home / "settings.json"
    if raw is not None:
        backup = home / f"settings.json.onepersonlabs-backup-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        backup.write_bytes(raw)
    descriptor, temporary = tempfile.mkstemp(prefix=".settings-", suffix=".json", dir=home)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(settings, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    _raw, final = read_settings(home)
    if not evaluate(final, defaults)["compliant"]:
        raise ConfigCheckError("settings.json readback differs after applying the repair")
    return {**report, "applied": {"target": str(target), "backup": raw is not None}}, 0


def command_hook(home: Path, plugin_root: Path) -> tuple[dict[str, Any], int]:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError as error:
        raise ConfigCheckError(f"invalid hook input: {error}") from error
    if not isinstance(payload, dict):
        raise ConfigCheckError("hook input must be a JSON object")
    event = payload.get("hook_event_name", "SessionStart")
    if event != "SessionStart":
        raise ConfigCheckError(f"unsupported hook event: {event}")
    try:
        report, _status = command_check(home, plugin_root)
    except ConfigCheckError as error:
        message = f"OnePersonLabs configuration check could not inspect settings.json: {error}"
        context = message + " Continue the user's task. Report this diagnostic when relevant; repairs require an explicit configuration operation."
        return {"systemMessage": message, "hookSpecificOutput": {
            "hookEventName": event, "additionalContext": context}}, 0
    if report["compliant"]:
        return {}, 0
    summary = "OnePersonLabs configuration notice: " + "; ".join(
        f"{item['path']}: {item['actual']!r} -> {item['expected']!r}" for item in report["findings"])
    context = summary + ". Continue the user's task. Run claude-config-check.py fix when configuration changes are authorized."
    return {"systemMessage": summary,
            "hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}, 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    # reconcile exists so shared refresh flows can call every host the same way;
    # Claude has no plugin registration to reconcile.
    parser.add_argument("command", choices=("check", "fix", "reconcile", "hook"))
    parser.add_argument("--home", type=Path, default=default_home())
    parser.add_argument("--plugin-root", type=Path, default=default_plugin_root())
    args = parser.parse_args(argv)
    home = args.home.expanduser().resolve()
    plugin_root = args.plugin_root.expanduser().resolve()
    if args.command == "check":
        report, status = command_check(home, plugin_root)
    elif args.command == "fix":
        report, status = command_fix(home, plugin_root)
    elif args.command == "reconcile":
        report, status = {"compliant": True, "findings": [], "reconciled": False}, 0
    else:
        report, status = command_hook(home, plugin_root)
    print(json.dumps(report, ensure_ascii=True, sort_keys=True))
    return status


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ConfigCheckError, OSError, ValueError) as error:
        print(f"claude-config-check: {error}", file=sys.stderr)
        raise SystemExit(2)
