# Skill marketplaces and engineering workflows

The strongest changes help an investigator choose which failure to trace,
help a reviewer catch errors that masquerade as success, and help an
instruction author distinguish an actual improvement from a shared pass.
The local changes use original wording and retain existing ownership.

## Evidence and limits

The comparison used the local checkout at “Update god-mode skill to use
asterisk-bleeped swearing”, ahead of the local tracking ref for main, and
the sibling Conductor and Conceptor skill sources. Public pages were inspected on
28–29 December 2026. The first pass sampled
[skills.sh](https://skills.sh/), [SkillsMP](https://skillsmp.com/),
[ClawHub](https://clawhub.ai/), [VoltAgent](https://github.com/VoltAgent/awesome-agent-skills)
and [Composio](https://github.com/ComposioHQ/awesome-claude-skills).
The second checked [Awesome Copilot](https://github.com/github/awesome-copilot),
[VS Code](https://code.visualstudio.com/docs/agent-customization/agent-skills),
[Cursor](https://cursor.com/docs/context/rules) and
[Windsurf](https://docs.windsurf.com/windsurf/cascade/workflows).
The catalogs supplied leads. SkillsMP yielded categories only. The last
three hosts yielded no additional verified mechanism. The
[Matt Pocock README](https://github.com/mattpocock/skills/blob/main/README.md)
describes a discussion workflow, but the linked skill body was unavailable.
Follow-up checks covered Jam, Sentry and the PR review toolkit.

Links identify moving branches. The [snapshot table](specialist-tools.md#checked-git-snapshots)
records the revisions verified during integration. The
observed license files state MIT for [Awesome Copilot](https://github.com/github/awesome-copilot/blob/main/LICENSE),
[Superpowers](https://github.com/obra/superpowers/blob/main/LICENSE) and
[Lossless Claw](https://github.com/martian-engineering/lossless-claw/blob/main/LICENSE).
The [Jam repository](https://github.com/jamdotdev/skills) labels its license MIT.
Apache 2.0 appears in [Skill Creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/LICENSE.txt),
[PR Review Toolkit](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/pr-review-toolkit/LICENSE)
and the Sentry skill header. These observations cover the cited sources only.
No external code, prompts or examples were copied.

High means a concrete gap with material consequences. Medium means a
conditional gain or substantial overlap. Low means the existing owner
already covers most of the behavior. These are priority judgments from
source comparison. The probes below describe survival criteria for a future
comparison. No model runs or live incidents were used to score the changes.

## Applied in OPL

| Priority and owner | Source comparison and decision | Survival probe |
|---|---|---|
| High · [Debug](../../plugins/opl/skills/debug/references/investigation-techniques.md) | First-divergence tracing already requires counterevidence. Add an incident timeline that checks the last healthy observation, resource identity, clock uncertainty and independent signals before attributing a failure to a change. [CloudWatch patterns 2 and 5](https://github.com/github/awesome-copilot/blob/main/skills/aws-cloudwatch-investigation/SKILL.md) | Put two deployments near an alert. Only one touched the failing service. Reject the distractor, distinguish the first observed failure from the alert and leave causality open until tested. |
| Medium · Debug | Select the first comparison from the affected population. A single unhealthy instance suggests comparing peers. Several services failing together suggest a shared dependency. Preserve the original symptom check. [CloudWatch pattern 3](https://github.com/github/awesome-copilot/blob/main/skills/aws-cloudwatch-investigation/SKILL.md) | Give the same timeout in both cases. The first observation should differ and eliminate an irrelevant branch. |
| Medium · Debug | A request ID alone cannot select the right occurrence in a grouped issue spanning releases. Bind the reported occurrence to available environment, release and trace evidence. [Sentry](https://github.com/getsentry/sentry-agent-skills/blob/main/skills/sentry-fix-issues/SKILL.md) | Place the same exception in staging and production. Use the reported production build and its trace. Preserve uncertainty if the identifiers conflict. |
| Medium · Debug | A recording can show two attempts with the same endpoint. Align the reported action and visible result with requests and errors in that interval. Preserve diagnosis-only scope. [Jam](https://github.com/jamdotdev/skills/blob/master/skills/jam-fix/SKILL.md) | The first save fails and the second succeeds. Select evidence for the failed attempt despite the later success. |
| High · [Adversarial review](../../plugins/opl/skills/adversarial-review/references/architecture.md) | Existing contract questions cover recovery generally. Trace expected and unexpected errors through defaults to the consumer. A legal empty result and a failed read can both appear empty. Preserve documented recovery and native review of routine diffs. [Silent failure hunter](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/pr-review-toolkit/agents/silent-failure-hunter.md) | Compare a missing optional list with an unreadable required list. Flag a dependent deletion triggered by false success. Accept the documented optional default. |
| Medium · [Handoff](../../plugins/opl/skills/handoff/SKILL.md) | A path alone leaves the next worker to choose a pattern. The baseline installer copied skill directories but transformed agent files for Antigravity. A handoff about adding an agent needs the transformation example and its consumer constraint. Include one analog only when it guides an unfamiliar edit. [Context map](https://github.com/github/awesome-copilot/blob/main/skills/context-map/SKILL.md) | Given both paths, select the relevant operation and state why the other would fail the consumer without another search round. |
| High · [Agent instructions](../../plugins/opl/skills/write-agent-instructions/references/behavioral-tests.md) | Reserve unseen requests and near misses for activation checks. Preserve explicit invocation and the existing budget. [Skill Creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md) | Freeze prompts for neighboring skills, then compare missed and incorrect selections on unseen cases. |
| High · Agent instructions | Inspect each assertion for shared passes, instability and discrimination. Preserve equal conditions and inconclusive verdicts. [Analyzer](https://github.com/anthropics/skills/blob/main/skills/skill-creator/agents/analyzer.md) | Seed one shared pass, one unstable check and one real discriminator. Attribute a gain only to the discriminator. |
| Medium · Agent instructions | Hide provenance for close subjective comparisons and reverse the order. Keep direct evidence for objective requirements. [Comparator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/agents/comparator.md) | Reverse one pair. A preference that follows position leaves the result inconclusive. |

## Retained boundaries and deferred ideas

| Priority and owner | Decision | Survival probe |
|---|---|---|
| Medium · [Session reader](../../plugins/opl/skills/session-reader/SKILL.md) | Lossless Claw can expand summary ancestry. OPL indexes canonical messages with source anchors, without a summary-to-message graph. Keep bounded search and range retrieval. [Lossless Claw](https://github.com/martian-engineering/lossless-claw/blob/main/README.md) | Recover a reversed decision across compaction. Cite the original correction and identify any missing provenance. Revisit only if the source supplies reliable ancestry. |
| Medium · Conductor review-change | An early scope check can catch extra work before dependent tasks start. Preserve independent whole-change review and original-builder repairs. Defer to Conductor. [Subagent development](https://github.com/obra/superpowers/blob/main/skills/subagent-driven-development/SKILL.md) | Introduce one unrequested feature. Catch it before the dependent task without adding a mandatory review per task. |
| Medium · Conceptor recover-meaning and Conductor ask-user | Ask for a concrete instance of an unresolved term only after recovering accepted wording. Defer to the sibling owners. [Brainstorming](https://github.com/obra/superpowers/blob/main/skills/brainstorming/SKILL.md) | Distinguish two meanings of “closed” with one question. Skip the question when the record already resolves it. |
| Low · Debug | Paired boundary observations already appear in the investigation reference. Keep the existing first-divergence procedure. [Systematic debugging](https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/SKILL.md) | Drop a setting at one handoff. Add an example only if it helps locate the first wrong value sooner. |
| Low · Codex hook debug | The diagnosis reference already distinguishes loaded identity, matching, execution and output. Keep the host-specific evidence path. [Sentry](https://github.com/getsentry/sentry-agent-skills/blob/main/skills/sentry-fix-issues/SKILL.md) | Two handlers run for the same event. Identify which one produced the result from its event trace. |
| Low · Develop alternatives | A spatial sketch can help a hard layout decision. Existing visual explanation skills cover that need. [Brainstorming](https://github.com/obra/superpowers/blob/main/skills/brainstorming/SKILL.md) | Check whether a user can identify a trade-off that remained unclear in a text sketch. |
| Low · Optimize | Existing measurement decisions and raw samples cover the useful experiment loop. Reject indefinite iteration and automatic resets. [Autoresearch](https://github.com/github/awesome-copilot/blob/main/skills/autoresearch/SKILL.md) | A faster candidate fails correctness. Reject it, preserve unrelated edits and stop at the authorized budget. |
