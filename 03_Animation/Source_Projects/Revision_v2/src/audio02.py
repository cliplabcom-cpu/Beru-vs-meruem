"""Synthesized SFX/ambience/music for Scene 2 from audio/cues.json. No voice.
shortcut: noise-based synth is placeholder-grade, replace with real SFX in edit."""
import json, os, wave
import numpy as np

SR, FPS, DUR = 44100, 24, 30.0
N = int(SR * DUR)
rng = np.random.default_rng(7)
root = os.path.join(os.path.dirname(__file__), '..')
cues = json.load(open(os.path.join(root, 'audio', 'cues.json')))

def t_(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)
def noise(d): return rng.standard_normal(int(SR * d))
def lp(x, k):  # cheap one-pole-ish smoothing via moving average
    k = max(1, int(k)); return np.convolve(x, np.ones(k) / k, 'same')
def hp(x, k): return x - lp(x, k)
def sine(f, d, f2=None):
    t = t_(d); ff = f if f2 is None else np.linspace(f, f2, len(t))
    return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(ff, t.shape)) / SR)

def sfx(name):
    if name == 'launch':   # whoosh + thump
        n = noise(.5); w = lp(n, 40) * np.hanning(len(n)) * 3; return w + sine(90, .5, 40) * env(len(w), .005, .15) * .6
    if name == 'slash':    # sharp swish + metallic
        n = hp(noise(.28), 12) * env(int(SR * .28), .003, .07); return n * 1.4 + sine(2400, .28, 900) * env(len(n), .001, .05) * .25
    if name == 'skid':
        n = hp(noise(.55), 6) * env(int(SR * .55), .01, .25); return lp(n, 3) * 1.2
    if name == 'tail':     # whip crack
        n = noise(.3); w = hp(n, 4) * env(len(n), .001, .03) * 1.6; return w + lp(noise(.3), 30) * env(len(n), .01, .12)
    if name == 'clack':
        n = int(SR * .12); return sine(1800, .12, 1200) * env(n, .0005, .02) * .8 + hp(noise(.12), 5) * env(n, .0005, .015)
    if name == 'stab':     # wet pierce
        n = int(SR * .35); return lp(noise(.35), 14) * env(n, .001, .07) * 2 + sine(120, .35, 60) * env(n, .002, .1) * .7
    if name == 'poison':   # sizzle
        n = int(SR * 1.2); return hp(noise(1.2), 4) * np.hanning(n) * (.5 + .5 * np.sin(2 * np.pi * 14 * t_(1.2))) * .35
    if name in ('wall', 'thud', 'land'):  # impact boom + debris
        d = 1.0 if name == 'wall' else .6; n = int(SR * d); g = 1.0 if name != 'land' else .6
        return (sine(70, d, 28) * env(n, .001, .3) * 1.6 + lp(noise(d), 25) * env(n, .001, .35) * 1.2 + hp(noise(d), 8) * env(n, .01, .5) * .3) * g
    if name == 'leap':
        n = noise(.35); return lp(n, 30) * np.hanning(len(n)) * 1.8
    if name == 'punch':
        n = int(SR * .35); return sine(95, .35, 45) * env(n, .001, .1) * 1.6 + lp(noise(.35), 18) * env(n, .0008, .06) * 1.6
    if name == 'catch':
        n = int(SR * .25); return lp(noise(.25), 12) * env(n, .001, .06) * 1.5 + sine(150, .25, 90) * env(n, .001, .08)
    if name == 'slam':
        d = 1.4; n = int(SR * d)
        return sine(55, d, 22) * env(n, .001, .45) * 2 + lp(noise(d), 35) * env(n, .001, .5) * 1.5 + hp(noise(d), 6) * env(n, .02, .6) * .4
    if name == 'rip':      # wet tearing
        d = .7; n = int(SR * d)
        return lp(noise(d), 9) * (1 + np.sin(2 * np.pi * 38 * t_(d))) * env(n, .005, .3) * 1.1 + hp(noise(d), 5) * env(n, .003, .12) * .5
    if name == 'scream':   # pained roar: harmonic stack, falling pitch, noisy
        d = 1.3; n = int(SR * d); f = np.linspace(430, 210, n); ph = np.cumsum(f) / SR * 2 * np.pi
        v = sum(np.sin(k * ph) / k for k in range(1, 8)) * (1 + .5 * np.sin(2 * np.pi * 9 * t_(d)))
        return (v * .5 + noise(d) * .15) * np.hanning(n) ** .5 * env(n, .02, 1.6) * 1.1
    if name == 'charge':   # rising aura hum to the boom (frames 615-689)
        d = (689 - 615) / FPS; n = int(SR * d); t = t_(d)
        f = np.linspace(60, 520, n) ** 1.0; ph = np.cumsum(f) / SR * 2 * np.pi
        return (np.sin(ph) + .5 * np.sin(2 * ph) + hp(noise(d), 8) * .4) * (t / d) ** 1.5 * .9
    if name == 'boom':
        d = 3.0; n = int(SR * d)
        return (sine(48, d, 18) * env(n, .001, 1.0) * 2.2 + lp(noise(d), 60) * env(n, .001, .9) * 1.8 + hp(noise(d), 10) * env(n, .002, .5) * .5)
    if name == 'step':     # building-sized footfall: sub thump + grit
        d = .45; n = int(SR * d)
        return sine(58, d, 30) * env(n, .002, .09) * 1.5 + lp(noise(d), 30) * env(n, .002, .07) * 1.1 + hp(noise(d), 6) * env(n, .02, .12) * .12
    if name == 'tailwhoosh':
        d = .30; n = int(SR * d); x = noise(d); w = np.linspace(0, 1, n)
        return (lp(x, 28) * (1 - w) * 2.4 + hp(x, 14) * w * .6) * np.sin(np.pi * w) ** 2
    if name == 'crumble':  # collapsing masonry: low rumble + many small stones
        d = 1.3; n = int(SR * d); x = lp(noise(d), 45) * env(n, .03, .5) * 2.2
        for t0 in rng.uniform(.05, 1.0, 46):
            s0 = int(t0 * SR); m = int(SR * .03)
            x[s0:s0 + m] += hp(noise(.03), 5)[:m] * env(m, .001, .006) * rng.uniform(.2, .8) * (1.1 - t0 * .7)
        return x
    return np.zeros(100)

