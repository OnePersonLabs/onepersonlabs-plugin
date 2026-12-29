# Controls and timing

Choose a repeatable action at the edge of success. For a jump, approach the
same ledge at the same speed. For a switch, use the same fault and vary the
press around the deadline. Capture a success beside a miss before tuning.

## Trace the action

- **Input.** Record device, binding, raw value, press and release. Compare
  neutral drift, small deflections, full travel and reversal. Check dead zones,
  smoothing and remapping before changing movement. Test taps, holds, repeats
  and simultaneous actions on the supported devices.
- **Rule.** Align the input with the simulation step that consumed it. Record
  the eligible state, accepted or rejected action and reason. Sweep presses
  just before and after the boundary. Check whether a buffered press fires
  once, expires or leaks into a later action. Test late jumps after leaving
  ground separately from early presses before landing.
- **Response.** Mark the first state change, visible motion, audible onset
  and haptic response on a common timeline. Distinguish immediate acknowledgment
  from commitment and impact. Check cancellation and the first moment the
  player can act again. A confirmed hit should correspond to the actual hit.
- **Presentation.** Compare frame intervals and action timing under peak load
  and at different supported refresh rates. Check whether a camera cut, shake,
  occlusion or animation anticipation hides the result. Record the capture
  resolution in time. Engine timestamps alone omit physical input and display
  delay. Use an external recording of the control and screen when measuring
  that full interval.

## Isolate the cause

For sliding feet, mark the planted point in world space through stance and
swing. Compare flat travel with a turn uphill. Inspect contact state, terrain
sampling, root motion, clip speed and constraints at the first divergence.
For a missed target, show the actual hit volume and test adjacent objects,
occlusion and empty space from the player's camera.

Change one mechanism at a time. Compare stopping distance, recovery time and
the ability to reverse direction against the intended weight of the action.
A wider input window can forgive a late press while introducing accidental
actions. Test both before choosing it. Use the project's target and observed
player behavior to set tolerances.

Replay with reduced motion and muted sound. Check whether the player can still
locate the target, distinguish a miss from a hit and act before the deadline.
