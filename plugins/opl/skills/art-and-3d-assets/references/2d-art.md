# 2D art

## Draw for the actual view

Place the work beside its closest siblings in the actual layout. Check
the smallest size, light and dark backgrounds and any crop. For an icon,
match the family's optical weight, corner treatment and clear space.
If the opening closes at small sizes, redraw the negative space there.
Preserve intentional irregularities that identify the drawing.

Keep editable layers and stable names for interactive parts. For a tagged
illustration, change one layer and regenerate. Check that its hit region
still follows the part and neighboring controls still resolve to their
original layers. Inspect actual transparency over contrasting backgrounds.

## Animate the contact

Draw the contact pose first. Show idle, anticipation, reach, contact,
recovery and interruption together at play size. Check that the hand and
handle remain distinct at contact. Test a clearer angle or longer hold
before adding an effect. If generated poses drift, reuse a keyed drawing,
rig or rendered model to keep proportions and landmarks fixed.

Play at the intended cadence and step through each transition. Check
frame order, duration, loop closure and the first frame after cancellation.
Overlay the pivot, collision shape and contact marker. Check both facing
directions. Keep hit timing tied to simulation events so a skipped visual
frame cannot lose the action.

## Pack and inspect

Start with equal cells and a shared origin. For trimmed frames, retain
the original canvas size, crop offset, atlas rectangle, pivot, duration
and event markers. Reassemble on the original canvas. If feet jump,
compare offsets and pivot units before editing the poses.

- For pixel art, test nearest sampling, integer scaling and a camera
  snapped to the logical grid. Watch slow diagonals and resize transitions.
- For painted art, extrude edge texels and allow padding for the smallest
  sampled mip. Inspect seams during motion. For dark fringes, compare
  straight or premultiplied alpha against the blend mode.
- For tiles, repeat a patch across both axes. Pan across joins and inspect
  repeated motifs, collision gaps and corners where four tiles meet.
- For lit sprites, match normal maps to the exact crop and pivot. Sweep a
  light across both facings. Check the lit edge and foot shadow, then
  disable lighting to check the painted values.
