# Community posts

Use this for posts written for a public community feed, such as Reddit, Hacker News, Discord or a forum: tool launches, benchmarks, show-and-tell and experience reports. The reader is scrolling and will decide within a title and a few lines whether to stop. Early downvotes bury a post, and it gets one first impression. Write it to be compelling first and credible second, and never misleading.

Evidence: rewriting one benchmark post (Dec 2026), plus a comparison of 10 well-received and 12 ignored AI coding-tool posts on Hacker News (Show HN, Dec 2025 to Nov 2026). Reddit could not be read directly. Treat the patterns as a strong default; a fresh look at the target venue overrides them. In Dec 2026 a public archive gave 6,342 r/ClaudeCode posts from five weeks (1,512 of them tool or workflow posts). Their median score was 1 and 6.5% reached 50 points. Hits and duds did not differ in title length, first-person openings, question marks or colons; "I built" or "I made" opened a third of both. What the hits shared was a title naming something the reader could watch happen on a screen, in plain scruffy wording, usually with a visual. Titles making an abstract claim were absent from the top.

## Study the venue first

Before drafting, collect comparable posts from the community you'll post to, from the last few months: about 8-10 that did well and about 8-10 that looked promising but got ignored or downvoted. Comparable means the same kind of post (a tool launch, benchmark or experience report) for the same audience. Put them side by side and note what the winners do differently: the title's shape and words, what the first screen shows, any image, tone, length, and how the top comments reacted. Use those patterns over the defaults below wherever they disagree, and cite the posts. Search creatively. If the venue blocks direct reads, look for the same posts by other legitimate routes: a public archive of the venue that is served by someone else (for Reddit, run `scripts/venue_titles.py --subreddits <names>`: it pages a public archive slowly, never contacts Reddit, and prints the top comparable posts, a sample of duds and a feature comparison; add `--read 5` to print the full text and top comments of the best ones), search results that quote titles and scores, digests and newsletters that round up top posts, articles that cite them, and comparable posts from a similar venue (Hacker News "Show HN" for developer tools). Never get around an explicit block. If nothing works, say so and ask the user to paste or export examples. Don't substitute guesses.

## The first screen does the work

- **Angle:** before writing a title, decide what the post is about at its largest true size. If drafts keep putting one symptom or one test result in the headline, and each rewrite just swaps in a different symptom, step back: pitch the one idea the symptoms share, and let the symptoms and results be what follows from it. A reader weighing an unknown tool against a famous one, plus their own time, won't stop for an edge annoyance. They may stop for a new idea with evidence. A long title can be split: the hook as the title, what the thing does as the first line. Name a platform in the title only when the thing is limited to it. The pitch has to be big and picturable at once; the two ways it fails, and the loop that fixes it, are in [When revisions keep circling](cold-read.md#when-revisions-keep-circling).
- **Title:** one plain sentence saying what the thing does for the reader, in their words, plus at most what was found. In the comparison, winners named one concrete thing the tool does ("Stop Claude Code from forgetting everything", "catch destructive Git commands"); ignored posts used category nouns ("persistent memory", "benchmark") or positioned against a rival ("X but with..."). Name tangible things readers recognize (the platform, the tools compared), and keep the problem general to the category when it is: don't single out one competitor. Check the title and any image headline against [headline formulas](signs.md#210-headline-formulas) before showing them to anyone. On Hacker News "I built X" reads as an ad; on r/ClaudeCode it opens a third of the top tool posts, so follow the venue. Expect most posts to sink whatever the title says: the title's job is to not lose a reader who would have cared, and an image of the thing working does more than wording.
- **Opening lines:** winners opened with the author's specific annoyance in the first sentence ("I got tired of re-teaching Claude Code the same context"); losers opened with a thesis. Start from the reader's own problem at its real size, in their everyday words, through a scene they have lived. A demo or test is proof of a small, observable piece of that problem, so it follows the problem; it must not become the frame. When every draft keeps describing the demo, the post has shrunk to it. Only then show the example and the result. An opening in the test's own terms ("in session 4 the owner...") leaves the reader asking what this is about. That was tested on the target reader, and they bounced. The same applies to an image's headline. Introduce the test or method only when the reader needs it to believe the result, and in plain terms.
- **Image:** put one image near the top that tells the headline in two seconds, such as a grid of passes and failures. Do not use a screenshot of a table. The image's headline says what the thing is for the reader, in the pitch's own terms; the test result belongs in the image's body. A headline that only reports the result ("caught what the rival caught", "stops X") shrinks the product to the demo, even when a cold reader prefers it, because that reader is judging a benchmark and the author is pitching a product. Before writing any headline, reread the author's recorded pitch and its list of what did not land.
- **The shrug:** name the dismissal the reader will reach for by default ("that's just AI", "that's just a memory file") and make the first screen show why this case is different, with facts, not insistence.
- **Self-interest:** disclose it in one plain line near the top, along with price and license ("my own plugin, free, MIT"). Stated early, it disarms the "of course yours wins" reply. Buried, it becomes that reply.

## Earn each next paragraph

- Give each paragraph one job and let it raise the question the next paragraph answers. Cut narrative beats that only announce what comes next ("Now the part that...").
- Put the personal story after the result, as a short "why I care". The story makes the result matter, but it should not delay the result.
- Mine the author's own words. When they ramble about why this matters, their best lines are in it ("I end up being the guardian of the specs"). Quote or keep them; they beat any line a drafter invents.
- Use the author's voice, rough edges included. Polished symmetric structure and stacked bold labels read as AI-written to this audience. Keep bold section labels for skimmable sections only.
- Aim for about 600 words, with at most one table in the body.

## Pre-empt the top three hostile comments

List the replies a skeptic would post first. Answer each one with a fact already in the post, not a defensive paragraph. For benchmarks, the usual three are:
- **"You wrote the test."** Answer with who wrote the scenario and scoring, that criteria were fixed in advance, that a competitor also passed, and a public repo.
- **"Just prompt it better."** Answer with the baseline that already had the obvious instruction.
- **"n=1 toy."** Answer with the trial counts, and give one line on what the test cannot show and what is next.

Keep one line of limits, stated confidently. Several hedging paragraphs read as weakness; a missing limit reads as dishonesty once a commenter finds it.

## Close and post

- End with one question that invites the reader's own experience, not a pitch.
- Post to the single most on-topic community first. Cross-posting the same text at once looks like spam.
- Read that community's self-promotion rules before posting.
- Drafting never authorizes posting.
