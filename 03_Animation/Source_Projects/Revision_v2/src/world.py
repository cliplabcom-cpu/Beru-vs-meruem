"""
world.py - background, persistent damage, particle FX, camera and dialogue for Scene 2.
Native canvas 640x360 (same as Scene 1); final export is a 3x nearest-neighbour upscale.
"""
import math
import random
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from pixrig import GROUND, BAYER, BLOOD_M, BLOOD_B

VW, VH = 640, 360
WW, WH = 1900, 560
SKY_UP = 260          # how far the camera may rise above the world canvas
ROAD_TOP = 522            # y where fighters' feet stand
FONT_PATH = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'


def _bayer(h, w, oy=0, ox=0):
    yy, xx = np.mgrid[0:h, 0:w]
    return BAYER[(yy + oy) & 3, (xx + ox) & 3]


# ============================================================================= background
def _ramp_sky():
    stops = [(0, (16, 9, 39)), (150, (12, 8, 30)), (250, (30, 18, 58)), (330, (72, 40, 90)), (395, (128, 62, 106)), (560, (128, 62, 106))]
    ys = np.arange(WH)
    cols = np.zeros((WH, 3))
    for c in range(3):
        cols[:, c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])
    step = 9.0
    b = (_bayer(WH, WW) - 7.5) / 16.0
    img = np.zeros((WH, WW, 3), np.float32)
    for c in range(3):
        img[..., c] = np.floor((cols[:, c][:, None] + b * step) / step) * step
    return np.clip(img, 0, 255).astype(np.uint8)


# SCALE: one storey = 7 px. Fighters stand ~170 px = ~24 storeys; ordinary buildings are 5-14 storeys.
FLOOR = 7
BASE = 508                # street line of the main building row


def _a(c, img):
    return tuple(c) + ((255,) if img.shape[2] == 4 else ())


