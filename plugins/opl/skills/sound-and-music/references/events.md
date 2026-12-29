# Event playback

For each consequential sound, record the state change that starts it, the
source and listener positions, intensity, priority, variations, repeat policy,
stop condition and equivalent visual or tactile cue. Use the existing event
or asset definitions. Keep the meaning stable across variants.

## Choose the trigger

- **One-shot.** A switch press can acknowledge contact immediately. Reserve
  the power-restored cue for a successful state change. Replay duplicate
  requests and a failed write. Verify that only one success plays.
- **Continuous sound.** Drive a motor or receiver from the same state as
  its visible response. Smooth movement within the useful response window.
  Use distinct entry and exit thresholds if a noisy signal keeps retriggering.
  Test rapid reversals, stillness and leaving range.
- **Competing voices.** Set limits per source and event. Specify what to
  queue, interrupt or drop. Protect actionable cues from incidental repeats.
  Cancel obsolete dialogue and its captions together. Test a critical event
  during a burst of effects and at the cooldown boundary.

## Trace the sound

Capture the triggering input, state change, scheduling request, intended
start, audible onset and matching visible response. Align clocks using a
shared event. Check the actual recording for leading silence, a slow attack
or a late output path. A scheduled start alone gives no audible onset time.
Distinguish a dropped event from a voice that played under a louder sound.

For Web Audio, schedule precise starts against the
[audio clock](https://developer.mozilla.org/en-US/docs/Web/API/AudioBufferSourceNode/start).
Let gameplay request the change. Test the first action after a user gesture
with a suspended context. Check that a blocked start can recover without
replaying stale cues.

Change output devices, pause, background and resume. Check mute and the
intended silent-mode behavior. Verify that continuous sounds resume from
current state without doubling. Move the listener, turn away and cross an
occluder. Check whether the cue remains locatable and arrives before the
last useful action. Repeat muted with the equivalent cue.
