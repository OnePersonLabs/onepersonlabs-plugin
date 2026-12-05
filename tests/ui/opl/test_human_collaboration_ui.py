"""Real-browser collaboration journeys. Requires Playwright and a local Chromium.

No browser/plugin dependency is installed implicitly and no AI calls are made.
Set ONEPERSONLABS_CHROMIUM_BIN when Chromium is not discoverable on PATH.
"""
import json
import os
import re
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import unittest
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "plugins/opl/skills/human-collaboration/scripts"))
from inbox import Inbox
from server import HumanServer
from service import connection_links

try:
    from playwright.sync_api import sync_playwright, expect, Error as PlaywrightError
except ImportError:
    raise SystemExit("UI gate blocked: install the development-only Python Playwright package in the test environment.")


class BrowserFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        binary = os.environ.get("ONEPERSONLABS_CHROMIUM_BIN") or shutil.which("chromium") or shutil.which("google-chrome")
        options = {"headless": True, "args": ["--no-sandbox"]}
        try:
            if binary:
                cls.browser = cls.playwright.chromium.launch(executable_path=binary, **options)
                return
            if os.name == "nt":
                for channel in ("chrome", "msedge"):
                    try:
                        cls.browser = cls.playwright.chromium.launch(channel=channel, **options)
                        return
                    except PlaywrightError as error:
                        if f"Chromium distribution '{channel}' is not found" not in str(error):
                            raise
            if Path(cls.playwright.chromium.executable_path).is_file():
                cls.browser = cls.playwright.chromium.launch(**options)
                return
            raise RuntimeError("UI gate blocked: install Chrome/Edge on Windows, run python -m playwright install chromium, or set ONEPERSONLABS_CHROMIUM_BIN to an installed Chromium executable")
        except (PlaywrightError, RuntimeError):
            cls.playwright.stop()
            raise

    @classmethod
    def tearDownClass(cls):
        cls.browser.close(); cls.playwright.stop()

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.workspace = Path(self.temporary.name)
        self.inbox = Inbox(self.workspace)
        self.inbox.init("root-test", title="Replay investigation")
        self.server = HumanServer(self.inbox, "127.0.0.1", 0)
        self.worker = threading.Thread(target=self.server.serve_forever, daemon=True); self.worker.start()
        self.addCleanup(self.close_server)
        self.context = self.browser.new_context(viewport={"width": 390, "height": 844}, color_scheme="dark")
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on("console", lambda message: self.errors.append(message.text) if message.type == "error" else None)
        self.url = connection_links("127.0.0.1", self.server.server_port, self.server.token, self.server.guid)["url"]
        self.requests = []
        self.page.on("request", lambda request: self.requests.append(request.url))

    def close_server(self):
        self.server.shutdown(); self.server.server_close(); self.worker.join()

    def assert_no_overflow(self):
        self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))

    def capture(self, name):
        directory = os.environ.get("ONEPERSONLABS_UI_EVIDENCE")
        if directory:
            path = Path(directory); path.mkdir(parents=True, exist_ok=True)
            self.page.screenshot(path=str(path / name), full_page=True)


