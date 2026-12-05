"""
wounds.py - persistent injury layer. A wound is (start frame, part, position on part, kind); it is redrawn on the
sprite EVERY frame after it was inflicted, which is what guarantees continuity inside the scene and lets the
same ledger be handed to Scene 3. Wounds are only painted where the sprite already has pixels.
"""
import math
import numpy as np
import cv2
from pixrig import BLOOD_M, BLOOD_B, M_PURPLE, M_PURPLE_D

C = 220


def anchors(o):
    """part -> (p0, p1) canvas coords from a render's FK dict (hip-relative)."""
    g = lambda k: o[k] + np.array([C, C], float)
    a = {'torso': (g('hip'), g('chest')), 'head': (g('neck'), g('hc')), 'pauld': (g('sh_a'), g('sh_a'))}
    for k in 'ab':
        a['ua_' + k] = (g('sh_' + k), g('el_' + k))
        a['fa_' + k] = (g('el_' + k), g('wr_' + k))
        a['lg_' + k] = (g('hp_' + k), g('kn_' + k))
        a['sk_' + k] = (g('kn_' + k), g('an_' + k))
    return a


def _line(img, p0, p1, col):
    cv2.line(img, (int(round(p0[0])), int(round(p0[1]))), (int(round(p1[0])), int(round(p1[1]))), tuple(col) + (255,), 1, cv2.LINE_8)


def draw_wounds(sprite_rgba, o, wounds, frame, blood):
    """Paint wounds onto sprite_rgba in place. blood = BLOOD_M / BLOOD_B."""
    if not wounds:
        return
    A = anchors(o)
    tmp = np.zeros_like(sprite_rgba)
    for w in wounds:
        if frame < w['t0'] or w['part'] not in A:
            continue
        age = frame - w['t0']
        p0, p1 = A[w['part']]
        d = p1 - p0
        L = math.hypot(*d) + 1e-6
        nrm = np.array([-d[1], d[0]]) / L
        c = p0 + d * w.get('u', 0.5) + nrm * w.get('s', 0.0)
        k = w['kind']
        ang = math.radians(w.get('ang', 55))
        dv = np.array([math.cos(ang), math.sin(ang)])
        pv = np.array([-dv[1], dv[0]])
        ln = w.get('len', 11)
        if k in ('slash', 'cut'):
            offs = (-1, 0, 1) if k == 'slash' else (0,)
            for i in offs:
                a = c + pv * i * 3.2 - dv * ln / 2
                b = c + pv * i * 3.2 + dv * ln / 2
                _line(tmp, a, b, blood[0])
                _line(tmp, a + dv * 1.5, b - dv * 1.5, blood[2] if (i + age // 40) % 2 == 0 else blood[1])
                # trickle running down from the lower end of each cut
                tl = int(min(w.get('drip', 12), age * 0.45))
                end = b if b[1] > a[1] else a
                for j in range(tl):
                    tmp[int(end[1]) + 1 + j, int(round(end[0])) + (1 if j > 6 else 0)] = blood[1] + (255,)
        elif k == 'puncture':
            x, y = int(round(c[0])), int(round(c[1]))
            tmp[y - 1:y + 1, x - 1:x + 1] = blood[0] + (255,)
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                tmp[y + dy, x + dx] = blood[1] + (255,)
            tl = int(min(10, age * 0.3))
            for j in range(tl):
                tmp[y + 2 + j, x] = blood[1] + (255,)
        elif k == 'crack':
            pts = [c - dv * ln / 2]
            for i in range(1, 5):
                pts.append(c - dv * ln / 2 + dv * ln * i / 4 + pv * (3 if i % 2 else -3) * 0.7)
            for i in range(4):
                _line(tmp, pts[i], pts[i + 1], (170, 168, 204))
            x, y = int(round(c[0])), int(round(c[1]))
            tmp[y, x] = blood[0] + (255,)
        elif k == 'scorch':
            r = w.get('len', 6)
            yy, xx = np.mgrid[0:tmp.shape[0], 0:tmp.shape[1]]
            sel = ((xx - c[0]) ** 2 + (yy - c[1]) ** 2 <= r * r) & (((xx + yy) & 1) == 0)
            tmp[sel] = (16, 12, 26, 255)
            sel2 = ((xx - c[0]) ** 2 + (yy - c[1]) ** 2 <= (r * 0.5) ** 2)
            tmp[sel2] = (12, 9, 20, 255)
        elif k == 'veins':
            # creeping poison: grows from the puncture up the limb toward the shoulder, with side branches
            prog = min(1.0, age / w.get('grow', 90.0))
            target = p0 + (p0 - p1) * w.get('reach', 0.8) if w.get('toward', 'shoulder') == 'shoulder' else p1
            tot = math.hypot(*(target - c)) * prog
            dirv = (target - c) / (math.hypot(*(target - c)) + 1e-6)
            nv = np.array([-dirv[1], dirv[0]])
            last = c
            for i in range(1, int(tot) + 1):
                wob = math.sin(i * 0.9) * 1.4
                pt = c + dirv * i + nv * wob
                tmp[int(round(pt[1])), int(round(pt[0]))] = M_PURPLE + (255,)
                if i % 5 == 0:
                    for sgn in (-1, 1):
                        b = pt + nv * sgn * (3 + (i % 3))
                        _line(tmp, pt, b, M_PURPLE_D)
                last = pt
    sel = (tmp[..., 3] > 0) & (sprite_rgba[..., 3] > 0)
    sprite_rgba[sel] = tmp[sel]
