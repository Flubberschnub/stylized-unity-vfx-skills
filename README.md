# Stylized Unity VFX skills

Two Codex skills for designing game effects, building them in Unity and comparing the result with the concept. Use either on its own or pass a motion brief from one to the other.

| Skill | Start here when you want to… |
| --- | --- |
| [`$vfx-art-direction`](skills/vfx-art-direction/SKILL.md) | Explore a visual identity, turn references into prompts, design a style from scratch or plan a sequence of key poses. Works independently of Unity. |
| [`$stylized-unity-vfx`](skills/stylized-unity-vfx/SKILL.md) | Build or refine an effect in seven stages with your approval at each one. Includes generators for flipbook sheets and 3D smoke, plus checks for color, timing and interruption. |

## Install

[Download the ZIP](https://github.com/Flubberschnub/stylized-unity-vfx-skills/archive/refs/heads/main.zip) or clone this repository. Copy either or both directories from `skills/` into your project's `.agents/skills/` directory. Keep the contents of each folder together.

```text
.agents/skills/
├── stylized-unity-vfx/
│   ├── SKILL.md
│   ├── agents/
│   ├── references/
│   └── scripts/
└── vfx-art-direction/
    ├── SKILL.md
    ├── agents/
    └── references/
```

To update an existing install, copy the new files over the old ones instead of deleting the folder first. Project notes you added, such as `references/project-*.md`, stay in place and the skill reads them.

Open the project in Codex and invoke a skill by name. Image generation requires an available image tool. Authoring and testing in Unity depend on the editor access and packages available in your project.

## Try a concept

> Use $vfx-art-direction to design a heavy ground impact. Use cel cutouts for the broken pressure rim and painted vapor for the displaced dust. Keep the warning circle visible and the effect dimmer than the player’s attack. Give me a four-pose sheet and a prompt for each pose.

Choose from [seven presets](skills/vfx-art-direction/references/presets.md) or [develop an original style](skills/vfx-art-direction/references/original-direction.md). The [brief templates](skills/vfx-art-direction/references/brief.md) cover camera, scale, motion, timing and handoff.

## Bring it into Unity

> Use $stylized-unity-vfx to prototype the chosen impact on a prefab variant. Keep the existing hit timing. Compare the original and the variant from the gameplay camera, including a cancelled windup and a rapid replay.

The [authoring guide](skills/stylized-unity-vfx/references/authoring.md) includes six effect families, a Shader Graph flipbook sampler and a numbered 2 × 2 test sheet example. Compare the pilot against the concept before adding detail.

## Work in stages

The Unity skill stops after each stage, shows its evidence and waits for you.

1. **Concept.** Charge, peak and impact images.
2. **Block-out.** Plain shapes from the side and the player's camera.
3. **Parts and sheets.** What moves, what draws it and how many drawings each part plays.
4. **Build and ground.** Full-speed take with dust and floor light.
5. **Overlay.** Concept at 50% over the take, with tone shares.
6. **Breakup.** Holes, separating pieces and a release sequence.
7. **In game.** The real arena and trigger.

Say “run straight through” to skip the waiting. The skill still makes every item and marks it as not reviewed.

## Make sheets and smoke

The [production guide](skills/stylized-unity-vfx/references/production.md) covers three flipbook generators (Python 3.9+, NumPy, Pillow) and a 3D smoke generator (Blender, tested with 5.2).

```sh
python skills/stylized-unity-vfx/scripts/flipbook.py release T_Release.png
python skills/stylized-unity-vfx/scripts/flipbook.py check T_Release.png --columns 8 --rows 6
blender --background --factory-startup --python-exit-code 1 --python skills/stylized-unity-vfx/scripts/smoke_sequence.py -- SmokeTake01 --form plume
```

The results are starting shapes to adjust to your concept.

## Compare captures offline

For frame sequences, `compare.py` uses Python 3.9+ and the standard library. From the repository root, supply two folders of matching PNG or JPEG frames with consecutive numeric suffixes. This example assumes a 60 fps capture with at least 37 frames.

```sh
python skills/stylized-unity-vfx/scripts/compare.py current candidate --fps 60 --cue "36=Impact" -o compare.html
```

Open `compare.html` in a browser to step through the takes, blend them or drag a wipe between them. The [comparison guide](skills/stylized-unity-vfx/references/review.md) also covers aligning a still concept with a moving capture. The HTML embeds every source image, including pixels outside a crop. Check the contents before sharing.

For a flattened concept and a constant-rate movie, [`review.py`](skills/stylized-unity-vfx/scripts/review.py) needs NumPy and OpenCV with video decoding and WebP support. Follow the [registration example](skills/stylized-unity-vfx/references/review.md#run-the-portable-viewer) to compare a full view and a close crop. The HTML opens on the key pose. The accompanying JSON records brightness, color coverage, motion and repeated frames. Keep both files local unless cleared for sharing.

## Credits

The Unity skill adapts the instructions, construction notes and review workflow from [Yoru’s Stylized Niagara VFX skill](https://github.com/yorusd1/yoruskills/tree/8b0e73078f179ecf3912a40a2fedb6ba63c2c4af/skills/stylized-niagara-vfx). It retains the original art and motion direction and uses Unity rendering, capture and playback tools. [YorusDevs’ demonstration](https://www.youtube.com/watch?v=8SPHFJUQk1s) contains rapid flashes.
