# Prompt and handoff formats

Use the smallest format that preserves the decisive constraints. Write the resolved prompt in natural language. Include exclusions only for likely failures.

## Short prompt

> Show [subject] at [beat] from [camera] against [stage]. It travels [path] over [scale]. Give [material] a [silhouette and surface], lead with [focal value] and keep [area] clear. Show [contact or absence of contact] and [one secondary motion]. Exclude [likely distraction].

## Production prompt

> Produce an original in-engine visual target for [player-facing action] at [instant]. Use [reference] for [specific traits]. Invent [remaining traits] independently. Frame [view, lens, anchor in frame, scale landmark, floor and margins]. The dominant mass starts at [source], spans [distance] and changes from [initial] to [current form] under [force]. [Substance A] bends or breaks like [behavior], while [substance B] lags and [behavior]. Show [depth order and occlusion]. Leave an opening through [protected region]. Give [main surface] [edge and internal shading]. Concentrate [peak value] on [event] with [midtone and deepest value] around it. Keep [accent] confined to [role]. On [surface] show [cast shadow, bounce, displacement or no contact] with [asymmetry or cause]. Exclude [unwanted elements]. Output [format].

## Concept set for an effect that will be built

Start with the peak, the moment the effect reaches full size. It settles width, direction and what happens to the floor. Use the approved peak as the reference for the charge and the impact. Keep camera, stage and palette fixed across all three.

Settle these ten points in the prompt, in this order. Write them as plain sentences about this effect.

1. **Reference role.** What to take from the style image, and that nothing else carries over.
2. **Edge per material.** Which substances stay rounded and which are sharp.
3. **Scale and direction.** Size against a person, start point, path and reach.
4. **What moves.** The front, the trailing parts and what is torn from the floor.
5. **Tones.** A light core, one saturated color, one deep shade, and the dark cuts beside the core.
6. **Drawing.** Few large flat shapes, no inner gradients or airbrushed glow. Uneven sizes and spacing.
7. **Camera and floor.** Slightly above, with a plain grid floor that shows scale.
8. **Light.** The effect tints the nearest floor and its solid pieces cast shadows.
9. **Leave out.** Rings, sparks, streaks and puffs that nobody asked for.
10. **Dust.** Broken and uneven, heavier on one side, never a neat circle.

Then list every moving part you can see in the approved images. That list starts the parts table in `$stylized-unity-vfx`.

## Sheet layout to append

> Use [rows × columns] equal panels in reading order with [ordered pose descriptions]. Use the same lens, horizon, scale landmark, origin in each panel and identical margins. Each cell shows one instant of one continuous event. Keep all geometry within the cell. No type or borders. The last pose must show [what persists and what is gone].

If the model drifts or duplicates poses, iterate on a single selected frame with the approved previous frame as reference. For looping effects, specify which feature crosses the seam and where it resumes. For a new camera, preserve volume and reproject the landmarks.

## Handoff

Record the chosen take, prompt, reference roles, assumptions and open questions. Define each timing row as **cue and clock / main form / secondary motion and contact / visible landmark / end condition**. Give lengths in world units or relative to an identified object. Identify which marks are energy, material, shadow, intentional gaps or camera-only treatment. Keep any inferred timings separate from authored triggers.

For verification, align the anchor and a known length once per view. Inspect the strongest silhouette, one internal gap and the floor. Watch the same interval without the guide. Report what differed, change one cause and capture the same view. Do not stretch the reference to make a match.

For examples of directing concepts and checking overlays, see the [concept chapter](https://www.youtube.com/watch?v=8SPHFJUQk1s&t=35s) and [overlay chapter](https://www.youtube.com/watch?v=8SPHFJUQk1s&t=292s) of YorusDevs' demonstration. The video contains rapid flashes.
