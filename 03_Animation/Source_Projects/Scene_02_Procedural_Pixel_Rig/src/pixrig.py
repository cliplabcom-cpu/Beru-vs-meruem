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

    def __init__(self, S=440, th=1.0):
        self.S = S
        self.th = th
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

    def _mask(self, pts_fn, bbox_pts, pad):
        xs = [q[0] for q in bbox_pts]
        ys = [q[1] for q in bbox_pts]
        x0, y0 = int(math.floor(min(xs))) - pad, int(math.floor(min(ys))) - pad
        x1, y1 = int(math.ceil(max(xs))) + pad, int(math.ceil(max(ys))) + pad
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        pts_fn(m, x0, y0)
        return m, x0, y0

    def cap(self, p0, p1, r0, r1, p, rim=2, dith=True, outline=True):
        r0 *= self.th
        r1 *= self.th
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
        r = r * self.th

        def fn(m, x0, y0):
            cv2.circle(m, ip(np.array(c) - (x0, y0)), int(round(r)), 255, -1, cv2.LINE_8)

        m, x0, y0 = self._mask(fn, [c], int(r) + 6)
        self._apply(m, x0, y0, p, rim, False, outline)
        if spec and r >= 3:
            sx, sy = ip(np.array(c) + (-r * 0.35, -r * 0.4))
            self.px(sx, sy, p['spec'])
            self.px(sx + 1, sy, p['spec'])

    def poly(self, pts, p, rim=2, dith=True, outline=True):
        def fn(m, x0, y0):
            cv2.fillPoly(m, [np.round(np.array(pts) - (x0, y0)).astype(np.int32)], 255, cv2.LINE_8)

        m, x0, y0 = self._mask(fn, pts, 6)
        self._apply(m, x0, y0, p, rim, dith, outline)

    def px(self, x, y, col, a=255):
        if 0 <= x < self.S and 0 <= y < self.S:
            self.img[y, x] = tuple(col) + (a,)

    def line(self, p0, p1, col, th=1):
        cv2.line(self.img, ip(p0), ip(p1), tuple(col) + (255,), th, cv2.LINE_8)

    def polyline(self, pts, col, th=1):
        cv2.polylines(self.img, [np.round(np.array(pts)).astype(np.int32)], False, tuple(col) + (255,), th, cv2.LINE_8)

    def dither_poly(self, pts, col, level=0.5, a=255):
        """Bayer-dithered translucent polygon (used for wing blur, aura, motion smear)."""
        m = np.zeros((self.S, self.S), np.uint8)
        cv2.fillPoly(m, [np.round(np.array(pts)).astype(np.int32)], 255, cv2.LINE_8)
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

# ----------------------------------------------------------------------------- Beru
BL = dict(torso=56, neck=6, head=17, thigh=40, shin=42, foot=14, ua=32, fa=32, hand=11, wing=104, ant=40)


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
        el = sh + D(P['ua_' + k], f) * BL['ua']
        wr = el + D(P['fa_' + k], f) * BL['fa']
        hd = wr + D(P['fa_' + k] + (6 if k == 'a' else -4), f) * BL['hand']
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
    ys = [o['an_a'][1] + 7, o['an_b'][1] + 7, o['to_a'][1] + 4, o['to_b'][1] + 4]
    return max(ys)


def draw_beru_claws(pt, hand_base, ang, spread, f, tip_extra=1.0):
    n = 4
    for i in range(n):
        da = (i - (n - 1) / 2) * (10 + 26 * spread)
        d = D(ang + da, f)
        ln = (9 + 2 * (1 if i in (1, 2) else 0)) * tip_extra
        pt.line(hand_base + d * 1, hand_base + d * ln, (10, 9, 20), 3)
        pt.line(hand_base + d * 2, hand_base + d * ln, (170, 172, 200), 1)
        pt.px(*ip(hand_base + d * ln), (240, 242, 255))


def wing_poly(root, ang, length, width, f):
    pts_u, pts_l = [], []
    d = D(ang, f)
    nrm = np.array([-d[1], d[0]])
    for i in range(0, 9):
        u = i / 8
        c = root + d * (length * u)
        hw = width * math.sin(math.pi * (u ** 0.75)) * (1.0 if u < 0.95 else 0.2)
        # asymmetric leaf: leading edge straighter
        pts_u.append(c + nrm * hw * 0.55)
        pts_l.append(c - nrm * hw * 1.0)
    return pts_u + pts_l[::-1]


