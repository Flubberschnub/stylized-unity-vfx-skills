# Review one take

Keep a short pair of clean, constant-rate sequences. Record the source paths, origin, scale, seed, camera transform, lens, output size, exposure, render pipeline, cues, sampling rate and any approximations. Preserve raw takes separately. Choose a controlled view to compare shapes and another gameplay view to judge occlusion. Do not infer runtime performance from a preview.

## Delegated reviews

Use this route only when the user delegates approval. Honor their choice of reviewer and scope. If they request a different critic at each gate, assign a fresh critic per gate. Have the Gate 3 critic review the proposal before production, then the previews. Send revisions back to that gate's reviewer. If the requested reviewer or evidence is unavailable, report the gap and keep the gate open.

Write a short brief alongside the local takes. Include the user's actual corrections, accepted exceptions, gameplay constraints, current gate, references, camera, timestamps and paths to the evidence. Carry it forward. Distinguish requirements for this attack from examples for other effects. Give the reviewer the original evidence and ask for an independent verdict.

> Judge the requested gate only. Check the actual images and, where applicable, the decoded motion at player size and full speed before stepping through frames. Can you identify the action and count the real hits? Does the air move away from its source? What is fixed across seeds and what visibly changes? Name the weakest point. Return PASS or REVISE with the exact view, frame or time, what you saw and a concrete fix for any blocker.

A critic also helps when approval stays with the user. Put the version the user saw last above the new one, quote what was turned down before, and ask for one change per effect with frame numbers. Say openly which later changes the critic has not seen.

Record who reviewed what. On REVISE, change the cause, recapture and get a new verdict before advancing. A delegated pass covers that gate only. Keep publication, merging and gameplay changes within the user's authorization.

## Sample the Unity effect

