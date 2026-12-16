# Making the parts

Concept art shows one instant. This stage decides what each part does between instants, and makes the drawings and shapes that show it.

## Fill in the parts table

Ask of the concept: what moves here, what would draw each part, what do we already own, and what must be new? Show the table before making anything.

| Column | Write |
| --- | --- |
| Part | One visible thing, such as “low dust bank” or “inner cuts” |
| Moves how | Its own path and change of shape, separate from its parent |
| On screen | Start and end in frames at 60 fps |
| Source | Owned sheet and path, new sheet, 3D sequence, mesh or particle |
| Drawings per instance | How many distinct cells or shapes **one** instance plays while visible |
| Why | What the player would miss without it |

Example for a heavy ground slam:

| Part | Moves how | On screen | Source | Drawings per instance |
| --- | --- | --- | --- | --- |
| Hit flash | Opens and cuts off | 0–3 | Owned hit sheet, cells 1–3 | 3 |
| Pressure rim | Runs outward, tears at the back | 0–12 | New contact sheet on a ring mesh | 6 |
| Dust bank | Rolls out low, holes open, lumps separate | 2–38 | 3D roll sequence | 12 |
| Stray wisps | Leave the bank at different times | 14–44 | Owned dust sheet | 8 |
| Stones | Thrown up, fall back | 1–40 | Debris mesh | Exempt, solid |
| Floor cracks | Appear at the hit, cool | 0–60 | Decal | Exempt, mark |

Count what one instance plays, not what the sheet contains. A sheet of eight different stamps where each puff shows one stamp is **1**. At 60 fps a dominant shape wants a new drawing every two to four frames, so a puff that lives 30 frames wants about 8 to 15. If the count is too low, change the source. Do not hide it with more particles, distortion or a quicker fade.

## Use what the project owns

Search for existing sheets before drawing. Check the actual cells:

```sh
python scripts/flipbook.py check path/to/sheet.tga --columns 4 --rows 4
```

It reports distinct drawings, repeated steps, whether the last cell is empty and whether art touches the cell border. Add `--loop` for a looping sheet and `--count` when the last row is short. Bought packs often store coverage and shading in separate files, for example `_Alpha` and `_Mask`. Check the coverage file and use both. Restyle an owned sheet with the effect's own tones so packs do not clash. Keep licensed files out of shared output.

## Draw a new sheet

`flipbook.py` needs Python 3.9+, NumPy and Pillow. Each kind solves one problem.

| Kind | Job | Default |
| --- | --- | --- |
| `hold` | Surface of a sustained beam, stream or orb. Loops in time and tiles in both directions | 96 cells |
| `contact` | Blades that open from a root, fold and tear. For the launch, the far end and impacts | 80 cells |
| `release` | One-shot breakup with holes, hot edges and detached pieces. Ends on an empty cell | 48 cells |

```sh
python scripts/flipbook.py hold T_Beam.png --gutter 0 --seed 3
python scripts/flipbook.py contact T_Contact.png --count 24 --columns 6
python scripts/flipbook.py release T_Release.png --cell 256 128 --tint "#1E6EEB,#EAFBFF,#8FDCFF"
```

Each run writes the sheet, a preview strip (packed masks above, tinted below) and a JSON record with the seed. Red is mass, green is light, blue is detached pieces. Cells run left to right from the top row. The tint affects only the preview.

Frame count follows screen time. A 0.4 second effect at 60 fps shows 24 frames, so an 80-cell sheet would be wasted. Judge the preview against the concept. The output is a first drawing with generic shapes. Change the silhouettes, weights and gaps in the script, repaint cells by hand, or draw the sheet another way if the concept calls for it.

In Unity import with sRGB off, Clamp for one-shots and Repeat only for a tiling mesh surface. Then follow the [flipbook contract](authoring.md#flipbook-contract). A `hold` sheet has no gutter, so sample whole cells without mip blending across them, or split it into a texture array.

## Erode the edge

Use two masks. The first gives the shape. Slide a second, patchy mask across it and let it open holes along the edge. Keep a thin contrasting lip where the two meet. Move the second mask at a different speed from the shape, or the holes will look printed on.

## Sculpt smoke and dust in 3D

Smoke on a flat card collapses when the camera turns and reads as one piece when it only rises. `smoke_sequence.py` makes a run of different 3D shapes in Blender. Lumps grow, tunnels cut through them and pieces separate.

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
| Many small puffs | One lumpy mesh per particle. The shader pushes its surface and clips it with moving 3D noise driven by particle age, so each puff opens differently |
| Far away or low settings | Bake the sequence to a flipbook from the gameplay camera's angle |

- Drive the step from the same clock as the effect. Decide how pause, hitstop and time scale affect it. Hide the renderer before the first step and after the last, and clear it on cancel and on reuse.
- Offset start time, yaw and scale between copies. Two clouds that open in step look stamped.
- Show inside faces and shade them with the darkest tone, so holes read as depth. Use two or three flat light bands and keep the smoke matte.
- Keep imported normals and turn off animation and material import. Set bounds that cover every step.
- Count triangles for overlapping casts. Measure on the target device before raising the budget.

## Time the layers

Effects feel light when everything ends together. In the [source demonstration](https://www.youtube.com/watch?v=8SPHFJUQk1s&t=258s) light streaks last up to 0.12 s, wind 0.14 s and dust 0.52 s. Keep that order and scale it to the attack. Dust starts where the force passes, not everywhere at once. Stones go up, dust goes out.

For the largest hits only, try one darkened frame followed by two bright ones at 60 fps. It marks the exact moment of contact. Leave it off normal attacks and effects that can overlap. Give it a setting for players sensitive to flashes and warn reviewers before showing it.
