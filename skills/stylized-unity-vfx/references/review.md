# Capture and compare

Keep a short pair of clean, constant-rate sequences. Record the source paths, origin, scale, seed, camera transform, lens, output size, exposure, render pipeline, cues, sampling rate and any approximations. Preserve raw takes separately. Choose a controlled view to compare shapes and another gameplay view to judge occlusion. Do not infer runtime performance from a preview.

## Sampling

- Use project capture tools if they support the requested timing. For a preview, keep edits on temporary instances and use an isolated camera. Restore render targets, unsubscribe callbacks and dispose owned objects on success, interruption and exceptions.
- Sample events on the intended frame boundary. At 60 Hz, frame 36 is 0.600 s from a zero origin. Compare actual elapsed time across rates. A fixed editor step cannot prove the behavior of unscaled time through hitstop.
- Initialize a paused VFX Graph instance with the intended seed and initial event. Advance using the installed version's supported simulation API. Give GPU work a chance to run between samples. Repeated camera renders in one synchronous editor loop can yield a blank graph even when meshes look correct. Verify charge-only frames before trusting a comparison.
- For particles use fixed steps with controlled seeds, or sample analytical positions explicitly. Inspect time zero, the final emitted frame, the first frame after interruption and the empty tail. Open actual frames and check for repeats, cropping, missing textures or compression artifacts.

## Offline viewer

Run Python 3.9+ from the skill directory. No third-party dependencies. Choose a fresh HTML output in an existing folder. A run replaces the specified output on success. Keep the page local because it embeds **all source images, including pixels outside a crop**.

```sh
python scripts/compare.py current candidate --fps 60 -o compare.html --labels Current Candidate --start 20 --cue "20=Gather" --cue "36=Release"
```

Use PNG or JPEG files with consecutive numeric suffixes, such as `take_000.png`. Both directories must have the same frame count and dimensions. The first frame of each maps to offset zero regardless of filename. Confirm both begin at the same instant. A single image on one side stays fixed. Short takes keep memory and load time down.

```sh
python scripts/compare.py sheet.png candidate --crop 0,512,768,512 --scale 0.8 --offset 96 32 --fps 60 --start 36 -o overlay.html
```

Crop coordinates are left, top, width, height in the original still. Scale is rendered pixels per source pixel, uniformly on both axes. Offset places the cropped top left in the rendered frame, positive right and down. Use a shared landmark and known length. Divide the rendered length by the source length, then subtract the scaled crop-relative landmark from its rendered position. Without registration the still must match the sequence dimensions.

Start side by side, then use **Blend** at 50% or drag **Wipe**. Space toggles playback. Use arrows or the frame controls to step. Scrutinize an independent feature such as the arc opening or floor contact. The alignment feature itself cannot validate its own size. A concept may exaggerate perspective or move the anchor between panels. Note such deviations. Compare clean frames again at full speed. The viewer is for visual review and can skip frames during playback on slower systems.
