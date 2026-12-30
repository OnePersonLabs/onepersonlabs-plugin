"""Exercise chat exclusions without provider credentials or a user's home."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "plugins/opl/skills/refresh-local-plugins/scripts"))
from chat_editions import inspect


class ChatEditions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)

    def put(self, relative, text="{}"):
        path = self.home / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_sync_after_startup_and_refresh(self):
        config = self.put("config.toml", '[plugins."conceptor@conceptor"]\nenabled=true\n')
        native = "plugins/cache/conceptor/conceptor/1/"
        self.put(native + ".codex-plugin/plugin.json")
        self.put(native + "skills/apply-change/SKILL.md")
        self.put(native + "skills/private/SKILL.md", "---\nhidden: true\n---\n")
        projected = ["conceptor-chat:conceptor-apply-change"]
        self.assertEqual(inspect("codex", self.home, ["conceptor@conceptor"]), projected)
        self.assertEqual(inspect("codex", self.home, ["conductor@conductor"]), [])
        self.assertEqual(inspect("codex", self.home), [])
        original = config.read_bytes()
        self.put("plugins/cache/created-by-me-remote/unrelated-chat/1/skills/x/SKILL.md")
        self.assertEqual(inspect("codex", self.home), [])
        self.put("plugins/cache/created-by-me-remote/conceptor-chat/1/skills/new/SKILL.md")
        self.assertEqual(inspect("codex", self.home, ["opl@onepersonlabs"]), projected + ["conceptor-chat:new"])
        self.assertEqual(inspect("codex", self.home), ["conceptor-chat:new"])
        self.assertEqual(original, config.read_bytes())
        config.write_bytes(original + b'[[skills.config]]\nname="conceptor-chat:new"\nenabled=false\n')
        self.assertEqual(inspect("codex", self.home), [])
        config.write_bytes(original.replace(b"true", b"false"))
        self.assertEqual(inspect("codex", self.home, ["opl@onepersonlabs"]), [])

    def test_claude_targets_synced_edition_only(self):
        plugins = {"opl@onepersonlabs": True, "conductor@conductor": False, "extra@elsewhere": True}
        self.put("settings.json", json.dumps({"enabledPlugins": plugins}))
        self.assertEqual(inspect("claude", self.home), [])
        self.assertEqual(inspect("claude", self.home, ["opl@onepersonlabs"]), ["opl-chat@synced"])
        self.put("plugins/synced/account/manifest.json", '{"plugins":[{"name":"opl-chat"}]}')
        self.assertEqual(inspect("claude", self.home), ["opl-chat@synced"])
        plugins["opl-chat@synced"] = False
        self.put("settings.json", json.dumps({"enabledPlugins": plugins}))
        self.assertEqual(inspect("claude", self.home), [])

    def test_antigravity_is_advisory(self):
        self.put("plugins/conductor/plugin.json")
        self.put("plugins/conductor-chat/plugin.json")
        self.assertEqual(inspect("antigravity", self.home), ["conductor-chat"])
        self.assertFalse((self.home / "config.json").exists())
        self.put("config.json", '{"plugins":{"conductor-chat":{"enabled":false}}}')
        self.assertEqual(inspect("antigravity", self.home), [])


if __name__ == "__main__":
    unittest.main()
