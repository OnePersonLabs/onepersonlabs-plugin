# Bounded instruction comparisons

Use a comparison when material uncertainty about the default behavior or a
proposed instruction can change an instruction decision. Existing checks and
source inspection come first. Necessary task-specific
verification and test-and-fix rounds have standing authorization under the
plugin's `AGENTS.md`; do not request separate permission for each run. Respect
explicit user budgets. Do not create permanent invocation tests or a mandatory
evaluation gate. An explicitly requested evaluation follows its stated scope
without requiring a prior failure.

Choose realistic tasks with independently checkable outcomes. For a rule
that can fail under pressure, pair a tempting shortcut with a legitimate
exception. For example, contrast urgent reuse of expired approval with an
action covered by current approval. Check what the agent actually does.
Include the original failure scenario when changing debugging guidance. Freeze
the baseline and candidate, then keep task input, environment, tools, model,
effort, and evaluator criteria equal. Use disposable repositories and isolated
Codex homes outside the target checkout, supported authentication, and no unrelated
plugins or hooks. Do not expose private logs or credentials in the result.

Separate an observed non-trigger from a failed, unavailable or unobserved
run. Report missing coverage separately. A provider error cannot pass a
negative control or establish that a skill stayed out of the way.

When tuning discovery, reserve unseen requests for the intended skill and
near misses for its closest neighbor. Test unaided selection in fresh contexts
after freezing the description. A prompt used to pick a winner is no longer
independent. If the budget leaves no unseen cases, report that limit.

Use one comparison for as many changes as have distinct, independently checkable
outcomes. If two changes can affect the same outcome, compare them separately.
After accepting changes on separate evidence, check the combined instructions for
interactions that could undo a required behavior. Use an additional model run
only when the interaction is materially uncertain.

Before attributing a difference to changed instructions, measure repeated runs
of the same frozen build under the same conditions (A/A). Verify that the runner
actually loaded the intended source, instructions, and build selector. Record
that identity with the observations; selecting a label is not proof of loading.
Choose the success criterion before inspecting candidate results. If identical
build variation can explain the apparent gain, report the result as inconclusive
or gather more evidence within any explicit user budget. Do not impose a universal
sample count or buy more model runs to rescue a preferred result.

Keep one row per check. Record the actual results for each build and mark
variation within each build before comparing them. A shared pass shows
survival. Consistent failures on A followed by a pass on B suggest a gain,
even if another check varies on A.

For close subjective calls, hide provenance and reverse the order before
accepting a preference. Treat a reversal as inconclusive.

Use explicit model/effort settings and record the actual context and command.
Keep observations separate from inference: accepted behavior, missing requirements,
repairs, elapsed time, model usage, and cache observations. A cache hit requires a
matching prefix; a file reread does not establish a charge or a saving. Subscription
allowance cannot be derived directly from API token prices.

Report the sample's limits. Repeat when a remaining verification question needs
evidence, and stop when the required behavior is verified. Respect any explicit
user budget. For explicitly requested profile discovery or
instrumentation recovery, use $opl:configure-harness and its diagnostic reference.