class HumanUiTests(BrowserFixture):
    def setUp(self):
        super().setUp()
        (self.workspace / "policy.py").write_text("retained_events = session.events\n", encoding="utf-8")
        (self.workspace / "flow.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="620" height="110"><rect width="620" height="110" fill="#18252a"/><text x="24" y="60" fill="white" font-size="20">Session evidence → Task-specific view → Prediction</text></svg>', encoding="utf-8")
        self.item = self.inbox.publish({"title": "Keep evidence; bound inference", "summary": "Review the boundary between session storage and model context.", "why_now": "Prediction callers do not yet depend on the storage contract.", "priority": 10, "decision": True, "sources": ["flow.svg", "policy.py"], "brief": "## The decision\n\nRetain session evidence. Bound the **task-specific view**, not the underlying history.\n\n![Evidence flow](source:0)\n\n## Concrete case\n\nAfter reconnect, replaying missed notes can be worse than continuing coherently.\n\n## Challenge\n\nWhich responsibility belongs to storage, and which belongs to the scheduler?\n\n<script>window.unsafe = true</script>"}, "root-test")
        self.page.goto(urlunsplit(urlsplit(self.url)._replace(path="/reviews")))
        expect(self.page.get_by_role("button", name=self.item["title"], exact=True)).to_be_visible()

    def open_item(self):
        self.page.get_by_role("button", name=self.item["title"], exact=True).click()
        expect(self.page.locator("#reply")).to_be_visible()

    def test_rejected_contribution_can_be_corrected_after_reload(self):
        self.page.get_by_role("button", name="Start a contribution", exact=True).click()
        self.page.locator("#new-title").fill("x" * 2001)
        self.page.locator("#new-body").fill("Retain this feedback while I correct its subject.")
        self.page.get_by_role("button", name="Send contribution", exact=True).click()
        expect(self.page.locator("#notice")).to_contain_text("Please correct")
        expect(self.page.locator("#new-title")).to_be_enabled()
        self.assertEqual(self.inbox.snapshot()["pending"], [])
        self.page.reload()
        self.page.get_by_role("button", name="Start a contribution", exact=True).click()
        expect(self.page.locator("#new-title")).to_be_enabled()
        self.page.locator("#new-title").fill("Corrected subject")
        self.page.locator("#new-body").fill("x" * 270000)
        self.page.get_by_role("button", name="Send contribution", exact=True).click()
        expect(self.page.locator("#notice")).to_contain_text("Please correct")
        expect(self.page.locator("#new-body")).to_be_enabled()
        self.assertEqual(self.inbox.snapshot()["pending"], [])
        self.page.locator("#new-body").fill("Retain this feedback while I correct its subject.")
        self.page.get_by_role("button", name="Send contribution", exact=True).click()
        expect(self.page.locator(".message.human")).to_contain_text("Retain this feedback")
        self.assertEqual(len(self.inbox.snapshot()["pending"]), 1)

    def test_page_feedback_survives_reload_lost_response_and_reaches_outcome(self):
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        class Product(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers()
                self.wfile.write(b'<html><body><h1>Checkout</h1><button id="buy" onclick="window.purchased=true">Buy now</button></body></html>')
            def log_message(self, *args):
                pass
        product = ThreadingHTTPServer(("127.0.0.1", 0), Product)
        thread = threading.Thread(target=product.serve_forever, daemon=True); thread.start()
        self.addCleanup(lambda: (product.shutdown(), product.server_close(), thread.join()))
        target = f"http://127.0.0.1:{product.server_port}/checkout?private=omit-me"
        session = self.inbox.snapshot()["sessions"][0]["id"]
        options = self.page.evaluate("input => onepersonlabsPageReview.prepare(input)",
            {"url": target, "session": session, "sourceState": "fixture-v1", "variant": "A"})
        with self.page.expect_popup() as popup:
            self.page.get_by_role("button", name="Review a page", exact=True).click()
        review = popup.value; review.wait_for_load_state()
        script = ROOT / "plugins/opl/skills/human-collaboration/web/annotate.js"
        review.add_script_tag(path=str(script)); review.evaluate("options => onepersonlabsAnnotate(options)", options)
        review.get_by_role("button", name="Pin an element").click()
        review.locator("#buy").click()
        self.assertFalse(review.evaluate("Boolean(window.purchased)"))
        review.get_by_role("textbox", name="Feedback note").fill("Show the total before purchase.")
        review.reload(); review.add_script_tag(path=str(script)); review.evaluate("options => onepersonlabsAnnotate(options)", options)
        expect(review.get_by_role("textbox", name="Feedback note")).to_have_value("Show the total before purchase.")
        review.get_by_role("button", name="Save note", exact=True).click()
        # An unrelated window with the correct channel still cannot propose a draft.
        with self.page.expect_popup() as untrusted:
            self.page.evaluate("url => window.open(url, 'untrusted')", target)
        intruder = untrusted.value; intruder.wait_for_load_state()
        intruder.evaluate("o => window.opener?.postMessage({type:'onepersonlabs:page-notes',channel:o.channel,batch:{id:'fake',body:'fake'}},o.inboxOrigin)", options)
        self.assertEqual(self.inbox.snapshot()["pending"], [])
        review.get_by_role("button", name="Review in inbox").click()
        expect(self.page.locator("#new-body")).to_have_value(re.compile("Show the total before purchase"))
        body = self.page.locator("#new-body").input_value()
        self.assertIn('"selector": "#buy"', body); self.assertIn('"sourceState": "fixture-v1"', body)
        self.assertNotIn("omit-me", body)
        self.assertEqual(self.inbox.snapshot()["pending"], [])
        def commit_then_disconnect(route):
            route.fetch(); route.abort()
        self.page.route("**/api/contribute?*", commit_then_disconnect, times=1)
        self.page.get_by_role("button", name="Send contribution", exact=True).click()
        expect(self.page.locator("#notice")).to_contain_text("retained for retry")
        self.page.reload()
        # Reopening navigates the existing popup. Wait for the new document.
        with review.expect_event(
            "framenavigated", predicate=lambda frame: frame == review.main_frame and frame.url == target
        ):
            self.page.get_by_role("button", name="Review a page", exact=True).click()
        review.wait_for_load_state()
        review.add_script_tag(path=str(script))
        review.evaluate("options => onepersonlabsAnnotate(options)", options)
        review.get_by_role("button", name="Review in inbox").click()
        expect(self.page.locator("#new-body")).to_have_value(body)
        self.page.get_by_role("button", name="Send contribution", exact=True).click()
        expect(review.locator("#status")).to_contain_text("Submitted")
        pending = self.inbox.snapshot()["pending"]
        self.assertEqual(len(pending), 1)
        self.inbox.claim(pending[0]["id"], "root-test")
        self.inbox.outcome(pending[0]["id"], {"text": "Total now precedes purchase.", "disposition": "adopted",
            "source_review": "Compared fixture-v1 and the current checkout; the selected button still matches."}, "root-test")
        expect(self.page.locator(".conversation")).to_contain_text("Total now precedes purchase.", timeout=8000)
        self.assert_no_overflow()

    def test_mobile_draft_refresh_submit_and_root_outcome(self):
        self.open_item()
        expect(self.page.get_by_role("img", name="Evidence flow")).to_be_visible()
        self.assertFalse(self.page.evaluate("Boolean(window.unsafe)"))
        self.page.locator("#reply").fill("#6 is conflating evidence retention and inference budget.")
        self.page.get_by_role("button", name="Save draft", exact=True).click()
        expect(self.page.locator("#draft-status")).to_contain_text("workspace")
        self.assertEqual(self.inbox.snapshot()["pending"], [])
        self.page.reload()
        expect(self.page.locator("#reply")).to_have_value("#6 is conflating evidence retention and inference budget.")
        from urllib.parse import parse_qs
        self.assertEqual(parse_qs(urlsplit(self.page.url).query)["guid"], [self.server.guid])
        for url in self.requests:
            parsed = urlsplit(url)
            if parsed.scheme == "http":
                self.assertEqual(parse_qs(parsed.query).get("guid"), [self.server.guid])
        self.page.get_by_role("button", name="Send", exact=True).click()
        expect(self.page.locator(".message.human")).to_contain_text("conflating")
        receipt = self.inbox.snapshot()["pending"][0]
        self.inbox.claim(receipt["id"], "root-test")
        self.inbox.outcome(receipt["id"], {"text": "Split the storage and inference-view contracts.", "disposition": "adopted", "source_review": "The fixture remained unchanged.", "references": ["policy.py"]}, "root-test")
        expect(self.page.locator(".conversation")).to_contain_text("Split the storage", timeout=8000)
        expect(self.page.locator(".detail-meta")).to_contain_text("resolved")
        self.assert_no_overflow(); self.assertEqual(self.errors, [])
        self.capture("mobile-outcome.png")

    def test_failed_response_retries_one_durable_submission(self):
        self.open_item()
        self.page.locator("#reply").fill("Keep the source evidence.")
        self.page.get_by_role("combobox", name="Reply type").select_option("question")
        def commit_then_disconnect(route):
            route.fetch(); route.abort()
        self.page.route("**/api/submit?*", commit_then_disconnect, times=1)
        self.page.get_by_role("button", name="Send", exact=True).click()
        expect(self.page.locator("#notice")).to_contain_text("retained for retry")
        self.page.reload()
        expect(self.page.locator("#reply")).to_have_value("Keep the source evidence.")
        expect(self.page.get_by_role("combobox", name="Reply type")).to_have_value("question")
        self.page.get_by_role("button", name="Send", exact=True).click()
        expect(self.page.locator("#reply")).to_have_value("")
        self.assertEqual(len(self.inbox.get(self.item["id"])["submissions"]), 1)
        self.assertEqual(self.inbox.get(self.item["id"])["submissions"][0]["kind"], "question")

    def test_legacy_browser_draft_and_retry_id_migrate(self):
        old_key = f"opl-human:{self.item['workspace_id']}:{self.item['id']}:v1"
        new_key = old_key.replace("opl-human:", "onepersonlabs-human:", 1)
        old_contribution_key = f"opl-human:{self.item['workspace_id']}:new"
        new_contribution_key = old_contribution_key.replace("opl-human:", "onepersonlabs-human:", 1)
        pending_send = {"request_id": "legacy-retry-request", "body": "Keep this retry id.", "answers": {}, "kind": "question"}
        legacy_draft = {"body": pending_send["body"], "answers": {}, "pendingSend": pending_send}
        legacy_contribution = {"title": "Retain this contribution", "body": "An unfinished contribution.", "request_id": "legacy-contribution"}
        self.page.evaluate("entries => entries.forEach(([key, value]) => localStorage.setItem(key, JSON.stringify(value)))",
                           [[old_key, legacy_draft], [old_contribution_key, legacy_contribution]])
        self.page.reload()
        expect(self.page.get_by_role("button", name=self.item["title"], exact=True)).to_be_visible()
        self.page.get_by_role("button", name=self.item["title"], exact=True).click()
        expect(self.page.locator("#reply")).to_have_value("Keep this retry id.")
        expect(self.page.get_by_role("combobox", name="Reply type")).to_have_value("question")
        stored = self.page.evaluate("keys => keys.map(key => localStorage.getItem(key))", [old_key, new_key, old_contribution_key, new_contribution_key])
        self.assertIsNone(stored[0])
        self.assertEqual(json.loads(stored[1]), legacy_draft)
        self.assertIsNone(stored[2])
        self.assertEqual(json.loads(stored[3]), legacy_contribution)
        self.page.get_by_role("button", name="Send", exact=True).click()
        expect(self.page.locator(".message.human")).to_contain_text("Keep this retry id.")
        self.assertEqual(self.inbox.get(self.item["id"])["submissions"][0]["request_id"], "legacy-retry-request")
        self.assertEqual(self.errors, [])

    def test_different_legacy_and_current_drafts_are_preserved_and_reported(self):
        old_key = f"opl-human:{self.item['workspace_id']}:{self.item['id']}:v1"
        new_key = old_key.replace("opl-human:", "onepersonlabs-human:", 1)
        legacy = {"body": "Older OPL draft.", "answers": {}, "pendingSend": None}
        current = {"body": "Current OnePersonLabs draft.", "answers": {}, "pendingSend": None}
        self.page.evaluate("entries => entries.forEach(([key, value]) => localStorage.setItem(key, JSON.stringify(value)))",
                           [[old_key, legacy], [new_key, current]])
        self.page.reload()
        self.page.get_by_role("button", name=self.item["title"], exact=True).click()
        expect(self.page.locator("#reply")).to_have_value(current["body"])
        expect(self.page.locator(".detail-open .warning")).to_contain_text("Two different device drafts were found")
        stored = self.page.evaluate("keys => keys.map(key => localStorage.getItem(key))", [old_key, new_key])
        self.assertEqual(json.loads(stored[0]), legacy)
        self.assertEqual(json.loads(stored[1]), current)
        self.assertEqual(self.errors, [])

    def test_older_revision_draft_can_be_reopened_and_submitted(self):
        self.inbox.revise(self.item["id"], {"title": "Newer framing", "summary": "A newer brief exists.",
                          "why_now": "The old framing needed clarification.", "brief": "Review the new framing."},
                          "Clarify framing", "root-test")
        self.inbox.save_draft(self.item["id"], 1, "My draft on the original brief", 0)
        self.page.reload()
        self.page.get_by_role("button", name="Newer framing", exact=True).click()
        selector = self.page.get_by_role("combobox", name="Brief revision")
        expect(selector).to_contain_text("Revision 1 · draft")
        selector.select_option("1")
        expect(self.page.locator("#reply")).to_have_value("My draft on the original brief")
        self.page.get_by_role("button", name="Send", exact=True).click()
        expect(self.page.locator(".message.human")).to_contain_text("original brief")
        receipt = self.inbox.snapshot()["pending"][0]
        self.assertEqual(receipt["revision"], 1)
        self.assert_no_overflow(); self.assertEqual(self.errors, [])

    def test_deferred_candidate_waits_for_root_preparation(self):
        candidate = self.inbox.publish({"title": "Needs more context", "summary": "An unprepared brief.",
                                       "why_now": "Its sources are not yet selected.", "brief": "Work in progress.",
                                       "state": "candidate"}, "root-test")
        self.inbox.move(candidate["id"], "later", "Prepare context first", thread="root-test")
        self.page.reload()
        self.page.get_by_role("button", name="Needs you", exact=True).click()
        self.page.get_by_text("Later (1)", exact=True).click()
        self.page.get_by_role("button", name="Needs more context", exact=True).click()
        expect(self.page.locator(".warning")).to_contain_text("not prepared")
        expect(self.page.locator("#reply")).to_have_count(0)
        expect(self.page.get_by_role("button", name="Start", exact=True)).to_have_count(0)
        expect(self.page.get_by_role("button", name="Return to queue", exact=True)).to_have_count(0)
        self.inbox.move(candidate["id"], "ready", "Context prepared", thread="root-test")
        self.page.get_by_role("button", name="Refresh", exact=True).click()
        expect(self.page.locator("#reply")).to_be_visible()
        expect(self.page.get_by_role("button", name="Start", exact=True)).to_be_visible()
        self.assert_no_overflow(); self.assertEqual(self.errors, [])

    def test_desktop_drift_snapshot_and_human_initiated_contribution(self):
        self.page.set_viewport_size({"width": 1280, "height": 900})
        (self.workspace / "policy.py").write_text("retained_events = []\n", encoding="utf-8")
        self.open_item()
        expect(self.page.locator(".warning")).to_contain_text("Context changed")
        source = self.page.locator(".source").filter(has_text="policy.py")
        source.get_by_role("button", name="Reviewed snapshot").click()
        expect(source.locator("pre")).to_contain_text("session.events")
        source.get_by_role("button", name="Current file").click()
        expect(source.locator("pre")).to_contain_text("= []")
        self.assert_no_overflow(); self.capture("desktop-review.png")
        self.page.get_by_role("button", name="Start a contribution").click()
        self.page.locator("#new-title").fill("Reconsider the recovery premise")
        self.page.locator("#new-body").fill("The scheduler should own the audible commitment.")
        self.page.get_by_role("button", name="Send contribution", exact=True).click()
        expect(self.page.locator(".conversation")).to_contain_text("audible commitment")
        self.assertEqual(len(self.inbox.snapshot()["pending"]), 1)
        self.assertEqual(self.errors, [])

    def test_combined_feed_filter_and_sessions_reorder_after_reply(self):
        self.inbox.init("root-second", title="Second session")
        self.inbox.init("root-empty", title="Quiet session")
        closed = self.inbox.publish({"title": "Completed discussion", "summary": "Completed work remains available.",
                                     "why_now": "Retain its outcome.", "brief": "An earlier discussion."}, "root-empty")
        done = self.inbox.submit(closed["id"], 1, "Completed feedback", "done-feedback")
        self.inbox.claim(done["id"], "root-empty")
        self.inbox.outcome(done["id"], {"disposition": "adopted", "text": "Completed the discussion.",
                                      "source_review": "Synthetic UI fixture, not a code change.", "references": []}, "root-empty")
        self.inbox.init("root-no-items", title="Empty session")
        newer = self.inbox.publish({"title": "A newer question", "summary": "New activity should appear without Refresh.",
                                    "why_now": "Another session needs input.", "priority": 0,
                                    "brief": "How should we split ownership?"}, "root-second")
        # Auto-refresh is the consumer under test, not an explicit browser reload.
        expect(self.page.locator("#items button").first).to_have_text("A newer question", timeout=8000)
        sessions = self.inbox.snapshot()["sessions"]
        second = next(session for session in sessions if session["thread"] == "root-second")
        first = next(session for session in sessions if session["thread"] == "root-test")
        quiet = next(session for session in sessions if session["thread"] == "root-empty")
        rows = self.page.locator("#sessions [data-session]")
        expect(rows.first).to_have_attribute("data-session", second["id"])
        expect(rows.last).to_have_attribute("data-session", quiet["id"])
        expect(rows.last).to_contain_text("No pending questions")
        expect(self.page.locator("#sessions")).not_to_contain_text("Empty session")
        self.page.locator("#sessions [data-session]").filter(has_text="Second session").click()
        expect(self.page.get_by_role("button", name=self.item["title"], exact=True)).to_have_count(0)
        expect(self.page.get_by_role("button", name=newer["title"], exact=True)).to_be_visible()
        self.page.locator(f'#sessions [data-session="{first["id"]}"]').click()
        self.open_item()
        self.page.locator("#reply").fill("A draft must survive background updates.")
        extra = self.inbox.publish({"title": "Another message while typing", "summary": "Typing remains uninterrupted.",
                                    "why_now": "A parallel session is working.", "brief": "New information."}, "root-second")
        expect(self.page.locator("#reply")).to_have_value("A draft must survive background updates.")
        # Wait for the server-side update to reach this filtered sidebar.
        expect(self.page.locator(f'#sessions [data-session="{second["id"]}"]')).to_contain_text("2 need you", timeout=8000)
        expect(self.page.locator("#reply")).to_be_focused()
        self.page.get_by_role("button", name="Send", exact=True).click()
        expect(self.page.locator(".message.human")).to_contain_text("survive background")
        expect(self.page.locator(f'#sessions [data-session="{first["id"]}"]')).to_contain_text("No pending questions")
        expect(self.page.locator(f'#sessions [data-session="{first["id"]}"]')).to_contain_text("1 with agent")
        self.assertEqual(self.inbox.snapshot("root-second")["pending"], [])
        self.page.get_by_role("button", name="Back to inbox", exact=True).click()
        self.page.get_by_role("button", name="All sessions", exact=False).click()
        expect(self.page.locator("#items button").first).to_have_text(self.item["title"])
        self.assert_no_overflow(); self.assertEqual(self.errors, [])
        self.capture("mobile-combined-sessions.png")

    def test_cross_workspace_same_item_id_routes_draft_and_reply(self):
        other_path = self.workspace / "other-project"; other_path.mkdir()
        other = Inbox(other_path); other.init("other-root", title="Other project session")
        item = other.publish({"title": "Same number, different project", "summary": "This contribution has its own workspace.",
                              "why_now": "Replies must keep their project identity.", "brief": "Review the other project."}, "other-root")
        self.assertEqual(item["id"], self.item["id"])
        self.server.catalog.register(other)
        expect(self.page.get_by_role("button", name=item["title"], exact=True)).to_be_visible(timeout=8000)
        self.page.get_by_role("button", name=item["title"], exact=True).click()
        self.page.locator("#reply").fill("Only the other project should receive this.")
        self.page.get_by_role("button", name="Save draft", exact=True).click()
        expect(self.page.locator("#draft-status")).to_contain_text("workspace")
        self.page.reload()
        expect(self.page.locator("#reply")).to_have_value("Only the other project should receive this.")
        self.page.get_by_role("button", name="Send", exact=True).click()
        expect(self.page.locator(".message.human")).to_contain_text("other project")
        self.assertEqual(self.inbox.snapshot()["pending"], [])
        self.assertEqual(len(other.snapshot()["pending"]), 1)
        self.assert_no_overflow(); self.assertEqual(self.errors, [])
        self.page.set_viewport_size({"width": 1280, "height": 900})
        self.page.get_by_role("button", name="Back to inbox", exact=True).click()
        self.page.get_by_role("button", name="Start a contribution", exact=True).click()
        self.page.locator("#new-title").fill("A contribution without a selected recipient")
        self.page.locator("#new-body").fill("Choose the right session before sending.")
        self.page.get_by_role("button", name="Send contribution", exact=True).click()
        expect(self.page.locator("#notice")).to_contain_text("Choose the session")
        target = next(session for session in other.snapshot()["sessions"])
        self.page.locator("#contribution-session").select_option(target["id"])
        self.page.locator("#new-title").fill("Explicitly for the other session")
        self.page.locator("#new-body").fill("Route this to the selected recipient.")
        self.page.get_by_role("button", name="Send contribution", exact=True).click()
        expect(self.page.locator(".conversation")).to_contain_text("selected recipient")
        self.assertEqual(self.inbox.snapshot()["pending"], [])
        self.assertEqual(len(other.snapshot()["pending"]), 2)
        self.assert_no_overflow(); self.assertEqual(self.errors, [])
        self.capture("desktop-cross-workspace.png")
        other.db_path.rename(other.root / "retained.sqlite3")
        self.page.get_by_role("button", name="Back to inbox", exact=True).click()
        expect(self.page.locator("#sessions [data-session]")).to_have_count(1, timeout=8000)
        expect(self.page.locator("#sessions")).not_to_contain_text("Other project session")
        self.open_item()
        expect(self.page.locator("#reply")).to_be_visible()
        self.assertEqual(self.errors, [])

    def test_structured_questions_drafts_assumptions_and_human_correction(self):
        questions = [{"id": "approach", "prompt": "Which approach should the agent start?",
                      "options": ["Use the existing module", "Split the module", "Run an experiment"]},
                     {"id": "check", "prompt": "Which case should be checked first?",
                      "options": ["The common case", "A recovery case", "A boundary case"]}]
        item = self.inbox.publish({"title": "Two optional questions", "summary": "Answer one or both; ongoing work continues.",
                                   "why_now": "The next independent step is nearly ready.", "brief": "## Context\n\nA Markdown brief comes before the optional question blocks.",
                                   "questions": questions}, "root-test")
        expect(self.page.get_by_role("button", name=item["title"], exact=True)).to_be_visible(timeout=8000)
        self.page.get_by_role("button", name=item["title"], exact=True).click()
        expect(self.page.get_by_role("radio")).to_have_count(8)
        self.page.get_by_role("radio", name="Split the module", exact=True).check()
        self.page.get_by_role("textbox", name="Your own answer: Which case should be checked first?").fill("Check the cancellation path.")
        self.page.get_by_role("button", name="Save draft", exact=True).click()
        expect(self.page.locator("#draft-status")).to_contain_text("workspace")
        self.page.reload()
        expect(self.page.get_by_role("radio", name="Split the module", exact=True)).to_be_checked()
        expect(self.page.get_by_role("textbox", name="Your own answer: Which case should be checked first?")).to_have_value("Check the cancellation path.")
        self.page.get_by_role("button", name="Send", exact=True).click()
        expect(self.page.locator(".message.human")).to_contain_text("Split the module")
        expect(self.page.locator(".message.human")).to_contain_text("cancellation path")
        receipt = self.inbox.get(item["id"])["submissions"][0]
        self.inbox.claim(receipt["id"], "root-test")
        self.inbox.outcome(receipt["id"], {"disposition": "adopted", "text": "Used the selected approach.",
                                         "source_review": "Synthetic UI fixture.", "references": []}, "root-test")
        assumed = self.inbox.publish({"title": "Nonblocking recommendation", "summary": "A reversible next step.",
                                      "why_now": "No independent work remains.", "brief": "The recommendation can be corrected later.",
                                      "questions": [questions[0]]}, "root-test")
        self.page.get_by_role("button", name="Back to inbox", exact=True).click()
        expect(self.page.locator("#items .feed-message").first).to_contain_text("Nonblocking recommendation", timeout=8000)
        self.page.locator("#items .feed-message").first.get_by_role("button").click()
        self.page.locator("#reply").fill("Keep my draft while the agent moves forward.")
        self.page.locator("#reply").evaluate("node => { node.focus(); node.setSelectionRange(3, 10) }")
        self.inbox.assume(assumed["id"], ["approach"], "No independent work remains; the next step is authorized and reversible.", "root-test")
        expect(self.page.locator("#items .feed-message").first).to_contain_text("answer assumed", timeout=8000)
        expect(self.page.locator(".question .warning")).to_contain_text("Answer assumed: Use the existing module", timeout=8000)
        expect(self.page.locator("#reply")).to_have_value("Keep my draft while the agent moves forward.")
        expect(self.page.locator("#reply")).to_be_focused()
        self.assertEqual(self.page.locator("#reply").evaluate("node => [node.selectionStart, node.selectionEnd]"), [3, 10])
        self.page.get_by_role("radio", name="Run an experiment", exact=True).check()
        self.page.get_by_role("button", name="Send", exact=True).click()
        expect(self.page.locator(".message.human")).to_contain_text("Run an experiment")
        self.assert_no_overflow(); self.assertEqual(self.errors, [])
        self.capture("mobile-questions-and-assumption.png")

class ConversationUiTests(BrowserFixture):
    def agent(self, op, thread="root-test", **action):
        from conversation import act

        return act(self.inbox, thread, {"op": op, **action}, agent=True)

    def events(self, thread="root-test"):
        from conversation import snapshot

        return snapshot(self.inbox, thread)["events"]

    def incoming(self, thread="root-test"):
        from conversation import receive

        return receive(self.inbox, thread)

    def open_chat(self, *, wide=False):
        if wide:
            self.page.set_viewport_size({"width": 1280, "height": 900})
        self.page.goto(self.url)
        expect(self.message()).to_be_visible()

    def message(self):
        return self.page.get_by_role("textbox", name="Message", exact=True)

    def send_button(self):
        return self.page.get_by_role("form", name="Send a message").get_by_role("button", name="Send", exact=True)

    @staticmethod
    def accepted_send(response):
        return (response.ok and "/api/chat?" in response.url and response.request.method == "POST"
                and response.request.post_data_json["op"] == "send")

    def send(self, text):
        self.message().fill(text)
        with self.page.expect_response(self.accepted_send):
            self.send_button().click()
        expect(self.message()).to_have_value("")

    def item(self, published):
        return self.page.locator(f'article[data-item-id="{published["id"]}"]')

    def select_passage(self, item, text):
        item.locator(":scope > .passage").evaluate(
            """(passage, text) => {
                const offset = passage.textContent.indexOf(text)
                if (offset < 0) throw new Error('Passage not found')
                const find = (position) => {
                    const walker = document.createTreeWalker(passage, NodeFilter.SHOW_TEXT)
                    let node = walker.nextNode()
                    while (position > node.length) {
                        position -= node.length
                        node = walker.nextNode()
                    }
                    return [node, position]
                }
                const selection = window.getSelection()
                selection.setBaseAndExtent(...find(offset), ...find(offset + text.length))
                document.dispatchEvent(new Event('selectionchange'))
            }""",
            text,
        )

    def test_mobile_yapping_session_order_and_crossing_acknowledgment(self):
        self.inbox.init("root-other", title="Parallel investigation")
        fix = self.agent("publish", body="All three recordings replay correctly.")
        self.open_chat()
        item = self.item(fix)
        expect(item).to_contain_text("All three recordings replay correctly.")
        sessions = self.page.get_by_role("navigation", name="Sessions")
        original = sessions.get_by_role("button", name=re.compile("Replay investigation"))
        other = sessions.get_by_role("button", name=re.compile("Parallel investigation"))
        expect(original).to_have_attribute("aria-pressed", "true")
        for index in range(9):
            self.send(f"Another thought {index + 1}")
        self.message().fill("Drop it if it is still going to take all week.")
        self.message().evaluate("field => field.setSelectionRange(5, 10)")
        self.agent("say", "root-other", body="This session is now the most recent.")
        expect(sessions.get_by_role("button").first).to_contain_text("Parallel investigation", timeout=8000)
        expect(original).to_have_attribute("aria-pressed", "true")
        expect(self.message()).to_have_value("Drop it if it is still going to take all week.")
        expect(self.message()).to_be_focused()
        self.assertEqual(self.message().evaluate("field => [field.selectionStart, field.selectionEnd]"), [5, 10])
        self.capture("mobile-current-conversation.png")
        self.send_button().click()
        expect(self.message()).to_have_value("")
        item.get_by_role("button", name="Acknowledged", exact=True).click()
        expect(item).to_have_count(0)
        self.send("Since it already works, let's keep it.")
        events = self.events()
        sends = self.incoming()
        acknowledgment = next(event for event in events if event["op"] == "ack")
        self.assertEqual(len(sends), 11)
        self.assertLess(sends[-2]["seq"], acknowledgment["seq"])
        self.assertLess(acknowledgment["seq"], sends[-1]["seq"])
        self.assertEqual(acknowledgment["revision"], fix["revision"])
        before_ack = {event["seq"] for event in sends[-2]["context"]["prior_engagement"]}
        after_ack = {event["seq"] for event in sends[-1]["context"]["prior_engagement"]}
        self.assertNotIn(acknowledgment["seq"], before_ack)
        self.assertIn(acknowledgment["seq"], after_ack)
        self.assertEqual(
            [(item["id"], item["revision"]) for item in sends[-2]["context"]["current_as_shown"]],
            [(fix["id"], fix["revision"])],
        )
        self.assertEqual(self.incoming("root-other"), [])
        self.assert_no_overflow()
        other.click()
        expect(other).to_have_attribute("aria-pressed", "true")
        self.send("This belongs to the other session.")
        self.assertEqual([event["body"] for event in self.incoming("root-other")],
                         ["This belongs to the other session."])
        self.assertEqual(self.errors, [])

    def test_annotations_hold_their_original_words_and_batch_after_an_independent_message(self):
        first = self.agent("publish", body="🎵 Three recordings pass.\n\nThe receiver reconnects after five seconds.")
        second = self.agent("publish", body="The adapter owns the connection.")
        self.open_chat(wide=True)
        first_item = self.item(first)
        first_quote = "🎵 Three recordings pass."
        self.select_passage(first_item, first_quote)
        self.page.get_by_role("button", name="Reply to selection", exact=True).click()
        note = self.page.get_by_role("textbox", name="Reply", exact=True)
        note.fill("Which recordings?")
        changed = self.agent("revise", id=first["id"], revision=first["revision"],
                             body="🎵 Four recordings pass.\n\nThe receiver reconnects after five seconds.")
        expect(self.page.get_by_role("button", name="Apply update", exact=True)).to_be_visible(timeout=8000)
        expect(first_item).to_contain_text(first_quote)
        expect(note).to_have_value("Which recordings?")
        self.page.get_by_role("button", name="Keep writing", exact=True).click()
        second_quote = "The adapter owns the connection."
        self.select_passage(self.item(second), second_quote)
        self.page.get_by_role("button", name="Reply to selection", exact=True).click()
        note.fill("What happens if the adapter reloads?")
        self.page.get_by_role("button", name="Keep writing", exact=True).click()
        self.send("Unrelated thought. Check playback speed too.")
        self.page.reload()
        tray = self.page.get_by_role("button", name="2 draft replies", exact=True)
        tray.click()
        expect(self.page.get_by_text("Which recordings?", exact=True)).to_be_visible()
        expect(first_item).to_contain_text("🎵 Four recordings pass.")
        with self.page.expect_response(self.accepted_send):
            self.page.get_by_role("button", name="Send all", exact=True).click()
        expect(tray).to_have_count(0)
        sends = [event for event in self.events() if event["op"] == "send"]
        self.assertEqual(len(sends), 2)
        self.assertEqual(sends[0]["notes"], [])
        self.assertEqual([note["quote"] for note in sends[1]["notes"]], [first_quote, second_quote])
        self.assertEqual(sends[1]["notes"][0]["revision"], first["revision"])
        self.assertEqual(sends[1]["notes"][0]["end"], len(first_quote.encode("utf-16-le")) // 2)
        expect(first_item).to_have_attribute("data-revision", str(changed["revision"]))
        self.assert_no_overflow()
        self.assertEqual(self.errors, [])
        self.capture("desktop-current-conversation.png")

    def test_stale_custom_answer_keeps_its_question_until_explicit_reuse(self):
        question = self.agent("publish", body="Should we keep the replay fix?",
                              options=["Keep the fix", "Drop the receiver"], recommended=0)
        self.open_chat(wide=True)
        item = self.item(question)
        expect(item.get_by_role("button", name=re.compile("1.*Keep the fix.*Recommended"))).to_be_visible()
        field = item.get_by_role("textbox", name="Other answer", exact=True)
        field.fill("Keep it after testing sleep and wake.")
        revised = False

        def revise_before_commit(route):
            nonlocal revised
            if not revised and route.request.method == "POST" and route.request.post_data_json["op"] == "answer":
                revised = True
                self.agent("revise", id=question["id"], revision=question["revision"],
                           body="The replay fix now passes on two hosts. Keep it?",
                           options=["Keep on both hosts", "Keep on the local host only"], recommended=0)
            route.continue_()

        self.page.route("**/api/chat?*", revise_before_commit)
        item.get_by_role("button", name="Send answer", exact=True).click()
        expect(item).to_contain_text("The replay fix now passes on two hosts.", timeout=8000)
        expect(field).to_have_value("")
        self.assertFalse(any(event["op"] == "answer" for event in self.events()))
        self.page.reload()
        expect(field).to_have_value("")
        self.open_previous_answer_drafts()
        draft = self.page.locator("#draft-tray")
        expect(draft.get_by_text("Should we keep the replay fix?", exact=True)).to_be_visible()
        expect(draft.get_by_text("Keep it after testing sleep and wake.", exact=True)).to_be_visible()
        draft.get_by_role("button", name="Use for revised question", exact=True).click()
        expect(field).to_have_value("Keep it after testing sleep and wake.")
        self.assertFalse(any(event["op"] == "answer" for event in self.events()))
        item.get_by_role("button", name="Send answer", exact=True).click()
        expect(item).to_have_count(0)
        history = self.events()
        answers = [event for event in history if event["op"] == "answer"]
        self.assertEqual(len(answers), 1)
        self.assertEqual(answers[0]["revision"], question["revision"] + 1)
        self.assertEqual(answers[0]["answer"], "Keep it after testing sleep and wake.")
        replacement = next(event for event in history if event["op"] == "revise")
        self.assertGreaterEqual(answers[0]["context"]["started"], replacement["seq"])

    def open_previous_answer_drafts(self):
        self.page.get_by_text(re.compile(r"^Previous answer drafts")).click()

    def test_numbered_choice_keeps_unsent_other_text(self):
        question = self.agent("publish", body="Which build should we test?",
                              options=["Current build", "Previous build"], recommended=0)
        self.open_chat(wide=True)
        item = self.item(question)
        item.get_by_role("textbox", name="Other answer", exact=True).fill("Could we also test the nightly build?")
        item.get_by_role("button", name=re.compile("1.*Current build")).click()
        expect(item).to_have_count(0)
        self.page.reload()
        self.open_previous_answer_drafts()
        draft = self.page.locator("#draft-tray")
        expect(draft.get_by_text("Which build should we test?", exact=True)).to_be_visible()
        expect(draft.get_by_text("Could we also test the nightly build?", exact=True)).to_be_visible()
        expect(draft.get_by_role("button", name="Use for revised question", exact=True)).to_have_count(0)
        answers = [event for event in self.events() if event["op"] == "answer"]
        self.assertEqual([event["answer"] for event in answers], ["Current build"])

    def test_message_remembers_acknowledgment_queued_on_this_device(self):
        fix = self.agent("publish", body="The fix is already in place.")
        self.open_chat()
        interrupted = False

        def disconnect_once(route):
            nonlocal interrupted
            if not interrupted and route.request.method == "POST":
                interrupted = True
                route.abort()
            else:
                route.continue_()

        self.page.route("**/api/chat?*", disconnect_once)
        self.item(fix).get_by_role("button", name="Acknowledged", exact=True).click()
        expect(self.page.get_by_role("button", name="Retry submission", exact=True)).to_be_visible()
        self.send("I know. Drop it anyway.")
        context = self.incoming()[0]["context"]
        self.assertEqual([event["op"] for event in context["known_same_client_actions"]], ["ack"])

    def test_reading_older_history_survives_incoming_and_outgoing_messages(self):
        for index in range(105):
            self.agent("say", body=f"Recording {index}")
        self.open_chat(wide=True)
        history = self.page.locator("#history")
        earlier = history.get_by_role("button", name="Load earlier messages")
        expect(earlier).to_have_count(1)
        first = history.locator("article").first.locator(".passage")
        text = first.inner_text()
        first.evaluate("node => node.scrollIntoView({block: 'start'})")
        top = first.bounding_box()["y"]
        self.agent("say", body="New result")
        self.send("One more thought while reading.")
        expect(history.get_by_text("One more thought while reading.", exact=True)).to_have_count(1)
        retained = history.get_by_text(text, exact=True)
        expect(retained).to_be_in_viewport()
        self.assertAlmostEqual(retained.bounding_box()["y"], top, delta=2)
        earlier.click()
        oldest = history.get_by_text("Recording 0", exact=True)
        oldest.focus()
        oldest.press("Shift+F10")
        expect(self.page.get_by_role("button", name="Reply to selection")).to_be_visible()

    def test_lost_send_response_survives_reload_without_duplicate_message(self):
        self.open_chat(wide=True)
        body = "Try catching up halfway through the conversation."
        self.message().fill(body)
        committed_response = None

        def commit_then_disconnect(route):
            nonlocal committed_response
            if committed_response is not None or route.request.method != "POST":
                route.continue_()
                return
            committed_response = route.fetch().status
            route.abort()

        self.page.route("**/api/chat?*", commit_then_disconnect)
        self.send_button().click()
        expect(self.page.get_by_role("button", name="Retry submission", exact=True)).to_be_visible()
        self.assertEqual(committed_response, 200)
        self.page.reload()
        self.page.get_by_text("Submission unconfirmed (1)", exact=True).click()
        expect(self.page.locator("#draft-tray").get_by_text(body, exact=True)).to_be_visible()
        with self.page.expect_response(self.accepted_send):
            self.page.get_by_role("button", name="Retry submission", exact=True).click()
        expect(self.message()).to_have_value("")
        self.assertEqual([event["body"] for event in self.incoming()], [body])

    def test_catch_up_preserves_read_passages_and_explains_a_withdrawal(self):
        stable = "Three recordings pass."
        changed = "Only one recording still skips."
        retained = self.agent("publish", body=f"{stable}\n\n{changed}")
        withdrawn = self.agent("publish", body="Test the temporary workaround.")
        self.open_chat(wide=True)
        item = self.item(retained)
        self.select_passage(item, stable)
        self.page.get_by_role("button", name="Mark read", exact=True).click()
        changes = self.page.get_by_role("button", name=re.compile(r"^What's changed\?"))
        changes.click()
        self.page.get_by_role("button", name="Mark caught up", exact=True).click()
        self.agent("revise", id=retained["id"], revision=retained["revision"],
                   body=f"{stable}\n\nThe skip is fixed.")
        self.agent("withdraw", id=withdrawn["id"], revision=withdrawn["revision"])
        expect(item).to_contain_text("The skip is fixed.", timeout=8000)
        expect(self.item(withdrawn)).to_have_count(0)
        self.select_passage(item, stable)
        expect(self.page.get_by_role("button", name="Mark unread", exact=True)).to_be_visible()
        self.select_passage(item, "The skip is fixed.")
        expect(self.page.get_by_role("button", name="Mark read", exact=True)).to_be_visible()
        changes.click()
        dialog = self.page.get_by_role("dialog", name="What's changed?")
        expect(dialog).to_contain_text("The skip is fixed.")
        expect(dialog).to_contain_text("Test the temporary workaround.")
        self.page.get_by_role("button", name="Close", exact=True).click()
        changes.click()
        expect(dialog).to_contain_text("The skip is fixed.")

    def test_current_review_opens_existing_review_and_retains_its_draft(self):
        title = "Review the replay evidence"
        self.inbox.publish({"title": title, "summary": "Compare the recordings with the report.",
                            "why_now": "The rollout is scheduled for tomorrow.",
                            "brief": "Decide whether to ship after the replay test."}, "root-test")
        self.open_chat()
        self.page.get_by_role("link", name=title, exact=True).click()
        reply = self.page.locator("#reply")
        expect(reply).to_be_visible()
        reply.fill("Check one recording from another host.")
        self.page.get_by_role("button", name="Save draft", exact=True).click()
        expect(self.page.locator("#draft-status")).to_contain_text("workspace")
        self.page.go_back()
        self.page.get_by_role("link", name=title, exact=True).click()
        expect(reply).to_have_value("Check one recording from another host.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
