# Scene delivery

Record the actual renderer, framework, loader, decoder and
post-processing versions. Test the project's dependency pair before
changing it. Start with a validated source asset and its current
runtime behavior.

## Compare delivery paths

Compare the baseline with mesh compression and texture compression
separately. For glTF, check required extensions and decoder support.
In Three.js, configure the matching Meshopt decoder and KTX2 loader
when required. Detect KTX2 support against the initialized renderer.
Check the served transcoder files against the selected version.

Try ETC1S for broad color regions and UASTC for detailed normals.
Inspect gradients, alpha edges, highlights and skin deformation after
loading. Compare transfer, decode and transcode times, GPU format,
resident memory and first interactive frame. A smaller download can
still take longer to display.

Test a cold cache, missing decoder, offline retry and navigation away
during loading. Verify progress, fallback and recovery. Check that a
late completion cannot replace the current scene.

## Qualify a renderer change

Keep the current backend as the baseline. For a Three.js node material
or compute trial, await WebGPU renderer initialization. Run the same
scene with native WebGPU and forced WebGL 2 where supported. Include
the existing WebGL path for a GLSL or composer migration. Provide a
reduced treatment for unsupported compute.

Compare the same camera path and event timing with and without post
effects. Inspect transparency, shadows, depth, color and the final
composite. Verify the backend actually selected. Retain a change for
a required feature, measurable target improvement or simpler maintenance
when the accepted response survives.
