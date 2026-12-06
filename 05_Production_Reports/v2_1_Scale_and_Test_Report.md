# v2.1 Scale Correction: scale system and five animation tests (2026-12-06)

**Status: waiting for your approval. Scene 1 and Scene 2 have NOT been re-rendered.** The 24-storey scale in the v2 report is superseded.

## Scale (provisional art direction, not canon)
Meruem 1.70 m, Beru 2.00 m, ground to top of skull. 64 art pixels = 1 m. Car 4.4 x 1.45 m, door 2.1 m, window 1.5 m, upper floor 3.2 m, streetlight 5.2 m, buildings 3 to 6 floors.
No official heights found: [gamerant](https://gamerant.com/hunter-x-hunter-every-characters-age-height-birthday/) lists Meruem's height as unknown (page only partly read); the [Solo Leveling Wiki: Ant King](https://solo-leveling.fandom.com/wiki/Ant_King) page states no number.

## Implemented (`03_Animation/Source_Projects/Revision_v2_1/src`)
- Rigs drawn natively at the new size (no bitmap shrinking); new street built at real dimensions.
- New joints: shoulder, wrist, Meruem head turn and eye direction; wing fold/unfold and brake; narrowing body turn.
- Whole-number camera zoom, speed-limited follow, declared cuts only.
- Contact solver aimed at the body surface; sparks last one frame after the hit-stop.
- Fixed a v2 bug: the "tight" attack spring lagged as much as the normal one, so limbs arrived late.
- v2 and original sources and renders are untouched.

## Tested (`python3 qc21.py ../../../Tests/v2_1`: 60 checks, 0 failed)
Drawn heights 1.70 m / 2.02 m, car 1.45 m; limb-to-target pixel overlap on all three hits; no camera jump inside a shot; constant tail segment length, tail above the street; planted feet 0.00 px drift; whole-number pixels in sampled frames; no fighter moves over 0.5 m in one frame; videos 1920x1080, 24 fps, no black frames.
Frame sheets and zoomed contact frames were inspected.

## Not verified
- Not watched in real time; motion quality is your call. The tests are silent.
- The checks prove pixels touch, not that a hit looks powerful or natural.
- Destruction, injuries, continuity and audio sync at the new scale are not built.

## Known limitations
- At true size (about 110 to 130 art px tall) Meruem reads slimmer than in Scene 1, and Beru's antennae thinner. Option: raise to 96 px per metre.
- Beru's two eyes merge or hide in 8 to 25 % of frames (turns, head tilt, hurt); never more than two.
- Body turns are a 2D narrow-and-flip, not a drawn three-quarter view.
- The tail strike is the existing over-the-top whip; it lands on the raised guard and upper chest.
- Test 4's close-up leaves Beru mostly out of frame.

## Next, after approval
Port Scene 2 choreography to this stage; rebuild Scene 1 from its video (its source does not exist).

Committed on branch `revision/v2-design-scale-animation`; not merged into main.
