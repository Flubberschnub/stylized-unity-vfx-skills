# Force and variation

Read a reference in motion. Locate the source, the instant of force, the leading edge and what gets left behind. Track the same feature in at least three frames. An arc attached to the hand is a trail. A wave born at contact expands around the strike after the hand moves on. Draw those paths separately before choosing a sheet.

## Keep the identity, change the cast

Write down both columns for this specific effect. Give the eye one recognizable action at normal speed. In a crowd, preserve the target, the threat boundary and the gaps between them.

| Keep fixed | Allow to vary within the brief |
| --- | --- |
| Actual sockets, collision point, direction of force, floor plane and legal reach | Positions of secondary puffs around each anchor, lift, spread within the force cone |
| Windup, release, travel and hit cues, number of gameplay events, end time | Delays between secondary accents, how soon each edge tears and which wisp thins first |
| Defining silhouette, palette, relative power and readable openings | Which supporting shapes appear, their count, spacing, relative heights, lean, handedness, sheet choice and density |

1. Pick a cosmetic seed once per cast. Keep it through windup, release and cleanup. For replay, record it and offer a fixed override. Use a private random stream. Never advance the game's random sequence or change the network contract to vary dust.
2. Derive a stable seed per layer, event and slot. For example, mix the cast seed with fixed integer IDs for the layer, volley, projectile and puff. Avoid frame time, pool order and runtime object IDs. Adding a spark must leave both main curls unchanged.
3. Resolve the layout at spawn. Animate those choices by age. Draw from compatible families of shapes, then choose their placements and sizes together. Keep a gap around protected cues. Limit combined screen coverage when count rises. Randomizing every scalar independently can fill the gaps or lose the attack.
4. Expose useful ranges and choices in the Inspector. Include count limits, eligible sheets, spread, lift, relative scale, opacity and a replay seed where useful. Clamp invalid ranges. Reset the choices on pool reuse. Test minimum and maximum density as well as ordinary casts.

**A circular ground hit.** Keep both measured fist contacts. Center the traveling front on the actual blast origin. For a first study, divide the footprint into eight sectors. Put a low, torn strip of animated dust in each, with uneven widths and a little angular jitter inside the sector. Then choose, for example, two to five sectors without replacement for stronger accents. Draw their shapes from low rolls, forks, tall fans and wisps. Let a cast have several tall fans or none. Leave holes between the high shapes. The quieter layer should still describe the entire circumference when the accents are hidden.

**Two rising curls.** Always build two primary strokes. Choose their shared orientation inside the approved view, then vary their separation, depth order, root offsets, lean, curl radius, handedness and tip path individually. Try a wide hook beside a narrow corkscrew, then two splayed hooks with unequal openings. Keep both roots in the source area. Reject a layout that reads as a single column from the player camera. Hold the ground ash constant while comparing curls, then switch the ash off once to check its contribution.

**Fail a false variation.** Compare casts A, B, C and a fresh A at onset, peak and tail. Ignore hue and mentally undo any whole-effect rotation. If the same big plume still sits beside the same small one, change the choice of forms and their relationship. If the two A layouts differ, compare the sampled parameters, event order, simulation step and stale pool state before tuning the art. Use the [capture recipe](review.md#compare-three-seeds-and-a-repeat).

## Give the air momentum

For an explosive rise or recoil, put the fastest spacing at the start. Let the tips pass through the brightest pose and coast as the drawing opens. Try `s = 1 - (1 - u)^2` for distance along the path, where `u` is clamped elapsed time divided by the intended travel time. At equal quarter intervals the front reaches about 0%, 44%, 75%, 94% and 100%. Put the brightness peak early enough that substantial travel remains. Stagger the finish of the tips. Continue curl, shear and separation as the core clears. Keep this curve off gameplay projectiles and prescribed warning fronts.

Test with a locked camera. If a puff takes too long to rise, move distance into the first intervals. If it snaps into a pose, extend travel through the peak. If it looks like rock, open transparent channels **inside** the mass earlier, let a few fragments lead and lower the opacity of the overlapping layers. Fading the same closed outline gives a transparent rock.

## Point each response along the force

| Event | Where to put the reaction | What to check |
| --- | --- | --- |
| Slam | Emit at the measured contacts, then along the expanding front. Tilt some rising particles out of the ground plane. Keep local warm color beside the fists as the white core clears. | From above the front expands in all sectors. From the side the leading dust lifts. With the fists visible the contact color still reads. |
| Launch | Quill and trail go forward. Blow loose vapor back along the negative launch axis. For a powerful launch try two faint expanding dust sheets normal to that axis, spaced in depth, the second delayed and weaker. | Step from the muzzle. The release leads the reaction. The dust separates from the shooter. No heavy opaque puffs or stack of bright hoops. |
| Projectile | Attach the trail head to the moving tip. At the first authoritative stop, freeze the endpoint, hide the head and let existing trail samples die in place. For a range expiry use that endpoint if the design calls for a burst. | One terminal response per stopped projectile, including when collision and expiry coincide. No overshoot, extra gameplay hit or target-only flash on a miss. Preserve piercing and other rules where specified. |
| Sweep | Draw the leading edge along the measured arc. Pull thin air behind it. Lift a scuff only where the moving edge passes close to the floor. For light on a weapon follow [slashes](slashes.md). | No floor halo under a midair hit. No pressure ring traveling with the hand. |
| Character contact | Center a small pressure sheet at the actual strike. Face its plane across the strike axis. Make the colored cut the strongest lasting shape. | Inspect from both shoulders. A faint rim may break up, but the whole wave should read around the contact. Avoid an edge-on vanishing line or a new telegraph. |

**Diagnose spin.** For a radial front, project the vector from blast center to each sector onto the ground plane and normalize it. Use that outward vector for travel and add lift along the ground normal. Keep each sector's azimuth fixed during expansion. Preview the sheet on a stationary particle to see which way its **drawing** flows. Rotate or mirror the local UV orientation to send that flow outward too. For a camera-facing card check the projected direction in the player view. If it points nearly into the lens, use a more radial drawing or a tilted plane. Watch a single sector from above before restoring the rest. A correct velocity can still look like a spinning cloud if the cells sweep sideways.

## Draw one sharp hit

Here is a starting study for a small anime strike at 60 Hz. Set frame zero to the confirmed contact. Retain the project's timing and palette.

| Frames | Dominant drawing | Supporting air |
| --- | --- | --- |
| 0–1 | A large, very brief near-white center with a few unequal tapered rays. Confine the light to contact. | Start displacement at the hit. Keep the rim barely visible. |
| 2–6 | Cut quickly to an asymmetrical vermilion splash with deep wedges and thin slivers. Leave a gap around the strongest cut. | A single dusty wave opens around the point. |
| 7–15 | Lose the middle. Separate and thin the tips at different rates. Carry the last flecks outward. | Break the rim into wisps and clear it while it still moves. |

Try a one-shot sheet with roughly ten distinct drawings of a complete expanding wave, with uneven gaps developing around its perimeter. Inspect the owned sheets first. If none fit, try the [pressure generator and sampling recipe](production.md#draw-a-new-sheet). Start near one tenth opacity on a small local footprint and check the actual composite under bloom. If the ring is the first thing you notice, reduce its footprint and opacity, then compare with it muted. If it reads as a perfect circle growing, inspect the cells and age sampler. If the strike already has weight without it, leave it out. Save multiple offset rings for a strong **launch** that needs visible recoil.

Judge the hot frame, the colored frame and the last trace over both a dark actor and a light floor. Check a second hit immediately after the first. It should still be possible to count the real hits with the pressure layer enabled.
