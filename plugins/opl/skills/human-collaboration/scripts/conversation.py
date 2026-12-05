"""Versioned conversations for enrolled inbox sessions."""
from __future__ import annotations

from bisect import bisect_left, bisect_right
import json
import re
import sqlite3
import uuid

from inbox import Conflict, Inbox, InboxError, atomic_write, digest, now, number, text


AGENT_OPS = frozenset({"say", "publish", "revise", "withdraw", "address"})
HUMAN_OPS = frozenset({"send", "ack", "answer", "read", "unread", "catchup"})
MAX_SEQ = (1 << 53) - 1
CONTEXT_REFERENCES = 24
PREVIEW_LENGTH = 220
SENTENCE_BREAK = re.compile(r"(?P<ending>[.!?]+[\"'’”»)]*)[ \t]+|(?:\r?\n)+")
ABBREVIATED_END = re.compile(r"(?:\b(?:mr|mrs|ms|dr|prof|sr|jr|st|mt|vs|etc|fig|no)|\b[A-Za-z])\.$", re.IGNORECASE)


def ensure(db: sqlite3.Connection) -> None:
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='conversation_progress'").fetchone():
        return
    db.execute("""
        CREATE TABLE conversation_events (
            seq INTEGER PRIMARY KEY, thread TEXT NOT NULL REFERENCES sessions(thread),
            at TEXT NOT NULL, actor TEXT NOT NULL, op TEXT NOT NULL, data TEXT NOT NULL,
            item TEXT, revision INTEGER, request_id TEXT, request_digest TEXT,
            UNIQUE(thread, actor, request_id)
        )
    """)
    db.execute("CREATE INDEX conversation_thread_events ON conversation_events(thread, seq)")
    db.execute("CREATE INDEX conversation_incoming ON conversation_events(thread, seq) WHERE op IN ('send','answer')")
    db.execute("""
        CREATE UNIQUE INDEX conversation_versions
        ON conversation_events(thread, item, revision)
        WHERE op IN ('publish','revise')
    """)
    db.execute("""
        CREATE TABLE conversation_items (
            thread TEXT NOT NULL REFERENCES sessions(thread), item TEXT NOT NULL,
            version INTEGER NOT NULL REFERENCES conversation_events(seq), marks TEXT NOT NULL,
            PRIMARY KEY(thread, item)
        )
    """)
    db.execute("""
        CREATE TABLE conversation_progress (
            thread TEXT PRIMARY KEY REFERENCES sessions(thread),
            retrieved INTEGER NOT NULL DEFAULT 0, addressed INTEGER NOT NULL DEFAULT 0,
            caught_up INTEGER NOT NULL DEFAULT 0
        )
    """)


