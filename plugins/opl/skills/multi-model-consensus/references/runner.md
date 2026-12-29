# Running a consultation

Use Node 24+ and the [bundled runner](../scripts/consensus.mjs) from the
project directory. In the commands below replace RUNNER with its absolute
path and DIR with a new private, ignored campaign directory. Keep working
records outside shipping files. Use one driver. Keep the working directory
and provider profiles unchanged throughout. Only resume trusted state you
created. Do not edit native transcripts.

```text
node RUNNER start DIR --brief brief.md --host codex --config panel.json
node RUNNER status DIR
node RUNNER run DIR --evidence prior-reports.md
node RUNNER run DIR
node RUNNER rule DIR --input user-decision.md
node RUNNER deliver DIR
```

Host is optional when exactly one session marker identifies codex, claude or
antigravity. Check executable versions and help for codex, claude and agy.
Check signed-in subscription status, current model catalogs and effort flags
before launch. Check effective tools, hooks, writable locations and child
permissions for each host. A permission mode alone does not prove isolation.
Never disable approvals to complete a round. Use a disposable read-only
workspace or manual relay if you cannot establish the required restrictions.
Provider flags and fallbacks are in
[providers.mjs](../scripts/providers.mjs).

Claude runs in plan mode with local file reads, skill loading, web research
and native delegation. The runner restricts built-in tools, denies MCP tools
and denies requests that would require a permission prompt. These flags apply
only to the seat. Installed hooks and skills can still execute code. Check
the trusted environment before launch. If a research tool is unavailable,
use permitted sources, report the gap and complete the rest inline.

Omit --config for defaults. To change membership or settings, pass a JSON
file like this. Omit any unchanged keys. Use a trusted name for each seat.
For an additional instance of a built-in CLI set provider, model and effort.
For other CLIs or people use manual mode.

```json
{
  "people": ["claude", "codex", "local"],
  "local": {"manual": true},
  "claude": {"model": "opus", "effort": "high"},
  "moderator": {"provider": "codex", "model": "gpt-6.2-sol", "effort": "high"},
  "delegation": "Work independently without children."
}
```

Each invocation advances one phase by default. Start researches. Run lets the
moderator integrate, then resumes participants for a discussion or vote.
Inspect the numbered Markdown responses between phases. Add prior reports
with --evidence once before a moderator turn. Each original session receives
the supplement once. Large quoted messages use numbered parts in order in
one stdin packet. If the total exceeds a provider's input or context limit,
use the saved prompt for ordered manual relay in the same session, retaining
all parts and requesting an answer only after the last. Confirm receipt.
Use --rounds N for a bounded batch of phases after inspecting initial reports.
It stops at complete, ruling or an outstanding turn. No fixed debate limit applies.

In manual mode deliver the exact numbered prompt, then use
`node RUNNER import DIR --member local --input reply.md`. Rulings require
a genuine user decision. The rule command distributes it and resumes discussion.
When complete, the plan field names the proposal and last lists the votes.
Inspect every vote for contradictory prose and meaningful reservations. Use
deliver to emit the verified proposal bytes. The runner checks the recorded
proposal and vote digests again before output. Keep the verbatim records
with the proposal. Review the [protocol](../scripts/protocol.mjs) for the
exact control lines.

After interruption check status and the driver and participant process IDs.
Do not restart a live process. Remove a stale driver.pid only after confirming
its owner exited. Reconcile any provider-side work at the saved ID. Recover
a completed response from the supported session reader where available.
For a stopped pending native seat with a recorded ID use
`node RUNNER import DIR --member NAME --session EXACT-ID --input report.md`
with the original complete response. Compare the exact numbered prompt and
turn in the native session first. A matching ID alone does not prove the
reply came from that turn. If a reply file already exists, the verified
response must match it byte for byte. Mismatched IDs block the import.

Use `node RUNNER run DIR --retry NAME` for a recorded prelaunch failure or
after confirming the original session received no successful response.
The runner resumes the recorded ID for an interrupted native turn. A
preassigned Claude ID or a previous session ID alone does not prove that
the current turn started. An expected ID requires a recorded launch and
independent verification of the exact turn before recovery.
Supply --config with a JSON object containing model or effort to correct
an unavailable choice for that seat. Never use a most-recent-session
shortcut.

If dispatch is uncertain and no ID was recorded, preserve the checkpoint.
The runner blocks import and retry. Locate the original turn through the
provider's supported session reader and compare the exact prompt. Preserve
any verified result as attributed evidence. Disclose the gap and get consent
before starting a new campaign with the verified packet history. Keep the
original and replacement sessions distinct.

For changed files, restore the exact original bytes from trusted records
and check status again. If the proposal cannot be recovered, obtain a new
review. Never edit state to relabel a changed proposal as ratified.
