# Adaptive scores

Define what each musical change tells the listener. Map game states to
musical states and specify the transition in both directions. Give urgent
feedback its own immediate cue when waiting for a musical boundary would
miss the action window.

## Select the arrangement

- **Synchronized layers** suit continuous intensity changes. Arrange the
  parts together and render from one origin. Keep a common playhead as
  layers enter and leave. Solo and combine them to check rhythm, harmony,
  phase and balance. Independent generations need alignment checks before
  use as layers.
- **Sections** suit distinct locations or phases. For each transition,
  specify the exit point, entry point, pickup, tail, fade and maximum
  acceptable delay. Measure the actual tempo and bar length. Choose an
  immediate, beat, bar or phrase boundary by listening to the join and
  checking the wait against the scene.
- **Separated stems** can restore control over an authorized master when
  the session is unavailable. Confirm permission and tool terms. Check
  exposed bleed, artifacts, mono loss and drift after repeated loops.

For Godot, check the project's version of
[synchronized streams](https://docs.godotengine.org/en/stable/classes/class_audiostreamsynchronized.html)
for layers and [interactive streams](https://docs.godotengine.org/en/stable/classes/class_audiostreaminteractive.html)
for sections. Use the equivalent timing mechanism in the current engine.

## Stress the transition

Define what happens to a pending change when the state reverses. Test
entry, exit and rapid reversal just before, on and after the boundary.
Check which request wins, whether a tail overlaps the next attack and
whether the original playhead survives a return. Repeat after pause and
resume. Listen for gaps, clicks, doubled transients and drift.

Record meter, tempo, source sample rate, loop points in samples, pickups,
tails and runtime encodes. Check decoded length and loop points after
compression or resampling. Play several cycles in the runtime. Listen
across the seam for a cut-off decay or an accumulating effects return.
Matching endpoint samples alone cannot establish continuity.
