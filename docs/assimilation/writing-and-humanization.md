# Writing and humanization

Three changes address gaps in the writing skills. A voice sample can introduce
an unrelated story. A reference can hide an exception from a reader who jumps
to an answer. A form can lose its instructions when someone starts typing.

## Scope and evidence

The comparison uses the local checkout before these edits and public material
inspected on 28 December 2026. The local baseline was the commit titled
“Update god-mode skill to use asterisk-bleeped swearing”, ahead of the local
tracking ref for the main branch. Nine web batches covered
writing and five more checked humanizers. GitHub links point to moving branches.
The Skills.sh entries show only the displayed guidance. Prisma's listing and
several raw paths were inaccessible. No Puffinsoft source was verified.

See the [snapshot table](specialist-tools.md#checked-git-snapshots) for revisions
and license observations verified during integration. The changes
express editorial practices in original wording. No external prompts, code,
examples or rule lists were imported. W3C's form instructions show an update
date of 13 May 2024.

High means a specific gap justifies a change. Medium means the idea overlaps
an existing rule or needs stronger evidence. Low means the likely benefit
does little to justify another instruction. Scores reflect source review.

## High priority changes

### Match recurring habits

The [voice reference](../../plugins/opl/skills/write-as-me/references/voice-modalities.md) already
distinguishes the user's phone typos from his published style. The
[writing skill](../../plugins/opl/skills/write-as-me/SKILL.md) now routes sample
matching there for any author. GitHub's blog skill checks patterns across
examples and excludes sample content. Blader also treats samples as style
evidence. Prefer recent samples from the same venue, honor corrections and
infer only recurring habits. A single sample can show repetition within itself.
No additional sample quota or search is required.
[GitHub Awesome Copilot](https://github.com/github/awesome-copilot/blob/main/skills/make-blog-post/references/voice-profile.md)
[Blader Humanizer](https://github.com/blader/humanizer/blob/main/SKILL.md)

### Check a lookup from the reader's question

The [documentation workflow](../../plugins/opl/skills/write-documentation/references/documentation.md)
already checks a journey from its starting conditions. Anthropic asks readers
to answer likely questions from the finished document. For pages consulted out
of order, start with a question, find the answer and check the exception from
that entry point. Keep the existing sequential cold read for first impressions.
The lookup needs no extra reviewer or coauthoring workflow.
[Anthropic doc-coauthoring](https://github.com/anthropics/skills/blob/main/skills/doc-coauthoring/SKILL.md#stage-3-reader-testing)

### Keep form instructions visible

The [UI skill](../../plugins/opl/skills/write-ui/SKILL.md) already checks errors
and surrounding controls. Owl Listener suggests placeholders for examples.
W3C explains why disappearing guidance makes checking a response difficult.
Keep labels and constraints visible in the filled and invalid states. Put
optional examples in placeholders. Preserve product ownership of interaction
and accessibility implementation.
[Owl Listener UX writing](https://www.skills.sh/owl-listener/designer-skills/ux-writing)
[W3C form instructions](https://www.w3.org/WAI/tutorials/forms/instructions/#placeholder-text)
[W3C user notifications](https://www.w3.org/WAI/tutorials/forms/notifications/)

## Candidates left out

| Priority | Source and owner | Decision and comparison |
|---|---|---|
| Medium | [Blader Humanizer](https://github.com/blader/humanizer/blob/main/SKILL.md), write | Preserve disputed conclusions verbatim. A style edit of “I suspect the retry caused the delay” must retain uncertainty. “The retry caused the delay” fails the existing qualification rule. “I think the retry may have caused the delay” can preserve the claim. A blanket verbatim requirement would constrain legitimate edits. Blader's threshold of two unrelated problems in casual prose could also miss one important mistake. |
| Medium | [Hannsxpeter Humanizer](https://github.com/hannsxpeter/humanizer/blob/main/SKILL.md#L79-L100), write | Separate reaction from invented facts. Given “The job took 20 minutes,” a punchier “It took 20 minutes” keeps the report. “I wasted 20 minutes because the team botched it” invents the author's reaction and a cause. Existing faithful-edit and evidence rules already reject that change. A request for voice alone gives no basis for new opinions. |
| Medium | [Mblode docs-writing](https://www.skills.sh/mblode/agent-skills/docs-writing), write-documentation | Distinguish learning from applying a skill. A first exercise needs a recognizable success. An operator needs the relevant recovery branch. The existing audience, starting knowledge and symptom checks support both. Keep mixed pages when useful. |
| Low | [Davydeh writing-voice](https://github.com/davydeh/claude/blob/main/skills/writing-voice/SKILL.md), voice | Compare a peer message with a public issue comment using examples from each channel. The sample guidance covers this. Leave the other author's lowercase and emoji habits with that author. |
| Low | [Stop Slop](https://github.com/hardikpandya/stop-slop/blob/main/SKILL.md#L13-L53), signs | Look for repeated sentence lengths and punchline endings. Existing rhythm guidance covers the judgment. A speech can intentionally repeat a line. Keep meaningful adverbs and passive constructions. The 35/50 threshold lacks a demonstrated link to reader outcomes. |

## Survival probes

These manual comparisons show what the new instructions require. They use
invented examples. They do not measure model output or human comprehension.

| Case | Before | After and boundary |
|---|---|---|
| Two recent posts use short questions. One mentions a trip. A chat has a typo. | The personal profile covers typos but gives no general sample selection rule. | Use the recurring questions. Leave the trip and typo out. If the author rejects questions, follow that correction. |
| A reference says “Retries default to three.” Only the introduction explains that offline jobs never retry. | A start-to-finish walkthrough can find both facts. | Ask “Do offline jobs retry?” Search for retries. Put the exception or a direct link beside the default. A sequential tutorial still uses its ordinary walkthrough. |
| A date field shows the required format only in its placeholder. The user enters an invalid value. | An error can explain the failure while the format vanishes during editing. | Keep the format beside the field through correction. A separate optional example may disappear. Preserve the distinction between a retained input and saved data. |

The edits retain the author correction ledger, intentional repetition, cold
reads, advisory scanner, product evidence checks and existing skill routing.
No change to the catalogue or its review date was needed for this comparison.
