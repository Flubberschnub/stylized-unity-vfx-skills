---
name: stylized-unity-vfx
description: Build or revise original stylized 3D game effects in Unity in seven review stages, from concept and block-out to gameplay footage. Use for weapon slashes, spins and thrusts, anime impacts, projectile trails, dust reactions, smoke, shockwaves, procedural variation, flipbooks, auras, elemental powers, transformations, weather and ability cues. Covers VFX Graph, Particle Systems (Shuriken), meshes, shaders, concept overlays, breakup and readability reviews of existing effects. Skip for still illustration alone, generic engine setup or purely realistic simulations.
---

# Stylized Unity VFX

Deliver one functioning effect at a time, in the stages below. Keep the original version, pilot, final and comparison easy to distinguish. Get the result on film before claiming it works.

Read the project's authoring rules and any matching `references/project-*.md` first. For combat, vapor or repeated casts, use [force and variation](references/force-and-variation.md) from the motion brief onward. It covers launch, contact, radial dust, paired wisps and replayable variation. For a slash, spin or thrust of light read [slashes](references/slashes.md) before Stage 1. It has the timeline, layers, formulas and a card that keep all slashes of a project in one style.

## Work in stages and stop at each gate

| Stage | Make | Show the user, then wait |
| --- | --- | --- |
| 1. Concept | One image per moment: charge, peak, impact | The chosen images and the motion brief |
| 2. Block-out | Plain meshes between marked points, core first | Side and player-camera takes, no texture or glow |
| 3. Parts and sheets | Proposed parts, then the chosen sheets and any 3D sequences | Review the table first, then the motion previews and seed comparison |
| 4. Build and ground | Layers in Unity, then the world's reaction | A full-speed take from the player's camera |
| 5. Overlay | Concept at 50% over the take, tone shares measured | The overlay, the numbers and a clean replay |
| 6. Breakup | Release sequence and separating pieces | Side and top takes, and one followed part |
| 7. In game | Real arena, real trigger, next to other effects | Player-camera take and the checks that ran |

