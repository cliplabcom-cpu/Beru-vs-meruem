"""
pixrig.py - pixel-art puppet rig for Beru and Meruem (Scene 2).

Every body part is rasterised with hard-edged (non anti-aliased) shapes, then auto-outlined and
banded-shaded at the NATIVE 640x360 canvas, so pixel density is identical to Scene 1
(Scene 1 = 640x360 native, 3x nearest-neighbour -> 1920x1080).

Poses are dicts of absolute angles (degrees, 0 = +x, 90 = down, -90 = up) in the character's
local "facing right" frame; facing (f=+1/-1) is applied at geometry level so the light
direction (upper-left) never flips.
"""
import math
import numpy as np
import cv2

GROUND = 522          # world y of the street surface (view shows it at y=322 when cam top = 200)
K3 = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))

# ----------------------------------------------------------------------------- palettes
def pal(out, deep, shade, base, hi, spec=None):
    return dict(out=out, deep=deep, shade=shade, base=base, hi=hi, spec=spec or hi)

# Beru: sampled from Scene 1 (navy 35,44,73 / 20,27,49 / 12,11,23, armour purple 72,51,126)
B_BODY = pal((10, 9, 20), (14, 17, 36), (22, 27, 52), (36, 40, 76), (66, 72, 120))
B_ARMOR = pal((10, 9, 20), (40, 24, 80), (58, 38, 104), (84, 58, 146), (140, 112, 206), (190, 170, 240))
B_LIMB = pal((10, 9, 20), (30, 20, 62), (46, 32, 90), (70, 50, 124), (120, 96, 186))
B_CLAW = pal((10, 9, 20), (60, 60, 84), (110, 112, 140), (170, 172, 200), (236, 238, 255))
B_WING = pal((16, 12, 34), (34, 26, 70), (52, 40, 98), (74, 60, 132), (126, 112, 196))
B_RED = (206, 52, 64)
B_EYE = (255, 150, 40)
B_EYE_HI = (255, 228, 140)
# Meruem: ivory 222,218,200 / 178,182,158 / dark green 63,80,65
M_BODY = pal((26, 34, 30), (74, 94, 80), (138, 156, 136), (190, 194, 168), (226, 224, 206), (246, 244, 232))
M_DARK = pal((20, 26, 24), (30, 40, 36), (46, 62, 52), (66, 86, 70), (110, 134, 112))
M_ORB = pal((26, 34, 30), (136, 120, 176), (170, 152, 206), (206, 194, 232), (240, 234, 252), (255, 255, 255))
M_PURPLE = (156, 86, 224)
M_PURPLE_D = (96, 50, 160)

# Blood: Meruem bleeds red, Beru (shadow soldier) bleeds violet-magenta ichor so injuries stay
# readable on his dark body and are continuity-trackable per character.
BLOOD_M = [(112, 10, 30), (176, 22, 42), (232, 58, 66)]
BLOOD_B = [(76, 16, 96), (140, 36, 150), (206, 84, 200)]


def D(a, f=1):
    r = math.radians(a)
    return np.array([math.cos(r) * f, math.sin(r)])


def V(x, y):
    return np.array([float(x), float(y)])


def rot2(p, a):
    r = math.radians(a)
    c, s = math.cos(r), math.sin(r)
    return np.array([p[0] * c - p[1] * s, p[0] * s + p[1] * c])


def ip(p):
    return (int(round(p[0])), int(round(p[1])))


