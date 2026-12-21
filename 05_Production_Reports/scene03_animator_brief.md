> **SUPERSEDED (21 Dec 2026).** This was the pre-production brief for a hand animator. Scene 3 was instead produced with the procedural pixel rig and revised after a frame-by-frame review. Current documents: `Scene03_Production_Report_v5.md` (final report) and `Scene03_Visual_QA_Review_v5.md` (timestamped review). Kept for history; do not use its job description, its "four eyes" question (answered: two eyes) or its statement that characters still need to be animated.

# Scene 3 animator brief

**Job:** draw and animate the two fighters for Scene 3 (30 s), following on directly from Scene 2 V4. Background, effects and sound are already made.

Output: 1920x1080, 24 fps, 720 frames, with a clean version and a dialogue version.

## Character reference illustrations (supplied by the project owner, 15 Dec 2026)
- `01_Character_Design/Beru/Model_Sheets/beru_reference_illustration_user_supplied.png`: single front view; dark navy insectoid, long curved antennae, violet wings, red seam lines, clawed hands and feet.
- `01_Character_Design/Meruem/Model_Sheets/meruem_turnaround_illustration_user_supplied.png`: front, side and back; ivory and mint body, dark-green panels, purple markings, swept crest, long segmented tail.
- The Beru sheet shows **four** glowing eyes (two pairs). The project rule is exactly two. The animator should confirm which applies.
- Beru has no side or back view yet.
- These are painted illustrations; Scenes 1-2 use simplified pixel versions. Match the pixel versions for scale and style.

## Where everything is
| What | Branch | Path |
|---|---|---|
| Character references | `main` | `01_Character_Design/` |
| Latest character sheet (use this one if the older sheets differ) | `main` | `03_Animation/Source_Projects/Revision_v4_Scene02/out/sheets/character_consistency.png` |
| Scene 2 video to match | `main` | `03_Animation/Source_Projects/Revision_v4_Scene02/out/scene02/scene02_clean.mp4` |
| Storyboard and continuity notes | `docs/scene03-continuity-plan` | `05_Production_Reports/scene03_continuity_plan.md` |
| Background, effects, sound | `docs/scene03-continuity-plan` | `03_Animation/Source_Projects/Revision_v4_Scene03/out/scene03/` |

## The join (frame 0)
Scene 2 ends in the middle of the blast, so do not start from rest.
- Beru: airborne, about 8.5 m along the street, hips about 1.6 m up, tumbling and moving left.
- Meruem: about 10.4 m, facing left, still in the release pose.
- Severed forearm: on the road at about 7.3 m. It is **not** in the background files, so draw it.
- Camera: zoom 2, still panning left 0.8 units a frame. Top-left is about (99, 606) on frame 0.
- Positions are estimates. Check them against Scene 2's last frame.

## What to animate
| Frames | Action |
|---|---|
| 0-47 | Beru completes the tumble |
| 48-95 | Lands (frame 48), rolls, stops just past the severed forearm |
| 96-191 | Dust settles; Meruem lowers the firing arm |
| 192-311 | Beru pushes up, tries to fly, drops back (frame 269); regrowth stalls |
| 312-383 | Dialogue |
| 384-503 | Meruem walks in; claw rake mostly slipped (frame 450); tail swing |
| 504-623 | Tail hits the good arm (504); grip (515); rake on the torso slash (552); Meruem gives half a step |
| 624-719 | Strike (635), into the wall (644); Beru stays on his feet; both face each other |

Dialogue (new lines, approved): Meruem, "Your king is not here." Beru, "He does not need to be." There are no voice recordings.

## Keep consistent
- Beru: right forearm stays severed, regrowth stops at 50%, far wing stays torn. Scorch stays on the severed piece and the left forearm; the regrowth is clean.
- Meruem: the poisoned arm stays limp. No healing.
- All earlier cuts and cracks remain. The full list is in the continuity plan.

## Using the made assets
- **Sound:** `scene03_audio_mix.wav`, with separate stems. Contacts should land on the frames above.
- **Impact effects:** timing and pivot points are in `fx/scene03_fx_timing.csv`. Put each pivot on the contact point. Hold poses for impact freezes without adding frames.
- **Blast layer:** `fx/scene03_fx_blast_tail_1920x1080.mov` starts on frame 0 and runs 94 frames. It assumes the pan continues for all of them; if your camera changes sooner, it will slide against the street.
- **Background:** `background/scene03_street_full.png` is the whole street to frame your camera on.

## Known faults carried from earlier scenes
Craters sit at the far left of the street instead of under the hits, and one blast scorch mark hangs in mid-air over a shop window. Both are left in so Scene 3 matches Scene 2. The fix is written up in `scene03_environment_fix_note.md`; it needs Scenes 1-2 re-rendered.
