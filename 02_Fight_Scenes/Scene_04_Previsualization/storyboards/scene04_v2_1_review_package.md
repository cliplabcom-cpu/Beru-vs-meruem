# Scene 4 V2.1 review package

**For director review. Nothing here is approved.** Part 1 is the storyboard: `scene04_storyboard_v2_1.md`. Parts 2-7 are below. In all tests the fighters are labelled rectangles, not character art.

## Decisions needed
1. Approve M 1.70 m and B 2.00 m, or give other heights.
2. Car: approve test B (recommended) instead of V2's arc.
3. Approve breaking lamp 16.8, and the roof being out of frame until it drops.
4. Name who draws the new character poses.
5. Watch Scene 3 at full speed, then approve it or send changes.

## 2. Scale

Visual: `scale_comparison_v2_1.png` (ruler lines at 0, 1.70 and 2.00 m on existing Scene 1 and 2 renders).

| Measured on render (192 px = 1 m, about ±0.03 m) | B | M |
|---|---|---|
| Scene 1 (V3) frame 270, top of skull | 1.98 m | 1.68 m |
| Scene 1 (V3) frame 270, antennae / crest | 2.31 m | 1.72 m |
| Scene 2 (V4) frame 45, top of skull | 1.88 m (bent, wounded) | 1.68 m |
| Scene 2 (V4) frame 45, crest | - | 1.72 m |

**Confirmed**
- The v2.1, V3, V4 and V5 rig code all use M 1.70, B 2.00, 64 px per metre.
- The Scene 1-2 renders match those values (skull ratio 1.18).

**Unresolved**
- No director approval of these heights was found. The V3 report asks for it.
- The project's scale sheet calls them provisional art direction, not official canon. No official figure was found.
- The character consistency sheet has no ruler. By eye the ratio is about 1.14-1.18 and depends on pose, so it cannot confirm heights.
- The reference illustrations carry no heights.

## 3. Car trajectory test

Files: `car_test_A.mp4`, `car_test_B.mp4`, a half-speed copy and a frame sheet of each. Frames 420-499, zoom 2.

| Check | A: V2 as written | B: lower and heavier |
|---|---|---|
| Weight and rotation | Floaty, apex about 4.4 m | Pause while the rear heaves, low arc |
| M during lift | Tail root to car 0.83-0.94 m (reach 1.2) | Same lift start |
| Closest M / car | 0.33 m | 0.16 m (frame 466) |
| Closest B / car | 0.18 m in flight, but car is mostly about 3 m above the slide | **0.05 m** (frame 470) |
| Slide reads as dangerous | No | Yes |
| Shopfront collision | Falls flat by 481, looks parked | Stays propped, crushed, wheel off |
| Lamp 16.8 | Hit at frame 451, about 4.6 m | Hit at frame 459, about 3.7 m |

**Recommendation: B.** It is written into the V2.1 storyboard.

**Still wrong or untested in B**
- 0.05 m is nothing to spare. Real B art will probably overlap the car; recheck with sprites.
- The car is drawn in front of the facade, so "into the shopfront" has little depth.
- Only five car angles exist, so rotation steps visibly.
- The hydrant sits across the slide path and needs a layering decision.
- The lamp stump is tall.

## 4. Five-storey collapse test

Files: `collapse_test.mp4`, `collapse_test_half_speed.mp4`, `collapse_frames.png`. Frames 640-767.

| Requirement | Result |
|---|---|
| Progressive, ground floor up | Yes: floors break at 660, 671-677, 686-688, 695-697, 702-704 |
| Individual chunks | 90 pieces; large ones are trimmed smaller on landing, not split in two |
| Dust and debris | Dithered clouds, stone chips, glass |
| No column sinking | New chunk code; the old sink effect is not used |
| Final positions visible | Yes from about 727; dust partly covers B before that |
| B0, B1, B3, B4 standing | Yes: their building layer is unchanged and rubble stays between x 11.55 and 18.95 |
| Rubble stops before B3 | Yes: 18.81 m, B3 starts 19.03 m |

A first pass failed (the whole building burst at once) and was rebuilt.

