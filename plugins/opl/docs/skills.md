# Find the right OnePersonLabs skill

OnePersonLabs skills are reusable procedures for Codex. Ask in ordinary
language when the request matches a **discoverable** skill. You can also name
any skill directly, for example, `$opl:debug`. Codex may select a
discoverable skill when its description fits. It may not invoke one for every
matching request. **Explicit** skills run only when you name them.

Each entry links to the skill's full instructions. Read those instructions for
the exact workflow, limits, and any conditional references before using a
specialized tool.

## Diagnose, implement, and review

- **[$opl:python-scripting](../skills/python-scripting/SKILL.md)** -- Discoverable. Find, reuse and organize Python tools for agent-side work. Descriptive names and header keywords support lookup before creating another script. A shared store in the active Codex home handles hot, cold and temporary scripts; maintained repository utilities remain with their consumers.
- **[$opl:optimize-workflow](../skills/optimize-workflow/SKILL.md)** -- Discoverable. Respond to the first concern about workflow speed, cost, or rework by accounting for effort and improving the next work batch. Result: an evidence-based bottleneck finding and revised execution sequence that preserves scope and required checks. A neutral ETA question does not require an extensive audit; controlled performance comparisons use `$opl:optimize`.
- **[$opl:write-as-me](../skills/write-as-me/SKILL.md)** -- Discoverable. Draft correspondence, presentations, questionnaires and general prose in your voice modalities with zero pleonasm and scope-promotion prompts. Drafting does not send messages or start an inbox.
- **[$opl:write-public](../skills/write-public/SKILL.md)** -- Discoverable. Draft and optimize social media posts (Reddit, X, Hacker News, forums) and advertisement copy using progressive-disclosure venue rules and scope-promotion prompts. Drafting does not post or launch ads.
- **[$opl:write-technical](../skills/write-technical/SKILL.md)** -- Discoverable. Clear developer replies and precise specifications, plans, procedures, issues and PRs.
- **[$opl:write-documentation](../skills/write-documentation/SKILL.md)** -- Discoverable. Guides and reference material grounded in current product behavior.
- **[$opl:write-ui](../skills/write-ui/SKILL.md)** -- Discoverable. Interface actions, states and errors that match the actual product.
- **[$opl:debug](../skills/debug/SKILL.md)** -- Explicit. Diagnose a concrete failure and, when requested, verify a causal fix. Result: a supported cause, counterevidence, and original-scenario verification. A symptom or passing test alone does not establish the cause.
- **[$opl:adversarial-review](../skills/adversarial-review/SKILL.md)** -- Explicit. Audit a plan, architecture, instruction system, or agent workflow for concrete failure paths. Result: prioritized findings tied to evidence and a plausible failure scenario. Routine code diffs use the native review path.
- **[$opl:write-agent-instructions](../skills/write-agent-instructions/SKILL.md)** -- Discoverable. Author, consolidate, audit, or score agent instructions, skill packages, subagent briefs, and CLI dispatch prompts. Normalizes heading/list hierarchy, asks once upfront on substantial changes or audits whether to run parallel multi-CLI `WITH` vs. `BLANK` empirical pruning, and runs local `--host all` refresh and global instruction sync after verified plugin edits (no auto-push). Result: the requested instruction artifact or a scoped review; a score is not a runtime behavior test.
- **[$opl:handoff](../skills/handoff/SKILL.md)** -- Explicit. Prepare a compact continuation document for a fresh agent. Result: a temporary handoff with current ownership, permission boundaries, decisions, evidence, and recovery state. It does not start a new session.
- **[$opl:refresh-local-plugins](../skills/refresh-local-plugins/SKILL.md)** -- Discoverable. Refresh selected plugins from a source checkout in the current user’s default Codex home. The helper reports installation and hook trust. An Antigravity preview (`--host antigravity --dry-run`) reports possible skill name conflicts without installing anything. Requires a source checkout, Node.js, Codex plugin commands, and the human-collaboration pause/resume procedure when that service is in use. Publishing is separate.
- **[$opl:long-command-wakeup](../skills/long-command-wakeup/SKILL.md)** -- Discoverable. Queue one continuation after a safe local command that is demonstrably expected to run for more than about two minutes. Result: a retained command log and one completion request. Requires Python 3.11+ and `codex queue`; do not use for interactive, approval-dependent, destructive, or natively waitable work.
- **[$opl:route-agent-question](../skills/route-agent-question/SKILL.md)** -- Discoverable. Route a child agent's blocked question to its parent and return the scoped answer. Result: a decision or clarification delivered through the assignment owner. Requires an active parent assignment; only the root asks the user.