- By default, stop at every gate. Show the evidence, name its weakest point and wait for the user's approval. At Gate 3 wait twice, first for the proposed table and again for the previews.
- If the user explicitly delegates reviews, follow the [critic instructions](references/review.md#delegated-reviews) for the delegated gates. Keep those verdicts distinct from user approval. Your own review, a passing test or a good still cannot approve a gate.
- If the user asks for a straight run without reviews, still make every item and mark its gate “not reviewed”. If you cannot make one, say so and stop there.
- Start at the first stage that has no approved result. For a revision of an existing effect, fill in the parts table for the current version first. It usually shows what to fix.
- For a critique, or a small fix the user has already specified, respect that scope. Use only the stages it touches.
- Keep a short stage record beside the review files with date, evidence path, reviewer, decision and open points. Never place it in runtime content. Show plain images and short clean GIFs or clips by default. Capture in the background without taking window focus.

**The redraw rule.** Any mass that stays visible for more than 8 frames at 60 fps must change its drawing or its 3D shape while it is on screen. A single drawing that slides, stretches, erodes or fades fails, however good the still looks. Exempt rigid objects such as debris or a physical dart, scorch and crack marks, and streaks that live 8 frames or less. Judge a dart's vapor and trail separately.

## Turn feedback into one change

Comments name a feeling. Find the number behind it before touching anything, then change only that.

- Split the effect into opening, hold and fade, and count the frames of each. “Faster” nearly always means the opening. Speeding up the whole clip also cuts the time the effect is seen, and the next comment is that it vanishes.
- “Flat” or “washed out” asks for depth, falloff and darker neighbors, not for more white. “Too much” asks for a treatment that fits the weight of the attack.
- Keep what the user liked in the same sentence. Prove that it survived with a [fingerprint or a matched take](references/review.md#prove-what-did-not-change).
- Quote the user's words in the stage record and hand them to any critic.
- When something is approved, write its numbers into the project's notes, such as `references/project-*.md`. The next effect of that kind starts there instead of from zero.

## 1. Concept

- Check provided files for a selected image, an approved style reference and a previous take. If art is missing, ask “Do you have concept art for this effect, or would you like to generate it with an image tool you have?” Offer the available options, such as GPT Image or the user's configured API. Accept a sketch. Follow their choice, check the cost before paid work and get consent before private inputs leave the machine. Never request a key in chat.
- Cover three moments for a new effect: the charge, the peak and the impact. Small or instant attacks may need only the peak. Agree on that with the user. Use `$vfx-art-direction` when available. Its brief lists the ten points an effect prompt should settle.
- If generating, supply the approved style image as a reference when permitted. Keep logos, text, interface, blood, gore, skulls and bones out. Keep the chosen image and provider record. Follow existing approval for a style series.
- Read the ability definition and current implementation. Identify origin, axis, attachment, trajectory, reach, duration, impact, recovery, point of view and what players must still see. If design and implementation conflict, say which the study follows. Inspect prior footage for motion, layer roles and mistakes. Keep other games' assets out of the project.
- Mark what must stay fixed across casts and what can change. Trace each reaction back to its cause. Separate a swing trail from the pressure at contact, recoil from forward travel, and a warning from a confirmed hit. Keep existing warning, damage, collision, authority and networking behavior unless asked to change them.
- Decide the weight first. A basic attack that repeats several times a second gets a restrained treatment. Afterimages, smoke and a darkened world belong to the rare big hits. The [weight table](references/slashes.md#match-the-weight) shows three steps.
- Read a reference by counting. Step through it and note the frames from first sight to full size, how long it stands, when it is gone, and how much it grows or turns on the way.
- State a motion brief in plain words. “At [phase] the eye follows [path]. [Front mass] crosses [inner shape]. [Opening] stays visible. At [event] the form breaks into [response].” Mark the camera, two landmarks, palette regions and empty space on the concept. Note any inferred depth.

## 2. Block-out

Read [Unity construction](references/authoring.md) for renderer choices, texture sampling, per-family motion and debugging.

- Follow the project's own authoring rules in files such as AGENTS.md or CLAUDE.md. They decide where models, shaders, prefabs and timing live. Use the existing build and capture tools. Keep color, opacity, size and timing editable in the Inspector so the user can tune the result.
- Trace one trigger to its visible result. Check prefab variants and overrides, scripts, scene bindings, animation events, Timeline and material properties. An asset named after an ability may be unused. Note missing references and preserve pending edits.
- Identify Unity version, active render pipeline and renderer, target hardware, camera distance, exposure and quality settings.
- Map the visible beats to the driving clock. Distinguish anticipation, event, follow-through and clear time. Convert frame numbers using the source rate. Keep gameplay timing and authority intact unless changing them is part of the request.
- Mark the source and the contact point in the world. Build the core between them, then add the outer forms one at a time. Leave gaps. Give the far end its own shape that turns back, so the hit differs from the launch.
- Use an actual 3D block-out in the project's modeling tool, such as Blender. Match the real hand, socket or floor positions, including asymmetric ones. For an impulse, cover ground fast, carry motion through the peak and coast into a slower breakup. Check the spacing of successive poses for a sudden stop.
- Block out the opening and the fade as well as the peak. A shape that is complete on its first frame passes every still and fails the first time someone plays it. Look at [every picture in a row](references/review.md#lay-out-every-frame) from the first one on.
- Project the anchors and compare the pilot to the art **before** adding detail. Orbit the camera and check the reverse, high angle, floor and caster view. Fix paper-thin sections in geometry.

## 3. Parts and sheets

Read [production](references/production.md) before making any texture or smoke. It has the parts table, the generators and the playback options.

- List everything that moves in the concept. Give each part a lifetime, a source, a fixed cue, allowed variation and the number of distinct drawings or shapes one instance will play. Check the table against the redraw rule.
- Try animated flipbook particles first for hits, pressure, flying dust and wisps. Keep the depth and timing of the block-out. Use meshes where the silhouette, parallax or occlusion needs them. Explain the choice per part.
- Look through the owned packs before drawing anything new. Verify the real cells with `scripts/flipbook.py check`. Record texture provenance privately.
- Make what is missing with `scripts/flipbook.py` and `scripts/smoke_sequence.py`, or by hand. Their output is a first drawing. Adjust it to the concept. Keep the concept itself out of the runtime material.
- For variable effects show three seeds and a fresh repeat of the first at the same times. Compare count, placement and shape, then verify the signature and timing. Repeat this check in the Unity build.

## 4. Build and ground

- Separate outer pigment, inner shapes, highlights, airborne pieces and world contact in space and time. Give each hue its own complete, tapered silhouette. Open irregular gaps. Preserve a few strong value groups and a clear direction. Use hard graphic cuts for pigment, intentional transmission for water or glass and local emission for light. Avoid arbitrary color bands, feathered rectangular edges and compulsory outlines.
- Stagger clocks for the mass, cuts, sparks and pressure. Slide a second patchy mask across the first to open the edge. The power must move with a locked camera.
- Start dust where the force passes. Let speed streaks end first, wind next and dust last. Vary which side carries more weight. Give loose dust some lift. For a luminous ground hit tint the floor with the effect's own light and keep the floor itself stable.
- At a character hit try a sharp localized flash, a readable colored cut and separating flecks. If displaced air helps, start with one small, faint animated dust wave. Toggle it off and on at gameplay scale. It should add weight without looking like another hit or warning.
- Place the strongest contrast at the gameplay event. Test one to three frames of localized light there at 60 fps. Keep halo, sparks and distortion subordinate. Check at gameplay size against the environment and protect the actor or warning zone.
- For an attack follow [tie the effect to the attack](references/authoring.md#tie-the-effect-to-the-attack): one clock, hit pauses, early hits, interruptions, scene dim, camera and other players' screens.
- Confirm real material bindings after compilation. Bind to the existing trigger when integrating. Test a cancelled windup, an interrupted loop, a normal release and rapid reuse. Check for stale property overrides, doubled bursts, clipped tails and trails bridging a teleport.

## 5. Overlay

Use [the overlay and capture guide](references/review.md). Hold the concept still at 50% and play the effect under it. An effect that joins an approved family may have no concept of its own. Then compare it with its closest approved sibling, same camera and same moment.

- Register the concept once per view using a translation and one scale. Compare the full silhouette and a detail region. Keep an independent measurement free to disagree.
- Name the concept's main tones and measure their share of one matching region with `scripts/measure.py tones`. A tone that falls far below the concept is usually covered by glow. Move or reduce the light before changing the pigment.
- Check an earlier frame and a later frame too. A fix for one frame can vanish as the effect grows.
- Fix one cause, then replay from the same camera with the overlay off. Preserve the earlier take.

## 6. Breakup

- Give release its own non-looping sequence with holes, separation, drift and cooling. Small pieces keep moving after the middle is gone.
- Give smoke depth with changing drawings on particles at different distances or a changing 3D shape. Let gaps open through it and wisps leave at different times. Check that the cloud thins while still moving and never fades as one solid blob.
- Follow one part with `scripts/measure.py strip` and show the strip. Travel and growth are removed, so a sliding still is obvious. Track one puff to catch a solid contour rotating upward.
- Inspect every part of the tail, including the last visible frame. Check for clipping, uniform fading, repeated accents, missing frames, aliasing and hidden negative space.

## 7. In game and hand-off

- Judge at real-time speed for the main decision and slow playback for diagnosis. Match the lens, framing, clock, seed and post stack. Reserve [`scripts/compare.py`](scripts/compare.py) for interactive review when requested.
- A dim, empty stage flatters an effect. Repeat the take in the real arena with its lighting, characters and other effects. Go through [what only play shows](references/review.md#what-only-play-shows) too: arm's length, a turned camera, a narrow room, another level, a partner's screen, a hammered button.
- Verify the saved Unity effect, texture dependencies, compilation, real render size and actual decoded motion. Reload the prefab and check the assigned graphs, Particle Systems, meshes and materials. Profile on relevant devices before claiming runtime performance. Describe any missing checks.
- Present matched shots with clear labels separately from the clean footage. Keep untouched native takes and note any lens finish, edit or retiming. Warn about quick flashes.
- Hand off the stage record, the filled parts table, the prefab or graph path, runtime trigger, overrides, replay steps, clean film, moving overlay, previous version, key timestamps, one concrete correction and outstanding decisions. Identify which device, multiplayer and gameplay checks actually ran. Separate engine study, port, in-game playtest and release status. Keep licensed textures, raw takes and private inputs local unless specifically cleared for sharing.
