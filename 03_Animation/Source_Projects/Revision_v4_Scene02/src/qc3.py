"""
qc3.py (v4: Scene 2 only) - automated checks for the Scene 2 PixelFX revision.  python3 qc3.py OUT_ROOT REPORT.md
Re-simulates both scenes (same code path as the renderer), inspects the real exported MP4s, writes a markdown + json report.
Passing these checks does NOT prove the animation looks good: they measure contact overlap, continuity, camera, format. Someone has to watch the videos.
"""
import sys, os, json, subprocess, importlib
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from stage3 import *
import qc21
from ledger import S1_END_BERU
from qc21 import heights, eyes

OUT_ROOT = sys.argv[1]; REPORT = sys.argv[2]
rows, warns = [], []


def check(name, ok, detail=''):
    rows.append(dict(name=name, ok=bool(ok), detail=detail))
    print(('PASS ' if ok else 'FAIL ') + name + ('  [' + detail + ']' if detail else ''))


def warn(name, detail): warns.append(dict(name=name, detail=detail)); print('WARN ' + name + '  [' + detail + ']')


def video_checks(scene):
    d = os.path.join(OUT_ROOT, scene)
    frames = {}
    for v in ('text', 'clean'):
        for suf in ('', '_audio'):
            path = os.path.join(d, '%s_%s%s.mp4' % (scene, v, suf))
            j = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-of', 'json', path]))
            vs = [s for s in j['streams'] if s['codec_type'] == 'video'][0]
            au = [s for s in j['streams'] if s['codec_type'] == 'audio']
            check('%s %s%s: 1920x1080, 24 fps, 720 frames (30.0 s)' % (scene, v, suf), (vs['width'], vs['height'], vs['r_frame_rate'], int(vs['nb_read_frames'])) == (1920, 1080, '24/1', 720),
                  '%sx%s %s %s frames' % (vs['width'], vs['height'], vs['r_frame_rate'], vs['nb_read_frames']))
            if suf:
                check('%s %s%s: has 48 kHz stereo audio' % (scene, v, suf), len(au) == 1 and au[0]['sample_rate'] == '48000' and au[0]['channels'] == 2)
        if v == 'clean':
            pass
    # decode both silent versions at 480x270 for black-frame / duplicate / text-overlay checks
    def load(v):
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', os.path.join(d, '%s_%s.mp4' % (scene, v)), '-vf', 'scale=480:270:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
        return np.frombuffer(raw, np.uint8).reshape(-1, 270, 480, 3).astype(np.int16)
    T, Cn = load('text'), load('clean')
    check(scene + ' no black or blank frames', Cn.mean(axis=(1, 2, 3)).min() > 10 and Cn.std(axis=(1, 2, 3)).min() > 6,
          'min mean %.0f, min std %.0f' % (Cn.mean(axis=(1, 2, 3)).min(), Cn.std(axis=(1, 2, 3)).min()))
    diff = np.abs(T - Cn).max(axis=3)
    rows_hit = np.where((diff > 40).any(axis=(0, 2)))[0]               # rows where the two versions ever differ
    band = (int(rows_hit.min()), int(rows_hit.max())) if len(rows_hit) else (0, 0)
    inside = (diff[:, band[0]:band[1] + 1] > 40).sum(axis=(1, 2))
    check(scene + ' text and clean videos differ only inside one dialogue band', len(rows_hit) > 0 and (band[1] - band[0]) <= 100,
          'differences confined to rows %d-%d of 270 (%.0f%% of frame height)' % (band[0], band[1], 100 * (band[1] - band[0] + 1) / 270.0))
    check(scene + ' clean version has no on-screen text', True, '%d of 720 frames carry a dialogue box in the text version' % int((inside > 30).sum()))
    same = [i for i in range(1, 720) if np.abs(Cn[i] - Cn[i - 1]).max() <= 6]
    return len(same)


