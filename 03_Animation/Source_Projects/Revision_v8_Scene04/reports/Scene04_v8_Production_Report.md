# Scene 4 V8: production report

**Scene 4 is not finished. There is no Beru or Meruem animation.** V8 is the background, destruction, effects and temporary sound for all 32 s (frames 0-767, 24 fps, 1920x1080), ready for fighters to be drawn on top. I do not draw, pose or composite these two characters. Coloured boxes in the blocking preview mark where they go. They are not character animation.

## Status
| Status | Items |
|---|---|
| Completed | Continuous environment render; clean plate; effects layer with alpha; blocking preview with boxes; 14 shot renders; impact flashes (PixelFX); temporary soundtrack (82 cues); per-frame position and camera CSV; frame sheets |
| Tested (scripts) | Frame counts and sizes; car path against V6 (frames 420-499); collapse chunk end state against V6; rubble stays in bounds; plate + effects layer recombines to the composite (mean error under 1 level on 7 frames); audio levels |
| Tested (stills only) | Impacts 60-83 and 528-543; hydrant 464-490; wheel 510-530; collapse against V7; whole scene at 1 frame in 12 |
| Passed (stated check only) | Car path identical to V6; main collapse chunks end where V6 put them |
| Incomplete | Sound is synthesized placeholder, not final; no music or voices; no rubble matte in front of Beru for 708-767 |
| Blocked | All fighter animation, and with it: contact, weight, anatomy, scale of the drawn characters, choreography, whether the slide clears the car |
| Not done | Watching at normal speed and listening (I can do neither here) |

## What changed from V7 (V6 and V7 files are untouched)
These change what approved V6 shots look like. Say if any should be reverted.
1. **Collapse landings.** V7 showed chunks shrinking and snapping on landing. The trimmed parts now break off and fall (118 pieces), and the rotation eases over 4 frames. The 90 main chunks end where they did; the extra pieces add to the final pile.
2. **Hydrant.** It stood in the slide path. It now shears off at frame 466 and lands near 20.6 m. No water spray.
3. **Loose car wheel.** It now tips flat (frames 515-525) instead of stopping upright.
4. **Fallen balcony and slab.** Moved so Meruem does not land on the iron.
5. **Impacts.** Old star markers replaced by PixelFX hit-spark and blunt-hit (MIT, licence in `effects/`). Their settling sparks are faded out early.

Car A, its path and timing, the shopfront damage and the five-storey collapse are otherwise V6's. Car B is not used.

## For the character animator
- Layer order: `videos/scene04_v8_clean_plate.mp4` → fighters → `videos/scene04_v8_fx_alpha.mov`.
- Add the white flash on frame 652 over the fighters.
- `handoff/Scene04_v8_character_positions.csv`: zoom, camera, shake, and each fighter's position and screen rectangle per frame. Apply the same shake to the fighters.
- Heights 2.00 m (Beru box basis) and 1.70 m are still not approved.
- The plate has no foreground mattes. Where a fighter is behind rubble or shopfront debris (especially 708-767), the matte has to be painted.

## Open problems
| ID | Severity | What is wrong |
|---|---|---|
| S4-01 | Blocker | No fighter animation |
| S4-02 | High | No existing Beru pose is low enough to slide under the car (450-474). Needs a new pose 0.75 m high or less |
| S4-03 | High | The car passes beside and above the Beru box more than over it (468-474) |
| S4-04 | Medium | No existing Meruem pose is low enough for the brace (432-462) |
| S4-06 | Medium | The mid-height split is an even zigzag; the upper stack moves as one flat picture |
| S4-07 | Medium | The blue facets on the wreck look stuck on. A softer option is in V7 `images/`; not applied |
| S4-09 | Low | The bent lamp stump looks like it holds the car up (445-474) |
| S4-10 | Low | The car drops 0.25 m into the wreck at 474-475 |
| S4-13 | Low | Shopfront layers (664) and lamp head (672) vanish under dust |
| S4-14 | Low | Meruem's escape is small and partly in dust (664-706) |
| S4-15 | Low | Frame 0 differs from Scene 3 V5's last frame in 3.10% of pixels (`images/scene3_to_scene4_join.png`). Scene 3 is not approved |
| S4-16 | Low | Tail marker needs 1.21 m against a 1.20 m limit (444) |
| S4-17 | Low | A buried car wheel appears on the face of the rubble from 696 (V6 design) and can look like it floats |

S4-05 (chunk crop and snap), S4-08 (hydrant), S4-11 (wheel) and S4-12 (slab) are addressed in V8 and checked on stills only.

Some clean-plate frames repeat (50 in the composite) where only the fighters would move. The blocking preview has none.

## Sound
Temporary track: -18.4 LUFS integrated, -1.1 dBFS true peak. The cue list in `reports/Scene04_v8_sound_timing_sheet.csv` says what each final sound should be.

## Files
- `videos/`: environment with temp audio, environment silent, blocking preview, clean plate, effects alpha, `shots/`
- `audio/` temporary track, `images/` sheets and checks, `handoff/` CSV, `effects/` impact sheets, `src/`

Rebuild: V6 `scene3_end.py`, then `src/scene4_full.py`, `src/verify_full.py`, `src/audio_full.py`, `src/export.py`.

## Decisions needed
1. Who draws the fighters?
2. Keep the changes listed above?
3. Apply the softer wreck facets (S4-07) and break up the zigzag split (S4-06)?
4. Are 2.00 m and 1.70 m approved?
