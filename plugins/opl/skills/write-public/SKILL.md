---
name: write-public
description: Draft, optimize, or audit social media posts (Reddit, X, Hacker News, forums) and advertisement copy using progressive-disclosure venue rules, comparable-post research, cold-read checks, and user-approved rule promotion.
---

# Write for public feeds and ads

Apply the shared Anti-Slop baseline in the applicable OnePersonLabs `AGENTS.md`
(plain phrasing, **zero pleonasm**, no lossy compression, no unasked padding).
When posting under the user's identity, also load `core.md` from the user
writing store (`~/.local/share/onepersonlabs/writing/voice/core.md`, overridable via
`ONEPERSONLABS_WRITING_DIR`).

## Load only the active rule path

Read [rule-tree.md](references/rule-tree.md) to load only the matching branch of
the user's progressive-disclosure rule tree (`~/.local/share/onepersonlabs/writing/public/`):
`INDEX.md` -> `<channel>/_base.md` -> `<channel>/<subcontext>.md` (for example
`reddit/_base.md` -> `reddit/ai-tools-launch.md`, or `ads/_base.md`). Leave
unrelated sibling branches unloaded.

For community feed posts (Reddit, Hacker News, Discord, forums), read
[community-posts.md](references/community-posts.md) and study recent comparable
posts before drafting. Use [venue_titles.py](scripts/venue_titles.py) for
public Reddit archive comparisons when direct reads are unavailable.

## Review before handing back

- Check every title, headline, hook, and image caption against section 2.10 of
  [the signs catalogue](../write-as-me/references/signs.md).
- Run a [cold-read simulation](../write-as-me/references/cold-read.md) on any
  post or ad a cold reader will see once and judge.
- After two rejected revisions of the same title, hook, or opening, follow
  [When revisions keep circling](../write-as-me/references/cold-read.md#when-revisions-keep-circling).
- Run `python -B -X utf8 <this-skill-dir>/../write-as-me/scripts/check_ai_signs.py`
  (or `python3` on POSIX) on finished drafts during audits or major rewrites.
- Drafting never authorizes posting or launching ads.

## Scope-promotion and tree maintenance

When the user gives feedback on a post or ad draft that looks generalizable
(hook shape, proof order, CTA friction, banned phrasing, subreddit norm),
finish the revised draft first, then always ask one concise scope-selection
question offering all four candidate scopes -- even during a read-only or
chat-only draft pass -- and wait for the user's answer (plus write permission if
read-only) before writing to the rule tree; never silently decide "this draft
only" on the user's behalf:

1. **This draft only** (no rule saved)
2. **Sub-context** (for example `public/reddit/ai-tools-launch.md` or `public/ads/<campaign-type>.md`)
3. **Channel base** (for example `public/reddit/_base.md` or `public/ads/_base.md`)
4. **Global Anti-Slop baseline** (`plugins/opl/AGENTS.md`)

When a loaded rule file exceeds ~12 rules, contradicts its parent `_base.md`, or
overlaps a sibling branch, propose a split or consolidation for approval.
