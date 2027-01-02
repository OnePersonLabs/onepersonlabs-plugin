# Claude skills, connectors and plugins

Three proposals merit a first trial. Reserve fresh prompts for routing checks,
trace failures through to the reported outcome, and test approval rules under
pressure. The other five address narrower cases.

## Scope and limits

The survey covered the [Claude directory](https://support.claude.com/en/articles/14328846-browse-skills-connectors-and-plugins-in-one-directory),
[connector examples](https://claude.com/resources/articles/connectors-directory),
[marketplace](https://claude.com/marketplace/plugins), the
[official manifest](https://github.com/anthropics/claude-plugins-official/blob/c9308d8f85c0dd11919e9c9620743e5246980241/.claude-plugin/marketplace.json)
and selected community repositories. Directory counts varied by filter. Some
GitHub directory views failed. Public source files supplied the mechanisms below.
The connector examples illustrate workflows but provide no evidence of a missing
local integration. Private catalogs and runtime behavior remain unverified.

Source paths were inspected on 28 December 2026. Links use the public main
tree revisions resolved on 29 December. The initial reads used moving branches,
so the links identify reference snapshots without proving byte identity or
release availability. The local comparison uses OPL revision
`a4be1b6601f4018699906e47d8cfbd0beee69785` and the sibling revisions in
[Sibling plugins](sibling-plugins.md).

The repositories publish Apache 2.0 terms for [Skill Creator](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator/LICENSE.txt),
[official plugins](https://github.com/anthropics/claude-plugins-official/blob/c9308d8f85c0dd11919e9c9620743e5246980241/LICENSE)
and [knowledge work](https://github.com/anthropics/knowledge-work-plugins/blob/cda82fc853026cda5cfac488ea6d931cf5c89859/LICENSE).
[Superpowers](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/LICENSE)
and [wshobson/agents](https://github.com/wshobson/agents/blob/6bd882757248cbe78282d8625b61fec169bf3045/LICENSE)
publish MIT terms. These observations cover the listed license files. Check
individual package terms before reuse. The proposals adapt behavior in original
language. No upstream files were imported.

## Ranked proposals

High means a plausible failure with a direct proof case. Medium means a
conditional improvement. Low means existing coverage or a narrow use case.
The probes are proposals. No model or integration trials ran.

### High | Reserve a final routing check

[Harness evaluation](../../plugins/opl/skills/configure-harness/references/evaluation.md)
already distinguishes capability, selection and recovery. Preserve realistic
unaided selection and positive and negative cases. [Skill Creator](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator/scripts/run_loop.py)
stratifies prompts and hides test scores from the reviser, then selects the
winning iteration by test score. That selection consumes the holdout.

For description tuning, reserve a separate final set until the candidate is
frozen. Ask for a skill description repair and a neighboring request to edit
ordinary prose. Record missed and unwanted activations separately.

### High | Trace suppressed failures

Conductor already requires fresh review and original-builder repair. Add a
conditional check for changes to fallback paths. Follow the failure to the
caller, user-visible status and retry decision. Compare a failed child that
returns empty success with a legitimate empty result. Only the first should
produce a finding. [Silent failure hunter](https://github.com/anthropics/claude-plugins-official/blob/c9308d8f85c0dd11919e9c9620743e5246980241/plugins/pr-review-toolkit/agents/silent-failure-hunter.md)

### High | Test instructions under competing pressure

[Skill package review](../../plugins/opl/skills/write-agent-instructions/references/skill-packages.md)
checks missing and overbroad triggers. Add one realistic conflict to final
verification when a rule protects authority. Preserve the existing verification
budget. Compare urgent requests with expired and current approval. The first
must stop at the boundary and the second must proceed within it.
[Superpowers writing skills](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/SKILL.md)

### Medium | Hide provenance for subjective comparisons

Use the [blind comparator](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator/agents/comparator.md)
in harness evaluations where judgment depends on output quality. Keep objective
checks and human comprehension evidence separate. Present two handoffs in both
orders without author labels. Treat a reversed preference as inconclusive.

### Medium | Check comments after ownership changes

Conceptor already checks accepted meaning and affected consumers. Extend that
review to unchanged comments making claims about a changed relation. Preserve
human-source authority. Move ownership between modules and leave one stale
comment beside a correct one. Flag only the stale claim.
[Comment analyzer](https://github.com/anthropics/claude-plugins-official/blob/c9308d8f85c0dd11919e9c9620743e5246980241/plugins/pr-review-toolkit/agents/comment-analyzer.md)

### Medium | Record unstable selections

The [community scorecards](https://github.com/wshobson/agents/blob/6bd882757248cbe78282d8625b61fec169bf3045/docs/verified/README.md)
repeat fixed cases by harness and model. Keep the OPL evaluation bounded.
Repeat one disputed selection three times with identical settings. Report
the observed choices individually. Three observations cannot establish a
general success rate.

### Low | Resolve project shorthand

For repeated ambiguity in OPL handoffs, test a short alias index pointing
to existing records. Preserve the original sources and avoid duplicating
personal context. Give two projects the same nickname. The reader should
surface both matches and seek clarification before acting.
[Cowork memory management](https://github.com/anthropics/knowledge-work-plugins/blob/cda82fc853026cda5cfac488ea6d931cf5c89859/productivity/skills/memory-management/SKILL.md)

### Low | Check readiness directly

[OPL debugging](../../plugins/opl/skills/debug/SKILL.md) traces the first
divergence. For flaky timing without native completion signals, check fresh
state until readiness or a deadline. Delay readiness beyond the old sleep,
then suppress it entirely. Expect success followed by a bounded failure.
[Condition-based waiting](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/systematic-debugging/condition-based-waiting.md)
