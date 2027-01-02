# Cold-read simulation

A writer who holds the whole piece cannot feel where a reader gets lost. A cold read finds those places. A simulated reader receives the piece one chunk at a time, never sees text it hasn't reached, and reports after each chunk what it now thinks the piece is about. Comparing that report with what the chunk was meant to convey shows which sentences failed, which words did no work, and where the reader would have stopped.

## When it is worth the calls

Run it when a human outside the work will read the piece once and decide from it: public posts, articles, announcements, a README's first screen, an explanation for someone new to the subject, and anything the user reports as hard to follow. Skip it for code comments, commit messages, routine chat replies, and text whose reader already shares the work's context. One run per substantial draft is usually enough; rerun only the chunks a revision changed.

## Prepare

1. **The reader.** Cast the specific person the piece is for, as a role to play. Say what they already know, what they want, what has burned them before, and the mood they read in. A generic reader judges relevance by generic standards. The reader the piece is for decides whether it speaks to their problem. Example: "You're a developer who builds with AI agents and has ADHD. You can't stand reviewing every commit or writing tedious spec docs, and every spec-driven tool you tried fell over once the project got serious. You're scrolling r/ClaudeCode on your phone, tired and skeptical of anything that smells like another tool pitch. You've never heard of the author." When the piece has more than one important audience, run one reader per audience on the first chunk only. Do not describe the piece's content.
2. **The chunks.** Size chunks by attention, not by word count. Most readers decide from the title and the first few lines whether to read on, so the top gets the finest chunks and the rest gets coarser ones:
   - **Decision zone, one chunk each:** the title or headline alone, then any image, then the first sentence or two, then the rest of the first screen (about the next 3-5 lines). After each one, the reader says whether they would keep going.
   - **Body:** whole sections or groups of paragraphs, about 150-300 words each.
   - **Tail:** limits, method details and closing can share one chunk.

   This applies to any piece read from a feed or landing page, including posts, READMEs, announcements and article openings. A short piece can be just the title, the first lines and the rest. Use at most 10 chunks. For long documents, run the decision zone plus the sections that matter most or changed, rather than more chunks.
3. **The intent per chunk.** Before running, write one line per chunk on what the reader should know or feel after it. This is the oracle. Do not give it to the simulated reader.

## Run

Start one subagent on a cheap capable model with the reader persona and the first chunk. Send each later chunk as a follow-up message to that same agent, so it keeps what it has read and never sees what is ahead. If subagent spawning is unavailable or disabled in the current runner (for example a single-process `codex exec` or `-p` print turn), run the chunk-by-chunk cold-read check inline yourself without reporting a subagent-startup error. Images are read as the reader would see them. Instruct it:

> You are this reader: <persona>. You read once, top to bottom, at normal speed, and you cannot look ahead or reread. After each chunk, answer briefly and honestly:
> 1. **What I think this is about now**, in my own words.
> 2. **What I learned from this chunk** that I care about.
> 3. **Lost or guessing:** words, names or claims I didn't understand or had to guess at, quoted, with my guess.
> 4. **Skimmed:** phrases that told me nothing new or that I'd skip, quoted.
> 5. **Would I keep reading?** yes, maybe or no, and why, in one line.
> Do not be generous. If a real person in my position would be confused or bored, say so.

## Judge and revise

For each chunk, compare answer 1 and answer 2 with the intent line.
- A mismatch means the chunk failed, even if every sentence is "correct". Find the cause: a term or fact used before it is given, an abstraction where an example was needed, or the point buried under setup.
- "Lost or guessing" items are forward references and jargon. Explain each where it first appears, or move it.
- "Skimmed" items are words that did not earn their place. Cut them unless they carry something the intent needs.
- A "no" or "maybe" on keep reading anywhere in the decision zone outweighs everything below it. Fix the title and opening lines first, and rerun just those chunks until each one earns the next.

