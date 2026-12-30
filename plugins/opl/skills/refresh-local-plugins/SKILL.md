---
name: refresh-local-plugins
description: Refresh plugins from a source checkout in the current user’s default Codex home, Claude Code, Antigravity, or all. Use after local edits or pulls, for stale installed copies, or to preview an installation. Publishing is separate.
---

# Refresh Local Plugins

Prepare and refresh changed shipping bundles from the source checkout through
Codex's native installer. The bundled helper works across local marketplace
repositories; shipping-source checkouts need no build setup.

## Select the source and Codex home

Resolve the source checkout from the request and session context. Run the helper
from this **loaded skill's actual directory**, including when this skill is in
Codex's installed cache. Never use the installed cache as the source checkout.

Run the helper in the environment where the plugin is needed. By default, it
uses that environment's existing user-level `~/.codex` and selects previously
installed marketplace plugins whose bundles differ from their cached copies.
The comparison includes committed changes after a pull and uncommitted edits.
Honor explicit plugin selections. Use `--plugin all` only when the user requests
the whole marketplace.

Every host skips disabled plugins, including explicit selections. The preview
lists them under `skippedDisabled`. Enable a plugin through its host before
refreshing it. Codex reads the target home's `config.toml` with Python 3.11+
(`PYTHON_BIN` overrides the executable). Claude reads its plugin listing.
Antigravity reads the target config directory's `config.json`.

## Preserve collaboration service availability

When the workspace requires the human-collaboration refresh lifecycle, use
`$opl:human-collaboration`'s `pause-for-refresh` from that workspace before
installation. Continue only after it proves both listener shutdown and process
exit, or reports the service was not running. An unresponsive live service
blocks refresh. Do not add repeated service probes.

