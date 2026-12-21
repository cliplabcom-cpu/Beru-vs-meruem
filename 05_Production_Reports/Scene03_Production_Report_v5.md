# Scene 3 - Production Report (v5, revision 2)

**STATUS: NOT APPROVED.** The full-motion review has not been done: I cannot play video, so I reviewed by automated checks and frame-by-frame stills only. Please watch `scene03_clean_audio.mp4` at normal speed (and the dialogue version separately) and send timestamped notes. Timestamped review: `Scene03_Visual_QA_Review_v5.md`.

Revision 2 replaces the first v5 build's videos in `out/scene03/`; the first build is still in git history (commit `d04ed17`). V3/V4 folders were not touched. Scenes 1-2 outputs are unchanged.

## How to read the checks in this report
- **Automated** = scripts (pixel overlap, audio onset, ffprobe, frame-difference scan, pixel-identity join test).
- **Stills** = I looked at individual frames and frame sheets (every frame around each attack).
- **Playback** = watching it move. **Not done.**

## What changed in revision 2 (details and timestamps in the QA review)
- Beru's recovery (0:03.7-0:08.6): failed first lift, trembling push, slip, rise; one-arm weight; severed forearm and torn wing preserved.
- Failed flight (0:10.3-0:11.8): laboured lopsided wing beats, lurch, stumbling drop.
- Parry / punch (0:18.3-0:20): deflection instead of pass-through, Meruem wind-up and step-in.
- Tail whip (0:20.8-0:22): new travelling-wave whip with coil, Scene 3 only (`WHIP2_FROM` in `src/anim.py`); Scenes 1-2 unchanged.
- Counter-rake (0:22.9-0:23.6): no more overlap with Meruem.
- Wall impact (0:26.5-0:29): faster throw, arched body, pin, slide; bigger hole/crack; plume and debris lowered so Beru stays visible.
- Camera: 14 hard cuts reduced to 4 (0:02.9, 0:13.0, 0:14.5, 0:16.0); no cuts during attacks.
- Bug fixed in this pass: sparsely keyed channels drifted from Scene 2's last key and altered Scene 2 frames; pinned at the join key (Meruem `tb/tc/shr_a/pro_a`, Beru `ft_a/ft_b/ca_a/ca_b`). Proven by join test below.
- Audio resynthesised from the new cue log: **61 events, 61/61 within one frame** (the earlier "6/6 checked" and "47 events" statements were wrong or stale; `scene03_audio_sync.json` is the reference).

## Not fixed / unknown
- Playback feel unverified (ease, weight, rhythm).
- Dialogue shots near-static; tail follow-through reads as a held arch for several frames; Meruem's about-turn at 0:20.7 is a facing flip; single-frame inverted flash on the final punch (0:27.0) is heavy; no voice acting; zoom changes remain hard cuts; Scene 1 beam scorch (46 px) untouched.

---
## Original report (sections below; superseded where they conflict with the above)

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
- Soundtrack regenerated from the cue log of THIS render: every impact sound lands on its contact frame (61/61 logged events checked).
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
- D. Contacts: every Scene 3 contact reports overlap > 0 px and gap 0 (claw on parry 169 px, punch 735, tail 212, rake 183, final punch 519).
- E. Animation reviewed visually frame by frame (see 5).
- V3/V4 determinism proven first (re-rendering unmodified V3 Scene 1 and V4 Scene 2 reproduces the committed worlds and frames bit-exactly), so the fixes could be tested safely.

## 4. Incomplete / known limits
- No voice performance (no speech tool here): dialogue is text only; roars are synth placeholders (none used in Scene 3).
- Camera zoom is whole-number only, so zoom changes are hard cuts (as in Scenes 1-2), not smooth pushes.
- No turnarounds: Beru has no side/back reference sheet; poses stay in the approved side-on rig.
- Final-wall shot reworked in revision 2 (see QA review).
- I cannot play video; review was by frame strips and stills, so timing "feel" (ease, weight) deserves your eyes in the edit.
- Beru's recovery after the landing leans on the existing `down`/`crouch` poses; there is no dedicated kneel pose.

## 5. Tests performed
- Join proof: Scene 3 is the same simulation as Scene 2, only frames 720-1439 are written. Legacy-street render vs approved V4 Scene 2 stills at out frames 100, 400, 640, 689, 700, 719: all pixel-identical. Track-level check: Meruem and Beru channels identical to Scene 2 for all 666 sim frames (found and fixed two drift bugs from channels keyed only sporadically).
- Transition strip 716-723: no camera jump, blast ring continues, nothing vanishes, last Scene 2 frame -> first Scene 3 frame differs only by the blast expanding.
- Frame scan of the final mp4: 720 frames, 0 blank frames; only large frame-to-frame jumps are planned camera cuts and white hit flashes.
- Contact overlap checks (above); wound persistence by construction (Beru severed forearm, torn wing, regrowth held at 50%; Meruem's poisoned arm limp throughout).
- Audio: onset-within-one-frame check on all 61 events, 0 misses; Rage Blast boom tail plays through the first ~1.3 s.
- Stills reviewed: fall/landing, slide, sit-up, failed flight, dialogue frames (full text visible, Beru's portrait has two eyes), walk, attack, parry/punch, tail hit, rake, wall impact, final standoff.

## 6. Was the full animation actually rendered and visually reviewed?
Yes: the full 720-frame render exists for both versions and both versions have audio; I reviewed ~400 stills in dense frame sheets (revision 2). I did not watch it in motion.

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