class Paint:
    """RGBA canvas with auto-outlined, banded-shaded shape primitives."""

    def __init__(self, S=440, th=1.0, k=1.0, yaw=1.0):
        self.S = S
        self.th = th
        self.k = k
        self.kx = k * max(abs(yaw), 0.55)      # yaw < 1 narrows the sprite while it turns round
        self.img = np.zeros((S, S, 4), np.uint8)

    # ---- core: paint a local mask (with >=5px zero padding) at (x0,y0)
    def _apply(self, m8, x0, y0, p, rim=2, dith=True, outline=True):
        h, w = m8.shape
        S = self.S
        ax0, ay0 = max(0, x0), max(0, y0)
        ax1, ay1 = min(S, x0 + w), min(S, y0 + h)
        if ax1 <= ax0 or ay1 <= ay0:
            return
        sx0, sy0 = ax0 - x0, ay0 - y0
        m8 = m8[sy0:sy0 + (ay1 - ay0), sx0:sx0 + (ax1 - ax0)]
        m = m8 > 0
        roi = self.img[ay0:ay1, ax0:ax1]
        if outline:
            ol = cv2.dilate(m8, K3) > 0
            roi[ol & ~m] = p['out'] + (255,)
        roi[m] = p['base'] + (255,)

        def sh(a, dx, dy):
            o = np.zeros_like(a)
            hh, ww = a.shape
            ys0, ys1 = max(0, dy), min(hh, hh + dy)
            xs0, xs1 = max(0, dx), min(ww, ww + dx)
            o[ys0:ys1, xs0:xs1] = a[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            return o

        hi = m & ~sh(m, 1, 1)
        shade = m & ~sh(m, -rim, -rim)
        deep = m & ~sh(m, -1, -1)
        if dith:
            yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
            band = m & ~sh(m, -rim - 2, -rim - 2) & (((xx + ay0 + yy + ax0) & 1) == 0)
            roi[band & ~shade] = p['shade'] + (255,)
        roi[shade] = p['shade'] + (255,)
        roi[deep & shade] = p['deep'] + (255,)
        roi[hi & ~shade] = p['hi'] + (255,)

    def T(self, p):
        c = self.S // 2
        return np.array([c + (p[0] - c) * self.kx, c + (p[1] - c) * self.k], float)

    def W(self, th):
        return max(1, int(round(th * self.k)))

    def _mask(self, pts_fn, bbox_pts, pad):
        xs = [q[0] for q in bbox_pts]
        ys = [q[1] for q in bbox_pts]
        x0, y0 = int(math.floor(min(xs))) - pad, int(math.floor(min(ys))) - pad
        x1, y1 = int(math.ceil(max(xs))) + pad, int(math.ceil(max(ys))) + pad
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        pts_fn(m, x0, y0)
        return m, x0, y0

    def cap(self, p0, p1, r0, r1, p, rim=2, dith=True, outline=True):
        p0, p1 = self.T(p0), self.T(p1)
        r0 *= self.th * self.k
        r1 *= self.th * self.k
        r = max(r0, r1)

        def fn(m, x0, y0):
            a = np.array(p0) - (x0, y0)
            b = np.array(p1) - (x0, y0)
            d = b - a
            L = math.hypot(*d)
            if L > 0.5:
                n = np.array([-d[1], d[0]]) / L
                poly = np.array([a + n * r0, b + n * r1, b - n * r1, a - n * r0])
                cv2.fillConvexPoly(m, np.round(poly).astype(np.int32), 255, cv2.LINE_8)
            cv2.circle(m, ip(a), int(round(r0)), 255, -1, cv2.LINE_8)
            cv2.circle(m, ip(b), int(round(r1)), 255, -1, cv2.LINE_8)

        m, x0, y0 = self._mask(fn, [p0, p1], int(r) + 6)
        self._apply(m, x0, y0, p, rim, dith, outline)

    def orb(self, c, r, p, spec=True, rim=2, outline=True):
        r = r * self.th * self.k
        c = self.T(c)

        def fn(m, x0, y0):
            cv2.circle(m, ip(np.array(c) - (x0, y0)), int(round(r)), 255, -1, cv2.LINE_8)

        m, x0, y0 = self._mask(fn, [c], int(r) + 6)
        self._apply(m, x0, y0, p, rim, False, outline)
        if spec and r >= 3:
            sx, sy = ip(np.array(c) + (-r * 0.35, -r * 0.4))
            self._set(sx, sy, p['spec'])
            self._set(sx + 1, sy, p['spec'])

    def poly(self, pts, p, rim=2, dith=True, outline=True):
        pts = [self.T(q) for q in pts]
        def fn(m, x0, y0):
            cv2.fillPoly(m, [np.round(np.array(pts) - (x0, y0)).astype(np.int32)], 255, cv2.LINE_8)

        m, x0, y0 = self._mask(fn, pts, 6)
        self._apply(m, x0, y0, p, rim, dith, outline)

    def px(self, x, y, col, a=255):
        q = self.T((x, y))
        self._set(int(round(q[0])), int(round(q[1])), col, a)

    def _set(self, x, y, col, a=255):
        if 0 <= x < self.S and 0 <= y < self.S:
            self.img[y, x] = tuple(col) + (a,)

    def line(self, p0, p1, col, th=1):
        cv2.line(self.img, ip(self.T(p0)), ip(self.T(p1)), tuple(col) + (255,), self.W(th), cv2.LINE_8)

    def polyline(self, pts, col, th=1):
        cv2.polylines(self.img, [self.P(pts)], False, tuple(col) + (255,), self.W(th), cv2.LINE_8)

    def P(self, pts):
        return np.round(np.array([self.T(q) for q in pts])).astype(np.int32)

    def dither_poly(self, pts, col, level=0.5, a=255):
        """Bayer-dithered translucent polygon (used for wing blur, aura, motion smear)."""
        m = np.zeros((self.S, self.S), np.uint8)
        cv2.fillPoly(m, [self.P(pts)], 255, cv2.LINE_8)
        yy, xx = np.mgrid[0:self.S, 0:self.S]
        thr = BAYER[yy & 3, xx & 3]
        sel = (m > 0) & (thr < level * 16)
        self.img[sel] = tuple(col) + (a,)


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])


# ----------------------------------------------------------------------------- pose handling
BERU_DEF = dict(
    x=0.0, y=444.0, f=1, rot=0.0, gy=0.0, g=1,
    ta=-82, ha=-78, hd=0.0,
    ua_a=45, fa_a=-35, ca_a=0.4, ua_b=62, fa_b=-12, ca_b=0.4,
    th_a=62, sh_a=108, ft_a=8, th_b=88, sh_b=112, ft_b=14,
    wa=-150, wb=-162, wl=0.9, wblur=0.0, ant=0.0, vx=0.0, vy=0.0,
    eyes=1.0, mouth=0.0, sevA=0, sevB=0, regen=0.0, wtear=0.0,
)
MERUEM_DEF = dict(
    x=0.0, y=450.0, f=-1, rot=0.0, gy=0.0, g=1,
    ta=-88, ha=-92, hd=0.0,
    ua_a=84, fa_a=60, ca_a=0.3, ua_b=96, fa_b=70, ca_b=0.3,
    th_a=92, sh_a=94, ft_a=4, th_b=84, sh_b=90, ft_b=2,
    tb=168, tc=-5.0, tw=0.0, vx=0.0, vy=0.0, smirk=0.0, eyes=1.0, aura=0.0, sevA=0, sevB=0,
)


