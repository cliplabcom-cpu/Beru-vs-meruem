"""audio_scene03.py - Scene 3 soundtrack (v5), built from the cue log of the Scene 3 render (out/scene03_stats.json).
Reuses audio3's synth voices.  Differences from Scene 2's mix: the Rage Blast boom cue sits at a NEGATIVE time (it was fired ~1.3 s before the
Scene 3 cut) so its tail rings on across the join, and the music intensity curve starts where Scene 2's ended (0.8).
No voice acting exists: dialogue stays on-screen text.
  python3 audio_scene03.py OUT_DIR
"""
import sys, os
sys.dont_write_bytecode = True
import numpy as np
import audio3

_place = audio3.place


def place(buf, x, at_s, gain=1.0, pan=0.0):            # like audio3.place, but a sound that started before t=0 is cut, not dropped
    if at_s < 0:
        cut = int(-at_s * audio3.SR)
        if cut >= len(x):
            return
        x, at_s = x[cut:], 0.0
    _place(buf, x, at_s, gain, pan)


audio3.place = place
audio3.SCENES['scene03'] = dict(
    intensity=[(0, .8), (3, .55), (6, .38), (13, .35), (16, .55), (21, .8), (24, .85), (27, 1.0), (28.5, .6), (30, .4)],
    charge=1.1, key_cues={'wall', 'boom'})

if __name__ == '__main__':
    log, sync, pk = audio3.mix_scene('scene03', sys.argv[1])
    bad = [s for s in sync if not s['onset_within_1_frame'] and s['frame'] >= 0]
    print('scene03 events', len(log), 'peak', round(pk, 3), 'sync misses', len(bad), bad[:5])
