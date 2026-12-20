"""
stage21.py - v2.1 human-scale stage: real-world scale system, street, fighters, camera, contact solver.

Scale: PPM native pixels per metre everywhere. Meruem 1.70 m and Beru 2.00 m (ground to top of skull, standing
upright) are PROVISIONAL art direction, not canon. The simulation keeps the rig's own units (U per metre) so the
animation layer is unchanged; rigs are then drawn natively at k = PPM/U (vertices scaled before rasterising).
Camera zoom is a whole number only (2,3,4,6), so every native pixel is the same size on screen.
"""
import math, os, subprocess, sys
sys.dont_write_bytecode = True
import numpy as np
import cv2
from pixrig import (GROUND, D, BL, ML, BAYER, BLOOD_B, BERU_DEF, MERUEM_DEF, make_pose, beru_fk, beru_ground_y,
                    meruem_fk, meruem_ground_y, render_beru, render_meruem)
from anim import Animator, clamp

PPM = 64
HEIGHT = dict(M=1.70, B=2.00)
SKULL_UNITS = dict(M=161.0, B=181.0)          # measured from the rigs, standing upright
U = SKULL_UNITS['M'] / HEIGHT['M']            # simulation units per metre
REL = {w: HEIGHT[w] * U / SKULL_UNITS[w] for w in 'MB'}     # per-rig size correction in shared units
K = {w: REL[w] * PPM / U for w in 'MB'}       # native pixels per rig unit
FPS = 24
ARENA_M, SKY_M, BELOW_M = 30, 17, 1.6
CW, CH = ARENA_M * PPM, int((SKY_M + BELOW_M) * PPM)
GY = int(SKY_M * PPM)                         # canvas row of the ground line
CAR_M = (4.4, 1.45)


def m(v):
    return int(round(v * PPM))


# ============================================================================== fighters
def _scaled(fk, r):
    def f(P):
        o = fk(P)
        return {k: ([p * r for p in v] if k == 'tail' else v * r) for k, v in o.items()}
    return f


FK = dict(M=_scaled(meruem_fk, REL['M']), B=_scaled(beru_fk, REL['B']))
GFN = dict(M=lambda P, o: meruem_ground_y(P, meruem_fk(P)) * REL['M'],
           B=lambda P, o: beru_ground_y(P, beru_fk(P)) * REL['B'])
RENDER = dict(M=render_meruem, B=render_beru)
DEFS = dict(M=MERUEM_DEF, B=BERU_DEF)


def animator(who):
    a = Animator(who, 2 if who == 'M' else 1)
    a.fk, a.gfn = FK[who], GFN[who]
    a.L = {k: (v * REL[who] if k != 'tail' else v) for k, v in a.L.items()}
    return a


def root_of(who, P):
    o = FK[who](P)
    g = float(P.get('g', 1))
    y = g * (GROUND - P['gy'] - GFN[who](P, o)) + (1 - g) * P['y']
    return np.array([P['x'], y]), o


def to_px(p):
    """simulation units -> world canvas pixels"""
    return np.array([p[0] * PPM / U, GY + (p[1] - GROUND) * PPM / U])


def sprite(who, P, parts=None):
    """native-pixel RGBA sprite and the world-canvas position of its top-left corner"""
    pt, _ = RENDER[who](P, parts=parts, k=K[who])
    return pt.img


def place(img, root):
    p = to_px(root)
    return int(round(p[0])) - img.shape[1] // 2, int(round(p[1])) - img.shape[0] // 2


# ============================================================================== poses
EASE = dict(io=lambda u: u * u * (3 - 2 * u), ain=lambda u: u ** 2.2, out=lambda u: 1 - (1 - u) ** 2.5, lin=lambda u: u)


class Track:
    """keys: [(frame, {param: value}, ease)]; each key states only what changes; ease is that of the arrival."""

    def __init__(self, base, keys):
        self.base = base
        self.k = {}
        for f, ch, *e in keys:
            for name, v in ch.items():
                self.k.setdefault(name, [(0, base.get(name, v), 'io')])
                if f == 0:
                    self.k[name][0] = (0, v, 'io')
                else:
                    last = self.k[name][-1]
                    self.k[name].append((f, v, e[0] if e else 'io'))

    def at(self, f):
        out = dict(self.base)
        for name, ks in self.k.items():
            v = ks[-1][1]
            for (f0, a, _), (f1, b, e) in zip(ks, ks[1:]):
                if f0 <= f <= f1:
                    v = a + (b - a) * EASE[e]((f - f0) / max(1, f1 - f0))
                    break
            out[name] = v
        return out


