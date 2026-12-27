# Scene 4 V7: production report (integration stage)

**Scene 4 is not finished.** The environment is integrated end to end. Character animation does not exist.

| Status | Items |
|---|---|
| Completed | Continuous 32 s environment preview; sections 1-7 environment damage and box blocking (new); balcony tear, window break, drop and catch blocking (new); sound timing sheet and temporary track; Scene 3 join image |
| Tested (scripts and stills) | Car and collapse unchanged from V6; cuts; join; silhouette masks against Car A; shopfront frames; collapse floor timing and rubble limit |
| Passed (stated check only) | Car path identical to V6; collapse identical to V6; all chunks land; rubble stays inside B2 |
| Needs revision | Slide pose and path (S4-02, S4-03); chunk landing snaps (S4-05) |
| Blocked | Beru and Meruem animation, and every judgement that depends on it. I do not draw, pose or composite these characters. |
| Awaiting approval | S4-05, S4-06, S4-07 changes; new balcony-to-catch staging; heights 2.00 / 1.70 m; Scene 3; storyboard V2.1 |
| Not done | Full-speed viewing and listening; final sound, music, voices; PixelFX effect sheets (contact points are plain star markers) |

Car A: unchanged and still the reference. Car B: not used. Five-storey collapse: kept in full.

## Decisions needed from you
1. Soften the wreck facets? (before/after image supplied)
2. May I change the chunk landing in the collapse (S4-05), in a new revision?
3. Are 2.00 m and 1.70 m approved?
4. Who draws the character poses?

## Files
- `videos/`: full preview (silent and with temporary audio), shopfront, shopfront half speed, collapse
- `images/`: overview, shopfront and collapse frame sheets; Scene 3 join; dust fix; facet option
- `reports/`: this report, integration QA (with collision, shopfront, collapse and sound sections), issue register, sound timing CSV
- `audio/`: temporary track
- `src/`: `scene4_full.py` (renderer), `silhouettes.py`, `verify_full.py`, `audio_full.py`, `facet_option.py`

Rebuild: run `Revision_v6_Scene04/src/scene3_end.py`, then `scene4_full.py`, `verify_full.py`, `silhouettes.py`, `audio_full.py`, `facet_option.py`. Renders go to `out/`. Scenes 1-3 and V6 source are only read.