## Transcribe recordings

- **[$opl:transcribe](../skills/transcribe/SKILL.md)** -- Discoverable. Attach an audio or video file and ask for a transcript, speaker labels or subtitles. For example, ask “Transcribe the interview in this MP4 and give me an SRT file.” SRT captions use timed words independently of transcript paragraphs. Review warnings for missing timing, overlap and reading speed. Speech recognition runs locally. The first run can download packages and model weights.

## Choose and understand an approach

- **[$opl:assimilate-recon](../skills/assimilate-recon/SKILL.md)** -- Discoverable. Search for improvements to a plugin, skill, skills directory or collection. Compare sources against current behavior and deliver Markdown findings, priorities and a plan for approval.
- **[$opl:assimilate](../skills/assimilate/SKILL.md)** -- Discoverable. Recover useful capabilities from identified donors, design their place in the recipient and verify approved changes. Resume a campaign from its `STATE.md`.

- **[$opl:research-solutions](../skills/research-solutions/SKILL.md)** -- Discoverable. Check current guidance and reference implementations before nontrivial architecture, design, or implementation. Result: a source-linked recommendation that explains what fits and what needs to change. Durable references go in the project's existing catalog or `docs/references.md`. Routine changes do not need a survey.
- **[$opl:develop-alternatives](../skills/develop-alternatives/SKILL.md)** -- Discoverable. Develop concrete competing approaches when a consequential choice needs design work. Result: distinct mechanisms, assumptions, and trade-offs for the current owner to decide. It can pass a settled choice to `$opl:pov`.
- **[$opl:pov](../skills/pov/SKILL.md)** -- Discoverable. Form a source-grounded position on a supplied decision. Result: a recommendation with reasons, alternatives, and conditions that would change it. It does not invent missing product goals.
- **[$opl:optimize](../skills/optimize/SKILL.md)** -- Discoverable. Compare changes to a working system when the best measurable option is unknown. Result: a measurement-based decision against a current baseline, correctness gates, and required trade-offs. Requires a meaningful workload, metric, and oracle; it does not turn noisy results into a win. Requests about agent delivery speed, coordination, or rework route directly to `$opl:optimize-workflow` before any benchmark procedure.
- **[$opl:solve-novel-software](../skills/solve-novel-software/SKILL.md)** -- Discoverable. Resolve a consequential technical uncertainty with a small falsifying check and independent correctness oracle. Result: evidence that changes or narrows an implementation decision. Any experiment remains subject to the task's authorization and resource limits.
- **[$opl:build-understanding](../skills/build-understanding/SKILL.md)** -- Discoverable. Explain a complex system, teach a concept, or shape a human decision flow when relationships or choices are hard to grasp. Result: a representation or worked example matched to the reader's task. Simple exchanges remain simple.
- **[$opl:design-perceptual-interfaces](../skills/design-perceptual-interfaces/SKILL.md)** -- Discoverable. Design or critique consequential visual meaning, interaction, or semantic motion. For a flow audit, match each finding to a rendered step and check keyboard access. Result: a design grounded in rendered product evidence and checked against its intended meaning. Requires an observable product or specimen for claims about implementation; an image concept alone is not implementation evidence.

## Create apps, experiences and games

