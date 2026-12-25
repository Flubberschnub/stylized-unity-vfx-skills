# Making the parts

Concept art shows one instant. This stage decides what each part does between instants, and makes the drawings and shapes that show it.

## Fill in the parts table

For a revision, inventory the active version at Gate 1. At Gate 3 make a separate proposal. What moves here, what draws each part, what do we already own, and what must be new? Inspect source cells before promising a drawing count. If the sheet is unavailable, mark the source unverified and the count as a target. Verify or revise it before approving the previews. Review the proposal before producing new sheets or sequences.

| Column | Write |
| --- | --- |
| Part | One visible thing, such as “low dust bank” or “inner cuts” |
| Moves how | Its own path and change of shape, separate from its parent |
| On screen | Start and end in frames at 60 fps |
| Fixed / variable | Source event, anchor and constraints, then the ranges and shape choices sampled per cast |
| Source | Owned sheet and path, new sheet, 3D sequence, mesh or particle |
| Drawings per instance | How many distinct cells or shapes **one** instance plays while visible |
| Why | What the player would miss without it |

Example for a heavy ground slam:

| Part | Moves how | On screen | Fixed / variable | Source | Drawings per instance | Why |
| --- | --- | --- | --- | --- | --- | --- |
| Hit flash | Opens and cuts off | 0–2 | Both fist contacts / ray angles | Owned hit sheet, cells 1–3 | 3 | Pin the hit |
| Hot cuts | Peel away beside the fists | 1–9 | Contact points / length and fork | Owned splash sheet | 5 | Show contact past occlusion |
| Pressure rim | Runs outward, tears at the back | 0–12 | Blast radius / gaps | Animated pressure particles | 6 | Show displaced air |
| Dust bank | Rolls out low, holes open, lumps separate | 2–38 | All sectors / width, lift, tilt | Owned dust flipbook in depth | 12 | Join the front |
| High plumes | Lift and split above the bank | 3–32 | Outward / 2–5 sites and shape choices | Fan and fork sheets | 10 | Vary the skyline |
| Stray wisps | Leave the bank at different times | 14–44 | Clear by 44 / exit angle and delay | Owned dust sheet | 8 | Carry motion through release |
| Stones | Thrown up, fall back | 1–40 | Floor / spin and size | Debris mesh | Exempt, solid | Give scale |
| Floor cracks | Appear at the hit, cool | 0–60 | Floor / branches | Decal | Exempt, mark | Leave a trace |