**Weak points**
- The intact upper stack drops straight with no tilt, a little like a lift.
- At zoom 1 the fighters are tiny (M's block is barely readable).
- This is a test render, not final art. Balconies and windows break with the wall instead of separately.
- No audio.

## 5. Animator reference checklist

**None of the new poses exists. All boxes are open.**

| Priority | Pose set (frames) | Poses needed | References |
|---|---|---|---|
| 1 | B falling and inverted (550-556, 643-658) | tuck at apex, inverted rotation, heel-claw extend, flat tumble, back-first impact, limp wrap | **Missing.** Scene 2 has some rotated tumbling rig cells only |
| 2 | M three-quarter turn (232-247, 268-273) | front three-quarter, back three-quarter, feet then hips then head | **Missing.** Front, side and back illustration only |
| 3 | Tail sequence (240-314, 520-536) | coil, wave, whip tip, sag under weight, haul, peel-off; B riding it | Partial: side-view tail whip in the existing rig. Ride and sag **missing** |
| 4 | Ankle catch (607-643) | head slip, open waiting hand, grip close-up, B stretched hanging, swing, release | **Missing** |
| 5 | Balcony sequence (488-570) | M leap and stand, sill stance with tail hooked; B rail hang, foot-braced wrench | **Missing** |
| 6 | Car and escape (432-482, 660-682) | M brace and pull, duck; B slide; M backward leap | **Missing** |
| 7 | Ending (708-767) | B prone under rubble, push, arm buckle, stand, raised claw; M relaxed head tilt | **Missing** (prone, rise) |

General gaps: B back and three-quarter views. The one B illustration is front only and shows four eyes; the project rule is two, so it needs a corrected note before anyone draws from it.

## 6. Risk register

| # | Risk | Level | Next step |
|---|---|---|---|
| R1 | No character animator named | Blocker | Director |
| R2 | Scene 3 unapproved; a change to its ending moves Scene 4's start | Blocker | Full-speed review |
| R3 | Heights unapproved; a change reworks reach and clearances | High | Approve before pose work |
| R4 | Many new poses need views that do not exist | High | Reference sheets in the order above |
| R5 | Turn and ankle catch are beyond the current flat rig | High | Test 232-314 and 596-643 first |
| R6 | B / car clearance 0.05 m | High | Sprite overlap check; if needed, raise the arc 0.2 m |
| R7 | Zoom 1 readability in the collapse | Medium | Watch the test; fallback is zoom 2 with a tilt |
| R8 | Dust hides B's early rise (708-727) | Medium | Check with real art |
| R9 | Stiff upper stack in the collapse | Medium | Add lean and a mid-height split in production |
| R10 | Balcony exchange and leaps may feel rushed | Medium | Timed animatic |
| R11 | Car angle stepping at pixel scale | Medium | Hand-drawn car frames |
| R12 | No sound, no voice | Medium | Build after timing is locked |

Old R5 (collapse code missing) is reduced to R9. Old R10 (short ending) is closed.

## 7. Changes from V2

| Area | V2 | V2.1 |
|---|---|---|
| Length | 720 frames, 30 s | 768 frames, 32 s |
| Car lift and flight | Lift 432-437, flight 438-474, apex 4.4 m | Heave 438-449, flight 450-474, low arc |
| M during the car | Ducks in place | Also gives ground to 19.2 |
| Wreck | Falls flat | Propped at 12°, spans 12.5-16.7 |
| Lamp strike | 452 | 459 |
| Collapse | All floors release 660-667, ends 702 | Stack drops, floors break in turn 660-704, last impact 718 |
| Collapse camera | Zoom 1 660-695 | Zoom 1 660-707 |
| Ending | Stands by 712, 8-frame hold | Slip and buckle, stands 740, 1.2 s hold |
| B's eyes | 694 | 712 |
| Scale wording | Stated as project values | Marked unapproved |

**Unchanged:** six sections, shots 1-7 and 9-12, full B2 collapse, street layout, injuries, designs, no new abilities, only "Better." as optional proposed dialogue. V1, V2, Scenes 1-3 and the repository are untouched.

## Not tested
- Any real character art, pose, or sprite overlap.
- Motion at full speed: I inspected still frames, not playback. Please watch the videos.
- Audio.
- Shots 1-7 and 9-12 (no new tests).
- Whether the collapse code runs inside the production pipeline; it is a standalone test and is not in the repo.
