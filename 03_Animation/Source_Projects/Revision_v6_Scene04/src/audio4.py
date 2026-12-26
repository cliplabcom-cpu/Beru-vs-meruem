"""Temporary synthesized sound for the Scene 4 tests (not final sound design)."""
import os, wave, subprocess, numpy as np
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'); SR = 48000; rng = np.random.default_rng(4)
def noise(d, lo, hi):
    n = int(d * SR); F = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    F *= 1 / (1 + (lo / (f + 1)) ** 4) / (1 + (f / hi) ** 4); x = np.fft.irfft(F, n); return x / (np.abs(x).max() + 1e-9)
def env(x, a, k): t = np.arange(len(x)) / SR; return x * np.minimum(1, t / a) * np.exp(-t * k)
def tone(d, f0, f1): n = int(d * SR); return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, n)) / SR)
def thud(d=.8): return env(.8 * tone(d, 90, 32), .004, 6) + .6 * env(noise(d, 20, 300), .002, 9)
def boom(): return env(tone(1.4, 70, 26), .005, 3) + .8 * env(noise(1.4, 20, 900), .002, 5) + .4 * env(noise(1.4, 1500, 7000), .001, 14)
def crack(): return env(noise(.35, 900, 9000), .001, 22) + .5 * env(noise(.35, 100, 900), .001, 14)
def glass():
    x = .4 * env(noise(.7, 3000, 12000), .001, 9)
    for _ in range(14):
        i = int(rng.uniform(0, .35) * SR); f = rng.uniform(2500, 7000); p = env(tone(.2, f, f), .001, 28) * .25; x[i:i + len(p)] += p
    return x
def swell(d, lo, hi): x = noise(d, lo, hi); return x * np.sin(np.pi * np.linspace(0, 1, len(x))) ** 2
def metal(d, f): x = tone(d, f, f * 1.35) + .5 * tone(d, f * 2.7, f * 3.3); return np.tanh(2 * x) * (.6 + .4 * tone(d, 11, 17)) * np.sin(np.pi * np.linspace(0, 1, len(x))) ** .5 * .6
def crunch(): return np.concatenate([env(noise(.09, 300, 4000), .001, 30) for _ in range(4)])
def rumble(d): x = noise(d, 18, 160); r = int(.15 * SR); g = np.ones(len(x)); g[:r] = np.linspace(0, 1, r); g[-4 * r:] = np.linspace(1, 0, 4 * r); return x * g
def pebbles(d, n):
    x = np.zeros(int(d * SR))
    for _ in range(n):
        p = env(noise(.05, 1200, 6000), .001, 90) * rng.uniform(.2, .8); i = int(rng.uniform(0, len(x) - len(p))); x[i:i + len(p)] += p
    return x
def make(video, first, n, cues):
    out = np.zeros((int(n / 24 * SR), 2))
    for fr, snd, g, pan in cues:
        i = int((fr - first) / 24 * SR); s = snd[:len(out) - i] * g; out[i:i + len(s), 0] += s * min(1, 1 - pan); out[i:i + len(s), 1] += s * min(1, 1 + pan)
    out *= .89 / np.abs(out).max(); w = '%s/%s_temp_audio.wav' % (O, video)
    with wave.open(w, 'wb') as h: h.setnchannels(2); h.setsampwidth(2); h.setframerate(SR); h.writeframes((out * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '%s/%s.mp4' % (O, video), '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '%s/%s_sound.mp4' % (O, video)], check=True)
    print(video, round(len(out) / SR, 2), 's')
def car_cues():
    return [(432, metal(.5, 65), .45, .2), (437, metal(.45, 100), .35, .2), (438, swell(.35, 100, 700), .4, .1), (444, swell(1.2, 200, 2500), .55, 0),
            (456, glass(), .4, -.2), (456, crack(), .4, -.2), (474, boom(), 1.0, -.3), (474, crunch(), .9, -.3), (475, glass(), .8, -.3),
            (481, thud(), .7, -.3), (481, metal(.4, 140), .35, -.3), (483, pebbles(.7, 40), .5, -.3), (484, swell(.7, 18, 160), .25, -.6), (486, thud(.35), .3, -.2)]
make('car_a_collision', 420, 81, car_cues())
make('shopfront_destruction', 464, 37, [c for c in car_cues() if c[0] >= 464])
make('collapse_v6', 640, 128, [(643, swell(.4, 200, 2500), .6, 0), (652, boom(), .9, -.1), (655, metal(1.1, 48), .5, 0), (660, crack(), .8, 0), (660, rumble(2.9), .55, 0),
    (668, thud(), .8, 0), (673, crack(), .6, -.2), (680, metal(.8, 60), .45, 0), (682, thud(.4), .35, .5), (687, crack(), .7, .2), (688, thud(), .85, 0), (696, crack(), .6, -.1),
    (698, thud(), .9, 0), (703, crack(), .55, .1), (708, thud(), .85, 0), (712, thud(), .9, 0), (719, boom(), .7, 0), (721, pebbles(1.2, 70), .5, 0),
    (726, pebbles(.3, 18), .7, -.2), (731, swell(.55, 200, 2500), .18, -.2), (740, thud(.9), .5, 0), (748, swell(.55, 200, 2500), .16, -.2),
    (750, noise(.75, 150, 600) * np.linspace(1, 0, int(.75 * SR)), .1, 0), (758, swell(.55, 200, 2500), .16, -.2)])
