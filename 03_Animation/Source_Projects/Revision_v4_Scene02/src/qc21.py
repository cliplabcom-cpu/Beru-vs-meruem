"""
Measurable checks for the v2.1 tests.  python3 qc21.py TESTDIR
They do NOT judge whether the motion looks good; someone has to watch the videos.
"""
import json, os, subprocess, sys, tempfile
sys.dont_write_bytecode = True
import numpy as np
import cv2
import pixrig
from pixrig import B_EYE, B_EYE_HI, GROUND
from stage21 import *
from tests21 import TESTS
from sheet21 import figure

fails = []


def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('  [' + detail + ']' if detail else ''))
    if not ok:
        fails.append(name)


def heights():
    antennae, pixrig.beru_antennae = pixrig.beru_antennae, lambda *a: None       # skull height, not antenna tip
    try:
        for who in 'MB':
            P, root = figure(who, 5)
            img = sprite(who, P, parts={'head', 'legs', 'torso'})
            top = np.nonzero(img[..., 3])[0].min() + place(img, root)[1]
            h = (GY - top) / PPM
            check('%s drawn height %.2f m' % (who, HEIGHT[who]), abs(h - HEIGHT[who]) <= 0.05, 'measured %.2f m' % h)
    finally:
        pixrig.beru_antennae = antennae
    img = np.zeros((CH, CW, 3), np.uint8)
    car(img, m(2), GY)
    ys = np.nonzero(img.any(axis=2))[0]
    check('car about 1.45 m tall, standing on the street', abs((GY - ys.min()) / PPM - 1.45) <= 0.05 and abs(ys.max() - GY) <= 1,
          '%.2f m' % ((GY - ys.min()) / PPM))


def eyes(P):
    img = sprite('B', P, parts={'head'})
    mask = np.isin((img[..., :3].astype(np.int32) * [65536, 256, 1]).sum(2),
                   [c[0] * 65536 + c[1] * 256 + c[2] for c in (B_EYE, B_EYE_HI)]) & (img[..., 3] > 0)
    return cv2.connectedComponents(mask.astype(np.uint8), connectivity=8)[0] - 1


def blocky(img, z, top):
    a = img[top:]
    a = a[:a.shape[0] // z * z]
    return np.array_equal(a, np.repeat(np.repeat(a[::z, ::z], z, 0), z, 1))


def shots(testdir):
    still = tempfile.mkdtemp()
    for key, make in TESTS.items():
        shot = make()
        st = render_shot(shot, stills={1, shot.N // 2}, still_dir=still)
        sim, plan = st['sim'], st['plan']
        for c in st['contacts']:
            check('%s f%d %s %s really touches' % (key, c['frame'], c['who'], c['limb']), c['overlap_px'] >= 12,
                  '%d px overlap' % c['overlap_px'])
        entry = [max(j for j, c in enumerate(shot.cams) if c[0] <= f) for f in plan]
        moves = [np.hypot(st['cam'][i][0] - st['cam'][i - 1][0], st['cam'][i][1] - st['cam'][i - 1][1])
                 for i in range(1, len(plan)) if entry[i] == entry[i - 1] and plan[i] != plan[i - 1]]
        check(key + ' camera never jumps inside a shot', max(moves) <= Camera.LIMIT * 1.5, 'max %.0f px/frame' % max(moves))
        check(key + ' zoom is a whole number', all(z in (2, 3, 4, 6) for _, _, z in st['cam']))
        lost = sum(1 for i, v in enumerate(st['visible']) if not any(v.values()))
        check(key + ' someone is on screen head-to-hip', lost == 0, '%d frames without' % lost)
        for w in shot.actors:
            r = np.array([s[w][1] for s in sim]) / U
            d = np.hypot(*np.diff(r, axis=0).T)
            check('%s %s no teleport' % (key, w), d.max() <= 0.5, 'max %.2f m/frame' % d.max())
        if 'M' in shot.actors:
            lens = np.array([[np.hypot(*(b - a)) for a, b in zip(s['M'][2]['tail'], s['M'][2]['tail'][1:])] for s in sim])
            check(key + ' tail segments keep their length', np.ptp(lens, axis=0).max() < 0.5, '%.3f units' % np.ptp(lens, axis=0).max())
            low = max((s['M'][1] + p)[1] for s in sim for p in s['M'][2]['tail'])
            check(key + ' tail stays above the street', low <= GROUND + 6, '%.1f units below ground line' % (low - GROUND))
        if 'B' in shot.actors:
            n = [eyes(s['B'][0]) for s in sim]
            check(key + ' Beru never shows more than two eyes', max(n) <= 2, 'two eyes in %d of %d frames' % (sum(x == 2 for x in n), len(n)))
    for f in sorted(os.listdir(still)):                       # every screen pixel block is one art pixel (label excluded)
        img = cv2.imread(os.path.join(still, f))[60:]
        z = next((z for z in (6, 4, 3, 2) if blocky(img, z, (-60) % z)), None)
        check(f + ' crisp whole-number pixels', z is not None, 'zoom %s' % z)
    # standing still: feet must not slide
    shot = TESTS['T3']()
    sim = shot.simulate()
    for w in 'MB':
        feet = np.array([[(s[w][1] + s[w][2][k])[0] for k in ('an_a', 'an_b')] for s in sim[:24]]) * PPM / U
        drift = np.abs(np.diff(feet, axis=0)).max()
        check('%s planted feet do not slide while standing' % w, drift <= 1.0, '%.2f px/frame' % drift)
    for key in TESTS:
        path = os.path.join(testdir, TESTS[key]().name + '.mp4')
        j = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-of', 'json', path]))
        v = j['streams'][0]
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-vf', 'scale=160:90', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'])
        fr = np.frombuffer(raw, np.uint8).reshape(-1, 90, 160)
        check(key + ' video 1920x1080 24 fps, no black frames',
              (v['width'], v['height'], v['r_frame_rate']) == (1920, 1080, '24/1') and fr.mean(axis=(1, 2)).min() > 4,
              '%d frames, %.1f s' % (len(fr), len(fr) / 24))


if __name__ == '__main__':
    heights()
    shots(sys.argv[1])
    print('%d check(s) failed' % len(fails))
    sys.exit(1 if fails else 0)