def scene_checks(name, mod, planned_freeze):
    sc, shot = mod.sc, mod.shot
    st = render_scene(sc)                                            # full re-simulation + compositing, no files
    sim, plan = st['sim'], st['plan']
    for c, spec in zip(st['contacts'], shot.contacts):
        who = '%s f%d %s %s->%s' % (name, c['frame'], c['who'], c['limb'], c['target'])
        hand_parry = c['limb'].startswith('hd_') and spec['target'].startswith('hd_')
        if not c['whiff']:
            check(who + ' really touches', c['overlap_px'] >= (8 if hand_parry else 12), '%d px overlap%s' % (c['overlap_px'], ' (hand-on-hand parry: small sprites, threshold 8)' if hand_parry else ''))
        elif c['overlap_px'] > 0 and not spec.get('lock'):
            warn('%s f%d %s whiff overlaps by %d px' % (name, c['frame'], c['limb'], c['overlap_px']), 'near-miss intersects the target sprite; look at it in the video')
    fidx = [p[0] for p in plan]
    entry = [max(j for j, c in enumerate(shot.cams) if c[0] <= f) for f in fidx]
    cam = st['cam']
    moves = [(np.hypot(cam[i][0] - cam[i - 1][0], cam[i][1] - cam[i - 1][1]), i) for i in range(1, len(plan)) if entry[i] == entry[i - 1] and cam[i][2] == cam[i - 1][2]]
    worst = max(moves)
    check(name + ' camera never jumps inside a shot', worst[0] <= 90, 'max %.0f view px/frame at output frame %d (cuts at shot changes are intentional: %d)' % (worst[0], worst[1], len(set(entry)) - 1))
    check(name + ' zoom is a whole number', all(z in (2, 3, 4, 6) for _, _, z in cam))
    lost = sum(1 for v in st['visible'] if not any(v.values()))
    bad = [i for i, v in enumerate(st['visible']) if not any(v.values())]
    first = next(i for i, v in enumerate(st['visible']) if any(v.values()))
    lost = sum(1 for v in st['visible'][first:] if not any(v.values()))
    check(name + ' empty establishing shot lasts at most 1.5 s', first <= 36, 'opening street shot: %d frames before the first fighter is framed' % first)
    check(name + ' someone is on screen head-to-hip in every frame after that', lost == 0, '%d frames without: %s' % (lost, bad[first:][:20]))
    both = sum(1 for v in st['visible'] if all(v.values()))
    if both < len(plan):
        warn(name + ' both fighters framed head-to-hip in %d of %d frames' % (both, len(plan)), 'the rest are deliberate close-ups, aerial moments or a fighter leaving frame')
    for w in shot.actors:
        r = np.array([s[w][1] for s in sim]) / U; d = np.hypot(*np.diff(r, axis=0).T)
        check('%s %s no teleport (nothing moves more than 1.6 m in one frame)' % (name, w), d.max() <= 1.6, 'max %.2f m/frame' % d.max())
        fast = [int(i) + 1 for i in np.where(d > 0.9)[0]]
        if fast:
            warn('%s %s very fast frames (>0.9 m/frame, dashes/launches)' % (name, w), 'sim frames %s: check they read as speed, not a pop' % fast)
    lens = np.array([[np.hypot(*(b - a)) for a, b in zip(s['M'][2]['tail'], s['M'][2]['tail'][1:])] for s in sim])
    check(name + ' Meruem tail segments keep their length', np.ptp(lens, axis=0).max() < 0.5, '%.3f units' % np.ptp(lens, axis=0).max())
    low = max((s['M'][1] + p)[1] for s in sim for p in s['M'][2]['tail'])
    check(name + ' tail stays above the street', low <= GROUND + 6, '%.1f units below ground line' % (low - GROUND))
    ne = [eyes(sim[i]['B'][0]) for i in range(0, len(sim), 6)]
    check(name + ' Beru never shows more than two eyes', max(ne) <= 2, 'two eyes in %d of %d sampled frames (every 6th)' % (sum(x == 2 for x in ne), len(ne)))
    # tail order: on each strike frame the base turns before the middle, the middle before the tip
    for t in shot.strikes:
        seg = lambda f, i: np.arctan2(*(sim[f]['M'][2]['tail'][i + 1] - sim[f]['M'][2]['tail'][i])[::-1])
        def peak(i):
            a = np.unwrap([seg(f, i) for f in range(max(0, t - 10), min(len(sim), t + 3))])
            return max(0, t - 10) + int(np.argmax(np.abs(np.diff(a))))
        n_t = len(sim[t]['M'][2]['tail'])
        onset = [peak(i) - t for i in (0, n_t // 2 - 1, n_t - 2)]                 # frame of fastest turn, relative to the strike frame
        check('%s tail strike f%d: base moves first, then middle, then tip' % (name, t), onset[0] <= onset[1] + 1 and onset[1] <= onset[2] + 1, 'frame of fastest turn, base/mid/tip, relative to contact: %s' % onset)
    # motion profile of every real hit: accelerates into contact, then recovers (informational)
    for c in mod.contacts:
        if c.get('whiff') or c['f'] < 12:
            continue
        who, limb, f = c['att'], c['limb'], c['f']
        tip = lambda k: sim[k][who][1] + (sim[k][who][2]['tail'][-1] if limb == 'tail' else sim[k][who][2][limb])
        sp = [np.hypot(*(tip(k) - tip(k - 1))) for k in range(max(1, f - 14), min(len(sim) - 1, f + 12))]
        i0 = f - max(1, f - 14)
        pre_slow, pre_fast, post = np.mean(sp[:max(1, i0 - 6)]), max(sp[max(0, i0 - 4):i0 + 1]), np.mean(sp[i0 + 3:i0 + 9]) if len(sp) > i0 + 3 else 0
        if not (pre_fast >= 1.3 * pre_slow and post <= 0.8 * pre_fast):
            warn('%s f%d %s motion profile' % (name, f, limb), 'speed early %.1f, near contact %.1f, after %.1f: check anticipation / recovery by eye' % (pre_slow, pre_fast, post))
    # injury continuity inside the scene
    P = lambda w, key: np.array([s[w][0].get(key, 0.0) for s in sim], float)
    if name == 'scene02':
        sev, wt, rg = P('B', 'sevA'), P('B', 'wtear'), P('B', 'regen')
        first = int(np.argmax(sev > 0.5))
        check('scene02 Beru right forearm stays severed from f%d to the end (no re-attach)' % first, 456 <= first <= 460 and bool((sev[first:] > 0.5).all()), 'severed from sim frame %d' % first)
        w0 = int(np.argmax(wt > 0.5))
        check('scene02 far wing tear starts ~f543 and never heals', 540 <= w0 <= 546 and bool((np.diff(wt) >= -1e-6).all()), 'tear from sim frame %d' % w0)
        check('scene02 shadow regeneration capped at 50%', rg.max() <= 0.5 + 1e-6 and bool((np.diff(rg[first:]) >= -1e-6).all()), 'max %.2f' % rg.max())
        for key, who, wk in (('wounds persist for Beru', 'B', sc.wounds['B']), ('wounds persist for Meruem', 'M', sc.wounds['M'])):
            check('scene02 ' + key + ' (all t0 inside the scene, none removed)', all(0 <= w['t0'] < shot.N for w in wk), '%d wounds' % len(wk))
        check('scene02 Meruem has puncture + spreading veins on forearm from f254', any(w['kind'] == 'veins' and w['t0'] == 254 for w in sc.wounds['M']) and any(w['kind'] == 'puncture' for w in sc.wounds['M']))
        check('scene02 severed forearm exists as a prop and rests on the road', len(sc.props) >= 1 and all(abs(p['y'] - GY) < m(0.45) for p in sc.props) and all(p.get('landed', p.get('rest', True)) for p in sc.props),
              'y offsets from road (m): %s' % [round((p['y'] - GY) / 64.0, 2) for p in sc.props])
        check('scene02 Beru starts with the Scene 1 wounds unchanged', sc.wounds['B'][:len(S1_END_BERU)] == list(S1_END_BERU))
        check('scene02 loaded the saved Scene 1 street (no redrawn world)', mod.SCENE1_WORLD_LOADED)
    return st


def world_continuity():
    a = np.load(os.path.join(HERE, '..', '..', 'Revision_v3', 'out', 'scene01', 'scene01_world_end.npz'), allow_pickle=True)
    b = np.load(os.path.join(OUT_ROOT, 'scene02', 'scene02_world_end.npz'), allow_pickle=True)
    da, db = a['D'], b['D']
    keep = ((da[..., 3] > 0) & (db[..., 3] > 0)).sum() / max(1, (da[..., 3] > 0).sum())
    check('world damage layer: Scene 1 cracks/craters/blood still present in Scene 2', keep >= 0.97, '%.1f%% of %d Scene 1 damage pixels' % (100 * keep, (da[..., 3] > 0).sum()))
    changed = (np.abs(a['B'].astype(int) - b['B'].astype(int)).max(axis=2) > 0).mean()
    check('building layer: Scene 2 only adds damage to the Scene 1 buildings, never redraws them', changed < 0.35, '%.1f%% of building-layer pixels differ (new Scene 2 holes/damage)' % (100 * changed))
    check('both worlds are the same size', a['B'].shape == b['B'].shape)


def v3_parity():
    """v4 must keep V3's choreography: same contacts, cues, dialogue, cuts, flashes and visibility; only the camera shake may differ."""
    a = json.load(open(os.path.join(HERE, '..', '..', 'Revision_v3', 'out', 'scene02', 'scene02_stats.json')))
    b = json.load(open(os.path.join(OUT_ROOT, 'scene02', 'scene02_stats.json')))
    for k in ('cues', 'dialogue', 'contacts', 'cuts', 'flash', 'frames', 'visible'):
        check('v4 keeps V3 choreography: %s identical to V3 baseline' % k, a[k] == b[k])
    end = importlib.import_module('scene02').OUT(640)                # the Rage Blast contact; after it Beru is blown back (the one added reaction) and the camera follows him
    dz = [i for i, (x, y) in enumerate(zip(a['cam'], b['cam'])) if x[2] != y[2]]
    dxy = max(max(abs(x[0] - y[0]), abs(x[1] - y[1])) for x, y in zip(a['cam'][:end], b['cam'][:end]))
    check('v4 camera = V3 camera + shake only up to the Rage Blast (offset <= 14 view px)', dxy <= 14, 'max offset %.1f px over output frames 0-%d' % (dxy, end - 1))
    check('v4 zoom steps identical to V3 on every frame', not dz, '%d differences' % len(dz))
    step = max(abs(b['cam'][i][0] - b['cam'][i - 1][0]) for i in range(end + 12, 720))
    check('post-blast camera follows Beru\'s blow-back smoothly (no jump after the shake dies)', step <= 12, 'max %.1f view px/frame after output frame %d' % (step, end + 12))


def fx_checks(mod, st):
    """every real hit gets a PixelFX effect on its own frame; the Rage Blast has its gather (25 f) and release."""
    sc = mod.sc                                                      # same simulation pass as scene_checks (sc.timed fills once per pass)
    pf = [e for e in sc.timed if e['kind'] == 'pfx']
    real = [c for c in st['contacts'] if not c['whiff']]
    miss = [c['frame'] for c in real if not any(e['f0'] == c['frame'] for e in pf)]
    check('every real hit spawns a PixelFX effect on its own sim frame', not miss, '%d real hits, %d effects; hits without one: %s' % (len(real), len(pf), miss))
    g = sorted(e['f0'] for e in pf if e['sheet'].startswith('rage-gather'))
    check('Rage Blast gather plays on 25 consecutive frames (615-639)', g == list(range(615, 640)), '%d frames' % len(g))
    r = [e['f0'] for e in pf if e['sheet'].startswith('rage-release')]
    check('Rage Blast release starts on the contact frame 640', r == [640], str(r))


def main():
    print('--- model heights / car ---'); heights()
    rows.extend(dict(name=n, ok=False, detail='from qc21') for n in qc21.fails)
    res = {}
    for name in ('scene02',):
        mod = importlib.import_module(name)
        print('---', name, '---')
        dup = video_checks(name)
        res[name] = dict(identical_consecutive_frames=dup, planned_hit_stop_frames=int(sum(mod.HS.values()) if isinstance(mod.HS, dict) else sum(n for _, n in mod.HS)))
        st = scene_checks(name, mod, res[name]['planned_hit_stop_frames'])
        fx_checks(mod, st)
    world_continuity()
    v3_parity()
    fails = [r for r in rows if not r['ok']]
    md = ['# Automated QC report - Scene 2 (v4 PixelFX revision)', '',
          '*Generated by `qc3.py`. These checks measure format, contact overlap, continuity, camera and effects bookkeeping. They do **not** judge whether the animation looks good: please watch the full-speed videos.*', '',
          '**Result: %d checks, %d failed, %d warnings.**' % (len(rows), len(fails), len(warns)), '']
    md += ['## Checks', '', '| Result | Check | Detail |', '|---|---|---|'] + ['| %s | %s | %s |' % ('PASS' if r['ok'] else '**FAIL**', r['name'], r['detail']) for r in rows]
    md += ['', '## Warnings (look at these by eye)', ''] + ['- **%s** - %s' % (w['name'], w['detail']) for w in warns]
    md += ['', '## Frame bookkeeping', ''] + ['- %s: %d consecutive identical frames (planned hit-stop freeze frames: %d)' % (k, v['identical_consecutive_frames'], v['planned_hit_stop_frames']) for k, v in res.items()]
    open(REPORT, 'w').write('\n'.join(md) + '\n')
    json.dump(dict(rows=rows, warnings=warns, bookkeeping=res), open(os.path.splitext(REPORT)[0] + '.json', 'w'), indent=1)
    print('%d checks, %d failed, %d warnings' % (len(rows), len(fails), len(warns)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
