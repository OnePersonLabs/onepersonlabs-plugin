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
