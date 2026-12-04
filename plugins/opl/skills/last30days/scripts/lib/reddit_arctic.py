"""Arctic-shift score resolver -- post upvote counts by id, keyless and free.

``search.json`` and ``/comments/{id}.json`` are 403 keyless, and ``search.rss``
(used for discovery) carries titles but NO score; the shreddit listing partials
score only posts that appear in a pulled listing. For a thread found only via
global RSS search in a broad sub, the free score comes from arctic-shift
(https://arctic-shift.photon-reddit.com), a public Reddit archive whose
``/api/posts/ids`` returns the post object (score, num_comments, title) for a
batch of base36 post ids. Scores are point-in-time snapshots -- slightly stale vs
live, which is fine for ranking and display.

The same archive also serves discovery (:func:`discover`): when Reddit's own
endpoints refuse this client, ``/api/posts/search`` pages a dedicated
subreddit's recent posts, which are then filtered and ranked locally.

Best-effort, never raises. On rate-limit (HTTP 422 "slow down"), error, or an
unreachable host it returns ``{}`` so the caller shows the thread without a point
count rather than failing the Reddit source.
"""

import sys
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from . import http
from .relevance import PreparedQuery, token_overlap_relevance

API = "https://arctic-shift.photon-reddit.com/api/posts/ids"
BATCH = 50          # ids per request
TIMEOUT = 15
MAX_BATCHES = 3     # cap total requests per run (bounds latency + rate-limit risk)
PACE_SECONDS = 0.4  # gap between batches; arctic-shift answers 422 "slow down"
CACHE_MAX = 4096    # hard size bound so the in-run memo can never grow unbounded
# In-run memo: base36 id -> {score, num_comments}. Module-level so repeated
# fetch_scores calls within one `/last30days` run (e.g. across subqueries) reuse
# results, but capped at CACHE_MAX entries (never reached in a normal CLI run).
# Tests clear it via reddit_arctic._cache.clear().
_cache: Dict[str, Dict[str, int]] = {}


def _log(msg: str) -> None:
    sys.stderr.write(f"[ArcticShift] {msg}\n")
    sys.stderr.flush()


def fetch_scores(post_ids: List[str]) -> Dict[str, Dict[str, int]]:
    """Return ``{base36_post_id: {"score", "num_comments"}}`` for the given ids.

    Batched, paced, in-run cached, and never raises. Ids that fail or are absent
    from the archive are simply missing from the result (caller degrades to no
    point count for those threads).
    """
    out: Dict[str, Dict[str, int]] = {}
    todo: List[str] = []
    for pid in post_ids:
        if not pid:
            continue
        if pid in _cache:
            out[pid] = _cache[pid]
        elif pid not in todo:
            todo.append(pid)

    batches = [todo[i:i + BATCH] for i in range(0, len(todo), BATCH)][:MAX_BATCHES]
    for n, batch in enumerate(batches):
        if n:
            time.sleep(PACE_SECONDS)
        try:
            data = http.get(
                f"{API}?ids={','.join(batch)}",
                headers={"User-Agent": http.BROWSER_USER_AGENT},
                timeout=TIMEOUT,
            )
        except Exception as e:  # network error / non-200 -- degrade, never raise
            _log(f"lookup failed ({e}); {len(batch)} ids left unscored")
            break
        rows = (data or {}).get("data")
        if not isinstance(rows, list):
            # arctic-shift returns {"error": "..."} on rate-limit / bad request.
            _log(f"unexpected response (rate-limited?): {str(data)[:80]}")
            break
        for row in rows:
            if not isinstance(row, dict):
                continue
            rid = str(row.get("id") or "").removeprefix("t3_")
            if not rid:
                continue
            try:
                entry = {
                    "score": int(row.get("score") or 0),
                    "num_comments": int(row.get("num_comments") or 0),
                }
            except (TypeError, ValueError):
                continue
            if len(_cache) < CACHE_MAX:
                _cache[rid] = entry
            out[rid] = entry
    return out


# ---------------------------------------------------------------------------
# Discovery: page a subreddit's recent posts, filter and rank them locally.
# ---------------------------------------------------------------------------

SEARCH_API = "https://arctic-shift.photon-reddit.com/api/posts/search"
SEARCH_FIELDS = "id,title,score,num_comments,created_utc,subreddit,link_flair_text"
PAGE_LIMIT = 100             # the archive's maximum page size
DISCOVER_PACE_SECONDS = 2.5  # polite gap between page requests
# Back-off waits after an HTTP 422 ("slow down") or 429. One wait per entry; a
# further refusal after the last wait ends the run's archive discovery.
BACKOFF_SECONDS = (10.0, 30.0)
# Total page requests (retries included) per run, by depth, shared by all subs.
MAX_DISCOVER_REQUESTS = {"quick": 4, "default": 8, "deep": 16}
DISCOVER_RESULT_LIMITS = {"quick": 10, "default": 25, "deep": 50}
BACKEND = "arctic-shift"
# Not a browser User-Agent: the archive is a public service that asks to be
# paced, not impersonated.
DISCOVER_HEADERS = {"User-Agent": http.USER_AGENT}


