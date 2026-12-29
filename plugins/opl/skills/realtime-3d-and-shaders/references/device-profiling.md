# Device profiling

Use project budgets. If targets are open, test 60 fps on desktop and
mobile, with stable 30 fps as a mobile alternative where the action
permits it. The entire frame has about 16.7 or 33.3 ms respectively.
Treat these as trial conditions.

## Measure the same replay

Run on the weakest supported phone, representative desktop and high
tier as available. Record device, browser or runtime, backend, refresh
rate, power state, viewport, effective pixel ratio and drawing-buffer
size. Use emulation for layout. Use physical devices for sustained cost.

Separate cold entry, first input, warm loop and sustained playback.
For thermal risk, repeat a representative loop for five minutes or
the project's agreed duration. Report median, p95, p99, missed frames,
stalls and input response by phase. Record memory trend and time to
first usable interaction.

Distinguish frame intervals, CPU submission and GPU time. Aggregate
draw calls and renderer counters across all passes before resetting.
Use delayed GPU timings where supported. Discard disjoint samples and
report unavailable timings explicitly.

## Test the suspected cost

- **Fill or bandwidth.** Halve both buffer dimensions and replay.
  If cost falls, compare a lower pixel ratio, smaller shadow coverage
  or fewer full-screen passes. Inventory targets including depth,
  samples and mip levels. A 4K square RGBA8 texture with a full mip
  chain uses about 85 MiB before compression.
- **Submission.** Batch repeated props by material and spatial cell.
  Check CPU time and off-camera culling. Inspect the nearest dense view.
- **First-use stall.** Compare cold and warm runs. Stage decoding or
  shader preparation earlier and measure startup again.
- **Thermal slowdown.** Repeat at lower sustained resolution. Check
  the response after warm-up and during peak overlap.
- **Growth after navigation.** Repeat entry and exit. Trace ownership
  of textures, geometry, materials, render targets and workers.
  Release unused resources after the last consumer leaves.

For each tier, replay contact, cancellation and recovery. Check edges,
text, shadows, visibility and synchronized cues. Exercise resizing,
pause, resume and backend-appropriate recovery. Verify that a tier
switch during the action preserves progress and fires each event once.
Keep the measured variant that meets the budget and preserves the
approved response. Report trade-offs for owner judgment.
