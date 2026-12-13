"""
audio_scene03.py - Scene 3 sound only (no picture, no voices), timed to the approved storyboard.
Reuses Revision_v4_Scene02/src/audio3.py unchanged, and continues Scene 2: same effect tail, music clock and master level.

  python3 audio_scene03.py          (writes ../out/scene03/)
"""
import sys, os, json, wave
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
S2 = os.path.join(HERE, '..', '..', 'Revision_v4_Scene02')
sys.path.insert(0, os.path.join(S2, 'src'))
import numpy as np
import audio3 as A

SR, FPS, N = A.SR, A.FPS, int(30 * A.SR)
OUT = os.path.join(HERE, '..', 'out', 'scene03')


def read(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).T / 32767.0


def write(name, v):
    with wave.open(os.path.join(OUT, name), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(v.T, -1, 1) * 32767).astype('<i2').tobytes())


# ---- replay Scene 2 into a 60 s buffer so sounds cut off at 30 s carry on
st = json.load(open(os.path.join(S2, 'out', 'scene02', 'scene02_stats.json')))
cfg = A.SCENES['scene02']
A.DUR = 60.0
buf = np.zeros((2, 2 * N))
for c in st['cues']:                                  # same order as mix_scene, so the random noise is identical
    w, g = A.voice_of(c, cfg['charge'])
    if w is not None:
        pan = float(np.clip((c.get('x', 600.0) / 64.0 - 9.0) / 10.0, -0.8, 0.8)) if 'x' in c else 0.0
        A.place(buf, w, c['out'] / FPS, g, pan)
old = {k: read(os.path.join(S2, 'out', 'scene02', 'scene02_audio_%s.wav' % k)) for k in ('sfx', 'ambience', 'music', 'mix')}
replay_err = float(np.abs(np.clip(buf[:, :N], -1, 1) - old['sfx']).max())
assert replay_err < 0.001, 'Scene 2 replay does not match its saved effects stem: %f' % replay_err
tail = buf[:, N:]

# master gain Scene 2 used, so Scene 3 does not jump in loudness
pre = old['sfx'] * 0.9 + old['ambience'] * 0.9 + old['music'] * 0.8
gain = 0.89 / np.abs(np.tanh(pre * 0.9) / np.tanh(0.9)).max()


# ---- Scene 3 cues: (seconds, sound, level, pan)
def breath(d=0.7, p=1.0):
    n = int(d * SR)
    return A.bp(A.noise(d), 300, 1400) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 0.35 * p


def heart(): return A.S_(A.thud(.8, 52, .16), np.concatenate([np.zeros(int(.19 * SR)), A.thud(.55, 48, .16)]))


h = lambda sfx, p: A.hit(sfx, p)
CUES = [
    (2.00, 'body lands', A.S_(A.thud(1.2, 60, .35), A.crumble(.9, .5)), .9, -.2),
    (2.25, 'roll/scrape', A.skid(.45), .8, -.3), (2.75, 'scrape to stop', A.skid(.6, .7), .7, -.35),
    (4.30, 'rubble settles', A.crumble(1.6, .25), .7, -.4), (6.20, 'loose grit', A.crumble(.8, .15), .7, .3),
    (8.40, 'strained breath', breath(.8), .9, -.3), (9.30, 'hand pushes up', A.skid(.25, .6), .6, -.3),
    (10.10, 'wing stutter', A.flap(.35), .6, -.3), (10.55, 'wing stutter', A.flap(.22, .8), .6, -.3),
    (10.85, 'wing fails', A.flap(.12, .6), .6, -.3), (11.20, 'drops back', A.thud(.6, 80, .2), .8, -.3),
    (11.90, 'regrowth stalls', A.sizzle(.9, .7), .6, -.3), (12.50, 'breath', breath(.6, .7), .8, -.3),
    (16.00, 'footstep', A.step(), .7, .45), (16.60, 'footstep', A.step(), .75, .35),
    (17.20, 'footstep', A.step(), .8, .25), (17.80, 'footstep', A.step(), .85, .15),
    (18.50, 'lunge', A.whoosh(.3, 500, 4500), .55, -.2), (18.75, 'claw rake, mostly slipped', h('claw_rake', .7), .9, 0),
    (20.70, 'tail swing', A.whoosh(.3, 300, 3500), .7, .2), (21.00, 'tail hit on arm', h('tail', 1.3), 1.0, -.1),
    (21.45, 'grip', h('catch', .7), .8, -.1),
    (23.00, 'claw rake on torso', h('claw_rake', 1.2), 1.0, .05), (23.65, 'half step', A.step(), .9, .1),
    (26.20, 'drive back swing', A.whoosh(.35, 300, 3500), .7, .1), (26.45, 'strike', h('punch', 1.3), 1.0, -.2),
    (26.85, 'into wall', A.S_(A.boom(.45, 1.4), A.crumble(1.2, .6)), 1.0, -.55),
    (27.70, 'heartbeat', heart(), .8, 0), (28.45, 'heartbeat', heart(), .9, 0), (29.20, 'heartbeat', heart(), 1.0, 0),
    (27.50, 'rising tone', A.sweep(110, 330, 2.5) * np.linspace(0, 1, int(2.5 * SR)) ** 1.5 * .18, 1.0, 0),
]

