# Unity construction

## A practical system

Start with a deterministic clock in seconds, a fixed **preview** seed and a saved camera. For repeated gameplay casts follow [the variation examples](force-and-variation.md#keep-the-identity-change-the-cast). Use separate emitters or independently authored renderers for the jobs below. Small systems can combine jobs if their phases and depth stay independent. Expose only useful controls such as origin, axis, duration, radius, event time and tint. Keep the simulation bounds large enough for detached pieces. Inspect culling when the source leaves the view.

| Job | Practical construction | What to check |
|---|---|---|
| Silhouette | Staggered particles with changing drawings for air and impacts. For a solid form use a closed mesh or a volume on a bounded proxy with near and far intersections | Edge-on camera, self-occlusion, gaps, depth and clipping |
| Pigment and light | Offset inner mass, crest fragments and emissive cuts. Use Unlit with Alpha Clipping for ink, limited translucency for glass, additive for sparks | The dark region still reads under bloom. Overlaps change under parallax |
| Motion | Particle age in seconds, event gates and stepped indices for cuts, pigment and disconnected chips | A fixed point shows new drawings. A pause or time scale has explicit behavior |
| Impact | Brief bright core, colored cut, separated flecks. Add a subtle pressure flipbook only where it helps | One readable hit per contact. Keep contrast local |
| Ground | Surface-aligned animated dust, world-space contact and pressure, particles lifted by the event | Stable light, no rotating flat disk, no straight floor cut through the shape |
| Fragments | Ballistic or flow-driven particles with drag, asymmetry, delayed spawn and staggered release | Avoid twin silhouettes, random confetti and long straight lines |

Use an isolated Unity prefab or prefab variant per revision. In a script-driven pipeline stage a copy of the host, compile the graphs and shaders, save assets, load them again, enumerate dependencies and run the saved effect offscreen. In the Editor, check `AssetDatabase.GetDependencies(prefabPath, true)` and inspect a fresh instance's component overrides, material slots, textures and event bindings. Capture it through a camera rendering to a RenderTexture. An alternate implementation can use ordinary Particle System modules and Shader Graph subgraphs. A shader preview or a composed movie alone does not verify a system.

Follow the project's existing content workflow. Check the installed package source or version-matched API when an editor operation is uncertain. Match the actual quality tier's render pipeline and renderer, including depth, opaque texture, transparency, HDR, post effects and target compute support. A pink or invisible preview needs a binding and pipeline check before art tuning.

## Choose the Unity renderer

| Job | Starting point | First costly failure to check |
| --- | --- | --- |
| Dense field, turbulent plume, attracted motes | VFX Graph | Compute support, bounds when the source leaves frame, translucent overdraw |
| Discrete burst, small interactive particles, surface response | Particle System | Simulation space, pooled state, trails after cancellation |
| Stylized impact, vapor or dusty pressure wave | One-shot flipbooks on VFX Graph quads or Particle System particles, distributed in depth | Atlas running sideways, edge-on disappearance, opaque stacking, static expanding ring |
| Directed streak or swept path | Trail Renderer, sampled mesh or particle strip | Gaps at low frame rates, history on teleport, ribbon twist edge-on |
| Held volume, precise warning boundary or edge that must hold in profile | Mesh plus Shader Graph or pipeline material | Near-plane clipping, unintentional backface loss, sorting |
| Drawn breakup or foam | Flipbook on a shaped mesh or particles | Cell order, padding, mip bleed, uniform dissolve |

Build the principal form from controlled particle positions or geometry. For closed geometry, use a `MeshRenderer` or VFX Graph Output Particle Mesh. For a moving mass, displace the outline, vary thickness and expose the far side through gaps. If a turn reveals a single plane, add a second depth layer or real cross-section where the view requires it. Keep the modeling, shader and prefab workflow required by the project. For example, a project may require Blender sources, Amplify Shader Editor graphs and prefabs saved in the Unity Editor. In that case translate the sampling math below into the approved graph tool.

### VFX Graph

1. Inspect the VisualEffect component's actual asset, initial event, seed, play rate, property overrides and any Timeline or property binder writes. Identify coordinate spaces on ports and transforms. Inspect installed graph templates and editor operations before creating new graph content.
2. For a pulse, connect an event to a spawn burst. For a sustained effect, separate start and stop. Set particle lifetime, position distribution, initial velocity and per-particle variation in Initialize. Update position, attraction, drag, turbulence, collision and age-driven breakup in the appropriate spaces. Pick a mesh, quad or strip output for the silhouette. Check whether output-only attributes also need to drive simulation or bounds.
3. Expose a small set of controls the caller actually needs. Resolve names and types through the asset or matching component checks such as `HasFloat` before `SetFloat`. Apply values before the consuming event. Avoid an implicit initial event plus a second explicit burst. Use per-instance overrides for studies. A copied prefab can still share its graph, material and textures.
4. Size capacity from the peak number alive across overlapping bursts and continuous emission, then verify. Include detached pieces and displacement in bounds. Check culling when only the tail is visible, sorting and output compatibility. Stopping spawn and clearing the simulation are separate decisions.
5. When graph authoring is unavailable, use supported exposed parameters, a compatible existing graph, or a deliberate companion layer. Keep native assets under Unity's serialization and import workflow. State which parts were actually authored.

### Particle System and trails

- For a timed burst, configure Main duration, start lifetime/speed/size, loop, simulation space, scaled or unscaled time and play-on-awake. Use a burst with continuous rates disabled when testing single impacts. Shape controls initial distribution. Color and size over lifetime can sharpen the leading edge and thin the tail. Use separated seeds for repeated emitters.
- A held charge can remain local. Dust left on a floor should stay in world space or a stable surface transform. For moving emitters, check inherited velocity and whether to emit per unit distance. Avoid applying the parent scale twice.
- Check actual renderer material, render mode, mesh facing, vertex streams and sorting. A custom stream must reach the shader channel it expects. Match the texture sheet's row order and select frames by age or explicit timing. On return to a pool, clear old particles, trail histories and sub-emitters according to the intended tail. Reapply overrides on reuse.
- A simulated particle collision is a candidate for a cosmetic response. Keep any gameplay hit test in its existing authority path.

### Carry one layout into Unity

Apply the cast's seed and resolved ranges **before** the first event. In VFX Graph, choose stable values in Initialize and carry them into Update. Evaluate motion from age there. A fresh random direction every update causes jitter. For a small number of placed particles in Shuriken, set individual positions, velocities, sizes and rotations through `ParticleSystem.EmitParams` or seeded bursts. Disable any duplicate automatic burst. Keep per-emitter seeds independent. See [sampling](review.md#sample-the-unity-effect) for replay.

Follow one particle from birth. Hide the others, hold its transform still and scrub the cells. Then hold the cell still and scrub the transform. Finally play both. This separates bad source motion, double travel, incorrect facing and a frozen age input. Test the saved prefab again with all layers enabled.

## Flipbook contract

Inspect actual cells, including secondary accents. For example a 2 by 2 impact sampled as a single cell draws four identical bursts. Check gutters, axis order and useful alpha over black and middle gray. Linear data is appropriate for masks. Inspect RGB separately from alpha. One useful custom layout puts mass in red, inner light in green, detached islands in blue and relief in alpha. A pack can use a different contract. Record it.

In the Texture Importer disable sRGB for packed data and check Wrap Mode, filtering and platform compression. Choose one place to select the cell. For a VFX Graph output that supports flipbooks, set UV Mode to Flipbook, set Flip Book Size to the column and row counts and drive `texIndex` from particle age. For Shuriken use Texture Sheet Animation in Grid mode, set Tiles X and Y and check the frame progression on a single particle. In Shader Graph the [Flipbook node](https://docs.unity3d.com/Packages/com.unity.shadergraph@17.3/manual/Flipbook-Node.html) can select a whole cell with Invert Y enabled for a top-first sheet. Disable frame blending for hard cuts. Feeding already tiled UVs into a second selector crops the drawing twice.

The following HLSL expects a row-major sheet with a top-left origin, equal unpadded cells and normalized cell coordinates. Adjust for any pack-specific gutters or flipped rows. Use the actual source sheet dimensions in pixels. In Unity, check the imported resolution after platform overrides. The snippet uses the bound texture's reciprocal dimensions. Its row index starts at the top while `LocalUV` runs from bottom left to top right inside each cell.

For a fragment-stage [Shader Graph Custom Function](https://docs.unity3d.com/Packages/com.unity.shadergraph@17.3/manual/Custom-Function-Node.html), save this as a project-owned HLSL include. Use File mode, Float precision and the name `StylizedFlipbook`. Match the signature below using a non-Bare Texture2D, Vector2 UVs, scalar controls and Vector4 and Float outputs. Supply `Age` and `Start` in seconds on the same clock. Multiply coverage and emission by `Visible` so a held last cell cannot light the empty tail.

```hlsl
//UNITY_SHADER_NO_UPGRADE
#ifndef STYLIZED_FLIPBOOK_INCLUDED
#define STYLIZED_FLIPBOOK_INCLUDED
void StylizedFlipbook_float(UnityTexture2D Sheet, float2 LocalUV,
    float Cols, float Rows, float Count, float Age, float Start, float FPS,
    float Loop, out float4 Channels, out float Visible)
{
    float2 grid = max(1.0, floor(float2(Cols, Rows)));
    float last = clamp(floor(Count), 1.0, grid.x * grid.y) - 1.0;
    float tick = floor(max(0.0, Age - Start) * FPS);
    float frame = Loop > 0.0 ? fmod(tick, last + 1.0) : min(tick, last);
    float2 cell = float2(fmod(frame, grid.x), grid.y - 1.0 - floor(frame / grid.x));
    float2 inset = 0.5 * grid * Sheet.texelSize.xy;
    float2 uv = (cell + lerp(inset, 1.0 - inset, saturate(LocalUV))) / grid;
    Channels = SAMPLE_TEXTURE2D(Sheet.tex, Sheet.samplerstate, uv);
    Visible = (Age >= Start && (Loop > 0.0 || tick <= last)) ? 1.0 : 0.0;
}
#endif
```

Gate visibility before Start and after the last exposure. A clamped release still needs a zero-coverage end cell or an explicit end gate. Test minified mips for neighboring cell bleed. Add gutters or author isolated mips where needed. Make sure Count, rows, columns, dimensions and FPS are positive. Keep the cell clock independent of capture rate. Try changing dominant drawings every two to four frames at 60 fps and thinner accents every one to three. Watch at normal speed and adjust to the material. Redraw inside the outline as well as around it. A translated or bent sheet alone will repeat its dents.

Check a numbered 2 × 2 sheet at 15 drawings per second in a 60 Hz take. With Start at zero, frames 0, 4, 8 and 12 should show top left, top right, bottom left and bottom right. At frame 16 a one-shot should be invisible and a loop should return to top left. Repeat with Count set to three to catch an unused last cell.

### Surface and lifetime

For an eroding shape, sweep a mask threshold and retain a narrow contrasting lip near the threshold. Offset dissolution of interior and edge. Break a plume by opening gaps and shedding separate pieces, then reduce opacity. Keep solid darks when using additive emission for highlights. For refraction and soft contacts verify pipeline support before relying on screen textures.

## Make the force legible

- **Aura** — Keep the character readable through a broken, irregular envelope. Anchor the base, build scalloped crests at multiple radii, and cut through the glass during release. Separate the surge timing from individual flickers.
- **Energy and beams** — Start at the source and open the body quickly. Preserve an overlapping, torn rim in the rear view and build a separate contact event. Avoid parallel filaments, stripe seams and a solid disk on the end. Follow the camera and origin rules of the ability.
- **Ice and water** — Stagger facets along the actual front. Let chips catch light in short groups. Drag cold smoke along the floor. Check transmitted ground contrast through a water sheet, keep the foam broken and give the return splash its own trajectory.
- **Slash** — Attach a held sweep to the measured base and tip paths over time. The first-person view may need its own projected path. An independent flying cut travels edge first and keeps the cutting plane readable from behind. For a slash of light use the timeline, layers and breakup in [slashes](slashes.md).
- **Blast or collapse** — Check the unlit mass in two side views. Give each lobe a front and back, irregular gaps and distinct sizes. Detach embers and dust after the impulse. Track one smoke puff as it rises on fixed local axes. Cut holes through its interior, shear edges, then separate wisps. Never wrap smoke back into flame.
- **Pull or vortex** — Make loose material show pickup, acceleration and release. Record a locked view in addition to a moving pass. Compare changes in the waist, crest and contact patch independently.

## Tie the effect to the attack

An effect that looks right on its own can still feel detached. These points came up again and again once attacks were played.

- **One clock.** Run drawings, pieces, light, scene dim and lens on the attack's own time, so a hit pause holds them together. What belongs to the target, such as its star and sparks, runs on through the pause. With everything frozen a hit looks stuck.
- **A hit can come first.** In a running game an effect often starts a frame after its cue. If the hit lands before the strike is drawn, the pause freezes a picture without it. Jump to the strike when a hit arrives up to two frames early. Allow no lead where an earlier hit of the same attack could trigger it.
- **Travel, then stay.** Follow the attacker while they still step forward, then leave the effect in the world. Plant a landing strike where they arrive and not after a fixed time. On another player's screen the network shows them late, so follow until they are there.
- **Interruptions.** Before the strike the light goes at once, while a dimmed scene and a changed lens ease back over about 0.15 seconds. After the strike it finishes where it is.
- **Who sees what.** Light, star and marks are for everyone. Scene dim, lens and anything else done to the whole picture belong to the attacking player and stay off with a reduced-motion setting. Give every target its own star, but show smoke, dark frame and camera kick once per swing.
- **Dim toward black.** A tinted dim can be brighter than a dark wall and lighten it. Measure two background points in the running game. Sink a glowing sky further than the floor under the fight, dim less in levels that are dark to begin with, and check that warnings stay readable in the darkest frame.
- **Exposure.** A level with another exposure turns white into cream. Let the effect's shader read the exposure and make up for most of the difference.
- **Close to the lens.** In a narrow room the camera comes so near that a slash fills the screen. Fade light out between about 2 m and 0.6 m from the camera.
- **Large targets.** Armor that reaches around the attacker hides the light. Draw the light a little toward the camera over the target, but keep it behind the attacker's own body.
- **Camera.** A tighter lens, a small lean and a shake along the swing add weight. Do not slide or turn the camera sideways during an attack. If the body hides the hit, change the light instead.
- **The target's own flash.** Check how a white hit flash reacts to the effect's light. A flash that is multiplied by nearby lights can flood the screen.

## Portability

Try the least expensive change that preserves the cue. Reduce screen coverage and stacked transparent layers before stripping the one readable contour. Test overlap, interruption, rapid replay and distance where authorized. Measure GPU cost and draw calls under representative camera coverage before making performance claims.

Large mesh sequences, dense volume sampling and multi-pass captures can be expensive. Measure before deciding what to bake. Keep color and opacity conventions, timing, axes, cell order, bounds and eye-level coverage in a transfer manifest. An engine with limited material support may need separate depth planes, facing variants or geometry for the front. Play the port with movement, occlusion and different quality settings. Confirm the existing fallback stays available.
