# Codex configuration and hooks

This guide is for people who want to understand what OnePersonLabs changes in
Codex, tune their setup, or diagnose a startup notice. OnePersonLabs provides
skills and several local hooks. Its compatibility check is advisory guidance,
not a security boundary or a deterministic command gate.

## Choose the right configuration owner

- Use **[$onepersonlabs:configure-harness](../skills/configure-harness/SKILL.md)** to inventory the selected Codex home and prepare or diagnose user-level Codex settings. It distinguishes plugins, skills, tools, instructions, and effective configuration. It does not automatically install a capability or change an external account.
- Use **[$onepersonlabs:update-instructions](../skills/update-instructions/SKILL.md)** to check and update OnePersonLabs' global `AGENTS.md` instructions. It does not configure `config.toml`.
- Use **[$onepersonlabs:codex-hook-debug](../skills/codex-hook-debug/SKILL.md)** when a particular hook is missing, untrusted, fails, or returns unexpected output. It identifies the active host, Codex home, event, matcher, and owning definition before recommending a repair.

Treat a listed or installed capability as different from an enabled capability.
An available tool can still be unauthenticated, unavailable to the current
host, or unusable for a particular task.

## Inspect or repair OnePersonLabs' managed Codex defaults

For generated agent tools, use the separate [$onepersonlabs:python-scripting](../skills/python-scripting/SKILL.md).
Its settings do not belong in Codex's `config.toml`; see [agent-tool storage](#agent-tool-storage).