# small sounds that measured at or below the background level, raised so they can be heard
BOOST = {'scrape to stop': 1.8, 'loose grit': 1.8, 'strained breath': 2.0, 'hand pushes up': 2.8, 'wing stutter': 2.4,
         'breath': 3.5, 'footstep': 1.8, 'half step': 1.6}
sfx = tail.copy()
for at, name, x, g, pan in CUES:
    A.place(sfx, x, round(at * FPS) / FPS, g * BOOST.get(name, 1.0), pan)    # snapped to a picture frame

# ---- ambience and music: generate 60 s and keep the second half, so phase and beat grid run on
t = np.arange(N) / SR
amb = A.ambience()[N:]
levels = cfg['intensity'] + [(30.5, .6), (34, .2), (38, .1), (43, .15), (46, .25), (48, .6), (53, .8), (56, .7), (57, .9), (60, 1.0)]
beats = [(c['out'] / FPS, min(1.0, float(c.get('power', 1.0)) / 2)) for c in st['cues']
         if c['kind'] in cfg['key_cues'] or (c['kind'] == 'hit' and float(c.get('power', 1)) >= 1.3)]
mus = A.music(levels, beats + [(51.0, .65), (56.45, .65)])[N:]
# storyboard: music drops out 4-8 s, and goes silent for a moment after the hit at 21 s
mus = mus * np.interp(t, [0, 3.5, 4.5, 8, 10, 21.05, 21.15, 22.9, 23.05, 30], [1, 1, 0, 0, 1, 1, 0, 0, 1, 1])

stems = dict(sfx=sfx, ambience=np.stack([amb, amb]), music=np.stack([mus, mus]))
mix = np.tanh((stems['sfx'] * 0.9 + stems['ambience'] * 0.9 + stems['music'] * 0.8) * 0.9) / np.tanh(0.9) * gain
peak = float(np.abs(mix).max())
assert mix.shape == (2, N) and peak < 0.999, 'length or clipping problem: %s %f' % (mix.shape, peak)

os.makedirs(OUT, exist_ok=True)
for k, v in list(stems.items()) + [('mix', mix)]:
    write('scene03_audio_%s.wav' % k, v)
write('scene02_to_03_join_preview.wav', np.concatenate([old['mix'][:, -4 * SR:], mix[:, :6 * SR]], axis=1))
json.dump([dict(time_s=round(round(a * FPS) / FPS, 3), frame=round(a * FPS), sound=k, pan=p) for a, k, _, _, p in sorted(CUES, key=lambda c: c[0])],
          open(os.path.join(OUT, 'scene03_audio_cues.json'), 'w'), indent=1)

rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
w = int(.25 * SR)
print('scene2 replay max error %.5f' % replay_err)
print('peak %.3f  master gain %.3f' % (peak, gain))
print('level 0.25 s before join %.1f dB, after %.1f dB' % (rms(old['mix'][:, -w:]), rms(mix[:, :w])))
print('boom tail carried: %.1f dB in first 0.25 s of effects' % rms(tail[:, :w]))
for a, b in ((0, 4), (4, 8), (8, 16), (16, 21), (21, 26), (26, 30)):
    print('%2d-%2d s: %.1f dB' % (a, b, rms(mix[:, a * SR:b * SR])))
