# Scene 4: Revision v6 environment and collision QA

**For director review. Environment, car, destruction and temporary sound only. No character animation exists.** Fighters are labelled rectangles.

Car A is used as directed. Car B is not used. **This report replaces the Car B wording in storyboard V2.1, shot 8 and its checklist.**

## Starting point: exact Scene 3 V5 end state
The environment is rebuilt by running Scene 3's own simulation (no video or image written by it, fighter compositing switched off) and saving the world. Compared with the last frame of `scene03_clean.mp4`, the visible differences are the two fighters, their shadows and Beru's severed forearm (`images/scene3_end_verify.png`). The forearm is a separate prop, so its pixels are carried over from that frame. Scenes 1-3 were only read.

## Car A: what changed, what stayed
| | Approved test | Now |
|---|---|---|
| Arc and pose at impact | Centre x 15.0 m, height 2.07 m, 45° | **Same** |
| Lift | 432-437 | 432-443: dip, lift, sag, heave to 18° |
| Flight | 438-474 | 444-474: slow launch, short hang, fastest at the end |
| After impact | Fell flat, looked parked | Crumpled ends, crushed roof, popped hood, broken glass, rear wheel torn off; rests at -3° with both ends on the road |
| Lamp post | Snapped at 451 | Head snaps at 456; the pole bends down under the car to about 0.9 m |

Shopfront layers (`layers/`): cavity, concrete and brick, bent frame, drooping awning, foreground rubble. Car layers: intact, dented, wreck, flattened wreck. Glass, dust and chips are particles, not image layers.

## Collapse
| Request | Result |
|---|---|
| Lean and twist before failure | Lean starts 652 (after Beru's impact), before the floors drop. Twist is faked: the upper face narrows and one side drops more |
| No elevator look | Stack leans, then splits at about 10 m from frame 674; the top part tips the other way |
| Floors break | 660-664, 673-679, 687-690, 696-700, 703-706; last impact 719 |
| Separate chunks | 90 facade chunks and 12 concrete floor slabs |
| Four buildings | 0 pixels changed outside B2 in the building layer |
| Meruem's escape | Marker path clear: leaps 666, lands 682 at 19.5 m |
| Beru's rise | Dust kept thin over x 15 from 708 |

Camera cuts are unchanged from V2.1 (660 full street, 708 closer).

## Measured checks (`reports/qa_checks.json`)
| Check | Result |
|---|---|
| Meruem marker / car | No overlap; closest 0.18 m (437) |
| Beru marker / car | No overlap; closest 0.27 m (472) |
| Tail reach (limit 1.2 m) | 0.94-1.02 m during the lift; 1.21 m at launch (444) |
| Wreck on the ground | Both ends within 5 px of the road line |
| Rubble before B3 (19.03 m) | Right edge 18.81 m |
| Unlanded chunks | 0 |

These use rectangles. They say nothing about real sprite overlap.

## Remaining risks
| # | Risk | Level | Next step |
|---|---|---|---|
| 1 | No character animator; no new poses exist | Blocker | Name who draws them |
| 2 | Scene 3 not approved; a new ending changes this start state | Blocker | Full-speed review, then rerun `scene3_end.py` |
| 3 | Heights (M 1.70, B 2.00) still unapproved | High | Approve before pose work |
| 4 | Sprite overlap unknown; wings, antennae and tail extend past the rectangles | High | Recheck with real art |
| 5 | The slide is a reposition more than a near miss: the car is well above him mid-path and lands about 1 m behind | Medium | Judge in playback |
| 6 | Depth is limited: the car stays on the street plane; "inside the shop" is shown by darkening and foreground rubble | Medium | Hand-painted interior if wanted |
| 7 | Wreck is distorted from the clean car drawing, not hand-drawn; it can read as blue facets | Medium | Hand-drawn wreck frame |
| 8 | Heavy dust at the sides hides detail 708-727; the Beru rectangle is drawn over dust, so visibility through dust is not proven | Medium | Recheck with real art |
| 9 | Twist is a 2D cheat; rotating chunks step visibly | Medium | Judge in playback |
| 10 | Breaking the lamp post was never explicitly approved | Low | Director |
| 11 | Sound is synthesized placeholder | Low | Final sound after timing lock |

## Not tested
- Full-speed viewing and listening: I checked still frames and file properties only.
- Frames 501-639 (balcony, drop, catch, throw) have no new environment work, so the car test and collapse test are not one continuous clip. The simulation itself runs continuously from 420 to 767.
- Camera motion: each test uses fixed framing, not the storyboard's follow camera.

## Rebuild
From this folder: `python3 -I src/scene3_end.py`, then `src/env4.py`, then `src/audio4.py`. `src/verify_scene3.py` repeats the Scene 3 comparison.
