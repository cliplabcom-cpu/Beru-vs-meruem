# Scene 3 - Visual QA review (v5, revision 2)

Status: **NOT APPROVED.** The full-motion review has not been done.

## How each check was actually done (read this first)
| Level | What it means here | Done? |
|---|---|---|
| Automated checks | scripts: contact overlap pixels, audio onset energy, frame counts, blank-frame scan, frame-to-frame jump scan, pixel-identity join test | Yes |
| Visual inspection of stills | I looked at individual frames and frame sheets (every frame around each attack, every 3-8 frames elsewhere) | Yes, ~400 frames viewed |
| Full-motion playback at normal speed | watching the mp4 play | **No.** This environment cannot play video, so I cannot judge timing, ease or weight as motion. Every "feel" judgement below is inferred from dense stills. |

Timestamps are mm:ss.ff of `scene03_clean_audio.mp4` (24 fps) and refer to the first v5 build unless marked "now".

## Confirmed mistakes in the first build (found by dense frame review)
| # | Timestamp | Mistake | Status |
|---|---|---|---|
| 1 | 00:03.7-00:08.6 (frames 90-206) | Beru's sit-up was one uniform linear lift over ~4 s: no failed attempt, no tremor, no slip. Reads mechanical. Also drawn at Scene 2's wide framing, where the struggle was barely visible. | Fixed |
| 2 | 00:10.3-00:11.8 (248-285) | Failed flight: wings did not stutter; he hovered upright and dropped. The wing failure did not read. | Improved |
| 3 | 00:19.0-00:19.3 (456-464) | After the claw graze, Beru's dive carried him into Meruem (sprites overlapped for 8 frames). Meruem's punch had almost no wind-up. | Fixed |
| 4 | 00:20.8-00:21.9 (500-526) | Tail whip: tail travelled as a nearly straight rigid rod, 4-6 frames of the same shape before contact. No visible coil, body did not move with it. | Fixed (wave whip, coil, body lean) |
| 5 | 00:23.5-00:23.6 (565-567) | Second claw dive overlapped Meruem's torso. | Fixed |
| 6 | 00:26.5-00:27.6 (636-667) | Wall impact: Meruem and Beru overlapped in the wind-up; Beru was pushed only ~0.6 m over ~8 frames (shove, not a hit); the dust plume hid Beru for ~8 frames. | Fixed |
| 7 | whole clip | 14 hard camera cuts in 30 s, including cuts during attacks (frames 438, 472, 500, 542, 566, 626, 636, 668). | Fixed: now 4 cuts (see below) |
| 8 | audio report | Report said "6/6 checked" and "47 events, 0 misses" while the JSON listed 47/47. | Fixed (see below) |
| 9 | Scene 2 frames | While adding Scene 3 keys I introduced two small drifts in Scene 2's own frames (poisoned-arm channels, hand/foot channels). Caught by the pixel join test before delivery of this revision. | Fixed, join re-proven |

## Improvements made (only these sections were changed; the rest of the animation is untouched)
- Beru's recovery (frames 90-206): failed first lift at ~00:05, a real push with trembling arm, a slip back at ~00:07.2, then up; small dust on the collapse at 00:05.5. Wings stay folded along the ground until he is upright. Severed forearm and torn wing preserved (sevA=1, wtear=1.0, regrowth held at 0.5).
- Failed flight (248-286): five laboured, lopsided wing beats, a lurch backwards when the torn wing goes, a stumbling drop into a crouch with heavier landing dust.
- Parry and punch (440-480): longer gather (weight sinks back) before the dive; after the parry Beru is turned aside and rebounds instead of passing through Meruem; Meruem winds up, steps in and punches. Contact overlap 735 px.
- Tail whip (500-530): new Scene-3-only whip: wave runs base-to-tip over ~8 frames, tail drawn back and coiled, a hair further back for anticipation, whip over the top, tip lands on the contact frame, curls through and recoils; Meruem's torso leans into it. Old whip untouched for Scenes 1-2.
- Counter-attack (550-570): Beru's dive now stops at claw reach; Meruem leans back instead of being overlapped.
- Wall impact (626-703): Meruem winds up and lunges; Beru is thrown ~0.7 m in ~5 frames, body arched, strikes the wall, is pinned, slides down and pushes off; hole enlarged more; dust plume and debris reduced so Beru stays visible; ground-slam burst kept. Character scale and street unchanged.
- Camera: one follow shot now runs the whole fight with no cuts. Cuts: 00:02.9 (cut-in to read the struggle), 00:13.0 (Meruem close-up), 00:14.5 (Beru close-up), 00:16.0 (back to both). Both fighters stay in frame at every contact (checked at frames 452, 464, 521, 566, 650, 657, 680, 719).
- PixelFX: sparks and shock rings fire on the contact frame and in the direction of the blow (checked frame by frame at 452-465, 518-529, 647-660). Single-frame white flashes remain on hits and one single-frame inverted flash on the final punch (frame 648, 00:27.0): it fills the whole screen for 1/24 s; remove it in `setup_scene3` if you find it too much.

## Things I did NOT fix, or cannot judge
- Playback feel: ease, weight and rhythm could not be watched. This is why the scene is not approved.
- Dialogue shots (00:13.6-00:15.4) are near-static holds (breathing only), as the script check shows; acceptable for dialogue, but weak if you want performance.
- Tail follow-through still reads as a held arch for ~8 frames (4 of them the hit-stop) before it recoils.
- Meruem's about-turn at 00:20.7 (frame 496) is a facing flip between keys, not an animated turn. Not checked frame by frame.
- Hard cuts remain at the four places above; smooth zoom is not supported by the camera.
- No voice acting.

## Automated results (second build)
- Frames: 720, 1920x1080, 24 fps, 4 videos checked with ffprobe.
- Contact checks: claw on parry 169 px, punch 735, tail 212, rake 183, wall punch 519 (all gap 0).
- Audio: onset energy within one frame for **61 of 61** logged events (the JSON's `sync_check`). This only proves a sound starts on the logged frame, not that the sound is good.
- Frame scan: no blank frames; frame-to-frame jumps over threshold only at the 4 cuts and at the white / inverted hit flashes.
- Join: legacy-street render equals the approved V4 Scene 2 pixel for pixel at out frames 100, 400, 640, 689, 700, 719. The v5 Scene 2 clip equals the same frames of this run (differences at frame 300 are just the dialogue box, as that comparison used the dialogue version). Frame-to-frame change across the join (719 to 720) is 87k px, smaller than inside the preceding blast frames (up to 270k px).
- Approved V3/V4 files not modified.
