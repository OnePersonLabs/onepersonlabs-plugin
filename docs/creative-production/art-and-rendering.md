# Game art and rendering

Research snapshot, 29 December 2026. The production recipes below are proposed
experiments. I inspected source, release pages, studio presentations and a local
examples checkout. I did not run the gallery, export assets or benchmark devices.

## Start with a playable shot

Build one interaction that must survive the worst camera angle and the smallest
supported screen. For a rain-soaked repair game, have the player reach for a
valve, turn it and watch a leak stop. For a product configurator, let the user
rotate the valve, change its finish and identify the selected part. A useful
first test is whether someone can point to the handle before touching it and
tell when the operation succeeds. Run it with the actual HUD, finger occlusion
and camera motion. Record the first wrong selection and its frame.

Give the artist control of shape, spacing, values, timing and material response.
Give gameplay control of contact, hit regions and state transitions. Give the
renderer control of resolution, passes and resource lifetime. Use the same
interaction events across quality tiers. A mobile variant can replace a water
simulation with a painted loop while preserving the moment the leak stops.

Pick the representation by what the user can change.

- Use hand-authored sprites for a fixed view with distinct poses. Draw the
  contact pose first. A hinge that can be inspected from every side needs a
  pivoted mesh or an explicit set of views.
- Use a reusable mesh and material for a part that must deform, change finish,
  cast a shadow or take hits. Keep the collider simple and editable.
- Use a captured environment for an irregular, largely static setting when
  parallax matters. Test the intended camera volume before committing to splats.
- For an app with a single static view, export a still and keep controls in
  the host UI. Load the interactive scene on demand only if the task needs it.

## Make a small, repeatable asset handoff

