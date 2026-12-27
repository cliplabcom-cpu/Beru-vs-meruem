# Scene 4 V7: integration QA

**How this was checked:** scripts, still frames and frame sheets (including consecutive frames around the car strike). **I did not watch the video at normal speed and did not listen to the audio.** Full-speed review is still to be done. "Passed" below covers only the stated check.

## 1. Integration

| Item | Result | Status |
|---|---|---|
| Continuous preview, frames 0-767, 32.000 s, all ten sections | Built, environment only | Completed |
| Car path, frames 420-499, against V6 code | Identical position every frame | Passed |
| Collapse end state against V6 code (90 chunks, 12 slabs) | Identical | Passed |
| Camera cuts | 120, 336, 360, 625, 640, 660, 708, as storyboard | Tested |
| Largest camera move inside a shot | 20 art px per frame at 415 (40 screen px), the chase pan | Needs full-speed review |
| Repeated frames | None identical after downscaling | Passed |
| Balcony, drop, catch, throw | Environment and box positions present; new in V7 | Awaiting approval |
| Sudden lighting or background changes | White frame at 652 by design; fixes F-3 and F-5 | Tested |

The V7 renderer runs the V6 code and adds the missing shots. It changes only what is listed as F-1 to F-5.

## 2. Scene 3 to Scene 4
See `images/scene3_to_scene4_join.png`.
- Frame 0 uses Scene 3's final camera exactly (x 39, y 776, zoom 3).
- Buildings, street, lamps, damage, lighting and the severed forearm come from Scene 3's own end state.
- 3.84% of pixels differ (issue S4-15). **Not pixel-identical.**
- Box start positions: Beru 4.84 m, Meruem 6.30 m, from the storyboard.
- **Scene 3 is not approved.** If its end changes: rerun `scene3_end.py`, then check the camera at frame 0, both start positions, the forearm position, the hole at 4.7 m, and F-4.

## 3. Scale
| Source | Beru | Meruem |
|---|---|---|
| Scene 1 render, frame 270, skull height | 1.98 m | 1.68 m |
| Scene 2 render, frame 45 | 1.88 m (bent) | 1.68 m |
| Scene 3 poses, median silhouette height (includes antennae, crest) | 2.17 m | 1.72 m |
| **Used here** | **2.00 m** | **1.70 m** |

The values used match the upright renders within 0.03 m (ratio about 1.18). **They are still not approved**, and no official figure is recorded. Car 4.4 x 1.45 m; balcony floor 3.6 m.

## 4. Collision check with the real silhouettes
Method (`src/silhouettes.py`): Scene 3's code renders each distinct pose in memory (1369 Beru, 1370 Meruem). Each is used as a 1-bit mask at the box position, feet on the road, against the car mask for frames 432-487. No character image is saved or composited.

| Check | Beru | Meruem |
|---|---|---|
| Height, lowest / median / highest | 0.73 / 2.17 / 2.78 m | 1.44 / 1.72 / 2.09 m |
| Width, narrowest / median / widest | 0.72 / 1.69 / 2.72 m | 0.48 / 1.58 / 2.20 m |
| Every frame has at least one pose clear of the car | Yes | Yes |
| Poses that stay clear if held through the critical window | 73 of 1369 (450-478) | 134 of 1370 (432-450) |
| Poses as low as the box | 5, not drawn as a slide | None (brace box 1.20 m) |

**Result: Needs revision / Blocked on new art** (S4-02 to S4-04). A clear pose existing does not show that an animated sequence will fit. Limits: Scene 3 poses only; the whole silhouette is tested, not wings, antennae or tail one by one; the box gaps of 0.18 m and 0.27 m say nothing about the artwork.

Trajectory: speed changes smoothly through launch and flight (0.16-0.48 m per frame). Whether it reads as an attack or near-miss cannot be judged with boxes; see S4-03.

## 5. Shopfront (frames 472-520)
Checked on consecutive frames; clip and half-speed clip supplied.

| Check | Finding | Status |
|---|---|---|
| Car visibly connects | Hole, glass and debris start at 475, one frame after the strike | Tested; S4-10 |
| Awning and frame stay connected | Awning droops from its right end; frames bent in place | Tested |
| Interior depth | Dark cavity with shelves; reads shallow behind the wreck | Needs full-speed review |
| Wreck settles | Rocks and rests on the road by 488; lowest rows 1-5 px above the road line (V6 measurement) | Passed |
| Debris appearing before impact | None seen; bursts are triggered at 475 | Tested |
| Loose wheel | Rolls left and stops; stays upright | S4-11 |
| Facets | Look artificial | S4-07 |

## 6. Five-storey collapse (frames 652-767)
| Check | Finding | Status |
|---|---|---|
| Whole building comes down | 90 chunks and 12 slabs, all landed | Passed |
| Progressive failure | Floors break 660-664, 673-679, 687-690, 696-700, 703-706; last impact 719 | Passed |
| Lean, twist, split | Present; split looks drawn | S4-06 |
| Landing and settling | Size and angle snaps | **Needs revision** (S4-05) |
| Rubble stops before the next building (19.03 m) | Right edge 18.81 m | Passed |
| Floating pieces | None seen on the sheets; not measured | Needs full-speed review |
| Meruem's escape | Box clears right and lands at 19.5 m | S4-14 |
| Beru's emergence | Box rises from the pile 708-740 | Blocked (no animation) |

## 7. Sound
`Scene04_v7_sound_timing_sheet.csv` has 79 cues with frame, time, visible event and the sound needed. Cue frames were written from the event code; the collapse bed follows the floor-break frames. The attached track is synthesized and temporary, unheard by me. Do not retime picture to it. Not covered: music, voices.