The installed plugin provides a read-only check and an explicit repair command.
Run them with Python 3.11 or newer and the
[installed plugin directory](getting-started.md#find-the-installed-plugin-directory).
In PowerShell:

```powershell
$pluginRoot = "<installed OnePersonLabs plugin directory>"
python "$pluginRoot/scripts/codex-config-check.py" check
```

Inspect the report before changing settings. When the repair is authorized, run:

```powershell
python "$pluginRoot/scripts/codex-config-check.py" fix
```

On POSIX, use `python3` and the installed plugin path. By default, the checker
uses the active `CODEX_HOME`, or the standard user Codex home when it is unset.
Use `--home PATH` only when you intend to inspect or repair that specific home.
The commands print a JSON report. `check` reports whether the managed baseline
matches. `fix` explicitly reconciles it and verifies the result; it does not
perform an install or load the changed settings into an already-running task.

The managed baseline is defined in
[`config.defaults.toml`](../config.defaults.toml). It enables agents and the
`apply_patch_preserve_line_endings` feature. Missing child model and reasoning
preferences receive Luna/high. The checker preserves an explicit child model or
effort independently, so a custom model can retain the default effort and vice
versa. It does not change the root model or reasoning preference.

Choose both model and effort for the worker's task. Context is a separate choice:
relevant parent history can help a continuing collaborator, while a fresh brief
can suit bounded work or independent review. The current spawn tool permits
explicit model/effort overrides only for fresh children. A selected role can
override model settings after task choices and child defaults. Check the active
tool and the child's own runtime metadata before claiming what ran; written
settings and a successful spawn do not establish the selected runtime model.
See [subagent guidance](../skills/configure-harness/references/subagents.md) for
the supported precedence, context and cost limits.

The package ships two Codex agent profiles for Slop Buster:

- [`onepersonlabs-slop-reader`](../agents/onepersonlabs-slop-reader.toml) uses Luna/medium for bounded source-evidence review.
- [`onepersonlabs-slop-analyst`](../agents/onepersonlabs-slop-analyst.toml) uses Sol/high for an assigned failure-pattern question.

The checker registers profiles from the installed package and checks their
source paths. It only replaces or removes a profile entry when its `config_file`
path proves OnePersonLabs ownership; a matching name by itself is not enough.
User profiles and unrelated settings remain in place.

An explicit configuration transaction keeps its receipt and any prior bytes
under `<CODEX_HOME>/onepersonlabs/harness/transactions/`, or under
`~/.codex/onepersonlabs/harness/transactions/` when `CODEX_HOME` is unset. Keep
the returned receipt if you may need to roll back. The transaction helper restores only
files that still match the transaction's written version; it preserves files
that changed afterward and reports a conflict for inspection.

## Know which copy changed

| State                  | What it establishes                                                                               |
| ---------------------- | ------------------------------------------------------------------------------------------------- |
| Written and checked    | The source checkout contains the change and its stated verification.                              |
| Published              | The commits are available remotely; an open PR still awaits landing.                              |
| Landed                 | The accepted branch contains the change, with required checks and review complete.                |
| Installed              | The selected Codex home has a refreshed plugin copy and its reported trust state.                 |
| Loaded in a fresh task | That new task can discover the installed components; earlier tasks retain already-loaded context. |

Each transition needs its own evidence. A source edit does not update an installed
copy, and plugin installation does not replace global instructions. Use the
[$onepersonlabs:refresh-local-plugins](../skills/refresh-local-plugins/SKILL.md) for source installations
and the procedure below for the instruction file.

## Agent-tool storage

Generated Python tools for agent-side work live under the active Codex home's
`agent-tools` directory. On a default Windows installation this is
`C:\Users\<user>\.codex\agent-tools`; `CODEX_HOME` selects another home.
The sibling directories are `hot`, `cold` and `temp`. Each Codex home has its
own store, shared across its projects and separate from plugin installations.

| Tier | Age threshold | Count threshold | Cleanup action |
| --- | --- | --- | --- |
| Hot | 60 days | More than 100 scripts | Move eligible oldest overflow to cold |
| Cold | 180 days | More than 400 scripts | Delete eligible oldest overflow |
| Temp | 14 days | None | Delete eligible scripts |

Hot and cold cleanup require both age and count conditions. They remove only
enough eligible scripts to reach the count threshold; a recent collection can
remain above it, and an old small collection can remain indefinitely. Demotion
starts a new cold-storage age. Running or editing a script refreshes its
retention timestamp; browsing its name, description or keywords does not.
These timestamps are a retention policy, not an exact execution history.

Defaults need no configuration file. To override a policy, create
`agent-tools/config.json` with only the needed keys: `hot_age_days`, `hot_count`,
`cold_age_days`, `cold_count` or `temp_age_days`. Values are nonnegative integers.
Invalid configuration prevents cleanup and produces an actionable error.
The helper does not write a default config or create storage on an unused
session's behalf.

A native asynchronous `SessionStart` hook runs maintenance without holding up
the session. It skips a busy store and retries on a later session event. Active
managed scripts can run concurrently; cleanup waits for a later opportunity
instead of moving a running tool. Codex may cancel an unfinished background hook
at session end, so interrupted work is reconciled on the next pass. There is no
separate cleanup service or schedule. Failures are reported; successful cleanup
adds no conversation context.

Use the skill's maintained manager for `find`, `run` and `maintain --dry-run`.
Discovery searches purpose-bearing filenames and their `Description` and
`Keywords` header comments, hot before cold, without executing code. Temp tools
are selected explicitly. The dry run is an advisory snapshot and changes
nothing. The skill documents invocation, output and recovery details.

Generated tools are disposable. Product code, documentation, CI and tests must
not reference them, and they must not call one another. If a maintained consumer
needs a utility, implement it in that consumer's normal repository location.
The maintained manager and commands used to operate the store may name stored
tools. This script retention policy does not apply to authored documents, human
submissions, rollback backups or unresolved recovery records.

## Update global instructions

At session start, a read-only hook checks the installed OnePersonLabs version
against the version marker in the effective global `AGENTS.md`. It can report
that instructions are missing, outdated, invalid, or newer than the installed
plugin. This notice does not edit the file or stop the pending task. If the
installed plugin is older than the user's instructions, update the plugin
instead of downgrading the instructions.

When an update is wanted, name `$onepersonlabs:update-instructions`. It inspects
the effective instruction file and installed plugin, then replaces the complete
file with the installed baseline when an update is authorized. A dated,
byte-exact backup is written beside the target as
`AGENTS.md.onepersonlabs-backup-YYYYMMDD-NNN`. Custom rules are not merged into
the new baseline; recover them from that backup if needed. Start a fresh Codex
task to load changed global instructions.

## Set repository compatibility expectations

The optional repository policy lives in `.onepersonlabs/config.json`. It checks
Codex plugins, skills, and MCP servers against declared repository needs; it
does not install or enable them. Lifecycle hooks report findings and can ask
the agent to wait for acknowledgment. This remains cooperative guidance, not
an execution or security gate.

Use the [compatibility guide](compatibility.md) to write a policy, select
capabilities, interpret acknowledgments, or run a diagnostic. That guide owns
the policy examples, discovery limits, exit statuses, and recovery steps.

## Know what the installed hooks do

The plugin's [hook definitions](../hooks/codex-hooks.json) define these event
behaviors. Codex must have the plugin enabled and its current hook definitions
trusted for the hooks to run.

| Hook family                          | What it does                                                                                                                   | What it does not establish                                                                           |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| Session start and user prompt        | Reports managed configuration or instruction notices; checks repository compatibility and handles its pending acknowledgments. | It does not silently repair settings or replace instructions.                                        |
| Prompt, pre-tool, and stop lifecycle | Slop Buster can add advisory steering and persist findings for later review.                                                   | It does not force an apology, stop continuation, or require a Boolean rating.                        |
| Tool and task lifecycle              | The task watchdog records local activity events for later status or optional notification.                                     | Recording activity does not start the notification process or prove that a stalled task is complete. |
| Human-collaboration events           | Reads relevant local collaboration state and supplies pending context when available.                                          | It does not enroll a session, start the service, or submit a human contribution.                     |
| Bash pre-tool use                    | Applies a conservative check to common destructive shell-command shapes.                                                       | It is not a complete shell parser or general command safety system.                                  |

The [Bash guard](../scripts/codex-dangerous-shell-gate.py) recognizes certain
force-push forms, `git reset --hard`, recursive removal aimed at root, home,
the current directory, or a path glob. It also recognizes parent-directory
traversal in removal paths and `rm --no-preserve-root`. It rejects
recognized input with a diagnostic and exit status 2. It does not analyze
other tool types or guarantee that an unrecognized command is safe. Narrow,
quoted paths remain easier to review.

On Windows the guard also sends deletes to the Recycle Bin. A delete
(`rm`, `Remove-Item`, `del`, `rd`, `rimraf` and similar) runs directly only when
every target is a quoted or space-free literal path that already exists inside
the repository or worktree containing the session directory, and is not that
root or its `.git`. Every other delete is blocked with a ready-to-run
[`recycle.py`](../scripts/recycle.py) command for the same paths. That includes
targets outside the repository, variables, globs, unbalanced quotes, a path that
an unquoted space split apart, `git clean`, `find -delete`, and inline
`shutil.rmtree`, `fs.rmSync` or `[IO.File]::Delete` calls. The guard cannot
follow `cd` within a compound command, so `cd .. && rm -rf x` resolves `x` from
the session directory. Set `ONEPERSONLABS_RECYCLE_DELETES=0` to turn the
redirect off, or `1` to turn it on elsewhere; `recycle.py` itself works only on
Windows.

Review and trust the plugin's current hook definitions in Codex before relying
on hook behavior. A trust record alone does not prove that a particular event
matched or that a hook produced the intended result. For diagnosis, preserve
the event, triggering action, host, Codex version, and relevant output, then
use `$onepersonlabs:codex-hook-debug` to trace the active definition and handler.

## Run optional task-watch notifications

The [lifecycle hook](../scripts/codex-task-watch.py) records active-session
events locally under
`$CODEX_HOME/codex-watch/state.sqlite3`, or under the standard user Codex home
when `CODEX_HOME` is unset. Notifications are optional and require a separate
foreground process. The default idle threshold is 25 minutes. To send a message,
configure an HTTPS ntfy topic URL in `CODEX_WATCH_NTFY_URL` and, if
the topic requires it, `CODEX_WATCH_NTFY_TOKEN`. Run the installed script with
Python 3.11 or later and the
[installed plugin directory](getting-started.md#find-the-installed-plugin-directory).
In PowerShell:

```powershell
$pluginRoot = "<installed OnePersonLabs plugin directory>"
$env:CODEX_WATCH_NTFY_URL = "https://ntfy.example.com/<private-topic>"
python "$pluginRoot/scripts/codex-task-watch.py" run
```

On POSIX, export the environment variables and use `python3` with the installed
script's native path. Set any required token through your environment's secret
handling; do not put it in shared shell history or reports.

The process stays in the foreground; press Ctrl+C to stop it. The notification
includes the last completed assistant response. Use an access-controlled topic
and treat its contents as private.

Use `status` or `status --json` to inspect recorded sessions. Use
`test-notification` to send a real message to the configured topic, and
`prune --older-than 30d` to delete old session records. `run` and
`test-notification` require `CODEX_WATCH_NTFY_URL`; status and prune do not.
If no activity appears, first check that OnePersonLabs is enabled, its hooks
are trusted, and the relevant Codex task loaded the current plugin. If delivery
fails, the process reports the final error; correct the URL, token, or topic
access, then restart it.

## Claude Code

Claude loads `hooks/claude-hooks.json` (declared in `.claude-plugin/plugin.json`); Codex loads
`hooks/codex-hooks.json`. Keep Codex hooks out of `hooks/hooks.json`, which Claude loads
automatically. Claude hook commands start through `scripts/claude-py.sh`, which selects the
Claude host (`ONEPERSONLABS_HOST=claude`) and prefers `python` over the Windows Store `python3` stub.

| Hook | In Claude Code |
| --- | --- |
| Dangerous shell gate | Same exit-2 block, on `Bash` and `PowerShell`. |
| Task watch | Same lifecycle. A `PostToolUseFailure` with `is_interrupt` stands in for Codex's `Interrupt`, and `StopFailure` ends a turn. State lives in the plugin data directory; sessions use project-based names. |
| Slop buster | Reads Claude transcript records as well as Codex rollouts. State lives in the plugin data directory. Settings still come from `slop-buster.toml`, in `~/.claude` or the existing `~/.codex` copy. |
| Human inbox | The SessionStart hook exports `ONEPERSONLABS_THREAD_ID`; pass `--host claude` to commands. A wake notification is recorded as `deferred` because Claude cannot be woken externally; the next hook delivers the submission. |
| Python tool store | Cleans `~/.claude/agent-tools` on SessionStart. |
| Configuration check | `claude-config-check.py` fills absent defaults from `config.defaults.claude.json` into `~/.claude/settings.json` (currently the subagent model) and never overwrites your values. |
| Instructions notice | Compares the bundled instructions with `~/.claude/CLAUDE.md`. Apply with the update-instructions skill and `--host claude`. |
| Compatibility check | Same findings and acknowledgments. Policies come from the `claude.compatibility` section of `.onepersonlabs/config.json`; inventory comes from `claude plugin list`, skill folders and `.mcp.json` files. claude.ai connector servers are not inventoried. |

Claude has no hook-trust step and no `additionalContextLimit`; it caps hook context at 10,000 characters.
