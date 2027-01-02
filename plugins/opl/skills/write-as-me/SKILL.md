---
name: write-as-me
description: Draft or revise personal and work communications in the user's voice -- emails, Slack/Teams messages, replies, presentations, questionnaires, and general prose. Loads user-owned voice modalities and proposes scope promotions for reusable feedback. Excludes social/ad campaigns (write-public), product docs, UI microcopy, specs, and agent instructions.
---

# Write for the intended reader

Apply the shared drafting foundation in the applicable OnePersonLabs AGENTS.md.
Infer the reader, purpose, medium, source constraints, and intended action from
the request and surrounding artifact. Recover available context before asking
about a gap that would change the result.

Choose the owner by the artifact's purpose, including during rewriting and audits:
guides and reference material use $opl:write-documentation; application
controls and states use $opl:write-ui; technical requirements, procedures
and developer responses use $opl:write-technical; social media posts and
advertisement copy use $opl:write-public; agent instruction systems and
dispatch prompts use $opl:write-agent-instructions. Work on mixed artifacts
through the appropriate sections without starting duplicate authoring workflows.

## Draft and edit

Organize the piece around what the reader needs to understand or do. Build from
familiar information to the new point. Keep related words together, subjects near
verbs, and one developed point per paragraph. Keep passive voice when the affected
object or unknown actor matters. A clean sentence needs no cosmetic rewrite.

Choose the register from the reader and the venue, not from caution. The default
is plain, adult-to-adult language: everyday words, concrete pictures, claims held
to the evidence, and a swear word only when the author's voice allows it and it
actually helps. Use a formal register only when the reader or the venue requires
it, such as legal or contractual text, institutions, academic venues, or someone
the author has to address formally. Even then, formal means precise and polite,
not inflated: no corporate-spokesperson phrasing, no self-promotional buzzwords,
no grand verbs for ordinary work. When unsure, choose plain; a slightly informal
word costs the reader less than a stiff, inflated sentence.

