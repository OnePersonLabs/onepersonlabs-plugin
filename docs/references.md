# Project reference catalog

## Anchor human replies to the text the reader selected

**Scope** Covers passage replies and read marks in the
[Human Collaboration conversation](../plugins/opl/skills/human-collaboration/references/conversation.md).

**Source and fit** The [W3C Web Annotation Data Model](https://www.w3.org/TR/annotation-model/#text-quote-selector)
defines quote selectors with the selected text and surrounding context, alongside
position selectors. This supports revisiting the exact claim a reader answered
and distinguishing repeated passages.

**Adaptation** Store quote and position against the exact item revision in
the local conversation model. Keep the original anchor if a revised passage
can no longer be matched safely.

## Qualify open-source projects with evidence, not a single score

**Scope:** The project-health comparison in the
[`research-solutions` skill](../plugins/opl/skills/research-solutions/SKILL.md)
and its [qualification guidance](../plugins/opl/skills/research-solutions/references/evaluate-and-record.md#evaluate-open-source-projects).

**Sources and fit (checked 2026-11-18):**
[Linux Foundation LFX Insights](https://insights.linuxfoundation.org/docs/metrics/health-score/)
identifies available project trends; the
[CHAOSS viability guide](https://www.chaoss.community/practitioner-guide-viability/)
helps interpret health signals against the intended use;
[OpenSSF Scorecard's checks](https://github.com/ossf/scorecard/blob/main/docs/checks.md)
identify supply-chain security signals and limits. The combination helps distinguish
maintenance and community activity from risks that affect adopting a project.

**Adaptation:** Use only signals that could change the choice and verify them
against release, issue, or advisory evidence. The plugin does not run these
services or combine their results into a score. This keeps the workflow usable
when coverage is incomplete or additional checks would not change the decision.

## Write through a misunderstanding or negotiation

The [writing skill's correspondence guidance](../plugins/opl/skills/write-as-me/references/tactical-empathy.md)
adapts Chris Voss's [description of labels, mirrors and questions](https://www.blackswanltd.com/newsletter/the-9-field-tested-no-fail-strategies-to-help-you-succeed-in-your-next-negotiation)
and his [advice on leaving room for an email reply](https://www.blackswanltd.com/newsletter/the-most-important-phrase-to-master-for-tough-negotiations).
Use these techniques when the recipient can correct a reading or explain a
constraint. This keeps the author's decision and the recipient's freedom to
disagree clear in a short written exchange.

## Evaluate skills without reusing selection evidence

The [comparison guidance](../plugins/opl/skills/write-agent-instructions/references/behavioral-tests.md)
adapts Anthropic's [Skill Creator loop](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator/scripts/run_loop.py)
and [Superpowers pressure cases](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/SKILL.md).
Reserve unseen cases after choosing a description and compare each check across
repeats. [Plugin Eval](https://github.com/openai/plugins/blob/e9ae26d8afef9899c8e7cf6b3d50b1755d337cf3/plugins/plugin-eval/README.md)
informs [skill package cost review](../plugins/opl/skills/write-agent-instructions/references/skill-packages.md).

## Check behavior at the point of use

The [December 2026 source snapshots](assimilation/specialist-tools.md#checked-git-snapshots)
and [comparison matrix](assimilation/capability-matrix.md) record the sources,
local owners and differentiating cases for author voice, document lookup,
incident review, rendered audits, synchronized diagrams and timed captions.
[W3C form guidance](https://www.w3.org/WAI/tutorials/forms/instructions/)
informs [persistent input help](../plugins/opl/skills/write-ui/SKILL.md).

For [Antigravity previews](../plugins/opl/skills/refresh-local-plugins/SKILL.md#inspect-antigravity-skill-names),
use Google's [skill fields](https://antigravity.google/docs/skills/) and
[discovery order](https://antigravity.google/docs/customization-discovery/#which-customization-wins).
Distinguish a folder exclusion from a declared name and a potential overlap
from live selection. Recheck the host rules if discovery paths change.
