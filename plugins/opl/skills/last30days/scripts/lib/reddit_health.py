"""What Reddit's endpoints did to this run's requests, and what doctor may say.

Reddit's keyless endpoints (RSS, shreddit listing partials, shreddit comment
partials) can refuse a machine outright. Each lane returns ``[]`` on failure so
the pipeline keeps going, which used to make a refused run look like "no
posts". This module keeps the evidence:

- an in-process ledger of failed Reddit requests (status + lane), filled by
  ``http.reddit_keyless_get_text`` and read by ``reddit_keyless`` to print the
  refusal on stderr;
- a small observation file, written at the end of a Reddit run, that the
  network-free ``doctor`` reads to describe the real situation (refused, and
  whether the arctic-shift archive answered instead).

The engine only reports a refusal. It never retries around one or disguises
its requests.
"""

from __future__ import annotations

import datetime
import json
import os
import threading
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import env

OBSERVATION_SCHEMA = "last30days-reddit-lanes"
OBSERVATION_FILENAME = "reddit-lanes.json"
OBSERVATION_MAX_AGE_SECONDS = 24 * 3600
# Statuses that mean "the site declined this client" rather than "no such page".
REFUSAL_STATUSES = frozenset({401, 403, 429, 451})
ARCHIVE_BACKEND = "arctic-shift"

_lock = threading.Lock()
_failures: List[Dict[str, Any]] = []


def lane_for(url: str) -> str:
    """Name the Reddit lane a request URL belongs to."""
    if "/svc/shreddit/community-more-posts" in url:
        return "listing"
    if "/svc/shreddit/" in url:
        return "shreddit"
    if ".rss" in url:
        return "rss"
    return "reddit"


def record_failure(url: str, error: Any) -> None:
    """Remember one failed Reddit request (never raises)."""
    status = getattr(error, "status_code", None)
    entry = {
        "lane": lane_for(url),
        "status": status,
        "refused": status in REFUSAL_STATUSES,
        "error": str(error)[:120],
    }
    with _lock:
        _failures.append(entry)


def reset() -> None:
    with _lock:
        _failures.clear()


def failures() -> List[Dict[str, Any]]:
    with _lock:
        return [dict(f) for f in _failures]


def _label(entry: Dict[str, Any]) -> str:
    return f"HTTP {entry['status']}" if entry["status"] else "network error"


def count() -> int:
    """How many failures are recorded so far (a cursor for ``since=``)."""
    with _lock:
        return len(_failures)


def refusals_by_lane(since: int = 0) -> Dict[str, Dict[str, Any]]:
    """``{lane: {"status": most common refusal status, "count": n}}``."""
    by_lane: Dict[str, Counter] = {}
    for f in failures()[since:]:
        if f["refused"]:
            by_lane.setdefault(f["lane"], Counter())[f["status"]] += 1
    return {
        lane: {"status": counts.most_common(1)[0][0], "count": sum(counts.values())}
        for lane, counts in by_lane.items()
    }


def summary_line(since: int = 0) -> Optional[str]:
    """One stderr line naming every failed Reddit request class, or None.

    ``since`` is a :func:`count` cursor, so a caller reports only the failures
    its own lanes caused.
    """
    items = failures()[since:]
    if not items:
        return None
    counts = Counter((f["lane"], _label(f), f["refused"]) for f in items)
    parts = [f"{lane} {label} x{n}" for (lane, label, _), n in sorted(counts.items())]
    refused = sum(1 for f in items if f["refused"])
    verb = f"refused {refused} of {len(items)} requests" if refused else f"failed {len(items)} requests"
    return f"Reddit {verb} ({'; '.join(parts)}). Not retrying around it."


# ---------------------------------------------------------------------------
# Observation file read by doctor
# ---------------------------------------------------------------------------

def observation_path() -> Optional[Path]:
    return env.CONFIG_DIR / OBSERVATION_FILENAME if env.CONFIG_DIR else None


def save_observation(*, reddit_posts: int, archive_posts: int) -> None:
    """Write what this run saw, for doctor. Best-effort, never raises."""
    path = observation_path()
    if not path:
        return
    payload = {
        "schema": OBSERVATION_SCHEMA,
        "observed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "refused": refusals_by_lane(),
        "reddit_posts": reddit_posts,
        "archive_posts": archive_posts,
    }
    try:
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
    except OSError:
        pass  # diagnostics only; a read-only config dir must not fail a run


def load_observation() -> Optional[Dict[str, Any]]:
    """The last run's observation if it is recent and well-formed, else None."""
    path = observation_path()
    if not path or not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict) or payload.get("schema") != OBSERVATION_SCHEMA:
        return None
    if not isinstance(payload.get("refused"), dict):
        return None
    if not env.is_timestamp_fresh(payload.get("observed_at"), OBSERVATION_MAX_AGE_SECONDS):
        return None
    return payload


def fingerprint() -> str:
    """Stable token for doctor's cache key: changes when the observation does."""
    obs = load_observation()
    return str(obs.get("observed_at")) if obs else ""
