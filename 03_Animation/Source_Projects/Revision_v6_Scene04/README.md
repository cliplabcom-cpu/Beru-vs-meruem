# Revision v6: Scene 4 environment and collision (for director review, not approved)

No character animation: fighters in the videos are labelled rectangles. Car A is the approved trajectory.

| Folder | Contents |
|---|---|
| `videos/` | Car collision, shopfront and collapse previews (`*_sound` has temporary audio) |
| `audio/` | Temporary synthesized audio (WAV) |
| `images/` | Frame sheets and the Scene 3 end-state comparison |
| `layers/` | Transparent shopfront and car layers (PNG) |
| `reports/` | QA report, risk list and measured checks |
| `src/` | Scripts |

Rebuild from this folder (needs Python with numpy and OpenCV, and ffmpeg). Output goes to `out/`, which is not committed:
`python3 -I src/scene3_end.py`, then `src/env4.py`, then `src/audio4.py`. `src/verify_scene3.py` compares the start state with Scene 3.
