---
name: vfx-art-direction
description: Develop visual direction and concept art for game effects. Use for VFX style exploration, ready-to-use image prompts, custom styles from scratch, interpreting references, key pose sheets, or translating a concept into a motion brief. Works independently of the game engine.
---

# VFX art direction

Determine whether the user wants art direction, prompts, generated images, a review or an engine handoff. Deliver at that level. Use the available image tool when visuals are requested. For a prompt-only request, supply paste-ready text. Keep ideas separate from approved decisions.

## Pin down the action

Find what a player needs to understand, from which camera, and by when. Establish origin, direction, reach, duration or loop, contact points, scale and any protected subject or warning. Use the existing move, footage or user brief. If a missing detail would produce incompatible designs, ask narrowly. Otherwise state a working assumption and proceed.

Choose an approach based on the request.

- **Preset.** Use a matching [style template](references/presets.md). Preserve the action and camera when comparing styles. Vary shape, material and treatment together. For a hybrid, pick a base and specify which property comes from the accent style.
- **From scratch.** Use [original direction](references/original-direction.md) without starting from a preset. Derive a visual rule from the action and explore genuinely different silhouettes. If the direction is already specific, develop it directly.
- **Reference-led.** Inspect the given references. Give each a role such as edge treatment, material, palette, action, pose or camera. Say what carries over and what must be newly designed. Preserve the motion of each substance, even when borrowing one surface treatment. For a revision, retain the chosen image as a visual anchor and change the requested feature.

## Create the study

Use a [short prompt or a production brief](references/brief.md) sized to the ambiguity. Resolve every template field. When using a reference, actually supply it through the authorized image tool. Never imply the generator saw a file it did not receive.

For an effect that will be built, make the [three-moment concept set](references/brief.md#concept-set-for-an-effect-that-will-be-built) and wait for the user to choose before moving on. When motion needs more than one pose, show the moments that prove the action, such as buildup, contact and breakup. Keep the scale cue, ground, anchor and camera stable across poses. Show another angle separately if the action disappears along the camera axis. Test the player's view even when the side view tells the story better.

Inspect the result. Can a thumbnail distinguish the pre-cue from the event? Are the focal shapes still separated in grayscale? Does light point to the intended event? Can the tail be mistaken for a second trigger? Check framing and anchor drift before treating a sheet as measured geometry. Keep useful takes. For a miss, change one cause and preserve the rest.

## Pass the decision forward

Give the user the image or prompt, the reason for the main choice and any unresolved tradeoff. For implementation, include silhouette at each beat, clock, scale, color roles, layering in depth, contact, a list of every moving part and what must stay clear. Distinguish intentional marks from generator artifacts. Save the resolved prompt alongside the visual when producing project files.

For Unity implementation, pass this brief to `$stylized-unity-vfx` if available. To review a render, align one matching view once, blend a fixed key pose over the moving take and check the clean take again. Compare layers and timing separately. Match framing before attributing a difference to style.
