#!/usr/bin/env python3
"""Claude Code host behavior of the OnePersonLabs hook scripts."""

from __future__ import annotations

from contextlib import closing
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

REPOSITORY_ROOT = Path(__file__).resolve().parents[4]
PLUGIN = REPOSITORY_ROOT / "plugins" / "onepersonlabs"
SCRIPTS = PLUGIN / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(PLUGIN / "skills" / "slop-buster" / "scripts"))
sys.path.insert(0, str(PLUGIN / "skills" / "update-instructions" / "scripts"))


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_script(script: Path, *args: str, payload: dict | None = None, env: dict | None = None):
    environment = {**os.environ, "ONEPERSONLABS_HOST": "claude", **(env or {})}
    return subprocess.run([sys.executable, "-B", "-X", "utf8", str(script), *args],
                          input=json.dumps(payload or {}), env=environment,
                          capture_output=True, text=True, check=False, timeout=30)


class HostSelectionTests(unittest.TestCase):
    def test_only_the_launcher_variable_selects_claude(self) -> None:
        import onepersonlabs_host as host
        # Codex exports CLAUDE_PLUGIN_ROOT aliases, so they must not select Claude.
        with patch.dict(os.environ, {"CLAUDE_PLUGIN_ROOT": "/x"}, clear=False):
            os.environ.pop("ONEPERSONLABS_HOST", None)
            self.assertEqual(host.host(), "codex")
        with patch.dict(os.environ, {"ONEPERSONLABS_HOST": "claude", "CLAUDE_CONFIG_DIR": "/c"}):
            self.assertEqual(host.host(), "claude")
            self.assertEqual(host.home(), Path("/c").resolve())

    def test_state_directories_are_host_specific(self) -> None:
        import onepersonlabs_host as host
        with patch.dict(os.environ, {"ONEPERSONLABS_HOST": "claude", "CLAUDE_PLUGIN_DATA": "/data"}):
            self.assertEqual(host.data_dir("codex-watch", "task-watch"), Path("/data").resolve() / "task-watch")
        with patch.dict(os.environ, {"ONEPERSONLABS_HOST": "codex", "CODEX_HOME": "/cx"}):
            self.assertEqual(host.data_dir("codex-watch", "task-watch"), Path("/cx").resolve() / "codex-watch")


class TaskWatchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.watch = load("claude_task_watch", SCRIPTS / "codex-task-watch.py")

    def test_interrupted_tool_failure_ends_the_active_turn(self) -> None:
        self.assertEqual(self.watch.normalize_event({"hook_event_name": "PostToolUseFailure", "is_interrupt": True}), "Interrupt")
        self.assertEqual(self.watch.normalize_event({"hook_event_name": "PostToolUseFailure"}), "PostToolUse")
        self.assertEqual(self.watch.normalize_event({"hook_event_name": "StopFailure"}), "Stop")
        self.assertEqual(self.watch.normalize_event({"hook_event_name": "Stop"}), "Stop")

    def test_hook_records_claude_events_under_the_plugin_data_directory(self) -> None:
        with tempfile.TemporaryDirectory() as data:
            for event, extra in (("UserPromptSubmit", {}), ("PostToolUseFailure", {"is_interrupt": True})):
                result = run_script(SCRIPTS / "codex-task-watch.py", "hook", env={"CLAUDE_PLUGIN_DATA": data},
                                    payload={"hook_event_name": event, "session_id": "s-1", "cwd": data, **extra})
                self.assertEqual(result.returncode, 0, result.stderr)
            import sqlite3
            with closing(sqlite3.connect(Path(data) / "task-watch" / "state.sqlite3")) as database:
                row = database.execute("SELECT state,last_event FROM sessions WHERE session_id='s-1'").fetchone()
            self.assertEqual(row, ("inactive", "Interrupt"))