def packed(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def event(row: sqlite3.Row) -> dict:
    return {**json.loads(row["data"]), **{key: row[key] for key in ("seq", "at", "actor", "op")}}


def append(db: sqlite3.Connection, thread: str, actor: str, op: str, data: dict,
           request_id: str | None = None, request_digest: str | None = None) -> dict:
    stamp = now()
    row = db.execute("""
        INSERT INTO conversation_events(thread,at,actor,op,data,item,revision,request_id,request_digest)
        VALUES (?,?,?,?,?,?,?,?,?)
    """, (thread, stamp, actor, op, packed(data), data.get("id"), data.get("revision"), request_id, request_digest))
    return {**data, "seq": row.lastrowid, "at": stamp, "actor": actor, "op": op}


def progress(db: sqlite3.Connection, thread: str) -> dict:
    row = db.execute("SELECT retrieved,addressed,caught_up FROM conversation_progress WHERE thread=?", (thread,)).fetchone()
    return dict(row) if row else {"retrieved": 0, "addressed": 0, "caught_up": 0}


def advance(db: sqlite3.Connection, thread: str, **changes: int) -> None:
    value = {**progress(db, thread), **changes}
    db.execute("""
        INSERT INTO conversation_progress(thread,retrieved,addressed,caught_up) VALUES (?,?,?,?)
        ON CONFLICT(thread) DO UPDATE SET
            retrieved=excluded.retrieved,addressed=excluded.addressed,caught_up=excluded.caught_up
    """, (thread, value["retrieved"], value["addressed"], value["caught_up"]))


def latest(db: sqlite3.Connection, thread: str) -> tuple[int, str]:
    row = db.execute("SELECT seq,at FROM conversation_events WHERE thread=? ORDER BY seq DESC LIMIT 1", (thread,)).fetchone()
    return (row["seq"], row["at"]) if row else (0, "")


def cursor(db: sqlite3.Connection, thread: str, value: object, field: str, maximum: int = MAX_SEQ) -> int:
    value = number(value, field, 0, maximum)
    if value and not db.execute("SELECT 1 FROM conversation_events WHERE thread=? AND seq=?", (thread, value)).fetchone():
        raise InboxError(f"{field} is not an event in this conversation")
    return value


def incoming(db: sqlite3.Connection, thread: str, after: int) -> sqlite3.Cursor:
    return db.execute("""
        SELECT * FROM conversation_events
        WHERE thread=? AND seq>? AND op IN ('send','answer')
        ORDER BY seq
    """, (thread, after))


def pending(db: sqlite3.Connection, thread: str) -> list[int]:
    ensure(db)
    return [row["seq"] for row in incoming(db, thread, progress(db, thread)["addressed"])]


def unread(db: sqlite3.Connection, thread: str) -> list[int]:
    ensure(db)
    return [row["seq"] for row in incoming(db, thread, progress(db, thread)["retrieved"])]


def summary(inbox: Inbox, db: sqlite3.Connection, thread: str) -> dict:
    ensure(db)
    seq, _ = latest(db, thread)
    activity = db.execute("""
        SELECT at FROM conversation_events
        WHERE thread=? AND op NOT IN ('retrieved','address','catchup')
        ORDER BY seq DESC LIMIT 1
    """, (thread,)).fetchone()
    count = db.execute("SELECT count(*) FROM conversation_items WHERE thread=?", (thread,)).fetchone()[0]
    state = progress(db, thread)
    pending_count = db.execute("""
        SELECT count(*) FROM conversation_events WHERE thread=? AND seq>? AND op IN ('send','answer')
    """, (thread, state["addressed"])).fetchone()[0]
    changed = db.execute("""
        SELECT 1 FROM conversation_events WHERE thread=? AND seq>? AND op IN ('publish','revise','withdraw','answer','say')
        LIMIT 1
    """, (thread, state["caught_up"])).fetchone() is not None
    return {"cursor": seq, "caught_up": state["caught_up"], "count": count,
            "updated": activity["at"] if activity else "", "pending": pending_count, "changed": changed}


def items(db: sqlite3.Connection, thread: str) -> list[dict]:
    return [{**json.loads(row["data"]), "seq": row["seq"], "marks": json.loads(row["marks"])}
            for row in db.execute("""
                SELECT e.seq,e.data,i.marks FROM conversation_items i
                JOIN conversation_events e ON e.seq=i.version
                WHERE i.thread=? ORDER BY e.seq
            """, (thread,))]


def current(db: sqlite3.Connection, thread: str, item: str, revision: int | None = None) -> dict:
    row = db.execute("""
        SELECT e.seq,e.data,e.revision,i.marks FROM conversation_items i
        JOIN conversation_events e ON e.seq=i.version
        WHERE i.thread=? AND i.item=?
    """, (thread, item)).fetchone()
    if not row or (revision is not None and row["revision"] != revision):
        raise Conflict("This item changed. Review its current version before acting.")
    return {**json.loads(row["data"]), "seq": row["seq"], "marks": json.loads(row["marks"])}


def version(db: sqlite3.Connection, thread: str, item: str, revision: int) -> dict:
    if match := re.fullmatch(r"message:([1-9][0-9]{0,15})", item):
        row = db.execute("""
            SELECT * FROM conversation_events WHERE thread=? AND seq=? AND op='say'
        """, (thread, int(match[1]))).fetchone() if revision == 1 else None
    else:
        row = db.execute("""
            SELECT * FROM conversation_events WHERE thread=? AND item=? AND revision=? AND op IN ('publish','revise')
        """, (thread, item, revision)).fetchone()
    if not row:
        raise InboxError("unknown item version in this conversation")
    return event(row)


def snapshot(inbox: Inbox, thread: str, after: int = 0) -> dict:
    with inbox.transaction() as db:
        inbox.owner(db, thread)
        ensure(db)
        seq, _ = latest(db, thread)
        after = cursor(db, thread, after, "after", seq)
        return {"cursor": seq, **progress(db, thread), "current": items(db, thread),
                "events": [event(row) for row in db.execute(
                    "SELECT * FROM conversation_events WHERE thread=? AND seq>? ORDER BY seq", (thread, after))]}


def target(data: dict) -> tuple[str, int]:
    return text(data.get("id"), "item ID", limit=100), number(data.get("revision"), "revision", 1, MAX_SEQ)


def values(value: object, field: str, maximum: int) -> list:
    if not isinstance(value, list) or len(value) > maximum:
        raise InboxError(f"{field} must be an array of up to {maximum} entries")
    return value


def mapping(value: object, field: str) -> dict:
    if not isinstance(value, dict):
        raise InboxError(f"{field} must be an object")
    return value


def utf16_length(value: str) -> int:
    return len(value.encode("utf-16-le")) // 2


def selection(body: str, data: dict, *, whole: bool = False) -> dict:
    start, end = data.get("start"), data.get("end")
    quote = data.get("quote")
    if whole and start is None and end is None:
        if quote is not None and quote != body:
            raise InboxError("quote does not match its saved source")
        return {"start": None, "end": None, "quote": body}
    encoded = body.encode("utf-16-le")
    length = len(encoded) // 2
    start = number(start, "selection start", 0, length)
    end = number(end, "selection end", start + 1, length)
    try:
        exact = encoded[start * 2:end * 2].decode("utf-16-le")
    except UnicodeDecodeError as error:
        raise InboxError("selection splits a Unicode character") from error
    if quote != exact:
        raise InboxError("quote does not match its saved source")
    before = encoded[:start * 2].decode("utf-16-le")
    after = encoded[end * 2:].decode("utf-16-le")
    return {"start": start, "end": end, "quote": exact, "prefix": before[-32:], "suffix": after[:32]}


def sentence_boundaries(body: str) -> tuple[list[int], list[int]]:
    starts, ends = [0], []
    for separator in SENTENCE_BREAK.finditer(body):
        if separator["ending"] == "." and ABBREVIATED_END.search(body[max(0, separator.start() - 8):separator.end("ending")]):
            continue
        ends.append(separator.end("ending") if separator["ending"] else separator.start())
        starts.append(separator.end())
    ends.append(len(body))
    return starts, ends


def unique_span(body: str, starts: list[int], ends: set[int], context: str) -> int | None:
    found = None
    for start in starts:
        if start + len(context) in ends and body.startswith(context, start):
            if found is not None:
                return None
            found = start
    return found


def carry_marks(marks: list[dict], previous: str, body: str) -> list[dict]:
    if previous == body:
        return marks
    if not marks:
        return []
    encoded = previous.encode("utf-16-le")
    old_starts, old_ends = sentence_boundaries(previous)
    new_starts, new_ends = sentence_boundaries(body)
    old_end_set, new_end_set = set(old_ends), set(new_ends)
    result = []
    for mark in marks:
        start = len(encoded[:mark["start"] * 2].decode("utf-16-le"))
        end = len(encoded[:mark["end"] * 2].decode("utf-16-le"))
        context_start = old_starts[bisect_right(old_starts, start) - 1]
        context_end = old_ends[bisect_left(old_ends, end)]
        context = previous[context_start:context_end]
        if unique_span(previous, old_starts, old_end_set, context) != context_start:
            continue
        destination = unique_span(body, new_starts, new_end_set, context)
        if destination is not None:
            offset = destination - context_start
            result.append({**mark, "start": utf16_length(body[:start + offset]), "end": utf16_length(body[:end + offset])})
    return result


def set_marks(db: sqlite3.Connection, thread: str, item: str, marks: list[dict]) -> None:
    db.execute("UPDATE conversation_items SET marks=? WHERE thread=? AND item=?", (packed(marks), thread, item))


def apply_mark(marks: list[dict], start: int, end: int, kind: str) -> list[dict]:
    result = []
    for mark in marks:
        if mark["end"] <= start or mark["start"] >= end or (kind == "read" and mark["kind"] == "reply"):
            result.append(mark)
        else:
            if mark["start"] < start:
                result.append({**mark, "end": start})
            if mark["end"] > end:
                result.append({**mark, "start": end})
    if kind != "unread":
        result.append({"start": start, "end": end, "kind": kind})
    return sorted(result, key=lambda mark: (mark["start"], mark["end"], mark["kind"]))


def update_note_mark(db: sqlite3.Connection, thread: str, note: dict, source: dict) -> None:
    if note["id"].startswith("message:"):
        return
    try:
        live = current(db, thread, note["id"])
    except Conflict:
        return
    whole = note["start"] is None
    mark = {"start": 0 if whole else note["start"],
            "end": utf16_length(source["body"]) if whole else note["end"], "kind": "reply"}
    if matched := carry_marks([mark], source["body"], live["body"]):
        set_marks(db, thread, note["id"], apply_mark(live["marks"], **matched[0]))


def notes(db: sqlite3.Connection, thread: str, raw: object, shown: int) -> list[dict]:
    result = []
    for value in values(raw, "notes", 100):
        value = mapping(value, "note")
        item, revision = target(value)
        source = version(db, thread, item, revision)
        if source["seq"] > shown:
            raise InboxError("the annotation's source was not available at send")
        started = cursor(db, thread, value.get("started", shown), "annotation start", shown)
        if started < source["seq"]:
            raise InboxError("the annotation's source was not available when the reply began")
        note = {"id": item, "revision": revision, **selection(source["body"], value, whole=True),
                "body": text(value.get("body"), "annotation reply"), "started": started}
        update_note_mark(db, thread, note, source)
        result.append(note)
    return result


def current_at(db: sqlite3.Connection, thread: str, through: int) -> list[dict]:
    return [{"id": row["item"], "revision": row["revision"], "seq": row["seq"],
             "preview": preview(json.loads(row["data"])["body"])} for row in db.execute("""
        WITH history AS (
            SELECT item,revision,seq,op,data,
                   row_number() OVER (PARTITION BY item ORDER BY seq DESC) AS latest
            FROM conversation_events
            WHERE thread=? AND seq<=? AND op IN ('publish','revise','ack','answer','withdraw')
        )
        SELECT item,revision,seq,data FROM history
        WHERE latest=1 AND op IN ('publish','revise') ORDER BY seq
    """, (thread, through))]


def preview(body: str) -> str:
    return body if len(body) <= PREVIEW_LENGTH else body[:PREVIEW_LENGTH].rstrip() + "…"


def describe(row: sqlite3.Row) -> dict:
    entry = event(row)
    result = {key: row[key] for key in ("seq", "op", "item", "revision")}
    if body := entry.get("item", {}).get("body") or entry.get("body"):
        result["preview"] = preview(body)
    for field in ("answer", "quote"):
        if field in entry:
            result[field] = preview(entry[field])
    if entry.get("notes"):
        result["notes"] = [
            {"id": note["id"], "revision": note["revision"], "quote": preview(note["quote"]),
             "reply": preview(note["body"])}
            for note in entry["notes"][:CONTEXT_REFERENCES]
        ]
        result["omitted_notes"] = max(0, len(entry["notes"]) - CONTEXT_REFERENCES)
    return result


def recent_context(db: sqlite3.Connection, thread: str, before: int, ops: tuple[str, ...],
                   targets: set[str], *, after: int = 0, excluding: list[int] | None = None,
                   including: list[int] | None = None) -> tuple[list[dict], int]:
    action_set = ",".join("?" for _ in ops)
    where = f"""thread=? AND seq>? AND seq<=? AND op IN ({action_set})
        AND (op!='send' OR json_array_length(data,'$.notes')>0)
        AND seq NOT IN (SELECT value FROM json_each(?))"""
    params = (thread, after, before, *ops, packed(excluding or []))
    if including is not None:
        where += " AND seq IN (SELECT value FROM json_each(?))"
        params = (*params, packed(including))
    total = db.execute(f"SELECT count(*) FROM conversation_events WHERE {where}", params).fetchone()[0]
    query = f"SELECT * FROM conversation_events WHERE {where}"
    recent = db.execute(query + " ORDER BY seq DESC LIMIT ?", (*params, CONTEXT_REFERENCES)).fetchall()
    chosen = {row["seq"]: row for row in recent}
    if targets and len(recent) < total:
        related = db.execute(query + """
            AND seq < ? AND (
                item IN (SELECT value FROM json_each(?))
                OR (op='send' AND EXISTS (
                    SELECT 1 FROM json_each(data,'$.notes') note
                    WHERE json_extract(note.value,'$.id') IN (SELECT value FROM json_each(?))
                ))
            ) ORDER BY seq DESC LIMIT ?
        """, (*params, recent[-1]["seq"], packed(sorted(targets)), packed(sorted(targets)), CONTEXT_REFERENCES))
        chosen.update((row["seq"], row) for row in related)
    return [describe(chosen[seq]) for seq in sorted(chosen)], total - len(chosen)


def enrich(db: sqlite3.Connection, thread: str, entry: dict) -> dict:
    if "context" not in entry:
        return entry
    context = dict(entry["context"])
    shown, before = context["shown"], context["before"]
    targets = {note["id"] for note in entry.get("notes", [])}
    if "id" in entry:
        targets.add(entry["id"])
    omitted = {}

    def attach(name: str, references: list[dict]) -> None:
        recent = references[-CONTEXT_REFERENCES:]
        included = {ref["seq"] for ref in recent}
        targeted = [ref for ref in references if ref.get("id", ref.get("item")) in targets and ref["seq"] not in included]
        omitted[name] = len(references) - len(recent) - len(targeted)
        context[name] = targeted + recent

    for name, through in (("current_at_start", context["started"]), ("current_as_shown", shown),
                          ("current_on_server", before)):
        attach(name, current_at(db, thread, through))
    predecessors = context.pop("predecessors", [])
    engagement = ("ack", "answer", "read", "unread", "send")
    context["known_same_client_actions"], omitted["known_same_client_actions"] = recent_context(
        db, thread, before, engagement, targets, after=shown, including=predecessors)
    context["prior_engagement"], omitted["prior_engagement"] = recent_context(db, thread, shown, engagement, targets)
    context["prior_resolutions"], omitted["prior_resolutions"] = recent_context(db, thread, shown, ("ack", "answer"), targets)
    context["changes_after_shown"], omitted["changes_after_shown"] = recent_context(
        db, thread, before, ("publish", "revise", "withdraw", "say", *engagement), targets,
        after=shown, excluding=predecessors)
    context["omitted_references"] = {name: count for name, count in omitted.items() if count}
    return {**entry, "context": context}


def inspect(inbox: Inbox, thread: str, seq: int) -> dict:
    with inbox.transaction() as db:
        inbox.owner(db, thread)
        ensure(db)
        seq = number(seq, "event sequence", 1, MAX_SEQ)
        row = db.execute("SELECT * FROM conversation_events WHERE thread=? AND seq=?", (thread, seq)).fetchone()
        if not row:
            raise InboxError("unknown conversation event")
        return enrich(db, thread, event(row))


def agent_action(db: sqlite3.Connection, thread: str, op: str, data: dict, record) -> dict:
    if op == "say":
        return record(op, {"body": text(data.get("body"), "message")})
    if op == "address":
        state = progress(db, thread)
        through = cursor(db, thread, data.get("through"), "through", state["retrieved"])
        if through < state["addressed"]:
            raise Conflict("the agent has already addressed later messages")
        if not db.execute("""
            SELECT 1 FROM conversation_events WHERE thread=? AND seq=? AND op IN ('send','answer')
        """, (thread, through)).fetchone():
            raise InboxError("through must identify a retrieved incoming message")
        advance(db, thread, addressed=through)
        return record(op, {"through": through})
    previous = None
    if op != "publish":
        item, revision = target(data)
        previous = current(db, thread, item, revision)
        if op == "withdraw":
            db.execute("DELETE FROM conversation_items WHERE thread=? AND item=?", (thread, item))
            return record(op, {"id": item, "revision": revision, "item": previous})
    else:
        item, revision = str(uuid.uuid4()), 0
    body = text(data.get("body"), "item text")
    options = [text(option, "choice", limit=2000) for option in values(data.get("options", []), "choices", 20)]
    if (options and len(options) < 2) or len(set(options)) != len(options):
        raise InboxError("a question needs at least two distinct choices")
    recommended = data.get("recommended")
    if recommended is not None:
        number(recommended, "recommended choice", 0, len(options) - 1)
    marks = []
    if previous:
        if (body, options, recommended) == (previous["body"], previous["options"], previous["recommended"]):
            raise InboxError("revision must change the item text or choices")
        marks = carry_marks(previous["marks"], previous["body"], body)
    replaces = []
    if op == "publish":
        for replacement in values(data.get("replaces", []), "replaced items", 100):
            replaced, expected = target(mapping(replacement, "replaced item"))
            old = current(db, thread, replaced, expected)
            db.execute("DELETE FROM conversation_items WHERE thread=? AND item=?", (thread, replaced))
            record("withdraw", {"id": replaced, "revision": expected, "item": old, "replaced_by": item}, keyed=False)
            replaces.append({"id": replaced, "revision": expected})
    new = {"id": item, "revision": revision + 1, "body": body, "options": options, "recommended": recommended}
    if replaces:
        new["replaces"] = replaces
    saved = record(op, new)
    db.execute("""
        INSERT INTO conversation_items(thread,item,version,marks) VALUES (?,?,?,?)
        ON CONFLICT(thread,item) DO UPDATE SET version=excluded.version,marks=excluded.marks
    """, (thread, item, saved["seq"], packed(marks)))
    return saved


def human_action(db: sqlite3.Connection, thread: str, op: str, data: dict, record) -> dict:
    before, _ = latest(db, thread)
    shown = cursor(db, thread, data.get("shown", 0), "shown", before)
    started = cursor(db, thread, data.get("started", shown), "started", shown)
    perspective = {"shown": shown, "started": started}
    if op == "catchup":
        through = cursor(db, thread, data.get("through"), "through", shown)
        through = max(through, progress(db, thread)["caught_up"])
        advance(db, thread, caught_up=through)
        return record(op, {"through": through, **perspective})
    if op == "send":
        body = text(data.get("body", ""), "message", empty=True)
        references = notes(db, thread, data.get("notes", []), shown)
        if not (body.strip() or references):
            raise InboxError("write a message or add a reply")
        return record(op, {"body": body, "notes": references, **perspective,
                           "context": saved_context(db, thread, perspective, before, data)})
    item, revision = target(data)
    live = current(db, thread, item, revision)
    if live["seq"] > shown:
        raise InboxError("the item version was not available when you sent this")
    details = {"id": item, "revision": revision, **perspective}
    if op in {"read", "unread"}:
        anchor = selection(live["body"], data)
        set_marks(db, thread, item, apply_mark(live["marks"], anchor["start"], anchor["end"], op))
        return record(op, {**details, **anchor})
    if bool(live["options"]) != (op == "answer"):
        raise InboxError("choose an answer for a question or acknowledge information")
    if op == "answer":
        if data.get("choice") is not None:
            if data.get("body") not in (None, ""):
                raise InboxError("choose an option or send an Other answer")
            choice = number(data["choice"], "choice", 0, len(live["options"]) - 1)
            details.update(choice=choice, answer=live["options"][choice])
        else:
            body = text(data.get("body"), "Other answer")
            details.update(body=body, answer=body)
        details["context"] = saved_context(db, thread, perspective, before, data)
    db.execute("DELETE FROM conversation_items WHERE thread=? AND item=?", (thread, item))
    return record(op, {**details, "item": live})


def saved_context(db: sqlite3.Connection, thread: str, perspective: dict, before: int, data: dict) -> dict:
    request_ids = [text(value, "prior request ID", limit=200)
                   for value in values(data.get("predecessors", []), "prior requests", 1000)]
    predecessors = [row["seq"] for row in db.execute("""
        SELECT seq FROM conversation_events
        WHERE thread=? AND actor='human' AND seq>? AND seq<=?
        AND request_id IN (SELECT value FROM json_each(?)) ORDER BY seq
    """, (thread, perspective["shown"], before, packed(request_ids)))]
    return {**perspective, "before": before, "predecessors": predecessors}


def act(inbox: Inbox, thread: str, data: dict, *, agent: bool = False) -> dict:
    op = mapping(data, "conversation action").get("op")
    if not isinstance(op, str) or op not in (AGENT_OPS if agent else HUMAN_OPS):
        raise InboxError("unsupported conversation action for this sender")
    actor = "agent" if agent else "human"
    request_id = None
    if not agent or "request_id" in data:
        request_id = text(data.get("request_id"), "request ID", limit=200)
    request_digest = digest(packed(data)) if request_id else None
    with inbox.transaction() as db:
        inbox.owner(db, thread)
        ensure(db)
        if request_id:
            existing = db.execute("""
                SELECT * FROM conversation_events WHERE thread=? AND actor=? AND request_id=?
            """, (thread, actor, request_id)).fetchone()
            if existing:
                if existing["request_digest"] != request_digest:
                    raise Conflict("request ID already belongs to different content")
                return event(existing)

        def record(action: str, result: dict, *, keyed: bool = True) -> dict:
            return append(db, thread, actor, action, result,
                          request_id if keyed else None, request_digest if keyed else None)

        handler = agent_action if agent else human_action
        return handler(db, thread, op, data, record)


def receive(inbox: Inbox, thread: str) -> list[dict]:
    with inbox.transaction() as db:
        inbox.owner(db, thread)
        ensure(db)
        state = progress(db, thread)
        messages = [enrich(db, thread, event(row)) for row in incoming(db, thread, state["addressed"])]
        if messages and messages[-1]["seq"] > state["retrieved"]:
            through = messages[-1]["seq"]
            append(db, thread, "agent", "retrieved", {"through": through})
            advance(db, thread, retrieved=through)
        return messages


def choice_lines(item: dict) -> list[str]:
    return [f"{i + 1}. {choice}" + (" (Recommended)" if i == item.get("recommended") else "")
            for i, choice in enumerate(item.get("options", []))]


def refresh(inbox: Inbox) -> None:
    with inbox.transaction() as db:
        ensure(db)
        path = inbox.root / "CONVERSATION.md"
        heading = "# Conversations\n\nGenerated from the conversation store. Use the inbox to submit replies."
        if path.exists():
            with path.open(encoding="utf-8") as existing:
                if existing.read(len(heading)) != heading:
                    raise Conflict(f"Refusing to replace an unrecognized file. Preserve or move {path} before refresh.")
        lines = [heading]
        for session in db.execute("SELECT thread,title FROM sessions ORDER BY title,thread"):
            thread = session["thread"]
            state = progress(db, thread)
            lines.extend(("", f"## {session['title']}", "", f"Session `{thread}`", "",
                          f"Retrieved through {state['retrieved']}. Addressed through {state['addressed']}.",
                          "", "### Current"))
            for item in items(db, thread):
                lines.extend(("", f"**{item['id']} · Revision {item['revision']}**", "", item["body"]))
                lines.extend(choice_lines(item))
            lines.extend(("", "### History and changes"))
            for row in db.execute("SELECT * FROM conversation_events WHERE thread=? ORDER BY seq", (thread,)):
                entry = event(row)
                if entry["op"] in {"retrieved", "address", "read", "unread", "catchup"}:
                    continue
                lines.extend(("", f"#### {entry['seq']} · {entry['actor']} · {entry['op']}", ""))
                if "item" in entry:
                    lines.extend((f"Item {entry['id']} · Revision {entry['revision']}", "", entry["item"]["body"], ""))
                if entry.get("answer"):
                    lines.append(entry["answer"])
                elif entry.get("body"):
                    lines.append(entry["body"])
                lines.extend(choice_lines(entry))
                for note in entry.get("notes", []):
                    lines.extend(["", *[f"> {line}" for line in note["quote"].splitlines()], "", note["body"]])
        atomic_write(path, "\n".join(lines) + "\n")
