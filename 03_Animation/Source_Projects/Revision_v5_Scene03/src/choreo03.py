# choreo03.py - Scene 3 choreography, exec'd by scene03.py into its namespace.
# Frame numbers n are Scene 3 LOCAL SIM frames (0 = first frame after Scene 2). Output frame = n + hit-stops that came before it.
# Rig angles: 0 forward, 90 down, -90 up; rot < 0 tips the body backwards (head toward the rear), rot > 0 forward.
import math
from stage21 import FK, U
from pixrig import BERU_DEF, MERUEM_DEF, make_pose


for _n in ('fold', 'stand', 'guard', 'jab', 'jabB', 'swipe', 'one', 'cross', 'slam', 'kick', 'lunge', 'brake', 'reach', 'fall', 'dash', 'rebound', 'struck', 'hurt_hi'):
    BP2.setdefault(_n, BP[_n])                      # more of the existing Scene 1-2 poses, nothing new invented
for _n in ('give', 'leanback', 'coil', 'whip', 'parryA', 'parryB', 'catch', 'knee', 'backhand', 'skid', 'block', 'blast', 'load'):
    MP2.setdefault(_n, MP[_n])

BSTATE = dict(sevA=1, wtear=1.0, regen=0.5, wfold=138.0)         # Beru's permanent injuries (severed right forearm, torn far wing, regrowth stalled at 50%)