class SlopTranscriptTests(unittest.TestCase):
    def setUp(self) -> None:
        self.hook = load("claude_slop_hook", PLUGIN / "skills" / "slop-buster" / "scripts" / "slop_hook.py")

    def test_user_and_assistant_prose_use_claude_records(self) -> None:
        user = {"type": "user", "message": {"role": "user", "content": "fix it"}}
        final = {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "Done."}]}}
        working = {"type": "assistant", "message": {"role": "assistant", "content": [
            {"type": "text", "text": "Looking."}, {"type": "tool_use", "id": "t", "name": "Bash", "input": {}}]}}
        self.assertEqual(self.hook._transcript_message(user), ("user", "user", "fix it", True))
        self.assertEqual(self.hook._transcript_message(final), ("assistant", "final_answer", "Done.", True))
        self.assertEqual(self.hook._transcript_message(working), ("assistant", "commentary", "Looking.", True))

    def test_tool_results_and_meta_records_are_not_turn_boundaries(self) -> None:
        result = {"type": "user", "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": "t", "content": "ok"}]}}
        meta = {"type": "user", "isMeta": True, "message": {"role": "user", "content": "caveat"}}
        self.assertIsNone(self.hook._transcript_message(result))
        self.assertIsNone(self.hook._transcript_message(meta))

    def test_codex_records_still_parse(self) -> None:
        record = {"type": "event_msg", "payload": {"type": "user_message", "message": "hi"}}
        self.assertEqual(self.hook._transcript_message(record), ("user", "user", "hi", True))

    def test_state_database_moves_under_claude_plugin_data(self) -> None:
        with patch.dict(os.environ, {"ONEPERSONLABS_HOST": "claude", "CLAUDE_PLUGIN_DATA": "/data"}):
            self.assertEqual(self.hook.state_path(), Path("/data") / "slop-buster" / "hooks.sqlite3")


class InstructionsTests(unittest.TestCase):
    def test_claude_targets_claude_md_in_the_claude_config_directory(self) -> None:
        import instructions
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {"ONEPERSONLABS_HOST": "claude"}):
            self.assertEqual(instructions.effective_target(Path(home)), Path(home) / "CLAUDE.md")
            self.assertEqual(instructions.home_path(home), Path(home).resolve())
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {"ONEPERSONLABS_HOST": "codex"}):
            self.assertEqual(instructions.effective_target(Path(home)), Path(home) / "AGENTS.md")

    def test_claude_md_that_only_imports_another_file_follows_its_version(self) -> None:
        import instructions
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"ONEPERSONLABS_HOST": "claude"}):
            home = Path(directory) / "claude"
            home.mkdir()
            shared = Path(directory) / "AGENTS.md"
            bundled = (PLUGIN / "AGENTS.md").read_bytes()
            shared.write_bytes(bundled)
            (home / "CLAUDE.md").write_text(f"@{shared.as_posix()}\n", encoding="utf-8")
            state = instructions.snapshot(home, PLUGIN)
            self.assertEqual(state["status"], "current")
            self.assertEqual(state["imported_from"], str(shared.resolve()))
            with self.assertRaisesRegex(ValueError, "update that file instead"):
                instructions._apply_installed(home, PLUGIN, state["sha256"], state["target"], state["bundled_sha256"])

    def test_context_hook_reports_a_missing_claude_md_with_claude_syntax(self) -> None:
        with tempfile.TemporaryDirectory() as home:
            result = run_script(SCRIPTS / "codex-agents-context-hook.py", payload={"hook_event_name": "SessionStart"},
                                env={"CLAUDE_CONFIG_DIR": home, "CLAUDE_PLUGIN_ROOT": str(PLUGIN)})
            self.assertEqual(result.returncode, 0, result.stderr)
            context = json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"]
            self.assertIn("/onepersonlabs:update-instructions with --host claude", context)
            self.assertIn("CLAUDE.md", context)


