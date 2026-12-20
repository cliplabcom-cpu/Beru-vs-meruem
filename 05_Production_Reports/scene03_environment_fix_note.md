# Crater and scorch fix (needed in Scenes 1-2 before Scene 3 can use corrected damage)

Status: **not applied.** V3 and V4 are untouched. Applying it means re-rendering Scenes 1 and 2 from their own code, which draws the fighters, so it is for the animator or whoever owns those renders.

## Fault 1: craters land at the far left
`World.crater(x, r_m, depth)` in `Revision_v4_Scene02/src/world3.py` expects `x` in **pixels** and `r_m` in metres. Callers pass `x / 64.0` (metres), so every crater is drawn about 10 px from the left edge instead of under the hit.

Call sites to change (drop the `/ 64.0`):
- `Revision_v4_Scene02/src/scene02.py`: `launch` (~line 302), the wall hit (~321), the road slam (~346), `boom` (~399)
- `Revision_v3/src/scene01.py` ~271 and `Revision_v3/src/scene02.py` ~271, 290, 314, 365 (same fault)

Change: `c.world.crater(x / 64.0, r, d)` -> `c.world.crater(x, r, d)`.

## Fault 2: the blast scorch hangs in mid-air
In `boom`, `c.world.scorch(p[0], p[1], 14)` uses the aura's height, so the mark sits over a shop window. Put it on the road under the blast: use `GY` for y (as the crater does) instead of `p[1]`. The crater and crack in `boom` use `p[0]` as well, so they follow the first fix.

## Effect on Scene 3
Scene 3's background is taken from Scene 2's saved street, so it keeps both faults until the scenes are re-rendered and `scene02_world_end.npz` is regenerated. Then rerun `Revision_v4_Scene03/src/bg_scene03.py`. Its check that the upper third matches Scene 2's last frame should still pass; the road strip will differ, as intended.

## Why nothing was done here
Crater positions depend on where each fighter was at each hit, so they can only be recomputed by running the full Scene 1-2 simulation.
