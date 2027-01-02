# Continue work and collaborate with people

Use this guide when work spans turns, needs a human contribution, or includes a
long local command. It shows how to restore the current state and resume with
the existing owner. The shared conversation is available when you ask a root
session to open it.

## Resume an interrupted task

Start with the existing work records and the conversation that owns the task.
Reconcile the project's chosen status record, any existing repository checkpoint,
current checkout and dirty files, and any unfinished external action before
repeating it. Recover accepted decisions and evidence from the project's existing
records. The project's chosen work record holds active
decisions, failed hypotheses, budgets, permissions, and the next safe action;
do not create a second task ledger. That record can be the owning issue;
a local checkpoint file is not required when the project uses its issue for recovery.

Ask Codex to resume with the existing issue and evidence:

> Resume the existing work on `<issue or outcome>`. Reconcile the owning issue,
> work records, and current checkout first. Preserve the original problem,
> ownership, authorization, failed hypotheses, budget, and incomplete actions;
> inspect uncertain external writes before retrying them.

If the original conversation cannot continue, use
[$opl:handoff](../skills/handoff/SKILL.md) to prepare a compact
continuation file in the operating system's temporary directory. It links to
the issue, specification, commits, diff, existing work records, and unresolved work rather
than copying them. Include the permission boundary, branch/revision, relevant
dirty work, verified evidence and its limits, outstanding assignments and human
submissions, and one next action. The skill checks cited repository paths,
links, and commit IDs. A handoff file helps a new conversation continue; it does
not start that conversation, transfer ownership by itself, or authorize paused
work.

### Recover earlier context when the work record is incomplete

If one prior decision or exchange is missing, use
[$opl:session-reader](../skills/session-reader/SKILL.md) for a focused
lookup. Ask it to find and show the bounded message range for the decision; for
example:

> Use `$opl:session-reader` to search my Codex history for the
> decision about `<specific question>`, then show the messages around the best
> match. Return the session and message references so I can add verified context
> to the existing work record.

The reader uses its canonical index, returns bounded excerpts, and refreshes
the index as needed. Do not read raw rollout JSONL directly or treat a search
match as proof of project ownership. Inspect the surrounding messages and
current project evidence before carrying a past statement forward.

Use [$opl:session-history-rebuild](../skills/session-history-rebuild/SKILL.md)
only when a complete, auditable repository conversation and design history is
explicitly requested. It needs a current session-reader index and an explicit
history cutoff. Expect a source-cited baseline and history that distinguish
user decisions from assistant proposals and disclose coverage gaps. The skill
owns the inventory, snapshot, and export procedure. Routine resumption needs
only the context missing from the existing work record.

## Talk to an enrolled agent

Ask the agent to use `$opl:human-collaboration` and open the shared conversation.
It enrolls the current session and gives you a pairing link. Open the link on
your computer or on a phone that can reach the private listener. Keep the link
private. It contains the credentials for the local service. If the service
restarts, open the new link. See the
[phone and notification instructions](../skills/human-collaboration/references/delivery.md)
if the phone cannot connect.

Choose a session from the tabs. Recent activity moves its tab without changing
the open session. Use **Message** and **Send** to keep talking as work proceeds.
Ordinary progress appears in **History**. Important information and questions
stay in **Current**, where the agent can revise or withdraw them. Select
**Acknowledged** to move an informational item to History. For a question,
choose an answer or type in **Other** and select **Send answer**.

To reply to a passage, select its text and choose **Reply to selection**.
Use **Send reply** to send that one reply, or **Keep writing** to save it on this
device. Open **draft replies** to edit or send the collection. The main composer
can send a separate message while annotation drafts wait. Select **Include message**
before **Send all** to include the main message in the batch.

Submitted replies and explicit **Mark read** selections stay visible with less
emphasis. The item stays in Current until you acknowledge it or answer its
question. A reply preserves the original passage if the agent revises it while
you draft. If a question changes before your answer arrives, review the updated
question before answering. The browser keeps your earlier draft with the
original question. You can explicitly reuse it or write a different answer.

Use **What's changed?** to review changes since your last catch-up point.
**Mark caught up** moves that point forward. Use **Next unread passage** to
move through outstanding text. The agent receives the version you replied to
and the acknowledgments available when you sent your message. If a connection
drops, the agent can distinguish what your browser knew from activity that
reached the service while your message waited.

Sending saves your message for the owning agent. Retrieval shows that the agent
fetched it. An addressed message has a recorded disposition. If you want
web replies to request pickup by an idle Codex session, ask for wake
notifications. Claude Code input is available on its next supported hook.
Use the host chat to resume an idle session when automatic pickup is unavailable.

## Request a structured human review

To draft a questionnaire, correspondence, or review document for someone else,
use [$opl:write-as-me](../skills/write-as-me/SKILL.md). It uses available context and
asks you for consequential missing preparation details. Facts only the recipient
knows remain questions for that person. For example, ask it to draft questions for
a hardware vendor about an undocumented panel interface; you do not need to supply
the vendor's answers first. The draft does not send anything or open an inbox.

Use [$opl:human-collaboration](../skills/human-collaboration/SKILL.md)
when a specific person can improve a consequential decision, supply missing
context, review a technical choice, or give feedback on a running page. Ask for
the contribution that changes the next decision and state what can proceed
without it:

> Use `$opl:human-collaboration` to prepare a short review for `<person>`
> about `<specific decision>`. Show the current evidence, strongest alternative,
> why the decision matters now, what can continue without an answer, and where
> to respond. Keep the open decision with the existing project owner.

