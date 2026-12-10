"""
fx3.py - v3 effects, deliberately modular.

  FX3        particle system (dust, chips, sparks, blood, plumes, embers). Stateful, stepped once per SIM frame.
  TIMED      registry name -> draw(view, x0, y0, age, spec). Stateless: a timed effect is just a dict
             {kind, f0, dur, x, y, ...} in WORLD pixels; draw it from its age. To upgrade an effect later
             (fire, bigger shockwave, better energy), replace the function in TIMED; no scene code changes.
  aura()     dithered halo grown from a sprite silhouette (behind the sprite)
  afterimage() dithered tinted ghost of a sprite

Every effect here is a placeholder-quality pixel effect on purpose: the animation carries the scenes.
"""
import math
import numpy as np
import cv2
from stage21 import PPM, FPS, GY, BAYER, D, box, clamp

K3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))


def _disc(view, cx, cy, r, col, level, phase=0, squash=1.0):
    """dithered disc; squash < 1 flattens it into an ellipse (dust hugs the ground instead of reading as a ball)"""
    h, w = view.shape[:2]
    r = int(r)
    ry = max(1, int(r * squash))
    ys, ye, xs, xe = max(0, cy - ry), min(h, cy + ry + 1), max(0, cx - r), min(w, cx + r + 1)
    if ye <= ys or xe <= xs:
        return
    yy, xx = np.mgrid[ys:ye, xs:xe]
    sel = (((yy - cy) / squash) ** 2 + (xx - cx) ** 2 <= r * r) & (BAYER[(yy + phase) & 3, (xx + phase) & 3] < level * 16)
    view[ys:ye, xs:xe][sel] = col