L = np.zeros(N); R = np.zeros(N)
def put(x, frame, pan=.5, vol=1.0):
    s = int(frame / FPS * SR); x = x[:max(0, N - s)] * vol
    L[s:s + len(x)] += x * np.cos(pan * np.pi / 2); R[s:s + len(x)] += x * np.sin(pan * np.pi / 2)

# ambience: night wind + low drone
t = t_(DUR); wind = lp(noise(DUR), 250) * (.6 + .4 * np.sin(2 * np.pi * .13 * t)) * 5
drone = np.sin(2 * np.pi * 55 * t) * .05 + np.sin(2 * np.pi * 82.4 * t) * .03
L += wind * .12 + drone; R += np.roll(wind, 900) * .12 + drone
# music: tense pulse that tightens, then drops out for the boom (silence beat before cue 689)
beats = 0
for i, fr in enumerate(np.arange(0, 683, 12 if True else 24)):
    k = i / 57; vol = .08 + .22 * k
    put(sine(55, .25) * env(int(SR * .25), .002, .1) * 3, fr, .5, vol)
for fr in np.arange(24, 683, 24):
    put(hp(noise(.08), 4) * env(int(SR * .08), .001, .02), fr, .5, .06)

cam = json.load(open(os.path.join(root, 'audio', 'camx.json')))
def pan_at(frame, x):                       # left/right as seen by the camera
    cx, vw = cam[min(len(cam) - 1, int(frame))]
    return float(np.clip(.5 + (x - cx) / vw * .8, .1, .9))

GAIN = {'step': .42, 'tailwhoosh': .55, 'crumble': .6}
for c in [c for c in cues if c['name'] != 'boom']:
    put(sfx(c['name']), c['frame'], pan_at(c['frame'], c['x']), c.get('vol', 1.0) * .8 * GAIN.get(c['name'], 1.0))

# wingbeat: a 6 Hz flutter matching the 4-frame animation cycle, only while Beru is airborne
amp = np.zeros(N); pn = np.full(N, .5)
for fr, x, speed in json.load(open(os.path.join(root, 'audio', 'wing.json'))):
    a, b = int(fr / FPS * SR), min(N, int((fr + 1) / FPS * SR))
    amp[a:b] = .05 + min(speed, 40) / 40 * .08; pn[a:b] = pan_at(fr, x)
amp = np.convolve(amp, np.ones(2205) / 2205, 'same')          # 50 ms fades, no clicks
tt = t_(DUR)[:N]
buzz = (np.sin(2 * np.pi * 112 * tt) + .5 * np.sin(2 * np.pi * 225 * tt) + lp(noise(DUR), 9)[:N]) * (.55 + .45 * np.cos(2 * np.pi * 6 * tt))
L += buzz * amp * np.cos(pn * np.pi / 2); R += buzz * amp * np.sin(pn * np.pi / 2)

# duck music/ambience under boom: simple gain dip 0.5 s before boom
b = int(689 / FPS * SR); duck = np.ones(N); duck[b - int(.5 * SR):b] = np.linspace(1, .15, int(.5 * SR))
# (ducking applied to the whole mix before boom would also dip the charge; accepted)
L *= duck; R *= duck
# re-add boom after duck so it is not attenuated
put(sfx('boom'), 689, .5, .8 * 1.0)

m = max(np.abs(L).max(), np.abs(R).max()); g = .89 / m
out = (np.stack([L, R], 1) * g * 32767).astype('<i2')
p = os.path.join(root, 'audio', 'scene02_sfx_mix.wav')
with wave.open(p, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('wrote', p, 'peak', float(np.abs(out).max()) / 32767)
