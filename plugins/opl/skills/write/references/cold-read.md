# Cold-read simulation

A writer who holds the whole piece cannot feel where a reader gets lost. A cold read finds those places. A simulated reader receives the piece one chunk at a time, never sees text it hasn't reached, and reports after each chunk what it now thinks the piece is about. Comparing that report with what the chunk was meant to convey shows which sentences failed, which words did no work, and where the reader would have stopped.

## When it is worth the calls

Run it when a human outside the work will read the piece once and decide from it: public posts, articles, announcements, a README's first screen, an explanation for someone new to the subject, and anything the user reports as hard to follow. Skip it for code comments, commit messages, routine chat replies, and text whose reader already shares the work's context. One run per substantial draft is usually enough; rerun only the chunks a revision changed.

## Prepare

1. **The reader.** Cast the specific person the piece is for, as a role to play. Say what they already know, what they want, what has burned them before, and the mood they read in. A generic reader judges relevance by generic standards. The reader the piece is for decides whether it speaks to their problem. Example: "You're a developer who builds with AI agents and has ADHD. You can't stand reviewing every commit or writing tedious spec docs, and every spec-driven tool you tried fell over once the project got serious. You're scrolling r/ClaudeCode on your phone, tired and skeptical of anything that smells like another tool pitch. You've never heard of the author." When the piece has more than one important audience, run one reader per audience on the first chunk only. Do not describe the piece's content.
2. **The chunks.** Split at natural reading units, such as the title and first screen, then sections or groups of paragraphs. Always make the first chunk exactly what decides whether the reader continues, including the title and any image. Use about one chunk per 120-200 words. Use one chunk for a short piece and at most 8 for any piece. For longer documents, run the opening and the sections that matter most or changed, rather than more chunks.
3. **The intent per chunk.** Before running, write one line per chunk on what the reader should know or feel after it. This is the oracle. Do not give it to the simulated reader.

## Run

Start one subagent on a cheap capable model with the reader persona and the first chunk. Send each later chunk as a follow-up message to that same agent, so it keeps what it has read and never sees what is ahead. Images are read as the reader would see them. Instruct it:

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
- A "no" on keep reading in the first chunk outweighs everything else. Fix the opening first.

A piece passes when every chunk's report matches its intent in fewer words than the chunk used, with nothing important lost or guessed at. Report the before and after for the chunks that changed, not the whole transcript. The simulated reader is still a model. It catches missing context and noise well, but it understands more readily than a tired human does, so treat a "maybe" as a "no".