def make_pose(defaults, **kw):
    p = dict(defaults)
    p.update(kw)
    return p



def _eff(P):
    """Angles with the whole-body rotation folded in (render-time drawing uses these; wings stay absolute)."""
    Q = dict(P)
    R = P['rot']
    for k in P:
        if k in ('ta', 'ha') or k[:3] in ('ua_', 'fa_', 'th_', 'sh_', 'ft_'):
            Q[k] = P[k] + R
    return Q

# ----------------------------------------------------------------------------- Beru (design reference: Scene 1)
BL = dict(torso=56, neck=6, head=17, thigh=40, shin=42, foot=14, ua=32, fa=32, hand=11, wing=116, ant=46)
B_FOREARM = pal((10, 9, 20), (36, 20, 72), (54, 32, 100), (80, 50, 140), (130, 96, 200), (180, 160, 236))


def _far(p):
    """Darker copy of a palette for the limb on the far side of the body (depth separation)."""
    return {k: (v if k == 'out' else tuple(int(c * 0.72) for c in v)) for k, v in p.items()}


def beru_fk(P):
    f = P['f']
    rt = P['rot'] * f
    o = {}
    hip = V(0, 0)
    o['hip'] = hip
    chest = hip + D(P['ta'], f) * BL['torso']
    neck = chest + D(P['ta'], f) * BL['neck']
    hc = neck + D(P['ha'], f) * BL['head']
    o['chest'], o['neck'], o['hc'] = chest, neck, hc
    sh_a = chest - D(P['ta'], f) * 9 + D(P['ta'] + 90, f) * 1
    sh_b = chest - D(P['ta'], f) * 11 - D(P['ta'] + 90, f) * 4
    for k, sh in (('a', sh_a), ('b', sh_b)):
        sh = sh + D(P['ta'], f) * P.get('shr_' + k, 0.0) + D(P['ta'] + 90, f) * P.get('pro_' + k, 0.0)
        el = sh + D(P['ua_' + k], f) * BL['ua']
        wr = el + D(P['fa_' + k], f) * BL['fa']
        hd = wr + D(P['fa_' + k] + P.get('wr_' + k, 0.0) + (6 if k == 'a' else -4), f) * BL['hand']
        o['sh_' + k], o['el_' + k], o['wr_' + k], o['hd_' + k] = sh, el, wr, hd
        hp = hip + (D(0, f) * (2 if k == 'a' else -3))
        kn = hp + D(P['th_' + k], f) * BL['thigh']
        an = kn + D(P['sh_' + k], f) * BL['shin']
        to = an + D(P['ft_' + k], f) * BL['foot']
        o['hp_' + k], o['kn_' + k], o['an_' + k], o['to_' + k] = hp, kn, an, to
    for k in o:
        o[k] = rot2(o[k], rt)
    return o


def beru_ground_y(P, o):
    return max(o['an_a'][1] + 7, o['an_b'][1] + 7, o['to_a'][1] + 4, o['to_b'][1] + 4)


def draw_beru_claws(pt, base, ang, spread, f, far=False):
    """Four two-joint clawed fingers; 'spread' fans them, low spread curls them."""
    pal_ = _far(B_BODY) if far else B_BODY
    for i in range(4):
        a = ang + (i - 1.5) * (9 + 22 * spread)
        curl = (1.0 - min(1.0, spread)) * 34 + 8
        k = base + D(a, f) * 6
        tip = k + D(a + curl * (1 if i > 1 else -1) * 0.7, f) * 7
        pt.line(base, k, (10, 9, 20), 4)
        pt.line(k, tip, (10, 9, 20), 3)
        pt.line(base, k, pal_['hi'], 2)
        pt.line(k, tip, (112, 106, 150) if far else (180, 176, 220), 1)
        pt.px(*ip(tip), (240, 242, 255))


def wing_poly(root, ang, length, width, f):
    """Long pointed dragonfly blade: straight leading edge, fuller trailing edge, sharp tip."""
    d = D(ang, f)
    nrm = np.array([-d[1], d[0]]) * f
    prof = [(0.0, 2, 2), (0.15, 6, 9), (0.35, 8, 15), (0.55, 8, 15), (0.75, 6, 11), (0.9, 3, 6), (1.0, 0, 0)]
    k = width / 22.0
    up = [root + d * (length * u) - nrm * a * k for u, a, b in prof]
    lo = [root + d * (length * u) + nrm * b * k for u, a, b in prof]
    return up + lo[::-1]


