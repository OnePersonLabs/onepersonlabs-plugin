"""Conversation contracts for concurrent readers, writers, and retries."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import tempfile
import unittest
import uuid


SCRIPTS = Path(__file__).resolve().parents[3] / "plugins/opl/skills/human-collaboration/scripts"
sys.path.insert(0, str(SCRIPTS))
from conversation import act, inspect, pending, receive, refresh, snapshot, unread, utf16_length
from inbox import Conflict, Inbox, InboxError


class ConversationTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.inbox = Inbox(workspace.name)
        self.thread = "main-root"
        self.inbox.init(self.thread, "Main")

    def agent(self, op, **data):
        return act(self.inbox, self.thread, {"op": op, **data}, agent=True)

    def human(self, op, shown=None, **data):
        if shown is None:
            shown = self.snapshot()["cursor"]
        return act(self.inbox, self.thread, {"op": op, "shown": shown, "request_id": str(uuid.uuid4()), **data})

    def snapshot(self):
        return snapshot(self.inbox, self.thread)

    @staticmethod
    def target(item):
        return {key: item[key] for key in ("id", "revision")}

    def test_receive_retains_context_on_both_sides_of_acknowledgment(self):
        fix = self.agent("publish", body="The replay problem is fixed.")
        pivot = self.human("send", shown=0, body="Skip the replay work. It sounds expensive.")
        seen = self.human("ack", **self.target(fix))
        intentional = self.human("send", body="Drop the replay work anyway.")
        with self.inbox.transaction() as db:
            self.assertEqual(unread(db, self.thread), [pivot["seq"], intentional["seq"]])
        received = receive(self.inbox, self.thread)
        self.assertEqual([entry["seq"] for entry in received], [pivot["seq"], intentional["seq"]])
        before_ack, after_ack = [entry["context"] for entry in received]
        self.assertEqual(before_ack["current_as_shown"], [])
        self.assertEqual(before_ack["current_on_server"], [{**self.target(fix), "seq": fix["seq"], "preview": fix["body"]}])
        self.assertNotIn("ack", [entry["op"] for entry in before_ack["prior_engagement"]])
        self.assertIn(seen["seq"], [entry["seq"] for entry in after_ack["prior_engagement"]])
        self.assertEqual(receive(self.inbox, self.thread), received)
        self.assertEqual(inspect(self.inbox, self.thread, pivot["seq"]), received[0])
        with self.inbox.transaction() as db:
            self.assertEqual(unread(db, self.thread), [])
            self.assertEqual(pending(db, self.thread), [pivot["seq"], intentional["seq"]])
        self.agent("address", through=pivot["seq"])
        self.assertEqual(receive(self.inbox, self.thread), received[1:])

    def test_unseen_acknowledgment_stays_separate_from_confirmed_local_actions(self):
        fix = self.agent("publish", body="The replay problem is fixed.")
        shown = fix["seq"]
        ack = self.human("ack", shown=shown, **self.target(fix), request_id="phone-ack")
        from_another_device = self.human("send", shown=shown, body="Skip the replay work.")
        from_same_device = self.human("send", shown=shown, body="Keep the fix.", predecessors=["phone-ack", "never-saved"])
        first, second = [message["context"] for message in receive(self.inbox, self.thread)]
        self.assertEqual(from_another_device["context"]["before"], ack["seq"])
        self.assertEqual(first["prior_engagement"], [])
        self.assertEqual(first["prior_resolutions"], [])
        self.assertEqual(first["known_same_client_actions"], [])
        self.assertEqual([entry["seq"] for entry in first["changes_after_shown"]], [ack["seq"]])
        self.assertEqual(from_same_device["context"]["predecessors"], [ack["seq"]])
        self.assertEqual(second["prior_engagement"], [])
        self.assertEqual(second["prior_resolutions"], [])
        self.assertEqual(second["changes_after_shown"], [])
        self.assertEqual([entry["seq"] for entry in second["known_same_client_actions"]], [ack["seq"]])

    def test_reply_preserves_original_quote_and_marks_only_unchanged_context(self):
        original = "😀 The fix works.\n\nKeep the connection in the engine."
        fix = self.agent("publish", body=original)
        anchor = {"start": utf16_length("😀 "), "end": utf16_length("😀 The fix"), "quote": "The fix"}
        self.human("read", **self.target(fix), **anchor)
        updated = self.agent("revise", **self.target(fix), body="New intro.\n\n😀 The fix works.\n\nMove the connection.")
        mark = self.snapshot()["current"][0]["marks"][0]
        self.assertEqual(mark, {"start": utf16_length("New intro.\n\n😀 "), "end": utf16_length("New intro.\n\n😀 The fix"), "kind": "read"})
        reply = self.human("send", notes=[{**self.target(fix),
                                         "body": "Why the engine?", "started": fix["seq"],
                                         "start": utf16_length("😀 The fix works.\n\n"),
                                         "end": utf16_length(original), "quote": "Keep the connection in the engine."}])
        self.assertEqual(reply["notes"][0]["quote"], "Keep the connection in the engine.")
        self.assertEqual(self.snapshot()["current"][0]["marks"], [mark])
        duplicates = self.agent("revise", **self.target(updated), body="😀 The fix works.\n😀 The fix works.")
        self.assertEqual(self.snapshot()["current"][0]["marks"], [])
        self.human("read", **self.target(duplicates), **anchor)
        self.agent("revise", **self.target(duplicates), body="😀 The fix works.")
        self.assertEqual(self.snapshot()["current"][0]["marks"], [])

    def test_read_mark_follows_unchanged_sentence_but_clears_when_its_meaning_changes(self):
        original = self.agent("publish", body="The fix works. Test reconnect next.")
        selection = {"start": 4, "end": 7, "quote": "fix"}
        self.human("read", **self.target(original), **selection)
        next_step = self.agent("revise", **self.target(original), body="The fix works. Verify playback next.")
        self.assertEqual(self.snapshot()["current"][0]["marks"], [{"start": 4, "end": 7, "kind": "read"}])
        self.agent("revise", **self.target(next_step), body="The fix fails. Verify playback next.")
        self.assertEqual(self.snapshot()["current"][0]["marks"], [])

    def test_old_resolution_is_included_when_its_item_is_referenced(self):
        fix = self.agent("publish", body="The replay is fixed.")
        acknowledgment = self.human("ack", **self.target(fix))
        for i in range(25):
            later = self.agent("publish", body=f"Later item {i}")
            self.human("ack", **self.target(later))
        sent = self.human("send", notes=[{**self.target(fix), "body": "What exactly was broken?"}])
        original = inspect(self.inbox, self.thread, sent["seq"])
        resolutions = original["context"]["prior_resolutions"]
        self.assertEqual(resolutions[0]["seq"], acknowledgment["seq"])
        self.assertEqual(resolutions[0]["preview"], fix["body"])
        self.assertEqual(original["context"]["omitted_references"]["prior_resolutions"], 1)

    def test_retry_is_idempotent_and_stale_answers_have_no_effect(self):
        first = self.agent("publish", body="Keep it?", options=["Keep", "Drop"], recommended=0)
        latest = self.agent("revise", **self.target(first), body="Keep this version?", options=["Keep this", "Drop"], recommended=0)
        with self.assertRaises(Conflict):
            self.human("answer", shown=first["seq"], **self.target(first), body="Maybe")
        self.assertEqual(self.snapshot()["cursor"], latest["seq"])
        data = {"op": "answer", "shown": latest["seq"], **self.target(latest), "choice": 0, "request_id": "answer-retry"}
        saved = act(self.inbox, self.thread, data)
        self.assertEqual(act(self.inbox, self.thread, data), saved)
        self.assertEqual(saved["answer"], "Keep this")
        self.assertEqual(saved["item"]["body"], "Keep this version?")
        with self.assertRaises(Conflict):
            act(self.inbox, self.thread, {**data, "choice": 1})
        self.assertEqual([entry["seq"] for entry in receive(self.inbox, self.thread)], [saved["seq"]])

    def test_concurrent_answer_and_revision_commit_only_one(self):
        published = self.agent("publish", body="Keep it?", options=["Keep", "Drop"])
        target = self.target(published)

        def choose():
            return self.human("answer", shown=published["seq"], **target, choice=0)

        def edit():
            return self.agent("revise", **target, body="Keep this version?", options=["Keep", "Drop"])

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(operation) for operation in (choose, edit)]
        outcomes = []
        for future in futures:
            try:
                outcomes.append(future.result()["op"])
            except Conflict:
                pass
        self.assertEqual(len(outcomes), 1)
        self.assertEqual(len(self.snapshot()["events"]), 2)

    def test_failed_batch_preserves_marks_and_scopes_current_to_session(self):
        first = self.agent("publish", body="The replay problem is fixed.")
        self.inbox.init("other-root", "Other")
        another = act(self.inbox, "other-root", {"op": "publish", "body": "Another workspace session."}, agent=True)
        local = {**self.target(first), "start": None, "end": None, "body": "First note"}
        foreign = {**self.target(another), "start": None, "end": None, "body": "Foreign note"}
        with self.assertRaises(InboxError):
            self.human("send", notes=[local, foreign])
        self.assertEqual(self.snapshot()["current"][0]["marks"], [])
        self.assertEqual(self.snapshot()["events"], [first])

    def test_consolidation_is_atomic_and_preserves_replaced_versions(self):
        first = self.agent("publish", body="One")
        second = self.agent("publish", body="Two")
        with self.assertRaises(Conflict):
            self.agent("publish", body="Both", replaces=[self.target(first), {**self.target(second), "revision": 2}])
        self.assertEqual(self.snapshot()["events"], [first, second])
        both = self.agent("publish", body="Both", replaces=[self.target(first), self.target(second)])
        self.assertEqual([item["id"] for item in self.snapshot()["current"]], [both["id"]])
        reply = self.human("send", notes=[{**self.target(first), "body": "Reply after replacement"}])
        self.assertEqual(reply["notes"][0]["quote"], "One")
        refresh(self.inbox)
        self.assertIn("Reply after replacement", (self.inbox.root / "CONVERSATION.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
