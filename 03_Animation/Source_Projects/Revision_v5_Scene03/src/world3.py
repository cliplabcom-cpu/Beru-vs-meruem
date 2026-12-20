"""
world3.py - v3 layered street. Same dimensions, palette and building generator as stage21.build_street (so the
look and the 64 px/m scale are unchanged), but split into layers so damage can persist:

  bg     sky, stars, far blocks            (never changes)
  B      buildings (KEY = transparent)     (wall holes are painted into it; a building can be removed and collapse)
  G      sidewalk, road, lamps, car        (in front of buildings)
  D      decal layer (RGBA)                (craters, cracks, blood, ichor, rubble, scorch - permanent)

compose() returns the visible window only. Everything is drawn with hard-edged pixels / Bayer dither, native res.
"""
import math
import numpy as np
import cv2
from envfix import LEGACY
from stage21 import (PPM, CW, CH, GY, m, box, building, lamp, hydrant, car, dither, BAYER, clamp)

KEY = (255, 0, 255)
WALLS = [(104, 66, 78), (78, 74, 108), (112, 86, 80), (66, 84, 100), (96, 78, 104)]
PLAN = [(6.0, 4), (5.5, 3), (7.0, 5), (5.0, 3), (6.5, 4), (6.0, 5)]
RUBBLE = [(150, 144, 160), (96, 90, 112), (60, 56, 76), (112, 86, 80), (78, 74, 108)]