- Use project capture tools if they support the requested timing. For a preview, keep edits on temporary instances and use an isolated camera. Restore render targets, unsubscribe callbacks and dispose owned objects on success, interruption and exceptions.
- Render offscreen to a RenderTexture or use a supported background capture process. Verify the intended project and instance. Avoid selecting editor tabs, focusing the Game view, moving the user's camera or using desktop screenshots. Check that the simulation advances without focus. Inspect exported frames for a blank GPU layer before committing to a long take. Keep the user's working session intact.
- Sample events on the intended frame boundary. At 60 Hz, frame 36 is 0.600 s from a zero origin. Compare actual elapsed time across rates. A fixed editor step cannot prove the behavior of unscaled time through hitstop.
- Initialize a paused VFX Graph instance with the intended seed and initial event. On the preview [VisualEffect component](https://docs.unity3d.com/Packages/com.unity.visualeffectgraph@17.3/manual/ComponentAPI.html), set `resetSeedOnPlay = false` and a known `startSeed` before `Reinit()`. Account for the initial event to avoid a second Play burst. For each subsequent step use [`vfx.Simulate(dt, 1)`](https://docs.unity3d.com/6000.3/Documentation/ScriptReference/VFX.VisualEffect.Simulate.html) where supported. Give GPU work a chance to run between samples. Repeated camera renders in one synchronous editor loop can yield a blank graph even when meshes look correct. Verify charge-only frames before trusting a comparison.
- For Shuriken disable auto random seeds on each emitter and assign repeatable seeds. Reset once. For each subsequent step, [`particles.Simulate(dt, true, false, false)`](https://docs.unity3d.com/6000.3/Documentation/ScriptReference/ParticleSystem.Simulate.html) advances the hierarchy from the previous state using the supplied interval. Avoid stepping the children twice. For procedural meshes sample the same elapsed seconds explicitly. Inspect time zero, the final emitted frame, the first frame after interruption and the empty tail. Open actual frames and check for repeats, cropping, missing textures or compression artifacts.

Match baseline and candidate lens, framing, seed, trigger, clock and post stack. Capture at gameplay resolution. Unity measures viewport coordinates from the bottom left. Convert a visible `Camera.WorldToViewportPoint` result to top-left image coordinates with `(u * width, (1 - v) * height)`. Reject points behind the camera. Include the viewport offset for a partial target and measure again after cropping or resizing.

## Lay out every frame

Key frames and slow motion hide how an effect opens and leaves. Lay out every picture of the opening and the fade, the last version above the new one. Labels count from `--zero`, for example the frame on which the attack starts.

```sh
python scripts/measure.py frames before now --first 57 --last 70 --zero 53 --crop 180 150 920 560 --label "Seen last" --label "Now" -o every_frame.png
python scripts/measure.py light before now --first 57 --last 84 --zero 53 --region rect:180,150,920,560
```

Read the sheet row by row. The first picture should show a beginning and not the finished shape. Three pictures in a row that look alike are a stall. A part that returns after its place went dark is a relight. Compare how long the effect takes to open and how long it stays.

`light` counts the pictures in which bright pixels are left, above the quietest picture of the range. Keep camera, stage and region the same for all takes. Lamps, bloom and a returning background count as light too, so set the region tightly and raise `--level` until the pictures without the effect read near zero. The number of pictures at half the peak or more is the steadier one. If the effect is switched on by a clip, read its exact times there as well.

## Prove what did not change

When effects share a script, shader, material or texture, a fix for one can alter the others. Before the change, store a fingerprint of every drawing the script builds, such as a hash of its vertices, colors and UVs. Afterwards only the drawings you meant to change may differ. For a shader or material film an approved moment again from the same camera and compare the pictures. Tell the user what stayed identical as well as what changed.

## What only play shows

Takes from an editor stage pass effects that fail in the game. Try each of these before calling an attack effect done, and report the ones that did not run.

| Try | Look for |
| --- | --- |
| Real button presses at normal speed | A hit whose effect comes a frame late, an effect that feels slower or shorter than on film |
| The whole chain, then the button hammered | Leftovers of one attack that clutter the next, effects that pile up |
| Arm's length from the largest target | Light hidden by armor or by the attacker's own body |
| Camera turned by 30 and 60 degrees | Sheets that become pale panes, streaks that look like petals, lines that look like hoops |
| A narrow room | Light that fills the screen |
| The brightest and the darkest level | Cream instead of white, targets lost in a scene dim |
| Dodging out of every phase | Light, dim or lens left behind, a picture that jumps |
| A second player | Effects that stop short of the attacker, private camera effects on the wrong screen |
| A boss that attacks at the same time | Warnings covered or dimmed away |

## Compare three seeds and a repeat

For variable work, capture three different casts and replay the first after reuse. Record the real seed values and regenerate the fourth take from the trigger. Keep the clock origin, actor pose, camera, scale, scene and exposure identical. Choose a frame just after onset, one around the peak and one during breakup. Use the same frame numbers in all four folders.

```sh
python scripts/measure.py seeds cast17 cast29 cast43 repeat17 --frame 2 --frame 9 --frame 22 -o seeds.png
```

The PNG has a row per take and a column per frame. Supply four separate folders of numbered images. A, B, C and A replay refer to folder order. For a small contact add `--crop LEFT TOP WIDTH HEIGHT` in source pixels for one fixed close-up across the entire grid. Check the full frame first. The script checks the selected frame numbers and sizes. It cannot verify the seeds, trigger, camera or visual quality. Retain the settings and full-speed clips.

Read down each column. Mark a structural difference for B and C, then check that the first and fourth rows agree on placements, shapes, timing and clear time. Check exact sampled parameters as well. Investigate visible differences even when GPU noise or encoding makes exact pixel matches impractical. Read across each row for drift or frozen shapes. Occlude the bright layer once to see whether the dust is actually moving. A stronger bloom, shifted hue or rotated copy alone fails the variation check.

## Choose the registration

Use a locked camera and a constant-frame-rate clip for the comparison. Keep a separate moving shot for parallax. Mark the same point and one corresponding length on the concept and the render. For a vortex use the foot and height, leaving lean and width free. For a contact use the point of impact and a known distance on the floor. For a held cast use the hand and a character dimension. Use the radius of a sphere only if testing its rim or interior rather than its size. Keep distinct phases separate when the art changes cameras.

Measure from the upper left in the original pixel grids. The script applies one uniform scale equal to film length divided by art length. Then it aligns the anchor and keeps that transform for the whole shot. No rotation, anisotropic stretching or tracking. If perspective disagrees, move the camera and render again.

For a simple overlay, resize the flattened concept once by the measured scale. Place its anchor at the film anchor and blend the overlapping pixels 50/50 over each frame. Keep the rest of the image clean. Export a short clip or GIF at the original duration plus a clean replay. Check timing and color on native frames, since GIF delays and palettes are limited. For a still comparison use a PNG. Keep labels outside clean footage.

Use the optional HTML viewers below only when interactive comparison is wanted. Use `review.py` for a concept against decoded video with measurements. Use `compare.py` for a concept against native Unity frames or for matching two takes. Their crop coordinates and start options differ.

## Run the portable viewer

Use Python 3 with NumPy and OpenCV including video decoding and WebP. Run from the skill folder. Supply flattened concept art and a local constant-rate clip. The command below is an example with a 2720 × 1530 drawing and a 1920 × 1080 movie. Replace all measurements.

```sh
python scripts/review.py concept.png study.mp4 review.html --art-anchor 1727 748 473 --film-anchor 1219 528 334.47 --start 0 --count 48 --key 24 --crop 728 48 960 960 --width 448
```

Each anchor is X, Y and a corresponding length in that image’s pixels. The first frame and key are zero based. The key is relative to the start. Crop coordinates and dimensions are in film pixels. Omit the crop for a full-frame review. Use a new filename to keep each take. The viewer embeds compressed previews for offline use. Treat it as private because it contains artwork and footage. Limit the length and width to fit available memory. The viewer opens paused. Use the arrows to step, the slider to scrub, or the speed menu to review. Side-by-side, blend, wipe, motion and art views use identical registration. Use the native clip for final color and timing decisions. The preview cannot prove native render size or smooth realtime performance.

The adjacent JSON reports decoded size, frame rate, registration and overlap, per-frame brightness percentiles, vivid and bright coverage, exact repeats and percent of pixels changing by more than eight code values in any BGR channel. Color statistics use only the valid intersection. Motion compares the entire selected crop. These HSV thresholds describe a display image. They cannot measure physical opacity. Keep the same exposure and region and test against different ground values. Inspect the first and last frame and every low-change interval. Camera motion can hide a frozen effect and compression can hide a repeated frame. Verify uncompressed source frames and step through the release on a fixed camera.

Read the 10th, 50th and 90th percentiles of V. Vivid coverage uses S ≥ 90 and V ≥ 110. Bright coverage uses V ≥ 235. All three use the 0–255 scale. Compare these numbers before and after a correction under the same exposure and registration.

## Measure tones and follow one part

`measure.py` works on folders of numbered PNG, JPEG or WebP frames. It needs NumPy and Pillow, not OpenCV.

Sample two to four main tones from the concept. Measure the same region in both pictures. Use `rect:LEFT,TOP,WIDTH,HEIGHT` or `ring:X,Y,INNER,OUTER`, each in its own picture's pixels. A ring suits the rim of an orb. Keep both regions fully inside the images. If a region crosses an edge, restrict both measurements to corresponding visible areas before comparing shares.

```sh
python scripts/measure.py tones concept.png take/ --tone core=#EAFBFF --tone body=#1E6EEB --tone deep=#0B2C7A --concept-region ring:512,400,180,300 --film-region ring:960,520,110,184 --ignore "#39424C" --frame 24 --frame 36 --frame 48 -o tones.json
```

Name the floor and backdrop of **both** pictures with `--ignore`. Without it a gray floor can pass for a muted tone and swamp the result. `counted` shows how much of the region is left as effect. `other` collects effect pixels far from every tone. If either looks wrong, fix the region, the tones or the ignored colors before reading the shares. Do not raise `--reach` until it fits.

The shares describe two display images. Compare the concept with the matching phase, then check the frames around it. Check which tones the actor, warning or floor contributes. An approved translucent vapor can deliberately cover less of the frame than an opaque painting. Report that difference and judge whether the gesture and contrast survive in motion.

To see whether a part really changes, follow it. Mark its centre and size on a few frames. Add a mark wherever it speeds up or slows, since the strip moves in straight lines between marks:

```sh
python scripts/measure.py strip take/ puff.png --at 36 420 610 160 --at 43 310 630 220 --at 54 260 640 260
```

Every cell shows the part at the same apparent size. If the cells hold the same drawing, only fainter or more eroded, the part fails the redraw rule. Judge this by eye. Automatic similarity scores could not reliably separate a sliding still from a real flipbook in testing.

## Compare Unity frame sequences

Run Python 3.9+ from the skill directory. This path uses only the standard library. Choose a fresh HTML output in an existing folder. A run replaces the specified output on success. Keep the page local because it embeds **all source images, including pixels outside a crop**.

```sh
python scripts/compare.py current candidate --fps 60 -o compare.html --labels Current Candidate --start 20 --cue "20=Gather" --cue "36=Release"
```

Use PNG or JPEG files with consecutive numeric suffixes, such as `take_000.png`. Both directories must have the same frame count and dimensions. The first frame of each maps to offset zero regardless of filename. Confirm both begin at the same instant. Here `--start` selects the initially displayed frame. It leaves the sequence intact. For different rates compare matching times in separate viewers or sample both onto one common clock. A single image on one side stays fixed. Short takes keep memory and load time down.

```sh
python scripts/compare.py sheet.png candidate --crop 0,512,768,512 --scale 0.8 --offset 96 32 --fps 60 --start 36 -o overlay.html
```

Crop coordinates are left, top, width, height in the original still. Scale is rendered pixels per source pixel, uniformly on both axes. Offset places the cropped top left in the rendered frame, positive right and down. Use a shared landmark and known length. Divide the rendered length by the source length, then subtract the scaled crop-relative landmark from its rendered position. Without registration the still must match the sequence dimensions.

Start side by side, then use **Blend** at 50% or drag **Wipe**. Space toggles playback. Use arrows or the frame controls to step. Scrutinize an independent feature such as the arc opening or floor contact. The alignment feature itself cannot validate its own size. A concept may exaggerate perspective or move the anchor between panels. Note such deviations. Compare clean frames again at full speed. The viewer is for visual review and can skip frames during playback on slower systems.

## Review loop

1. Match the main trajectory, peak height, contact and foreground overlap. Check full scale and a close crop. Preserve the strongest empty spaces.
2. Compare the dark mass and highlight coverage at the key pose and adjacent frames. If detail disappears, reduce additive coverage before changing pigment. Check emission on both a bright and dark stage.
3. Fix one cause at a time. Retain the corrected and original cameras and compare equal elapsed time. If a small flash repeats in a grid, inspect the exact atlas region and sampler.
4. Confirm all expected frames are present, finite and correctly sized. Decode the delivery file all the way through and verify cut order. Record raw dimensions separately from encoded dimensions and texture resolution. Check for unintended still holds and deliberate slow motion.
5. Watch a final normal-speed run. A beautiful key frame can hide a sluggish subeffect. Show the changed take and explain what remains uncertain.
