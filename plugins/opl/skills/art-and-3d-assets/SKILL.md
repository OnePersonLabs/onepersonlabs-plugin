---
name: art-and-3d-assets
description: Author or repair illustrations, icons, sprite sheets, tiles, meshes, materials, rigs and animation clips. Preserve editable art and verify exports, including glTF reimport. For IK, lighting or contact defects that appear only during play, inspect the runtime scene.
---

# Art and 3D assets

Start with the approved example and the smallest view where the asset must
work. Identify what the viewer should recognize and what must move, deform
or change. For a local edit, check the affected view and preserve the rest.
For consequential revisions, handovers or distribution, read the
[shared review](../creative-direction/references/review.md) before editing.

For a new family, make one representative asset and one difficult variation.
Compare silhouette, spacing, scale, projection, lighting, palette distribution
and detail at delivery size. Identify which features must match and which
can vary. Establish those controls before producing the batch.

Choose the simplest representation that supports the action. Draw distinct
poses for a fixed view. Use a pivoted mesh when a part must turn under
inspection. Keep the editable master, export settings and derivative distinct.

Read only the relevant instructions.

- For drawings, layered icons, tiles and animation sheets, use [2D art](references/2d-art.md).
- For geometry, procedural surfaces and texture maps, use [Meshes and materials](references/meshes-and-materials.md).
- For skeletons, skinning, authored IK and clips, use [Rig and animation](references/rig-and-animation.md).
- For engine delivery or optimization, use [Export and reimport](references/export-and-reimport.md).

Compare the master, exported asset and target playback at the same pose.
Repair the first stage where the defect appears. If the clip holds contact
in isolation and slips during a turn, pass the clip and failing replay to
[runtime animation](../realtime-3d-and-shaders/references/runtime-animation.md).

For a handover, include the editable source, derivative, controls,
protected choices and checks actually run. If the editor or target
is unavailable, supply the preset and precise inspection steps for
the missing check.
