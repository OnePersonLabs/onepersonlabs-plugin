# Voice modalities (user-owned store)

Personal voice profiles live outside the plugin repository so Codex, Claude
Code, and Antigravity share one copy without leaking personal details into the
public plugin or losing edits during refreshes.

## Resolution order

1. If `ONEPERSONLABS_WRITING_DIR` is set, read from `$ONEPERSONLABS_WRITING_DIR/voice/`.
2. Otherwise read from `~/.local/share/onepersonlabs/writing/voice/`.
3. If the directory or file does not exist yet, fall back to supplied writing
   samples and the shared `AGENTS.md` Anti-Slop baseline without failing.

## Progressive loading

1. Read `core.md` (if present) for baseline traits shared across modalities.
2. Read `INDEX.md` (if present) and load **only** the single modality file that
   matches the current artifact (for example `work-formal.md`,
   `informal-peer.md`, `slack-teams.md`, `presentations.md`).
3. Leave unrelated modality files unloaded.
4. Read `core.md` and `INDEX.md` (plus the single selected modality file)
   directly with your file-reading tool rather than listing the directory via a
   shell command.

## Scope-promotion reflection

When the user critiques a draft and the feedback looks reusable beyond this
single piece (tone, phrasing bans, rhythm, formality, structure), finish the
draft edit first, then always ask one closing question offering all four
candidate scopes -- even during a read-only or chat-only draft pass -- before
saving any rule:

1. **This draft only** -- apply the edit without modifying any rule file.
2. **Modality file** -- save under `voice/<modality>.md` (for example
   `voice/work-formal.md` or `voice/presentations.md`).
3. **Core voice** -- save under `voice/core.md` (applies whenever writing as
   the user).
4. **Global Anti-Slop baseline** -- propose updating `plugins/opl/AGENTS.md`
   (applies to every writing context and agent reply).

Never edit user voice files silently. Update `INDEX.md` when adding a new
modality file, and suggest merging or splitting when a file grows crowded or
contradicts `core.md`.

## Matching writing samples

For any author, follow explicit corrections first. Prefer recent examples from
the same venue. Borrow recurring habits of phrasing and rhythm. Treat a one-off
joke or typo as incidental. With one sample, use only patterns that recur within
it. Keep names, anecdotes and claims from samples out of the new piece unless
the author supplied them for this piece too. Keep unstated outcomes open. A
duration alone establishes neither recovery nor continuing failure.
