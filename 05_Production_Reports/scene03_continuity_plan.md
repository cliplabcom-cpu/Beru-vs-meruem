# Scene 3 continuity plan (for review)

Date: 13 Dec 2026. No picture has been built or rendered. Source: branch `revision/v4-scene2-pixelfx` (commit 2c1dfc4), read only.

## Read this first
**Scene 2 does not end on the aftermath. It ends in the middle of the Rage Blast.** On the last frame (719) the blast ring is still expanding, Beru is still airborne and tumbling, and Meruem is still in his release pose. Scene 3 has to finish that moment before any aftermath.

## 1. The V4 system
- **Output:** 1920x1080, 24 fps, 720 frames per scene.
- **Two clocks:** 666 simulation frames plus 54 freeze frames for hit-stops. The code uses simulation frames; the videos use output frames.
- **Hits:** each contact sets its freeze, shake, spark, lead-in and follow-through. A PixelFX effect spawns on the contact frame (12 real hits, 47 effects).
- **Rage Blast:** 25-frame gather (sim 615-639), release at sim 640 (output 689).
- **Camera:** follow shots, whole-number zoom, declared cuts, alternating shake that decays.
- **World:** street and damage saved in `scene02_world_end.npz`; wounds in `scene02_handoff.json`.
- **Audio:** synthesized from the cue list, with effects, ambience and music stems.
- **QC (as recorded, not rerun):** 58 checks, 0 failed, 1 warning on very fast Beru frames.

## 2. Scene 2 end state
| Item | Value |
|---|---|
| Beru | about 8.5 m along the street, hips 1.6 m up, tumbling, blown leftward |
| Meruem | about 10.4 m, facing left, firing with the unpoisoned arm, aura on |
| Severed forearm | about 7.3 m, resting on the road |
| Camera | zoom 2, top-left (100, 606), still panning left about 0.8 units a frame |
| Screen direction | Beru left, Meruem right |

Fighter positions are keyframe values checked by eye against the last frame. The contact solver adds small offsets, so export exact values before building.

## 3. Injury ledger (frame numbers are simulation frames)
| Fighter | Injury | From |
|---|---|---|
| Beru | Scorch on both forearms; shoulder crack; head cut; torso crack | Scene 1 |
| Beru | Torso crack and head cut | 198 |
| Beru | Leg crack | 272 |
| Beru | Head crack; torso cut | 362; 380 |
| Beru | Torso crack | 428 |
| Beru | Right forearm severed; regeneration stops at 50% (reached by 590) | 458 |
| Beru | Torso cut; far wing torn | 542; 543 |
| Meruem | Upper-arm slash | 164 |
| Meruem | Forearm puncture, veins spreading toward shoulder; that arm hangs heavy | 254 |
| Meruem | Torso slash; head cut | 356; 538 |

**Conflict to note:** your brief says to keep scorch marks on both forearms, but the right forearm is on the road. Proposed rule: its scorch stays on the severed piece, the partial regrowth is clean, and the left forearm keeps its scorch.

## 4. Proposed storyboard (30 s)
| Time | Action | Camera | Sound |
|---|---|---|---|
| 0-2 s | Blast ring keeps expanding and breaks up. Beru completes the tumble, still moving left. | No cut; continue the pan | Boom tail carries over |
| 2-4 s | He hits the road, rolls, and stops just past his severed forearm. | Follow, one shake on impact | Impact, scrape, grit |
| 4-8 s | Dust settles. Meruem lowers the firing arm; the poisoned one stays limp. | Slow widen to show both and the damage | Music drops out; rubble, wind |
| 8-13 s | Beru pushes up on one hand, tries to take off, and the torn wing drops him back. Regrowth stalls at half. | Closer on Beru | Wing stutter, strained breath |
| 13-16 s | Dialogue (**PROPOSAL**). Meruem: "Your king is not here." Beru: "He does not need to be." | Hold both | Low pad |
| 16-21 s | Meruem walks in. Beru attacks from the ground with one claw rake; Meruem slips most of it and answers with his tail. | Track, shake on contact only | Footsteps, rake, tail |
| 21-26 s | Beru takes the tail hit on his good arm, holds on, and rakes the existing torso slash. Meruem gives half a step as the poisoned arm fails to block. | Tight on contact | Impact, short silence |
| 26-30 s | Meruem drives him back against the damaged wall. Beru stays on his feet. Both face each other. | Pull wide | Heartbeat, rising tone |

This uses only attacks already in Scenes 1-2, keeps Meruem on top (80/20 verdict), and avoids repeating the rubble cliffhanger of Scene 1.

## 5. Likely problems
1. **Beru may hang in mid-air.** His last keyframe eases to zero speed. Scene 3 needs to carry momentum through the cut, not restart from rest.
2. **The handoff file is incomplete.** It has wounds and the forearm, but no fighter positions, speeds, camera or running effects.
3. **The blast would vanish at the cut.** The saved street does not include the ring, airborne dust, debris or aura.
4. **Audio truncation.** The boom starts only 1.3 s before Scene 2 ends.
5. **Camera restart.** A still camera at frame 0 would show as a hitch.
6. **Branch mix-up.** Resolved: V4 was merged into `main` on 14 Dec. The Scene 3 material is still on `docs/scene03-continuity-plan`.
7. **Visual quality is unproven.** The automated checks do not judge it, and the V4 report says a full-speed human watch is still needed.

## 6. Production plan
1. Branch from V4 into a new `Revision_v4_Scene03` folder. Leave V3 and V4 untouched.
2. Export the exact end state: positions, speeds, camera, aura and effect timers.
3. Carry the blast effects and audio tail across the cut.
4. Check the join: last 12 frames of Scene 2 plus first 12 of Scene 3 as one strip and one clip.
5. Check the ledger, forearm position and world damage against the saved files.
6. Time the storyboard with sound and placeholder markers, and review before any full render.

## Decisions
Approved 13 Dec 2026: the storyboard, the two new lines and the scorch-mark rule.

## Progress
- **Sound only, built 13 Dec:** 30.000 s, 48 kHz stereo, mix plus effects, ambience and music stems. No voices; dialogue is silent.
- Script: `03_Animation/Source_Projects/Revision_v4_Scene03/src/audio_scene03.py` (reuses V4's `audio3.py` unchanged).
- Checked by measurement, not by listening: Scene 2's effects replay matches its saved stem; the blast tail carries over; the level just before and after the join is -12.0 and -12.5 dB.
- **Effect layers only, built 14 Dec:** transparent blast tail carried from Scene 2's last frame, five impact clips and a timing list, in `Revision_v4_Scene03/out/scene03/fx/` (script `src/fx_scene03.py`). They reuse V4's PixelFX sheets and colours. Placing the impact clips and holding them through hit-stops is left to the animator.
- **Background only, built 14 Dec:** the saved Scene 2 street as a full still, a 4-second preview with the carried blast ring and sound, and a comparison with Scene 2's last frame, in `Revision_v4_Scene03/out/scene03/background/` (script `src/bg_scene03.py`). All Scene 1 damage pixels are present.
- **Found in V3 and V4, not changed:** (1) craters are misplaced. `world.crater()` expects pixels but is called with `x / 64.0`, so they pile up at the far left of the street. (2) The blast's scorch mark sits in mid-air over a shop window, which shows once the effects clear.
- **15-16 Dec:** owner's two character reference illustrations added to `01_Character_Design/*/Model_Sheets/`; crater and scorch fix written up in `scene03_environment_fix_note.md` (not applied); animator brief updated.
- Character animation: not started. It is outside what Claude will produce, so it goes to the animator using the brief.
