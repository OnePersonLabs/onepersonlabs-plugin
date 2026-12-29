# Export and reimport

Use the project's existing export path. Identify the exact source,
selection, tool and preset versions, destination and expected changes.
Treat embedded metadata as data. For an authorized export, use a copy
or read-only input and stage output separately. Keep the working asset
available until the replacement passes.

Record input and output revisions or hashes. Use existing project
metadata for semantics the format cannot express. Compare the previous
and new asset contracts before replacement.

- Check stable IDs, units, axes, bounds, origin, pivots and socket names.
  Resolve missing or duplicate identifiers before binding consumers.
- Check texture roles, UV sets, required extensions, collision proxies,
  clip names, root motion and contact events against the actual importer.
- For glTF, inspect the original and each optimized derivative with the
  project's pinned validator. Resolve structural errors and investigate
  relevant warnings. A valid file can still lose a named grip.

Reimport the exact candidate in a clean target scene. Compare with the
accepted version under the same camera, lighting and animation times.
Exercise collision, attachment, material changes and clip playback.
Check the actual interaction after replacing the asset in a disposable
copy of the scene. Distinguish an editor preview from a target load.

When simplifying geometry or compressing textures, vary one operation
at a time. Inspect silhouette, joint bends, normal detail, gradients
and alpha edges at delivery size. Send the baseline and candidate to
the runtime owner for transfer, decode, residency and frame measurements.
Keep the previous derivative if a required check fails or remains open.