def hold(keys, frame, names, base):
    """a key that pins the current value, so a later change starts from here and not earlier"""
    cur = Track(base, keys).at(frame)
    return (frame, {n: cur.get(n, base.get(n, 0.0)) for n in names})


STANCE = dict(
    M=dict(make_pose(MERUEM_DEF), xm=0.0, alt=0.95, face=-1.0, wopen=0.0, hyaw=1.0, look=0.0, shr_a=0.0, shr_b=0.0, pro_a=0.0,
           pro_b=0.0, wr_a=0.0, wr_b=0.0, fly=0.0, brake=0.0),
    B=dict(make_pose(BERU_DEF), xm=0.0, alt=1.05, face=1.0, wopen=0.0, hyaw=1.0, look=0.0, shr_a=0.0, shr_b=0.0, pro_a=0.0,
           pro_b=0.0, wr_a=0.0, wr_b=0.0, fly=0.0, brake=0.0),
)


def lerp_ang(a, b, t):
    return a + (((b - a) + 180) % 360 - 180) * t


def beru_wings(P, f):
    """fold <-> open blend; beat centre sweeps back with speed and swings forward to brake"""
    flick = max(0.0, math.sin(f * 0.071 + 1.3) - 0.92) * 140
    wf = P.get('wfold', 138.0)                         # v5: folded-wing angle; 138 = Scenes 1-2 behaviour
    fold_a, fold_b = wf + P['rot'] + flick, wf + 8 + P['rot'] + flick * 0.7
    op = clamp(P['wopen'], 0, 1)
    fast, brake = clamp(P['fly'], 0, 1), clamp(P['brake'], 0, 1)
    centre = -128 - 34 * fast + 30 * brake
    amp = 34 - 14 * fast + 8 * brake
    beat = (1.0, 0.15, -1.0, -0.15)
    a, b = centre + amp * beat[f % 4], centre - 18 + amp * beat[(f + 3) % 4]
    P['wa_draw'], P['wb_draw'] = lerp_ang(fold_a, a, op), lerp_ang(fold_b, b, op)
    P['wl'] = P['wl'] * (0.78 + 0.22 * op)
    if op > 0.8:
        P['wa_ghost'] = (centre + amp * beat[(f - 1) % 4],)
        P['wb_ghost'] = (centre - 18 + amp * beat[(f + 2) % 4],)
    P['wblur'] = op