# ============================================================================ particles
class FX3:
    def __init__(self, seed=3):
        self.p, self.rng = [], np.random.default_rng(seed)
        self.stains = []                              # (x, y, colour) blood/ichor that landed: the renderer paints them into the world

    def dust(self, x, y, n, spread):
        for _ in range(n):
            self.p.append(['dust', x + self.rng.uniform(-8, 8), y - self.rng.uniform(0, 5), self.rng.uniform(-spread, spread),
                           -self.rng.uniform(0.2, 1.4), self.rng.uniform(3, 8), 0, int(self.rng.integers(10, 20))])

    def plume(self, x, y, n, spread, col=(150, 134, 156)):
        """big slow dust cloud; radius grows while it rises and thins out"""
        for _ in range(n):
            self.p.append(['plume', x + self.rng.uniform(-spread, spread), y - self.rng.uniform(0, 10), self.rng.uniform(-0.6, 0.6),
                           -self.rng.uniform(0.3, 1.1), self.rng.uniform(9, 22), 0, int(self.rng.integers(22, 40)), col])

    def debris(self, x, y, n, speed, dirx=0.0, cols=((150, 144, 160), (96, 90, 112), (60, 56, 76)), up=1.0):
        for _ in range(n):
            self.p.append(['chip', x, y, self.rng.uniform(-speed, speed) + dirx, -self.rng.uniform(1.5, speed * 1.6) * up,
                           int(self.rng.integers(3, 9)), 0, int(self.rng.integers(18, 34)), cols[int(self.rng.integers(len(cols)))]])

    def pebbles(self, x, y, n, spread, rise):
        """small chips lifted off the street by an aura: rise, hang, fall"""
        for _ in range(n):
            self.p.append(['pebble', x + self.rng.uniform(-spread, spread), y - self.rng.uniform(0, 4), self.rng.uniform(-0.3, 0.3),
                           -self.rng.uniform(rise * 0.5, rise), int(self.rng.integers(2, 5)), 0, int(self.rng.integers(20, 34)),
                           (150, 144, 160)])

    def spark(self, x, y, size):
        self.p.append(['hit', x, y, 0, 0, size, 0, 1])

    def blood(self, x, y, n, cols, dirx=0.0, spread=3.0, speed=5.0):
        for _ in range(n):
            self.p.append(['blood', x, y, dirx * self.rng.uniform(0.4, 1.3) + self.rng.uniform(-spread, spread) * 0.5,
                           -self.rng.uniform(0.5, speed), int(self.rng.integers(2, 5)), 0, int(self.rng.integers(18, 40)),
                           cols[int(self.rng.integers(len(cols)))]])

    def ember(self, x, y, n, spread, col):
        for _ in range(n):
            self.p.append(['ember', x + self.rng.uniform(-spread, spread), y + self.rng.uniform(-spread, spread) * 0.5,
                           self.rng.uniform(-0.3, 0.3), -self.rng.uniform(0.6, 1.8), 2, 0, int(self.rng.integers(10, 22)), col])

    def step(self):
        g = 0.9 * PPM * 9.8 / (FPS * FPS)
        for q in self.p:
            q[6] += 1
            q[1] += q[3]
            q[2] += q[4]
            k = q[0]
            if k in ('chip', 'blood'):
                q[4] += g
                if q[2] > GY + 2:
                    if k == 'blood' and q[7] > 0:
                        self.stains.append((q[1], GY + 3 + int(self.rng.integers(0, 6)), q[8]))
                        q[6] = q[7] + 1
                    else:
                        q[2], q[4], q[3] = GY - 2, -q[4] * 0.25, q[3] * 0.5
            elif k == 'pebble':
                q[4] += g * (0.25 if q[6] < 10 else 1.0)
                if q[2] > GY - 2:
                    q[2], q[4], q[3] = GY - 2, 0, 0
            elif k in ('dust', 'plume'):
                q[3] *= 0.9 if k == 'plume' else 0.88
                q[4] *= 0.93 if k == 'plume' else 0.88
            elif k == 'ember':
                q[3] += self.rng.uniform(-0.15, 0.15)
        self.p = [q for q in self.p if q[6] <= q[7]]

    def draw(self, view, x0, y0, layer='all'):
        h, w = view.shape[:2]
        for q in sorted(self.p, key=lambda q: q[0] != 'plume'):
            kind, x, y = q[0], int(round(q[1] - x0)), int(round(q[2] - y0))
            u = q[6] / max(1, q[7])
            if kind == 'dust':
                _disc(view, x, y, q[5] * (1 + 1.2 * u), (160, 146, 168), 1 - u)
            elif kind == 'plume':
                r = q[5] * (1 + 1.5 * u)
                _disc(view, x, y, r, q[8], 0.85 * (1 - u), squash=0.62)
                _disc(view, x - int(r * .15), y - int(r * .2), r * 0.55, tuple(min(255, int(c * 1.2)) for c in q[8]), 0.5 * (1 - u), squash=0.62)
            elif kind in ('chip', 'pebble'):
                box(view, x, y - q[5], x + q[5], y, q[8])
            elif kind == 'blood':
                box(view, x, y - q[5] // 2, x + q[5], y + 1, q[8])
            elif kind == 'ember':
                if (q[6] + x) % 3:
                    box(view, x, y, x + 2, y + 2, q[8])
            else:
                r = q[5] * (0.5 + u)
                if q[6] <= 1:
                    cv2.circle(view, (x, y), int(q[5] * 0.45), (255, 255, 240), -1, cv2.LINE_8)
                for a in range(0, 360, 45):
                    d = D(a + 15)
                    cv2.line(view, (int(x + d[0] * r * .5), int(y + d[1] * r * .5)), (int(x + d[0] * r * (1.25 - u * .4)), int(y + d[1] * r * (1.25 - u * .4))),
                             (255, 236, 160) if a % 90 else (255, 255, 255), 2 if u < .4 else 1, cv2.LINE_8)


# ============================================================================ timed effects
def fx_ring(view, x0, y0, age, s):
    """expanding ground shock ring (flattened ellipse)"""
    u = age / s['dur']
    r = s['r0'] + (s['r1'] - s['r0']) * (1 - (1 - u) ** 2)
    cx, cy = int(s['x'] - x0), int(s['y'] - y0)
    col = s.get('col', (255, 200, 140))
    h, w = view.shape[:2]
    ry = max(2, int(r * s.get('flat', 0.18)))
    ys, ye, xs, xe = max(0, cy - ry - 3), min(h, cy + ry + 4), max(0, cx - int(r) - 3), min(w, cx + int(r) + 4)
    if ye <= ys or xe <= xs:
        return
    yy, xx = np.mgrid[ys:ye, xs:xe]
    d = np.sqrt(((xx - cx) / max(1.0, r)) ** 2 + ((yy - cy) / max(1.0, ry)) ** 2)
    sel = (d <= 1.0) & (d >= 1 - 3.0 / max(8.0, r)) & (BAYER[yy & 3, xx & 3] < (1 - u) * 16)
    view[ys:ye, xs:xe][sel] = col


def fx_orb(view, x0, y0, age, s):
    """energy charge: pulsing dithered orb with orbiting motes. s['r'] max radius px, s['level'] 0..1 ramp"""
    u = clamp(s['u'] if 'u' in s else age / s['dur'], 0, 1)
    age = s.get('t', age)
    r = s['r'] * (0.25 + 0.75 * u) * (1 + 0.06 * math.sin(age * 1.3))
    cx, cy = int(s['x'] - x0), int(s['y'] - y0)
    for rr, col, lv in ((1.9, (60, 170, 120), .22), (1.45, (120, 120, 230), .34), (1.1, (170, 255, 200), .7), (0.62, (255, 255, 240), 1.0)):
        _disc(view, cx, cy, r * rr, col, lv * (0.5 + 0.5 * u), phase=age)
    for i in range(6):
        a = age * 0.55 + i * math.pi / 3
        rr = r * (1.5 + 0.5 * math.sin(age * .4 + i))
        box(view, int(cx + math.cos(a) * rr), int(cy + math.sin(a) * rr * 0.8), int(cx + math.cos(a) * rr) + 2, int(cy + math.sin(a) * rr * 0.8) + 2, (230, 255, 230))


def fx_blast(view, x0, y0, age, s):
    """Rage Blast: a spherical aura detonation (not a beam). bright core, mint/violet bands, dark smoke rim."""
    u = age / s['dur']
    R = s['R']
    r = R * (1 - (1 - min(1.0, u * 1.7)) ** 2.4)
    fade = 1.0 if u < 0.3 else clamp(1 - (u - 0.3) / 0.7, 0, 1)
    cx, cy = int(s['x'] - x0), int(s['y'] - y0)
    h, w = view.shape[:2]
    ri = int(r) + 3
    ys, ye, xs, xe = max(0, cy - ri), min(h, cy + ri + 1), max(0, cx - ri), min(w, cx + ri + 1)
    if ye <= ys or xe <= xs:
        return
    yy, xx = np.mgrid[ys:ye, xs:xe]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(1.0, r)
    wob = 1 + 0.05 * np.sin(np.arctan2(yy - cy, xx - cx) * 7 + age * 0.9)
    d = d * wob
    th = BAYER[yy & 3, xx & 3] / 16.0
    for lo, hi, col, lv in ((0.0, 0.34, (255, 255, 244), 1.0), (0.34, 0.58, (184, 255, 206), 0.95), (0.58, 0.8, (150, 112, 234), 0.8),
                            (0.8, 1.0, (64, 40, 110), 0.65)):
        sel = (d >= lo) & (d < hi) & (th < lv * fade * (1 - 0.35 * u))
        view[ys:ye, xs:xe][sel] = col
    if u < 0.55:                                               # bright leading edge
        e = (d > 0.93) & (d <= 1.0) & (th < 0.9)
        view[ys:ye, xs:xe][e] = (255, 250, 230)


def fx_lines(view, x0, y0, age, s):
    """speed lines trailing behind a mover (dir = world direction of travel)"""
    n = s.get('n', 7)
    for i in range(n):
        o = (i - n / 2) * s.get('gap', 9)
        a = s['x'] - x0 - s['dir'] * s.get('len', 80) * 0.2
        b = a - s['dir'] * (s.get('len', 80) * (0.55 + 0.45 * ((i * 37) % 10) / 10)) * (1 - age / s['dur'])
        y = int(s['y'] - y0 + o)
        cv2.line(view, (int(a), y), (int(b), y), s.get('col', (226, 214, 255)), 1, cv2.LINE_8)


def fx_beam(view, x0, y0, age, s):
    """Scene 1 blast: horizontal green/violet beam from (xa,ya) to (xb,yb), re-issued every frame by the scene so the far
    end can follow the victim. thickness px; dithered violet sheath, mint body, white core, travelling bright bands."""
    xa, ya, xb, yb = s['xa'] - x0, s['ya'] - y0, s['xb'] - x0, s['yb'] - y0
    th = s['th'] * (1 + 0.08 * math.sin(s['t'] * 1.7))
    L = max(1.0, math.hypot(xb - xa, yb - ya))
    ux, uy = (xb - xa) / L, (yb - ya) / L
    h, w = view.shape[:2]
    x_lo, x_hi = int(max(0, min(xa, xb) - th)), int(min(w, max(xa, xb) + th))
    y_lo, y_hi = int(max(0, min(ya, yb) - th * 1.6)), int(min(h, max(ya, yb) + th * 1.6))
    if x_hi <= x_lo or y_hi <= y_lo:
        return
    yy, xx = np.mgrid[y_lo:y_hi, x_lo:x_hi]
    along = (xx - xa) * ux + (yy - ya) * uy
    across = np.abs(-(xx - xa) * uy + (yy - ya) * ux)
    inside = (along >= 0) & (along <= L)
    tap = 1.0 - 0.25 * (along / L)
    ph = BAYER[yy & 3, xx & 3] / 16.0
    for frac, col, lv in ((1.55, (90, 60, 170), 0.55), (1.0, (120, 240, 190), 0.95), (0.55, (205, 255, 225), 1.0), (0.24, (255, 255, 250), 1.0)):
        sel = inside & (across <= th * 0.5 * frac * tap) & (ph < lv)
        view[y_lo:y_hi, x_lo:x_hi][sel] = col
    band = inside & (across <= th * 0.5 * tap) & (((along - s['t'] * 22) % 46) < 6)
    view[y_lo:y_hi, x_lo:x_hi][band] = (255, 255, 255)


TIMED = dict(ring=fx_ring, orb=fx_orb, blast=fx_blast, lines=fx_lines, beam=fx_beam)


def draw_timed(view, x0, y0, f, effects):
    for e in effects:
        age = f - e['f0']
        if 0 <= age < e['dur']:
            TIMED[e['kind']](view, x0, y0, age, e)


# ============================================================================ aura / afterimage on a sprite
def aura(spr, cols, level, f, k=1.0):
    """RGBA layer (same size as spr) holding a flickering halo around the silhouette. Draw it BEHIND the sprite."""
    a = (spr[..., 3] > 0).astype(np.uint8)
    out = np.zeros_like(spr)
    if level <= 0.02:
        return out
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    ph = f % 4
    rings = []
    for rad, col, lv in ((max(2, int(4 * k + 2)), cols[0], 0.20), (max(2, int(2.5 * k + 1)), cols[1], 0.42), (1, cols[2], 0.8)):
        kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (rad * 2 + 1, rad * 2 + 1))
        d = cv2.dilate(a, kern)
        shift = int(round(1.5 + 1.5 * math.sin(f * 0.7 + rad)))              # flames lick upward
        d = np.roll(d, -shift, axis=0) | d
        rings.append((d, col, lv))
    for d, col, lv in rings:
        sel = (d > 0) & (BAYER[(yy + ph) & 3, (xx + ph) & 3] < lv * level * 16 * 1.4)
        out[sel] = tuple(col) + (255,)
    out[a > 0] = 0
    return out


def tinted_ghost(spr, col, level, phase=0):
    """dithered single-colour copy of a sprite, for afterimages"""
    h, w = spr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    out = np.zeros_like(spr)
    sel = (spr[..., 3] > 0) & (BAYER[(yy + phase) & 3, (xx + phase) & 3] < level * 16)
    out[sel] = tuple(col) + (255,)
    return out