After the installation attempt, run installed `resume-after-refresh` from the
same workspace even if installation failed. Use the source helper if the
installed helper is unavailable. It restarts only a previously running service;
retain its pause record on failure. When it returns a new pairing URL, follow
[$opl:human-collaboration](../human-collaboration/SKILL.md#deliver-the-pairing-link)
to open it and give the user the complete clickable link.

## Run the bundled helper

Use `--repo` when the checkout is outside the current directory. For a normal
authorized local refresh, pass `--host all` to refresh modified plugins across
Codex, Claude Code, and Antigravity in the current OS environment (omitting
`--host` defaults the helper CLI to `codex`, e.g., for single-host
`--target-home` calls):

```text
node <loaded-skill-directory>/scripts/install-local.mjs --repo <source-checkout> --host all
```

Repeat `--plugin <name>` to select specific plugins. Use `--dry-run` for discovery
or a read-only preview. Both operations reject combining `--host all` with
`--target-home`. Use `--target-home <absolute-path>` when the user names
a host home or when running an isolated test. `CODEX_BIN` can select a native
Codex executable or JavaScript entrypoint.

The helper validates selected sources and existing marketplace registration
before installation. If the marketplace name is registered to a different
checkout, report the conflict. Use the registered checkout or resolve the
registration before retrying.

If the checkout declares `scripts["plugin:prepare-local"]` in `package.json`,
the helper runs that script with the declared package manager (npm by default)
before comparing bundles with installed copies. That command owns compilation
and bundle assembly. If preparation fails, stop the installation.
Repositories without this script install their shipping sources directly.
`--dry-run` never builds: it reports required preparation and marks plugin
selection pending when a build is needed. Use the helper for the whole refresh;
do not separately run the preparation command first.

The helper calls native `codex plugin add` to atomically refresh and enable
each selected plugin, including unchanged versions. Do not add uninstall steps,
version cachebusters, or verification commands. Run tests separately only when
requested or required by a development task.

## Refresh Claude Code

Normal local refreshes pass `--host all` to refresh Codex, Claude Code, and Antigravity in
order; pass `--host claude` to target only Claude Code. When `--host` is omitted on the CLI,
the helper defaults to `codex`. For Claude the helper:

1. runs `claude plugin validate` on the marketplace and each selected plugin;
2. registers `.claude-plugin/marketplace.json` (`claude plugin marketplace add`), or updates it
   when already registered, and reports a registration for a different checkout as a conflict;
3. replaces an installed plugin with `claude plugin uninstall --keep-data`, then
   `claude plugin install <name>@<marketplace> --scope user`, because Claude caches by
   version and a same-version update can keep stale bytes.

Claude has no hook-trust step. `--target-home` names a Claude config directory instead of
a Codex home, and `CLAUDE_BIN` selects the executable. With no `--plugin`, `modified` selects
installed plugins whose bundles differ from their installed copies. Tell the user to run
`/reload-plugins` or start a fresh Claude session. After a Claude refresh in this
repository, run `scripts/claude-config-check.py fix` and
`$opl:sync-global-instructions` with `--host claude`.

## Refresh Antigravity

Add `--host antigravity` to refresh the same checkout into Antigravity (`~/.gemini/config/plugins/`),
or use `--host all` to refresh Codex, Claude Code, and Antigravity in order. For Antigravity the helper:

1. validates each selected plugin with `agy plugin validate --strict --json` (`AGY_BIN` overrides the executable);
2. for `opl`, stages a temporary Antigravity bundle that splits `AGENTS.md` (with inlined references) into `<24 KB` rule files under `rules/`, transforms `agents/*.md` to Antigravity subagent frontmatter, copies `hooks/antigravity-hooks.json` to root `hooks.json`, and omits Codex-only skills;
3. installs each validated bundle with `agy plugin uninstall <name>` (if present) followed by `agy plugin install <dir>`.

Antigravity plugins reload live without restarting the app.

### Inspect Antigravity skill names

Run the helper with `--host antigravity --dry-run --plugin <name>` to inspect
the checkout and target config without staging, installing or invoking `agy`.
Read `skillDiscovery` in the JSON plan.

- `collisions` lists same-named standalone skills. The App checks workspace,
  personal config and shared personal skills in that order. The CLI also
  checks two higher-priority directories. A `candidate` is the first
  applicable path among scanned roots. Ties and incomplete discovery can
  yield `unresolved`.
- `pluginOverlaps` lists shared short names in selected sources, other
  installed plugins and standalone skills. Check the qualified name
  `<plugin>:<skill>` and enabled state before diagnosing a conflict.
- `roots` and `issues` show coverage and limits. The scan checks direct
  `skills/<folder>/SKILL.md` files and simple folder exclusions. It does not
  expand discovery manifests, resolve versioned packages or inspect built-ins.
  With `--target-home`, use the supplied config directory and checkout only.
  Confirm live selection in the App or CLI with `/agy-customizations`.

See [Antigravity customization discovery](https://antigravity.google/docs/customization-discovery/#which-customization-wins).

## Hook trust and handoff

An authorized refresh also authorizes trusting the refreshed plugins' current
installed hooks in the selected home. The helper uses the Codex app-server API to save only selected hook hashes and verify trusted status. It
preserves unrelated hooks and sandbox settings. A hook trust failure does not
stop later selected plugins from refreshing. Do not ask for sign-in, sandbox
setup, or manual hook approval when automatic trust succeeds.

If automatic hook trust fails, report the home and plugins that need manual
trust. Ask the user to open a fresh Codex session in that home, review and trust
the affected hooks with `/hooks`, and reply `done`. Verify trust after the reply
before reporting the refresh complete.

## Keep native skills in coding sessions

A real refresh also reconciles local chat exclusions for the selected native
plugins. Refreshing OPL checks all three pairs. Codex disables qualified chat
skill names. Claude Code disables the corresponding `@synced` plugins.
Antigravity reports detected pairs without changing them. Keep account uploads
and unrelated plugins intact. If a new chat skill arrives after sync, continue
with the native plugin. Repair the missing exclusion on the next authorized
explicit refresh. A read-only check or a dry run grants no repair authority.

## Report the result

Report the selected home, refreshed plugin IDs, and installed paths. For a
dry run, report the preflight result. Surface failures with completed progress. Tell the user to
start a fresh Codex session to load updated components. Installation and trust
verification do not prove that plugin tests pass or hooks execute correctly.
