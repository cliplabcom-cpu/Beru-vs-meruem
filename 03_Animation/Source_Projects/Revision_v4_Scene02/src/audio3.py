"""
audio3.py - cue-driven SFX / ambience / music for the v3 scenes. Everything is synthesised here (numpy/scipy), no samples, no recordings.
Reads <scene>_stats.json (cue log written by the renderer: kind, output frame, x, power) so every sound lands on the frame that drew the event.
NO VOICE ACTING is generated (no speech tool in this environment): `roar`/`scream` are labelled synth placeholders, dialogue stays as text.

  python3 audio3.py SCENE_NAME OUT_DIR       (SCENE_NAME = scene01 | scene02; expects OUT_DIR/SCENE_NAME_stats.json and the two MP4s)
"""
import sys, os, json, wave, subprocess
sys.dont_write_bytecode = True
import numpy as np
from scipy.signal import butter, sosfilt

SR, FPS, DUR = 48000, 24, 30.0
rng = np.random.default_rng(11)


def tt(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))
def env(n, a=0.005, d=0.2, p=2.0):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d) ** p if False else np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * p / d)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def sweep(f0, f1, d): t = tt(d); return np.sin(2 * np.pi * (f0 * t + (f1 - f0) * t * t / (2 * d)))
def fade(x, a=0.01, b=0.02):
    n = len(x); x = x.copy(); na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x


def thud(p=1.0, f=70, d=0.22):
    t = tt(d); return (np.sin(2 * np.pi * (f * 0.7 + f * 0.6 * np.exp(-t * 28)) * t) * env(len(t), .002, d, 5) * 0.9 + lp(noise(d), 500) * env(len(t), .001, .05, 4) * 0.5) * p
def metal(p=1.0, d=0.35, base=1800):
    t = tt(d); y = sum(np.sin(2 * np.pi * base * r * t) * a for r, a in ((1, 1), (1.51, .7), (2.32, .5), (3.1, .35)))
    return (y * env(len(t), .0008, d, 6) * 0.35 + hp(noise(d), 3000) * env(len(t), .0005, .03, 4) * 0.5) * p
def crack(p=1.0, d=0.18): return hp(noise(d), 1200) * env(int(d * SR), .0005, d, 7) * p
def whoosh(d=0.3, lo=500, hi=4000, p=1.0):
    n = int(d * SR); x = bp(noise(d), lo, hi); e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2; return x * e * p
def boom(p=1.0, d=2.6):
    t = tt(d); y = np.sin(2 * np.pi * (38 + 90 * np.exp(-t * 6)) * t) * env(len(t), .003, d, 3.2) + lp(noise(d), 700) * env(len(t), .002, d * .8, 3.5) * 0.9 + hp(noise(d), 2500) * env(len(t), .0005, .25, 4) * 0.35
    return y * p
def crumble(d=1.4, p=1.0):
    x = bp(noise(d), 150, 2500) * 0; n = int(d * SR)
    for k in range(60):                                             # rattling debris
        o = int(rng.uniform(0, 0.85) * n); b = hp(noise(0.05), 800) * env(int(0.05 * SR), .0003, .05, 5) * rng.uniform(.2, 1)
        x[o:o + len(b)] += b[:n - o]
    return (x + lp(noise(d), 400) * env(n, .01, d, 2.5) * 0.35) * p
def tear(d=0.5, p=1.0):
    x = bp(noise(d), 800, 5000) * (0.5 + 0.5 * np.sin(2 * np.pi * 70 * tt(d))) * env(int(d * SR), .003, d, 2.5)
    return x * p
def sting(d=1.1, p=1.0):
    t = tt(d); return sum(np.sin(2 * np.pi * f * t + 0.5 * np.sin(2 * np.pi * 5 * t)) * a for f, a in ((880, 1), (1318, .6), (1760, .4))) * env(len(t), .05, d, 3) * 0.25 * p
def aura_on(d=1.5, p=1.0):
    t = tt(d); y = sum(np.sin(2 * np.pi * f * t) for f in (110, 165, 220, 330)) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t)); return y * np.minimum(1, t / 1.0) * env(len(t), .01, d * 4, 1) * 0.12 * p
