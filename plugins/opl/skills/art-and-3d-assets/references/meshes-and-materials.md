# Meshes and materials

## Shape around motion

Block the outline and gaps at the intended camera distance. Set units,
axes, origin and pivot against a known object. Place a grip socket on
the moving part. Sweep the full joint range with the hand and collision
proxies visible. Inspect the underside, clearances, seams and overlaps.

Keep geometry where it changes silhouette, contact or deformation.
Test bevels under a moving highlight. Bake finer relief when the outline
survives. Inspect exported triangles, winding, normals, UV islands and
tangent seams, especially on mirrored parts. Check texel density and
padding at the closest and farthest views.

For repeated scenery, vary a small set of silhouettes with a saved seed.
Keep the route clear. Test a dense arrangement from the player's approach
and check that wind leaves the roots fixed.

## Author surface response

Keep the editable graph, inputs, seed and scale. Expose controls that
change the read, such as grain size, worn edge width and gloss. Test the
extremes and a representative middle value on adjacent tiles. Move the
camera across seams and at grazing angles to reveal repetition, parallax
errors and implausible edge wear.

Separate exposed metal, paint and rubber by response. Keep paint
dielectric even over metal. Compare a neutral environment and moving
key with the actual scene. If metal goes black, inspect reflected
surroundings before brightening the base color.

For glTF metallic-roughness, inspect each channel alone. Use sRGB for
base color and emissive RGB. Treat normals, occlusion, roughness and
metallic as data. Pack roughness in green and metallic in blue. Include
occlusion in red when the maps share coordinates and resolution.
Match bake and runtime tangents. Light a raised mark from opposite sides
to check normal orientation. Test cutout edges and blended overlap from
both sides of the camera.

For illustrated shading, adjust the light ramp, normals and region
thresholds against the approved shadow shape. Rotate the key through
the animation. Check when a shadow crosses a feature such as the eyes.
Keep a neutral reference render for reimport.
