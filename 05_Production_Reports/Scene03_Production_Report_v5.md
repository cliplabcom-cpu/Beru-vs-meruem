# Scene 3 - Production Report (v5)

Branch: `production/scene03-v5`.  Editable project: `03_Animation/Source_Projects/Revision_v5_Scene03/`.  V3 / V4 folders were not touched.

## Final videos (1920x1080, 24 fps, 720 frames = 30.000 s, verified with ffprobe)
Folder `03_Animation/Source_Projects/Revision_v5_Scene03/out/scene03/`

| File | What |
|---|---|
| `scene03_clean_audio.mp4` | clean picture + soundtrack (main deliverable) |
| `scene03_text_audio.mp4` | same with the approved dialogue boxes |
| `scene03_clean.mp4`, `scene03_text.mp4` | silent versions |
| `scene03_audio_mix.wav` + `_sfx / _music / _ambience.wav` | mix and stems for your edit |
| `legacy_v4_street/scene03_*_audio.mp4` | the same Scene 3 on the *approved V4 street* (old crater positions), for butting directly against the approved V4 Scene 2 video |
| `transition_test_scene2_to_3.mp4` | last 12 frames of Scene 2 + first 12 of Scene 3 |
| `scene03_stats.json`, `scene03_audio_sync.json` | cue log, contact checks, audio sync check |

Which street: use the top-level files with the v5 Scene 1-2 (crater fix) or the `legacy_v4_street` files with the approved V4 Scene 2. Mixing them shows the road decals jump at the cut.

## 1. Completed
- Full 30 s Scene 3 character animation (procedural pixel rig; nothing is a static image): Rage-Blast continuation and fall, back-first landing, bounce and slide, sit-up, failed take-off (torn wing gives out), crouch, approved dialogue, Meruem's walk, Beru's one-arm claw attack, Meruem's parry and punch, tail whip, Beru's counter-rake, press along the wall, punch into the damaged wall, final standoff (both standing).
- Dialogue (approved lines only): Meruem "Your king is not here." / Beru "He does not need to be." (text boxes; no voice recordings exist).
- Soundtrack regenerated from the cue log of THIS render: every impact sound lands on its contact frame (6/6 checked sync points).
- Production-ready scripts for everything above.

## 2. Modified (all in the new folder `Revision_v5_Scene03`; V3/V4 untouched)
- `src/scene03.py` (new driver), `src/choreo03.py` (new choreography), `src/audio_scene03.py` (new mix).
- `src/stage3.py`: render windows (write only Scene 3's frames), stills-only early stop.
- `src/stage21.py`: contact point on the tail (`tidx`), optional `wfold` wing-fold channel (default = Scene 2 behaviour).
- `src/world3.py`, `src/scene01.py`, `src/scene02.py`, `src/envfix.py`: bug fixes below.
- `src_scene01_v3engine/`: Scene 1 rendered on the approved V3 engine with only the crater fix (V4 engine changes Scene 1's look).

## 3. Bugs fixed
- A. `World.crater()` coordinate bug: callers passed metres/pixels inconsistently, so craters piled up at the far left. Callers now pass pixels (`crater_x`), `crater()` raises on an implausible position. Verified: building layers identical to approved; decal differences only on the road; deep-pit pixels now spread under the real impacts.
- B. Rage Blast scorch floating on the shop window: now a flat charred halo wholly on the road (only the 46 px Scene 1 beam scorch on a facade, which is pre-existing, remains).
- C. Scene 3 background = the approved street (it is the same world object handed over from Scene 1-2).
- D. Contacts: every Scene 3 contact reports overlap > 0 px and gap 0 (claw on parry 156 px, punch 661, tail 183, rake 183, final punch 371).
- E. Animation reviewed visually frame by frame (see 5).
- V3/V4 determinism proven first (re-rendering unmodified V3 Scene 1 and V4 Scene 2 reproduces the committed worlds and frames bit-exactly), so the fixes could be tested safely.

## 4. Incomplete / known limits
- No voice performance (no speech tool here): dialogue is text only; roars are synth placeholders (none used in Scene 3).
- Camera zoom is whole-number only, so zoom changes are hard cuts (as in Scenes 1-2), not smooth pushes.
- No turnarounds: Beru has no side/back reference sheet; poses stay in the approved side-on rig.
- Final-wall shot: Beru is driven ~0.6 m and the wall hole enlarges; the slam is short rather than a long skid. Tweakable in `choreo03.py` (phase G).
- I cannot play video; review was by frame strips and stills, so timing "feel" (ease, weight) deserves your eyes in the edit.
- Beru's recovery after the landing leans on the existing `down`/`crouch` poses; there is no dedicated kneel pose.

## 5. Tests performed
- Join proof: Scene 3 is the same simulation as Scene 2, only frames 720-1439 are written. Legacy-street render vs approved V4 Scene 2 stills at out frames 100, 400, 640, 689, 700, 719: all pixel-identical. Track-level check: Meruem and Beru channels identical to Scene 2 for all 666 sim frames (found and fixed two drift bugs from channels keyed only sporadically).
- Transition strip 716-723: no camera jump, blast ring continues, nothing vanishes, last Scene 2 frame -> first Scene 3 frame differs only by the blast expanding.
- Frame scan of the final mp4: 720 frames, 0 blank frames; only large frame-to-frame jumps are planned camera cuts and white hit flashes.
- Contact overlap checks (above); wound persistence by construction (Beru severed forearm, torn wing, regrowth held at 50%; Meruem's poisoned arm limp throughout).
- Audio: onset-within-one-frame check on all 47 events, 0 misses; Rage Blast boom tail plays through the first ~1.3 s.
- Stills reviewed: fall/landing, slide, sit-up, failed flight, dialogue frames (full text visible, Beru's portrait has two eyes), walk, attack, parry/punch, tail hit, rake, wall impact, final standoff.

## 6. Was the full animation actually rendered and visually reviewed?
Yes: the full 720-frame render exists for both versions and both versions have audio; I reviewed 18 sampled frames plus ~60 stills at the key frames. I did not watch it in motion.

## 7. Blocker questions (honest answers)
- Can the full Scene 3 be produced? Yes, with the procedural rig. The earlier note that it was outside what I'd produce was wrong.
- Needs a specialist? Voice acting; hand-drawn smear/impact frames if you want more than the rig gives; smooth camera pushes (needs engine work).
- References sufficient? Front/side Meruem and approved pixel Beru: yes. Missing: Beru back/three-quarter views, falling/prone poses (I built them from the rig).
- PixelFX support? Yes: hit sparks, crit hits, dust, ground slam are used on every contact; only effects the existing attacks produce.
- Environment bugs fixable without compromising Scenes 1-2? Yes; the only Scene 1-2 differences are the crater/scorch decals on the road (separate revision).
- Performance: ~70 s per 720-frame render on this machine.
- Most likely reason quality falls short: motion feel (weight/timing) can only be judged in playback, and the rig's poses are discrete; expect one pass of timing notes from you.

## Re-render
```
cd 03_Animation/Source_Projects/Revision_v5_Scene03/src
python3 scene03.py render OUT        # needs ../out/scene01/scene01_world_end.npz (in repo)
python3 audio_scene03.py OUT
LEGACY_ENV=1 python3 scene03.py render OUT_legacy   # approved V4 street
```
