# OpenAI plugins and skills

The strongest direct transfer is a rendered audit that ties each finding to a
specific step and control. A second change keeps interactive diagrams and
their explanations synchronized. Both fit existing skills.

## Coverage and limits

The review covered the [Codex marketplace](https://github.com/openai/plugins/blob/main/.agents/plugins/marketplace.json),
the [API-key marketplace](https://github.com/openai/plugins/blob/main/.agents/plugins/api_marketplace.json)
and selected packages from 38 local remote-cache directories. OpenAI describes
a [shared directory](https://developers.openai.com/codex/plugins) for ChatGPT
and Codex. The [public app page](https://chatgpt.com/apps/) returned no readable
listings during this pass. A separate directory search returned 50 results
including Jam and Mobbin. Those names establish discovery only. The
[older skills catalog](https://github.com/openai/skills) directs readers to
the plugin repository.

The comparison uses the local checkout before these edits and public sources inspected on
28–29 December 2026. Upstream links point to moving branches. The public
Product Design package reported 0.1.52 and the cache held 0.1.57. Both describe
step-specific evidence. Plugin Eval reported 0.1.0. Cache versions identify
the inspected material only. They do not establish installed or enabled state.
The [snapshot table](specialist-tools.md#checked-git-snapshots) records upstream
revisions checked during integration. No blanket reuse rights were established.
Gemini's extension declares Apache 2.0. The changes use original wording and
import no external source files.

High priority identifies a concrete gap with a useful check. Medium indicates
overlap or an unverified need. Low indicates substantial existing coverage.
The probes below are proposals unless the fixture results record an observation.

## Recommendations

| Priority | Local owner | Gap and decision | Effect probe | Source |
| --- | --- | --- | --- | --- |
| High | [Design perceptual interfaces](../../plugins/opl/skills/design-perceptual-interfaces/SKILL.md) | The existing workbench checks reported readiness. The new audit checks visible content, rejects stale frames and links each finding to the action that produced it. Keep the user's browser and limit the review to the requested path. | Give the page a ready flag while it still displays Loading. Require a fresh frame for the completed state. | [Product Design audit](https://github.com/openai/plugins/blob/main/plugins/product-design/skills/audit/SKILL.md) |
| High | [Rendered audit](../../plugins/opl/skills/design-perceptual-interfaces/references/audit.md) | The workbench mentions focus without specifying a comparison. Inspect each scanner finding in context, compare visible and semantic order and trace keyboard entry, exit and return. Preserve manual checks and evidence limits. | Reverse the visual order of two buttons. Open a dialog and cancel. Identify the affected elements and the actual return target. | [Chrome DevTools](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/skills/a11y-debugging/SKILL.md), [Gemini accessibility](https://github.com/gemini-cli-extensions/web-accessibility), [WAI dialog pattern](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) |
| High | [Agent instructions](../../plugins/opl/skills/write-agent-instructions/references/skill-packages.md) | The guide identifies discovery cost. Consider a local report that breaks down descriptions, loaded instructions and references. Keep estimates separate from measured usage and preserve behavioral checks. | Compare two equivalent descriptions. Can a maintainer identify the costly portion while retaining routing accuracy? | [Plugin Eval](https://github.com/openai/plugins/blob/main/plugins/plugin-eval/README.md) |
| Medium | Conductor plan-change and rolling-wave-report | Phase plans already link evidence and successor plans. Check whether individual tasks retain links to both the decision and the plan after a split. Preserve Conceptor's ownership of meaning and Conductor's ownership of execution. | Split a task, revise the source and trace each child back to the decision it used. | [Notion spec to implementation](https://github.com/openai/plugins/blob/main/plugins/notion/skills/notion-spec-to-implementation/SKILL.md) |
| Medium | [Build understanding](../../plugins/opl/skills/build-understanding/references/patterns-and-evidence.md) | Existing examples keep assumptions and reset visible. The new selection check ties paths, labels and counts to one selection. Keep static examples simple. | Select A, select B and reset. Count highlighted paths and check that old annotations disappear. | Visualize 1.1.1, advanced-charts.md, local cache |
| Medium | [Codex hook debug](../../plugins/opl/skills/codex-hook-debug/SKILL.md) | Existing reports distinguish active and maintained sources. Where versions matter, consider a compact event record with time, runtime, release and source location. Keep redaction. | Compare identical messages from two releases. Identify the affected version without raw traces. | [Sentry](https://github.com/openai/plugins/blob/main/plugins/sentry/skills/sentry/SKILL.md) |
| Medium | [Human collaboration](../../plugins/opl/skills/human-collaboration/references/protocol.md) | The protocol already owns drafts and delivery. Check whether opening a starter creates a visible work item before submission. Reuse the existing conversation. | Open, cancel and reopen the starter. Look for duplicate conversations or premature work items. | [Creative Production intake](https://github.com/openai/plugins/blob/main/plugins/creative-production/skills/intake/SKILL.md) |
| Medium | [Write](../../plugins/opl/skills/write-as-me/SKILL.md) | The voice guide supplies a baseline. Use relevant samples to resolve register while protecting the current facts and audience. The [writing review](writing-and-humanization.md) owns this change. | Compare formal and casual samples with the same brief. Look for changes in register and accidental import of claims. | Write Like Me 0.1.1, local cache |
| Medium | [Transcribe](../../plugins/opl/skills/transcribe/SKILL.md) and [Debug](../../plugins/opl/skills/debug/SKILL.md) | Speech timestamps already exist. For screen recordings, consider aligning visible actions with dialogue in the requested interval. Preserve local processing and permission boundaries. | A click precedes an error by two seconds. Check whether the report distinguishes timing from causation. | Video Understanding 0.3.6, local cache |
| Low | [Debug](../../plugins/opl/skills/debug/SKILL.md) | First-divergence tracing already covers boundary observations. Add an example only if a real case shows missed evidence. Keep selective probing and repair limits. | Compare diagnosis on a three-layer fixture with and without the example. | [Systematic debugging](https://github.com/openai/plugins/blob/main/plugins/superpowers/skills/systematic-debugging/SKILL.md) |
| Low | [Produce visual explainers](../../plugins/opl/skills/produce-visual-explainers/SKILL.md) | Existing storyboards specify the intended inference. Art direction already explains how geometry and labels express relationships. Keep that rationale with the beat. | Ask a reader what crosses a boundary and why the composition shows it. | Diagram Builder 1.0.0, local cache |

## Rendered fixture results

Playwright 1.61.1 drove a disposable local Chromium headless page. Screenshots,
the browser accessibility tree and keyboard observations were inspected in
memory. The fixture tested the evidence behind the instructions.

1. **Review.** The visible order was Next, Review. The accessibility tree
   listed Review, Next. Tab focused Review. Removing the reversed flex
   direction aligned the visible order with the tree.
2. **Open.** Enter opened the dialog and focused Cancel. The page reported
   readiness while the frame still showed Loading. Only the later frame
   showed Ready to save.
3. **Navigate.** Tab reached Save and Shift+Tab returned to Cancel. Moving
   backward from Cancel produced BODY with document focus false. That sample
   alone cannot establish a background control leak.
4. **Cancel.** Enter dismissed the dialog and focused Next. Removing the
   explicit focus override returned focus to Review.
5. **Select paths.** A highlighted two paths and B highlighted one. Reset
   initially left a zero-count annotation. Clearing the annotation on reset
   removed both the highlights and the count.

These observations establish specific failure cases in a synthetic page.
They provide no scanner results, screen-reader observations, human
comprehension measurements or evidence of agent compliance.
