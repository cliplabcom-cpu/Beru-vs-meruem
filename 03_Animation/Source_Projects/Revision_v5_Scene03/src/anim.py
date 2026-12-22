"""
anim.py - shared animation layer on top of the keyframed poses. One Animator per fighter, stepped once per
SIM frame (never during hit-stop, so impact freezes stay frozen).

  follow-through : arms / torso / head chase their keyed angle through a damped spring (forearm lags upper arm)
  recoil         : kick() pushes the springs of a fighter who has just been hit
  idle life      : breathing, finger flex, head drift (sums of unrelated sines, so no short loop)
  head tracking  : eyes/head follow the opponent
  foot planting  : grounded feet stay where they are put; a step lifts one foot at a time (2-bone IK)
  tail (Meruem)  : segment chain, each segment follows the previous one late; floor collision
  antennae/wings : spring from head acceleration; real wingbeat with motion ghosts (Beru)
"""
import math
import numpy as np
from pixrig import GROUND, D, beru_fk, beru_ground_y, meruem_fk, meruem_ground_y, meruem_tail_rest, BL, ML

SPRUNG = {  # key: (stiffness, damping). Lower stiffness = later and looser.
    'ta': (.62, .42), 'ha': (.45, .50),
    'ua_a': (.66, .42), 'fa_a': (.50, .50), 'ua_b': (.62, .42), 'fa_b': (.46, .50),
}


def clamp(v, a, b):
    return max(a, min(b, v))


def step_spring(x, v, target, k, damp):
    v = (v + (target - x) * k) * damp
    return x + v, v


def tail_strike(i, n, f, t, theta, rest_i):
    """Angle of segment i at frame f for a whip whose TIP lands on frame t in direction theta (local).
    The base leads (time offset), so the curve travels down the tail like a real whip."""
    ft = f + (n - 1 - i) * 0.30
    bend = (i - (n - 1) / 2.0)
    keys = [(t - 11, rest_i),
            (t - 5, 158 - bend * 9),                 # wind-up: drawn back and coiled
            (t - 3, 232 - bend * 3),                 # accelerating over the top
            (t, 360 + theta + bend * 2.2),           # contact
            (t + 3, 360 + theta + 20 + bend * 6),    # follow-through
            (t + 7, 330 + theta - bend * 5),         # recoil
            (t + 14, rest_i)]
    if ft <= keys[0][0] or ft >= keys[-1][0]:
        return rest_i
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= ft <= b:
            u = (ft - a) / (b - a)
            if b == t:
                u = u ** 1.6                          # fastest at the moment of impact
            elif a != t:
                u = u * u * (3 - 2 * u)
            return va + (vb - va) * u


WHIP2_FROM = 666   # strikes at/after this sim frame (Scene 3) use the travelling-wave whip; earlier ones keep the approved Scene 1-2 motion


def tail_whip2(i, n, f, t, theta, rest_i):
    """Scene 3 whip: the wave takes ~8 frames to run base->tip, the tail is drawn back and coiled before it snaps,
    the tip lands on frame t, then curls through and recoils (no rigid rotating rod)."""
    ft = f + (n - 1 - i) * 0.85
    bend = (i - (n - 1) / 2.0)
    keys = [(t - 15, rest_i),
            (t - 9, 150 - bend * 16),                # draw back and coil
            (t - 6, 138 - bend * 20),                # anticipation: a hair further back
            (t - 3, 240 - bend * 5),                 # whips over the top
            (t, 360 + theta + bend * 1.5),           # contact
            (t + 4, 360 + theta + 28 + bend * 9),    # follow-through, tip curls
            (t + 9, 325 + theta - bend * 7),         # recoil
            (t + 17, rest_i)]
    if ft <= keys[0][0] or ft >= keys[-1][0]:
        return rest_i
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= ft <= b:
            u = (ft - a) / (b - a)
            u = u ** 1.7 if b == t else (u ** 1.4 if b == t - 3 else u * u * (3 - 2 * u))
            return va + (vb - va) * u


