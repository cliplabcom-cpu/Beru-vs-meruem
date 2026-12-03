# BERU VS MERUEM — Scene 1 review + Scene 2 report

Scene 1 was not touched or remade. Notes on it come from frame extractions of `e48dc9f9-26665.mp4`, not repeated full-speed viewing.

## Part 1 — Scene 1 review

**Preserve**
- Palette, night-city mood, ground line and 640x360 native / 24 fps format. Scene 2 matches all of these.
- Beru as a fast, low-built aggressor and Meruem as calm and composed.

**Weak**
- Beru's aerial / insect identity is underused. Wings and hovering barely change the fight's geometry.
- Poses are stiff and repeat. Some stretches hold nearly static.
- Impacts lack weight: no hitstop, no persistent damage, little reaction from the world.
- Attacks are generic.
- Dialogue is cut off before it can be read.

**Inaccurate to canon**
- The green laser-beam attack. Rage Blast is a concentrated aura explosion, not a beam.
- Photon must be sensing / prediction (Shaiapouf), not a projectile.

**Scene 2 changes**
- Beru fights in the air and from above: dive, dash, wing-driven passes.
- Hitstop, screen shake and impact-freeze frames on every major hit.
- Persistent blood, holes, craters and rubble.
- Rage Blast is a spherical aura detonation. Photon is head-tracking plus a "sense" outline.
- Every dialogue line holds at least 25 frames after it finishes typing.

## Part 2 — Scene 2 (30.0 s, 1920x1080, 24 fps, 720 frames)

Beat sheet (output frames; 24 fps):

| Frames | Beat | Cue |
|---|---|---|
| 0–117 | Beru out of the rubble; Meruem walks in; **PROPOSED** exchange: "Still standing. Show me more." / "I'll tear you apart." | launch @117 |
| 117–200 | Beru aerial pass, Photon-tracked; slash and skid; tail counter | slash 164, skid 178, tail 200 |
| 200–285 | Beru stabs Meruem's forearm (poison); Meruem reads it; wall slam | clack 257, stab 259, poison 260, wall 285 |
| 285–443 | High exchange: leap, slash, punch, tail; land; Meruem catches Beru | leap 356, slash 375, punch 383, land 423, catch 443 |
| 443–540 | Slam, then Meruem rips off Beru's forearm; scream; Beru drops | slam 457, rip 493, scream 499, thud 533 |
| 540–615 | **PROPOSED** "One arm… is enough." Beru wing torn; Meruem aura rises | slash 581, punch 588 |
| 615–720 | One-armed dash; Meruem's Rage Blast charges and detonates on contact; flash and hold | charge 615, boom 689 |

**Cliffhanger:** the Rage Blast detonates on Beru and the scene holds on the aura cloud. Whether Beru survives is left open for Scene 3.

**Dialogue:** all lines in Scene 2 are **PROPOSED**, not established project dialogue.

### Injury continuity ledger (must carry into Scene 3)

**Beru**
- Right forearm severed at output ~493 (sim 458). The stump leaks ichor and the severed forearm stays on the road. Shadow regen is partial only: about 50% ghost regrowth by the end, and unlimited regrowth is not allowed.
- Far wing torn from ~560.
- Cracks and cuts on torso and head from earlier hits, with scorches on both forearms.
- Takes the full Rage Blast detonation at the end. Scene 3 must open with the aftermath of that blast.

**Meruem**
- Slash on the upper arm (~164).
- Puncture on the forearm with spreading poison veins (~260). Veins grow toward the shoulder and the arm is visibly compromised.
- Torso slash (~356) and head cut (~538). All are bleeding and none heal, since there is no regeneration without a justifying ability.
- Aura is raised from ~566.

**World:** wall holes, craters, blood pools and rubble persist.

## Deliverables

`render/scene02_text.mp4` and `render/scene02_notext.mp4` (with audio), `*_silent.mp4` variants, `audio/scene02_sfx_mix.wav`, `audio/cues.json`, `assets/sprites/` (pose sheets and injury states), and `src/` (scene02.py, pixrig.py, world.py, wounds.py, audio02.py, export_assets.py).

## Verified vs not verified

**Verified**
- ffprobe on both final MP4s: 1920x1080, 24 fps, 720 frames, 30.0 s, audio stream present.
- Contact sheets of frames across the final render, plus earlier per-frame previews.
- The finale (Beru's dash, Rage Blast release, flash, hold) was reviewed on contact sheets.

**Limitations**
- Nobody (including me) has watched the video at full speed, so motion timing and pacing are unjudged.
- Sprites are procedural rebuilds matched to Scene 1 by palette and scale. Scene 1 source sprites were not available, so a slight style mismatch is likely.
- No voice acting: the TTS connector failed, so the audio is synthesized SFX, ambience and a simple pulse, which is placeholder-grade. The audio has not been listened to (only peak level checked), and its pan uses world x only, not camera x.
- The Photon prediction visuals and the poison-vein staging are interpretive, not canon-exact.
- Zoom between integer scales briefly causes uneven pixel sizes.
- The far-wing tear is subtle in the sprite-sheet state variant.
