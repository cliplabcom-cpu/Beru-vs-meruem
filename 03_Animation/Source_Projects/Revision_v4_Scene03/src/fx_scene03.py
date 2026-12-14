"""
fx_scene03.py - Scene 3 effects only (no characters), as transparent layers, reusing V4's committed PixelFX sheets.

  1. blast_tail: Scene 2's Rage Blast ring carried on from its last frame, full 1920x1080, already placed.
  2. impact clips + timing list: the animator places each clip's pivot on the contact point.

  python3 fx_scene03.py          (writes ../out/scene03/fx/)
"""
import os, sys, json, csv, subprocess
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
S2 = os.path.join(HERE, '..', '..', 'Revision_v4_Scene02')
sys.path.insert(0, os.path.join(S2, 'src'))
import numpy as np
import cv2
from fx4 import sheet

SCENE = os.path.join(HERE, '..', 'out', 'scene03')
OUT = os.path.join(SCENE, 'fx')
CAM_X0, CAM_Y0, Z, PAN = 100, 606, 2, 0.8          # Scene 2's last camera: top-left, zoom, leftward drift per frame
os.makedirs(OUT, exist_ok=True)


def mov(name, frames):
    """lossless video with alpha, 24 fps; frames are RGBA at native pixel size, scaled by whole pixels"""
    h, w = frames[0].shape[:2]
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (w * Z, h * Z),
                          '-r', '24', '-i', '-', '-c:v', 'qtrle', os.path.join(OUT, name)], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(np.repeat(np.repeat(f, Z, 0), Z, 1).tobytes())
    p.stdin.close()
    assert p.wait() == 0


def paste(canvas, img, x, y):
    h, w = canvas.shape[:2]
    xs, ys, xe, ye = max(0, x), max(0, y), min(w, x + img.shape[1]), min(h, y + img.shape[0])
    if xe > xs and ye > ys:
        canvas[ys:ye, xs:xe] = img[ys - y:ye - y, xs - x:xe - x]


# ---- find where the ring sat by matching Scene 2's last video frame
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(S2, 'out', 'scene02', 'scene02_clean.mp4'), '-vf', 'select=eq(n\\,719)',
                      '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
last = np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3)[::Z, ::Z].astype(np.int16)
blast = sheet('rage-release__aura')
img, piv_x = blast.frame(int(25 * 1.25 * 0.5))        # V4: age 25 sim frames on the last frame, rate 0.5


def err(wx, wy):
    """share of the ring's solid pixels that do NOT match the video there"""
    c = np.zeros((540, 960, 4), np.uint8)
    paste(c, img, wx - CAM_X0 - piv_x, wy - CAM_Y0 - blast.pivot[1])
    m = c[..., 3] > 250
    return float((np.abs(c[..., :3].astype(np.int16)[m] - last[m]).max(1) > 20).mean()) if m.sum() > 500 else 1.0


X, Y = range(570, 641), range(940, 1101)
best, bx, by = min((err(x, y), x, y) for x in X for y in Y)
assert X[0] < bx < X[-1] and Y[0] < by < Y[-1], 'best match is on the edge of the search area'
assert best < 0.2, 'ring does not line up with Scene 2 last frame (%.0f%% of pixels differ)' % (best * 100)

tail = []
for k in range(120 - 26):                             # sim age 26..119, where V4 ends the effect
    f, px = blast.frame(int((26 + k) * 1.25 * 0.5))
    c = np.zeros((540, 960, 4), np.uint8)
    paste(c, f, bx - int(round(CAM_X0 - PAN * (k + 1))) - px, by - CAM_Y0 - blast.pivot[1])
    c[..., 3] = (c[..., 3] * min(1.0, (93 - k) / 24)).astype(np.uint8)    # fade the last second so the smoke does not pop off
    tail.append(c)
assert not tail[-1][..., 3].any(), 'blast tail must end empty'
mov('scene03_fx_blast_tail_1920x1080.mov', tail)

# ---- impacts: same contact->effect mapping and colours as Scene 2 (claw -> hit-spark, tail -> crit-hit, punch/grip -> blunt-hit)
IMPACTS = {'body lands': 'heavy-landing__dust', 'drops back': 'heavy-landing__dust', 'claw rake, mostly slipped': 'hit-spark__beru',
           'tail hit on arm': 'crit-hit__mer', 'grip': 'blunt-hit__dust', 'claw rake on torso': 'hit-spark__beru',
           'strike': 'blunt-hit__dust', 'into wall': 'ground-slam__dust'}
cues = [c for c in json.load(open(os.path.join(SCENE, 'scene03_audio_cues.json'))) if c['sound'] in IMPACTS]
assert len(cues) == len(IMPACTS), 'timing list and sound cues disagree'
rows = []
for c in cues:
    name = IMPACTS[c['sound']]
    sh = sheet(name)
    n = int(np.ceil(sh.n / 1.25))                     # 30 fps sheet on a 24 fps timeline, as V4 plays it
    rows.append(dict(frame=c['frame'], time_s=c['time_s'], action=c['sound'], clip=name + '.mov', length_frames=n,
                     pivot_x=sh.pivot[0] * Z, pivot_y=sh.pivot[1] * Z))
for name in set(IMPACTS.values()):
    sh = sheet(name)
    mov(name + '.mov', [np.ascontiguousarray(sh.frame(int(a * 1.25))[0]) for a in range(int(np.ceil(sh.n / 1.25)))])
with open(os.path.join(OUT, 'scene03_fx_timing.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print('ring at world (%d, %d), %.1f%% of ring pixels differ; blast tail %d frames; %d impacts' % (bx, by, best * 100, len(tail), len(rows)))
