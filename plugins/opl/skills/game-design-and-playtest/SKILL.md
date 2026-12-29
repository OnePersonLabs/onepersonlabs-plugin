---
name: game-design-and-playtest
description: Design or playtest a game, encounter, mechanic or tutorial. Diagnose game feel, player choices, controls, camera, feedback, progression, failure, retry and controller navigation through game menus.
---

# Game design and playtest

Start with the player's next decision. Identify what they can perceive, what
they can do, the cost of committing and how they learn the result. Recover
the accepted rules and any feedback that must stay coordinated. For a narrow
fix, exercise the affected interaction directly.
For consequential revisions, handovers or release, start the
[shared review](../creative-direction/references/review.md) before editing.

1. **Design the loop.** Give the player a reason to choose between actions.
   Teach the rule in a low-cost situation, then vary one condition that
   changes the best choice. Specify what failure reveals, what survives and
   where control returns. For a design-only request, give a playable scenario
   and the observation that would change the design.
2. **Exercise the build.** For implementation or playtesting, use the project's
   normal entry point and disposable state. Play through the decision, a
   failure and a retry with the actual camera, controls and feedback. Include
   sound when it carries the clue. Use the available runtime or input harness
   and state which device paths you could exercise.
3. **Observe before explaining.** Give an unfamiliar player the goal without
   the solution when available. Note the first action, hesitation, mistaken
   prediction and voluntary retry. Ask what changed and what they would try
   next. Distinguish human observations from agent or scripted play. A
   successful replay establishes a path. Enjoyment and comprehension need
   human evidence.
4. **Locate the cause.** For a playtest, report the first divergence between
   intent and behavior. When authorized to repair it, replay the same starting
   state and inputs after the change. Check that the player still has time to
   act and the intended challenge survives. Report the outcome and missing
   evidence. If execution is blocked, give the exact route to reproduce it.

Read [controls and timing](references/controls.md) for responsiveness,
collision, camera or missed actions. Read [menus and recovery](references/menus.md)
for input switching, overlays, pause, progression or retry state.

Preserve the relationship between the rule, the cue and the last useful
moment to act.