def _building(img, x, w, base, top, col, rng, lit=0.10, windows=True):
    """Small-scale building: 2x3 px windows on a 5x7 grid, roof clutter, occasional broken roofline."""
    dark = tuple(max(0, c - 14) for c in col)
    hi = tuple(min(255, c + 16) for c in col)
    cv2.rectangle(img, (x, top), (x + w - 1, base), _a(col, img), -1)
    cv2.rectangle(img, (x + w - max(3, w // 6), top), (x + w - 1, base), _a(dark, img), -1)
    cv2.line(img, (x, top), (x, base), _a(hi, img), 1)
    cv2.line(img, (x, top), (x + w - 1, top), _a(hi, img), 1)
    if windows:
        for wy in range(top + 4, base - 5, FLOOR):
            for wx in range(x + 3, x + w - 4, 5):
                c = (232, 164, 86) if rng.random() < lit else (21, 19, 34)
                img[wy:wy + 3, wx:wx + 2] = _a(c, img)
    kind = rng.random()
    if kind < 0.30 and w > 14:                    # water tank
        tx = x + rng.randint(3, w - 10)
        cv2.rectangle(img, (tx, top - 7), (tx + 6, top - 3), _a(dark, img), -1)
        img[top - 2:top, tx + 1] = _a(dark, img)
        img[top - 2:top, tx + 5] = _a(dark, img)
    elif kind < 0.55:                             # antenna mast
        ax = x + rng.randint(2, max(3, w - 3))
        cv2.line(img, (ax, top), (ax, top - rng.randint(5, 13)), _a(dark, img), 1)
    elif kind < 0.78:                             # broken roof (abandoned city)
        bx = x + rng.randint(0, max(1, w - 10))
        cv2.fillPoly(img, [np.array([(bx, top), (bx + 4, top + rng.randint(4, 9)), (bx + 6, top + 2), (bx + 10, top)], np.int32)], (0, 0, 0, 0) if img.shape[2] == 4 else (60, 35, 84), cv2.LINE_8)


class World:
    """Parallax layers plus the mutable 'near' and 'fg' layers where all persistent damage lives."""

    def __init__(self, seed=11, landmarks=((978, 44, 118),)):
        rng = random.Random(seed)
        self.rng = rng
        far = _ramp_sky()
        r2 = np.random.RandomState(seed)
        for _ in range(190):
            x, y = r2.randint(0, WW), r2.randint(0, 340)
            far[y, x] = (200, 200, 235) if r2.rand() > 0.15 else (255, 255, 255)
        cv2.circle(far, (700, 160), 21, (240, 226, 190), -1, cv2.LINE_8)          # moon (as in Scene 1)
        cv2.circle(far, (708, 168), 5, (214, 198, 160), -1, cv2.LINE_8)
        cv2.circle(far, (692, 152), 3, (214, 198, 160), -1, cv2.LINE_8)
        cv2.ellipse(far, (700, 160), (21, 21), 0, 40, 160, (200, 184, 150), 2)
        x = -10
        while x < WW:                                                             # horizon skyline, hazy
            w = rng.randint(8, 22)
            h = rng.randint(10, 40)
            cv2.rectangle(far, (x, 420 - h), (x + w, 560), (50, 35, 80), -1)
            for _ in range(rng.randint(0, 3)):
                far[420 - h + rng.randint(2, max(3, h - 2)), x + rng.randint(0, w) if x + w < WW and x >= 0 else 5] = (178, 120, 92)
            x += w + rng.randint(-2, 4)
        self.far = far
        mid = np.zeros((WH, WW, 4), np.uint8)
        x = -10
        while x < WW:
            w = rng.randint(14, 34)
            h = rng.randint(18, 56)
            _building(mid, x, w, 540, 474 - h, (45, 39, 80), rng, lit=0.05)
            x += w + rng.randint(0, 7)
        self.mid = mid

        # ground: sidewalk, boulevard, tiny cars and lamps for scale
        near = np.zeros((WH, WW, 4), np.uint8)
        cv2.rectangle(near, (0, BASE), (WW, 513), (84, 80, 108, 255), -1)
        cv2.line(near, (0, 513), (WW, 513), (110, 106, 136, 255), 1)
        cv2.rectangle(near, (0, 514), (WW, WH), (62, 59, 81, 255), -1)
        for dx in range(0, WW, 22):
            near[536, dx:dx + 9] = (150, 144, 96, 255)
        for _ in range(160):
            px, py = rng.randint(0, WW - 8), rng.randint(516, WH - 3)
            near[py, px:px + rng.randint(2, 7)] = (50, 47, 68, 255)
        self.ground = near.copy()

        self.buildings = []
        x = 6
        marks = sorted(landmarks)
        while x < WW - 20:
            w = rng.randint(22, 50)
            h = rng.randint(5, 13) * FLOOR
            col = rng.choice([(60, 55, 87), (66, 58, 92), (54, 50, 82), (70, 60, 88)])
            m = next((m for m in marks if x <= m[0] + m[1] and x + w >= m[0]), None)
            if m:
                x, w, h, col = m[0], m[1], m[2], (72, 66, 104)
                marks.remove(m)
            self.buildings.append(dict(layer='near', x=x, w=w, base=BASE, top=BASE - h, col=col, down=False))
            x += w + rng.randint(1, 9)
        for b in self.buildings:
            _building(near, b['x'], b['w'], b['base'], b['top'], b['col'], rng)
        for lx in range(40, WW - 20, 96):          # street lamps (2 storeys)
            lx += rng.randint(-12, 12)
            cv2.line(near, (lx, 512), (lx, 498), (30, 28, 48, 255), 1)
            near[497:499, lx:lx + 3] = (232, 164, 86, 255)
        for cx in range(70, WW - 50, 128):         # abandoned cars
            cx += rng.randint(-30, 30)
            col = rng.choice([(30, 26, 50, 255), (92, 48, 60, 255), (46, 66, 92, 255)])
            cv2.rectangle(near, (cx, 515), (cx + 11, 517), col, -1)
            cv2.rectangle(near, (cx + 3, 513), (cx + 8, 514), col, -1)
            near[518, cx + 2] = near[518, cx + 9] = (10, 8, 18, 255)
        self.near = near

        fg = np.zeros((WH, WW + 120, 4), np.uint8)  # foreground rooftops: pass in front of the fighters' feet
        x = 0
        while x < WW + 60:
            w = rng.randint(20, 44)
            h = rng.randint(3, 5) * FLOOR + rng.randint(0, 4)
            _building(fg, x, w, WH - 1, WH - h, (40, 34, 66), rng, lit=0.07)
            self.buildings.append(dict(layer='fg', x=x, w=w, base=WH - 1, top=WH - h, col=(40, 34, 66), down=False))
            x += w + rng.randint(20, 90)
        self.fg = fg
        self.falling = []
        self.near_sel = None
        self.stain_log = []

    # ---------------------------------------------------------------- destruction
    def smash(self, x0, x1, layer='near', y=None, instant=False):
        """Collapse every standing building of a layer that overlaps [x0, x1] (and reaches height y)."""
        hit = []
        for b in self.buildings:
            if b['down'] or b.get('hold') or b['layer'] != layer or b['x'] > x1 or b['x'] + b['w'] < x0 or (y is not None and b['top'] > y):
                continue
            b['down'] = True
            img = getattr(self, layer)
            ax, bx_ = max(0, b['x']), min(img.shape[1], b['x'] + b['w'])
            top = max(0, b['top'] - 14)
            end = min(b['base'], 512)
            job = dict(b=b, ax=ax, bx=bx_, top=top, end=b['base'], sprite=img[top:b['base'] + 1, ax:bx_].copy(),
                       drop=0.0, v=0.4, goal=(b['base'] - b['top']) * 0.76, seed=b['x'])
            self.falling.append(job)
            hit.append(job)
        if instant:
            while self.falling:
                self.step_destruction(None)
        return hit

    def step_destruction(self, fx):
        for job in list(self.falling):
            b, layer = job['b'], job['b']['layer']
            img = getattr(self, layer)
            ax, bx_, top, end = job['ax'], job['bx'], job['top'], job['end']
            job['v'] += 0.17          # slow start, ~30 frames: big masses read as falling slowly
            job['drop'] = min(job['goal'], job['drop'] + job['v'])
            d = int(job['drop'])
            # restore what is behind the building, then draw the sinking, breaking shell
            region = img[top:end + 1, ax:bx_]
            region[:] = 0
            if layer == 'near':
                region[:] = self.ground[top:end + 1, ax:bx_]
            spr = job['sprite']
            keep = spr.shape[0] - d
            if keep > 0:
                part = spr[:keep].copy()
                rr = random.Random(job['seed'])
                cut = 0
                for cx in range(part.shape[1]):            # jagged broken crown, deeper as it falls
                    cut = max(0, min(int(d * 0.45), cut + rr.randint(-3, 3)))
                    part[:cut + int((b['top'] - top) + 2 if d > 6 else 0), cx] = 0
                m = part[..., 3] > 0
                region[d:][m] = part[m]
            rr = random.Random(job['seed'] + 7)
            pile = int(4 + job['drop'] * 0.12)
            for _ in range(int(job['drop'] * 1.2) + 6):    # rubble heap grows at the foot
                px = rr.randint(ax - 5, bx_ + 4)
                py = end - int(rr.random() ** 2 * pile) - 1
                c = rr.choice([(80, 76, 104), (52, 48, 78), (100, 96, 126), b['col']])
                cv2.rectangle(img, (px, py), (px + rr.randint(1, 4), py + rr.randint(1, 3)), c + (255,), -1)
            mid_x = (ax + bx_) / 2.0
            if fx is not None:
                py = min(end - 2, 534)
                fx.dust(mid_x, py, n=2, r0=4, r1=15, spread=(bx_ - ax) * 0.7, life=(14, 30), rise=0.5)
                if job['drop'] < job['goal']:
                    fx.debris(mid_x, min(b['top'] + job['drop'], 500), 3, spread=180, speed=(1, 3.5))
            if job['drop'] >= job['goal']:
                self.falling.remove(job)

    # ---------------------------------------------------------------- persistent damage
    def hole(self, cx, cy, r, seed=0, depth=True):
        """Punch an irregular hole through a facade (building above y=506) + radiating cracks."""
        rr = random.Random(seed)
        pts = []
        n = 12
        for i in range(n):
            a = 2 * math.pi * i / n
            rad = r * rr.uniform(0.72, 1.18)
            pts.append((cx + math.cos(a) * rad * 0.8, cy + math.sin(a) * rad * 1.1))
        poly = np.round(np.array(pts)).astype(np.int32)
        m = np.zeros(self.near.shape[:2], np.uint8)
        cv2.fillPoly(m, [poly], 255, cv2.LINE_8)
        m[506:] = 0
        sel = (m > 0) & (self.near[..., 3] > 0)
        self.near[sel] = (12, 10, 24, 255)
        # dithered depth shadow inside
        ys, xs = np.where(sel)
        bay = BAYER[ys & 3, xs & 3]
        d = (cy - ys + r) / (2.0 * r)
        mid = bay < (d.clip(0, 1) * 10)
        self.near[ys[mid], xs[mid]] = (24, 20, 44, 255)
        # broken rim
        rim = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))) > 0
        rim = rim & ~(m > 0) & (self.near[..., 3] > 0)
        rim[506:] = False
        ys, xs = np.where(rim)
        keep = ((xs * 7 + ys * 3) % 5) < 3
        self.near[ys[keep], xs[keep]] = (88, 82, 116, 255)
        for _ in range(7):
            a = rr.uniform(0, 2 * math.pi)
            l0 = r * 0.9
            l1 = l0 + rr.randint(10, 30)
            p0 = (cx + math.cos(a) * l0, cy + math.sin(a) * l0 * 1.1)
            p1 = (cx + math.cos(a) * l1 + rr.randint(-4, 4), cy + math.sin(a) * l1 * 1.1)
            if p0[1] < 505 and p1[1] < 505:
                cv2.line(self.near, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), (26, 22, 46, 255), 1)

    def crater(self, x, w=34, seed=0):
        rr = random.Random(seed)
        y = ROAD_TOP + 12
        cv2.ellipse(self.near, (int(x), y), (w // 2, 7), 0, 0, 360, (36, 34, 52, 255), -1)
        cv2.ellipse(self.near, (int(x), y - 1), (w // 2 + 2, 8), 0, 180, 360, (96, 92, 120, 255), 1)
        for _ in range(13):
            a = rr.uniform(0, math.pi * 2)
            l = rr.randint(w // 2, int(w * 1.6))
            cv2.line(self.near, (int(x), y), (int(x + math.cos(a) * l), int(y + math.sin(a) * l * 0.35)), (38, 36, 54, 255), 1)
        for _ in range(8):
            px, py = int(x + rr.randint(-w // 2, w // 2)), y + rr.randint(-4, 6)
            cv2.rectangle(self.near, (px, py), (px + rr.randint(1, 3), py + rr.randint(1, 2)), (96, 92, 124, 255), -1)

    def splat(self, x, y, cols, r=1, rr=None):
        rr = rr or self.rng
        x, y = int(x), int(y)
        if not (0 < x < WW - 4 and 505 < y < WH - 2):
            return
        for _ in range(1 + r * 2):
            ox, oy = rr.randint(-r - 1, r + 1), rr.randint(-1, 1)
            c = cols[rr.randint(0, 1)] if rr.random() < 0.8 else cols[0]
            self.near[min(WH - 1, y + oy), x + ox] = c + (255,)

    def pool(self, x, cols, w=8):
        y = ROAD_TOP + 10
        cv2.ellipse(self.near, (int(x), y), (w, 2), 0, 0, 360, cols[0] + (255,), -1)
        cv2.ellipse(self.near, (int(x - 1), y - 1), (max(2, w - 3), 1), 0, 0, 360, cols[1] + (255,), -1)

    def rubble(self, x, y, rr=None):
        rr = rr or self.rng
        c = rr.choice([(80, 76, 104), (52, 48, 78), (100, 96, 126)])
        w, h = rr.randint(1, 4), rr.randint(1, 3)
        x, y = int(x), int(min(y, ROAD_TOP + 16))
        if 0 < x < WW - 6:
            cv2.rectangle(self.near, (x, y), (x + w, y + h), c + (255,), -1)

    # ---------------------------------------------------------------- compose a view window
    def compose(self, x0, y0, vw, vh):
        """Return RGB view of size (vh, vw) with parallax; x0,y0 = world coords of top-left."""
        if y0 < 0:
            up = min(int(-y0), vh)
            low = self.compose(x0, 0, vw, vh)
            out = np.zeros_like(low)
            b = (_bayer(up, vw, int(x0 * 0.3), -up) - 7.5) / 16.0    # same dither as _ramp_sky, no seam
            out[:up] = np.clip(np.floor((np.array((16, 9, 39)) + b[..., None] * 9.0) / 9.0) * 9.0, 0, 255)
            out[up:] = low[:vh - up]
            for i in range(420):                          # stars fixed in world space
                sx, sy = (i * 977) % WW - int(x0), up - 1 - (i * 131) % SKY_UP
                if 0 <= sx < vw and 0 <= sy < up:
                    out[sy, sx] = (150, 140, 190) if i % 4 else (230, 225, 250)
            self.near_sel = np.concatenate([np.zeros((up, vw), bool), self.near_sel[:vh - up]])
            return out
        out = np.zeros((vh, vw, 3), np.uint8)

        def crop(layer, ox, oy):
            ox, oy = int(ox), int(oy)
            H, W = layer.shape[:2]
            res = np.zeros((vh, vw, layer.shape[2]), np.uint8)
            sx0, sy0 = max(0, ox), max(0, oy)
            sx1, sy1 = min(W, ox + vw), min(H, oy + vh)
            if sx1 > sx0 and sy1 > sy0:
                res[sy0 - oy:sy1 - oy, sx0 - ox:sx1 - ox] = layer[sy0:sy1, sx0:sx1]
            return res

        out[:] = crop(self.far, x0 * 0.3, y0 * 0.55)[..., :3]
        m = crop(self.mid, x0 * 0.65, y0 * 0.85)
        sel = m[..., 3] > 0
        out[sel] = m[sel][:, :3]
        n = crop(self.near, x0, y0)
        sel = n[..., 3] > 0
        out[sel] = n[sel][:, :3]
        rows = (np.arange(vh) + int(y0)) < BASE
        self.near_sel = sel & rows[:, None]
        return out

    def compose_fg(self, view, x0, y0):
        vh, vw = view.shape[:2]
        ox, oy = int(x0 * 1.06), int(y0)
        sub = self.fg[max(0, oy):max(0, oy + vh), max(0, ox):ox + vw]
        h, w = sub.shape[:2]
        top = max(0, -oy)
        h = min(h, vh - top)
        sel = sub[:h, :, 3] > 0
        view[top:top + h, :w][sel] = sub[:h, :, :3][sel]


# ============================================================================= FX
class FX:
    def __init__(self, world, seed=5):
        self.world = world
        self.rng = random.Random(seed)
        self.parts = []     # moving particles
        self.shapes = []    # timed shapes (rings, stars, smears, clouds, lines)
        self.cues = []      # sound cues (frame, name, x)

    # ----- emitters
    def blood(self, x, y, n, cols, dirx=1, spread=70, speed=(2.0, 6.5), up=0.4, stick=True, size=(1, 2)):
        r = self.rng
        for _ in range(n):
            a = math.radians(r.uniform(-spread, spread)) + (0 if dirx > 0 else math.pi)
            s = r.uniform(*speed)
            self.parts.append(dict(k='blood', x=x + r.uniform(-2, 2), y=y + r.uniform(-2, 2), vx=math.cos(a) * s,
                                   vy=math.sin(a) * s - up * s, g=0.42, life=60, age=0, col=cols[r.choice([0, 1, 1, 2])],
                                   sz=r.randint(*size), stick=stick, cols=cols))

    def debris(self, x, y, n, dirx=1, spread=80, speed=(2, 7), cols=((88, 82, 116), (58, 54, 86), (110, 104, 140))):
        r = self.rng
        for _ in range(n):
            a = math.radians(r.uniform(-spread, spread)) + (0 if dirx > 0 else math.pi)
            s = r.uniform(*speed)
            self.parts.append(dict(k='debris', x=x + r.uniform(-4, 4), y=y + r.uniform(-4, 4), vx=math.cos(a) * s,
                                   vy=math.sin(a) * s - 2.5, g=0.38, life=80, age=0, col=r.choice(cols), sz=r.randint(1, 3),
                                   stick=True, cols=cols))

    def spark(self, x, y, n=8, col=(255, 236, 160), speed=(3, 9)):
        r = self.rng
        for _ in range(n):
            a = r.uniform(0, 2 * math.pi)
            s = r.uniform(*speed)
            self.parts.append(dict(k='spark', x=x, y=y, vx=math.cos(a) * s, vy=math.sin(a) * s, g=0.15, life=r.randint(4, 9),
                                   age=0, col=col, sz=1, stick=False, cols=None))

    def dust(self, x, y, n=6, r0=4, r1=16, life=(16, 28), col=(150, 138, 164), spread=14, rise=0.35, vx=0.0):
        r = self.rng
        for _ in range(n):
            self.shapes.append(dict(k='dust', x=x + r.uniform(-spread, spread), y=y + r.uniform(-4, 2), vx=vx * r.uniform(0.4, 1) + r.uniform(-0.5, 0.5),
                                    vy=-rise * r.uniform(0.5, 1.4), r0=r0 * r.uniform(0.7, 1.2), r1=r1 * r.uniform(0.7, 1.2), life=r.randint(*life), age=0, col=col))

    def ring(self, x, y, r1=40, life=10, col=(255, 236, 170), th=1, r0=2, ell=1.0):
        self.shapes.append(dict(k='ring', x=x, y=y, r0=r0, r1=r1, life=life, age=0, col=col, th=th, ell=ell))

    def star(self, x, y, size=24, life=4, col=(255, 250, 220), spikes=8):
        self.shapes.append(dict(k='star', x=x, y=y, r1=size, life=life, age=0, col=col, spikes=spikes))

    def smear(self, pts, cols, life=5, th=3):
        self.shapes.append(dict(k='smear', pts=pts, cols=cols, life=life, age=0, th=th))

    def slash3(self, x, y, ang, length=30, curve=0.5, life=5, cols=((255, 255, 255), (190, 150, 255), (120, 80, 200)), sep=5):
        """Beru's three-claw rake: 3 parallel arcs."""
        for i in (-1, 0, 1):
            pts = []
            for t in np.linspace(-0.5, 0.5, 9):
                a = math.radians(ang)
                d = np.array([math.cos(a), math.sin(a)])
                nrm = np.array([-d[1], d[0]])
                p = np.array([x, y]) + d * t * length + nrm * (i * sep + curve * 10 * (t * t - 0.25))
                pts.append(p)
            self.smear(pts, cols, life=life, th=2)

    def lines(self, x, y, dirx, n=8, length=(30, 80), life=4, col=(220, 210, 255), spread=40):
        r = self.rng
        for _ in range(n):
            yy = y + r.uniform(-spread, spread)
            L = r.uniform(*length)
            self.shapes.append(dict(k='line', x=x - dirx * r.uniform(0, 20), y=yy, L=L, dirx=dirx, life=life, age=0, col=col))

    def cue(self, frame, name, x=None, vol=1.0):
        self.cues.append((frame, name, x, vol))

    # ----- sim
    def step(self):
        w = self.world
        for p in self.parts:
            p['age'] += 1
            p['vy'] += p['g']
            p['x'] += p['vx']
            p['y'] += p['vy']
            if p['k'] in ('blood', 'debris') and p['y'] >= ROAD_TOP + self.rng.randint(-2, 14) and p['vy'] > 0:
                if p['k'] == 'debris' and p['sz'] >= 2 and p.get('bounced', 0) < 1:
                    p['vy'] *= -0.35
                    p['vx'] *= 0.6
                    p['bounced'] = 1
                    p['y'] = ROAD_TOP + 2
                else:
                    if p['stick']:
                        if p['k'] == 'blood':
                            w.splat(p['x'], p['y'], p['cols'], r=p['sz'] - 1, rr=self.rng)
                        else:
                            w.rubble(p['x'], p['y'], self.rng)
                    p['life'] = 0
            if p['age'] > p['life']:
                p['life'] = 0
        self.parts = [p for p in self.parts if p['life'] > 0 and p['age'] <= p['life']]
        for s in self.shapes:
            s['age'] += 1
            if s['k'] == 'dust':
                s['x'] += s['vx']
                s['y'] += s['vy']
        self.shapes = [s for s in self.shapes if s['age'] <= s['life']]

    # ----- draw (onto RGB view; coordinates offset by x0,y0)
    def draw(self, view, x0, y0):
        H, W = view.shape[:2]

        def inb(x, y, m=40):
            return -m < x - x0 < W + m and -m < y - y0 < H + m

        for s in self.shapes:
            k = s['k']
            t = s['age'] / max(1, s['life'])
            if k == 'dust' and inb(s['x'], s['y'], 40):
                r = s['r0'] + (s['r1'] - s['r0']) * (t ** 0.6)
                lvl = max(0.05, 0.75 * (1 - t))
                self._dcircle(view, s['x'] - x0, s['y'] - y0, r, s['col'], lvl)
            elif k == 'ring' and inb(s['x'], s['y'], 80):
                r = s['r0'] + (s['r1'] - s['r0']) * (1 - (1 - t) ** 2)
                c = tuple(int(v) for v in s['col'])
                cv2.ellipse(view, (int(s['x'] - x0), int(s['y'] - y0)), (int(r), max(1, int(r * s['ell']))), 0, 0, 360, c, s['th'], cv2.LINE_8)
            elif k == 'star' and inb(s['x'], s['y'], 60):
                r = s['r1'] * (1.0 if t < 0.4 else 0.6)
                n = s['spikes']
                pts = []
                for i in range(n * 2):
                    a = math.pi * i / n + 0.2
                    rr = r if i % 2 == 0 else r * 0.28
                    pts.append((s['x'] - x0 + math.cos(a) * rr, s['y'] - y0 + math.sin(a) * rr))
                cv2.fillPoly(view, [np.round(np.array(pts)).astype(np.int32)], s['col'], cv2.LINE_8)
                cv2.circle(view, (int(s['x'] - x0), int(s['y'] - y0)), int(r * 0.32), (255, 255, 255), -1, cv2.LINE_8)
            elif k == 'smear':
                fade = 1.0 - t
                col = s['cols'][0] if t < 0.4 else (s['cols'][1] if t < 0.75 else s['cols'][2])
                pts = np.round(np.array([(p[0] - x0, p[1] - y0) for p in s['pts']])).astype(np.int32)
                cv2.polylines(view, [pts], False, col, max(1, int(round(s['th'] * (1.0 if t < 0.6 else 0.5)))), cv2.LINE_8)
            elif k == 'line' and inb(s['x'], s['y'], 200):
                x1 = s['x'] - x0
                x2 = x1 - s['dirx'] * s['L']
                cv2.line(view, (int(x1), int(s['y'] - y0)), (int(x2), int(s['y'] - y0)), s['col'], 1, cv2.LINE_8)
        for p in self.parts:
            if not inb(p['x'], p['y'], 4):
                continue
            x, y = int(p['x'] - x0), int(p['y'] - y0)
            if p['k'] == 'spark':
                cv2.line(view, (x, y), (int(x - p['vx'] * 1.5), int(y - p['vy'] * 1.5)), p['col'], 1, cv2.LINE_8)
            else:
                sz = p['sz']
                cv2.rectangle(view, (x, y), (x + sz - 1, y + sz - 1), p['col'], -1)

    @staticmethod
    def _dcircle(view, cx, cy, r, col, level):
        H, W = view.shape[:2]
        r = int(r)
        if r < 1:
            return
        x0, y0 = int(cx) - r, int(cy) - r
        x1, y1 = int(cx) + r + 1, int(cy) + r + 1
        ax0, ay0, ax1, ay1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if ax1 <= ax0 or ay1 <= ay0:
            return
        yy, xx = np.mgrid[ay0:ay1, ax0:ax1]
        d2 = (xx - cx) ** 2 + (yy - cy) ** 2
        sel = (d2 <= r * r) & (BAYER[yy & 3, xx & 3] < level * 16)
        roi = view[ay0:ay1, ax0:ax1]
        roi[sel] = col


# ============================================================================= sprite compositing helpers
def blit(view, img, root, x0, y0, C=220, tint=None, flash=0.0, ghost=None, outline=None):
    """Alpha-blit a rig sprite (binary alpha). root = world pos of the sprite centre pixel."""
    H, W = view.shape[:2]
    px, py = int(round(root[0])) - C - x0, int(round(root[1])) - C - y0
    S = img.shape[0]
    ax0, ay0, ax1, ay1 = max(0, px), max(0, py), min(W, px + S), min(H, py + S)
    if ax1 <= ax0 or ay1 <= ay0:
        return
    sub = img[ay0 - py:ay1 - py, ax0 - px:ax1 - px]
    a = sub[..., 3] > 0
    roi = view[ay0:ay1, ax0:ax1]
    if ghost is not None:      # (tint, level)
        col, lvl = ghost
        yy, xx = np.mgrid[ay0:ay1, ax0:ax1]
        a = a & (BAYER[yy & 3, xx & 3] < lvl * 16)
        roi[a] = (np.array(col) * 0.65 + sub[..., :3][a] * 0.35).astype(np.uint8)
        return
    if outline is not None:    # (colour, level) halo around the silhouette (Photon lock-on)
        col, lvl = outline
        m = (sub[..., 3] > 0).astype(np.uint8) * 255
        big = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
        halo = big & ~(m > 0)
        yy, xx = np.mgrid[ay0:ay1, ax0:ax1]
        halo = halo & (BAYER[yy & 3, xx & 3] < lvl * 16)
        roi[halo] = col
    rgb = sub[..., :3].astype(np.float32)
    if flash > 0:
        rgb = rgb * (1 - flash) + 255 * flash
    if tint is not None:
        rgb = rgb * 0.6 + np.array(tint, np.float32) * 0.4
    roi[a] = rgb[a].astype(np.uint8)


def sprite_alpha_rect(img):
    ys, xs = np.where(img[..., 3] > 0)
    return xs.min(), ys.min(), xs.max(), ys.max()


# ============================================================================= camera
def ease(t, kind='smooth'):
    t = max(0.0, min(1.0, t))
    if kind == 'smooth':
        return t * t * (3 - 2 * t)
    if kind == 'in':
        return t * t
    if kind == 'out':
        return 1 - (1 - t) ** 2
    if kind == 'hold':
        return 0.0
    return t


class Track:
    """Keyframed numeric track: kf = [(frame, value_or_dict, ease_into, step)]."""

    def __init__(self, kfs):
        self.kfs = sorted(kfs, key=lambda k: k[0])

    def at(self, f):
        ks = self.kfs
        if f <= ks[0][0]:
            return ks[0][1]
        for i in range(len(ks) - 1):
            a, b = ks[i], ks[i + 1]
            if a[0] <= f < b[0]:
                step = b[3] if len(b) > 3 else 1
                tq = a[0] + ((f - a[0]) // step) * step
                u = ease((tq - a[0]) / (b[0] - a[0]), b[2] if len(b) > 2 else 'smooth')
                return lerp_val(a[1], b[1], u)
        return ks[-1][1]


def lerp_val(a, b, u):
    if isinstance(a, dict):
        out = {}
        for k in a:
            if k in b and isinstance(a[k], (int, float)) and not isinstance(a[k], bool) and k not in ('f', 'sevA', 'sevB'):
                out[k] = a[k] + (b[k] - a[k]) * u
            else:
                out[k] = a[k] if u < 1.0 else b.get(k, a[k])
        return out
    return a + (b - a) * u


# ============================================================================= dialogue
class Dialogue:
    def __init__(self, portraits):
        self.items = []          # dict(start, who, lines, hold)
        self.portraits = portraits
        self.font = ImageFont.truetype(FONT_PATH, 9)
        self.fontb = ImageFont.truetype(FONT_PATH, 9)
        self.cps = 22.0

    def add(self, start, who, lines, hold=34):
        total = sum(len(l) for l in lines)
        dur = int(total / self.cps * 24) + 4
        self.items.append(dict(start=start, who=who, lines=lines, hold=hold, dur=dur, end=start + dur + hold))
        return start + dur + hold

    def draw(self, frame, rgb):
        for it in self.items:
            if it['start'] <= frame < it['end']:
                return self._draw(it, frame, rgb)
        return rgb

    def _draw(self, it, frame, rgb):
        im = Image.fromarray(rgb)
        d = ImageDraw.Draw(im)
        d.fontmode = '1'
        W = 612
        x, y, h = 14, 8, 58
        d.rectangle((x, y, x + W, y + h), fill=(10, 8, 24), outline=(112, 104, 168))
        d.rectangle((x + 2, y + 2, x + W - 2, y + h - 2), outline=(40, 34, 74))
        pc = (150, 232, 176) if it['who'] == 'MERUEM' else (255, 150, 96)
        # portrait frame
        d.rectangle((x + 5, y + 5, x + 49, y + h - 5), fill=(26, 22, 48), outline=(112, 104, 168))
        pim = self.portraits[it['who']]
        im.paste(Image.fromarray(pim), (x + 6, y + 6))
        d.text((x + 58, y + 5), it['who'], font=self.fontb, fill=pc)
        n = int((frame - it['start']) * self.cps / 24.0) + 1
        ty = y + 19
        done = True
        for ln in it['lines']:
            seg = ln[:max(0, n)]
            if len(seg) < len(ln):
                done = False
            d.text((x + 58, ty), seg, font=self.font, fill=(232, 234, 244))
            n -= len(ln)
            ty += 13
        if done and (frame // 8) % 2 == 0:
            d.polygon([(x + W - 14, y + h - 12), (x + W - 6, y + h - 12), (x + W - 10, y + h - 7)], fill=(232, 234, 244))
        return np.array(im)
