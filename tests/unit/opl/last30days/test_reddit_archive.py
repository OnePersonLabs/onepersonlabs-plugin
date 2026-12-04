"""Reddit refusal reporting and the arctic-shift archive discovery lane.

All HTTP is mocked; no test touches the network.
"""

from __future__ import annotations

import datetime
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parents[4] / "plugins" / "opl" / "skills" / "last30days"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from lib import backends, http, reddit_arctic, reddit_health, reddit_keyless  # noqa: E402


def _row(pid: str, title: str, score: int, created: float, sub: str = "ClaudeCode") -> dict:
    return {
        "id": pid, "title": title, "score": score, "num_comments": 3,
        "created_utc": created, "subreddit": sub, "link_flair_text": None,
    }


def _page(rows: list[dict]) -> dict:
    return {"data": rows, "error": None}


NOW = int(datetime.datetime(2026, 12, 1, tzinfo=datetime.timezone.utc).timestamp())


class ArchiveDiscoveryTest(unittest.TestCase):
    def setUp(self) -> None:
        sleeper = mock.patch.object(reddit_arctic.time, "sleep")
        self.sleep = sleeper.start()
        self.addCleanup(sleeper.stop)

    def _discover(self, responses, depth="quick", subs=("ClaudeCode",)):
        with mock.patch.object(reddit_arctic.http, "get", side_effect=responses) as get, \
                redirect_stderr(io.StringIO()):
            posts = reddit_arctic.discover(list(subs), "Claude Code plugin", "2026-11-04", "2026-12-04", depth)
        return posts, get

    def test_filters_locally_ranks_and_marks_archive_posts(self) -> None:
        rows = [
            _row("a1", "Best Claude Code plugin for review", 12, NOW),
            _row("a2", "Totally unrelated gardening question", 900, NOW - 10),
            _row("a3", "Claude Code plugin marketplace tips", 40, NOW - 20),
        ]
        posts, get = self._discover([_page(rows)])

        titles = [p["title"] for p in posts]
        self.assertNotIn("Totally unrelated gardening question", titles)
        self.assertEqual(len(posts), 2)
        top = posts[0]
        self.assertEqual(top["metadata"]["backend"], "arctic-shift")
        self.assertTrue(top["metadata"]["score_snapshot"])
        self.assertEqual(top["engagement"]["score"], top["score"])
        self.assertTrue(top["url"].startswith("https://www.reddit.com/r/ClaudeCode/comments/"))
        self.assertIn("archive", top["why_relevant"])
        params = get.call_args.kwargs["params"]
        self.assertEqual(params["subreddit"], "ClaudeCode")
        self.assertEqual(params["sort"], "desc")
        self.assertEqual(params["limit"], 100)
        self.assertEqual(params["after"], "2026-11-04")
        self.assertNotIn("title", params)

    def test_pages_backwards_with_before_cursor_and_paces(self) -> None:
        full = [_row(f"p{i}", "Claude Code plugin", 1, NOW - i) for i in range(100)]
        older = [_row("q1", "Claude Code plugin older", 1, NOW - 500)]
        posts, get = self._discover([_page(full), _page(older)])

        self.assertEqual(get.call_count, 2)
        self.assertEqual(get.call_args_list[1].kwargs["params"]["before"], NOW - 99)
        self.sleep.assert_called_once_with(reddit_arctic.DISCOVER_PACE_SECONDS)
        self.assertEqual(len(posts), 10)  # quick-depth result limit

    def test_request_cap_bounds_paging(self) -> None:
        full = lambda base: _page([_row(f"{base}{i}", "Claude Code plugin", 1, NOW - base * 1000 - i) for i in range(100)])
        _, get = self._discover([full(n) for n in range(1, 20)], depth="quick")
        self.assertEqual(get.call_count, reddit_arctic.MAX_DISCOVER_REQUESTS["quick"])

    def test_backs_off_on_422_then_succeeds(self) -> None:
        slow = http.HTTPError("HTTP 422", 422, '{"data":null,"error":"Timeout. Maybe slow down a bit"}')
        posts, get = self._discover([slow, _page([_row("a1", "Claude Code plugin", 5, NOW)])])
        self.assertEqual(get.call_count, 2)
        self.assertEqual(len(posts), 1)
        self.sleep.assert_any_call(reddit_arctic.BACKOFF_SECONDS[0])

    def test_stops_after_repeated_refusal_without_raising(self) -> None:
        slow = http.HTTPError("HTTP 429", 429, "")
        posts, get = self._discover([slow] * 10)
        self.assertEqual(posts, [])
        self.assertEqual(get.call_count, len(reddit_arctic.BACKOFF_SECONDS) + 1)

    def test_unreachable_archive_returns_empty_and_logs(self) -> None:
        err = io.StringIO()
        with mock.patch.object(reddit_arctic.http, "get", side_effect=OSError("down")), \
                redirect_stderr(err):
            posts = reddit_arctic.discover(["ClaudeCode"], "Claude Code", "2026-11-04", "2026-12-04")
        self.assertEqual(posts, [])
        self.assertIn("archive search failed", err.getvalue())


