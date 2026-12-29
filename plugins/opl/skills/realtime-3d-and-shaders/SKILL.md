---
name: realtime-3d-and-shaders
description: Integrate and profile real-time 3D scenes, shaders, procedural effects, VFX, Gaussian splats and runtime animation. Diagnose IK, lighting, rendering and frame pacing on target devices. Preserve interaction cues across graphics backends and quality tiers.
---

# Real-time 3D and shaders

Start with the project's renderer, asset versions and accepted scene.
Identify the action, the visible response and what must survive a cheaper
treatment. For a narrow defect, reproduce the failing view first.
For consequential revisions, handovers or distribution, read the
[shared review](../creative-direction/references/review.md) before editing.

Build or replay one interaction at the hardest camera angle and smallest
supported viewport. Include the actual HUD, input and coordinated sound
when they carry the cue. For a valve, check whether the handle is visible
before the reach, the hand stays attached during rotation and the leak
stops on the correct event.

Freeze the build, camera path, simulation step, seed, inputs, lighting
and exposure. Capture the first failing frame and enough motion to see
its cause. Change one control and replay against the original. Use the
project's inspection facilities or a temporary diagnostic for the specific
uncertainty. Read only the branches that apply.

- For moving targets, retargeting, blends or sliding feet, use [Runtime animation](references/runtime-animation.md).
- For shader appearance, weather, particles or sensory variants, use [Shaders and effects](references/shaders-and-effects.md).
- For captured environments, use [Gaussian splats](references/splats.md).
- For loaders, compression or backend changes, use [Scene delivery](references/scene-delivery.md).
- For target cost, quality tiers or recovery, use [Device profiling](references/device-profiling.md).

Keep simulation events, hit regions and state transitions under gameplay
control. A tier can change how the leak looks while preserving when it
stops. If the defect occurs in the isolated export, return the failing
pose and asset revision to [art and 3D assets](../art-and-3d-assets/SKILL.md).

For a handover, include the replay, render settings, target evidence,
protected response and remaining unknowns. Label untested hardware and
unresolved artist or player judgments.
