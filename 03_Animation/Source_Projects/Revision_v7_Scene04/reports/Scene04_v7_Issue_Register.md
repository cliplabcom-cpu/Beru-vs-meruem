# Scene 4 V7: issue register

Frames are 0-767 of the V7 preview (24 fps). "Risk" means risk of damaging an approved sequence.

## Open

| ID | Severity | Frames | What is wrong | Why it matters | Proposed fix | Risk |
|---|---|---|---|---|---|---|
| S4-01 | Blocker | 0-767 | No Beru or Meruem animation. Fighters are boxes. | Contact, weight and readability of every attack cannot be judged. | An animator draws the poses in storyboard V2.1 section 3 on these layers and box positions. | None |
| S4-02 | High | 450-474 | No suitable slide pose. Lowest existing Beru pose (2.17 x 0.73 m) hits the car. The best of the 20 lowest clears it by 0.10 m. | The slide under the car is unproven with real art. | Draw a dedicated slide pose, 0.75 m high or less, then rerun `silhouettes.py`. Keep Car A. | None if the car is left alone |
| S4-03 | High | 468-474 | The car passes beside and above the B box more than over it. | The beat may not read as a slide under, or as a near-miss. | Fix in Beru's path: start the slide earlier and end further left. | None to the car |
| S4-04 | Medium | 432-462 | No existing Meruem pose is lower than 1.44 m; the brace box is 1.20 m. | The heave will lack weight. | Draw a crouched brace pose. | None |
| S4-05 | Medium | 661-719 | 59 of 90 facade chunks are cropped smaller on landing (up to 73% of their area), and 37 snap by more than 15 degrees. | Pieces change size and angle in one frame. | Break large chunks into two falling pieces at release; ease the landing rotation over 3 frames. | Changes the approved collapse. Needs approval. |
| S4-06 | Medium | 676-690 | The mid-height split is an even zigzag line. The upper stack moves as one flat picture. | Reads as 2D deformation. | Stagger the break with loose bricks along the line; vary the jag. | Changes the approved collapse. Needs approval. |
| S4-07 | Medium | 476 onward | The blue facets on the wreck look stuck on. | They read as decoration, not dented metal. | Apply the softer shading in `images/car_wreck_facets_option.png` (same silhouette). | Low. Colour only. Needs approval. |
| S4-08 | Medium | 472-488 | The hydrant (17.5 m) stands in the slide path and behind the B box. | Beru would pass through it. | Break it off during the slide, or route him in front of it. | None to the car |
| S4-09 | Low | 445-474 | The bent lamp stump touches the car's nose and looks like a prop holding it up. | Weakens the flight. | Bend the stump away once the car has passed it. | Small change to approved car shot |
| S4-10 | Low | 474-475 | At 474 the car is still 0.25 m off the road; at 475 it is wrecked and grounded. | A small drop and silhouette swap hidden only by debris. | Add 1 in-between contact frame. | Changes approved collision timing |
| S4-11 | Low | 515-767 | The loose wheel stops dead at 10.6 m and stays upright. | Looks placed. | Let it wobble and fall flat over 12 frames. | None |
| S4-12 | Low | 556-600 | Meruem lands on the fallen balcony rail. | Feet will intersect the iron. | Move the fallen slab 0.6 m left. | None (new in V7) |
| S4-13 | Low | 660 | The shopfront layers are removed at 664 under dust, and the lamp head disappears at 672. | Objects vanish without cause if the dust is thinned. | Keep them until buried. | Small change to approved collapse |
| S4-14 | Low | 664-706 | Meruem's escape is small at zoom 1 and partly in dust. | The viewer may miss it. | Judge with real art; keep dust lighter at 17-19.5 m. | None |
| S4-15 | Low | 0 | Against Scene 3's last frame, 3.84% of pixels differ. Fighters, shadows and overlays account for nearly all; thin lines on some awning edges are unexplained. | Possible 1 px flicker at the join. | Recheck when Scene 3 is locked. | None |
| S4-16 | Low | 444 | Tail marker needs 1.21 m against a 1.20 m limit. | Under one art pixel. | No change. Check with the drawn tail. | None |

## Fixed in V7 (V6 files untouched)

| ID | Frames | Problem | Fix |
|---|---|---|---|
| F-1 | about 550-639 | The loose wheel would have rolled back right (V6's test stopped at 500). | Motion stops where it first reaches 10.6 m; frames up to 500 are the same. |
| F-2 | 640 onward | The loose wheel vanished at the cut. | Kept on screen. |
| F-3 | 640-659 | The wreck's shading switched off at the cut. | Held until the collapse starts. |
| F-4 | 0-639 | The tip of Meruem's tail had been copied into the road with the severed forearm. | Green pixels removed. |
| F-5 | 690-730 | Thinned dust over Beru had straight vertical edges. | Edge ramped over 0.8 m. See `images/dust_edge_before_after.png`. |