Keep the editable source, export preset and runtime output distinct. Use the
existing project build when possible. A local Blender scene with a named
export collection and a pinned glTF exporter is a practical low-cost 3D path.
Run an authorized export in a separate process against a copy or read-only
input. Write to staging, validate, load in the target and publish the new
artifact only after those checks pass. Preserve the old asset on failure.
[Blender glTF exporter source](https://github.com/KhronosGroup/glTF-Blender-IO)

The handoff needs enough data for a second agent to replay the shot.

| Owner | Record alongside the asset |
| --- | --- |
| Artist | Source path and revision, rights and credits for each input, reference frame, palette, material intent, editable layers |
| Exporter | Tool and preset versions, input and output hashes, stable IDs, units, axes, origin, UV sets, texture roles, required extensions |
| Gameplay | Named sockets, pivots, collision proxy, animation clips, contact events, bounds, expected camera range |
| Renderer | Runtime version, backend, decoder versions, tier variants, byte counts, resource ownership and fallback |
| Reviewer | Replay ID, device, viewport, seed, timestamps, baseline, diagnostics, observed defect and disposition |

Use a simple JSON sidecar for project semantics such as a contact event or a
trimmed sprite's original canvas. Reject missing IDs and ambiguous duplicate
names. Diff the contract on re-export. A renamed grip socket can break a whole
animation set even when every GLB validates.
[glTF 2.0](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html)

Keep the plugin's interface small. A host adapter can expose inspect, propose
export, execute approved export and capture replay. Return the executable,
arguments, input paths, output paths and expected changes before execution.
Bind execution to the approved inputs. Treat embedded asset metadata as data.
An agent without a DCC integration can give the artist the preset and inspect
the returned files. Record which checks actually ran. Local tools avoid
per-generation charges. Check redistribution terms separately from asset rights.

## Author 2D for the camera

Make a contact sheet of idle, anticipation, reach, contact, recovery and
interrupted poses. View it at actual play size against the brightest and
darkest backgrounds. At contact, separate the hand silhouette from the valve
rim. Try a one-frame hold or a sharper angle before adding particles. For an
app icon, make a small-size drawing if the original loses its negative space.

LibreSprite is a local pixel-art option. Keep layered originals and export
lossless frames. A project packer can emit atlas coordinates, untrimmed size,
trim offsets, pivot, duration and event markers. For a first pass, use a
fixed grid with equal cells and a shared foot origin. Godot documents both
individual-frame and sheet workflows. Keep the visual clock tied to simulation
time so frame drops cannot skip a hit event.
[LibreSprite](https://github.com/LibreSprite/LibreSprite)
[Godot sprite animation](https://docs.godotengine.org/en/stable/tutorials/2d/2d_sprite_animation.html)

For pixel art, start with nearest sampling, integer enlargement and a camera
snapped to the logical pixel grid. Test slow diagonal motion and resizing.
For painted art, test filtered edges at the smallest displayed scale. Extrude
border texels and leave room for mip sampling. Inspect atlas seams on light
and dark backgrounds. If feet jump, compare trim offsets and pivots before
editing the art. If outlines darken, check alpha convention and blend state.

For dynamic 2D light, register the normal map to the exact same frame and
trim rectangle. Sweep a point light past the sprite and flip the character.
Check that the lit edge follows the light and that the shadow anchors to
the feet. Keep the hand-painted value structure legible with lights disabled.
[Godot 2D lights and shadows](https://docs.godotengine.org/en/stable/tutorials/2d/2d_lights_and_shadows.html)

## Build geometry around motion

Block the silhouette, negative spaces and clearances at the final camera
distance. Put the valve pivot on the spindle, define a grip socket on the
moving part and sweep the full rotation with the hand proxy attached.
Inspect open seams, intersecting parts, coincident faces and the underside.
Bevel edges where a highlight should turn. Bake small relief when the
silhouette stays intact. Inspect the exported triangles, normals and UV
seams under a moving light. Recheck mirrored parts and negative scales.

For repeated scenery, start with a small kit of silhouettes and a rule for
where each belongs. Place tall reeds along the waterline, reserve a clear
approach to the valve and vary clumps by a saved seed. Keep roots fixed
under wind. Test a dense seed and a traverse through the nearest plants.
Nixxes compared biomes against concept art and changed foliage geometry,
textures, shaders and interaction together. Use that comparison to decide
which missing shape or response matters before increasing density.
[Horizon Zero Dawn Remastered production notes](https://blog.playstation.com/?p=397394)

## Rig for contact and interruption

1. Freeze a rest pose and bone naming convention. Mark the forward axis,
   root motion policy, joint limits and grip frame. Export deform bones and
   baked animation. Keep authoring controls in the editable scene.
2. Test shoulder raise, elbow bend, wrist twist and maximum reach. Inspect
   skin weights, volume loss and seams from the gameplay camera. Correct
   weights or add a corrective shape before increasing solver iterations.
3. Start with an authored reach. For a variable handle position, evaluate
   the base clip, update world transforms, resolve the target in rig space,
   then solve the arm and apply wrist orientation. Blend in during approach,
   lock to the moving socket at contact and blend out on release.
4. For a two-link arm, use an elbow pole and clamp reach inside the feasible
   interval. Preserve a stable bend direction near full extension. For a
   longer chain, Three.js exposes CCD links, iteration and rotation controls.
   Map target, effector and links to the exported skeleton indices. Test with
   a rotated parent and a scaled instance before blaming the solver.
   [Three.js CCDIKSolver](https://threejs.org/docs/pages/CCDIKSolver.html)
5. Replay a moving target, an unreachable target, a cancelled action and two
   characters using different clips. Plot hand-to-socket error in world units
   and screen pixels during the hold. Check elbow flips, wrist drift and foot
   sliding. If both characters move together, inspect shared bone references.
   Use a skeleton-aware clone for independent instances.
   [Three.js SkeletonUtils source](https://github.com/mrdoob/three.js/blob/r188/examples/jsm/utils/SkeletonUtils.js)

## Choose the lighting model before painting maps

For a physically based valve, split exposed brass, painted enamel and rubber
by material response. Keep the paint dielectric and the exposed metal metallic.
Use roughness to distinguish polished edges from worn areas. Start with a
neutral studio environment and a moving key, then check the same asset in the
actual scene. If metal looks black, inspect reflected surroundings before
brightening the base color. Preserve a neutral reference render on export.

For glTF metallic-roughness, keep base color and emissive RGB in sRGB.
Treat normal, occlusion, roughness and metallic channels as data. Pack
occlusion in red, roughness in green and metallic in blue when the maps
share coordinates and resolution. Inspect each channel in isolation.
Keep the bake and runtime tangent conventions aligned. Test a raised mark
with light from both sides to catch an inverted normal axis. Preserve
alpha semantics. Use a cutout for hard-edged leaves and test blended
surfaces from both sides of the camera.
[glTF material specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#materials)

In Three.js, let the glTF loader interpret the asset. For manually loaded
color maps, set the color space explicitly. Blend and light in linear space,
then apply the output transform once. Compare an unlit swatch before and
after post-processing. A washed-out palette often warrants checking the
output transform and exposure before repainting every texture.
[Three.js texture loader](https://github.com/mrdoob/three.js/blob/r188/src/loaders/TextureLoader.js)
[GLTFLoader source](https://github.com/mrdoob/three.js/blob/r188/examples/jsm/loaders/GLTFLoader.js)

For an illustrated character, try a two-band light ramp with art-directed
normals and a per-region threshold. Rotate the key and inspect the face
through the full animation. A single misplaced normal can put a shadow
across the eyes. Arc System Works used vertex data and controlled lighting
to place these boundaries in Guilty Gear Xrd. Borrow the control over the
shadow shape and design a new silhouette and palette.
[Junya Motomura, GDC 2015, slides 15–19](https://media.gdcvault.com/gdc2015/presentations/Motomura_Junya_GuiltyGearXrd.pdf#page=15)

## Make effects communicate a change

Start with a readable dry scene. At the valve event, show a brief directional
burst at the leak, a decreasing stream and a slower decay of droplets.
Separate the immediate confirmation from the lingering atmosphere. Watch
the shot in grayscale, at thumbnail size and with overlapping events.
Check which object attracts attention first. Cut the brightest layer if it
hides the next target. Offer reduced motion with a persistent state cue.
[GDC Visual Effects Bootcamp](https://gdcvault.com/play/1024439/Visual-Effects-Bootcamp-Artistic-Principles)

For a wet surface, drive roughness, puddle coverage and splash rate from
one rain input. Use a stable world-space mask for low regions. Animate
fine ripples independently and fade them with distance. Expose the mask,
normals, depth, emission and final image. Scrub from dry to saturated and
back. Check for swimming patterns, glints that shimmer during a pan and
splashes on dry ground. Pool emitters, cap overlapping transparent pixels
and retire particles on scene exit. Compare a flipbook against the live
shader on the same replay before paying for a simulation.

### What to take from the local Three.js donor

I inspected [Threejs-Awesome-Graphics-Agent-Skills](https://github.com/scottstts/Threejs-Awesome-Graphics-Agent-Skills/tree/53eb5a24097425d82532ec33697ad472750132a4)
at local commit `53eb5a2`, package 0.13.0. Its manifest specifies Three.js
`^0.185.1`. Check the project's runtime before borrowing a shader pattern.
Its router selects a subject
and a separate validation protocol. Keep that split. For the valve shot,
load precipitation surfaces and visual validation first. Add camera or
grading guidance only to resolve an observed problem.

The [wet-puddle adapter](https://github.com/scottstts/Threejs-Awesome-Graphics-Agent-Skills/blob/53eb5a24097425d82532ec33697ad472750132a4/example-gallery/examples/threejs-precipitation-surfaces/wet-puddle-rain/scene.js)
shares `rainProgress` across material, drops and a splash flipbook. It
uses a five-second ramp and a separate final composer path. Reuse the
shared input and inspection controls as design ideas. Replace elapsed
time with a replayable weather curve and make the effect respond to
gameplay. The repo gallery separates scene adapters from reusable effects.
Its thumbnail size and headless capture tell us little about phone cost.
[Gallery README](https://github.com/scottstts/Threejs-Awesome-Graphics-Agent-Skills/blob/53eb5a24097425d82532ec33697ad472750132a4/example-gallery/README.md)

The root license says MIT and the package declares MIT AND GPL-3.0-only.
The source inventory also records third-party exceptions. Check the exact
file, asset and originating revision before reuse. Keep the initial plugin
to original instructions and links. Avoid automatically bundling the gallery.
[Package manifest](https://github.com/scottstts/Threejs-Awesome-Graphics-Agent-Skills/blob/53eb5a24097425d82532ec33697ad472750132a4/package.json)
[Source inventory](https://github.com/scottstts/Threejs-Awesome-Graphics-Agent-Skills/blob/53eb5a24097425d82532ec33697ad472750132a4/source_materials/README.md)

## Treat Gaussian splats as a camera-dependent layer

Use an authorized capture of the workshop as a backdrop. Keep the valve,
floor contact surface, occluders and collision proxies as meshes. Remove
floaters and crop the capture in SuperSplat. Align three landmarks to the
mesh scene and test a walk past the nearest edge. Keep a still or simplified
mesh fallback for devices that miss the target.
[SuperSplat](https://github.com/playcanvas/supersplat)

For Three.js, prototype Spark in a separate route. Its starter uses
WebGLRenderer and Three.js 0.180.0. The release pages list Spark 2.5.0
and Three.js r188. Test the actual dependency pair before upgrading.
Measure transfer, time to first usable view, sorting during a fast orbit,
peak memory and frame pacing. Check holes behind objects, edge halos,
transparent overlap and whether a moving hand disappears behind the scan.
If the camera must enter an uncaptured region, use a modeled room there.
[Spark starter](https://sparkjs.dev/docs/)
[Spark releases](https://github.com/sparkjsdev/spark/releases)
[Three.js releases](https://github.com/mrdoob/three.js/releases)

Qualify capture consent, source images, training implementation, editor,
renderer and export separately. The original Inria implementation restricts
commercial software use. A permissive viewer license does not resolve that
restriction. Use a cleared training path or an already authorized asset.
[Original implementation license](https://raw.githubusercontent.com/graphdeco-inria/gaussian-splatting/main/LICENSE.md)

## Deliver and profile the Three.js scene

Start with the project's renderer. For a new scene that needs node materials,
prototype WebGPURenderer with async initialization and test its WebGL 2
backend explicitly using `forceWebGL`. For an existing GLSL and EffectComposer
scene, retain WebGLRenderer until a port passes the same captures. Backend
fallback does not establish shader or post-processing parity.
[WebGPURenderer](https://threejs.org/docs/pages/WebGPURenderer.html)
[WebGLRenderer](https://threejs.org/docs/pages/WebGLRenderer.html)

Inspect the original GLB with `gltf-transform inspect input.glb`. Validate
the original and each derivative with Khronos glTF Validator. Pin the
validator build since its releases include development builds. Compare
an uncompressed baseline with a meshopt variant and a KTX2 texture variant
independently. Test ETC1S for broad color regions and UASTC for detailed
normals. Inspect block artifacts, alpha edges and gradients. Use a stable
KTX toolchain and qualify release candidates separately.
[glTF Transform CLI](https://gltf-transform.dev/cli)
[Validator releases](https://github.com/KhronosGroup/glTF-Validator/releases)
[meshoptimizer](https://github.com/zeux/meshoptimizer)
[KTX releases](https://github.com/KhronosGroup/KTX-Software/releases)

Configure `GLTFLoader.setMeshoptDecoder` and `setKTX2Loader` when the
asset requires them. Serve the matching transcoder files locally and run
KTX2 support detection against the initialized renderer. Exercise a missing
decoder, cold cache and offline retry. Compare transfer and decode time,
GPU format, peak memory and the first interactive frame. File size alone
misses transcode cost and resident texture size.
[GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html)
[KTX2Loader](https://threejs.org/docs/pages/KTX2Loader.html)

Use an agreed frame target. At 60 Hz the entire frame gets 16.67 ms.
At 30 Hz it gets 33.33 ms. Start with a 60 Hz desktop and a 30 Hz mobile
experiment if product targets are open. Run the same replay on the weakest
supported phone, a desktop with integrated graphics and the intended high
tier. Record browser, backend, device, pixel ratio, drawing-buffer size,
power state and refresh rate. Include cold start, first interaction, a
warm loop and a sustained five-minute run. Report median, p95, p99 and
missed frames separately for startup and steady state.

| Symptom | Controlled change | Decision |
| --- | --- | --- |
| GPU cost rises with screen size | Halve each buffer dimension and replay | If cost falls, cap pixel ratio and reduce full-screen passes, transparency or shadow coverage |
| CPU submission dominates | Batch repeated props by material and spatial cell | Keep batching if frame time improves and off-camera cells still cull |
| First interaction stalls | Compare cold and warm runs with the same camera | Stage decoders and shader compilation before first use, then measure startup again |
| Warm phone slows down | Repeat the loop at a lower sustained resolution | Keep the tier that holds the agreed target and preserves the contact cue |
| Memory grows after navigation | Load, unload and revisit the scene repeatedly | Track shared ownership and release unused textures, geometry, materials, targets and workers |

At 1920 × 1080 CSS pixels, DPR 2 produces 8.29 million pixels. One RGBA16F
target costs about 63 MiB before depth, multisampling or extra passes.
Inventory every target. Aggregate renderer counters across the whole frame
and reset once per frame. Use delayed WebGL timer queries where supported
and discard disjoint samples. Check WebGPU timestamp support before use.
Report GPU time as unavailable when unsupported. CPU submission time and
frame intervals measure different things.
[Three.js Info](https://threejs.org/docs/pages/Info.html)
[WebGL timer query specification](https://registry.khronos.org/webgl/extensions/EXT_disjoint_timer_query_webgl2/)
[WebGPU adapter features](https://developer.mozilla.org/en-US/docs/Web/API/GPUAdapter/features)
[WebGL best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices)

## Review the shot in motion

Freeze camera path, simulation step, seed, input events, assets, lighting
and exposure. Capture final and no-post views at near, intended and far
distances, plus a stress seed. Keep a short clip through contact, release,
interruption and camera reversal. Compare matched frames with the baseline.
For stochastic effects, compare a time window and a stable mask. A pixel
diff alone cannot judge the timing of a gesture.
[Donor validation protocol](https://github.com/scottstts/Threejs-Awesome-Graphics-Agent-Skills/blob/53eb5a24097425d82532ec33697ad472750132a4/skills/threejs-visual-validation/SKILL.md)

Ask the artist to mark the first frame where the silhouette, material or
motion breaks the intended read. Ask QA to reproduce that frame on the
target tier and attach the relevant diagnostic. Have a fresh player operate
the control without coaching. Keep the chosen variant only if the interaction
remains legible, contact holds through interruption and the target device
meets the agreed budget. Record missing device runs and unresolved artist
judgments explicitly. A plugin can produce the comparison and identify a
regression. The art director owns the final visual choice.
