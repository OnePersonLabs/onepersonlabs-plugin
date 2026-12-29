# Sibling plugin decisions

## Implementation results

All three high-priority Conductor changes and the five medium-priority
changes landed in the local source checkouts. The sections below the results
preserve the original assessment at the listed baseline revisions.

| Plugin and local revision | Result | Evidence |
| --- | --- | --- |
| Conductor `8998353` | Publish eligible deletions on the left and additions on the right. Keep ambiguous ranges in the review body. | Mock GitHub requests covered replacements, deleted files, unchanged context and a changed head. |
| Conductor `8998353` | Resume only the saved worker on a matching terminal turn. Preserve evidence during pauses and unacknowledged launches. | Provider fixtures covered a newer turn on the same thread, incomplete resume data, a pause during save and missing or changed Claude transcripts. |
| Conductor `8998353` | Trace hidden failures, preview task commits without reverting them and carry decision links into child tasks. | Two instruction trials distinguished failed and empty queries, separated mixed ownership, scoped a child exception and located both sides of a replacement. |
| Conceptor `b9014fc` | Inspect affected comments outside the diff and ask about a case that separates two interpretations. | The trial flagged the stale claim, kept the accurate one and asked whether the public export includes a held invoice. All 21 tests passed. |
| Phlatland `6f67fbf` | Compare subsystem dependencies between two local commits with file evidence. | All 10 tests passed. The installed CLI compared Conductor `1e2ff75` with `8998353` and reported two retained edges, none added or removed. |
| All Your Base `402a7ab` | Keep the existing conflict rule. | The trial chose to look up the operation ID after a lost write response and preserved the decision against replay. |

Run this from the Phlatland checkout to reproduce the comparison.

```powershell
node plugins/phlatland/bin/phlatland.mjs compare --root ../conductor-plugin --base 1e2ff75 --head 8998353
```

The four instruction trials sampled behavior with explicit guidance. They
do not measure automatic skill selection. No live GitHub review was posted
and no production worker was dispatched. Claude requires reconciliation even
if only metadata was appended to the original transcript. Conductor retains
its existing scope check. PDF citation support remains deferred until there
is a source case that requires page-level evidence.

### Local verification and installation

Conductor's installed-package check passed the 300 Node tests, Python PR
feedback checks, package validation and isolated Codex installation. One
earlier run exposed a missing interruption method in the parent-hold test
fixture. That fixture now exercises the coordinator's actual method and
checks the saved child turn. The scope fixture accepted absent configuration
for local work, rejected malformed configuration and required separate
automation authority.

The five relevant skill directories passed structural validation. Conceptor
and Phlatland also passed discovery and file checks in isolated Codex homes.
The local refresh installed Conductor, Conceptor and Phlatland in the
current Windows user's Codex, Claude Code and Antigravity homes. All 16
changed package files matched the source on each host. Codex limits
Conceptor's existing SessionEnd hook to three seconds. The refresh did not
exercise that hook or reload existing sessions. No commits were pushed.

## Original assessment and scope

The following paths are relative to each sibling's plugin directory under
`plugins/`. The comparison used local source on 29 December 2026.

| Checkout | Revision |
| --- | --- |
| conductor-plugin | `1e2ff75155748b3342e71dbb7ed53da15d844ea0` |
| conceptor-plugin | `3c9003745a7726985451c3e55a8a71cff90faa2d` |
| all-your-base-are-belong-to-us-plugin | `402a7ab651957c0ab5cf639c5efa942bad3acef2` |
| phlatland-plugin | `d19e183df0610d72b2ea1133c8d91b8685554e78` |

High priority indicates a concrete risk to correctness or authority. Medium
indicates a conditional gap. Low indicates existing coverage or an unproven
need. Only the diff parser probe ran. The other proof cases describe expected
behavior. These are recommendations for the owning repositories.

## Conductor

### High | Repair diff location handling

`lib/prompts.mjs` accepts a path and line range without a side.
`lib/github.mjs` adds both context and additions to the set of allowed
lines, skips deletions and always submits `RIGHT`. A local call to
`parseChangedLocations` with one context line and one replacement returned
`[1, 2]`. Only line 2 was added. This establishes the parser behavior
without posting a review.

