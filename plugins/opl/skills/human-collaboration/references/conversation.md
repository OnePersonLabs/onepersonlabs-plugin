# Shared conversation protocol

Use the enrolled root's workspace and thread arguments from the [skill](../SKILL.md).
Run `conversation` to inspect Current and History. Use `conversation --after <seq>`
to retrieve subsequent events. Read `receive` separately before acting on new
human input. A snapshot leaves retrieval status as it was.

## Send to History or Current

Pass a JSON object to `chat <file>`, or pipe it to `chat -`.

| Operation | Fields | Effect |
| --- | --- | --- |
| `say` | `body` | Add a message to History. |
| `publish` | `body`, optional `options` and `recommended` | Put information or a question in Current. |
| `revise` | `id`, `revision`, `body`, optional `options` and `recommended` | Replace the outstanding version. Supply the complete new content and choices. |
| `withdraw` | `id`, `revision` | Remove the current item and retain its wording in the event record. |
| `address` | `through` | Mark the retrieved input through that sequence as addressed. |

Use plain text for `body`. An empty or omitted `options` array creates an
informational item. A question needs at least two distinct answer strings.
`recommended` identifies an option by its zero-based index, or is null when
there is no recommendation. The reader always has a free-text answer.

```json
{
  "op": "publish",
  "body": "The replay issue is fixed and verified. Keeping the fix requires no further work. Do you still want to drop it?",
  "options": ["Keep the fix", "Drop it anyway"],
  "recommended": 0
}
```

To consolidate, add `replaces` to `publish` with the `id` and `revision` of
each item being replaced. Use the IDs and revisions returned by the helper.
If a change conflicts with another action, inspect Current and the recent
events before issuing a new command. If the user already acknowledged or
answered, keep their resolution in History and publish a follow-up for any
new question.

## Read and address input

`receive` summarizes outstanding messages and answers in sequence and records
retrieval. It includes input already retrieved and still awaiting disposition.
Use `inspect <seq>` to read the exact event and its saved context when a summary
is truncated or the original wording matters. Read the context before
interpreting an apparent pivot.
A message can include independent text, an item-level reply, or several
quoted replies together. A quote retains its original wording even when the
item changed. Use the reported revision and subsequent changes to decide what
the user's question refers to.

Browser cursors describe which state was available in the interface. The
receipt separates engagement within that state, earlier actions confirmed by
the sending browser, and other events the server recorded after the browser's
last update. Exposure to events in that last group is unknown. Someone can
acknowledge an item on a phone while an offline draft on a laptop still reflects
the older view. Use `inspect <seq>` for exact wording and `conversation` for
earlier history. An acknowledgment after the message leaves its saved context
unchanged.
Advance `address` only through a retrieved message or answer after handling
all input through that point. Inspect existing work before retrying effects.

Acknowledge and answer actions apply to the displayed revision. A reply to
an older passage remains attached to that revision. Passage read marks and
the catch-up position help the reader navigate. They leave the surrounding
item outstanding. A recommended option becomes a decision when the user
chooses it explicitly.

## Recover delivery

The authoritative conversation is in the workspace inbox database. Use
`conversation` to inspect later events and wake status. See
[delivery](delivery.md) when a root has not picked up pending input.
Run `refresh` to rebuild the inbox views, including `CONVERSATION.md`, a readable
recovery view. Preserve the inbox database and its authored material when
moving or backing up a workspace.
The [structured review protocol](protocol.md) owns brief drafts, claims, and
review outcomes.
