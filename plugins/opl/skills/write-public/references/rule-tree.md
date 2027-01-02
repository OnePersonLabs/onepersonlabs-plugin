# Progressive-disclosure public writing rule tree

User-owned rules for social posts and advertisement copy live outside the
plugin repository so every agent host shares one tree without losing edits on
plugin refresh.

## Resolution order

1. If `ONEPERSONLABS_WRITING_DIR` is set, use `$ONEPERSONLABS_WRITING_DIR/public/`.
2. Otherwise use `~/.local/share/onepersonlabs/writing/public/`.
3. If the directory or a matching branch does not exist yet, rely on
   `AGENTS.md`, `references/community-posts.md`, and live venue research.

## Directory shape

```text
~/.local/share/onepersonlabs/writing/public/
  INDEX.md
  reddit/
    _base.md
    ai-tools-launch.md      # created only when approved rules specialize here
  x/
    _base.md
  ads/
    _base.md
```

## Loading discipline

1. Read `INDEX.md` first.
2. Load `<channel>/_base.md` (if present).
3. Load **only** the single matching `<channel>/<subcontext>.md` (if present).
4. Keep unrelated channels and sibling sub-contexts unloaded.
5. Read `INDEX.md` (and any referenced `<channel>/_base.md` or
   `<channel>/<subcontext>.md`) directly with your file-reading tool rather
   than listing directories via a shell command.

## Deliberate evolution rules

- Never silently append, edit, split, or merge rule files.
- When feedback generalizes beyond the current draft, always ask one closing
  question proposing all four scopes (this draft only, sub-context, channel
  base, global `AGENTS.md`) -- even during a read-only or chat-only pass -- and
  wait for user selection; never silently pick "this draft only."
- When a rule file crosses ~12 rules, starts accumulating mutually exclusive
  exceptions, or overlaps a sibling file, propose a split or consolidation
  naming the exact files and rules that would move.
- Keep `INDEX.md` synchronized whenever a branch is added, renamed, or merged.