def sstep(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def b_low(name, rot, **kw):
    """metres the lowest skeleton point of Beru hangs below his hip for pose `name` at `rot`"""
    d = dict(GB); d.update(BP2[name]); d.update(kw)
    P = make_pose(BERU_DEF, f=1, **{k: v for k, v in d.items() if k in BERU_DEF and k not in ('rot', 'f')}, rot=rot)
    o = FK['B'](P)
    return max(o[k][1] for k in ('hc', 'hd_a', 'hd_b', 'to_a', 'to_b', 'an_a', 'an_b', 'kn_a', 'kn_b', 'el_b', 'chest', 'hip', 'wr_b')) / U


def b_ground(name, rot, margin=0.30, **kw):
    """hip height (m) at which pose `name` rests on the road at body rotation `rot`"""
    return b_low(name, rot, **kw) + margin


def Bk(n, name, ease='lin', **kw):
    return B_(G(n), name, ease, **dict(BSTATE, **kw))


def C3(n, *a, **kw):
    return C(G(n), *a, **kw)


def Mk(n, name, ease='io', **kw):
    return M_(G(n), name, ease, **dict(PA, **kw))          # poisoned arm stays limp


# =================================================================================================================
# PHASE A  (n 0-~70)  the blast carries Beru: apex hang -> fall -> back-first landing -> backward roll -> slide -> rest prone
# Scene 2 leaves him at xm 8.5, hips 1.6 m, rot -110, almost at rest in the air (his motion eased out): an apex.  Gravity takes over.
# =================================================================================================================
# hold key: pins the hand/foot channels Scene 2 last keyed (they would otherwise drift toward Scene 3's first key and alter Scene 2's last frames)
bt3.append(Bk(1, 'tumble', g=0, xm=8.5, alt=1.6, rot=-110, ft_a=40, ft_b=48, ca_a=1.0, ca_b=0.5))
N_LAND = 16
g_fall = 2 * (1.6 - b_ground('down', -86)) / N_LAND ** 2
X0, X_LAND, X_REST = 8.50, 8.18, 6.88
for n in range(2, N_LAND + 1, 2):                                # ballistic fall, drifting left, spin reversing so he lands flat on his back
    u = n / N_LAND
    pose = 'tumble' if n < 8 else ('hit' if n < 12 else 'down')
    alt = 1.6 - 0.5 * g_fall * n * n
    bt3.append(Bk(n, pose, g=0, xm=lerp(X0, X_LAND, u), alt=max(alt, b_ground('down', -86)), rot=lerp(-110, -86, sstep(u)), mouth=1.0))

N_BOUNCE, N_STOP = 26, 70
for n in range(N_LAND + 2, N_STOP + 1, 2):                        # slam, small bounce (legs whip over), then a slide on his back that bleeds off speed
    ub = (n - N_LAND) / (N_BOUNCE - N_LAND)
    hop = 0.36 * math.sin(math.pi * ub) if ub < 1 else 0.0
    rot = -86 - 34 * math.sin(math.pi * ub) if ub < 1 else lerp(-90, -84, sstep((n - N_BOUNCE) / 30))
    us = (n - N_LAND) / (N_STOP - N_LAND)
    x = lerp(X_LAND, X_REST, 1 - (1 - us) ** 2.2)
    pose = 'down'
    bt3.append(Bk(n, pose, g=0, xm=x, alt=b_ground(pose, rot) + hop, rot=rot, mouth=1.0 if n < 44 else 0.0, wfold=lerp(138, -172 - rot, sstep((n - N_LAND) / 8))))
bt3.append(Bk(N_STOP + 10, 'down', 'io', g=0, xm=X_REST, alt=b_ground('down', -84), rot=-84, ca_a=0.3, mouth=0.0, wfold=-172 + 84))



# =================================================================================================================
# PHASE B-C (n 80-~290)  Beru lies still, then sits up and tries to fly; the torn wing fails and drops him to a crouch.
# Meruem holds the release pose until the blast is spent, then lowers the firing arm and stands.
# =================================================================================================================
for n in range(90, 200, 10):                                      # sit-up on his one good arm
    u = sstep((n - 100) / 90)
    rot = lerp(-84, -14, u)
    bt3.append(Bk(n, 'down', g=0, xm=X_REST + 0.05 * u, alt=b_ground('down', rot, margin=lerp(0.30, 0.12, u)), rot=rot, ca_a=0.3 + 0.5 * u, mouth=0.0, wfold=lerp(-88, 138 + 0, sstep((n - 100) / 90) ** 2)))
bt3.append(Bk(206, 'crouch', 'out', xm=X_REST + 0.05, rot=0, alt=1.0, ta=-40))
bt3.append(Bk(226, 'ready', 'io', xm=X_REST + 0.1, ta=-58, wopen=0.2, eyes=1.4))
bt3.append(Bk(234, 'flare', 'out', xm=X_REST + 0.1, wopen=1.0, eyes=1.7))
bt3.append(Bk(242, 'deep', 'in', xm=X_REST + 0.1, wopen=1.0, eyes=1.7))
bt3.append(Bk(248, 'hover', 'out', xm=X_REST + 0.1, alt=1.0, fly=0.6, wopen=1.0))
bt3.append(Bk(260, 'hover', 'out', xm=X_REST + 0.2, alt=1.55, fly=0.7, wopen=1.0))
bt3.append(Bk(266, 'hover', 'io', xm=X_REST + 0.2, alt=1.6, fly=0.7, wopen=1.0))
bt3.append(Bk(270, 'hover', 'in', xm=X_REST + 0.2, alt=1.4, fly=0.1, wopen=0.5))             # the torn wing gives out
bt3.append(Bk(279, 'crouch', 'in', xm=X_REST + 0.2, alt=1.0, wopen=0.25, ta=-30))
bt3.append(Bk(286, 'crouch', 'out', xm=X_REST + 0.2, wopen=0.15, ta=-52, ca_a=0.3))
bt3.append(Bk(300, 'crouch', 'io', xm=X_REST + 0.2, wopen=0.1, ta=-58))
bt3.append(Bk(312, 'crouch', 'io', xm=X_REST + 0.2, wopen=0.1, ta=-62, mouth=0.0))
landings3 = [(G(16), 'B', 1.0), (G(279), 'B', 0.4)]

mt3 += [Mk(1, 'thrust', xm=10.4, face=-1.0, tb=190, tc=-5),   # pins the tail-base channel (keyed only for strikes) so Scene 2 frames stay identical
        Mk(78, 'thrust', xm=10.4, face=-1.0),
        Mk(96, 'guard', xm=10.4, face=-1.0), Mk(140, 'guard', xm=10.4, face=-1.0), Mk(170, 'stand', xm=10.4, face=-1.0, ha=-84),
        Mk(384, 'stand', xm=10.4, face=-1.0, ha=-84)]


# =================================================================================================================
# PHASE D (n 312-384)  dialogue (approved lines only), no hit-stops before here so output frame == sim frame
# =================================================================================================================
dialogue3 = [(312, 'MERUEM', ['Your king is not here.'], 348), (348, 'BERU', ['He does not need to be.'], 384)]

# =================================================================================================================
# PHASE E (n 384-504)  Meruem walks in; Beru rises, attacks once with his one good arm; Meruem parries (452) and answers with a punch (462)
# =================================================================================================================
bt3 += [Bk(330, 'crouch', xm=X_REST + 0.2, ta=-62), Bk(384, 'crouch', 'io', xm=X_REST + 0.2, ta=-62),
        Bk(404, 'ready', 'out', xm=7.0, ta=-58, wopen=0.15, eyes=1.5), Bk(430, 'ready', 'io', xm=7.0, ta=-50, eyes=1.7),
        Bk(440, 'deep', 'in', xm=7.0, wopen=0.4, eyes=1.7), Bk(446, 'wind', 'in', xm=7.0, alt=0.9, g=0, wopen=0.5, fly=0.3),
        Bk(449, 'diveB', 'in', xm=7.4, alt=1.15, g=0, rot=40, fly=0.5), Bk(452, 'diveB', 'out', xm=7.7, alt=1.25, g=0, rot=45, fly=0.5),
        Bk(456, 'diveB', 'out', xm=7.7, alt=1.15, g=0, rot=35, fly=0.4),
        Bk(462, 'hit', 'in', xm=7.5, alt=1.3, g=0, rot=-28),
        Bk(468, 'tumble', 'out', xm=6.9, alt=1.0, g=0, rot=-50),
        Bk(474, 'skid', 'out', xm=6.5, g=1, ta=-96, wopen=0.3), Bk(486, 'skid', 'io', xm=6.1, g=1, ta=-96, wopen=0.1),
        Bk(498, 'ready', 'out', xm=6.1, wopen=0.1, ta=-58, eyes=1.5)]
mt3 += [Mk(392, 'walk', 'out', xm=10.4, face=-1.0), Mk(440, 'walk', 'lin', xm=9.0, face=-1.0),
        Mk(448, 'guard', 'out', xm=8.85, face=-1.0), Mk(451, 'parryB', 'io', xm=8.85, face=-1.0), Mk(456, 'parryB', 'io', xm=8.8, face=-1.0),
        Mk(459, 'guard', 'in', xm=8.8, face=-1.0), Mk(462, 'punch', 'out', xm=8.8, face=-1.0), Mk(468, 'punch', 'io', xm=8.8, face=-1.0),
        Mk(478, 'guard', 'io', xm=8.6, face=-1.0)]
contacts3 += [C3(452, 'B', 'hd_b', 'wr_b', off=(-3, 0), stop=2, spark=12, shake=3, dirx=1, lead=6, tail=5, sfx='clack', power=0.8),
              C3(462, 'M', 'hd_b', 'chest', off=(4, 0), stop=3, spark=17, shake=7, dirx=-1, lead=4, tail=8, sfx='punch', power=1.3, blood=8)]

# =================================================================================================================
# PHASE F (n 496-600)  Meruem turns his back (tail side) as Beru charges: the tail whip catches Beru (516) and knocks him back standing.
# Beru recovers and rakes Meruem's torso (556); Meruem gives half a step, poisoned arm fails to rise.
# =================================================================================================================
bt3 += [Bk(506, 'wind', 'in', xm=6.1, alt=0.9, g=0, wopen=0.3, fly=0.3), Bk(511, 'dive', 'in', xm=6.4, alt=1.2, g=0, rot=38, fly=0.5),
        Bk(516, 'dive', 'out', xm=6.7, alt=1.25, g=0, rot=40, fly=0.5),
        Bk(518, 'hit', 'out', xm=6.5, alt=1.25, g=0, rot=-26),
        Bk(526, 'skid', 'out', xm=5.5, g=1, ta=-96, wopen=0.3), Bk(538, 'skid', 'io', xm=5.2, g=1, ta=-100, wopen=0.1),
        Bk(546, 'ready', 'out', xm=5.2, ta=-58, eyes=1.7), Bk(550, 'wind', 'in', xm=5.2, alt=0.9, g=0, wopen=0.3, fly=0.3),
        Bk(554, 'diveB', 'in', xm=5.9, alt=1.2, g=0, rot=42, fly=0.5), Bk(557, 'diveB', 'out', xm=6.5, alt=1.25, g=0, rot=46, fly=0.5),
        Bk(562, 'skid', 'out', xm=6.0, g=1, ta=-96, wopen=0.2), Bk(580, 'ready', 'out', xm=5.7, ta=-58, wopen=0.1, eyes=1.7),
        Bk(600, 'ready', 'io', xm=5.6, ta=-52, eyes=1.7)]
mt3 += [Mk(488, 'guard', 'io', xm=8.0, face=-1.0), Mk(496, 'guard', 'io', xm=8.0, face=1.0),
        Mk(505, 'guard', 'io', xm=8.0, face=1.0, tb=146, tc=-5), Mk(508, 'guard', 'io', xm=8.0, face=1.0, tb=150, tc=-5),
        Mk(510, 'guard', 'io', xm=8.0, face=1.0, tb=222, tc=-8), Mk(513, 'guard', 'in', xm=8.0, face=1.0, tb=300, tc=-9),
        Mk(516, 'guard', 'out', xm=8.0, face=1.0, tb=372, tc=-1), Mk(522, 'guard', 'io', xm=8.0, face=1.0, tb=330, tc=-4),
        Mk(532, 'guard', 'io', xm=8.0, face=1.0, tb=176, tc=-6), Mk(540, 'guard', 'io', xm=8.0, face=1.0),
        Mk(542, 'guard', 'io', xm=7.9, face=-1.0), Mk(552, 'walk', 'io', xm=7.2, face=-1.0), Mk(556, 'guard', 'io', xm=7.1, face=-1.0),
        Mk(559, 'leanback', 'out', xm=7.25, face=-1.0), Mk(570, 'leanback', 'io', xm=7.2, face=-1.0),
        Mk(584, 'guard', 'io', xm=7.1, face=-1.0)]
strikes3 = [G(516)]
contacts3 += [C3(516, 'M', 'tail', 'chest', off=(0, 0), stop=4, spark=18, shake=8, dirx=-1, lead=8, tail=10, sfx='tail', power=1.4, blood=12),
              C3(557, 'B', 'hd_b', 'chest', off=(0, 0), stop=2, spark=14, shake=4, dirx=1, lead=8, tail=6, sfx='claw_rake', power=1.0, blood=10)]

# =================================================================================================================
# PHASE G (n 600-703)  Meruem presses forward, Beru backs away along the wall; Meruem's punch (636) drives him into the damaged wall (644)
# =================================================================================================================
bt3 += [Bk(612, 'skid', 'io', xm=5.35, g=1, ta=-96, wopen=0.1), Bk(626, 'ready', 'out', xm=5.4, ta=-58, eyes=1.7),
        Bk(634, 'ready', 'io', xm=5.5, ta=-52),
        Bk(639, 'hit', 'out', xm=5.4, alt=1.15, g=0, rot=-18), Bk(645, 'hit', 'out', xm=4.82, alt=1.1, g=0, rot=-14),
        Bk(649, 'slam', 'out', xm=4.75, g=1), Bk(660, 'ready', 'out', xm=4.78, ta=-58, wopen=0.1, eyes=1.7),
        Bk(680, 'ready', 'io', xm=4.82, ta=-52, eyes=1.7), Bk(703, 'ready', 'io', xm=4.84, ta=-56, eyes=1.7)]
mt3 += [Mk(596, 'guard', 'io', xm=7.1, face=-1.0), Mk(610, 'walk', 'io', xm=6.8, face=-1.0), Mk(626, 'walk', 'lin', xm=6.45, face=-1.0),
        Mk(631, 'guard', 'out', xm=6.4, face=-1.0), Mk(634, 'guard', 'in', xm=6.4, face=-1.0), Mk(636, 'punch', 'out', xm=6.45, face=-1.0),
        Mk(644, 'punch', 'io', xm=6.45, face=-1.0), Mk(660, 'guard', 'io', xm=6.4, face=-1.0), Mk(703, 'stand', 'io', xm=6.4, face=-1.0, ha=-84)]
contacts3 += [C3(636, 'M', 'hd_b', 'chest', off=(4, 0), stop=5, spark=24, shake=12, dirx=-1, lead=5, tail=8, sfx='punch', power=1.8, blood=14)]

# ---- cameras: continue Scene 2's follow shot (no cut at frame 0), then cut like Scenes 1-2
cams3 += [(G(96), 3, 'follow', (('B', 'M'), 0.75)), (G(204), 4, 'follow', (('B',), 0.5)), (G(298), 3, 'follow', (('B', 'M'), 0.75)),
          (G(312), 4, 'follow', (('M',), 0.5)), (G(348), 4, 'follow', (('B',), 0.5)), (G(384), 3, 'follow', (('B', 'M'), 0.75)),
          (G(438), 4, 'follow', (('B', 'M'), 0.55)), (G(472), 3, 'follow', (('B', 'M'), 0.75)), (G(500), 3, 'follow', (('B', 'M'), 0.7)),
          (G(542), 4, 'follow', (('B', 'M'), 0.55)), (G(566), 3, 'follow', (('B', 'M'), 0.75)),
          (G(626), 3, 'follow', (('B', 'M'), 0.7), 40), (G(636), 3, 'follow', (('B', 'M'), 0.6), 40), (G(668), 3, 'follow', (('B', 'M'), 0.8))]


# ---- events: wall impact, wounds, flashes, aura, cues
def wall3(c):                                          # Beru's back meets the already-damaged street-side wall
    x, y = c.pt('B', 'hip')
    c.world.hole(x - 10, y - m(0.15), m(1.15))
    c.world.crack(x, GY + 2, m(1.8))
    c.world.crater(x, 0.8, 0.5)
    c.fx.plume(x, y + m(0.4), 6, 34)
    c.fx.debris(x, y, 28, 7.0, dirx=1.0)
    c.fx.spark(x, y, 26)
    pfx(c, 'blunt-hit__dust', x, y, flip=True)
    pfx(c, 'ground-slam__dust', x, GY + 2, flip=False, gain=0.9)
    c.cue('wall', who='B', power=1.8)


def setup_scene3(sc):
    sc.auras = [(a[0], a[1], G(96) if (a[0] == 'M' and a[1] == 566) else a[2], *a[3:]) for a in sc.auras]
    sc.on(G(644), wall3)
    sc.wounds['B'] += [dict(t0=G(518), part='torso', u=.4, s=2, kind='crack', ang=35, len=11), dict(t0=G(645), part='torso', u=.3, s=-2, kind='cut', ang=50, len=12, drip=10)]
    sc.wounds['M'] += [dict(t0=G(557), part='torso', u=.5, s=1, kind='slash', ang=48, len=14, drip=12)]
    sc.flashes.update({G(452): 'white', G(462): 'white', G(516): 'white', G(557): 'white', G(636): 'invert'})
    cue_at(G(16), 'landing', who='B', power=1.0)
    cue_at(G(279), 'landing', who='B', power=0.4)
    cue_at(G(446), 'wing_flap', who='B')
    cue_at(G(506), 'wing_flap', who='B')
    for f_, d_ in ((G(449), 1), (G(511), 1), (G(554), 1), (G(631), -1)):
        lines_at(f_, d_)
setup3 = [setup_scene3]
