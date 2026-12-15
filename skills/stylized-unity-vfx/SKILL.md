---
name: stylized-unity-vfx
description: Design, build, refine and compare stylized real-time Unity effects using VFX Graph, Particle Systems (Shuriken), trails, meshes and shaders. Use for ability cues, transformations, auras, impacts, weather, motion studies and visual readability reviews, including concept-to-engine work.
---

# Stylized Unity VFX

Start from the action the viewer should recognize. Match the requested deliverable, from a critique or isolated study to a playable integration.

## Find the actual effect

- Trace one trigger to its visible result. Check prefab variants and overrides, scripts, scene bindings, animation events, Timeline and material properties. An asset named after an ability may be unused. Note missing references and preserve pending edits.
- Identify Unity version, active render pipeline and renderer, target hardware, camera distance, exposure and applicable quality settings. Use existing tools and packages. Match the project's editor and verification rules.
- Map the visible beats to the driving clock. Distinguish anticipation, event, follow-through and clear time. Convert frame numbers using the source rate. Identify the socket or world anchor, axes, scale and what follows the actor after emission. Keep gameplay timing and authority intact unless changing them is part of the request.

## Plan and build

If a concept sheet or a new visual language is part of the request, use `$vfx-art-direction` when available. Its output can be a resolved prompt and motion brief or rendered concept art. Keep a supplied direction intact.

Use supplied art, footage or the current effect to define the silhouette, motion and palette. If the direction is open, pick a reversible interpretation and state it. Describe what moves toward or away from which landmark, which value or hue attracts attention at the cue, and what must remain visible. A concept frame alone cannot specify motion on both sides of a cue.

Block a recognizable moving form first. Check it at gameplay size, from the reverse angle, and against the environment. Place the strongest contrast at the gameplay event. Use cutouts and depth to protect the actor or warning zone. Separate fading, breaking and dispersing so the release reads even without camera shake. Let a few moving accents explain direction. Keep halo, sparks and distortion subordinate.

Use [Unity authoring notes](references/authoring.md) to select and implement layers. Favor exposed controls and existing graph templates when they express the intended motion. Work in an isolated variant for experiments. When integrating, bind to the existing trigger, implement interruption and reuse, and check asset references after saving. Keep generated review files outside runtime content.

## Test the read

Replay baseline and candidate with matched lens, seed, clock, framing and post stack where feasible. Watch at speed and inspect the frames around the cue and the end of the tail. Look for unintended earlier peaks, obscured motion, view-dependent collapse, culling and lingering particles. If the comparison reveals a problem, change the responsible layer and repeat. See [capture and comparison](references/review.md) for fixed-step sampling and the local offline viewer.

Report what was actually built, how to replay it, the evidence for the change, and the next unresolved visual decision. Distinguish a simulation or effect-only capture from in-game footage. Include checks skipped or blocked, and only claim performance, multiplayer or device results that were measured. Flag intense flashes before playback.