def _epoch(date_text: str) -> Optional[float]:
    try:
        return datetime.strptime(date_text, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    except (TypeError, ValueError):
        return None


def _post_from_row(row: Dict[str, Any], prepared: PreparedQuery) -> Optional[Dict[str, Any]]:
    pid = str(row.get("id") or "").removeprefix("t3_")
    title = str(row.get("title") or "").strip()
    sub = str(row.get("subreddit") or "")
    if not (pid and title and sub):
        return None
    try:
        score = int(row.get("score") or 0)
        num_comments = int(row.get("num_comments") or 0)
        created = float(row.get("created_utc"))
    except (TypeError, ValueError):
        return None
    flair = str(row.get("link_flair_text") or "")
    return {
        "id": "",
        "title": title,
        "url": f"https://www.reddit.com/r/{sub}/comments/{pid}/",
        "score": score,
        "num_comments": num_comments,
        "subreddit": sub,
        "created_utc": created,
        "author": "",
        "selftext": "",
        "date": datetime.fromtimestamp(created, timezone.utc).date().isoformat(),
        "engagement": {"score": score, "num_comments": num_comments, "upvote_ratio": None},
        "relevance": round(token_overlap_relevance(prepared, f"{title} {flair}".strip()), 3),
        "why_relevant": "Reddit archive (arctic-shift snapshot)",
        "metadata": {
            "post_id": pid,
            "backend": BACKEND,
            "score_snapshot": True,
            "flair": flair,
        },
    }


class _Budget:
    """Request cap, pacing and back-off shared by every subreddit in a run."""

    def __init__(self, max_requests: int):
        self.remaining = max_requests
        self.backoffs = list(BACKOFF_SECONDS)
        self.exhausted = False
        self._made_any = False

    def fetch_page(self, params: Dict[str, Any]) -> Optional[List[Dict[str, Any]]]:
        """One paced page request; ``None`` means stop (cap, refusal, error)."""
        while self.remaining > 0 and not self.exhausted:
            if self._made_any:
                time.sleep(DISCOVER_PACE_SECONDS)
            self._made_any = True
            self.remaining -= 1
            try:
                data = http.get(
                    SEARCH_API, headers=dict(DISCOVER_HEADERS), params=params,
                    timeout=TIMEOUT, retries=1, max_429_retries=1,
                )
            except http.HTTPError as e:
                if e.status_code in (422, 429):
                    if not self.backoffs:
                        _log(f"archive still refusing (HTTP {e.status_code}); stopping discovery")
                        self.exhausted = True
                        return None
                    wait = self.backoffs.pop(0)
                    _log(f"archive asked to slow down (HTTP {e.status_code}); waiting {wait:g}s")
                    time.sleep(wait)
                    continue
                _log(f"archive search failed ({e}); stopping discovery")
                self.exhausted = True
                return None
            except Exception as e:  # never raise out of discovery
                _log(f"archive search failed ({type(e).__name__}: {e}); stopping discovery")
                self.exhausted = True
                return None
            rows = (data or {}).get("data")
            if not isinstance(rows, list):
                _log(f"unexpected archive response: {str(data)[:80]}")
                self.exhausted = True
                return None
            return [r for r in rows if isinstance(r, dict)]
        return None


def discover(
    subreddits: List[str],
    topic: str,
    from_date: str,
    to_date: str,
    depth: str = "default",
) -> List[Dict[str, Any]]:
    """Recent posts from ``subreddits`` that match ``topic``, via the archive.

    Pages ``/api/posts/search`` newest-first back to ``from_date`` under a
    per-run request cap, then keeps the posts whose title overlaps the topic
    (the archive's own ``title=`` filter times out, so matching is local) and
    ranks them by relevance, then score. Scores are archive snapshots. Never
    raises; returns ``[]`` when the archive is unreachable or nothing matches.
    """
    subs = [s.removeprefix("r/").strip() for s in subreddits or []]
    subs = [s for s in subs if s]
    if not subs:
        return []
    budget = _Budget(MAX_DISCOVER_REQUESTS.get(depth, MAX_DISCOVER_REQUESTS["default"]))
    per_sub = max(1, budget.remaining // len(subs))
    prepared = PreparedQuery(topic)
    after = _epoch(from_date)
    until = _epoch(to_date)
    seen: set = set()
    scanned = 0
    matched: List[Dict[str, Any]] = []

    for sub in subs:
        before: Optional[int] = None
        for _ in range(per_sub):
            params: Dict[str, Any] = {
                "subreddit": sub, "limit": PAGE_LIMIT, "sort": "desc",
                "after": from_date, "fields": SEARCH_FIELDS,
            }
            if before is not None:
                params["before"] = before
            rows = budget.fetch_page(params)
            if not rows:
                break
            oldest = None
            for row in rows:
                created = row.get("created_utc")
                if isinstance(created, (int, float)):
                    oldest = created if oldest is None else min(oldest, created)
                post = _post_from_row(row, prepared)
                if post is None or post["url"] in seen:
                    continue
                seen.add(post["url"])
                scanned += 1
                if until is not None and post["created_utc"] > until + 86400:
                    continue
                if post["relevance"] > 0:
                    matched.append(post)
            if len(rows) < PAGE_LIMIT or oldest is None:
                break
            if after is not None and oldest <= after:
                break
            if before is not None and oldest >= before:
                break  # no progress; never loop on a stuck cursor
            before = int(oldest)
        if budget.exhausted:
            break

    matched.sort(key=lambda p: (p["relevance"], p["score"]), reverse=True)
    limit = DISCOVER_RESULT_LIMITS.get(depth, DISCOVER_RESULT_LIMITS["default"])
    _log(f"discovery: scanned {scanned} posts from {subs}, {len(matched)} matched the topic")
    return matched[:limit]
