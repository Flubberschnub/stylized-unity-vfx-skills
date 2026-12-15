# Authoring in Unity

Follow the project's existing content workflow. Check the installed package source or version-matched API when an editor operation is uncertain. Match the actual quality tier's render pipeline and renderer, including depth, opaque texture, transparency, HDR, post effects and target compute support. A pink or invisible preview needs a binding and pipeline check before art tuning.

## Pick a tool per visible job

| Job | Starting point | First costly failure to check |
| --- | --- | --- |
| Dense field, turbulent plume, attracted motes | VFX Graph | Compute support, bounds when the source leaves frame, translucent overdraw |
| Discrete burst, small interactive particles, surface response | Particle System | Simulation space, pooled state, trails after cancellation |
| Directed streak or swept path | Trail Renderer, sampled mesh or particle strip | Gaps at low frame rates, history on teleport, ribbon twist edge-on |
| Held volume, crisp ring, expanding front | Mesh plus Shader Graph or pipeline material | Near-plane clipping, unintentional backface loss, sorting |
| Drawn breakup or foam | Flipbook on a shaped mesh or particles | Cell order, padding, mip bleed, uniform dissolve |

Build the principal form from geometry or controlled particle positions. A sprite can supply surface variation. For a moving mass, displace the outline, vary thickness and expose the far side through gaps. If a turn reveals a single plane, add real cross-section or a second depth layer where the view requires it. Use a camera-facing glint only for an optical accent.

## VFX Graph

1. Inspect the VisualEffect component's actual asset, initial event, seed, play rate, property overrides and any Timeline or property binder writes. Identify coordinate spaces on ports and transforms. Inspect installed graph templates and editor operations before creating new graph content.
2. For a pulse, connect an event to a spawn burst. For a sustained effect, separate start and stop. Set particle lifetime, position distribution, initial velocity and per-particle variation in Initialize. Update position, attraction, drag, turbulence, collision and age-driven breakup in the appropriate spaces. Pick a mesh, quad or strip output for the silhouette. Check whether output-only attributes also need to drive simulation or bounds.
3. Expose a small set of controls the caller actually needs. Resolve names and types through the asset or matching component checks such as `HasFloat` before `SetFloat`. Apply values before the consuming event. Avoid an implicit initial event plus a second explicit burst. Use per-instance overrides for studies. A copied prefab can still share its graph, material and textures.
4. Size capacity from the peak number alive across overlapping bursts and continuous emission, then verify. Include detached pieces and displacement in bounds. Check culling when only the tail is visible, sorting and output compatibility. Stopping spawn and clearing the simulation are separate decisions.
5. When graph authoring is unavailable, use supported exposed parameters, a compatible existing graph, or a deliberate companion layer. Keep native assets under Unity's serialization and import workflow. State which parts were actually authored.

## Particle System and trails

- For a timed burst, configure Main duration, start lifetime/speed/size, loop, simulation space, scaled or unscaled time and play-on-awake. Use a burst with continuous rates disabled when testing single impacts. Shape controls initial distribution. Color and size over lifetime can sharpen the leading edge and thin the tail. Use separated seeds for repeated emitters.
- A held charge can remain local. Dust left on a floor should stay in world space or a stable surface transform. For moving emitters, check inherited velocity and whether to emit per unit distance. Avoid applying the parent scale twice.
- Check actual renderer material, render mode, mesh facing, vertex streams and sorting. A custom stream must reach the shader channel it expects. Match the texture sheet's row order and select frames by age or explicit timing. On return to a pool, clear old particles, trail histories and sub-emitters according to the intended tail. Reapply overrides on reuse.
- A simulated particle collision is a candidate for a cosmetic response. Keep any gameplay hit test in its existing authority path.

## Surface and lifetime

Inspect owned textures by channel and purpose. Confirm color versus linear data, wrap, UV orientation and padding. For an eroding shape, sweep a mask threshold and retain a narrow contrasting lip near the threshold. Offset dissolution of interior and edge. Break a plume by opening gaps and shedding separate pieces, then reduce opacity. Keep solid darks when using additive emission for highlights. For refraction and soft contacts verify pipeline support before relying on screen textures.

Try the least expensive change that preserves the cue. Reduce screen coverage and stacked transparent layers before stripping the one readable contour. Test overlap, interruption, rapid replay and distance where authorized. Measure GPU cost and draw calls under representative camera coverage before making performance claims.
