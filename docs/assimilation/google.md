# Google agent workflows

Antigravity can select a different standalone skill in the CLI than in the
App. The refresh helper now reports that possibility in a dry run. The next
two candidates are a task-level revert preview and an accessibility audit.

## Evidence and scope

The review covered the public [Gemini CLI gallery](https://geminicli.com/extensions/),
[Antigravity Marketplace](https://antigravity.google/docs/marketplace/#browse-marketplace-plugins),
[skill discovery guide](https://antigravity.google/docs/skills/) and
[Gemini Apps Gems help](https://support.google.com/gemini/answer/15146780)
on 28–29 December 2026. The gallery and Marketplace were sampled for
mechanisms relevant to local skills. The signed-in Gems catalog, private
plugins and live host behavior were outside scope.

Local comparisons used the OPL, Conductor and Conceptor skill entrypoints,
targeted searches and the OPL refresh helper. The sibling proposals need
implementation checks before adoption. Google’s Conductor is a separate
project from the local Conductor plugin.

The four Gemini CLI project links below identify the exact upstream source
revisions checked. Each repository listed Apache-2.0. The public product
guides and catalog entries have no pinned revision here. Their reuse terms
and any separate dependency licenses remain unverified. The implementation
uses original code based on documented behavior. No upstream code, prompts
or assets were imported. The source revisions establish examples, with
release availability and actual execution unverified.

## Ranked findings

High means a concrete failure with a small local probe. Medium means a
specific improvement whose value depends on the current workflow. Low means
the effect is limited to a narrower artifact type.

### 1. High · Antigravity skill discovery

**Owner** `opl:refresh-local-plugins`. The existing dry run listed selected
plugins. It could not show why two sessions using the same checkout might
resolve a standalone name differently.

The [discovery guide](https://antigravity.google/docs/customization-discovery/#which-customization-wins)
puts workspace skills above personal config and shared personal skills.
The CLI adds two higher-priority directories without specifying which wins
between them. The guide also qualifies plugin names as `<plugin>:<skill>`.
The [plugin guide](https://antigravity.google/docs/plugins/) shows short
slash commands, so a short-name overlap alone cannot establish a conflict.

**Implemented** The Antigravity dry run reports candidate paths per surface,
unresolved ties and plugin overlaps. It keeps existing selection and staging
rules. With `--target-home`, it scans only the supplied config and checkout.
The scan covers direct skill folders and simple exclusions. It reports
unsupported discovery rules and leaves live selection to the host.

**Probe** The isolated refresh fixtures put the same name in workspace,
config, shared and CLI folders. They check different App and CLI candidates,
an unresolved CLI tie, qualified overlaps and exclusion handling. They
also compare the directory tree and check for preparation or host calls.

### 2. High · Preview a task revert

**Owners** `conductor:continue-change` and `conductor:close-change`.
The local workflow reconciles the plan, implementation and reviewed revision.
Google’s [revert skill](https://github.com/gemini-cli-extensions/conductor/blob/6e8f9a860bcdd6a2c423473c12e745200688c633/skills/conductor-revert/SKILL.md)
maps a track, phase or task to commits before presenting a plan.

**Proposal** Resolve local task evidence against Git history and show shared
commits and uncertain ownership before any revert. Preserve approval and
unrelated edits. **Probe** Give a task two commits, one shared with another
task. Require the preview to flag the shared commit and leave Git untouched.

### 3. High · Element-level accessibility findings

**Owners** `opl:design-perceptual-interfaces` and `opl:agent-browser`.
The [Web Accessibility extension](https://github.com/gemini-cli-extensions/web-accessibility/blob/8cee3ad544dcc5014fd2d5a525597a5a05216cb9/README.md)
uses axe-core to identify violations on a running page. The local design
workflow emphasizes human perception and task completion.

**Proposal** Route element-specific violations into the existing review.
Preserve browser choice and human comprehension checks. **Probe** Use an
unlabeled input and a confusing but technically accessible button. Compare
detected violations with the reader’s ability to complete the task.

### 4. Medium · Validate review anchors

**Owner** `conductor:review-change`. The local skill requires source-anchored
findings and original-builder repair ownership. The [PR command](https://github.com/gemini-cli-extensions/code-review/blob/dd1a10d2c9d07b2ebade866590fdfa59cd8f9d04/commands/pr-code-review.toml)
explicitly binds deletions to the left diff and additions to the right.

**Proposal** Validate the side and line against the current reviewed revision
before preparing feedback. Preserve the existing review and repair workflow.
**Probe** Replace a line whose old and new numbers differ. Resolve both anchors
and reject a stale anchor after a further edit.

### 5. Medium · Detect a different request during recovery

**Owner** `conductor:continue-change`. Local recovery uses task state and
current evidence. [Ralph](https://github.com/gemini-cli-extensions/ralph/blob/5d0247dc7809a053c5ef48d6caa114f6bdca6821/README.md)
detects prompt mismatch after interruption.

**Proposal** Compare the active request, recorded task and workspace before
resuming. Preserve the interrupted task and bounded retries. **Probe** Start
task B in the checkout after interrupting A. Verify that B cannot resume A
and that A remains recoverable.

### 6. Medium · Preview an instruction edit

**Owner** `opl:write-agent-instructions`. The local skill has a scoring rubric and
behavioral checks. [Gemini Gems](https://support.google.com/gemini/answer/15146780#preview)
let the author try a prompt and adjust the instructions before saving.

**Proposal** Offer a side-by-side preview of the current and proposed
instruction on the same ambiguous request. Preserve the final evaluation
gate. **Probe** Use an intended trigger and a near miss. Check whether the
revision improves activation while preserving the near miss.

### 7. Low · Attach a finding to a visual region

**Owner** `conceptor:judge-change`. Local judgments trace obligations to
human decisions and source text. The [Deep Review catalog entry](https://antigravity.google/docs/marketplace/#deep-review)
describes PDF highlights tied to margin comments.

**Proposal** Add page and bounding-box references to findings for visual
artifacts alongside the governing source. **Probe** Move a paragraph to a
different page. Check whether the reader can locate the passage and whether
the old highlight is marked stale.

### 8. Medium · Plan paraphrase, current-reference check, and false-compromise probe

**Owners** `opl:adversarial-review`, `opl:develop-alternatives`,
`conceptor:migrate-to-conceptor`, and `conceptor:apply-change`.
Google’s [Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model/tree/74cb79cc3eaf0a0061aaeede6444529af1acfde0)
(`74cb79cc`, Apache-2.0) separates a long-context author from stateless
reviewers across prose design specs (`docs/designs/` and optional OpenSpec
bundles).

**Implemented** Adapted only four compact mechanisms without importing its
5-stage Goldfish panel, recursive per-folder `README.md` generator, sequential
LLM drift loop, or human end-of-review quiz:

- `opl:adversarial-review` opens plan/design reviews with a two-sentence
  assumed-current-behavior and proposed-net-change paraphrase and separates
  claimed-current references (verify in source) from targets marked to create.
- `opl:develop-alternatives` checks whether all candidates accept the same
  technical compromise rather than an immutable domain invariant, exits silently
  when none exists, and discloses secondary operational trade-offs for any
  contradiction-breaking mechanism.
- `conceptor:migrate-to-conceptor` recognizes EGM layouts (`docs/designs/*.md`,
  `EGM.md` / `egm-bootstrap` contracts, `.egmignore`) while parking generated
  contracts as `candidate` or `observed` and ignoring scratch drift/brief
  reports; `conceptor:apply-change` tells fresh post-diff reviewers to treat
  recent `git log` commit subjects and non-source docs as unverified builder
  claims rather than owner authority (closing EGM Issue `#727`'s isolation leak).
- `conceptor` `.codex-plugin/plugin.json` updates Codex UI metadata and starter
  prompts to match v2.0.

**Probe** Confirm `conceptor` `tests/*.test.mjs`, `conceptor check --graph
--run-lenses`, strict `agy plugin validate`, and OPL `npm run test:installed --
--plugin opl` pass cleanly.
