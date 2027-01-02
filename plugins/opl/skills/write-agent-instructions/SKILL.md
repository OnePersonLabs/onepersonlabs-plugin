---
name: write-agent-instructions
description: Create, revise, consolidate, audit, or score AGENTS.md files, skills, references, tool descriptions, subagent briefs, peer agent messages, and out-of-process CLI agent launch prompts. Resolve conflicting rules, incorrect activation, duplicated guidance, and missing behavioral requirements.
---

# Agent instructions

Treat an instruction system as a production control surface. Make future agents
take a predictable process without forcing identical output.

## Choose the Mode

- **Author or update** when the user asks to create, change, consolidate, or fix
  instructions. Preserve unrelated user changes and review the resulting system.
- **Audit** by default when the user asks to review. Inspect and report without
  editing.
- **Score** when the user asks for a score, grade, comparison, or quantitative
  readiness assessment. For a combined update and score request, update first
  and score the final state.
## Establish the Instruction System

Before editing, identify the requested behavior, its intended scope, and the
nearest current owner. Read the target, applicable `AGENTS.md` files, pointers,
callers, hooks, validators, tests, metadata, and relevant dirty diff. Search for
duplicate or contradictory guidance before adding another rule.

For current Codex product or format claims, use official OpenAI documentation.
Prefer installed source and executable help for local tool behavior.

For instruction prose, use [$opl:write-technical](../write-technical/SKILL.md).
This skill owns the instruction system; that skill supplies precise wording.
For parent-to-subagent briefs, peer agent messages, and out-of-process CLI
agent launch prompts (`codex exec`, `claude -p`, headless workers), read
[references/agent-briefs.md](references/agent-briefs.md). Session-to-session
continuation documents use `$opl:handoff`.
Preserve quotations, code, identifiers and commands exactly. Embedded human-facing
artifacts retain their own audience and voice. Reuse loaded guidance without
reciprocal dispatch.

## Select the Surface

Place each meaning at the narrowest surface that still loads whenever it is
needed:

| Behavior                                                             | Owning surface                                                                             |
| -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| Baseline stance or constraint needed on every in-scope task          | The nearest applicable `AGENTS.md` or `CLAUDE.md`                                          |
| Reusable task-specific judgment or semantic workflow                 | A model-invoked skill when automatic discovery is valuable; otherwise a user-invoked skill |
| Conditional detail needed by only one branch                         | A routed reference loaded from its owning instruction file                                 |
| Mechanically checkable invariant or repeated deterministic operation | A hook, validator, test, or script, with prose only for non-obvious intent                 |
| Skill discovery policy or UI metadata                                | Skill frontmatter and `agents/openai.yaml`                                                 |
| Fact cheaply discoverable from code, config, or command output       | The environment as source of truth; add prose only for the hidden reason or gotcha         |

Apply scope by meaning. Global preferences belong in global guidance;
repository conventions belong at the repository root; module-specific rules
belong near the module. Do not trap always-needed behavior behind skill
selection, and do not keep a task-specific workflow always loaded.

When any skill package is in scope, read
[references/skill-packages.md](references/skill-packages.md). When scoring a
skill, also read
[references/scoring-rubric.md](references/scoring-rubric.md).

When consolidating project rules or reusable lessons, read
[project knowledge](references/project-knowledge.md). Preserve the existing owner,
situation-based retrieval, evidence limits, and citations that affect decisions.

## Context Pointers

A **context pointer** is always-loaded wording that names out-of-context
material and states when to reach it. A skill description and an `AGENTS.md`
line that routes to a reference are both pointers. Their wording determines
whether the material is reached reliably.

- Front-load the leading use case or trigger word.
- Encode one trigger per genuine workflow branch; collapse synonyms for the
  same branch.
- Name the scope and useful boundaries without turning the pointer into an
  exhaustive capability list.
- Keep mandatory behavior inline when a sharpened pointer still cannot make
  routing reliable.

## Information Hierarchy

Every instruction spends **context load** when it is always present and
**human cognitive load** when a person must remember how to reach it. Spend
always-loaded context on invariant behavior and short, discriminating pointers.
Spend human choice where human judgment is meaningful.

Arrange content by when it is needed:

1. Put the shared ordered actions in the entrypoint.
2. Keep short reference material beside the step or decision it supports.
3. Disclose substantial branch-specific rules, schemas, examples, or procedures
   behind a pointer and load only the selected branch.

Split by invocation only when a branch needs an independent trigger. Split by
sequence only when visible later steps cause premature completion of a fuzzy
earlier step. Otherwise, prefer co-location: keep a concept's definition,
rules, and caveats together.

Derive checkable completion criteria from the authorized behavior. Preserve every
required condition; do not add obligations merely to make a step testable. Identify
a missing consequential decision instead of inventing one.

## Write for Behavioral Force

Use **leading words**: compact concepts already present in the model's
pretraining that anchor the intended behavior. Repeat the token where it
reinforces execution or invocation, not the surrounding explanation.

Write the positive target behavior. Use a prohibition only for a real
guardrail that cannot be expressed positively, and pair it with the safe path.
Match specificity to risk: constrain fragile, permission-sensitive operations;
state outcomes and decision criteria where multiple approaches are reasonable.

Keep one source of truth for each meaning. Replace a bad instruction rather
than adding a counterweight. Delete tutorials, motivational prose, history,
restated environment facts, and sentences that do not change model behavior.
Treat size as an attention cost, not a quality signal.

## Justify each instruction against the default behavior

For authoring, updates, and audits, account for every instructive line and
significant clause in the affected files. Apply this to `AGENTS.md`, `SKILL.md`,
and instruction references under skill `references/` and `.agents/references/`.
For each, identify what the agent would do without it, what supported change
in behavior the instruction supplies, and why it belongs on that surface.
Use evidence from governing instructions, existing behavior, source, or
representative cases. Preserve material conditions, exceptions and permissions,
and keep one owner for each rule.

Work in meaningful groups. Start with deletion and retain it when the required
behavior survives. If deletion loses a material requirement, try the smallest
replacement that restores it. Revert a proposed edit when its gain is
insufficient for its cost or risk. Batch as many independent changes as you can
attribute to distinct behaviors. Separate changes whose effects could mask or
explain each other, then check that the accepted changes still work together.

Measure only when a material uncertainty about agent behavior can change the
decision. Read [bounded comparisons](references/behavioral-tests.md) for that
case. Use deterministic evidence for structure and facts, and report the limits
of the evidence for behavior.

## Complete the Work

For authoring and updates, review the proposed changes and affected dependencies.
Fix unresolved references, placeholders, and duplicate or conflicting rules in
the proposed text, including necessary companion edits. Report unrelated defects
without expanding the cleanup scope.

For an audit or update, report findings ordered by consequence with file
evidence, then validation, residual risk, and a concise change summary when
files changed. For authoring work, explain any consequential surface-placement
decision.

When edited records claim repository paths or commits, use
[document evidence checks](../handoff/references/evidence-checks.md) before treating
those citations as verified. Adjudicate reported historical references; the
checker does not establish the truth of the prose.

Validate syntax and metadata with the repository's current validators, run
focused tests for affected hooks or scripts, and use behavioral evaluation only
when wording itself is the uncertain mechanism. Do not add static wording tests
that merely freeze prose.