def draw_beru_wing(pt, root, ang, wl, wblur, f, far=False, ghosts=()):
    L = BL['wing'] * wl
    W = 22 * (0.75 + 0.25 * wl)
    for gi, ga in enumerate(ghosts):          # where the wing was during the last beat = motion blur
        pt.dither_poly(wing_poly(root, ga, L * 0.96, W * 0.9, f), (110, 94, 188), 0.30 - 0.1 * gi)
    poly = wing_poly(root, ang, L, W, f)
    base = (40, 28, 80) if far else (56, 40, 106)
    pt.poly(poly, pal((16, 12, 34), base, base, base, base), rim=1, dith=False)
    # dithered membrane + veins (Scene 1 wing texture)
    m = np.zeros((pt.S, pt.S), np.uint8)
    cv2.fillPoly(m, [pt.P(poly)], 255, cv2.LINE_8)
    ys, xs = np.nonzero(m)
    chk = ((xs + ys) & 1) == 0
    pt.img[ys[chk], xs[chk]] = ((30, 22, 62) if far else (38, 28, 78)) + (255,)
    d = D(ang, f)
    nrm = np.array([-d[1], d[0]]) * f
    vein = (84, 70, 146) if far else (116, 96, 190)
    for a_, b_ in ((-3, -5), (1, 1), (4, 8), (6, 12)):
        pt.polyline([root + d * 5, root + d * L * 0.4 + nrm * a_, root + d * L * 0.8 + nrm * b_ * 0.6], vein, 1)
    pt.line(poly[0], poly[1], (150, 134, 220), 1)
    pt.polyline(poly[1:7], (150, 134, 220) if not far else vein, 1)


def beru_antennae(pt, hc, u, v, P, f):
    """Two long antennae: up from the brow, arcing back (Scene 1). ant_dx/ant_dy = spring offset in world px."""
    off = V(P.get('ant_dx', 0.0), P.get('ant_dy', 0.0))
    for k in (1, 0):
        base = hc + u * 11 + v * (2 + 5 * k)
        c1 = base + u * (25 + 2 * k) + v * (6 + 3 * k) + off * 0.4
        c2 = base + u * (37 + 2 * k) - v * (8 - 5 * k) + off * 0.8
        tip = base + u * (25 + 3 * k) - v * (29 - 6 * k) + off * 1.3
        bez = [(1 - t) ** 3 * base + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * tip
               for t in np.linspace(0, 1, 18)]
        pt.polyline(bez, (10, 9, 20), 3)
        for i in range(len(bez) - 1):
            edge = u * 1.5 if pt.k < 1 else 0                  # small draw: keep the dark core, highlight on one side
            pt.line(bez[i] + edge, bez[i + 1] + edge, (140, 130, 204) if (i % 3) else (60, 60, 110), 1)       # lavender edge, as Scene 1


def beru_head(pt, hc, u, v, P):
    L = lambda x, y: hc + v * x + u * y
    # mandible first (behind the face), opens with 'mouth'
    j = 4.0 * P['mouth']
    pt.poly([L(3, -6), L(15, -7 - j), L(12, -12 - j), L(5, -11 - j * .6)], _far(B_BODY), rim=1, dith=False)
    for x in (8, 11, 14):
        pt.line(L(x, -7), L(x, -9.5), (206, 204, 232), 1)
    # cranium + blunt snout
    pt.poly([L(-9, -2), L(-10, 5), L(-6, 11), L(1, 13), L(8, 10), L(13, 5), L(20, 0), L(20, -5), L(15, -7), L(5, -6), L(-4, -8)],
            B_BODY, rim=3)
    pt.polyline([L(-7, 9), L(0, 11), L(7, 8), L(11, 5)], (96, 78, 166), 2)     # purple brow ridge
    pt.line(L(5, -3), L(18, -3), (14, 17, 36), 1)
    if P['eyes'] > 0.05:                      # exactly two glowing eyes, nearly level (Scene 1)
        hot = P['eyes'] > 1.0
        for poly_, core in (([L(1, 3.5), L(7, 3.8), L(10, 2), L(8, 0.8), L(2.5, 1.4)], L(6, 2)), ([L(12.5, 3), L(16.5, 2.4), L(17, 0.8), L(13.5, 0.8)], L(15, 1.6))):
            pts = pt.P(poly_)
            if hot:
                cv2.polylines(pt.img, [pts], True, (150, 54, 30, 255), pt.W(3), cv2.LINE_8)
            cv2.fillPoly(pt.img, [pts], (B_EYE_HI if P['eyes'] >= 1.5 else B_EYE) + (255,), cv2.LINE_8)
            pt.px(*ip(core), B_EYE_HI)
            pt.px(*ip(core + v), B_EYE_HI)