# ============================================================================== simulation
class Shot:
    def __init__(self, name, frames, actors, cams, contacts=(), strikes=(), track=None, landings=(), props=()):
        self.name, self.N, self.actors, self.cams = name, frames, actors, cams
        self.contacts, self.strikes, self.track, self.landings = list(contacts), list(strikes), track, list(landings)
        self.props = props
        self.offset = {w: np.zeros((frames, 2)) for w in actors}
        self.theta = [0.0 for _ in self.strikes]

    # one pass over all frames; returns per-frame {who: (pose, root, fk offsets)}
    def simulate(self):
        an = {w: animator(w) for w in self.actors}
        if 'M' in an:
            an['M'].strikes = [(t, self.theta[i]) for i, t in enumerate(self.strikes)]
        out, heads = [], {}
        hyaw, facing = 1.0, None
        for f in range(self.N):
            cur = {}
            for w, tr in self.actors.items():
                P = tr.at(f)
                P['f'] = 1 if P['face'] >= 0 else -1
                P['yaw'] = abs(P['face'])
                P['x'] = P['xm'] * U + self.offset[w][f, 0]
                P['y'] = GROUND - P['alt'] * U + self.offset[w][f, 1]
                other = heads.get('B' if w == 'M' else 'M')
                a = an[w]
                a.tight = any(abs(f - c['f']) <= 4 for c in self.contacts)
                P = a.apply(P, f, None if (self.track == w) else other, calm=not a.tight)
                if self.track == w and other is not None:           # eyes first, then head; body turns by keys
                    root0, o0 = root_of(w, P)
                    d = other - (root0 + o0['hc'])
                    if facing is not None and facing != P['f']:
                        hyaw = -hyaw                                # body caught up with the head: same world direction
                    facing = P['f']
                    ahead = d[0] * P['f']
                    elev = math.degrees(math.atan2(d[1], abs(d[0]) + 1e-6))
                    P['look'] = clamp(elev / 40, -1, 1)
                    target_yaw = 1.0 if ahead > -0.25 * U else -1.0
                    hyaw += (target_yaw - hyaw) * 0.28
                    P['hyaw'] = hyaw
                    self._tilt = getattr(self, '_tilt', 0.0)
                    self._tilt += (clamp(elev * 0.6, -34, 20) - self._tilt) * 0.2
                    P['ha'] += self._tilt
                root, o = root_of(w, P)
                if w == 'M':
                    a.secondary(P, root, o, f)
                    o = FK[w](P)                                      # tail angles are known now
                else:
                    head = root + o['hc']
                    vel = np.zeros(2) if a.head_prev is None else head - a.head_prev
                    acc = vel - a.head_vel
                    a.head_prev, a.head_vel = head.copy(), vel
                    a._antennae(P, acc, vel, f)
                    beru_wings(P, f)
                cur[w] = (dict(P), root.copy(), o, list(a.footfalls))
            heads = {w: v[1] + v[2]['hc'] for w, v in cur.items()}
            out.append(cur)
        return out

    # ---- move attackers (and aim the tail) until the limb really reaches the target
    def solve(self, passes=6):
        for _ in range(passes):
            sim = self.simulate()
            for c in self.contacts:
                att, dfn, f = c['att'], c['dfn'], c['f']
                _, ra, oa, _ = sim[f][att]
                _, rd, od, _ = sim[f][dfn]
                tip = ra + (oa['tail'][-1] if c['limb'] == 'tail' else oa[c['limb']])
                goal = rd + (od['tail'][c['tidx']] if 'tidx' in c else od[c['target']]) + np.array(c.get('off', (0.0, 0.0)))   # v5: tidx = a point along the defender's tail
                if c['limb'] == 'tail':
                    i = self.strikes.index(f)
                    base = ra + oa['tail'][0]
                    d = goal - base
                    want = math.degrees(math.atan2(d[1], d[0] * sim[f][att][0]['f']))
                    got = tip - base
                    now = math.degrees(math.atan2(got[1], got[0] * sim[f][att][0]['f']))
                    self.theta[i] += ((want - now + 180) % 360 - 180) * 0.8
                    err = np.array([d[0] - math.copysign(np.hypot(*got) * abs(math.cos(math.radians(want))) * 0.97, d[0]), 0.0])
                else:
                    err = goal - tip
                if sim[f][att][0]['g'] > 0.5:
                    err[1] = 0.0
                lead, tail = c.get('lead', 10), c.get('tail', 12)
                for t in range(max(0, f - lead), min(self.N, f + tail + 1)):
                    u = (t - (f - lead)) / lead if t <= f else 1 - (t - f) / tail
                    self.offset[att][t] += err * EASE['io'](clamp(u, 0, 1)) * 0.9
        return self.simulate()


# ============================================================================== street
def dither(img, y0, y1, x0, x1, col, level):
    if y1 <= y0 or x1 <= x0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    sel = BAYER[yy & 3, xx & 3] < level * 16
    img[y0:y1, x0:x1][sel] = col


