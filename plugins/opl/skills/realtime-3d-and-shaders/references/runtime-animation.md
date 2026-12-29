# Runtime animation

## Locate the first error

Replay the isolated clip, the blended action and the full interaction
at matching times. Record the active clips, blend weights, root motion,
contact flags, target transform and solved pose. Step from the last
good frame. Check whether the root moves twice, the state changes early
or the target lags behind its moving parent.

For slipping feet, mark the planted point and draw the root trajectory.
Measure displacement in support coordinates during each plant. Compare
straight travel with a turn uphill and a moving platform. Check ground
normal, contact timing and root velocity before adjusting the clip.
For retargeted clips, compare bone mapping, rest axes and root scale.

## Solve a moving grip

1. Evaluate the base animation and update world transforms. Resolve the
   current socket pose in rig space. Draw the target, effector and pole.
2. For a two-link arm, clamp reach within the feasible interval. Keep a
   stable bend direction near extension. For a longer chain, check link
   order, joint limits and skeleton indices before tuning iterations.
3. Blend influence during approach. Track the moving socket through the
   hold and apply wrist orientation. Release the lock on completion or
   cancellation. Keep the gameplay event independent of solver success.
4. Plot hand-to-socket error in world units and screen pixels through
   the hold. Check elbow flips, wrist drift and the first frame after
   release. Compare against the approved contact tolerance or report
   the observed error for judgment.

Replay a rotated parent, a scaled instance, an unreachable target and
a cancelled approach. Check that the intended miss or recovery reads
clearly. Run two characters on different clips. If both move together,
inspect shared bone references and use independent skeleton instances.
