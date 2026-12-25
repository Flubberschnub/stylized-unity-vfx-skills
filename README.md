# Stylized Unity VFX skills

Two skills for Codex and Claude Code that cover designing game effects, building them in Unity and comparing the result with the concept. Use either on its own or pass a motion brief from one to the other.

| Skill | Start here when you want to… |
| --- | --- |
| [`vfx-art-direction`](skills/vfx-art-direction/SKILL.md) | Explore a visual identity, turn references into prompts, design a style from scratch or plan a sequence of key poses. Works independently of Unity. |
| [`stylized-unity-vfx`](skills/stylized-unity-vfx/SKILL.md) | Build or refine an effect in seven stages. Includes a style guide for slashes of light, procedural variation, particle and flipbook recipes, 3D smoke and checks for color, timing and interruption. |

## Install

[Download the ZIP](https://github.com/Flubberschnub/stylized-unity-vfx-skills/archive/refs/heads/main.zip) or clone this repository. Each tool has its own version with the same prompts, stages and scripts. Copy either or both skill folders for the tool you use and keep the contents of each folder together.

| | Codex | Claude Code |
| --- | --- | --- |
| Copy from | [`skills/`](skills) | [`claude-code/skills/`](claude-code/skills) |
| Into your Unity project | `.agents/skills/` | `.claude/skills/` |
| Or for all your projects | `~/.agents/skills/` | `~/.claude/skills/` |
| Call a skill with | `$stylized-unity-vfx` | `/stylized-unity-vfx` |

### Codex

From the root of this repository, replace the path with your own project:

```sh
mkdir -p /path/to/UnityProject/.agents/skills
cp -R skills/* /path/to/UnityProject/.agents/skills/
```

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

Open the project in Codex and type `$` to pick a skill by name.

### Claude Code

From the root of this repository, replace the path with your own project:

```sh
mkdir -p /path/to/UnityProject/.claude/skills
cp -R claude-code/skills/* /path/to/UnityProject/.claude/skills/
```

```text
.claude/skills/
├── stylized-unity-vfx/
│   ├── SKILL.md
│   ├── references/
│   └── scripts/
└── vfx-art-direction/
    ├── SKILL.md
    └── references/
```

Start Claude Code in the project and type `/` to pick a skill by name. If the skills are missing from a session that was already open, run `/reload-skills` or start a new one.

### Update and requirements

To update an existing install, copy the new files over the old ones instead of deleting the folder first. Project notes you added, such as `references/project-*.md`, stay in place and the skill reads them. That is also where approved numbers belong, for example a [card for each slash](skills/stylized-unity-vfx/references/slashes.md#fill-in-a-slash-card). If you use both tools in one project, keep a copy of those notes in each install.

Image generation requires an available image tool. Claude Code has none built in, so connect one, use your own API or supply the concept art. Without one you still get the prompts. Authoring and testing in Unity depend on the editor access and packages available in your project.

## Try a concept

The examples use the Codex `$` prefix. In Claude Code, start the message with the skill instead, such as `/vfx-art-direction design a heavy ground impact`.

> Use $vfx-art-direction to design a heavy ground impact. Use cel cutouts for the broken pressure rim and painted vapor for the displaced dust. Keep the warning circle visible and the effect dimmer than the player’s attack. Give me a four-pose sheet and a prompt for each pose.

Choose from [eight presets](skills/vfx-art-direction/references/presets.md) or [develop an original style](skills/vfx-art-direction/references/original-direction.md). The [brief templates](skills/vfx-art-direction/references/brief.md) cover camera, scale, motion, timing and handoff.

## Bring it into Unity

> Use $stylized-unity-vfx to prototype the chosen impact on a prefab variant. Keep the existing hit timing. Compare the original and the variant from the gameplay camera, including a cancelled windup and a rapid replay.

The [authoring guide](skills/stylized-unity-vfx/references/authoring.md) includes six effect families, a Shader Graph flipbook sampler and a numbered 2 × 2 test sheet example. Compare the pilot against the concept before adding detail.

The [force and variation guide](skills/stylized-unity-vfx/references/force-and-variation.md) shows how to give each cast a different silhouette while keeping the hit readable. Try a radial dust front, two changing curls, a backward launch reaction or a sharp character hit with one faint dust wave.

## Keep slashes in one style

> Use $stylized-unity-vfx to build a quick rising cut for my swordfighter in the house style. Start from the slash card of the horizontal cut. Keep the hit frame.

The [slash guide](skills/stylized-unity-vfx/references/slashes.md) covers cuts, spins, thrusts and palm strikes drawn as light. It has a timeline that opens in three to four frames and then takes its time to leave, the layers that read as energy instead of a flat pane, the formulas for the shape, three steps of weight and a table that turns comments such as “too slow” or “it disappears too fast” into the one thing to change. Its numbers come from ten slashes that went through many rounds of play and correction. Fill in the card at the end for each slash you approve, and the next one starts from there.

## Work in stages

The Unity skill stops after each stage, shows its evidence and waits for you.

1. **Concept.** Charge, peak and impact images.
2. **Block-out.** Plain shapes from the side and the player's camera.
3. **Parts and sheets.** Approve the parts table first, then review motion previews. For variable casts, compare three seeds and a repeat.
4. **Build and ground.** Full-speed take with the world's reaction where the force passes.
5. **Overlay.** Concept at 50% over the take, with tone shares.
6. **Breakup.** Holes, separating pieces and a release sequence.
7. **In game.** The real arena and trigger.

You can explicitly [delegate reviews](skills/stylized-unity-vfx/references/review.md#delegated-reviews) to critics. Say “run straight through without reviews” to skip the waiting. The skill still makes every item and marks it as unreviewed.

## Make sheets and smoke

The [production guide](skills/stylized-unity-vfx/references/production.md) covers four flipbook generators (Python 3.9+, NumPy, Pillow) and a 3D smoke generator (Blender, tested with 5.2). The `pressure` example makes a single expanding dust wave with eleven moving drawings and a clear last cell. The guide includes the particle setup and opacity controls.

```sh
python skills/stylized-unity-vfx/scripts/flipbook.py pressure T_DustWave.png --seed 17
python skills/stylized-unity-vfx/scripts/flipbook.py release T_Release.png
python skills/stylized-unity-vfx/scripts/flipbook.py check T_Release.png --columns 8 --rows 6
blender --background --factory-startup --python-exit-code 1 --python skills/stylized-unity-vfx/scripts/smoke_sequence.py -- SmokeTake01 --form plume
```

The results are starting shapes to adjust to your concept.

## Compare captures offline

Start with clean images, GIFs or clips. To [compare cast variation](skills/stylized-unity-vfx/references/review.md#compare-three-seeds-and-a-repeat), capture three seeds and replay the first into a fourth folder. With NumPy and Pillow installed, make one PNG of matching moments from numbered frames.

```sh
python skills/stylized-unity-vfx/scripts/measure.py seeds cast17 cast29 cast43 repeat17 --frame 2 --frame 9 --frame 22 -o seeds.png
```

To see how an effect opens and leaves, lay out every picture of two versions and count how long the light stays.

```sh
python skills/stylized-unity-vfx/scripts/measure.py frames before now --first 57 --last 70 -o every_frame.png
python skills/stylized-unity-vfx/scripts/measure.py light before now --first 57 --last 84
```

For an optional interactive comparison, `compare.py` uses Python 3.9+ and the standard library. From the repository root, supply two folders of matching PNG or JPEG frames with consecutive numeric suffixes. This example assumes a 60 fps capture with at least 37 frames.

```sh
python skills/stylized-unity-vfx/scripts/compare.py current candidate --fps 60 --cue "36=Impact" -o compare.html
```

Open `compare.html` in a browser to step through the takes, blend them or drag a wipe between them. The [comparison guide](skills/stylized-unity-vfx/references/review.md) also covers aligning a still concept with a moving capture. The HTML embeds every source image, including pixels outside a crop. Check the contents before sharing.

For a flattened concept and a constant-rate movie, [`review.py`](skills/stylized-unity-vfx/scripts/review.py) needs NumPy and OpenCV with video decoding and WebP support. Follow the [registration example](skills/stylized-unity-vfx/references/review.md#run-the-portable-viewer) to compare a full view and a close crop. The HTML opens on the key pose. The accompanying JSON records brightness, color coverage, motion and repeated frames. Keep both files local unless cleared for sharing.

## Change the skills

Edit the files in `skills/`, then rebuild the Claude Code version. It swaps the `$` prefix for `/` and leaves out the Codex `agents/` folder. The tests fail if the two versions drift apart.

```sh
python tools/sync_claude_code.py
python -B -m unittest discover -s tests
```

## Credits

The Unity skill adapts the instructions, construction notes and review workflow from [Yoru’s Stylized Niagara VFX skill](https://github.com/yorusd1/yoruskills/tree/8b0e73078f179ecf3912a40a2fedb6ba63c2c4af/skills/stylized-niagara-vfx). It retains the original art and motion direction and uses Unity rendering, capture and playback tools. [YorusDevs’ demonstration](https://www.youtube.com/watch?v=8SPHFJUQk1s) contains rapid flashes.