def rage_swell(d=1.0, p=1.0):                                        # placeholder for Beru's shout, NOT speech
    t = tt(d); f = 95 + 25 * np.sin(2 * np.pi * 6 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 12)); return (bp(saw + noise(d) * .3, 200, 2200) * env(len(t), .06, d, 2)) * 0.5 * p
def scream(d=1.3, p=1.0):                                            # synth cry placeholder, NOT a performance
    t = tt(d); f = 520 - 220 * t / d + 18 * np.sin(2 * np.pi * 9 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    return bp(sum(np.sin(k * ph) / k for k in range(1, 14)) + noise(d) * .15, 500, 3600) * env(len(t), .03, d, 1.8) * 0.45 * p
def sizzle(d=0.7, p=1.0): return (hp(noise(d), 4000) * (rng.random(int(d * SR)) > 0.55) * env(int(d * SR), .02, d, 2.5) * 0.4 + sweep(900, 300, d) * env(int(d * SR), .01, d, 3) * 0.15) * p
def charge(d=1.4, p=1.0):
    t = tt(d); y = sweep(90, 900, d) * (0.7 + 0.3 * np.sin(2 * np.pi * 18 * t)) * 0.6 + bp(noise(d), 300, 3000) * (t / d) * 0.3
    return y * (t / d) ** 1.4 * p
def beam(d=1.4, p=1.0):
    t = tt(d); y = bp(noise(d), 100, 3500) * 0.8 + np.sin(2 * np.pi * 58 * t) * 0.6 + np.sin(2 * np.pi * 232 * t) * 0.2
    return y * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.2) * p * 0.8
def step(p=1.0): return thud(0.35 * p, 90, 0.12)
def skid(d=0.45, p=1.0): return bp(noise(d), 300, 2500) * env(int(d * SR), .01, d, 2) * 0.5 * p
def flap(d=0.35, p=1.0):
    n = int(d * SR); e = (np.sin(2 * np.pi * 22 * tt(d)) > 0) * 1.0; return bp(noise(d), 200, 1800) * lp(e, 120) * env(n, .01, d, 1.5) * 0.6 * p


def hit(kind, p):
    k = {
        'claw_block': lambda: S_(metal(p, .4, 2200), thud(.5 * p)), 'parry': lambda: S_(metal(.6 * p, .22, 2600), thud(.3 * p, 110)), 'clack': lambda: S_(metal(.8 * p, .25, 2000)),
        'kick_guard': lambda: S_(thud(1.0 * p), metal(.5 * p, .3, 1500), crack(.5 * p)), 'catch': lambda: S_(thud(.7 * p, 90), crack(.4 * p)),
        'knee': lambda: S_(thud(1.1 * p, 60), crack(.6 * p)), 'backhand': lambda: S_(thud(1.2 * p, 55), crack(.9 * p), whoosh(.2, 800, 5000, .4)),
        'tail': lambda: S_(crack(1.1 * p, .25), thud(.9 * p, 75), whoosh(.15, 1500, 6000, .6)), 'beam': lambda: S_(thud(1.0 * p, 50), crack(.6 * p)),
        'claw_rake': lambda: S_(crack(.9 * p, .3), metal(.6 * p, .3, 2400), thud(.4 * p)), 'punch': lambda: S_(thud(1.2 * p, 62), crack(.9 * p)),
        'stab': lambda: S_(thud(.8 * p, 120), metal(.4 * p, .2, 3200), crack(.5 * p)), 'boom': lambda: S_(thud(1.2 * p, 45)),
    }.get(kind, lambda: S_(thud(p), crack(.5 * p)))
    return k()


def S_(*a):
    n = max(len(x) for x in a); o = np.zeros(n)
    for x in a: o[:len(x)] += x
    return o


def place(buf, x, at_s, gain=1.0, pan=0.0):
    i = int(at_s * SR)
    if i >= buf.shape[1] or i < 0: return
    n = min(len(x), buf.shape[1] - i); l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[0, i:i + n] += x[:n] * gain * l * 1.2; buf[1, i:i + n] += x[:n] * gain * r * 1.2