class KeylessArchiveLaneTest(unittest.TestCase):
    def setUp(self) -> None:
        for target in ("save_observation",):
            patcher = mock.patch.object(reddit_health, target)
            patcher.start()
            self.addCleanup(patcher.stop)
        reddit_health.reset()
        self.addCleanup(reddit_health.reset)

    def _discover(self, listing, rss, archive):
        with mock.patch.object(reddit_keyless.reddit_listing, "fetch_listings", return_value=listing), \
                mock.patch.object(reddit_keyless.reddit_rss, "search_rss", return_value=rss), \
                mock.patch.object(reddit_keyless.reddit_arctic, "discover", return_value=archive) as discover, \
                mock.patch.object(reddit_keyless.reddit_arctic, "fetch_scores", return_value={}), \
                redirect_stderr(io.StringIO()):
            posts = reddit_keyless._discover(
                "Claude Code", "quick", None, ["ClaudeCode"], "2026-11-04", "2026-12-04"
            )
        return posts, discover

    def test_archive_lane_runs_only_when_reddit_serves_nothing(self) -> None:
        archived = [{
            "title": "t", "url": "https://www.reddit.com/r/ClaudeCode/comments/a1/",
            "engagement": {"score": 5}, "metadata": {"backend": "arctic-shift"},
        }]
        posts, discover = self._discover([], [], archived)
        discover.assert_called_once()
        self.assertEqual(len(posts), 1)
        self.assertTrue(posts[0]["dedicated"])

        live = [{
            "title": "live", "url": "https://www.reddit.com/r/ClaudeCode/comments/b2/",
            "score": 3, "num_comments": 1, "engagement": {"score": 3}, "metadata": {"post_id": "b2"},
        }]
        posts, discover = self._discover(live, [], archived)
        discover.assert_not_called()
        self.assertEqual([p["title"] for p in posts], ["live"])

    def test_refusal_is_reported_on_stderr_with_status(self) -> None:
        err = io.StringIO()
        with mock.patch.object(reddit_keyless.reddit_listing, "fetch_listings",
                               side_effect=lambda *a, **k: reddit_health.record_failure(
                                   "https://www.reddit.com/svc/shreddit/community-more-posts/top/?name=x",
                                   http.HTTPError("HTTP 403: Blocked", 403)) or []), \
                mock.patch.object(reddit_keyless.reddit_rss, "search_rss", return_value=[]), \
                mock.patch.object(reddit_keyless.reddit_arctic, "discover", return_value=[]), \
                mock.patch.object(reddit_keyless.reddit_arctic, "fetch_scores", return_value={}), \
                redirect_stderr(err):
            reddit_keyless._discover("Claude Code", "quick", None, ["ClaudeCode"], "2026-11-04", "2026-12-04")
        self.assertIn("refused", err.getvalue())
        self.assertIn("listing HTTP 403", err.getvalue())

    def test_keyless_fetch_records_the_failure_status(self) -> None:
        refusal = http.HTTPError("HTTP 403: Blocked", 403)
        with mock.patch.object(http, "get_text_checked", return_value=(None, refusal)), \
                mock.patch.object(http.REDDIT_KEYLESS_LIMITER, "acquire"):
            self.assertIsNone(http.reddit_keyless_get_text("https://www.reddit.com/r/x/top.rss"))
        self.assertEqual(reddit_health.refusals_by_lane(), {"rss": {"status": 403, "count": 1}})


class DoctorObservationTest(unittest.TestCase):
    def _resolve(self, observation: dict | None):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "reddit-lanes.json"
            if observation is not None:
                path.write_text(json.dumps(observation), encoding="utf-8")
            with mock.patch.object(reddit_health, "observation_path", return_value=path):
                return backends.resolve("reddit", {})

    @staticmethod
    def _observation(refused: dict, archive_posts: int) -> dict:
        return {
            "schema": reddit_health.OBSERVATION_SCHEMA,
            "observed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "refused": refused,
            "reddit_posts": 0,
            "archive_posts": archive_posts,
        }

    def test_refused_reddit_served_by_archive_is_degraded_with_archive_active(self) -> None:
        resolution = self._resolve(self._observation({"listing": {"status": 403, "count": 3}}, 10))
        self.assertEqual(resolution.tier, backends.TIER_WARN)
        self.assertEqual(resolution.active_backend, "arctic-shift")
        self.assertIn("HTTP 403", resolution.conditional)

    def test_refused_reddit_without_archive_posts_is_degraded_without_active_backend(self) -> None:
        resolution = self._resolve(self._observation({"rss": {"status": 429, "count": 1}}, 0))
        self.assertEqual(resolution.tier, backends.TIER_WARN)
        self.assertIsNone(resolution.active_backend)

    def test_no_observation_or_clean_run_stays_ok(self) -> None:
        self.assertEqual(self._resolve(None).tier, backends.TIER_OK)
        self.assertEqual(self._resolve(self._observation({}, 0)).tier, backends.TIER_OK)

    def test_stale_observation_is_ignored(self) -> None:
        stale = self._observation({"rss": {"status": 403, "count": 1}}, 4)
        stale["observed_at"] = "2020-01-01T00:00:00+00:00"
        self.assertEqual(self._resolve(stale).tier, backends.TIER_OK)


if __name__ == "__main__":
    unittest.main()