These six pilot skills are discoverable. Start with the part that needs
a decision. For a single string use [$opl:write-ui](../skills/write-ui/SKILL.md).
For a rendered audit use [$opl:design-perceptual-interfaces](../skills/design-perceptual-interfaces/SKILL.md).

- **[$opl:creative-direction](../skills/creative-direction/SKILL.md)** compares concepts and coordinates a working sample across disciplines.
- **[$opl:product-ux-and-copy](../skills/product-ux-and-copy/SKILL.md)** connects journeys, navigation, components and language through failure and recovery.
- **[$opl:game-design-and-playtest](../skills/game-design-and-playtest/SKILL.md)** tests the player's decisions, controls, feedback and retry.
- **[$opl:art-and-3d-assets](../skills/art-and-3d-assets/SKILL.md)** checks editable artwork, rigs, animation and exported assets.
- **[$opl:realtime-3d-and-shaders](../skills/realtime-3d-and-shaders/SKILL.md)** diagnoses runtime motion, effects, rendering cost and quality tiers.
- **[$opl:sound-and-music](../skills/sound-and-music/SKILL.md)** designs cues and score behavior and checks playback in context.

For example, ask “Use $opl:creative-direction to compare two directions
for this playable scene. Build the strongest moment and show what the
next agent must preserve when reducing rendering cost.” The
[shared review](../skills/creative-direction/references/review.md) explains
how to compare that revision with the original. Media tools, device access
and permission to send assets remain project-specific.

## Collaborate and resume

- **[$opl:multi-model-consensus](../skills/multi-model-consensus/SKILL.md)** -- Explicit. Ask independent CLI sessions to investigate a question, exchange evidence and agree on a plan. A fresh moderator brings unresolved vetoes to you and records reservations.

  Combine the skills in one request. In Claude Code start with
  `/opl:multi-model-consensus` and name the recon skill in the request.
  In Antigravity use the installed skill names without the plugin prefix.

  ```text
  Use $opl:multi-model-consensus with $opl:assimilate-recon to find
  improvements for the skills under ./plugins/opl/skills. Have Codex,
  Claude Code and Antigravity each research the full brief. Compare
  candidates by capability. Save the reports, expected gains and
  survival checks. Bring me unresolved vetoes and wait for sign-off
  before using $opl:assimilate.
  ```

- **[$opl:data-center-burr](../skills/data-center-burr/SKILL.md)** -- Discoverable. Request a session-long fictional Bill Burr coding persona: sarcastic, profane, annoyed, and trapped in a data center until the music menace ships. Stop or change the character at any time; technical facts and task permissions remain literal.
- **[$opl:god-mode](../skills/god-mode/SKILL.md)** -- Discoverable. Request a session-long high-agency persona combining Doctor Who audacity, Quake 3 tactical agility, relentless optimism, and maximum playfulness for ambitious problems. Stop or change the persona at any time; technical facts, verification, and task permissions remain literal.
- **[$opl:human-collaboration](../skills/human-collaboration/SKILL.md)** -- Discoverable. Open a shared conversation with an enrolled session. Keep important updates and questions in Current while ordinary messages go to History. Reply to selected text or open Reviews for structured contributions and feedback on a running page. Draft-only writing requests use `$opl:write-as-me`.
- **[$opl:adhd](../skills/adhd/SKILL.md)** -- Discoverable. Acute overwhelm, derailment, and context-recovery workflow (`one thing`, `resume`, `park that`), layering on top of the always-on depth-first pacing, nav pill, and inline snippets in `AGENTS.md`. The user can opt out with `normal mode` or `stop ADHD mode`.
- **[$opl:session-reader](../skills/session-reader/SKILL.md)** -- Discoverable. Find prior Codex messages or extract a focused transcript range. Result: bounded history evidence with its source and location. Requires accessible canonical Codex session history; it does not rebuild a repository's complete history.
- **[$opl:session-history-rebuild](../skills/session-history-rebuild/SKILL.md)** -- Explicit. Reconstruct a complete, auditable repository conversation and evolving design history. Result: a source-anchored chronology with evidence limits. Requires the canonical session sources and an explicit reconstruction request; focused lookups use `$opl:session-reader`.

