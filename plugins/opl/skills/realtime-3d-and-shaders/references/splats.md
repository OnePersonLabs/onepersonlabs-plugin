# Gaussian splats

Use a cleared capture for a largely static setting where parallax
matters. Check consent and rights for images, training, editing,
rendering and export separately. Start with the required camera volume
and a still or simplified mesh comparison.

Crop stray points and align at least three distinct landmarks with the
mesh scene. Check scale and orientation from another view. Use explicit
geometry for contact surfaces, collision, navigation and moving parts.
Place occluders where a hand or tool must pass behind a captured object.

Test the actual format and renderer pair in an isolated scene. Walk
past the nearest edge, orbit quickly, reverse direction and inspect
the limits of the allowed camera path. Check holes behind objects,
floaters, halos, sorting lag, transparent overlap and whether a moving
hand disappears at the wrong depth. Test the route into any uncaptured
area. Model that area if the interaction requires it.

Measure transfer, first usable view, peak memory and frame pacing on
the target device. Compare the same route with the simpler backdrop.
If the renderer or loader also changes, report the comparison as a
whole-stack result. Test fallback on load failure and verify that the
same landmarks, controls and collision remain usable.