def _bg(rng):
    img = np.zeros((CH, CW, 3), np.uint8)
    yy, xx = np.mgrid[0:CH, 0:CW]
    stops = [(0, (14, 10, 34)), (GY - m(9), (34, 20, 62)), (GY - m(4), (80, 44, 94)), (CH, (140, 70, 108))]
    col = np.stack([np.interp(np.arange(CH), [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], 1)
    b = (BAYER[yy & 3, xx & 3] - 7.5) / 16.0
    img[:] = np.clip(np.floor((col[yy] + b[..., None] * 9.0) / 9.0) * 9.0, 0, 255).astype(np.uint8)
    for _ in range(500):
        img[rng.integers(0, GY - m(7)), rng.integers(0, CW)] = (200, 190, 230)
    # moon, as in Scene 1 (it was part of the approved look)
    cv2.circle(img, (m(21.5), GY - m(12.6)), m(1.0), (226, 206, 176), -1, cv2.LINE_8)
    cv2.circle(img, (m(21.9), GY - m(12.9)), m(0.78), (238, 222, 194), -1, cv2.LINE_8)
    x = 0
    while x < CW:                                             # hazy far blocks (depth, not toys)
        w, h = int(rng.integers(m(3), m(6))), int(rng.integers(m(6), m(11)))
        box(img, x, GY - h, x + w, GY, (52, 34, 72))
        x += w + int(rng.integers(0, m(1)))
    return img


class World:
    def __init__(self, cars=(5.0,), seed=7, plan=PLAN, lamps=(2.0, 7.4, 16.8, 25.0), keep_cars=True):
        rng = np.random.default_rng(seed)
        self.rng = np.random.default_rng(seed + 100)
        self.bg = _bg(rng)
        self.B = np.full((CH, CW, 3), KEY, np.uint8)
        self.blds = []
        x, i = m(-0.5), 0
        while x < CW:
            w, fl = plan[i % len(plan)]
            x0 = max(0, x)
            building(self.B, rng, x0, w, fl, WALLS[i % len(WALLS)])
            top = GY - m(3.6 + 3.2 * (fl - 1) + 0.6)
            self.blds.append(dict(x0=x0, x1=x0 + m(w), top=top, floors=fl, wall=WALLS[i % len(WALLS)], gone=False))
            x += m(w) + m(0.35)
            i += 1
        G = np.full((CH, CW, 3), KEY, np.uint8)
        box(G, 0, GY - 16, CW, GY - 4, (104, 98, 118))
        for sx in range(0, CW, m(1.0)):
            box(G, sx, GY - 16, sx + 2, GY - 4, (80, 74, 94))
        box(G, 0, GY - 4, CW, GY + 2, (150, 144, 160))
        box(G, 0, GY + 2, CW, CH, (50, 46, 66))
        dither(G, GY + 2, CH, 0, CW, (60, 55, 76), 0.2)
        for sx in range(0, CW, m(3.0)):
            box(G, sx, GY + m(0.85), sx + m(1.5), GY + m(0.85) + 6, (190, 170, 110))
        for lx in lamps:
            lamp(G, m(lx))
        hydrant(G, m(17.5))
        for cx in cars:
            car(G, m(cx), GY)
        self.G = G
        self.D = np.zeros((CH, CW, 4), np.uint8)
        self.mB = (self.B != KEY).any(2)
        self.mG = (self.G != KEY).any(2)
        self.sched = []            # (frame, kind, args)
        self.dyn = []              # collapsing buildings
        self.log = []              # (frame, text) for the effects report

    # ---------------------------------------------------------------- damage painted into the decal layer
    def _d(self, x, y, col, a=255):
        if 0 <= x < CW and 0 <= y < CH:
            self.D[y, x] = tuple(col) + (a,)

    def crack(self, x, y, length, n=7):
        rng = self.rng
        for _ in range(n):
            p = np.array([x, y], float)
            a = rng.uniform(-0.25, 0.25) + (0 if rng.random() < .5 else math.pi)
            for _ in range(int(rng.integers(2, 5))):
                q = p + np.array([math.cos(a), abs(math.sin(a)) * 0.5 + 0.08]) * rng.uniform(length * .15, length * .4)
                cv2.line(self.D, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), (22, 18, 34, 255), 1, cv2.LINE_8)
                p, a = q, a + rng.uniform(-0.5, 0.5)

    def crater(self, x, r_m, depth=1.0):
        """dark pit in the road with a raised broken rim and chunks, plus cracks. x is in PIXELS (V3/V4 callers passed metres: the crater bug)."""
        if not LEGACY and not 0 <= x < CW:
            raise ValueError('crater x must be world pixels in 0..%d, got %r' % (CW, x))
        if not LEGACY and x < 24:
            raise ValueError('crater x=%r looks like metres, not pixels' % x)
        r = int(r_m * PPM)
        cy = GY + 6
        cv2.ellipse(self.D, (int(x), cy), (r + 4, int(10 * depth) + 6), 0, 0, 360, (150, 144, 160, 255), -1, cv2.LINE_8)
        cv2.ellipse(self.D, (int(x), cy + 1), (r, int(9 * depth) + 3), 0, 0, 360, (28, 24, 40, 255), -1, cv2.LINE_8)
        cv2.ellipse(self.D, (int(x), cy + 2), (int(r * .6), int(5 * depth) + 1), 0, 0, 360, (16, 13, 26, 255), -1, cv2.LINE_8)
        yy, xx = np.mgrid[cy - 12:cy + 16, int(x) - r - 6:int(x) + r + 7]
        sel = (((xx - x) / (r + 6.0)) ** 2 + ((yy - cy) / 14.0) ** 2 <= 1) & (BAYER[yy & 3, xx & 3] < 4) & (self.D[yy, xx, 3] == 0)
        self.D[yy[sel], xx[sel]] = (60, 55, 76, 255)
        self.crack(x, GY + 2, r * 2.2)
        self.rubble(x - r, x + r, 0.35 + 0.25 * r_m, count=int(8 + r_m * 8))

    def rubble(self, xa, xb, h_m, count=24, base=None):
        rng = self.rng
        base = GY - 1 if base is None else base
        for _ in range(count):
            cx = rng.uniform(xa, xb)
            u = abs((cx - (xa + xb) / 2) / max(1, (xb - xa) / 2))
            hh = max(2, int(h_m * PPM * (1 - u * 0.8) * rng.uniform(0.35, 1.0)))
            w = int(rng.integers(3, 10))
            col = RUBBLE[int(rng.integers(len(RUBBLE)))]
            y1 = base - int(rng.integers(0, max(1, hh // 2)))
            cv2.rectangle(self.D, (int(cx), y1 - hh // 2), (int(cx) + w, y1), col + (255,), -1, cv2.LINE_8)
            cv2.line(self.D, (int(cx), y1 - hh // 2), (int(cx) + w, y1 - hh // 2), (200, 196, 214, 255), 1, cv2.LINE_8)

    def stain(self, x, y, col, r, level=0.55):
        """dithered pool / splatter on the road or wall (blood, ichor)"""
        r = int(r)
        yy, xx = np.mgrid[int(y) - r // 2 - 1:int(y) + r // 2 + 2, int(x) - r:int(x) + r + 1]
        ok = (yy >= 0) & (yy < CH) & (xx >= 0) & (xx < CW)
        sel = ok & (((xx - x) / max(1, r)) ** 2 + ((yy - y) / max(1.0, r / 2.2)) ** 2 <= 1) & (BAYER[yy & 3, xx & 3] < level * 16)
        self.D[yy[sel], xx[sel]] = tuple(col) + (255,)

    def scorch(self, x, y, r, squash=1.0):
        """dithered burn mark; squash < 1 flattens it into an ellipse so it lies on the road instead of standing like a disc"""
        ry = max(1, int(r * squash))
        yy, xx = np.mgrid[int(y) - ry:int(y) + ry + 1, int(x) - r:int(x) + r + 1]
        sel = (((xx - x) / r) ** 2 + ((yy - y) / ry) ** 2 <= 1) & (BAYER[yy & 3, xx & 3] < 9)
        self.D[yy[sel], xx[sel]] = (20, 16, 30, 255)

    def hole(self, x, y, r_px):
        """punch through a facade: dark interior, jagged brick rim, hanging debris below"""
        rng = self.rng
        ang = np.linspace(0, 2 * math.pi, 14, endpoint=False)
        rad = r_px * rng.uniform(0.7, 1.15, len(ang))
        pts = np.array([(x + math.cos(a) * r * 0.82, y + math.sin(a) * r * 1.0) for a, r in zip(ang, rad)], np.int32)
        rim = np.array([(x + math.cos(a) * (r + 5) * 0.82, y + math.sin(a) * (r + 6)) for a, r in zip(ang, rad)], np.int32)
        cv2.fillPoly(self.B, [rim], (150, 130, 130), cv2.LINE_8)
        cv2.fillPoly(self.B, [pts], (22, 18, 30), cv2.LINE_8)
        cv2.fillPoly(self.B, [(pts * 0.0 + np.array([x, y]) + (pts - np.array([x, y])) * 0.55).astype(np.int32)], (12, 9, 18), cv2.LINE_8)
        for _ in range(7):
            a = rng.uniform(0, 2 * math.pi)
            p0 = (int(x + math.cos(a) * r_px), int(y + math.sin(a) * r_px))
            p1 = (int(x + math.cos(a) * r_px * 1.9), int(y + math.sin(a) * r_px * 1.9))
            cv2.line(self.B, p0, p1, (28, 22, 36), 1, cv2.LINE_8)
        self.mB = (self.B != KEY).any(2)
        self.rubble(x - r_px, x + r_px, 0.5, count=14)

    # ---------------------------------------------------------------- buildings falling
    def building_at(self, x_px):
        for i, b in enumerate(self.blds):
            if b['x0'] <= x_px < b['x1'] and not b['gone']:
                return i
        return None

    def collapse(self, bi, f0, dur=30, lean=0):
        self.sched.append((f0, 'collapse', (bi, dur, lean)))

    def step(self, f, fx):
        for s in [s for s in self.sched if s[0] == f]:
            _, kind, (bi, dur, lean) = s
            b = self.blds[bi]
            if b['gone']:
                continue
            b['gone'] = True
            crop = self.B[b['top']:GY, b['x0']:b['x1']].copy()
            self.B[b['top']:GY, b['x0']:b['x1']] = KEY
            self.mB[b['top']:GY, b['x0']:b['x1']] = False
            self.dyn.append(dict(b=b, crop=crop, f0=f, dur=dur, lean=lean, off=self.rng.uniform(0.75, 1.25, crop.shape[1]), done=False))
            self.log.append((f, 'building %d collapse (%d floors)' % (bi, b['floors'])))
        for d in self.dyn:
            if d['done']:
                continue
            u = (f - d['f0']) / d['dur']
            b = d['b']
            if u >= 1.0:
                d['done'] = True
                self.rubble(b['x0'] - 10, b['x1'] + 10, 2.4 + 0.25 * b['floors'], count=int(b['x1'] - b['x0']) // 3 + 30, base=GY + 2)
                self.stain(b['x0'] + (b['x1'] - b['x0']) // 2, GY + 8, (60, 55, 76), (b['x1'] - b['x0']) // 2, 0.5)
                fx.plume((b['x0'] + b['x1']) / 2, GY - 8, 6, (b['x1'] - b['x0']) / 3)
                continue
            if f > d['f0'] and u < 0.95:
                for _ in range(2 + int(5 * u)):
                    x = self.rng.uniform(b['x0'], b['x1'])
                    y = b['top'] + (GY - b['top']) * (u * u) * self.rng.uniform(0.7, 1.0)
                    fx.debris(x, y, 2, 2.5, dirx=d['lean'] * 0.5, cols=((150, 144, 160), (96, 90, 112), (112, 86, 80)))
                if f % 2 == 0:
                    fx.plume(self.rng.uniform(b['x0'], b['x1']), GY - 6 - self.rng.uniform(0, 20), 1, 14)

    # ---------------------------------------------------------------- scene hand-off (Scene 2 starts from Scene 1's street)
    def save(self, path):
        import json
        np.savez_compressed(path, B=self.B, D=self.D, blds=json.dumps(self.blds), rngstate=json.dumps(self.rng.bit_generator.state, default=int))

    def load(self, path):
        import json
        z = np.load(path, allow_pickle=False)
        self.B[:], self.D[:] = z['B'], z['D']
        self.blds = json.loads(str(z['blds']))
        for b in self.blds:
            b['wall'] = tuple(b['wall'])
        self.mB = (self.B != KEY).any(2)
        # buildings that were collapsing are finished (no animation state is carried): Scene 2 shows them as rubble
        self.dyn = []

    # ---------------------------------------------------------------- composition
    def compose(self, f, x0, y0, vw, vh):
        view = self.bg[y0:y0 + vh, x0:x0 + vw].copy()
        s = self.mB[y0:y0 + vh, x0:x0 + vw]
        view[s] = self.B[y0:y0 + vh, x0:x0 + vw][s]
        for d in self.dyn:
            if d['done']:
                continue
            u = clamp((f - d['f0']) / d['dur'], 0, 1)
            p = u * u * (3 - 2 * u) if u < 0.5 else 0.5 + (u - 0.5) * 1.0 + 0.0
            p = clamp(u ** 2.0, 0, 1)                           # gravity: slow start, fast finish
            b, crop = d['b'], d['crop']
            H = crop.shape[0]
            sink = p * H * 1.02
            for c in range(crop.shape[1]):
                dy = int(sink * d['off'][c])
                sx = int(d['lean'] * p * (crop.shape[0] - dy) / 40.0)
                X = b['x0'] + c + sx - x0
                if not (0 <= X < vw):
                    continue
                col = crop[:, c]
                ys = b['top'] + dy + np.arange(H)
                ok = (ys < GY) & (ys >= y0) & (ys < y0 + vh) & (col != np.array(KEY)).any(1)
                view[ys[ok] - y0, X] = col[ok]
        s = self.mG[y0:y0 + vh, x0:x0 + vw]
        view[s] = self.G[y0:y0 + vh, x0:x0 + vw][s]
        a = self.D[y0:y0 + vh, x0:x0 + vw, 3] > 0
        view[a] = self.D[y0:y0 + vh, x0:x0 + vw, :3][a]
        return view