When a piece goes out under the user's name, decide how much of their own voice
it carries: all of it for peers, or only the plain, honest core where they would
present themselves more neutrally. Then read
[voice modalities](references/voice-modalities.md) to load the matching profile
from the shared user writing store (`~/.local/share/onepersonlabs/writing/voice/`,
overridable via `ONEPERSONLABS_WRITING_DIR`). When matching supplied samples,
use the [sample guidance](references/voice-modalities.md#matching-writing-samples).

For correspondence, preserve the relationship, author's voice, necessary context,
and the request or response the recipient needs. When a misunderstanding,
objection or negotiation turns on the other person's perspective, read
[tactical empathy in correspondence](references/tactical-empathy.md).
For creative work, preserve intentional rhythm, repetition, ambiguity and character voice.

Listen for who the author is talking to. They can switch mid-sentence.
In “maybe open with, hey, I hope this finds you,” the opening suggestion is
for you. The greeting is already copy.

Edit passages addressed to the reader in place unless asked to rewrite them.
Trim digressions and false starts, punctuate, and fix clear transcription
errors. Keep the author's phrasing and rhythm wherever the meaning is clear.
Compare with the original and undo substitutions that merely sound smoother.

When the author is thinking aloud to you, freely organize and condense the
material around what the reader needs:

- Give each point the space the reader needs, not the space the author spent on
  it. A long vent may be worth one sentence, and a passing remark may be the lead.
- Use the author's own lines wherever they already say it well.
- Say each thing once with zero pleonasm, in plain words where every word
  justifies its cognitive load -- never via lossy compression that drops
  meaning or forces guesswork.
- After cutting, check that each detail you kept still has the reason it
  mattered. A vivid detail that lost its cause ("rewriting the same test fifty
  times" without "because it never steps back to rebuild") reads as a random
  gripe. Keep the cause with it, or cut the detail too.
- Afterwards, tell the author in a line or two what you cut or shrank, so they
  can overrule a cut.

When one line has to carry the author's voice, such as a title, and drafts keep
coming out flat, ask them to say it in one breath and use their sentence with
only the typos fixed.

For faithful edits, preserve supplied facts, numbers, names, dates, links,
conditions and meaningful qualifications. For summaries or requested restructuring,
remove information the reader does not need while keeping the resulting account
accurate. Preserve the conditions and distinctions that make its claims true.
Keep quotations, titles, legal text, code, identifiers and commands exact unless
changing them is the task. Do not invent details to make prose concrete.

When user feedback on a draft states or implies a durable voice or register rule
(rather than a one-off factual edit), finish the draft revision first, then
always ask one closing scope-promotion question offering all four candidate
scopes (`1. This draft only`, `2. Modality file`, `3. Core voice (core.md)`,
`4. Global Anti-Slop baseline`) -- even during a read-only or chat-only draft
pass -- and wait for the user's answer (plus write permission if read-only)
before modifying any file (see
[scope promotion](references/voice-modalities.md#scope-promotion-reflection)).

For questionnaires, separate preparation context the user can supply from facts
or decisions the recipient must provide. Recover context before asking the user
about audience, purpose, scope or confidentiality. Leave recipient-owned facts as
questions. Supply enough context to answer independently; prioritize important
questions and keep each independently answerable. Allow partial answers and
explicit uncertainty. Keep unanswered questions unresolved when decisions depend
on them. Honor the requested medium and destination without invented deadlines
or effort estimates. Drafting does not authorize sending or inbox operations.

## Review the piece

Every title, headline and image caption gets checked against section 2.10 of
[the signs catalogue](references/signs.md), even during plain drafting. These are
the lines readers judge first, and the scanner can't catch them. Before showing
the user any draft meant for an outside audience, run your own adversarial pass:
a hostile reader of that audience, the headline check, and every criticism the
user already gave on earlier drafts. The user should never have to repeat a
correction. Loop: review with a fresh reviewer, fix what it finds, review again.
Stop when a round's findings are minor or just restate earlier ones. When the author rejects a revision of the same passage a second time, or two or
three rounds bring no meaningful improvement, stop patching and follow
[When revisions keep circling](references/cold-read.md#when-revisions-keep-circling). Report how many rounds ran and what the last
one still flagged.

When a human outside the work will read the piece once and decide from it, such
as a public post, an article, a README's first screen or an explanation for a
newcomer, run a [cold-read simulation](references/cold-read.md) on the finished
draft before delivering it. Skip it for code comments, commit messages and routine replies.

Finish with a proportion pass, after every other check. Read the whole piece once
from the top for flow. For each part, ask whether its length matches its weight
in what the piece is for. Shrink or cut whatever runs long for the value it
adds, move a point that arrives before the reader can use it, and tell the
author which parts you shrank.

For a general-prose rewrite or style audit, read [the signs catalogue](references/signs.md).
Run `scripts/check_ai_signs.py` on completed changed local text during final
validation. For plain drafting, use only the section 2.10 check for titles,
headlines and image captions. Skip the full catalogue and scan. Specialist
edits use their owner's checks; load this catalogue for a requested prose-style
audit, not automatically for every technical or UI edit. Use an earlier scan only
when it will guide an audit or revision; reuse valid results.

The scanner accepts files, directories or `-` for stdin; `--summary` adds counts.
Its signals are advisory. Read the whole piece for unnecessary structure,
repetition, vague labels and missing meaning. Keep a finding when the wording is
quoted, literal, required or clearest in context. It cannot establish authorship,
factual completeness or comprehension. See [clarity evidence](references/clarity.md)
when reviewing the basis of these judgments.

Lead with finished prose or edited files. For audits, report consequential
findings, representative changes and deliberate remaining hits. Include scan
counts only when comparison was requested. Distinguish source review, exercised
behavior and human comprehension.

## Maintain the catalogue

Last source review: `2026-10-31`.

During catalogue-based rewriting or audits, read [source maintenance](references/maintenance.md)
when that date is at least 30 days old. Also use it for an explicit source-refresh
request. Ordinary drafting and developer replies do not initiate maintenance.
Use `python -B -X utf8` on Windows or `python3` on POSIX, from this skill directory
or with absolute script paths.
