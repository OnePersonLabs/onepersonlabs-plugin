# Bounded instruction comparisons

Use a comparison when the user requests empirical instruction testing or opts
in when prompted on a substantial edit, consolidation, or audit. Existing checks
and source inspection come first. Ask once upfront whether to test when the user
has not already decided; once empirical testing is chosen, the `WITH`, `BLANK`,
and confirmation rounds have standing authorization without separate per-round
permission prompts. Respect explicit user budgets, and never create permanent
invocation tests or a mandatory CI evaluation gate.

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

## Multi-CLI WITH vs. BLANK harness

Run comparisons from an empty scratch working directory outside any Git
repository so project-level `AGENTS.md` or `CLAUDE.md` files cannot contaminate
either condition. Use the installed frontier CLIs available on the host
(skipping unavailable CLIs and reporting actual coverage). Passing
`--disable-slash-commands` (and `--setting-sources ""` on `claude`) isolates
`AGENTS.md`-only comparisons because it disables skill expansion in print mode;
omit `--disable-slash-commands` (and pass `--setting-sources user` or
`--plugin-dir` on `claude`, or an isolated `CODEX_HOME` with the plugin enabled
on `codex`) when testing `SKILL.md` discovery and execution:

- **Antigravity (`agy`)**: Run
  `agy -p <prompt> --model <current-neon-flagship> --effort high --disable-slash-commands --output-format text`
  (confirm model slug via `agy models`). For `WITH`, stage the candidate plugin
  rules via `install-local.mjs --host antigravity` when testing local edits.
  For `BLANK`, run after `WITH` finishes and wrap `agy plugin disable <plugin>`
  in a `try/finally` that immediately re-enables `<plugin>`. When testing
  tool-using skills in `agy -p` inside an isolated scratch directory, add
  `--sandbox --dangerously-skip-permissions` so `agy`'s OS terminal sandbox
  stays enforced while avoiding non-interactive `request-review` aborts.
- **Claude Code (`claude`)**: Pipe the prompt to
  `claude -p --model opus --effort high --no-session-persistence --setting-sources "" --disable-slash-commands --strict-mcp-config --output-format text`.
  Add `--append-system-prompt-file <candidate-path>` for `WITH` and omit it for
  `BLANK`.
- **Codex (`codex`)**: Pipe the prompt to
  `codex exec --skip-git-repo-check --ephemeral -C <workdir> -m <current-flagship-slug> -c model_reasoning_effort=high -o <out-file> -`
  (confirm model slug from `~/.codex/config.toml` or models cache). Point
  `CODEX_HOME` to isolated `with` (candidate `AGENTS.md` + `.agents/references/`)
  and `blank` (no `AGENTS.md`) directories containing minimal `config.toml`. Copy
  `auth.json` only for the active run and recycle temporary `auth.json` copies
  immediately upon completion (`recycle.py` on Windows when outside the repo).

Batch independent traps into 1--2 dense, realistic prompts per condition (all
CLIs running in parallel per round) rather than one prompt per rule. After
pruning zero-delta rules and fixing regressions, verify the revised file with
**one combined parallel confirmation prompt** covering kept flips and
deleted-rule non-regression; cap follow-up tuning at one targeted wording repair
on any affected CLI.
