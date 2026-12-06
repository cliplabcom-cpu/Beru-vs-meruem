# Revision v2: Scene 2 change log, QC and limitations (4 Dec 2026)

## Status at a glance

| Item | Status |
|---|---|
| Scene 2 revision, text and no-text videos | **Implemented**, automated checks pass, **needs your full-speed review** |
| Scene 1 revision | **Not done** (blocked, see "Your decision") |
| Audio | Implemented, levels and length checked, **not listened to** |
| Git commit / push | Pushed to branch `revision/v2-design-scale-animation`; not merged into `main` |

## Change log (implemented)

**Character design** (matched to frames from the Scene 1 video; see `01_Character_Design/Shared/Scale_and_Style_Guides/Scene_02_v2_Character_Consistency_Sheet.png`; not yet approved)
- Beru: level glowing eyes (exactly two), shorter antennae with lavender edge, pointed wings, shoulder armour, darker far-side limbs. Two arms, two wings.
- Meruem: pale shoulder orbs, dark abdomen plates, flat chest plate, knee marks, leg bands, central crest lying along the skull, narrow eye with cheek mark, thicker 10-segment tail. No side horns.

**Scale and environment**
- Buildings are 5 to 14 storeys; the fighters read as about 24 storeys.
- Foreground rooftops pass in front of the feet; the fighters cast shadows on buildings.
- Landings, slams and the final blast leave larger craters and knock buildings down. Rubble persists.
- Collapses start slowly and take about 30 frames.

**Animation**
- Follow-through springs, planted feet, weight shift, idle motion, head tracking, hit recoil.
- Wings beat while airborne and fold with the body on the ground. Antennae trail.
- Tail: segmented; base moves first, tip follows; whips are aimed at the target and recoil.
- Fighters now move into their hits instead of being snapped there at contact.

**Camera and impacts**
- Smaller punch-in zooms, weaker white flashes, fewer colour-inverted frames.
- The camera now follows fighters into open sky and leaves room for the dialogue box.

**Audio**
- Added footsteps, wingbeat, tail whoosh and collapse rumble; panning follows the camera. Existing ambience, music and blast ducking kept.

**Preserved:** story, choreography beats, dialogue text, output event timing, injury ledger (severed right forearm stays on the road, torn wing, Meruem's wounds). Original source and videos are untouched.

## Storyboard / staging changes

| Time | Change from the original Scene 2 |
|---|---|
| 0.0 s | Opening zoom eases from 1.75x to full view |
| Throughout | Idle, walk and head motion now come from the shared animation layer |
| 11.9 s | Wall slam collapses a tower instead of punching a hole in a facade |
| 15 to 17 s | Aerial exchange is lower in altitude and the camera follows it into the sky |
| 20.5 s on | Arm loss and aftermath unchanged; ground damage is larger and persists |
| 28.7 s | Blast brings down surrounding buildings |

## QC performed

`src/qc.py` on both final videos: 0 failed.
- 1920x1080, 24 fps, 720 frames; no black frames; no frozen runs; audio 30.00 s, peak 0.76.
- Planted-foot drift 0.03 px per frame; tail segment length constant; tail stays above the street; wings move every airborne frame; severed forearm stays severed.
- Every frame shows at least one fighter head to hip. A fighter in shot is cropped or covered by the dialogue box in 4 frames (204 to 206, 363). The check allows up to 6.
- Large per-frame jumps: Beru exceeds 80 px in 8 frames (original: 12). Largest 175 px.
- Still frames inspected: overview every 12th frame, attack beats, wall slam, injuries.

Found during QC and fixed: both fighters off screen in the aerial exchange; chest shape and head details that did not match Scene 1; building collapse too fast.

## Remaining limitations

1. **Nobody has watched this at full speed or heard it.** I can only inspect still frames and numbers. No independent review was run.
2. **16.0 s:** Meruem's counter spark sits in open air; the hit visibly misses. Four other hits (15.6, 20.5, 24.2, 24.5 s) measure 13 to 49 px short of their target point but overlap in stills.
3. **Camera jumps:** 11 single-frame jumps of 56 to 125 px (near 7.2, 11.9, 12.1, 16.4, 19.0, 19.3, 20.5, 20.9, 21.1, 24.7, 24.9 s). Some are impact punch-ins; some may read as glitches.
4. **Aerial exchange (about 15.5 to 17 s)** shows only sky, so the sense of scale is lost there.
5. **Tower collapse at 11.9 s** is small and close in colour to the background, so it is easy to miss.
6. Pixel size on screen varies with camera zoom.
7. Exported sprite sheets were not regenerated for the new designs (`export_assets.py` not run).

## Your decision: Scene 1

Only the Scene 1 MP4 exists. Its source code, rig and sprites are not in the repository, its history or Drive. Options:
- Attach the original `src/` folder from the Scene 1 session (best).
- Approve a rebuild from the video using the v2 rig. This changes an approved scene, so I will not start without your yes.

## Rebuild

From `03_Animation/Source_Projects/Revision_v2/src`:

    python3 scene02.py render
    python3 audio02.py
    # then mux ../render/scene02_{text,notext}_silent.mp4 with ../audio/scene02_sfx_mix.wav
    python3 qc.py ../../../Tests/Scene_02_v2_1080p_text.mp4

Final videos: `03_Animation/Tests/Scene_02_v2_1080p_{text,notext}.mp4`.
