"""Route notifications to the enrolled host and group outstanding chat messages."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys

from inbox import InboxError, now


def register(db, thread, host):
    if host not in ("codex", "claude", "antigravity"):
        raise InboxError("unknown agent host")
    db.execute("INSERT OR REPLACE INTO meta VALUES (?,?)", ("host/" + thread, host))


def host_for(db, thread):
    row = db.execute("SELECT value FROM meta WHERE key=?", ("host/" + thread,)).fetchone()
    return row[0] if row else None


def queue(host, thread, message):
    status = {"thread": thread, "at": now()}
    if host != "codex":
        reason = ("Claude receives this at its next hook." if host == "claude" else
                  "Antigravity receives this at its next hook." if host == "antigravity" else
                  "Waiting for this session's next hook or init to identify its host.")
        return dict(status, state="deferred", detail=reason)
    helper = Path(__file__).resolve().parents[2] / "long-command-wakeup" / "scripts"
    if str(helper) not in sys.path:
        sys.path.insert(0, str(helper))
    try:
        from run_and_wake import subprocess_argv
        argv = [os.environ.get("CODEX_BIN", "codex"), "queue", "--thread", thread, "--resume", "--message", message]
        result = subprocess.run(subprocess_argv(argv), stdin=subprocess.DEVNULL, capture_output=True,
                                text=True, timeout=15, check=False)
        return dict(status, state="accepted" if result.returncode == 0 else "failed",
                    warning=bool(result.stderr.strip()) and result.returncode == 0,
                    exit_code=result.returncode, detail=(result.stderr or result.stdout)[-2000:])
    except subprocess.TimeoutExpired:
        return dict(status, state="unknown", detail="Queue timed out. Check the session before retrying.")
    except (OSError, ImportError, ValueError) as error:
        return dict(status, state="failed", detail=str(error))


def status(db, thread):
    import conversation
    unread = conversation.unread(db, thread)
    if not unread:
        return {"state": "idle"}
    row = db.execute("SELECT value FROM meta WHERE key=?", ("wake/" + thread,)).fetchone()
    previous = json.loads(row[0]) if row else {}
    if previous.get("first") == unread[0]:
        return previous
    return {"state": "not_requested", "first": unread[0]}


def wake(inbox, thread, *, retry=False):
    key = "wake/" + thread
    with inbox.transaction() as db:
        inbox.owner(db, thread)
        previous = status(db, thread)
        if previous["state"] == "idle" or (previous["state"] != "not_requested" and not retry):
            return previous
        host = host_for(db, thread)
        attempt = dict(state="attempting", first=previous["first"], at=now())
        encoded = json.dumps(attempt)
        db.execute("INSERT OR REPLACE INTO meta VALUES (?,?)", (key, encoded))
    message = (f"New human messages in {json.dumps(str(inbox.root))}. Use $opl:human-collaboration "
               "receive in this session. Read the ordered messages and their original context, "
               "respond through chat, and drain again before finishing.")
    result = dict(queue(host, thread, message), first=attempt["first"])
    with inbox.transaction() as db:
        db.execute("UPDATE meta SET value=? WHERE key=? AND value=?", (json.dumps(result), key, encoded))
    return result
