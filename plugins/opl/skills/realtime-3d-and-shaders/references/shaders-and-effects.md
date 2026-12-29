# Shaders and effects

## Isolate the response

Capture the scene with the effect off, the effect alone and the final
composite. Keep the shader source versioned. Expose only controls that
affect the intended region, onset, intensity, decay or cost. Replay
minimum, typical and maximum values. Check the first frame the effect
obscures the next action.

Choose diagnostics by symptom.

- For a washed-out palette, compare an unlit swatch before and after
  post-processing. Check color texture decoding, linear blending,
  exposure and a single output transform. Inspect data maps separately.
- For misplaced highlights, inspect normals and roughness under a
  moving key. Compare world and object coordinates while moving the
  object and camera independently. Watch for sliding patterns.
- For missing or doubled edges, inspect depth, alpha, draw order and
  the mask. Move an opaque object through the effect. Check both sides
  and the nearest camera position.
- For flicker, compare a still camera with a slow pan and reversal.
  Inspect distance fades, thin highlights and sampling at each tier.
  Compare a time window for stochastic effects.

## Drive related effects together

For rain, replay one weather curve across surface roughness, puddle
coverage, splashes and any coordinated sound. Use a stable world-space
mask for low areas. Keep ripple speed independently adjustable. Scrub
dry to saturated and back. Inspect the mask for splashes on dry ground
and compare the sound and image on the same event timeline.

For a stopped leak, separate the directional burst, stream cutoff and
droplet decay. Test interruption, repeated activation and overlapping
events. Inspect overdraw at peak activity. Limit emitter count and
transparent coverage. Reuse emitters and retire them on scene exit.

Compare live simulation with a seeded loop or flipbook on the same
replay. For reduced motion, preserve a persistent state cue and remove
unnecessary flashes or camera motion. Test the result muted and at
small size. Check that the user can still identify the changed state.