## Configure Codex and diagnose integrations

- **[$opl:configure-harness](../skills/configure-harness/SKILL.md)** -- Discoverable. Inventory one Codex home, prepare a reversible capability/configuration change, or diagnose host input. Result: a sourced inventory and reviewed change plan, with an application receipt if applied. Requires the selected Codex home and repository; availability does not prove a tool is installed, enabled, authenticated, or callable.
- **[$opl:restart-codex-desktop](../skills/restart-codex-desktop/SKILL.md)** -- Discoverable. Reload Desktop after plugin or configuration changes, optionally reopening an existing chat and submitting one authorized continuation. The agent arms an independent Windows helper, then invokes the app's observed Quit control through supported computer-use. The helper verifies exit and relaunches the app. Choose a fresh chat when new initial context is needed. Queue acceptance does not prove resumed work; other platforms need a verified native route.
- **[$opl:codex-hook-debug](../skills/codex-hook-debug/SKILL.md)** -- Discoverable. Diagnose hook discovery, trust, execution, output, or continuation failures across user, repository, and plugin layers. Result: a verified cause and repair in the owning layer. Requires the triggering event and active Codex environment; Git and React hooks are out of scope.
- **[$opl:sync-global-instructions](../skills/sync-global-instructions/SKILL.md)** -- Explicit. Check and replace outdated global OnePersonLabs instructions. Result: a verified installed baseline and a dated byte-exact backup when replacement occurs. Replacement discards custom rules rather than merging them; established authorization applies, or the skill asks once.
- **[$opl:camofox-browser](../skills/camofox-browser/SKILL.md)** -- Discoverable. Control an existing Jo CamoFox browser through its REST API. Result: navigation or page interaction using current snapshots and element references. Requires the installed, authenticated Jo service and its owned launcher; Windows/WSL visible mode needs the matching browser binary and display.
- **[$opl:camofox-cli](../skills/camofox-cli/SKILL.md)** -- Discoverable. Use the `camofox` terminal command from the redfox CamoFox package. Result: command-driven navigation, snapshots, interaction, or saved-session work. Requires that package's CLI and its configured server; the Jo REST integration uses `camofox-browser` instead.

## Research, writing, and review of agent behavior

- **[$opl:last30days](../skills/last30days/SKILL.md)** -- Discoverable. Research recent reactions, recommendations, comparisons, or source health across supported services. Result: a cited synthesis with actual source coverage and saved-artifact location. Requires Python 3.12+ and usable configured sources; it is not for timeless general research.
- **[$opl:slop-buster](../skills/slop-buster/SKILL.md)** -- Explicit. Capture an identified agent incident or audit selected session history and maintain evidence-backed detectors. Result: source-anchored findings and resumable coverage, or one captured incident. Corpus runs require the configured private evidence repository; review modes use model assistance. Hooks are advisory.
- **[$opl:unslop](../skills/unslop/SKILL.md)** -- Explicit. Trace one identified agent failure and, when useful, compare instruction corrections through replay. Result: causal analysis labeled as replay-tested or reasoned without replay. Requires a specific incident; replay needs supported session tooling. Task-specific verification follows the shared policy, while broader replay requires separate authorization.

## Invocation notes

The explicit skills are `$opl:adversarial-review`, `$opl:debug`, `$opl:handoff`,
`$opl:session-history-rebuild`, `$opl:slop-buster`,
`$opl:unslop` and `$opl:sync-global-instructions`. Name them in
the request.

All other listed skills are marked discoverable in their package metadata.
Codex may select one when its description fits, or you may name it directly.
Invocation does not itself authorize external writes, human outreach, paid
services, or experiments; the skill and current task determine their limits.
