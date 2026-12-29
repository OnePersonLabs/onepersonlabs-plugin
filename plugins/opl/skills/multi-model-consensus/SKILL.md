---
name: multi-model-consensus
description: Convene independent CLI sessions for any decision, exchange their findings, resolve objections with the user and ratify one answer. Use when the user asks for cross-model deliberation or consensus.
---

# Multi-model consensus

The current chat owns the user relationship, authority and final delivery.
Start a panel only on explicit request. A participant or moderator completes
its assigned turn without launching another panel.

## Prepare

1. Establish the question, decision criteria, allowed evidence, endpoint and
   resource limits. Say which providers receive the brief and one another's
   reports. Limit private evidence to what the user authorized for those
   providers. Use existing subscriptions. Check the active accounts and
   billing routes. Do not infer permission for API calls or extra usage.
2. Identify the current host and check the selected CLIs, supported models,
   effort and research tools. Default to fresh Codex, Claude Code and
   Antigravity sessions including a fresh instance of this host. Honor
   participant overrides. Use the highest available intelligence tier at
   high effort per participant and a separate fresh second-tier moderator at
   high effort on this host. Resolve tiers by current family and entitlement.
   Use the nearest supported subscription setting and report deviations.
   Ask before dropping anyone. Distinguish requested settings from observations.
3. Prepare one complete, neutral brief. Include explicit user corrections and
   read-only scope. For a broad task divide research within each participant
   among second-tier leads at medium effort. Allow leads one further layer
   of efficient medium-effort scouts within the shared budget. Prefer a single
   careful pass for tightly coupled work. Include current delegation guidance
   in the brief if a child cannot access it.
4. When paired with [assimilate-recon](../assimilate-recon/SKILL.md), include
   its research and reporting criteria, target baseline and protected behavior
   in the brief. Require the full independent survey from every participant.
   Save returned Markdown as individual reports. Keep prior opinions for the
   comparison round unless the user explicitly supplies them as shared inputs.

## Conduct the exchange

Use the [runner](references/runner.md) for launch, relay, recovery and voting.
Continue through successive checkpoints until ratification, a user decision,
a real access issue or a resource limit. Resume the exact sessions. Check
the substance of each first pass before releasing the others. A closing
acknowledgement or a file path alone cannot replace the report.

The moderator is a nonvoting editor. Give it the original brief and all reports
after independent work ends. It should surface incompatible assumptions, seek
disconfirming cases, invite steelmanning and use
[develop-alternatives](../develop-alternatives/SKILL.md) for competing mechanisms.
Verify decisive claims at their sources. Record retained minority discoveries,
decisions, objections, revisions and reasons by topic. Require direct peer
critique before accepting a final proposal. If anyone identifies missing
evidence, pursue it before treating the disagreement as a value judgment.

After two rounds without material movement on the same issue and no useful
check left, explain the options, consequences and recommendation to the user.
Continue unrelated work. Send the actual ruling to everyone. The decision
settles only that issue. A majority vote cannot remove an unresolved veto.

## Deliver

Run the runner's `deliver DIR` command to verify the final proposal, ballots
and recorded handoffs. Stop on a mismatch. Inspect every response to the same
complete proposal. Require explicit
acceptance or a stand-aside with a specific recorded reservation from every
member. Escalate unresolved vetoes to the user. Withhold a consensus claim
for missing, ambiguous or contradictory replies. Present the ratified answer
with its reservations, evidence and limitations. Any substantive revision
requires another review. Record separate implementation approval when required.
Preserve the private checkpoint for recovery and move requested deliverables
to the agreed destination without exposing session IDs or private chat logs.