def box(img, x0, y0, x1, y1, col):
    img[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = col


def car(img, x, base, body=(52, 92, 140)):
    """4.4 x 1.45 m saloon, left edge x, wheels on row 'base'"""
    X = lambda v: x + m(v)
    Y = lambda v: base - m(v)
    dark = tuple(int(c * .55) for c in body)
    light = tuple(min(255, int(c * 1.45)) for c in body)
    poly = lambda pts, col: cv2.fillPoly(img, [np.array([(X(a), Y(b)) for a, b in pts])], col, cv2.LINE_8)
    line = lambda pts, col, t=1: cv2.polylines(img, [np.array([(X(a), Y(b)) for a, b in pts])], False, col, t, cv2.LINE_8)
    shell = [(0.02, .38), (0.05, .78), (0.35, .88), (1.1, .95), (1.55, 1.42), (2.05, 1.45), (2.85, 1.40), (3.45, .98), (4.15, .86), (4.38, .66), (4.4, .36), (4.2, .26), (0.2, .26)]
    poly(shell, body)
    poly([(1.25, .97), (1.62, 1.35), (2.12, 1.37), (2.12, .97)], (24, 30, 52))
    poly([(2.22, .97), (2.22, 1.37), (2.80, 1.33), (3.28, .98)], (24, 30, 52))
    line([(1.35, 1.0), (1.65, 1.31)], (110, 120, 170))
    line([(2.35, 1.31), (2.75, 1.28)], (110, 120, 170))
    line(shell + shell[:1], (12, 10, 22))
    line([(0.1, .72), (4.3, .72)], light)
    line([(0.1, .42), (4.3, .42)], dark, 2)
    line([(1.15, .92), (1.15, .32)], dark)
    line([(2.17, .94), (2.17, .32)], dark)
    line([(3.3, .92), (3.3, .55)], dark)
    for hx in (1.9, 2.95):
        box(img, X(hx), Y(.80), X(hx + .18), Y(.80) + 3, (180, 184, 200))
    box(img, X(4.28), Y(.74), X(4.40), Y(.62), (255, 224, 150))
    box(img, X(0.02), Y(.74), X(0.14), Y(.60), (220, 60, 60))
    for wx in (0.82, 3.45):
        for r, col in ((.31, (10, 8, 18)), (.25, (30, 28, 40)), (.15, (150, 152, 168)), (.045, (60, 60, 76))):
            cv2.circle(img, (X(wx), Y(.31)), m(r), col, -1, cv2.LINE_8)


def building(img, rng, x, w_m, floors, wall):
    """ground floor 3.6 m (door 1.0 x 2.1 m, shop window), upper floors 3.2 m with 1.1 x 1.5 m windows"""
    x1 = x + m(w_m)
    top = GY - m(3.6 + 3.2 * (floors - 1) + 0.6)
    dark = tuple(int(c * .7) for c in wall)
    light = tuple(min(255, int(c * 1.25)) for c in wall)
    box(img, x, top, x1, GY, wall)
    for by in range(top + 6, GY, 8):                         # brick courses (0.125 m)
        img[by, x:x1] = dark
        for bx in range(x + (8 if (by // 8) % 2 else 0), x1, 16):
            img[by:by + 8, bx:bx + 1] = dark
    box(img, x, top, x1, top + m(.35), light)                # parapet
    box(img, x, top + m(.35), x1, top + m(.35) + 3, dark)
    box(img, x, top, x + 2, GY, light)
    box(img, x1 - 3, top, x1, GY, dark)
    cols = max(1, int((w_m - .6) // 2.0))
    gap = (w_m - cols * 1.1) / (cols + 1)
    for fl in range(1, floors):
        floor_y = GY - m(3.6 + 3.2 * (fl - 1))
        box(img, x, floor_y, x1, floor_y + 4, light)
        for c in range(cols):
            wx = x + m(gap + c * (1.1 + gap))
            wy = floor_y - m(0.9 + 1.5)
            lit = rng.random() < 0.28
            box(img, wx - 4, wy - 4, wx + m(1.1) + 4, wy + m(1.5) + 6, dark)
            box(img, wx, wy, wx + m(1.1), wy + m(1.5), (226, 168, 92) if lit else (30, 34, 62))
            if not lit:
                for d in range(0, 18, 3):
                    cv2.line(img, (wx + 6 + d, wy + 4), (wx + 6 + d - 4, wy + 14), (62, 68, 104), 1, cv2.LINE_8)
            box(img, wx + m(.55) - 1, wy, wx + m(.55) + 2, wy + m(1.5), dark)
            box(img, wx, wy + m(.5), wx + m(1.1), wy + m(.5) + 2, dark)
            box(img, wx - 6, wy + m(1.5) + 6, wx + m(1.1) + 6, wy + m(1.5) + 11, light)
            if fl % 2 == 1 and c % 2 == 0:                   # balcony, 1.0 m rail
                by0 = floor_y - m(1.0)
                box(img, wx - 14, floor_y - 6, wx + m(1.1) + 14, floor_y, (24, 20, 36))
                box(img, wx - 14, by0, wx + m(1.1) + 14, by0 + 3, (18, 16, 28))
                for rx in range(wx - 14, wx + m(1.1) + 15, 8):
                    box(img, rx, by0, rx + 2, floor_y, (18, 16, 28))
    # ground floor
    gtop = GY - m(3.6)
    box(img, x, gtop, x1, GY, tuple(int(c * .82) for c in wall))
    box(img, x, gtop, x1, gtop + 6, light)
    dx = x + m(0.5)
    box(img, dx - 6, GY - m(2.25), dx + m(1.0) + 6, GY, light)
    box(img, dx, GY - m(2.1), dx + m(1.0), GY, (58, 34, 40))
    box(img, dx + 8, GY - m(1.9), dx + m(1.0) - 8, GY - m(1.15), (30, 34, 62))
    box(img, dx + 8, GY - m(0.95), dx + m(1.0) - 8, GY - m(0.2), (42, 24, 30))
    box(img, dx + m(0.82), GY - m(1.05), dx + m(0.82) + 5, GY - m(1.05) + 5, (220, 190, 110))
    sx = dx + m(1.5)
    if x1 - sx > m(1.8):
        sw = min(m(3.2), x1 - sx - m(0.4))
        box(img, sx - 5, GY - m(2.45), sx + sw + 5, GY - m(0.45), (20, 18, 32))
        box(img, sx, GY - m(2.4), sx + sw, GY - m(0.5), (44, 56, 92))
        dither(img, GY - m(1.2), GY - m(0.5), sx, sx + sw, (86, 78, 112), 0.4)
        for mx in range(sx + m(0.8), sx + sw, m(0.8)):
            box(img, mx, GY - m(2.4), mx + 3, GY - m(0.5), (20, 18, 32))
        aw = GY - m(2.85)
        for i, ax in enumerate(range(sx - 12, sx + sw + 12, 16)):
            box(img, ax, aw, min(ax + 16, sx + sw + 12), aw + m(.3), (150, 56, 70) if i % 2 else (196, 176, 168))


def lamp(img, x):
    top = GY - m(5.2)
    box(img, x, top, x + 6, GY - 4, (16, 14, 26))
    box(img, x, top, x + 2, GY - 4, (74, 70, 100))
    box(img, x, top, x + m(.9), top + 5, (16, 14, 26))
    box(img, x + m(.62), top + 5, x + m(.98), top + m(.16), (255, 222, 150))
    dither(img, top + m(.16), top + m(1.1), x + m(.35), x + m(1.25), (190, 150, 130), 0.12)
    box(img, x - 5, GY - m(.35), x + 11, GY - 4, (30, 28, 46))


def hydrant(img, x):
    box(img, x, GY - m(.68), x + m(.24), GY - 3, (176, 54, 56))
    box(img, x - 4, GY - m(.46), x + m(.24) + 4, GY - m(.36), (176, 54, 56))
    box(img, x + 3, GY - m(.75), x + m(.24) - 3, GY - m(.68), (220, 90, 80))


def human(img, x):
    """plain 1.70 m figure, for the comparison sheet and scale test only"""
    c, d = (150, 150, 168), (104, 104, 124)
    Y = lambda v: GY - m(v)
    cv2.circle(img, (x, Y(1.59)), m(.11), c, -1)
    cv2.fillPoly(img, [np.array([(x - m(.22), Y(1.45)), (x + m(.22), Y(1.45)), (x + m(.15), Y(.85)), (x - m(.15), Y(.85))])], c)
    for s in (-1, 1):
        cv2.line(img, (x + s * m(.21), Y(1.40)), (x + s * m(.27), Y(.80)), d, m(.08))
        cv2.line(img, (x + s * m(.08), Y(.88)), (x + s * m(.12), Y(.03)), d, m(.13))


def build_street(cars=(5.0,), people=(), seed=7):
    rng = np.random.default_rng(seed)
    img = np.zeros((CH, CW, 3), np.uint8)
    yy, xx = np.mgrid[0:CH, 0:CW]
    stops = [(0, (14, 10, 34)), (GY - m(9), (34, 20, 62)), (GY - m(4), (80, 44, 94)), (CH, (140, 70, 108))]
    col = np.stack([np.interp(np.arange(CH), [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], 1)
    b = (BAYER[yy & 3, xx & 3] - 7.5) / 16.0
    img[:] = np.clip(np.floor((col[yy] + b[..., None] * 9.0) / 9.0) * 9.0, 0, 255).astype(np.uint8)
    for _ in range(500):
        img[rng.integers(0, GY - m(7)), rng.integers(0, CW)] = (200, 190, 230)
    x = 0
    while x < CW:                                             # hazy far blocks, no fine detail (depth, not toys)
        w, h = int(rng.integers(m(3), m(6))), int(rng.integers(m(6), m(11)))
        box(img, x, GY - h, x + w, GY, (52, 34, 72))
        x += w + int(rng.integers(0, m(1)))
    walls = [(104, 66, 78), (78, 74, 108), (112, 86, 80), (66, 84, 100), (96, 78, 104)]
    x, i = m(-0.5), 0
    plan = [(6.0, 4), (5.5, 3), (7.0, 5), (5.0, 3), (6.5, 4), (6.0, 5)]
    while x < CW:
        w, fl = plan[i % len(plan)]
        building(img, rng, max(0, x), w, fl, walls[i % len(walls)])
        x += m(w) + m(0.35)
        i += 1
    # sidewalk, kerb, road
    box(img, 0, GY - 16, CW, GY - 4, (104, 98, 118))
    for sx in range(0, CW, m(1.0)):
        box(img, sx, GY - 16, sx + 2, GY - 4, (80, 74, 94))
    box(img, 0, GY - 4, CW, GY + 2, (150, 144, 160))
    box(img, 0, GY + 2, CW, CH, (50, 46, 66))
    dither(img, GY + 2, CH, 0, CW, (60, 55, 76), 0.2)
    for sx in range(0, CW, m(3.0)):
        box(img, sx, GY + m(0.85), sx + m(1.5), GY + m(0.85) + 6, (190, 170, 110))
    for lx in (2.0, 7.4, 16.8, 25.0):
        lamp(img, m(lx))
    hydrant(img, m(17.5))
    for cx in cars:
        car(img, m(cx), GY)
    for px in people:
        human(img, m(px))
    return img


# ============================================================================== effects, camera, render
class FX:
    def __init__(self, seed=3):
        self.p, self.rng = [], np.random.default_rng(seed)

    def dust(self, x, y, n, spread):
        for _ in range(n):
            self.p.append(['dust', x + self.rng.uniform(-8, 8), y - self.rng.uniform(0, 5), self.rng.uniform(-spread, spread),
                           -self.rng.uniform(0.2, 1.4), self.rng.uniform(3, 8), 0, int(self.rng.integers(10, 20))])

    def debris(self, x, y, n, speed, dirx=0.0, cols=((150, 144, 160), (96, 90, 112), (60, 56, 76))):
        for _ in range(n):                                    # chunks of 3-8 px = 5-12 cm
            self.p.append(['chip', x, y, self.rng.uniform(-speed, speed) + dirx, -self.rng.uniform(1.5, speed * 1.6),
                           int(self.rng.integers(3, 9)), 0, int(self.rng.integers(18, 34)), cols[int(self.rng.integers(len(cols)))]])

    def spark(self, x, y, size):
        self.p.append(['hit', x, y, 0, 0, size, 0, 1])

    def step(self):
        for q in self.p:
            q[6] += 1
            q[1] += q[3]
            q[2] += q[4]
            if q[0] == 'chip':
                q[4] += 0.9 * PPM * 9.8 / (FPS * FPS)          # real gravity at this scale
                if q[2] > GY - 2:
                    q[2], q[4], q[3] = GY - 2, -q[4] * 0.25, q[3] * 0.5
            elif q[0] == 'dust':
                q[3] *= 0.88
                q[4] *= 0.88
        self.p = [q for q in self.p if q[6] <= q[7]]

    def draw(self, view, x0, y0):
        h, w = view.shape[:2]
        for q in self.p:
            kind, x, y = q[0], int(round(q[1] - x0)), int(round(q[2] - y0))
            u = q[6] / max(1, q[7])
            if kind == 'dust':
                r = int(q[5] * (1 + 1.2 * u))
                ys, ye, xs, xe = max(0, y - r), min(h, y + r + 1), max(0, x - r), min(w, x + r + 1)
                if ye > ys and xe > xs:
                    yy, xx = np.mgrid[ys:ye, xs:xe]
                    sel = ((yy - y) ** 2 + (xx - x) ** 2 <= r * r) & (BAYER[yy & 3, xx & 3] < (1 - u) * 11)
                    view[ys:ye, xs:xe][sel] = (160, 146, 168)
            elif kind == 'chip':
                box(view, x, y - q[5], x + q[5], y, q[8])
            else:
                r = q[5] * (0.5 + u)
                if q[6] <= 1:
                    cv2.circle(view, (x, y), int(q[5] * 0.45), (255, 255, 240), -1, cv2.LINE_8)
                for a in range(0, 360, 45):
                    d = D(a + 15)
                    cv2.line(view, (int(x + d[0] * r * .5), int(y + d[1] * r * .5)), (int(x + d[0] * r * (1.25 - u * .4)), int(y + d[1] * r * (1.25 - u * .4))),
                             (255, 236, 160) if a % 90 else (255, 255, 255), 2 if u < .4 else 1, cv2.LINE_8)


def crack(img, x, y, rng, length):
    for _ in range(7):
        p = np.array([x, y], float)
        a = rng.uniform(-0.25, 0.25) + (0 if rng.random() < .5 else math.pi)
        for _ in range(int(rng.integers(2, 5))):
            q = p + np.array([math.cos(a), abs(math.sin(a)) * 0.5 + 0.08]) * rng.uniform(length * .15, length * .4)
            cv2.line(img, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), (22, 18, 34), 1, cv2.LINE_8)
            p, a = q, a + rng.uniform(-0.5, 0.5)
    cv2.ellipse(img, (int(x), int(y) + 3), (int(length * .35), 4), 0, 0, 360, (36, 32, 50), -1, cv2.LINE_8)


def blit(view, spr, x, y):
    h, w = view.shape[:2]
    sh, sw = spr.shape[:2]
    ax0, ay0, ax1, ay1 = max(0, x), max(0, y), min(w, x + sw), min(h, y + sh)
    if ax1 <= ax0 or ay1 <= ay0:
        return
    s = spr[ay0 - y:ay1 - y, ax0 - x:ax1 - x]
    sel = s[..., 3] > 0
    view[ay0:ay1, ax0:ax1][sel] = s[..., :3][sel]


def shadow(view, root, who, x0, y0):
    c = to_px(root)
    alt = max(0.0, (GROUND - root[1]) / U - 1.0)
    rx = int(PPM * 0.46 * HEIGHT[who] / 1.7 * max(0.35, 1 - alt * 0.18))
    cx, cy = int(c[0]) - x0, GY + 2 - y0
    h, w = view.shape[:2]
    ys, ye, xs, xe = max(0, cy - 6), min(h, cy + 7), max(0, cx - rx), min(w, cx + rx + 1)
    if ye > ys and xe > xs and rx > 0:
        yy, xx = np.mgrid[ys:ye, xs:xe]
        sel = (((xx - cx) / rx) ** 2 + ((yy - cy) / 6.0) ** 2 <= 1) & (BAYER[yy & 3, xx & 3] < 12 - min(7, alt * 3))
        view[ys:ye, xs:xe][sel] = (18, 14, 30)


def contact_pixels(c, cur):
    """world-canvas pixels where the attacking limb really overlaps the target sprite"""
    att, dfn = c['att'], c['dfn']
    parts = {'tail'} if c['limb'] == 'tail' else ({'foreA'} if att == 'B' else {'armA'})
    masks = []
    for who, p in ((att, parts), (dfn, c.get('dparts'))):
        P, root = cur[who][0], cur[who][1]
        img = sprite(who, P, parts=p)
        full = np.zeros((CH, CW), bool)
        x, y = place(img, root)
        ys, xs = np.nonzero(img[..., 3])
        ys, xs = ys + y, xs + x
        ok = (ys >= 0) & (ys < CH) & (xs >= 0) & (xs < CW)
        full[ys[ok], xs[ok]] = True
        masks.append(full)
    both = masks[0] & masks[1]
    if both.any():
        yy, xx = np.nonzero(both)
        return int(both.sum()), (float(xx.mean()), float(yy.mean())), 0.0
    dist = cv2.distanceTransform((~masks[1]).astype(np.uint8), cv2.DIST_L2, 3)
    gap = float(dist[masks[0]].min()) if masks[0].any() else 1e9
    return 0, None, gap


class Camera:
    """cams = [(frame, zoom, mode, arg)]; mode 'fix' arg=(x_m, bottom_alt_m); 'follow' arg=(actors, bottom_alt_m);
    'head' arg=actor. A new entry is a deliberate cut."""
    LIMIT = 26                                                # most the view may travel in one frame (native px)

    def __init__(self, cams):
        self.cams = cams
        self.pos, self.vel, self.idx = None, np.zeros(2), -1
        self.cuts = []

    def view(self, f, cur):
        i = max(j for j, c in enumerate(self.cams) if c[0] <= f)
        _, z, mode, arg = self.cams[i]
        vw, vh = 1920 // z, 1080 // z
        if mode == 'fix':
            target = np.array([m(arg[0]) - vw / 2, GY + m(arg[1]) - vh])
        elif mode == 'head':
            P, root, o, _ = cur[arg]
            c = to_px(root + o['hc'])
            target = np.array([c[0] - vw / 2, c[1] - vh * 0.5])
        else:
            pts = [to_px(cur[w][1] + cur[w][2][k]) for w in arg[0] for k in ('hc', 'an_a')]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            base = GY + m(arg[1]) - vh                          # keep the street in shot ...
            top = min(ys) - vh * 0.16                           # ... unless someone is high up
            target = np.array([(min(xs) + max(xs)) / 2 - vw / 2, min(base, top)])
        if i != self.idx:
            self.pos, self.vel, self.idx = target.copy(), np.zeros(2), i
            self.cuts.append(f)
        else:                                                   # critically damped follow, speed limited
            self.vel = self.vel * 0.55 + (target - self.pos) * 0.12
            sp = np.hypot(*self.vel)
            if sp > self.LIMIT:
                self.vel *= self.LIMIT / sp
            self.pos += self.vel
        x0 = int(round(clamp(self.pos[0], 0, CW - vw)))
        y0 = int(round(clamp(self.pos[1], 0, CH - vh)))
        return x0, y0, vw, vh, z


def render_shot(shot, out_path=None, stills=(), still_dir=None, label=None):
    sim = shot.solve() if shot.contacts else shot.simulate()
    street = build_street(*shot.props)
    fx, cam, rng = FX(), Camera(shot.cams), np.random.default_rng(11)
    stats = dict(contacts=[], cam=[], cuts=[], visible=[])
    hits = {}
    for c in shot.contacts:
        n, pt, gap = contact_pixels(c, sim[c['f']])
        stats['contacts'].append(dict(frame=c['f'], who=c['att'], limb=c['limb'], overlap_px=n, gap_px=round(gap, 1), point=pt))
        hits[c['f']] = (c, pt)
    plan = []
    for f in range(shot.N):
        plan.append((f, False))
        if f in hits:
            plan += [(f, True)] * hits[f][0].get('stop', 3)      # hit-stop
    proc = None
    if out_path:
        proc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS),
                                 '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out_path],
                                stdin=subprocess.PIPE)
    shake = 0.0
    for out_i, (f, frozen) in enumerate(plan):
        cur = sim[f]
        if not frozen:
            fx.step()
            for w, (P, root, o, falls) in cur.items():
                for x, s in falls:
                    fx.dust(x * PPM / U, GY, int(2 + 3 * s), 1.4)
            for w, (P, root, o, _) in cur.items():
                if f and P['g'] > 0.9 and abs(root[0] - sim[f - 1][w][1][0]) > 7:
                    fx.dust((root + o['an_a'])[0] * PPM / U, GY, 1, 1.2)
            for lf, who, power in shot.landings:
                if f == lf:
                    x = to_px(cur[who][1])[0]
                    fx.dust(x, GY, int(14 * power), 5 * power)
                    fx.debris(x, GY - 3, int(9 * power), 4 * power)
                    crack(street, x, GY + 2, rng, m(0.9) * power)
                    shake = 5 * power
            if f in hits:
                c, pt = hits[f]
                if pt:
                    fx.spark(pt[0], pt[1], c.get('spark', 16))
                    fx.debris(pt[0], pt[1], 5, 3.5, dirx=c.get('dirx', 0))
                    shake = c.get('shake', 5)
        elif f in hits:
            pass
        if not frozen:
            x0, y0, vw, vh, z = cam.view(f, cur)
        sx, sy = (int(round(rng.uniform(-shake, shake))), int(round(rng.uniform(-shake, shake) * .6))) if shake >= 1 else (0, 0)
        shake *= 0.65
        vx0, vy0 = int(clamp(x0 + sx, 0, CW - vw)), int(clamp(y0 + sy, 0, CH - vh))
        view = street[vy0:vy0 + vh, vx0:vx0 + vw].copy()
        for w in cur:
            shadow(view, cur[w][1], w, vx0, vy0)
        order = sorted(cur, key=lambda w: any(c['att'] == w and abs(f - c['f']) <= 5 for c in shot.contacts))
        if len(cur) == 2 and not any(abs(f - c['f']) <= 5 for c in shot.contacts):
            order = ['M', 'B']
        vis = {}
        for w in order:
            P, root = cur[w][0], cur[w][1]
            img = sprite(w, P)
            px, py = place(img, root)
            blit(view, img, px - vx0, py - vy0)
            pts = [to_px(root + cur[w][2][k]) - (vx0, vy0) for k in ('hc', 'hip')]
            vis[w] = all(0 <= p[0] < vw and 0 <= p[1] < vh for p in pts)
        fx.draw(view, vx0, vy0)
        stats['cam'].append((x0, y0, z))
        stats['visible'].append(vis)
        big = np.ascontiguousarray(np.repeat(np.repeat(view, z, 0), z, 1))
        if label:
            cv2.putText(big, label, (24, 40), cv2.FONT_HERSHEY_PLAIN, 2.0, (255, 240, 190), 2, cv2.LINE_8)
        assert big.shape == (1080, 1920, 3)
        if out_i in stills:
            cv2.imwrite(os.path.join(still_dir, '%s_%04d.png' % (shot.name, out_i)), cv2.cvtColor(big, cv2.COLOR_RGB2BGR))
        if proc:
            proc.stdin.write(big.tobytes())
    if proc:
        proc.stdin.close()
        assert proc.wait() == 0
    stats['cuts'] = cam.cuts
    stats['frames'] = len(plan)
    stats['plan'] = [p[0] for p in plan]
    stats['sim'] = sim
    return stats