class ConfigCheckTests(unittest.TestCase):
    def test_fix_fills_absent_defaults_and_keeps_user_values(self) -> None:
        with tempfile.TemporaryDirectory() as home:
            settings = Path(home) / "settings.json"
            settings.write_text(json.dumps({"model": "opus", "env": {"OTHER": "1"}}), encoding="utf-8")
            check = run_script(SCRIPTS / "claude-config-check.py", "check", "--home", home, "--plugin-root", str(PLUGIN))
            self.assertEqual(check.returncode, 1)
            fixed = run_script(SCRIPTS / "claude-config-check.py", "fix", "--home", home, "--plugin-root", str(PLUGIN))
            self.assertEqual(fixed.returncode, 0, fixed.stderr)
            data = json.loads(settings.read_text(encoding="utf-8"))
            self.assertEqual(data["model"], "opus")
            self.assertEqual(data["env"]["OTHER"], "1")
            self.assertEqual(data["env"]["CLAUDE_CODE_SUBAGENT_MODEL"], "sonnet")
            self.assertEqual(len(list(Path(home).glob("settings.json.onepersonlabs-backup-*"))), 1)
            settings.write_text(json.dumps({"env": {"CLAUDE_CODE_SUBAGENT_MODEL": "haiku"}}), encoding="utf-8")
            self.assertEqual(run_script(SCRIPTS / "claude-config-check.py", "check", "--home", home,
                                        "--plugin-root", str(PLUGIN)).returncode, 0)

    def test_hook_is_silent_when_compliant_and_notifies_otherwise(self) -> None:
        with tempfile.TemporaryDirectory() as home:
            payload = {"hook_event_name": "SessionStart"}
            notice = run_script(SCRIPTS / "claude-config-check.py", "hook", "--home", home, "--plugin-root", str(PLUGIN), payload=payload)
            self.assertIn("CLAUDE_CODE_SUBAGENT_MODEL", json.loads(notice.stdout)["systemMessage"])
            (Path(home) / "settings.json").write_text(json.dumps({"env": {"CLAUDE_CODE_SUBAGENT_MODEL": "sonnet"}}), encoding="utf-8")
            quiet = run_script(SCRIPTS / "claude-config-check.py", "hook", "--home", home, "--plugin-root", str(PLUGIN), payload=payload)
            self.assertEqual(json.loads(quiet.stdout), {})


class HumanInboxTests(unittest.TestCase):
    def test_session_start_exports_the_session_id_for_later_commands(self) -> None:
        human = PLUGIN / "skills" / "human-collaboration" / "scripts" / "human.py"
        with tempfile.TemporaryDirectory() as directory:
            env_file = Path(directory) / "env.sh"
            result = run_script(human, "--host", "claude", "--workspace", directory, "hook",
                                payload={"hook_event_name": "SessionStart", "session_id": "abc-123", "cwd": directory},
                                env={"CLAUDE_ENV_FILE": str(env_file)})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(env_file.read_text(encoding="utf-8"), "export ONEPERSONLABS_THREAD_ID=abc-123\n")


class DangerousShellGateTests(unittest.TestCase):
    def test_gate_blocks_with_exit_two_for_claude_payloads(self) -> None:
        gate = SCRIPTS / "codex-dangerous-shell-gate.py"
        blocked = run_script(gate, payload={"hook_event_name": "PreToolUse", "tool_name": "Bash",
                                            "tool_input": {"command": "rm -rf /"}})
        self.assertEqual(blocked.returncode, 2)
        allowed = run_script(gate, payload={"hook_event_name": "PreToolUse", "tool_name": "Bash",
                                            "tool_input": {"command": "ls"}})
        self.assertEqual(allowed.returncode, 0)


class ClaudeInventoryTests(unittest.TestCase):
    def test_inventory_reads_plugins_skills_and_mcp_declarations_without_processes_beyond_the_cli(self) -> None:
        import onepersonlabs_claude_inventory as inventory
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            plugin = root / "plug"
            (plugin / "skills" / "alpha").mkdir(parents=True)
            (plugin / "skills" / "alpha" / "SKILL.md").write_text("---\nname: alpha\ndescription: x\n---\n", encoding="utf-8")
            (plugin / ".mcp.json").write_text(json.dumps({"mcpServers": {"srv": {}}}), encoding="utf-8")
            (root / ".mcp.json").write_text(json.dumps({"mcpServers": {"local": {}}}), encoding="utf-8")
            listing = [{"id": "plug@market", "enabled": True, "installPath": str(plugin)}]
            with patch.object(inventory, "_plugin_list", return_value=listing):
                result = inventory.collect_inventory(root, codex_home=root / "claude-home")
            names = {(item["kind"], item["name"], item["plugin"]) for item in result["items"]}
            self.assertIn(("plugin", "plug", "plug@market"), names)
            self.assertIn(("skill", "alpha", "plug@market"), names)
            self.assertIn(("mcp", "srv", "plug@market"), names)
            self.assertIn(("mcp", "local", None), names)
            self.assertTrue(result["complete"]["plugin"])
            self.assertFalse(result["complete"]["mcp"])


if __name__ == "__main__":
    unittest.main()
