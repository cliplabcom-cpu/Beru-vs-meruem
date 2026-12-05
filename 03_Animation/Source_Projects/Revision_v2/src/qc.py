"""
qc.py - measurable checks on the animation systems and (optionally) a rendered MP4.
  python qc.py                      -> system tests
  python qc.py video.mp4 [...]      -> also: stream specs, black / frozen frames, audio peak
These do NOT judge whether motion looks good. Someone has to watch the video for that.
"""
import json, math, subprocess, sys, os
sys.dont_write_bytecode = True
import numpy as np
from pixrig import *
from anim import Animator

fails = []


def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('  [' + detail + ']' if detail else ''))
    if not ok:
        fails.append(name)


def systems():
    # 1. planted feet do not slide while the body shifts weight
    a = Animator('B', 1)
    drift, prev = [], None
    for f in range(60):
        P = make_pose(BERU_DEF, x=500 + 4 * math.sin(f * 0.15), th_a=52, sh_a=110, th_b=100, sh_b=100)
        P = a.apply(P, f)
        root, o = solve_root(P, beru_fk, beru_ground_y)
        feet = [(root + o['an_a'])[0], (root + o['an_b'])[0]]
        if prev is not None and a.step is None:
            drift.append(max(abs(feet[0] - prev[0]), abs(feet[1] - prev[1])))
        prev = feet
    check('planted feet stay put during weight shift', max(drift) < 1.5, 'max drift %.2f px/frame' % max(drift))

    # 2. a walk produces alternating footfalls
    a = Animator('M', 2)
    falls = []
    for f in range(56):
        P = a.apply(make_pose(MERUEM_DEF, x=905 - 2.6 * f), f)
        falls += a.footfalls
    check('walking produces footfalls', len(falls) >= 4, '%d footfalls in 56 frames' % len(falls))

    # 3. tail: lengths constant, never under the floor, tip lags base, whip reaches its target
    a = Animator('M', 2)
    a.strikes = [(60, 0.0)]
    base, tip, lens, low, aim = [], [], [], -1e9, None
    for f in range(100):
        P = make_pose(MERUEM_DEF, x=700, f=1)
        root, o = solve_root(P, meruem_fk, meruem_ground_y)
        a.secondary(P, root, o, f)
        t = meruem_fk(P)['tail']
        lens.append([float(np.hypot(*(t[i + 1] - t[i]))) for i in range(len(t) - 1)])
        low = max(low, max((root + p)[1] for p in t))
        base.append(P['tail_ang'][0])
        tip.append(P['tail_ang'][-1])
        if f == 60:
            aim = P['tail_ang'][-1]
    err = np.max(np.abs(np.array(lens) - np.array(ML['tail'])))
    check('tail segments keep their length', err < 0.01, 'max error %.4f px' % err)
    check('tail never goes through the street', low <= GROUND + 5, 'lowest point y=%.1f, street=%d' % (low, GROUND))
    peak = lambda s: int(np.argmax(np.abs(np.diff(s[48:75])))) + 48
    check('tail base leads the tip in a whip', peak(base) < peak(tip), 'base fastest f%d, tip f%d' % (peak(base), peak(tip)))
    off = abs(((aim - 360) + 180) % 360 - 180)
    check('whip tip points at the target on the contact frame', off < 20, '%.0f deg off' % off)

    # 4. wings actually beat while airborne
    a = Animator('B', 1)
    ang = []
    for f in range(24):
        P = make_pose(BERU_DEF, g=0, y=300, x=500, wblur=0.9, wa=-112, wb=-128)
        root, o = solve_root(P, beru_fk, beru_ground_y)
        a.secondary(P, root, o, f)
        ang.append(P['wa_draw'])
    check('wings move on every airborne frame', min(abs(np.diff(ang))) > 5, 'min change %.0f deg' % min(abs(np.diff(ang))))

    # 5. exactly two arms, two wings, two antennae by construction; severing removes pixels
    full = render_beru(make_pose(BERU_DEF))[0].img[..., 3] > 0
    cut = render_beru(make_pose(BERU_DEF, sevA=1))[0].img[..., 3] > 0
    check('severed forearm stays visibly severed', full.sum() - cut.sum() > 150, '%d px removed' % (full.sum() - cut.sum()))


def travel():
    """Largest per-frame jump of each fighter over the whole scene (teleport check)."""
    import scene02 as S
    track = S.measure_contacts()
    roots = {'B': [], 'M': []}
    orig = S.apply_snaps

    def spy(c, f, rb, rm, pb, pm):
        rb2, rm2 = orig(c, f, rb, rm, pb, pm)
        roots['B'].append(rb2.copy())
        roots['M'].append(rm2.copy())
        return rb2, rm2
    S.apply_snaps = spy
    c = S.run(preview={S.TOTAL - 1}, outdir=os.environ.get('SCRATCH', '/tmp'), track=track)
    v = np.array(c.vis)                                   # [B whole, M whole, B in shot sideways, M in shot sideways]
    empty = [i for i in range(len(v)) if not v[i, 0] and not v[i, 1]]
    cut = [i for i in range(len(v)) if (v[i, 2] and not v[i, 0]) or (v[i, 3] and not v[i, 1])]
    check('every output frame shows at least one fighter head-to-hip', not empty, '%d bad, first %s' % (len(empty), empty[:12]))
    check('no fighter is cropped at top/bottom or hidden by dialogue', len(cut) <= 6, '%d frames, %s' % (len(cut), cut[:20]))
    for k, v in roots.items():
        d = np.hypot(*np.diff(np.array(v), axis=0).T)
        print('INFO %s per-frame travel: median %.1f px, 99th pct %.1f, max %.1f (sim f%d); frames over 80 px: %d'
              % (k, np.median(d), np.percentile(d, 99), d.max(), int(d.argmax()) + 1, int((d > 80).sum())))


def video(path):
    j = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-of', 'json', path]))
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    au = [s for s in j['streams'] if s['codec_type'] == 'audio']
    n = int(v['nb_read_frames'])
    check(os.path.basename(path) + ' is 1920x1080, 24 fps, 720 frames', (v['width'], v['height'], v['r_frame_rate'], n) == (1920, 1080, '24/1', 720),
          '%dx%d %s %d frames' % (v['width'], v['height'], v['r_frame_rate'], n))
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-vf', 'scale=320:180', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320).astype(np.int16)
    black = int((fr.mean(axis=(1, 2)) < 4).sum())
    check(os.path.basename(path) + ' has no black frames', black == 0, '%d black' % black)
    diff = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    run = best = 0
    for d in diff:
        run = run + 1 if d < 0.02 else 0
        best = max(best, run)
    check(os.path.basename(path) + ' never freezes for more than 10 frames', best <= 10, 'longest still run %d' % best)
    if au:
        pcm = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '2', '-ar', '44100', '-']), np.int16)
        peak = np.abs(pcm.astype(np.float32)).max() / 32767
        check(os.path.basename(path) + ' audio present, not clipped, 30 s', 0.2 < peak <= 1.0 and abs(len(pcm) / 2 / 44100 - 30) < 0.15,
              'peak %.2f, %.2f s' % (peak, len(pcm) / 2 / 44100))
    else:
        check(os.path.basename(path) + ' has an audio stream', False)


if __name__ == '__main__':
    systems()
    if len(sys.argv) > 1:
        travel()
        for p in sys.argv[1:]:
            video(p)
    print('%d check(s) failed' % len(fails))
    sys.exit(1 if fails else 0)