Ask the reader to explain the details, not only repeat them. For each concrete detail, such as a number, a symptom or an example, ask why it happens or why it matters. A reader who has never lived the situation should still be able to say "that makes sense, I can see how that would happen" from the text alone. If they can repeat the detail but not explain it, the detail has lost the reason that made it matter: put the cause back beside it, or cut it.

## Compress, then confirm

Reading costs the reader effort, so every word has to earn its place. After the meaning lands, make one compression pass over each sentence:
- **Plainer:** use the common word ("use", not "utilize"; "about", not "approximately"), and say the same thing in fewer words when that loses nothing.
- **Once:** cut restatements of what the reader already got, from the title, an image, a heading or the previous paragraph.
- **No posing:** cut confidence theatre and approval-seeking: intensifiers, stacked hedges, "it's worth noting", announced significance, and summaries of what was just said. State the claim at the strength the evidence supports, once.
- **Not caveman:** keep the articles, connectives and examples that show how the ideas relate. A shorter sentence that the reader has to decode costs more than it saves.

Rerun the cold read on the chunks that changed. Keep a cut when the reader's report still matches the intent. Restore it when the report loses something the intent needs. Report the word count before and after.

## When revisions keep circling

Switch methods on a count, not a feeling. When the author rejects a revision of the same passage (a title, headline, opening or pitch line) for the second time, stop patching that passage. Switch too when two or three review rounds fix what readers flagged and the author still says it doesn't land. A patch answers the newest complaint and breaks an earlier one, so the drafts trade one failure for another, and every drafter that sees the old draft keeps its frame.

1. **Write the ledger.** List every correction the author has made on this piece, in their words, each with the draft wording that caused it. Add what the piece must do, the facts, and the author's own best lines. Check every later candidate against the whole ledger, not its latest entry.
2. **Name the two ditches.** A rejected pitch line usually fails one of two ways. Too narrow: one symptom, feature or result, which reads as a small tool for a small annoyance. Too abstract: a big claim in words nobody can picture ("keeps the meaning", "the whole picture"), which reads as hype. The target is big and picturable at once: the whole problem, said as things the reader has watched happen on their own screen. The author's own rambling usually contains that line already, and the drafter abstracted it away. List the abstract words the drafts leaned on and ban them in the brief.
3. **Draft blind, several ways.** Give a fresh writer the ledger and nothing else. Never give it the previous drafts. Ask for about ten candidates that each lead with a different concrete picture, not ten rewordings of one.
4. **Have cold readers say it back.** Give three fresh readers, each with a different stake in the topic, the candidates in different orders, with the current version included as a baseline. For each candidate they say in their own words what it is about from the title alone, what it would do for them after the first lines, whether they would stop, and which words they could not picture. A candidate passes when the readers' words match the intent. Their ranking is evidence. Their failure to say it back is the verdict.
5. **Combine and confirm.** Keep the line the author prefers where they have one, replace the parts readers could not picture with material they could, and show the author the result with the readers' top alternates. Readers who see one device in several candidates (the same joke opener five times) over-penalize it, so weigh that finding against the author's taste. Model readers also cannot smell model prose: a line with a pitch's rhythm (a balanced two-part contrast, a payoff clause such as "here is what finally worked") reads as natural to them and as engagement bait to a human scroller. They establish whether a stranger understands the line, never whether it sounds like a person. Judge register against real titles from the target venue and the author's own yes or no.

Between restarts, ordinary fix rounds keep the draft and change only what the review found.

In one launch post (Dec 2026), the author initially favored a line about coding agents losing the plot. The blind drafts and readers helped make the opening concrete. The author rejected a subsequent replacement and, on seeing the original title again, found it too familiar. Keep later judgments with the earlier ones. Use readers to diagnose where understanding breaks down. The author decides whether the pitch rings true.

A piece passes when every chunk's report matches its intent in fewer words than the chunk used, with nothing important lost or guessed at. Report the before and after for the chunks that changed, not the whole transcript. The simulated reader is still a model. It catches missing context and noise well, but it understands more readily than a tired human does, so treat a "maybe" as a "no".