def render_beru(P, parts=None, S=440, k=1.0):
    """Returns (Paint, anchor) with the hip at the canvas centre. parts=None draws everything;
    parts={'armA'} etc. draws only listed groups (used for severed-limb props)."""
    f = P['f']
    pt = Paint(S, th=1.32, k=k, yaw=P.get('yaw', 1.0))
    o = beru_fk(P)
    P = _eff(P)
    C = V(S // 2, S // 2)
    q = {k: v + C for k, v in o.items()}
    want = (lambda g: True) if parts is None else (lambda g: g in parts)
    tu, tv = D(P['ta'], f), D(P['ta'] + 90, f)

    if want('wings'):
        root = q['chest'] - tu * 10 - tv * 10
        # folded wings hang down-back (Scene 1); airborne wings open and beat
        g = float(np.clip(P.get('g', 1), 0, 1))
        wa, wb = P.get('wa_draw', P['wa']), P.get('wb_draw', P['wb'])
        if g > 0 and 'wa_draw' not in P:
            wa = wa + g * ((122 + (P['wa'] + 160) * 1.6) - wa)
            wb = wb + g * ((112 + (P['wb'] + 168) * 1.6) - wb)
        draw_beru_wing(pt, root + V(-3 * f, -1), wb, P['wl'] * 0.9 * (1 - 0.38 * P['wtear']), P['wblur'], f, far=True,
                       ghosts=P.get('wb_ghost', ()))
        draw_beru_wing(pt, root + V(1 * f, 2), wa, P['wl'], P['wblur'], f, ghosts=P.get('wa_ghost', ()))
        if P['wtear'] > 0.05:                 # ragged bite out of the far wing
            dw = D(wb, f)
            for k_ in (0.45, 0.6):
                m_ = root + dw * BL['wing'] * 0.8 * k_
                pt.polyline([m_ + V(-4, -7), m_ + V(1, -1), m_ + V(-3, 2), m_ + V(3, 8)], (10, 9, 20), 2)

    def arm(k, near):
        full = want('arm' + k.upper())
        fore_only = want('fore' + k.upper())
        if not (full or fore_only):
            return
        sev = P['sev' + k.upper()] and full
        cb, cf = (B_BODY, B_FOREARM) if near else (_far(B_BODY), _far(B_FOREARM))
        s_, e_, w_ = q['sh_' + k], q['el_' + k], q['wr_' + k]
        ichor = dict(B_LIMB, base=BLOOD_B[1], shade=BLOOD_B[0], hi=BLOOD_B[2])
        if full:
            pt.cap(s_, e_, 5.6, 4.4, cb)
            pt.line(s_ + (e_ - s_) * .25, s_ + (e_ - s_) * .85, B_RED, 1)
            pt.orb(e_, 5.2, cb)
        else:
            pt.orb(e_, 4.2, ichor)
        if sev:
            pt.cap(e_, e_ + D(P['ua_' + k], f) * 3, 3.6, 3.2, ichor, dith=False)
            if P['regen'] > 0.02:             # partial shadow regeneration, dithered, never solid
                d = D(P['fa_' + k], f)
                nn = V(-d[1], d[0])
                L = BL['fa'] * min(1.0, P['regen'])
                pt.dither_poly([e_ + nn * 5, e_ + d * L + nn * 3.5, e_ + d * L - nn * 3.5, e_ - nn * 5], (124, 88, 200), 0.5)
                pt.dither_poly([e_ + nn * 3, e_ + d * L * 0.8 + nn * 2, e_ + d * L * 0.8 - nn * 2, e_ - nn * 3], (210, 190, 255), 0.25)
            return
        d = D(P['fa_' + k], f)
        pt.cap(e_ + d * 3, w_ - d * 2, 5.8, 4.0, cf, rim=2)              # armoured purple forearm
        pt.cap(w_, w_ + d * 1, 4.0, 4.0, cb)
        pt.cap(w_, q['hd_' + k], 3.4, 3.0, cb)
        draw_beru_claws(pt, q['hd_' + k], P['fa_' + k] + P.get('wr_' + k, 0.0) + (6 if k == 'a' else -4), P['ca_' + k], f, far=not near)

    def leg(k, near):
        if not want('legs'):
            return
        cb, ca = (B_BODY, B_ARMOR) if near else (_far(B_BODY), _far(B_ARMOR))
        h_, k_, a_, t_ = q['hp_' + k], q['kn_' + k], q['an_' + k], q['to_' + k]
        pt.cap(h_, k_, 8.2, 5.2, cb, rim=3)
        pt.line(h_ + (k_ - h_) * .2, h_ + (k_ - h_) * .8, B_RED, 1)
        pt.cap(k_, a_, 4.6, 3.8, cb)
        pt.orb(k_, 5.6, ca)
        pt.cap(k_ + (a_ - k_) * .45, a_, 4.8, 3.8, cb)
        pt.cap(a_, t_, 4.0, 2.8, cb)
        for da, ln in ((-14, 9), (4, 8), (22, 6)):
            tip = t_ + D(P['ft_' + k] + da, f) * ln
            pt.line(t_, tip, (10, 9, 20), 3)
            pt.line(t_, tip, (120, 116, 160) if near else (80, 78, 112), 1)

    arm('b', False)
    leg('b', False)
    if want('torso'):
        hip, chest = q['hip'], q['chest']
        mid = hip + tu * 22
        pt.cap(hip, mid, 8.0, 6.4, B_BODY, rim=2)                   # narrow insect waist
        pt.cap(mid, chest - tu * 4, 7.4, 11.5, B_BODY, rim=3)       # thorax
        for u_ in (6, 13, 20, 27):
            c = hip + tu * u_
            pt.polyline([c - tv * 8 + tu * 2, c + tv * 1, c + tv * 9 + tu * 2], (14, 17, 36), 1)
        pt.polyline([hip + tv * 5, mid + tv * 6, chest + tv * 8 - tu * 12], B_RED, 1)
        pt.polyline([chest + tv * 11 - tu * 8, chest + tv * 3 - tu * 2, chest + tv * 10 + tu * 2], B_RED, 1)
        pt.poly([hip - tv * 9 + tu * 5, hip + tv * 9 + tu * 5, hip + tv * 4 - tu * 7, hip - tv * 4 - tu * 5], B_ARMOR, rim=2)
    leg('a', True)
    if want('head'):
        hc, neck = q['hc'], q['neck']
        u, v = D(P['ha'], f), D(P['ha'] + 90, f)
        pt.cap(q['chest'] - tu * 2, hc - u * 4, 6.0, 4.6, B_BODY, rim=2)
        for t_ in (0.35, 0.65):
            c = q['chest'] + (hc - q['chest']) * t_
            pt.line(c - v * 5, c + v * 5, (14, 17, 36), 1)
        beru_antennae(pt, hc, u, v, P, f)
        beru_head(pt, hc, u, v, P)
    arm('a', True)
    if want('torso'):
        s_ = q['sh_a']
        M_ = lambda x, y: s_ + tv * x + tu * y
        pt.poly([M_(-11, -5), M_(-13, 3), M_(-8, 11), M_(-6, 19), M_(1, 11), M_(9, 6), M_(11, -2), M_(6, -9), M_(-3, -10)],
                B_ARMOR, rim=4)                                    # Scene 1 pointed pauldron
        pt.line(M_(-8, 5), M_(-1, 8), (170, 140, 232), 1)
    return pt, o


# ----------------------------------------------------------------------------- Meruem (design reference: Scene 1)
ML = dict(torso=48, neck=6, head=14, thigh=36, shin=37, foot=13, ua=28, fa=27, hand=10, tail=[13, 13, 12, 12, 12, 11, 11, 10, 10, 9])
M_BODY = pal((26, 34, 30), (96, 114, 96), (150, 166, 142), (214, 210, 188), (238, 236, 218), (250, 248, 238))
M_SAGE = pal((26, 34, 30), (74, 100, 82), (108, 140, 116), (150, 176, 152), (192, 208, 184))
M_DARK = pal((20, 26, 24), (30, 40, 34), (44, 60, 48), (63, 80, 65), (104, 130, 108))
M_ORB = pal((40, 34, 52), (150, 132, 160), (190, 174, 196), (226, 212, 222), (246, 238, 246), (255, 255, 255))


def meruem_tail_points(angles, f):
    """angles = absolute local angle of every tail segment (facing-right frame)."""
    p = V(-5 * f, 3)
    pts = [p]
    for a, L in zip(angles, ML['tail']):
        p = p + D(a, f) * L
        pts.append(p)
    return pts


def meruem_tail_rest(P):
    """Pose-driven target angles (used directly for stills; the animator runs them through a spring chain)."""
    ang, out = P['tb'], []
    for i in range(len(ML['tail'])):
        ang = ang + P['tc'] * 0.8 + P['tw'] * 0.7 * math.sin(i * 0.7 + 0.5)
        out.append(ang)
    return out


def meruem_fk(P):
    f = P['f']
    rt = P['rot'] * f
    o = {}
    hip = V(0, 0)
    o['hip'] = hip
    chest = hip + D(P['ta'], f) * ML['torso']
    neck = chest + D(P['ta'], f) * ML['neck']
    hc = neck + D(P['ha'], f) * ML['head']
    o['chest'], o['neck'], o['hc'] = chest, neck, hc
    sh_a = chest - D(P['ta'], f) * 8 - D(P['ta'] + 90, f) * 5
    sh_b = chest - D(P['ta'], f) * 9 - D(P['ta'] + 90, f) * 9
    for k, sh in (('a', sh_a), ('b', sh_b)):
        sh = sh + D(P['ta'], f) * P.get('shr_' + k, 0.0) + D(P['ta'] + 90, f) * P.get('pro_' + k, 0.0)
        el = sh + D(P['ua_' + k], f) * ML['ua']
        wr = el + D(P['fa_' + k], f) * ML['fa']
        hd = wr + D(P['fa_' + k] + P.get('wr_' + k, 0.0) + (4 if k == 'a' else -3), f) * ML['hand']
        o['sh_' + k], o['el_' + k], o['wr_' + k], o['hd_' + k] = sh, el, wr, hd
        hp = hip + D(0, f) * (2 if k == 'a' else -3)
        kn = hp + D(P['th_' + k], f) * ML['thigh']
        an = kn + D(P['sh_' + k], f) * ML['shin']
        to = an + D(P['ft_' + k], f) * ML['foot']
        o['hp_' + k], o['kn_' + k], o['an_' + k], o['to_' + k] = hp, kn, an, to
    o['tail'] = meruem_tail_points(P.get('tail_ang') or meruem_tail_rest(P), f)
    for k in list(o):
        if k == 'tail':
            o[k] = [rot2(t, rt) for t in o[k]]
        else:
            o[k] = rot2(o[k], rt)
    return o


def meruem_ground_y(P, o):
    return max(o['an_a'][1] + 7, o['an_b'][1] + 7, o['to_a'][1] + 4, o['to_b'][1] + 4)


def draw_meruem_tail(pt, tl):
    n = len(tl) - 1
    for i in range(n):
        r0 = 7.8 - i * 0.68
        r1 = 7.8 - (i + 1) * 0.68
        pt.cap(tl[i], tl[i + 1], max(r0, 1.2), max(r1, 1.1), M_SAGE, rim=3)
    for i in range(1, n):                      # segment rings + underside ridges
        d = tl[i + 1] - tl[i - 1]
        d = d / (math.hypot(*d) + 1e-6)
        nn = V(-d[1], d[0])
        r = max(1.5, (7.8 - i * 0.68) * 1.38)
        pt.line(tl[i] - nn * r, tl[i] + nn * r, M_SAGE['deep'], 1)
        pt.line(tl[i] - nn * (r - 2) + d * 1.5, tl[i] + d * 2.5, M_SAGE['hi'], 1)
    tip = tl[-1] + (tl[-1] - tl[-2]) * 0.9
    pt.line(tl[-1], tip, (26, 34, 30), 3)
    pt.line(tl[-1], tip, M_SAGE['base'], 1)


def meruem_head(pt, hc, u, v, P):
    L = lambda x, y: hc + v * x + u * y
    pt.poly([L(-9, -3), L(-10, 5), L(-7, 11), L(0, 13), L(7, 11), L(10, 6), L(11, 2), L(10, 0), L(13, -2), L(10, -4), L(10, -7),
             L(7, -11), L(1, -11), L(-5, -8)], M_BODY, rim=3)
    # single central crest: lies along the skull and sweeps back (Scene 1), not a detached horn
    pt.poly([L(3, 12.5), L(-6, 13), L(-13, 11.5), L(-19, 7.5), L(-12, 6.5), L(-7, 7)], M_SAGE, rim=2, dith=False)
    pt.line(L(-2, 10.5), L(-8, 10), (74, 94, 80), 1)
    pt.line(L(-10, 8.5), L(-15, 8), (74, 94, 80), 1)
    # narrow eye under a heavy lid and brow, purple cheek marking
    eye = [L(3.5, 3), L(10, 2.6), L(8.8, 0.8), L(5, 1)]
    cv2.fillPoly(pt.img, [pt.P(eye)], (184, 140, 232, 255), cv2.LINE_8)
    pt.line(L(2.5, 3.8), L(10.5, 3.2), (40, 20, 66), 1)
    pt.line(L(4, 5.2), L(10, 6.4), (74, 94, 80), 1)
    if P['eyes'] > 0.05:                                       # iris + glint slide with the gaze
        lk = float(np.clip(P.get('look', 0.0), -1, 1))
        pt.line(L(6.8 + 0.6 * lk, 2.4 - 1.0 * lk), L(7.8 + 0.6 * lk, 2.2 - 1.0 * lk), (70, 30, 120), 2)
        pt.px(*L(8.6 + 0.6 * lk, 2.4 - 1.0 * lk), (244, 232, 255))
    pt.line(L(-3, -1), L(6, -2), M_PURPLE, 2)
    pt.line(L(5, -6.5), L(10, -6 + 1.5 * P['smirk']), (74, 94, 80), 1)


def render_meruem(P, parts=None, S=440, k=1.0):
    f = P['f']
    pt = Paint(S, th=1.38, k=k, yaw=P.get('yaw', 1.0))
    o = meruem_fk(P)
    P = _eff(P)
    C = V(S // 2, S // 2)
    q = {k: ([t + C for t in v] if k == 'tail' else v + C) for k, v in o.items()}
    want = (lambda g: True) if parts is None else (lambda g: g in parts)
    tu, tv = D(P['ta'], f), D(P['ta'] + 90, f)

    if P['aura'] > 0.02 and want('torso'):
        yy, xx = np.mgrid[0:S, 0:S]
        thr = BAYER[yy & 3, xx & 3]
        for rr, col, lv in ((34, (80, 200, 150), 0.16), (25, (150, 120, 240), 0.26), (17, (180, 255, 200), 0.32)):
            m = np.zeros((S, S), np.uint8)
            for key in ('hip', 'chest', 'kn_a', 'hc'):
                cv2.circle(m, ip(pt.T(q[key] + V(0, -4))), int(rr * (0.45 + 0.55 * P['aura']) * pt.k), 255, -1, cv2.LINE_8)
            pt.img[(m > 0) & (thr < lv * 16 * P['aura'] * 1.6)] = col + (255,)

    if want('tail'):
        body_kx, pt.kx = pt.kx, k * max(abs(P.get('yaw', 1.0)), 0.15)
        draw_meruem_tail(pt, q['tail'])
        pt.kx = body_kx

    def arm(k, near):
        if not want('arm' + k.upper()):
            return
        body, orb_, dk = (M_BODY, M_BODY, M_DARK) if near else (_far(M_BODY), _far(M_BODY), _far(M_DARK))
        s_, e_, w_ = q['sh_' + k], q['el_' + k], q['wr_' + k]
        pt.cap(s_, e_, 5.4, 4.4, body, rim=3)
        if P['sev' + k.upper()]:
            pt.orb(e_, 4.6, orb_)
            pt.cap(e_, e_ + D(P['ua_' + k], f) * 2, 4, 4, dict(M_BODY, base=BLOOD_M[1], shade=BLOOD_M[0], hi=BLOOD_M[2]), dith=False)
            return
        pt.cap(e_, w_, 4.8, 3.6, body, rim=3)
        pt.orb(e_, 5.4, orb_, spec=near)
        d = D(P['fa_' + k], f)
        pt.line(e_ + d * 9, e_ + d * 16, M_PURPLE, 2)
        pt.cap(w_ - d * 7, w_, 4.4, 4.0, dk, rim=1)
        pt.cap(w_, q['hd_' + k], 4.0, 3.2, dk, rim=1)
        base = q['hd_' + k]
        for i, ln in ((0, 7), (1, 8), (2, 6)):
            a = P['fa_' + k] + P.get('wr_' + k, 0.0) + 4 + (i - 1) * (13 + 22 * P['ca_' + k])
            k_ = base + D(a, f) * (ln * 0.6)
            tip = k_ + D(a + (1 - P['ca_' + k]) * 28, f) * (ln * 0.55)
            pt.line(base, k_, (20, 26, 24), 3)
            pt.line(k_, tip, (20, 26, 24), 3)
            pt.line(base, k_, dk['hi'], 1)
            pt.line(k_, tip, (150, 176, 152), 1)

    def leg(k, near):
        if not want('legs'):
            return
        body, orb_, dk, sg = (M_BODY, M_BODY, M_DARK, M_SAGE) if near else (_far(M_BODY), _far(M_BODY), _far(M_DARK), _far(M_SAGE))
        h_, k_, a_, t_ = q['hp_' + k], q['kn_' + k], q['an_' + k], q['to_' + k]
        pt.cap(h_, k_, 8.0, 5.6, body, rim=3)
        pt.cap(k_ - (k_ - h_) * .22, k_, 5.6, 5.4, dk, rim=1)                 # dark band above the knee
        pt.cap(k_, a_, 5.4, 3.8, body, rim=3)
        pt.cap(k_ + (a_ - k_) * .55, k_ + (a_ - k_) * .82, 4.6, 4.2, dk, rim=1)
        pt.orb(k_, 6.0, orb_, spec=near)
        x, y = ip(k_)
        for dx, dy in ((0, -3), (0, -2), (-1, -1), (0, -1), (1, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (0, 2), (0, 3)):
            pt.px(x + dx, y + dy, M_PURPLE)                                   # purple knee diamond
        pt.cap(a_, t_, 4.6, 3.4, sg, rim=2)
        for da in (-10, 8):
            tip = t_ + D(P['ft_' + k] + da, f) * 7
            pt.line(t_, tip, (26, 34, 30), 3)
            pt.line(t_, tip, dk['hi'], 1)

    arm('b', False)
    leg('b', False)
    if want('torso'):
        hip, chest = q['hip'], q['chest']
        mid = hip + tu * 22
        pt.cap(hip, mid, 9.6, 8.6, M_BODY, rim=3)
        pt.cap(mid, chest - tu * 7, 9.0, 12.5, M_BODY, rim=3)
        T = lambda x, y: hip + tv * x + tu * y
        pt.poly([T(1, 8), T(10, 12), T(12, 31), T(3, 33), T(0, 22)], M_DARK, rim=1, dith=False)   # dark abdomen plates
        for y in (14, 19, 24, 29):
            pt.line(T(2, y), T(11, y + 1), (26, 34, 30), 1)
        pt.poly([T(-5, 33), T(13, 33), T(14, 43), T(9, 50), T(-6, 47)], M_BODY, rim=2)              # pale chest plate: flat pec, no bulge
        pt.line(T(0, 48), T(9, 47), M_PURPLE_D, 2)
        pt.line(T(2, 34), T(12, 34), (150, 150, 128), 1)
        pt.polyline([T(-9, 6), T(0, 9), T(9, 10)], M_DARK['base'], 2)
        pt.px(*ip(T(3, 4)), M_PURPLE)
        pt.px(*ip(T(4, 4)), M_PURPLE)
    leg('a', True)
    if want('head'):
        hc, neck = q['hc'], q['neck']
        u, v = D(P['ha'], f), D(P['ha'] + 90, f)
        hy = P.get('hyaw', 1.0)
        v = v * math.copysign(max(abs(hy), 0.35), hy)
        pt.cap(q['chest'] - tu * 3, hc - u * 5, 5.2, 4.4, M_DARK, rim=1)
        meruem_head(pt, hc, u, v, P)
    arm('a', True)
    if want('torso'):
        s_ = q['sh_a'] + tu * 2
        pt.orb(s_, 7.6, M_ORB, rim=4)                                          # big pale shoulder orb
        pt.polyline([s_ - tv * 8 + tu * 5, s_ + tu * 9, s_ + tv * 8 + tu * 5], M_PURPLE, 2)
    return pt, o


# ----------------------------------------------------------------------------- world blit
def solve_root(P, fk, ground_fn):
    """Return root (hip) world position for a pose."""
    o = fk(P)
    g = float(P.get('g', 1))
    y_solved = GROUND - P['gy'] - ground_fn(P, o)       # feet resting on the street
    y = g * y_solved + (1.0 - g) * P['y']                # g blends ground-snap vs explicit airborne y
    return V(P['x'], y), o
