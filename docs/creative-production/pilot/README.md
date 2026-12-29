# Creative studio pilot

**29 December 2026.** Both AI reviewers preferred the six-skill workflow in
all three paired revisions. Keep the pilot in OPL. The strongest reason to
keep it is the handling of a handoff. Both approaches found the main browser
optimizations. The additional work improved the use of the space around
them and retained more of a recording session.

## Try it

- [Stormwatch](storm/index.html) runs offline. Start a watch. Miss the
  first warning, replay, mute the sound and find the circuit in time.
  [Controls and timing](storm/README.md)
- [Field Weather](weather/index.html#fog/2) opens inside an explanation.
  Switch phenomena, advance one phase and go Back. Compare the image and
  description at phone width. [Guide](weather/README.md)
- [Folio](takes/README.md) runs on Windows with the .NET 11 SDK. Record two
  simulated takes, assign A and B, write notes and move the cue. Close
  and reopen. No microphone is involved.

In a fresh session with OPL enabled, try this on an existing project.

```text
Use $opl:creative-direction to improve one defining moment of this
experience. Keep the project's established strengths. Compare two
genuinely different structures if the direction is open. Build one
working slice using the relevant specialists, then ask a fresh agent
to improve it under a tighter device budget. Show matched evidence
of what survived, what broke and where a person still needs to judge.
Use local tools and existing subscriptions only. Keep private assets local.
```

## What the experiment tested

The three working baselines are in Git revision `e746c8f`. Six fresh
GPT-6.2 Sol agents at medium effort each received a copy of one baseline,
its guide, the same task as its counterpart and a four-minute limit for
one revision. One side used the relevant existing OPL design and writing
practice or game playtest guidance. The other also received the applicable
pilot skills and [shared review](../../../plugins/opl/skills/creative-direction/references/review.md).
The new skills were under development during the trial. The installed
revision moves evidence collection before edits and includes release checks.

Two fresh GPT-6.2 Sol reviewers received the same captures and functional
results without the workflow names or builders' conclusions. They examined
the variants in opposite orders. They could see the measured outcomes while
judging. This was a blind comparison of authorship with AI judges. It cannot
establish what people enjoy or understand.

| Revision | Existing guide and skills | With the pilot | Both reviewers |
| --- | --- | --- | --- |
| Simplify take comparison | Restored the pair, selection and a return to the edited take and caret. Playback restarted. | Grouped assignment and playback, restored the pair, selected take, saved notes and quarter-second cue. | Pilot. The guide's dedicated return to the original editor remains useful. |
| Reduce field guide startup work | Built one background instead of nine and reused its canvas. | Built only the current background and placed the phase controls above the illustration on narrow screens. The explanation follows the caption. | Pilot for reading order. Both reduce initial background work. |
| Reduce mobile weather effects in the game | Cached two cloud images and avoided redundant still frames. | Also limited the mobile rendering scale while retaining the warning. | Pilot for lower pixel count with little visible change at this width. |

The agreed preference threshold was two of three with no critical regression.
These observations support continued use in the pilot. A single pair per
task cannot isolate the effect of instructions from normal variation between
agents. The run did not measure comparable token totals, correction time or
human effort, so the proposed 25% overhead check remains open. The six skills
are optional. A routine change still goes straight to its owner.

## What was verified

- **Native.** The WPF self-test exercised a real window with disposable
  data, simulation, A/B switching, saved state before closing, reopening,
  note text, the playback cue and WAV export. Initial captures omitted the
  window background. Recapturing cleared the apparent dark-on-black issue.
  The test also exposed a shared defect in restoring unselected row names.
  The delivered build restores every row and keeps unchanged items intact.
  Playback position uses elapsed time in quarter-second increments.
  No forced process kill, screen reader session or sample-accurate listening
  test was performed.
- **Weather.** At 390 × 844 in Chromium with reduced motion, all nine
  sequential phase comparisons matched the baseline canvas, accessible
  label, heading and text. Back restored the prior phase. The initial
  960 × 680 background count fell from nine to one. The approximately
  22.4 to 2.5 MiB change counts raw RGBA backgrounds only. The tradeoff is
  repainting on phase changes. An earlier Edge probe reported two
  inconsistent sequential hashes. That result remains unexplained.
- **Game.** With the same emulated viewport and device scale of three,
  the canvas changed from 728 × 360 to 546 × 270, about 44% fewer pixels.
  The measured radial gradient calls per moving frame fell from 87 to two
  in both variants. Both retained the 14 scheduled strikes on timeout and
  supported muted touch recovery. On the delivered build, keyboard 1 lost
  and 2 restored the circuit. A 44.1 kHz recording of the browser gain
  output contained 14 distinct clicks. This checks the generated signal,
  not playback through a physical phone or sustained GPU performance.
- **Asset transfer.** A separate original lighthouse prop passed a clean
  Blender 5.3.1 GLB round trip. All 17 mesh names, locations, dimensions,
  assigned material names and triangle counts matched at four decimal
  places for spatial values. Total geometry was 1,564 triangles across five
  materials. The playable game draws its own scene. The prop is a separate
  test, with no claim about runtime materials, rigging or shader performance.

## Routing and criticism

In a supplied-description exercise, Codex, Claude Code and Antigravity
each chose the intended domain for eight substantive prompts, handled
two trivial edits directly or with existing writing practice, and kept
ten engineering prompts outside the creative workflows. A five-skill
catalog merged asset work and rendering. A seven-skill catalog added a
critic. Neither improved these selections. Six keeps authored and runtime
faults separate while sharing the review.

After installation fresh sessions on all three hosts identified the six
skills and both existing routes from their own listings. This checks
discovery and prompted selection. Implicit invocation on arbitrary
projects remains unmeasured. A separate Codex critic identified 12 of
12 seeded failures in short text traces and cleared both clean examples.
That exercise tests triage of explicit evidence. It gives no estimate of
the chance of noticing a subtle defect during play.

The pilot used no new paid tools. Local model benchmarks, advanced rigs,
splats, adaptive score production, physical devices and broader commercial
distribution need their own evidence before adoption.
