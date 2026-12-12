"""
wounds3.py - persistent injury layer at the v2.1 scale (sprites are drawn with k = PPM/U, so anchors and lengths scale).

A wound is a dict (t0 = SIM frame it is inflicted, part, u = position along the part 0..1, s = sideways offset,
kind, ...). It is repainted on the sprite EVERY frame after t0, only where the sprite already has pixels. That is
what makes the injury ledger continuous inside a scene and handed to the next one unchanged.
Kinds: slash cut puncture crack scorch veins drip
"""
import math
import numpy as np
import cv2
from pixrig import BLOOD_M, BLOOD_B, M_PURPLE, M_PURPLE_D

C = 220


def anchors(o, k, yaw=1.0):
    kx = k * max(abs(yaw), 0.55)
    g = lambda key: np.array([C + o[key][0] * kx, C + o[key][1] * k], float)
    a = {'torso': (g('hip'), g('chest')), 'head': (g('neck'), g('hc')), 'pauld': (g('sh_a'), g('sh_a'))}
    for s in 'ab':
        a['ua_' + s] = (g('sh_' + s), g('el_' + s))
        a['fa_' + s] = (g('el_' + s), g('wr_' + s))
        a['lg_' + s] = (g('hp_' + s), g('kn_' + s))
        a['sk_' + s] = (g('kn_' + s), g('an_' + s))
    return a


def _line(img, p0, p1, col):
    cv2.line(img, (int(round(p0[0])), int(round(p0[1]))), (int(round(p1[0])), int(round(p1[1]))), tuple(col) + (255,), 1, cv2.LINE_8)


def _px(img, x, y, col):
    if 0 <= y < img.shape[0] and 0 <= x < img.shape[1]:
        img[y, x] = tuple(col) + (255,)


def draw_wounds(spr, o, wounds, frame, blood, k, yaw=1.0):
    """paint wounds onto spr (RGBA, in place). o = unscaled rig FK dict of the same pose."""
    if not wounds:
        return
    A = anchors(o, k, yaw)
    tmp = np.zeros_like(spr)
    s = max(0.5, k * 1.2)
    for w in wounds:
        if frame < w['t0'] or w['part'] not in A:
            continue
        age = frame - w['t0']
        p0, p1 = A[w['part']]
        d = p1 - p0
        L = math.hypot(*d) + 1e-6
        nrm = np.array([-d[1], d[0]]) / L
        c = p0 + d * w.get('u', 0.5) + nrm * w.get('s', 0.0) * s
        kind = w['kind']
        ang = math.radians(w.get('ang', 55))
        dv = np.array([math.cos(ang), math.sin(ang)])
        pv = np.array([-dv[1], dv[0]])
        ln = max(3.0, w.get('len', 11) * s)
        if kind in ('slash', 'cut'):
            for i in ((-1, 0, 1) if kind == 'slash' else (0,)):
                a = c + pv * i * 3.0 * s - dv * ln / 2
                b = c + pv * i * 3.0 * s + dv * ln / 2
                _line(tmp, a, b, blood[0])
                _line(tmp, a + dv, b - dv, blood[2] if (i + age // 40) % 2 == 0 else blood[1])
                end = b if b[1] > a[1] else a
                for j in range(int(min(w.get('drip', 12) * s, age * 0.4))):
                    _px(tmp, int(end[0]) + (1 if j > 6 else 0), int(end[1]) + 1 + j, blood[1])
        elif kind == 'puncture':
            x, y = int(round(c[0])), int(round(c[1]))
            _px(tmp, x, y, blood[0]); _px(tmp, x + 1, y, blood[0]); _px(tmp, x, y + 1, blood[0])
            for dx, dy in ((-2, 0), (2, 0), (0, -2)):
                _px(tmp, x + dx, y + dy, blood[1])
            for j in range(int(min(9, age * 0.3))):
                _px(tmp, x, y + 2 + j, blood[1])
        elif kind == 'crack':
            pts = [c - dv * ln / 2 + dv * ln * i / 4 + pv * ((3 if i % 2 else -3) * 0.7 * s if i else 0) for i in range(5)]
            for i in range(4):
                _line(tmp, pts[i], pts[i + 1], (170, 168, 204))
        elif kind == 'scorch':
            r = max(2.0, w.get('len', 6) * s)
            yy, xx = np.mgrid[0:tmp.shape[0], 0:tmp.shape[1]]
            dd = (xx - c[0]) ** 2 + (yy - c[1]) ** 2
            tmp[(dd <= r * r) & (((xx + yy) & 1) == 0)] = (16, 12, 26, 255)
            tmp[dd <= (r * 0.5) ** 2] = (12, 9, 20, 255)
        elif kind == 'drip':                                        # a stump leaking: grows, never stops
            x, y = int(round(c[0])), int(round(c[1]))
            for j in range(int(min(w.get('len', 30) * s, age * 0.5))):
                _px(tmp, x + (j // 9) % 2, y + 1 + j, blood[1] if j % 5 else blood[2])
        elif kind == 'veins':                                       # poison creeping from the puncture toward the shoulder
            prog = min(1.0, age / w.get('grow', 90.0))
            target = p0 + (p0 - p1) * w.get('reach', 0.8)
            span = math.hypot(*(target - c))
            tot = span * prog
            dirv = (target - c) / (span + 1e-6)
            nv = np.array([-dirv[1], dirv[0]])
            for i in range(1, int(tot) + 1):
                pt = c + dirv * i + nv * math.sin(i * 0.9) * 1.2
                _px(tmp, int(round(pt[0])), int(round(pt[1])), M_PURPLE)
                if i % 4 == 0:
                    for sg in (-1, 1):
                        _line(tmp, pt, pt + nv * sg * (2 + (i % 3)), M_PURPLE_D)
    sel = (tmp[..., 3] > 0) & (spr[..., 3] > 0)
    spr[sel] = tmp[sel]
