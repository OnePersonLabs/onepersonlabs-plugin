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
```

Host is optional when exactly one session marker identifies codex, claude or
antigravity. Check executable versions and help for codex, claude and agy.
Check signed-in subscription status, current model catalogs and effort flags
before launch. A host permission mode does not prove isolation. Never disable
approvals to complete a round. Use a disposable read-only workspace for
untrusted material. Provider flags and fallbacks are in
[providers.mjs](../scripts/providers.mjs).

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
When complete, the plan field points to the proposal and last lists the votes.
Keep the verbatim ratification records with the proposal. Review the
[protocol](../scripts/protocol.mjs) for the exact control lines.

After interruption check status and the driver and participant process IDs.
Do not restart a live process. Remove a stale driver.pid only after confirming
its owner exited. Reconcile any provider-side work at the saved ID. Recover
a completed response from the supported session reader where available.
For a stopped pending native seat use
`node RUNNER import DIR --member NAME --session EXACT-ID --input report.md`
with the original complete response. Mismatched IDs block the import.
For a confirmed failed turn use `node RUNNER run DIR --retry NAME`.
Supply --config with a JSON object containing model or effort to correct
an unavailable choice for that seat. Never use a most-recent-session
shortcut. If the session is lost, disclose the loss and rebuild its context
from the packet history with consent before attributing any new results.
