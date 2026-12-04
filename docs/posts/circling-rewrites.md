# Draft: Reddit post (not posted)

Post to r/ClaudeAI first, after reading its self-promotion rules. No image needed.

Drafted with the loop it describes: one blind writer, eight candidate openings, three cold readers (a dev who writes launch posts, a cynical subreddit regular, a non-dev marketer). All three put the short "fixing my newest complaint and breaking an older one" opening first or second. Their runner-up, if you want an alternate title: "The second time you reject Claude's rewrite of the same sentence, stop asking. The next rewrite will fix that complaint and undo an older one."

**Title (open):** What I do now when Claude's rewrites of a title start going in circles

The readers' top pick was "Claude kept fixing my newest complaint about a title and breaking an older one...". The author rejected it on sight as a viral-post pattern, so the title above is a plain placeholder until real titles from the subreddit set the register.

---

I spent a full day on the title of one Reddit post. Ask for bigger and it went vague ("the whole picture"). Ask for concrete and it went small. Every rewrite fixed the thing I'd just complained about and brought back something I'd complained about an hour earlier, so I kept typing corrections I had already typed.

The rule I use now: the second time you reject a rewrite of the same line, stop asking for another one. Write down every complaint you've made, each next to the wording that caused it. Give only that list to a fresh chat. Then make three more fresh chats tell you, in their own words, what each new version says. Nothing to install, and both prompts are below.

**The two ditches**

The drafts swung between two failures.

Too narrow: the title named one small feature or one test result, and read as some nobody's tool for an edge annoyance.

Too abstract: I'd say "go bigger", and the title turned into things like "keeps the meaning itself". Sounds deep, can't be pictured. Too vague to even give 60 ms of conscious attention to.

Then I'd complain about the vague one and we'd be back in the first ditch.

It was a Voldemort of a problem, hard to even name. The names, once I found them:

- The curse of knowledge. A phrase feels full of meaning to the people who know what's behind it, and is an empty label to a stranger.
- The ladder of abstraction. A pitch line has to be big and picturable at once. Each draft sat on one bad rung: concrete but small, or big but vague.
- Whack-a-mole patching. The model answers the newest complaint and silently drops the earlier ones.

The embarrassing part is that my own rambling already contained the good lines. The model had "improved" them into abstractions, and I let it. I really have gotten very reluctant to use my own brain, it's a little scary.

**What ended it, in one round**

1. Write the ledger. Every correction you made, in your own words, next to the draft wording that caused it. Add the facts and your own best lines.
2. Name the two ditches in the brief, and ban the vague words the drafts kept leaning on. Mine were "meaning", "context" and "the whole picture".
3. Draft blind. A fresh instance gets only the ledger, never the old drafts. Mine wrote ten openings that each led with a different concrete picture.
4. Say it back. Three more fresh instances each play a different reader. Mine were a tired solo dev, a cynical senior engineer, and someone already using a rival tool. Each gets the candidates in a different order, with your current version mixed in as a baseline, and tells you in their own words what each one says to them.
5. Combine. Keep the line you like and replace the parts no reader could picture.

Why this isn't just "start a new chat": a new chat with a summary of what you want forgets what you already rejected, so it walks into the same ditches. The ledger carries the rejections without carrying the old drafts, and the say-back readers tell you whether a stranger gets it, which the chat that wrote it can't.

The blind writer:

```
You are writing the title and first lines of a post. Below is a ledger: the facts, the author's own best lines, and every correction the author made, each next to the wording that caused it. You have not seen any earlier draft. Do not ask for one.

There are two ways to fail. Too narrow: the title names one small feature or result. Too abstract: big words nobody can picture.
Banned words: [your list].

Write ten openings, each a title plus two or three sentences. Each must lead with a different concrete picture a stranger could see. Prefer the author's own phrasing to a polished paraphrase.

LEDGER:
[paste]
```

A say-back reader:

```
You are [reader, for example: a tired solo dev scrolling Reddit after work]. You know nothing about the author or the product. Below are candidate openings for one post.

For each candidate, answer in your own words, without quoting it:
1. From the title alone, what is this post about?
2. After the first lines, what would it do for you?
3. Would you stop scrolling? Yes or no, and why.
4. Which words or phrases can you not picture?

Then rank your top three. If you are unsure what something means, say so. Do not guess kindly.

CANDIDATES:
[paste, shuffled, with your current version among them, unlabeled]
```

**What came back**

All three readers independently put the same three openings on top. All three said of my vague line, in effect, "I can't picture it". That was my own complaint, now coming from strangers. My favorite title scored lower with them than two others, and I kept mine anyway.

Before:

> Conceptor keeps what your project means (concepts, how they relate, where they live in the code).

After:

> I'm the one typing "no, we decided against that already" and "by the way, that means the thing over here is no longer needed"... With this plugin, the agent says those things to me before it builds.

**Limits**

The readers are models too. They understand more easily than a tired human does, so a "maybe" from them is a "no". They over-punish anything they see repeated across candidates. And they can't smell AI: all three ranked first a title I'd have scrolled past in a tenth of a second as obvious engagement bait, because its rhythm is their own. They can tell you whether a stranger gets it. They can't tell you whether it sounds like a person. The final pick is still your taste. And this is one post, on one day.

The part I enjoy: the thing I was writing that title for is a plugin that stops coding agents from forgetting earlier decisions when they handle a new request. The AI writing its launch post did exactly that to me, in prose.

The loop is also written up as a reusable skill file in my repo, under "When revisions keep circling": https://github.com/OnePersonLabs/onepersonlabs-plugin/blob/claude-code-compatibility/plugins/opl/skills/write/references/cold-read.md. You don't need it. Everything is above.

What's the line you've rewritten the most times with an AI and still hated?
