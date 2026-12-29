# Rig and animation

Record the rest pose, bone names, forward axis, root motion policy,
joint limits and grip frame. Keep the control rig editable. Identify
the deform skeleton and bake unsupported constraints into the export.

Test shoulder raise, elbow bend, wrist twist, squat and maximum reach.
Inspect weights and volume at the joints from the gameplay camera.
Compare the same pose without IK. Fix collapsing skin with weights
or corrective shapes before changing solver settings.

For a two-link reach, set the pole to define the bend plane. Test near
full extension and across the body. Check that the elbow stays on the
intended side and the wrist aligns with the grip. Key the influence
through approach, hold and release. For a fixed prop, verify the baked
hold. For a moving target, supply the contact interval and socket to
the runtime solver.

For retargeting, compare rest poses, bone mapping, local axes, limb
lengths and root scale. Play a stride and a turn. Step through the
first planted frame, mid-stance and toe-off. Overlay root trajectory,
foot position and contact interval. Measure displacement relative to
the supporting surface during the plant. Separate intended heel roll
from sliding by tracking the planted point.

Replay the original and exported clips at equal times with the same
root motion policy. Compare duration, loop seam, reach, socket alignment
and foot displacement. If only the export slips, inspect baked sampling
and root tracks. If only a blended or interrupted action slips, inspect
the runtime transition.