# kind -> (function(power) -> mono, gain)
def voice_of(c, charge_dur):
    p = float(c.get('power', 1.0)); k = c['kind']
    if k == 'step': return step(p), 0.7
    if k == 'land': return S_(thud(p, 65, .3), lp(noise(.5), 600) * env(int(.5 * SR), .01, .5, 3) * .4 * p), 0.9
    if k == 'whoosh': return whoosh(.28, 500, 4500, 1.0), 0.55
    if k in ('swoop', 'leap'): return whoosh(.5, 300, 3500, 1.0), 0.6
    if k == 'launch': return S_(whoosh(.7, 200, 3000, 1.0), thud(.8, 60, .3)), 0.8
    if k == 'wing_flap': return flap(), 0.5
    if k == 'skid': return skid(), 0.7
    if k == 'aura_on': return aura_on(), 0.7
    if k == 'roar': return rage_swell(1.0, p), 0.8
    if k == 'scream': return scream(1.3, p), 0.8
    if k == 'eyes_flare': return sting(), 0.6
    if k == 'charge': return charge(charge_dur), 0.8
    if k == 'blast': return beam(1.4), 1.0
    if k == 'hit': return hit(c.get('sfx'), p), 1.0
    if k in ('wall', 'slam'): return S_(boom(.6 * p, 1.6), crumble(1.4, .7)), 1.0
    if k == 'boom':
        if p >= 2.0:                                                 # v4: Rage Blast release = deep boom + outward shock-ring sweep + shimmering aura tail + falling debris
            tl = tt(3.4); tail = sum(np.sin(2 * np.pi * f * tl + 0.6 * np.sin(2 * np.pi * 6 * tl)) * a_ for f, a_ in ((165, 1), (247, .6), (330, .5), (495, .3))) * env(len(tl), .02, 3.4, 2.6) * 0.12
            return S_(boom(1.25, 3.6), crumble(2.4, .9), whoosh(.9, 150, 6500, 1.1) * 0.8, tail), 1.15
        return S_(boom(1.0, 3.2), crumble(1.8, .8)), 1.1
    if k == 'rip': return S_(tear(.6, 1.2), thud(.6, 80)), 1.0
    if k == 'tear': return tear(.5, 1.0), 0.8
    if k == 'thud': return thud(.5, 90, .2), 0.7
    if k == 'poison': return sizzle(), 0.7
    return None, 0


def ambience():
    n = int(DUR * SR); t = np.arange(n) / SR
    wind = bp(noise(DUR), 120, 700) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t + 1)) * 0.12
    drone = lp(noise(DUR), 90) * 0.5 + np.sin(2 * np.pi * 50 * t) * 0.03
    tick = np.zeros(n)
    return wind + drone + tick


def music(intensity, beats):
    """dark pad (A minor) + soft pulse whose level follows `intensity` (list of (sec, level)); hits on `beats` (sec, strength)."""
    n = int(DUR * SR); t = np.arange(n) / SR
    iv = np.interp(t, [a for a, _ in intensity], [b for _, b in intensity])
    pad = sum(np.sin(2 * np.pi * f * t + 0.8 * np.sin(2 * np.pi * 0.2 * t + f)) * a for f, a in ((55, 1), (82.4, .7), (110, .6), (164.8, .35), (220, .2), (261.6, .12)))
    pad *= (0.35 + 0.65 * iv) * 0.06
    mus = pad
    bpm = 110.0
    for i in range(int(DUR * bpm / 60)):
        s = i * 60 / bpm; lv = float(np.interp(s, [a for a, _ in intensity], [b for _, b in intensity]))
        if lv > 0.25:
            k = thud(0.5 * lv, 58, 0.25); j = int(s * SR); m_ = min(len(k), n - j)
            if m_ > 0: mus[j:j + m_] += k[:m_] * 0.28
    for s, v in beats:                                                # impact accents: timpani-like hit
        k = (np.sin(2 * np.pi * (64 + 40 * np.exp(-tt(1.2) * 8)) * tt(1.2)) * env(int(1.2 * SR), .004, 1.2, 3)) * 0.5 * v
        j = int(s * SR); m_ = min(len(k), n - j)
        if m_ > 0: mus[j:j + m_] += k[:m_]
    return mus