When you request substantive collaboration beyond drafting (such as a technical
review, feedback on a running page, or inbox management), or explicitly invoke
`$opl:human-collaboration`, the root enrolls its own session and opens
the inbox service when needed. Explicit invocation retains this workflow even
when the contribution is a questionnaire. A hook or ordinary chat does not enroll
a session or start the service. The inbox is local to the
workspace and workstation; it is not cross-clone sync. Published brief
revisions and submitted replies stay with the inbox, along with any source
snapshots captured for the brief.

After authenticated readiness, the root opens the pairing link and includes a
clickable link in its reply, with the full port, GUID, and token intact.
Open **Reviews** to read the brief and respond. The usual requested collaboration
flow uses a private LAN address so a phone on the same reachable network can
connect; a requested local-only listener is accessible only on the host.
Readiness on the computer does not prove phone reachability. The link carries
the current GUID and bearer token; keep it out of shared documents and logs.
The service remains running
after the agent turn, and a restart produces a new link. See
[phone and notification delivery](../skills/human-collaboration/references/delivery.md)
for network requirements, service shutdown, and optional queue notifications.

The human must explicitly send the response in the inbox or run its `submit`
command. Saving a draft is not submission. Submitted work moves to the agent for
interpretation; the root claims it, checks the reviewed revision and source
drift, and records what happened. A submission can inform a decision but does
not grant new permissions or prove code correctness. Agreement is not a test
result. The root keeps accepted meaning and evidence with the project owner.

From the installed `$opl:human-collaboration` skill's `scripts` directory, the human
can submit a response with this command. Use `python` on Windows or `python3`
on POSIX, and pass the item ID shown by the inbox:

```text
<python> -B -X utf8 human.py --workspace <project> submit <item-id>
```

If a brief is an invitation to comment, work continues while the person is
absent. The root may make a reversible assumption for a nonblocking question
only after independent authorized work is exhausted, and must record that
assumption and a way to recover. Never infer approval, an exception, or consent
to a destructive or consequential action from silence. When you choose the web
inbox, real blockers remain there until you explicitly submit an answer.
Host-required permission controls still use their required interface.

If a web reply should resume an idle agent, request wake notifications. The root
uses `connect --wake-root` and ends its turn while waiting. Web Send then queues
a notice to the contribution's recorded owner; it does not keep a model running.
A running shared listener without this mode cannot silently gain it. Its pending
submissions stay available until an authorized restart enables notifications, or
the root resumes through an ordinary turn. Queue acceptance does not establish
that the agent consumed or integrated the answer.

When handing off work with an outstanding response, preserve its brief revision,
submission ID, claim and outcome state, partly applied changes, and current
owner in the existing work record. Inspect before applying a repeated response;
an inbox receipt cannot guarantee exactly-once effects in code. If ownership
needs to move to another root, use the explicit session handoff procedure in the
`$opl:human-collaboration` skill.

## Wait for a genuinely long local command

Use [$opl:long-command-wakeup](../skills/long-command-wakeup/SKILL.md)
only when repository evidence or measured history supports a runtime over about
120 seconds, no native completion notification or bounded wait fits, and the
command can safely continue without supervision. It does not fit interactive,
approval-dependent, destructive, or commands that need live supervision. Batch related
finite checks when they do not require a decision between runs.

The skill starts one detached watcher and queues one continuation message. It
reports a launch receipt; that receipt says the watcher started, not that the
command succeeded or that delivery is guaranteed. Do not poll it. When the
continuation arrives, inspect the four artifacts at the reported result path
once; only `state: success` with exit code zero establishes command success.
Queue acceptance alone does not prove message delivery. If no message arrives,
inspect the artifacts only when the user later resumes the work. A timed-out
command may still be running if cleanup failed; inspect the reported process
before starting conflicting work.

The helper requires Python 3.11 or newer. Invoke the skill with the exact
command, working directory, and known timeout contract:

```text
Use $opl:long-command-wakeup for <command> in <working-directory>.
Prior runs took <observed duration>. Preserve its existing timeout contract
and report the launch receipt and recovery path.
```

The skill owns platform-specific launch and thread routing. Result artifacts
remain at the reported path if queue submission fails.

## Restore the inbox service around a local refresh

This procedure applies only when an authorized local plugin refresh is actually
being performed. From the workspace being refreshed, use the
`$opl:human-collaboration` skill's `pause-for-refresh` before the installer and
`resume-after-refresh` after the attempt, even if installation fails. Continue
only after the pause confirms shutdown or reports no running service. Resume
restores a previously running service and returns a replacement pairing URL.
Keep a failed restart's recovery record for retry. Follow the exact
[$opl:human-collaboration](../skills/human-collaboration/SKILL.md#local-plugin-refresh).

This service recovery does not change which plugin was installed or prove its
hooks are trusted. Follow the target repository's own instructions for its
installer and post-refresh checks. The
[$opl:refresh-local-plugins](../skills/refresh-local-plugins/SKILL.md)
skill documents the plugin refresh helper and its delivery limits.

## Related skills

- [$opl:human-collaboration](../skills/human-collaboration/SKILL.md) -- shared conversation, structured reviews, and delivery recovery.
- [$opl:handoff](../skills/handoff/SKILL.md) -- continuation file for a fresh conversation.
- [$opl:long-command-wakeup](../skills/long-command-wakeup/SKILL.md) -- bounded completion notification for unattended local commands.
- [$opl:session-reader](../skills/session-reader/SKILL.md) -- focused, bounded history lookup.
- [$opl:session-history-rebuild](../skills/session-history-rebuild/SKILL.md) -- explicit full-history provenance and reconstruction.
- [$opl:refresh-local-plugins](../skills/refresh-local-plugins/SKILL.md) -- refresh selection, recovery lifecycle, and installed state.
