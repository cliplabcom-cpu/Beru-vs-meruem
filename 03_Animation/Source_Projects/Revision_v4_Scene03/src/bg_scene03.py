"""
bg_scene03.py - Scene 3 background only (no characters): Scene 2's saved street, unchanged.

  python3 bg_scene03.py      (writes ../out/scene03/background/; run fx_scene03.py and audio_scene03.py first)
"""
import os, sys, subprocess
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..')
S2 = os.path.join(SRC, 'Revision_v4_Scene02')
sys.path.insert(0, os.path.join(S2, 'src'))
import numpy as np
import cv2
from stage21 import CW, CH
from world3 import World

SCENE = os.path.join(HERE, '..', 'out', 'scene03')
OUT = os.path.join(SCENE, 'background')
os.makedirs(OUT, exist_ok=True)

world = World(cars=(18.8,))                                     # same build as scene02.py
world.load(os.path.join(S2, 'out', 'scene02', 'scene02_world_end.npz'))
cv2.imwrite(os.path.join(OUT, 'scene03_street_full.png'), cv2.cvtColor(world.compose(0, 0, 0, CW, CH), cv2.COLOR_RGB2BGR))

# ---- check 1: every Scene 1 damage pixel is still there
s1 = np.load(os.path.join(SRC, 'Revision_v3', 'out', 'scene01', 'scene01_world_end.npz'))['D'][..., 3] > 0
kept = (world.D[..., 3] > 0)[s1].mean()
assert kept == 1.0, 'Scene 1 damage missing: %.4f kept' % kept


# ---- check 2: same street as Scene 2's last frame (differences = fighters, blast, loose particles)
def frames(path, fmt, w, h, extra=()):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, *extra, '-f', 'rawvideo', '-pix_fmt', fmt, '-'], stdout=subprocess.PIPE)
    size = w * h * len(fmt)                                     # rgb24 = 3 bytes, rgba = 4
    size = w * h * (4 if fmt == 'rgba' else 3)
    while True:
        b = p.stdout.read(size)
        if len(b) < size:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, -1)
    assert p.wait() == 0


up = lambda v: np.repeat(np.repeat(v, 2, 0), 2, 1)
last = next(frames(os.path.join(S2, 'out', 'scene02', 'scene02_clean.mp4'), 'rgb24', 1920, 1080, ('-vf', 'select=eq(n\\,719)', '-frames:v', '1')))
bg = up(world.compose(719, 100, 606, 960, 540))
diff = np.abs(bg.astype(np.int16) - last.astype(np.int16)).max(2) > 20
pair = np.vstack([last, bg])
cv2.imwrite(os.path.join(OUT, 'scene02_end_vs_scene03_background.png'), cv2.cvtColor(cv2.resize(pair, (960, 1080), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR))
quiet = np.r_[0:360]                                            # upper third: no fighters or blast there
quiet_match = 1 - diff[quiet].mean()
assert quiet_match > 0.98, 'background does not match Scene 2: %.3f' % quiet_match

# ---- first 4 s: street + carried blast ring + Scene 3 sound, camera pan continuing
tmp = os.path.join(OUT, 'scene03_background_preview.mp4')
enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-',
                        '-i', os.path.join(SCENE, 'scene03_audio_mix.wav'), '-t', '4', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
tail = frames(os.path.join(SCENE, 'fx', 'scene03_fx_blast_tail_1920x1080.mov'), 'rgba', 1920, 1080)
for k in range(96):
    x0 = int(round(100 - 0.8 * min(k + 1, 94)))                 # same pan the blast tail was built for
    v = up(world.compose(720 + k, x0, 606, 960, 540)).astype(np.float32)
    o = next(tail, None)
    if o is not None:
        a = o[..., 3:] / 255.0
        v = v * (1 - a) + o[..., :3] * a
    enc.stdin.write((v + 0.5).astype(np.uint8).tobytes())
enc.stdin.close()
assert enc.wait() == 0
print('Scene 1 damage kept %.1f%%; upper third matches Scene 2 last frame %.2f%%; whole frame %.1f%%' % (kept * 100, quiet_match * 100, (1 - diff.mean()) * 100))