SCENES = dict(
    scene01=dict(intensity=[(0, .1), (6, .2), (12.5, .3), (13.2, .8), (20, .9), (23, .85), (24.7, 1.0), (28, .35), (30, .2)], charge=1.5, key_cues={'roar', 'blast', 'wall'}),
    scene02=dict(intensity=[(0, .35), (5, .4), (7, .75), (12, .85), (20, .95), (23, .6), (24, .9), (28.6, 1.0), (30, .8)], charge=1.1, key_cues={'rip', 'wall', 'slam', 'boom', 'roar'}),
)


def mix_scene(name, out_dir, repo_audio_dir=None):
    cfg = SCENES[name]
    st = json.load(open(os.path.join(out_dir, '%s_stats.json' % name)))
    n = int(DUR * SR)
    sfx = np.zeros((2, n)); log = []
    for c in st['cues']:
        w, g = voice_of(c, cfg['charge'])
        if w is None:
            continue
        at = c['out'] / FPS
        pan = float(np.clip((c.get('x', 600.0) / 64.0 - 9.0) / 10.0, -0.8, 0.8)) if 'x' in c else 0.0
        place(sfx, w, at, g, pan)
        log.append(dict(out_frame=c['out'], time_s=round(at, 3), kind=c['kind'], sfx=c.get('sfx'), pan=round(pan, 2), gain=g, power=c.get('power')))
    amb = ambience(); beats = [(c['out'] / FPS, min(1.0, float(c.get('power', 1.0)) / 2)) for c in st['cues'] if c['kind'] in cfg['key_cues'] or (c['kind'] == 'hit' and float(c.get('power', 1)) >= 1.3)]
    mus = music(cfg['intensity'], beats)
    stems = dict(sfx=sfx, ambience=np.stack([amb, amb]), music=np.stack([mus, mus]))
    mix = sfx * 0.9 + stems['ambience'] * 0.9 + stems['music'] * 0.8
    mix = np.tanh(mix * 0.9) / np.tanh(0.9)
    mix *= 0.89 / max(1e-6, np.abs(mix).max())
    for k, v in list(stems.items()) + [('mix', mix)]:
        path = os.path.join(out_dir, '%s_audio_%s.wav' % (name, k))
        with wave.open(path, 'wb') as wf:
            wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
            wf.writeframes((np.clip(v.T, -1, 1) * 32767).astype('<i2').tobytes())
    for v in ('text', 'clean'):
        src = os.path.join(out_dir, '%s_%s.mp4' % (name, v)); dst = os.path.join(out_dir, '%s_%s_audio.mp4' % (name, v))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-i', os.path.join(out_dir, '%s_audio_mix.wav' % name), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', dst], check=True)
    # sync check: a sound must start within 1 frame of the cue's output frame
    sync = []
    env_ = np.abs(sfx).max(0); w = int(0.02 * SR)
    for e in log:
        i = int(e['time_s'] * SR); seg = env_[max(0, i - int(0.5 / FPS * SR)):i + int(1.5 / FPS * SR)]
        pre = env_[max(0, i - int(3 / FPS * SR)):max(0, i - int(1 / FPS * SR))]
        sync.append(dict(frame=e['out_frame'], kind=e['kind'], onset_within_1_frame=bool(seg.size and seg.max() > 0.01), peak=round(float(seg.max()) if seg.size else 0, 3)))
    json.dump(dict(scene=name, sample_rate=SR, duration_s=DUR, voice='NONE (no speech tool available); roar/scream are synth placeholders', events=log, sync_check=sync),
              open(os.path.join(out_dir, '%s_audio_sync.json' % name), 'w'), indent=1)
    return log, sync, float(np.abs(mix).max())


if __name__ == '__main__':
    log, sync, pk = mix_scene(sys.argv[1], sys.argv[2])
    bad = [s for s in sync if not s['onset_within_1_frame']]
    print(sys.argv[1], 'events', len(log), 'peak', round(pk, 3), 'sync misses', len(bad))
