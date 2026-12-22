#!/usr/bin/env python3
"""Command and hook entry point for OnePersonLabs's human contribution inbox."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sqlite3
import sys

sys.dont_write_bytecode = True
from inbox import Inbox, InboxError, discover


def parser() -> argparse.ArgumentParser:
    value = argparse.ArgumentParser(description=__doc__)
    value.add_argument("--workspace", default=os.getcwd())
    value.add_argument("--thread", default=os.environ.get("ONEPERSONLABS_THREAD_ID") or os.environ.get("CODEX_THREAD_ID") or os.environ.get("ANTIGRAVITY_CONVERSATION_ID"))
    value.add_argument("--host", dest="agent_host", choices=("codex", "claude", "antigravity"), default=os.environ.get("ONEPERSONLABS_HOST", "codex"),
                       help="agent host that owns the session (default: codex)")
    actions = value.add_subparsers(dest="command", required=True)
    initialize = actions.add_parser("init")
    initialize.add_argument("--title")
    actions.add_parser("hook")
    actions.add_parser("list")
    actions.add_parser("pending")
    actions.add_parser("chat", help="send a message or maintain current items").add_argument("action", help="JSON file or - for stdin")
    actions.add_parser("conversation").add_argument("--after", type=int, default=0)
    actions.add_parser("inspect", help="read one exact conversation event").add_argument("seq", type=int)
    actions.add_parser("receive", help="retrieve outstanding messages with their original context")
    actions.add_parser("wake-chat").add_argument("--retry", action="store_true")
    actions.add_parser("refresh")
    bind = actions.add_parser("bind")
    bind.add_argument("--reason", required=True)
    bind.add_argument("--from-thread", help="session to transfer; required when several roots are registered")
    contribute = actions.add_parser("contribute", help="submit a human-initiated contribution")
    contribute.add_argument("note", help="JSON with title, body and a stable request_id; file or - for stdin")
    contribute.add_argument("--notify", action="store_true")
    publish = actions.add_parser("publish")
    publish.add_argument("spec", help="JSON spec file, or - for stdin")
    revise = actions.add_parser("revise")
    revise.add_argument("item")
    revise.add_argument("spec")
    revise.add_argument("--reason", required=True)
    show = actions.add_parser("show")
    show.add_argument("item")
    show.add_argument("--revision", type=int)
    submit = actions.add_parser("submit", help="snapshot the Markdown # Reply explicitly")
    submit.add_argument("item")
    submit.add_argument("--revision", type=int)
    submit.add_argument("--kind", choices=("feedback", "question"), default="feedback")
    submit.add_argument("--notify", action="store_true")
    claim = actions.add_parser("claim")
    claim.add_argument("submission")
    outcome = actions.add_parser("outcome")
    outcome.add_argument("submission")
    outcome.add_argument("result", help="JSON outcome file, or - for stdin")
    assume = actions.add_parser("assume")
    assume.add_argument("item")
    assume.add_argument("--question", action="append", required=True)
    assume.add_argument("--reason", required=True)
    assume.add_argument("--revision", type=int)
    for name in ("start", "later", "ready", "retire", "rank"):
        action = actions.add_parser(name)
        action.add_argument("item")
        if name != "start":
            action.add_argument("--reason", required=True)
        if name == "rank":
            action.add_argument("--priority", type=int, required=True)
    notification = actions.add_parser("notify")
    notification.add_argument("submission")
    notification.add_argument("--retry", action="store_true")
    for name in ("serve", "connect"):
        serve = actions.add_parser(name)
        serve.add_argument("--host", default="127.0.0.1", help="literal bind IP, or lan to detect a private LAN IPv4 address")
        serve.add_argument("--port", type=int, default=8766)
        serve.add_argument("--allow-lan", action="store_true")
        serve.add_argument("--wake-root", action="store_true")
        serve.add_argument("--register-workspace", action="append", default=[], help="additional initialized workspace to register locally")
        serve.add_argument("--catalog", help=argparse.SUPPRESS)
        if name == "serve":
            serve.add_argument("--console", action="store_true", help=argparse.SUPPRESS)
            serve.add_argument("--managed", action="store_true", help=argparse.SUPPRESS)
    for name, description in (("pause-for-refresh", "record whether the service is running and stop it if so"),
                             ("resume-after-refresh", "restart the service only if it ran before refresh")):
        lifecycle = actions.add_parser(name, help=description)
        lifecycle.add_argument("--catalog", help=argparse.SUPPRESS)
    return value


def read_json(path: str) -> dict:
    raw = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise InboxError("input must be a JSON object")
    return value


def export_thread(payload: dict) -> None:
    """Make a Claude session id available to later commands in that session.

    Claude Code has no thread variable. A SessionStart hook may append shell
    exports to CLAUDE_ENV_FILE, which Claude sources before each Bash command.
    """
    env_file = os.environ.get("CLAUDE_ENV_FILE")
    session = payload.get("session_id")
    if (payload.get("hook_event_name") == "SessionStart" and env_file and isinstance(session, str)
            and re.fullmatch(r"[A-Za-z0-9_-]{1,200}", session)):
        with open(env_file, "a", encoding="utf-8", newline="\n") as stream:
            stream.write(f"export ONEPERSONLABS_THREAD_ID={session}\n")


def main() -> int:
    args = parser().parse_args()
    os.environ["ONEPERSONLABS_HOST"] = args.agent_host
    try:
        if args.command == "serve" and args.console:
            from service import open_console
            open_console()
        if args.command == "hook":
            payload = json.load(sys.stdin)
            if not isinstance(payload, dict):
                raise InboxError("hook input must be an object")
            if args.agent_host == "antigravity":
                event_name = payload.get("hookEventName")
                if event_name == "PreInvocation" and int(payload.get("invocationNum") or 0) != 0:
                    result = {}
                elif event_name in {"SessionStart", "PreInvocation", "PostToolUse"}:
                    mapped = "UserPromptSubmit" if event_name == "PreInvocation" else event_name
                    workspace = discover(Path(payload.get("cwd") or args.workspace))
                    normalized = {
                        "hook_event_name": mapped,
                        "session_id": payload.get("conversationId"),
                        "cwd": payload.get("cwd"),
                    }
                    raw_result = Inbox(workspace).hook(normalized) if workspace else {}
                    message = (raw_result.get("hookSpecificOutput") or {}).get("additionalContext") or raw_result.get("systemMessage")
                    if message and event_name in {"SessionStart", "PreInvocation"}:
                        result = {"injectSteps": [{"systemMessage": {"systemMessage": message}}]}
                    else:
                        result = {}
                else:
                    result = {}
            else:
                if args.agent_host == "claude":
                    export_thread(payload)
                workspace = discover(Path(payload.get("cwd") or args.workspace))
                result = Inbox(workspace).hook(payload) if workspace else {}
        else:
            inbox = Inbox(args.workspace)
            command = args.command
            if command == "init":
                result = inbox.init(args.thread, args.title)
                from catalog import Catalog
                Catalog().register(inbox)
            elif command in {"chat", "conversation", "inspect", "receive", "wake-chat"}:
                import conversation
                import delivery
                with inbox.transaction() as db:
                    inbox.owner(db, args.thread)
                if command == "chat":
                    result = conversation.act(inbox, args.thread, read_json(args.action), agent=True)
                elif command == "inspect":
                    result = conversation.inspect(inbox, args.thread, args.seq)
                elif command == "receive":
                    result = conversation.receive(inbox, args.thread)
                elif command == "wake-chat":
                    result = delivery.wake(inbox, args.thread, retry=args.retry)
                else:
                    result = conversation.snapshot(inbox, args.thread, args.after)
                    with inbox.transaction() as db:
                        result["wake"] = delivery.status(db, args.thread)
            elif command == "bind":
                result = inbox.bind(args.thread, args.reason, args.from_thread)
            elif command == "contribute":
                note = read_json(args.note)
                result = inbox.contribute(note.get("title"), note.get("body"), note.get("request_id"), args.thread)
                if args.notify:
                    from server import notify
                    result["notification"] = notify(inbox, result["id"], thread=args.thread)
            elif command == "publish":
                result = inbox.publish(read_json(args.spec), args.thread)
            elif command == "revise":
                result = inbox.revise(args.item, read_json(args.spec), args.reason, args.thread)
            elif command == "show":
                result = inbox.get(args.item, args.revision)
            elif command == "refresh":
                import conversation
                inbox.refresh()
                conversation.refresh(inbox)
                result = {"inbox": str(inbox.root / "INBOX.md"), "decisions": str(inbox.root / "DECISIONS.md"),
                          "conversation": str(inbox.root / "CONVERSATION.md")}
            elif command == "list":
                result = inbox.snapshot(args.thread)
            elif command == "pending":
                # A compact recovery index; fetch only the relevant full item next.
                result = [{key: receipt[key] for key in ("id", "item", "revision", "kind", "state", "claimed_by", "created", "queue")}
                          for receipt in inbox.snapshot(args.thread)["pending"]]
            elif command == "submit":
                result = inbox.submit_file(args.item, args.revision, args.kind)
                if args.notify:
                    from server import notify
                    result["notification"] = notify(inbox, result["id"], thread=args.thread)
            elif command == "claim":
                result = inbox.claim(args.submission, args.thread)
            elif command == "outcome":
                result = inbox.outcome(args.submission, read_json(args.result), args.thread)
            elif command == "assume":
                result = inbox.assume(args.item, args.question, args.reason, args.thread, args.revision)
            elif command in {"start", "later", "ready", "retire", "rank"}:
                result = inbox.move(args.item, command, getattr(args, "reason", ""), getattr(args, "priority", None), args.thread)
            elif command == "notify":
                from server import notify
                result = notify(inbox, args.submission, retry=args.retry, thread=args.thread)
            elif command in {"pause-for-refresh", "resume-after-refresh"}:
                from catalog import Catalog
                from service import pause_for_refresh, resume_after_refresh
                catalog = Catalog(Path(args.catalog)) if args.catalog else Catalog()
                if command == "pause-for-refresh":
                    result = pause_for_refresh(catalog, inbox.workspace)
                else:
                    result = resume_after_refresh(inbox, catalog)
            elif command in {"serve", "connect"}:
                from server import HumanServer
                from catalog import Catalog
                from service import configure_activity, connect, receipt, save_receipt, validate_address
                if args.host == "lan":
                    if not args.allow_lan:
                        raise InboxError("LAN startup requires --allow-lan")
                    from network import lan_address
                    args.host = lan_address()
                validate_address(args.host, args.port, args.allow_lan)
                catalog = (Catalog(Path(args.catalog)) if args.catalog else
                           (Catalog() if command == "connect" else Catalog(inboxes=[inbox])))
                catalog.register(inbox)
                for workspace in args.register_workspace:
                    catalog.register(Inbox(workspace))
                inbox.refresh()
                if command == "connect":
                    result = connect(inbox, args.host, args.port, allow_lan=args.allow_lan, wake=args.wake_root, catalog=catalog)
                    print(json.dumps(result, ensure_ascii=False, indent=2))
                    return 0
                # Managed POSIX startup already redirects stderr to service.log.
                activity = configure_activity(catalog, file_log=not args.managed)
                activity.info("starting listener host=%s port=%s", args.host, args.port)
                server = HumanServer(inbox, args.host, args.port, wake=args.wake_root, catalog=catalog)
                value = receipt(server, args.host, catalog)
                if catalog.directory is not None:
                    save_receipt(catalog, value)
                if not (args.console or args.managed):
                    print(json.dumps(value), flush=True)
                elif args.console:
                    # The user needs a usable link in the visible window. Keep
                    # it out of the activity logger and its persistent log file.
                    print("Pairing URL: " + value["url"], flush=True)
                activity.info("listener ready host=%s port=%s pid=%s; Ctrl+C stops the server%s",
                              args.host, server.server_port, os.getpid(), "; closing this window also stops it" if args.console else "")
                try:
                    server.serve_forever()
                except KeyboardInterrupt:
                    pass
                finally:
                    activity.info("stopping listener")
                    server.server_close()
                    activity.info("listener stopped")
                return 0
            else:
                raise InboxError("unsupported command")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (InboxError, OSError, ValueError, TypeError, sqlite3.Error) as error:
        print(f"human-collaboration: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
