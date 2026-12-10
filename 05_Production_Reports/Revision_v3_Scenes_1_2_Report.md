# Revision v3 - Scenes 1 and 2 rebuilt on the v2.1 animation system

Status: **ready for your review. Scene 3 has not been started.** Originals and `Revision_v2_1` are untouched. Everything is in `03_Animation/Source_Projects/Revision_v3/` (branch `revision/v3-scenes-1-2-rebuild`, uncommitted).

## Deliverables (all in `Revision_v3/out/`)
| Scene | Dialogue version | Clean version | Audio |
|---|---|---|---|
| 1 | `scene01/scene01_text_audio.mp4` | `scene01/scene01_clean_audio.mp4` | `scene01_audio_{sfx,ambience,music,mix}.wav` |
| 2 | `scene02/scene02_text_audio.mp4` | `scene02/scene02_clean_audio.mp4` | `scene02_audio_{sfx,ambience,music,mix}.wav` |

Silent masters `*_text.mp4` / `*_clean.mp4` are also kept. All: 1920x1080, 24 fps, 720 frames = 30.000 s (checked with ffprobe).
Also: `sheets/scene01_keyframes.png`, `sheets/scene02_keyframes.png`, `sheets/character_consistency.png`, `sheets/scale_comparison.png`, `qc/qc_report.md` (+json), `*_stats.json` (cues, contacts, cuts, dialogue timing), `*_audio_sync.json`. Audio stems are also copied to `04_Audio/Stems_and_Mixes/Revision_v3_Scenes_1_2/`.
Source: `src/` (`scene01.py`, `scene02.py`, `audio3.py`, `qc3.py`, `sheets3.py`, modules). Re-render: `python3 scene01.py render ../out/scene01 && python3 audio3.py scene01 ../out/scene01` (same for scene02; scene02 reads scene01's saved street).

## Dialogue (ALL PROPOSED, not original; timing from the 24 fps output)
Scene 1: MERUEM "That scent... you belong to someone. / Tell me, insect: whom do you serve?" 6.50-9.29 s | BERU "Jinwoo. My king. / I kneel to no one else." 9.29-11.04 s | MERUEM "A king who sends his soldier to die alone. / How pitiful." 11.04-12.79 s | BERU "DON'T YOU DARE MOCK HIM!" 12.79-14.38 s.
Scene 2 (lines carried verbatim from the v2 revision, not rewritten): MERUEM "Still standing. Show me more." 1.25-3.75 s | BERU "I'll tear you apart." 3.75-5.42 s | MERUEM "Poison. Clever. / I have read your pattern." 12.21-14.88 s | BERU "One arm... is enough." 21.71-23.71 s.
Every line finishes typing before the next box opens (Scene 1 originally cut lines off).

## What was done
- Scene 1: story beats, shot order and timings of the old MP4/storyboard rebuilt: drop-in landing, Meruem's walk, stand-off, rage transformation, the full fight ending with the beam, wall slam and Beru alive in the rubble.
- Scene 2: ported from the continuity ledger: aerial passes, tail attacks, poison stab, wall slam, catch, forearm rip, wing tear, aura, Rage Blast detonation. Persistence: severed forearm stays on the road, regeneration capped at 50 %, far wing torn from the tear onward, Meruem's slash/puncture/veins/torso/head wounds persist; the street (cracks, craters, wall holes, blood, rubble) is loaded from Scene 1's saved world.
- Scale unchanged from v2.1 (Beru 2.00 m, Meruem 1.70 m; measured 2.02 / 1.70; car 1.45 m). One comparison sheet.

## Automated QC (`qc/qc_report.md`): 74 checks, 0 failed, 9 warnings
Passing means: format and duration, no blank frames, text vs clean differ only in the dialogue band, every real hit overlaps its target sprite, camera has no jumps within a shot, no teleports, tail keeps length and moves base to tip, Beru shows two eyes, injuries only move forward, the Scene 1 street survives into Scene 2. **It does not prove the animation looks good.** Fixed while testing: Scene 1 backhand throw popped 2.8 m in one frame (key landed right after the hit-stop; now eased over ~7 frames); Scene 2 backhand at f542 barely touched (8 px, now 39 px). Hand-to-hand parries use an 8 px minimum instead of 12 (small sprites); the Scene 1 f447 parry is 11 px.
Warnings to look at by eye: Scene 1 whiffs at f375/f448 slightly overlap the target; fast dash frames (Scene 1 sim 406/453/513; Scene 2 B up to 1.56 m/frame at 161, plus 235, 355, 377, 424, 426, 458, 518, 635); the parry flurry's speed profile is flat by design.

## Known limitations
1. No voices: no speech tool exists here. The dialogue is on-screen text only; roar/scream are synthesized placeholders.
2. All SFX/ambience/music are synthesized with numpy (no samples). 71 + 68 cue events sync to the frame; one miss by design (Scene 2 slow "charge" swell at f664).
3. The Rage Blast is a placeholder blast sphere; at the end it covers both fighters. The one-armed dash after the rip is short.
4. Scene 2's four lines are the v2 lines; they differ from some ledger beat-sheet wording. Your call.
5. Scene 1 opens on 1 s of empty street before Beru drops in (kept from the storyboard).
6. Scene 1 source video was missing; Scene 1 is reconstructed from the storyboard/cue docs, not frame-matched.

## Decisions for you
- Approve or edit the proposed dialogue (marked PROPOSAL).
- Confirm provisional scale 2.00 m / 1.70 m, in particular that a 1.45 m car beside 2 m Beru reads right.
- Approve the look of Scenes 1-2 before anything starts on Scene 3.