Carry side through the finding contract and validate path, side and line
against the reviewed diff. Keep the full Markdown finding when an inline
location is ambiguous. Preserve the existing head and receipt checks.
Test a replacement at the same number on both sides, a deleted file and
an unchanged context line. Only changed lines should qualify, each on its
own side. [Gemini PR review](https://github.com/gemini-cli-extensions/code-review/blob/dd1a10d2c9d07b2ebade866590fdfa59cd8f9d04/commands/pr-code-review.toml)

### High | Verify interruption identity before resuming

`lib/coordinator.mjs` records the interrupted phase, role and turn.
`settleRunnerInterruption` checks preparation, thread presence and process
liveness before clearing the active turn. It does not compare the saved
turn with the provider at that point. Other handoff paths already compare
turn IDs. The [Ralph stop hook](https://github.com/anthropics/claude-plugins-official/blob/c9308d8f85c0dd11919e9c9620743e5246980241/plugins/ralph-loop/hooks/stop-hook.sh)
illustrates validating persisted state before continuing. Its iteration
counter cannot establish provider identity.

Verify the actual resume path before changing it. Feed a saved interruption
for turn A and a provider reporting turn B on the same thread. A mismatch
must retain recovery evidence and prevent dispatch. A matching stopped turn
should remain resumable under existing authority. If the downstream path
already blocks the mismatch, retain it and document the proof.

### High | Add a conditional failure trace

`lib/prompts.mjs` requires concrete consequences and
`skills/review-change/SKILL.md` preserves independent review and builder
repair. When a change introduces error suppression, require a trace from
the failure through the fallback to the caller's reported outcome.
Compare an unavailable provider returning an empty list with a successful
empty query. The first must expose the failure or a justified recovery.
[Silent failure hunter](https://github.com/anthropics/claude-plugins-official/blob/c9308d8f85c0dd11919e9c9620743e5246980241/plugins/pr-review-toolkit/agents/silent-failure-hunter.md)

### Medium | Preview task commits

`skills/apply-change/SKILL.md` records task-start HEAD and reviews the
cumulative diff. A range can contain other work. Adapt the
[Google Conductor revert preview](https://github.com/gemini-cli-extensions/conductor/blob/6e8f9a860bcdd6a2c423473c12e745200688c633/skills/conductor-revert/SKILL.md)
as a read-only history inspection when a user asks what a task changed.
Show confirmed commits and uncertain ownership separately. Preserve the
existing review range and require separate authority for any reversal.
Test two task commits around an unrelated commit and a mixed commit.
Only the two confirmed commits belong in the proposed set.

### Medium | Preserve source links when splitting work

`skills/plan-change/SKILL.md` requires source evidence and
`references/issue-context.md` recovers parent and child context.
Adapt the [Notion link pattern](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/notion-spec-to-implementation/SKILL.md)
to keep each resulting task traceable to its governing decision and parent
plan. Preserve the existing decision owner. Split a request with a shared
constraint and one child-specific exception. Each child should recover the
shared constraint and only the affected child should inherit the exception.

### Low | Retain the existing scope check

`bin/conductor.mjs` dispatches `check-scope` to `checkWorkScope`.
`references/repository-scope.md` distinguishes local, issue and automation
prerequisites and explicitly separates capability from authority. Keep this
owner. Check a Git checkout with absent configuration, then malformed
configuration. Local work should pass only in the first case. Neither
result should authorize dispatch.

## Conceptor

### Medium | Inspect unchanged comments affected by a decision

`skills/judge-change/SKILL.md` already names affected consumers.
`lib/check.mjs` validates citations and import restrictions. Add a narrow
review of comments that assert an affected relation, even outside the diff.
Use the human source to judge the claim. Move ownership and leave a stale
comment in a consumer. Flag the stale claim while retaining accurate comments.
[Comment analyzer](https://github.com/anthropics/claude-plugins-official/blob/c9308d8f85c0dd11919e9c9620743e5246980241/plugins/pr-review-toolkit/agents/comment-analyzer.md)

### Medium | Use a concrete case to resolve ambiguity

`skills/judge-change/SKILL.md` already asks a self-contained question
when evolution and break are ambiguous. `skills/reconcile-and-learn/SKILL.md`
distinguishes teaching examples from human decisions. Add one case where
the two interpretations yield different outcomes. For an ambiguous export
request, ask whether a held record appears in a public export. Preserve the
original decision until the user clarifies it.

### Low | Defer PDF anchors pending a source case

`lib/graph.mjs` enumerates Markdown and extracts heading excerpts.
`lib/check.mjs` checks file existence and returns early when a source
is missing from the index. A PDF path alone therefore cannot establish a
verified page citation. Keep verbatim Markdown sources. If a live use case
requires PDF evidence, first test a duplicated passage on two pages and
a revised document. Require a stable document revision, page and excerpt
or report the anchor unresolved.

## All Your Base

### Low | Retain multi-donor conflict resolution

`skills/assimilate/SKILL.md` already requires a distinguishing case.
`skills/assimilate/references/campaign-state.md` records alternatives,
rationale, affected interfaces and superseding decisions. Keep coordinator
ownership. Give two donors conflicting retry rules and simulate a lost
response after a successful write. The decision should identify which
rule prevents a duplicate and preserve the evidence on resume.

## Phlatland

### Medium | Prototype dependency baselines

`lib/scan-abc.mjs` records import edges and witnesses.
`lib/manifold.mjs` renders current dependency flow and
`lib/scan-git.mjs` collects recent churn. A churn count cannot establish
when a dependency appeared. Compare two explicitly selected revisions
using the same scanner and subsystem classification. Preserve current
edge witnesses and distinguish missing baseline data from an empty graph.
Add one import, remove another and leave a third unchanged. A rename
within one subsystem should produce no new subsystem edge.