This example assumes ground contact at frame 0. Omit unmotivated layers. For a light character strike, use the [single-hit study](force-and-variation.md#draw-one-sharp-hit). For a dust bank that must hold in profile, compare a 12-step 3D roll with the layered version.

Count what one instance plays, not what the sheet contains. A sheet of eight different stamps where each puff shows one stamp is **1**. At 60 fps a dominant shape wants a new drawing every two to four frames, so a puff that lives 30 frames wants about 8 to 15. If the count is too low, change the source. Do not hide it with more particles, distortion or a quicker fade.

## Use what the project owns

Search for existing sheets before drawing. Check the actual cells:

```sh
python scripts/flipbook.py check path/to/sheet.tga --columns 4 --rows 4
```

It estimates distinct drawings and reports repeated steps, whether the last cell is empty and whether art touches the cell border. A sliding stamp can pass a pixel comparison. Follow the drawing by eye. Add `--loop` for a looping sheet and `--count` when the last row is short. Bought packs often store coverage and shading in separate files, for example `_Alpha` and `_Mask`. Check the coverage file and use both. Restyle an owned sheet with the effect's own tones so packs do not clash. Keep licensed files out of shared output.

Preview actual cells in sequence at the intended duration and size. Note the pivot, expansion center, direction of painted motion, opaque area and empty end cells. Favor a radial burst for a hit, an opening rim for pressure and a roll that splits for dragged dust. A pack labeled “shockwave” may be a static mask or a single sweeping arc. Isolate the particle in Unity and verify which drawings survive at gameplay speed. For a short one-shot preserve the order of attack, breakup and clear when choosing variants.

## Draw a new sheet

`flipbook.py` needs Python 3.9+, NumPy and Pillow. Each kind solves one problem.

| Kind | Job | Default |
| --- | --- | --- |
| `hold` | Surface of a sustained beam, stream or orb. Loops in time and tiles in both directions | 96 cells |
| `contact` | Blades that open from a root, fold and tear. For the launch, the far end and impacts | 80 cells |
| `pressure` | One full dust ring, rapid expansion, uneven openings, trailing strands and an empty end cell | 12 cells, 4 × 3 |
| `release` | One-shot breakup with holes, hot edges and detached pieces. Ends on an empty cell | 48 cells |

```sh
python scripts/flipbook.py hold T_Beam.png --gutter 0 --seed 3
python scripts/flipbook.py contact T_Contact.png --count 24 --columns 6
python scripts/flipbook.py pressure T_DustWave.png --seed 17
python scripts/flipbook.py check T_DustWave.png --columns 4 --rows 3
python scripts/flipbook.py release T_Release.png --cell 256 128 --tint "#1E6EEB,#EAFBFF,#8FDCFF"
```

Each run writes the sheet, a preview strip (packed masks above, tinted below) and a JSON record with the seed. Red is mass, green is light, blue is detached pieces. Cells run left to right from the top row. The tint affects only the preview.

For `pressure`, start with **one** particle at the strike. Use a square quad at its final footprint. The expanding radius is already drawn into the cells. Hold the particle's size and orientation steady while checking the animation. Step through all 12 cells once over the desired lifetime and clear after the empty cell. Try a local dust tint, no emission and alpha `opacity * max(R, 0.5 * B)` with opacity near 0.1. Use G for a slight lift in tint. Recheck at gameplay size against the strongest cut. The packed RGB preview is deliberately high contrast. Never feed it straight to additive color.

An atlas seed shapes the drawings offline. A cast seed chooses among compatible sheets and places the particles at runtime. Generate a few variants only when the effect needs them. Reuse one drawing sequence across staggered launch puffs when the overlap reads cleanly.

Frame count follows screen time. A 0.4 second effect at 60 fps shows 24 frames, so an 80-cell sheet would be wasted. Judge the preview against the concept. The output is a first drawing with generic shapes. Change the silhouettes, weights and gaps in the script, repaint cells by hand, or draw the sheet another way if the concept calls for it.

In Unity import with sRGB off, Clamp for one-shots and Repeat only for a tiling mesh surface. Then follow the [flipbook contract](authoring.md#flipbook-contract). A `hold` sheet has no gutter, so sample whole cells without mip blending across them, or split it into a texture array.

## Erode the edge

Use two masks. The first gives the shape. Slide a second, patchy mask across it and let it open holes along the edge. Keep a thin contrasting lip where the two meet. Move the second mask at a different speed from the shape, or the holes will look printed on.

## Carry a veil apart

A drawn sheet of smoke that only fades looks like a picture being turned down. Draw it once, then make each later drawing by tracing every pixel back through a flow: outward, up, dragged along by the swing, and round eddies. Build the eddies from waves that come from all sides, because noise on a grid gives square curls. Open the holes in the smoke's own coordinates, so the flow stretches them with it. Let the low end go first, or it stays behind as a gray column. Burst to about four fifths of the final size while the hit flash still shows, and keep the smoke darker until the flash is gone.

## Sculpt smoke and dust in 3D

Use this route when depth layers still collapse on a turn, when internal occlusion matters, or to bake a new flipbook. A study in Blender can supply the placement and motion of particles without shipping the meshes. `smoke_sequence.py` makes a run of different 3D shapes in Blender. Lumps grow, tunnels cut through them and pieces separate.

```sh
blender --background --factory-startup --python-exit-code 1 --python scripts/smoke_sequence.py -- OUTPUT_FOLDER --form plume --steps 12 --triangles 1800
```

`--form plume` is a rising cloud. `--form roll` is a low bank that travels along +X. `--open-at` sets when holes start, `--spread` and `--rise` set the proportions. The folder receives an editable `.blend`, an `.fbx` with one mesh per step, a preview (side above, top below) and a JSON record with triangles, pieces and through-holes per step. Use a new folder for each take. The preview material is for review only.

Read the preview before exporting further. The outline should change at every step from both views. The JSON should show holes before pieces, and more pieces near the end. Edit the `.blend` by hand where a shape is weak.

### Play the sequence in Unity

Neither stock particle renderer plays a long mesh sequence by age. A Particle System chooses a mesh when the particle spawns. A VFX Graph mesh output holds at most four meshes. Choose by count and distance:

| Case | Playback |
| --- | --- |
| A few large clouds | One small reusable component that holds the mesh list and picks the step from elapsed time. Move and scale the object separately. Reuse it for every effect |
| Many small puffs | Start with animated particles. If a close view needs volume, try one lumpy mesh per particle. Push the surface and clip it with moving 3D noise driven by particle age, so each puff opens differently |
| Far away or low settings | Bake the sequence to a flipbook from the gameplay camera's angle |

- Drive the step from the same clock as the effect. Decide how pause, hitstop and time scale affect it. Hide the renderer before the first step and after the last, and clear it on cancel and on reuse.
- Offset start time, yaw and scale between copies. Two clouds that open in step look stamped.
- Show inside faces and shade them with the darkest tone, so holes read as depth. Use two or three flat light bands and keep the smoke matte.
- Keep imported normals and turn off animation and material import. Set bounds that cover every step.
- Count triangles for overlapping casts. Measure on the target device before raising the budget.

## Time the layers

Effects feel light when everything ends together. In the [source demonstration](https://www.youtube.com/watch?v=8SPHFJUQk1s&t=258s) light streaks last up to 0.12 s, wind 0.14 s and dust 0.52 s. Keep that order and scale it to the attack. A slash of light has [its own timeline](slashes.md#the-timeline), with streaks that outlast its body. Dust starts where the force passes, not everywhere at once. Stones go up, dust goes out.

For the largest hits only, try one darkened frame followed by two bright ones at 60 fps. It marks the exact moment of contact. Leave it off normal attacks and effects that can overlap. Give it a setting for players sensitive to flashes and warn reviewers before showing it.