def leg_ik(hip, target, l1, l2, f):
    """Angles (local facing-right frame) for thigh and shin so the ankle reaches target; knee bends forward."""
    d = target - hip
    dx, dy = d[0] * f, d[1]
    dist = clamp(math.hypot(dx, dy), abs(l1 - l2) + 0.5, l1 + l2 - 0.5)
    base = math.degrees(math.atan2(dy, dx))
    a = math.degrees(math.acos(clamp((l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist), -1, 1)))
    th = base - a
    knee = (l1 * math.cos(math.radians(th)), l1 * math.sin(math.radians(th)))
    sh = math.degrees(math.atan2(math.sin(math.radians(base)) * dist - knee[1], math.cos(math.radians(base)) * dist - knee[0]))
    return th, sh


class Animator:
    def __init__(self, who, seed=0):
        self.who = who
        self.fk, self.gfn, self.L = (beru_fk, beru_ground_y, BL) if who == 'B' else (meruem_fk, meruem_ground_y, ML)
        self.s = {}                       # sprung values
        self.v = {}                       # spring velocities
        self.feet = None                  # planted world x per foot
        self.step = None                  # active step: dict(k, x0, x1, t, n, lift)
        self.prev_x = None
        self.prev_f = None
        self.phase = seed * 1.7
        self.tail = None
        self.tail_v = None
        self.strikes = []                 # (contact frame, local direction) set by the scene
        self.ant = np.zeros(2)
        self.ant_v = np.zeros(2)
        self.head_prev = None
        self.head_vel = np.zeros(2)
        self.wing_hist = []
        self.footfalls = []               # (x, strength) produced this frame
        self.tight = False                # set while attacking: no spring lag at the moment of contact

    # ------------------------------------------------------------------ reaction to being hit
    def kick(self, dirx, strength, f):
        """dirx = world direction of the blow; the torso, head and arms are thrown that way."""
        s = clamp(strength, 1, 14) * dirx * f
        for key, gain in (('ta', 1.5), ('ha', 2.4), ('ua_a', 1.8), ('ua_b', 1.8), ('fa_a', 1.2), ('fa_b', 1.2)):
            self.v[key] = self.v.get(key, 0.0) + s * gain

    # ------------------------------------------------------------------ main step
    def apply(self, P, f, other_head=None, calm=True):
        """P = keyed pose (copied by caller). f = sim frame. Returns the animated pose."""
        self.footfalls = []
        t = f + self.phase * 10
        rot = P['rot']
        upright = abs(rot) < 12
        hurt = P.get('mouth', 0) > 0.5
        vx = 0.0 if self.prev_x is None else P['x'] - self.prev_x
        grounded = P.get('g', 1) > 0.9 and upright and not P.get('down', False)

        # ---- idle life
        if upright and not hurt:
            amp = 1.0 if calm else 0.45
            br = math.sin(t * 0.145)                                  # breath, ~1.8 s
            P['ta'] += amp * (1.5 * br + 0.5 * math.sin(t * 0.053))
            P['ha'] += amp * (-0.9 * br + 2.2 * math.sin(t * 0.047 + 2) * math.sin(t * 0.021))
            for k, ph in (('a', 0.0), ('b', 2.1)):
                P['ua_' + k] += amp * (2.2 * br + 1.2 * math.sin(t * 0.083 + ph))
                P['fa_' + k] += amp * (3.0 * math.sin(t * 0.110 + ph) * (0.5 + 0.5 * math.sin(t * 0.031 + ph)))
                P['ca_' + k] = clamp(P['ca_' + k] + amp * 0.22 * math.sin(t * 0.19 + ph) * math.sin(t * 0.043 + ph), 0, 1)

        # ---- head tracking toward the opponent
        if other_head is not None and upright and not hurt and self.head_prev is not None:
            d = other_head - self.head_prev
            if d[0] * P['f'] > 4:
                elev = math.degrees(math.atan2(d[1], d[0] * P['f']))
                P['ha'] += clamp(elev * 0.55, -24, 20)

        # ---- follow-through springs
        flipped = self.prev_f is not None and self.prev_f != P['f']
        for key, (k, damp) in SPRUNG.items():
            if key not in self.s or flipped:
                self.s[key], self.v[key] = P[key], 0.0
            if self.tight:                       # attacking: close on the key fast, no momentum, so the limb arrives on time
                self.s[key], self.v[key] = self.s[key] + (P[key] - self.s[key]) * 0.7, 0.0
            else:
                self.s[key], self.v[key] = step_spring(self.s[key], self.v.get(key, 0.0), P[key], k, damp)
            P[key] = self.s[key]

        # ---- airborne: body leans into travel, legs and arms trail, hover bobs with the wingbeat
        if P.get('g', 1) < 0.5 and upright and not hurt:
            drag = clamp(vx * P['f'], -14, 18)
            P['ta'] += drag * 0.8
            for k, ph in (('a', 0.0), ('b', 1.4)):
                P['th_' + k] += drag * 1.3 + 3.0 * math.sin(f * 0.21 + ph)
                P['sh_' + k] += drag * 1.7 + 4.0 * math.sin(f * 0.21 + ph - 0.8)
                P['ft_' + k] += drag
            if self.who == 'B':
                P['y'] += 2.6 * math.sin(f * 0.52) * clamp(1.0 - abs(vx) / 8.0, 0, 1)

        # ---- weight: lean into horizontal acceleration
        lean = clamp(vx * P['f'] * 0.55, -9, 12)
        if upright:
            P['ta'] += lean

        # ---- foot planting
        if grounded and abs(vx) <= 7.5 and not flipped:
            self._plant(P, vx)
        else:
            self.feet, self.step = None, None
        self.prev_x, self.prev_f = P['x'], P['f']
        return P

    def _plant(self, P, vx):
        o = self.fk(P)
        hip_y = GROUND - P['gy'] - self.gfn(P, o)
        low = max(o['an_a'][1], o['an_b'][1])
        ank_y = hip_y + low                                            # world y of a planted ankle
        want = {k: P['x'] + o['an_' + k][0] for k in 'ab'}
        if self.feet is None:
            self.feet = dict(want)
        if self.step is None:
            err = {k: want[k] - self.feet[k] for k in 'ab'}
            k = max(err, key=lambda q: abs(err[q]))
            walking = abs(vx) > 1.2
            if abs(err[k]) > (13 if walking else 9):
                n = 7 if walking else 5
                self.step = dict(k=k, x0=self.feet[k], x1=want[k] + vx * n * 0.9, t=0, n=n, lift=13 if walking else 8)
        pos = {k: (self.feet[k], ank_y) for k in 'ab'}
        if self.step is not None:
            s = self.step
            s['t'] += 1
            u = s['t'] / s['n']
            ue = u * u * (3 - 2 * u)
            pos[s['k']] = (s['x0'] + (s['x1'] - s['x0']) * ue, ank_y - math.sin(math.pi * u) * s['lift'])
            if s['t'] >= s['n']:
                self.feet[s['k']] = s['x1']
                self.footfalls.append((s['x1'], 1.0 if s['lift'] > 9 else 0.5))
                self.step = None
        for k in 'ab':
            hp = np.array([P['x'], hip_y]) + o['hp_' + k]
            th, sh = leg_ik(hp, np.array(pos[k], float), self.L['thigh'], self.L['shin'], P['f'])
            P['th_' + k], P['sh_' + k] = th, sh
            P['ft_' + k] = 6 if not (self.step and self.step['k'] == k) else 24

    # ------------------------------------------------------------------ after the root position is known
    def secondary(self, P, root, o, f):
        """Adds tail / antennae / wing state to the pose, using the world position of this frame."""
        head = root + o['hc']
        vel = np.zeros(2) if self.head_prev is None else head - self.head_prev
        acc = vel - self.head_vel
        self.head_prev, self.head_vel = head.copy(), vel
        if self.who == 'M':
            self._tail(P, root, vel, f)
        else:
            self._antennae(P, acc, vel, f)
            self._wings(P, vel, f)
        return P

    def _tail(self, P, root, vel, f):
        rest = meruem_tail_rest(dict(P, tb=clamp(P['tb'], 140, 232)))   # swings come from self.strikes
        n = len(rest)
        if self.tail is None:
            self.tail, self.tail_v = list(rest), [0.0] * n
        local_vx = clamp(vel[0] * P['f'], -14, 14)
        new, new_v = list(self.tail), list(self.tail_v)
        for i in range(n):
            curl = rest[i] - (rest[i - 1] if i else 0)
            target = rest[0] if i == 0 else self.tail[i - 1] + curl   # previous segment LAST frame = delay
            if i:
                target = 0.62 * target + 0.38 * (new[i - 1] + curl)
            target += math.sin(f * 0.11 - i * 0.55) * (0.5 + i * 0.28)  # resting sway, travels to the tip
            target += local_vx * 0.35 * (i / n) - clamp(vel[1], -10, 10) * 0.5 * (i / n)
            new[i], new_v[i] = step_spring(self.tail[i], self.tail_v[i], target, 0.40 - i * 0.012, 0.60)
        for t, theta in self.strikes:
            v2 = t >= WHIP2_FROM
            if t - 11 - n * 0.3 - (4 + n * 0.55 if v2 else 0) <= f <= t + (17 if v2 else 14):
                driven = [(tail_whip2 if v2 else tail_strike)(i, n, f, t, theta, rest[i]) for i in range(n)]
                new_v = [driven[i] - self.tail[i] for i in range(n)]
                new_v = [clamp(v, -25, 25) * 0.5 for v in new_v]
                new = driven
        self.tail, self.tail_v = new, new_v
        # floor: a segment that would go under the street lies along it instead
        ang = list(new)
        y = root[1] + 3
        floor = GROUND + 4
        for i, L in enumerate(ML['tail']):
            a = ang[i] + P['rot']
            ny = y + math.sin(math.radians(a)) * L
            if ny > floor:
                s = clamp((floor - y) / L, -1, 1)
                lift = math.degrees(math.asin(s))
                back = math.cos(math.radians(a)) < 0
                ang[i] = (180 - lift if back else lift) - P['rot']
                ny = floor
            y = ny
        P['tail_ang'] = ang

    def _antennae(self, P, acc, vel, f):
        target = np.array([clamp(-vel[0] * 1.1, -14, 14), clamp(-vel[1] * 0.9, -10, 14)])
        self.ant_v = (self.ant_v + (target - self.ant) * 0.30 - np.clip(acc, -8, 8) * 0.35) * 0.72
        self.ant = np.clip(self.ant + self.ant_v, -18, 18)
        P['ant_dx'] = float(self.ant[0] + math.sin(f * 0.13) * 1.6 + math.sin(f * 0.047) * 1.4)
        P['ant_dy'] = float(self.ant[1] + math.sin(f * 0.17 + 1) * 1.2)

    def _wings(self, P, vel, f):
        airborne = P.get('g', 1) < 0.5
        blur = P.get('wblur', 0.0)
        speed = float(np.hypot(*vel))
        if airborne or blur > 0.2:
            diving = abs(P['rot']) > 70 and speed > 9
            # beat: 4-frame cycle (6 Hz at 24 fps); a dive sweeps the wings back and only trembles them
            beat = (1.0, 0.15, -1.0, -0.15)[f % 4]
            amp = 9 if diving else 34 * clamp(0.4 + blur, 0.4, 1.0)
            centre = (196 - P['rot'] * 0.15) if diving else -128
            if diving:                                   # swept along the body, trailing
                centre = (P['ta'] + P['rot'] + 180 + 14) % 360
            P['wa_draw'] = centre + amp * beat
            P['wb_draw'] = centre - 18 + amp * (1.0, 0.15, -1.0, -0.15)[(f + 3) % 4]
            self.wing_hist = (self.wing_hist + [(P['wa_draw'], P['wb_draw'])])[-3:]
            if len(self.wing_hist) == 3 and not diving:
                P['wa_ghost'] = (self.wing_hist[1][0],)
                P['wb_ghost'] = (self.wing_hist[1][1],)
        else:
            # folded, with an occasional restless flick
            self.wing_hist = []
            flick = max(0.0, math.sin(f * 0.071 + 1.3) - 0.92) * 140
            rot = P['rot']
            if abs(rot) > 45:                      # knocked down: wings lie along the back, above the street
                P['wa_draw'], P['wb_draw'] = 100 + rot + flick, 112 + rot
            else:
                P['wa_draw'] = 122 + (P['wa'] + 160) * 1.6 + rot + flick
                P['wb_draw'] = 112 + (P['wb'] + 168) * 1.6 + rot + flick * 0.7
