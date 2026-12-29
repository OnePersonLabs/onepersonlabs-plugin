# Implementation and ownership

The baseline is OPL revision `a4be1b6`. The campaign changes OPL only. The [comparison matrix](capability-matrix.md) records what to keep when several sources overlap. The [verification record](verification.md) separates observed outcomes from intended effects.

## Instruction changes

- **Instruction authoring** separates discovery cost, body cost and reached references. Comparisons use unseen neighboring requests when tuning, observable pressure cases, and one row per check. Existing configuration and optimization owners still control execution and budgets.
- **Writing** uses supplied samples from the relevant venue, preserves corrections and avoids unsupported outcomes. A documentation check starts at a reader's likely entry point. Form help survives entry and validation. No author profile, sample archive or global rule was added.
- **Debug and review** align releases, resources, recordings and observed failures. The review follows fallback results into the dependent action. A handoff can identify a useful implementation and its limiting constraint.
- **Visual review** uses a conditional [audit reference](../../plugins/opl/skills/design-perceptual-interfaces/references/audit.md). The existing explanation skill checks that related views stay synchronized. No browser choice or scanner installation is implied.

## Executable changes

- [Transcribe](../../plugins/opl/skills/transcribe/SKILL.md) creates speaker turns and SRT cues from the same annotated words. Transcript JSON and Markdown retain turn grouping. SRT groups break at speaker changes, pauses, sentence boundaries and display limits. Missing word timing preserves segment boundaries. Review warnings go to standard error. No new command-line arguments or provider are required.
- [Plugin refresh](../../plugins/opl/skills/refresh-local-plugins/SKILL.md#inspect-antigravity-skill-names) adds `skillDiscovery` to Antigravity dry-run JSON. `collisions` separates App and CLI candidates. `pluginOverlaps` describes qualified names. `roots` and `issues` expose coverage. This preview does not install anything or establish the active skill in a running host.

## Integration decisions

The root owns shared instructions, acceptance evidence and refresh. Topic owners handled writing, debugging, visual review, captions and discovery separately. Consolidated changes received independent source review. The OPL phase added no runtime service, persistent evaluation harness, third-party package or automatic research job. The [sibling results](sibling-plugins.md) cover the subsequent changes in their own checkouts.

If a change needs revision, use the ownership above to isolate the affected behavior, compare it with the [survival cases](capability-matrix.md), and rerun the affected checks. Preserve unrelated changes and refresh only the selected plugin after verification.