def draw_beru_wing(pt, root, ang, wl, wblur, f, far=False):
    L = BL['wing'] * wl
    W = 27 * (0.7 + 0.3 * wl)
    n = 1 if wblur < 0.2 else 3
    for i in range(n):
        a = ang + (0 if n == 1 else (i - 1) * 24 * wblur)
        poly = wing_poly(root, a, L, W, f)
        if n == 1 or i == 1:
            p = B_WING
            if far:
                p = dict(B_WING, base=(56, 44, 104), hi=(96, 84, 160), shade=(40, 30, 78))
            pt.poly(poly, p, rim=2, dith=True)
            d = D(a, f)
            nrm = np.array([-d[1], d[0]])
            for k in (-0.5, -0.2, 0.15, 0.45):
                tip = root + d * L * 0.93 + nrm * W * k * 0.9
                pt.line(root + d * 6, tip, B_WING['hi'] if k < 0 else (96, 82, 156), 1)
        else:
            pt.dither_poly(poly, (96, 82, 170), 0.38 if wblur < 0.7 else 0.5)


def render_beru(P, parts=None, S=440):
    """Returns (Paint, anchor) with the hip at the canvas centre. parts=None draws everything;
    parts={'armA'} etc. draws only listed groups (used for severed-limb props)."""
    f = P['f']
    pt = Paint(S, th=1.32)
    o = beru_fk(P)
    P = _eff(P)
    C = V(S // 2, S // 2)
    q = {k: v + C for k, v in o.items()}
    rt = P['rot'] * f
    want = (lambda g: True) if parts is None else (lambda g: g in parts)
    vx = P.get('vx', 0.0)

    # ---- far wing, near wing (behind the body)
    if want('wings'):
        rootb = q['chest'] - D(P['ta'], f) * 12 + rot2(D(P['ta'] + 90, f) * -2, 0)
        draw_beru_wing(pt, rootb + V(-2 * f, 0), P['wb'], P['wl'] * 0.92 * (1 - 0.38 * P['wtear']), P['wblur'], f, far=True)
        if P['wtear'] > 0.05:
            dw = D(P['wb'], f)
            for k_ in (0.55, 0.7):
                pt.line(rootb + dw * BL['wing'] * 0.9 * k_ + V(0, -6), rootb + dw * BL['wing'] * 0.9 * k_ + V(0, 8), (10, 9, 20), 1)
        draw_beru_wing(pt, rootb + V(1 * f, 2), P['wa'], P['wl'], P['wblur'], f)

    def arm(k, near):
        full = want('arm' + k.upper())
        fore_only = want('fore' + k.upper())
        if not (full or fore_only):
            return
        sev = P['sev' + k.upper()] and full
        up_c = B_LIMB
        if full:
            pt.cap(q['sh_' + k], q['el_' + k], 6.5, 5.5, up_c)
            pt.line(q['sh_' + k] + D(P['ua_' + k] + 90, f) * 1, q['el_' + k] + D(P['ua_' + k] + 90, f) * 1, B_RED, 1)
            pt.orb(q['el_' + k], 5.5, B_BODY)
        else:   # severed forearm prop: ragged ichor-red cut end at the elbow
            pt.orb(q['el_' + k], 4.2, dict(B_LIMB, base=BLOOD_B[1], shade=BLOOD_B[0], hi=BLOOD_B[2]))
        if sev:
            # ragged flat cut at the elbow - the stump
            pt.cap(q['el_' + k], q['el_' + k] + D(P['ua_' + k], f) * 2, 4, 4, dict(B_LIMB, base=BLOOD_B[1], shade=BLOOD_B[0], hi=BLOOD_B[2]), dith=False)
            if P['regen'] > 0.02:   # shadow regeneration: translucent (dithered) forearm knitting back, never solid until finished
                d = D(P['fa_' + k], f)
                nn = V(-d[1], d[0])
                L = BL['fa'] * min(1.0, P['regen'])
                e = q['el_' + k]
                pt.dither_poly([e + nn * 5, e + d * L + nn * 3.5, e + d * L - nn * 3.5, e - nn * 5], (124, 88, 200), 0.5)
                pt.dither_poly([e + nn * 3, e + d * L * 0.8 + nn * 2, e + d * L * 0.8 - nn * 2, e - nn * 3], (210, 190, 255), 0.25)
            return
        pt.cap(q['el_' + k], q['wr_' + k], 5.5, 4.2, up_c)
        pt.line(q['el_' + k] + D(P['fa_' + k] + 90, f) * 1, q['wr_' + k] + D(P['fa_' + k] + 90, f) * 1, B_RED, 1)
        pt.cap(q['wr_' + k], q['hd_' + k], 4.4, 3.2, B_BODY)
        draw_beru_claws(pt, q['hd_' + k], P['fa_' + k] + (6 if k == 'a' else -4), P['ca_' + k], f)

    def leg(k):
        if not want('legs'):
            return
        pt.cap(q['hp_' + k], q['kn_' + k], 8.5, 6.5, B_BODY)
        pt.line(q['hp_' + k] + D(P['th_' + k] + 90, f) * 2, q['kn_' + k] + D(P['th_' + k] + 90, f) * 2, B_RED, 1)
        pt.orb(q['kn_' + k], 6, B_ARMOR)
        pt.cap(q['kn_' + k], q['an_' + k], 6, 4.5, B_BODY)
        pt.line(q['kn_' + k] + D(P['sh_' + k] + 90, f) * 1, q['an_' + k] + D(P['sh_' + k] + 90, f) * 1, B_RED, 1)
        pt.cap(q['an_' + k], q['to_' + k], 4.5, 2.6, B_BODY)
        d = D(P['ft_' + k], f)
        for da in (-18, 6):
            pt.line(q['to_' + k], q['to_' + k] + D(P['ft_' + k] + da, f) * 5, (170, 172, 200), 1)

    # ---- order: far arm, far leg, torso, near leg, head, near arm
    arm('b', False)
    leg('b')
    if want('torso'):
        pt.cap(q['hip'], q['chest'], 10.5, 14, B_BODY, rim=3)
        nrm = D(P['ta'] + 90, f)
        pt.line(q['hip'] + nrm * 4, q['chest'] + nrm * 5 - D(P['ta'], f) * 6, B_RED, 1)
        pt.line(q['hip'] + nrm * 1 + D(P['ta'], f) * 6, q['hip'] + nrm * 9 + D(P['ta'], f) * 6, (14, 17, 36), 1)
        # segmented abdomen bands
        for u in (0.18, 0.34, 0.5):
            c = q['hip'] + D(P['ta'], f) * (BL['torso'] * u)
            pt.line(c - nrm * 8, c + nrm * 8, (14, 17, 36), 1)
        pt.cap(q['hip'] - D(P['ta'], f) * 2, q['hip'] + D(P['ta'], f) * 8, 11.5, 11, B_ARMOR, rim=2)
    leg('a')
    if want('torso'):
        sa = q['sh_a']
        pt.orb(sa + V(0, -1), 8.5, B_ARMOR, rim=3)          # purple pauldron (Scene 1 design)
    if want('head'):
        hc, neck = q['hc'], q['neck']
        u = D(P['ha'], f)
        v = D(P['ha'] + 90, f)
        pt.cap(neck, hc + u * 2, 6.5, 8.5, B_BODY, rim=2)
        pt.cap(hc + v * 3, hc + v * 12 + u * -2.5, 6.8, 4.2, B_BODY, rim=2)    # snout
        # mandibles
        pt.line(hc + v * 12 + u * -4, hc + v * 17 + u * -5 + u * (3 * P['mouth']) * -1, (170, 172, 200), 1)
        pt.line(hc + v * 10 + u * -5, hc + v * 14 + u * (-9 - 4 * P['mouth']), (170, 172, 200), 1)
        # eyes (exactly two, glowing)
        if P['eyes'] > 0.05:
            e1 = hc + v * 6.5 + u * 1.0
            e2 = hc + v * 2.5 + u * 2.5
            for e, s in ((e2, 0.8), (e1, 1.0)):
                ex, ey = ip(e)
                col = B_EYE if P['eyes'] < 1.5 else B_EYE_HI
                pt.px(ex, ey, col); pt.px(ex + int(f), ey, col); pt.px(ex, ey + 1, col)
                if P['eyes'] > 1.0:
                    pt.px(ex - 1, ey, B_EYE); pt.px(ex + 2 * int(f), ey, B_EYE); pt.px(ex, ey - 1, B_EYE)
                pt.px(ex, ey, B_EYE_HI)
        # antennae: two, swept back, lag with velocity
        base = hc + u * 7.5 - v * 1.0
        lag = max(-9.0, min(9.0, -vx * 0.5)) + P['ant']
        for k, da in ((0, 0), (1, 12)):
            a0 = P['ha'] - 8 - da - 38 * f * 0
            # quadratic bezier: base -> mid(up/forward) -> tip(back)
            m = base + u * (BL['ant'] * 0.7) + v * (6 + 4 * k)
            tip = base + u * (BL['ant'] * 0.2) - v * (BL['ant'] * 0.75 + 4 * k) + V(lag * f, 0) * 3 + V(0, abs(lag) * 1.2)
            bez = []
            for i in range(0, 13):
                t = i / 12
                bez.append((1 - t) ** 2 * base + 2 * (1 - t) * t * m + t * t * tip)
            pt.polyline(bez, (10, 9, 20), 3)
            pt.polyline(bez, (46, 52, 96), 1)
    arm('a', True)
    return pt, o


# ----------------------------------------------------------------------------- Meruem
ML = dict(torso=46, neck=5, head=14, thigh=34, shin=36, foot=12, ua=27, fa=27, hand=10, tail=[15, 15, 14, 14, 13, 13, 12])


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
    sh_a = chest - D(P['ta'], f) * 8 + D(P['ta'] + 90, f) * 1
    sh_b = chest - D(P['ta'], f) * 9 - D(P['ta'] + 90, f) * 4
    for k, sh in (('a', sh_a), ('b', sh_b)):
        el = sh + D(P['ua_' + k], f) * ML['ua']
        wr = el + D(P['fa_' + k], f) * ML['fa']
        hd = wr + D(P['fa_' + k] + (4 if k == 'a' else -3), f) * ML['hand']
        o['sh_' + k], o['el_' + k], o['wr_' + k], o['hd_' + k] = sh, el, wr, hd
        hp = hip + D(0, f) * (2 if k == 'a' else -3)
        kn = hp + D(P['th_' + k], f) * ML['thigh']
        an = kn + D(P['sh_' + k], f) * ML['shin']
        to = an + D(P['ft_' + k], f) * ML['foot']
        o['hp_' + k], o['kn_' + k], o['an_' + k], o['to_' + k] = hp, kn, an, to
    # tail chain: base angle tb + curvature tc per segment + wag tw
    p = hip + D(P['ta'] + 180, f) * 0 + V(-4 * f, 4)
    ang = P['tb']
    tail = [p]
    for i, L in enumerate(ML['tail']):
        ang = ang + P['tc'] + P['tw'] * math.sin(i * 0.9 + 0.5)
        p = p + D(ang, f) * L
        tail.append(p)
    o['tail'] = tail
    for k in list(o):
        if k == 'tail':
            o[k] = [rot2(t, rt) for t in o[k]]
        else:
            o[k] = rot2(o[k], rt)
    return o


def meruem_ground_y(P, o):
    return max(o['an_a'][1] + 7, o['an_b'][1] + 7, o['to_a'][1] + 4, o['to_b'][1] + 4)


def render_meruem(P, parts=None, S=440):
    f = P['f']
    pt = Paint(S, th=1.38)
    o = meruem_fk(P)
    P = _eff(P)
    C = V(S // 2, S // 2)
    q = {k: ([t + C for t in v] if k == 'tail' else v + C) for k, v in o.items()}
    want = (lambda g: True) if parts is None else (lambda g: g in parts)

    # aura (Nen) behind the body when active: dithered green/violet halo
    if P['aura'] > 0.02 and want('torso'):
        for rr, col, lv in ((30, (80, 200, 150), 0.18), (22, (150, 120, 240), 0.28), (14, (180, 255, 200), 0.34)):
            for key in ('hip', 'chest'):
                m = np.zeros((S, S), np.uint8)
                cv2.circle(m, ip(q[key]), int(rr * (0.5 + 0.6 * P['aura'])), 255, -1, cv2.LINE_8)
                yy, xx = np.mgrid[0:S, 0:S]
                sel = (m > 0) & (BAYER[yy & 3, xx & 3] < lv * 16 * P['aura'] * 1.6)
                pt.img[sel] = col + (255,)

    # tail (behind legs)
    if want('tail'):
        tl = q['tail']
        n = len(tl) - 1
        for i in range(n):
            r0 = 8.6 - i * 0.95
            r1 = 8.6 - (i + 1) * 0.95
            pt.cap(tl[i], tl[i + 1], max(r0, 1.8), max(r1, 1.8), M_BODY, rim=2)
        # fin tip
        d = tl[-1] - tl[-2]
        dn = d / (math.hypot(*d) + 1e-6)
        tip = tl[-1] + dn * 7
        pt.poly([tl[-1] + V(-dn[1], dn[0]) * 3, tip, tl[-1] - V(-dn[1], dn[0]) * 3], M_DARK, rim=1, dith=False)
        for i in range(1, n, 2):
            nn = V(-(tl[i + 1] - tl[i])[1], (tl[i + 1] - tl[i])[0])
            nn = nn / (math.hypot(*nn) + 1e-6)
            pt.line(tl[i] - nn * 5, tl[i] + nn * 5, M_BODY['deep'], 1)

    def arm(k):
        if not want('arm' + k.upper()):
            return
        sev = P['sev' + k.upper()]
        pt.cap(q['sh_' + k], q['el_' + k], 6.2, 5.2, M_BODY)
        pt.orb(q['el_' + k], 5, M_ORB)
        if sev:
            pt.cap(q['el_' + k], q['el_' + k] + D(P['ua_' + k], f) * 2, 4, 4, dict(M_BODY, base=BLOOD_M[1], shade=BLOOD_M[0], hi=BLOOD_M[2]), dith=False)
            return
        pt.cap(q['el_' + k], q['wr_' + k], 5.2, 4.0, M_BODY)
        pt.cap(q['wr_' + k] - D(P['fa_' + k], f) * 8, q['wr_' + k], 4.6, 4.2, M_DARK, rim=1)
        pt.cap(q['wr_' + k], q['hd_' + k], 4.2, 3.0, M_DARK, rim=1)
        base = q['hd_' + k]
        for i in range(3):
            d = D(P['fa_' + k] + 4 + (i - 1) * (14 + 22 * P['ca_' + k]), f)
            pt.line(base, base + d * 6, (20, 26, 24), 3)
            pt.line(base, base + d * 6, (150, 172, 150), 1)

    def leg(k):
        if not want('legs'):
            return
        pt.cap(q['hp_' + k], q['kn_' + k], 8.5, 6.6, M_BODY)
        pt.orb(q['kn_' + k], 6.2, M_ORB)
        pt.px(*ip(q['kn_' + k] + V(0, 1)), M_PURPLE)
        pt.cap(q['kn_' + k], q['an_' + k], 6.2, 4.6, M_BODY)
        pt.cap(q['an_' + k], q['to_' + k], 4.8, 3.2, M_DARK, rim=1)

    arm('b')
    leg('b')
    if want('torso'):
        pt.cap(q['hip'], q['chest'], 10.5, 13.5, M_BODY, rim=3)
        nrm = D(P['ta'] + 90, f)
        # dark green abdomen plate (Scene 1 design) down the front
        pt.cap(q['hip'] + nrm * 3, q['hip'] + D(P['ta'], f) * 26 + nrm * 3.5, 4.6, 4.4, M_DARK, rim=1, dith=False)
        for u_ in (0.12, 0.26, 0.4):
            c = q['hip'] + D(P['ta'], f) * (ML['torso'] * u_) + nrm * 3
            pt.line(c - nrm * 3, c + nrm * 4, (110, 134, 112), 1)
        for cc in (0.78,):
            c = q['hip'] + D(P['ta'], f) * (ML['torso'] * cc) + nrm * 3
            pt.px(*ip(c), M_PURPLE); pt.px(*ip(c + nrm * 3), M_PURPLE)
    leg('a')
    if want('torso'):
        pt.orb(q['sh_a'] + V(0, -2), 8.5, M_ORB, rim=3)    # big pale shoulder orb
    if want('head'):
        hc, neck = q['hc'], q['neck']
        u = D(P['ha'], f)
        v = D(P['ha'] + 90, f)
        pt.cap(neck, hc + u * 1, 6.0, 8.0, M_BODY, rim=2)
        pt.cap(hc + v * 2 + u * -2, hc + v * 4.5 + u * -3, 6.8, 5.4, M_BODY, rim=2)     # face / jaw
        # central head crest, swept back (single crest - no horns)
        pt.poly([hc + u * 5 + v * 3, hc + u * 9 - v * 6, hc + u * 8 - v * 17, hc + u * 2 - v * 7], M_BODY, rim=2, dith=False)
        # purple facial markings / eye band
        a, b = hc + v * 1 + u * 2.5, hc + v * 11 + u * 2.5
        pt.line(a, b, M_PURPLE, 3)
        pt.line(a + u * -4, b + u * -4 - v * 2, M_PURPLE_D, 2)
        if P['eyes'] > 0.05:
            e = hc + v * 8 + u * 2.5
            pt.px(*ip(e), (250, 250, 235)); pt.px(*ip(e) + np.array([0, 1]), (30, 20, 50)) if False else None
        # mouth line / smirk
        m0 = hc + v * 5 + u * -3
        pt.line(m0, m0 + v * 4 + u * (-1.5 * P['smirk']), M_BODY['deep'], 1)
    arm('a')
    return pt, o


# ----------------------------------------------------------------------------- world blit
def solve_root(P, fk, ground_fn):
    """Return root (hip) world position for a pose."""
    o = fk(P)
    g = float(P.get('g', 1))
    y_solved = GROUND - P['gy'] - ground_fn(P, o)       # feet resting on the street
    y = g * y_solved + (1.0 - g) * P['y']                # g blends ground-snap vs explicit airborne y
    return V(P['x'], y), o
