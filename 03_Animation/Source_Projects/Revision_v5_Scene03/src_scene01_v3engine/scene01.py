"""
scene01.py - BERU vs MERUEM, Scene 1 rebuilt on the v2.1 animation system (1920x1080, 24 fps, 720 frames).
The original source is missing: story, shot order, timings and dialogue follow the original MP4 + Storyboard_and_Cues.md.
Authoring is in OUTPUT frames (S() converts to sim frames, hit-stop frames are inserted after contacts).

  python3 scene01.py stills OUT 10,50,...   -> PNGs of chosen output frames
  python3 scene01.py render OUT             -> scene01_text.mp4, scene01_clean.mp4, cue json, stats json, world handoff
"""
import sys, os, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from stage3 import *
from posebook import *
from dialog3 import Dialogue
from envfix import crater_x
from ledger import s1_beru_wounds

TOTAL = 720
HS = [(366, 5), (410, 4), (438, 2), (446, 2), (454, 2), (462, 2), (470, 5), (482, 3), (537, 4), (628, 8)]
CLK = Clock(HS)
S = CLK.S
N = TOTAL - CLK.total


def bk(o, name, ease='io', **ov):
    d = dict(BP[name]); d.update(ov)
    return (S(o), d, 'ain' if ease == 'in' else ease)


def mk(o, name, ease='io', **ov):
    d = dict(MP[name]); d.update(ov)
    return (S(o), d, 'ain' if ease == 'in' else ease)


def pk(o, ease='io', **ov):
    return (S(o), dict(ov), ease)


# ============================================================================ Beru
BX = 9.0
beru_keys = [
    # drop, brake, touchdown (wings beat, then swing forward to brake), absorb, rise
    bk(26, 'fall', 'ain', alt=6.0, fly=0.6),
    bk(40, 'brake', 'out', alt=3.0, fly=0.0, brake=0.7, rot=-6),
    bk(50, 'reach', 'out', alt=1.5, brake=1.0, rot=0),
    bk(55, 'reach', 'lin', g=0, alt=1.0, brake=0.3),
    bk(56, 'reach', 'lin', g=1, alt=0.98),
    bk(60, 'deep', 'out', wopen=1.0, brake=0.0, fly=0.0),
    bk(68, 'deep', 'io'),
    bk(80, 'crouch', 'io'), bk(90, 'ready', 'io', wopen=0.0),
    bk(130, 'guard', 'io', ca_a=0.6), bk(150, 'guard', 'io'),
    # stand-off: weight shifts when he answers; trembles at the insult
    bk(216, 'guard', 'io', xm=BX), bk(226, 'guard', 'io', xm=BX + 0.14, ta=-80, ca_a=0.9),
    bk(262, 'guard', 'io', ca_a=1.0, ta=-82, ua_a=50, ua_b=70),
    # rage: compress, burst up with wings thrown open, hold in the aura, settle into the wind-up
    bk(296, 'deep', 'in', xm=BX, wopen=0.5, ca_a=1.0), bk(308, 'deep', 'io', wopen=0.7, eyes=1.6),
    bk(318, 'flare', 'out', wopen=1.0, brake=0.6, eyes=1.6), bk(340, 'flare', 'io', ta=-100, brake=0.3),
    bk(346, 'wind', 'io', xm=BX - 0.25, wopen=1.0, fly=0.0, brake=0.0, eyes=1.2),
    # claw dash -> contact 366 -> rebound
    bk(356, 'dash', 'in', xm=BX - 0.1, g=0, alt=0.98, rot=0, fly=0.9),
    bk(362, 'dash', 'ain', xm=BX + 1.9), bk(366, 'lunge', 'out', xm=11.85, alt=1.0),
    bk(369, 'rebound', 'out', xm=11.55, fly=0.0),
    bk(372, 'guard', 'io', g=1, xm=11.5, wopen=0.4), bk(384, 'guard', 'io', wopen=0.0),
    # jab (whiff), claw swipe (whiff)
    bk(376, 'guard', 'io', xm=11.55), bk(379, 'jab', 'ain', xm=12.1), bk(382, 'jab', 'out', xm=12.2), bk(385, 'guard', 'io', xm=11.95),
    bk(386, 'swipe', 'ain', xm=12.2), bk(389, 'swipe', 'out', xm=12.25),
    # the tail sweeps in low: he jumps it, then drives a flying kick into the guard (contact 410)
    bk(391, 'crouch', 'in', xm=12.0, wopen=0.0), bk(393, 'dash', 'out', g=0, alt=1.1, xm=11.9, wopen=1.0, fly=0.3),
    bk(399, 'dash', 'io', alt=2.3, xm=11.9),
    bk(405, 'kick', 'in', rot=-18, alt=1.95, xm=12.3), bk(410, 'kick', 'ain', rot=-22, alt=1.55, xm=12.95),
    # bounces off: back-flip, lands crouched
    bk(413, 'rebound', 'out', g=0, rot=-60, xm=12.1, alt=2.1), bk(420, 'dash', 'io', rot=-205, xm=11.4, alt=2.9),
    bk(423, 'dash', 'io', rot=-290, xm=11.1, alt=2.3), bk(426, 'crouch', 'io', g=0, rot=-360, xm=10.9, alt=0.5), bk(427, 'crouch', 'lin', rot=0, g=1), bk(432, 'guard', 'io', xm=10.9, wopen=0.0),
    # flurry: three jabs, each parried; the fourth is caught
    bk(434, 'dash', 'in', g=0, alt=1.0, xm=11.2, wopen=1.0, fly=0.5), bk(437, 'guard', 'out', g=1, xm=12.55, fly=0.0),
    bk(438, 'jab', 'ain', xm=12.6), bk(442, 'guard', 'out', xm=12.5),
    bk(446, 'jabB', 'ain', xm=12.65, ua_b=12, fa_b=6), bk(450, 'guard', 'out', xm=12.5),
    bk(454, 'jab', 'ain', xm=12.7), bk(458, 'guard', 'out', xm=12.45, ta=-72),
    bk(462, 'jab', 'ain', xm=12.95, ua_a=-10, fa_a=-12),
    bk(470, 'jab', 'lin', xm=12.95),
    # knee in the gut: folds, then the backhand throws him ~4 m
    bk(474, 'fold', 'out', xm=12.55, wopen=0.0),
    bk(480, 'fold', 'io'), bk(482, 'struck', 'ain', xm=12.4),
    bk(493, 'struck', 'out', xm=9.6), bk(499, 'fold', 'out', xm=8.3), bk(505, 'low', 'io', xm=8.2),   # throw starts after the 3-frame hit-stop (486) and spreads over ~7 sim frames
    # recovery, rage flare, wing-dash (tail-whipped mid-air at 537), tumbles back
    bk(512, 'crouch', 'io', xm=8.2, wopen=0.6, eyes=1.6), bk(518, 'flare', 'out', wopen=1.0, brake=0.4),
    bk(524, 'dash', 'in', g=0, alt=1.15, xm=8.3, rot=0, fly=1.0, brake=0.0),
    bk(531, 'dash', 'ain', xm=11.0, alt=1.3), bk(537, 'lunge', 'out', xm=12.1, alt=1.4),
    bk(541, 'struck', 'out', g=0, rot=-90, xm=11.2, alt=2.1), bk(548, 'dash', 'io', rot=-250, xm=9.8, alt=2.9),
    bk(555, 'crouch', 'io', g=0, rot=-360, xm=8.8, alt=0.5), bk(556, 'crouch', 'lin', rot=0, g=1), bk(566, 'guard', 'io', xm=8.7, wopen=0.2),
    # rushes in as the orb charges, then crosses his arms against the beam and is driven along the street
    bk(578, 'crouch', 'in', xm=8.7, wopen=1.0, eyes=1.4),
    bk(584, 'dash', 'out', g=0, alt=1.0, xm=8.9, fly=0.9), bk(599, 'dash', 'lin', xm=11.7),
    bk(601, 'cross', 'in', g=1, xm=11.9, wopen=1.0, fly=0.0),
    bk(606, 'cross', 'out', g=0, alt=1.15, xm=10.3, rot=-8), bk(628, 'cross', 'lin', xm=4.6, alt=1.3, rot=-8),
    # wall: arches over the impact, hangs, slides down into the rubble
    bk(629, 'slam', 'out', xm=4.3, alt=1.45, wopen=1.0), bk(640, 'slam', 'io', xm=4.25, alt=1.5, ta=-108),
    bk(654, 'slump', 'io', xm=4.4, wopen=0.0, alt=1.3, rot=0),
    bk(676, 'slump', 'in', g=0, xm=4.45, alt=0.75), bk(677, 'slump', 'lin', g=1, alt=0.0),
    bk(698, 'slump', 'io', ha=-70, eyes=1.7), bk(712, 'slump', 'io', ha=-82, eyes=1.7),
]
beru = track('B', dict(BP['fall'], xm=BX, alt=9.2, g=0, wopen=1.0, fly=0.35, face=1.0, eyes=1.0), beru_keys)

# ============================================================================ Meruem
MXS = 13.6
mer_keys = [
    mk(62, 'walk', 'io', xm=19.4), mk(68, 'walk', 'in', xm=19.2), mk(140, 'walk', 'lin', xm=13.9), mk(150, 'walk', 'out', xm=MXS),
    mk(156, 'stand', 'io', ha=-88),                                                  # head turns to Beru as he speaks
    mk(262, 'pity', 'io', smirk=0.0), mk(272, 'pity', 'io', smirk=1.0), mk(300, 'stand', 'io'),
    mk(314, 'guard', 'io', smirk=1.0), mk(358, 'guard', 'io'),
    # blocks the claw dash (contact 366), gives ground
    mk(362, 'block', 'in', xm=MXS), mk(369, 'give', 'out', xm=13.95), mk(375, 'guard', 'io', xm=13.95, smirk=0.0),
    # leans away from the jab, ducks the swipe, sweeps the tail low, takes the kick on crossed forearms
    mk(378, 'leanback', 'out', xm=14.05), mk(384, 'guard', 'io', xm=14.0),
    mk(386, 'duck', 'in', xm=14.0), mk(389, 'coil', 'io', xm=14.0, tb=216), mk(395, 'whip', 'ain', xm=13.8),
    mk(401, 'guard', 'io', xm=13.9, tb=176), mk(406, 'block', 'in', xm=13.95),
    mk(410, 'block', 'lin', xm=14.05), mk(413, 'brace', 'out', xm=14.35), mk(422, 'skid', 'out', xm=14.8), mk(428, 'guard', 'io', xm=14.8),
    mk(436, 'guard', 'io', xm=14.3),
    # three palm parries, then the catch and the knee
    mk(436, 'parryA', 'in', xm=14.25), mk(440, 'guard', 'io', xm=14.25),
    mk(444, 'parryB', 'in', xm=14.25), mk(448, 'guard', 'io', xm=14.25),
    mk(452, 'parryA', 'in', xm=14.25), mk(456, 'guard', 'io', xm=14.25),
    mk(460, 'catch', 'in', xm=14.2), mk(464, 'catch', 'lin', xm=14.1),
    mk(467, 'knee', 'io', xm=13.9), mk(470, 'knee', 'lin', xm=13.8),
    mk(474, 'load', 'out', xm=13.9), mk(482, 'backhand', 'ain', xm=13.55), mk(490, 'backhand', 'out', xm=13.55, ta=-66),
    mk(500, 'guard', 'io', xm=13.6),
    # tail-whips Beru out of the air
    mk(522, 'coil', 'io', xm=13.7, tb=216), mk(537, 'whip', 'ain', xm=13.3), mk(545, 'whip', 'io', xm=13.35), mk(556, 'stand', 'io', xm=13.5),
    # charges the orb (aura rises), blasts
    mk(558, 'charge', 'io', xm=13.5, aura=0.0, smirk=0.0), mk(590, 'charge', 'lin', aura=1.0),
    mk(597, 'blast', 'in', xm=13.5), mk(612, 'blast', 'lin', xm=13.6), mk(636, 'blast', 'io', aura=0.0),
    mk(650, 'stand', 'io', xm=13.5),
    # walks toward the wreck
    mk(658, 'walk', 'io', xm=13.5), mk(701, 'walk', 'lin', xm=10.35),
]
mer = track('M', dict(MP['walk'], xm=19.4, face=-1, aura=0.0, smirk=0.0), mer_keys)

# ============================================================================ contacts (hit = solved so the limb really arrives)
def C(o, att, limb, target, **kw):
    d = dict(att=att, dfn='M' if att == 'B' else 'B', f=S(o), limb=limb, target=target)
    d.update(kw)
    return d


contacts = [
    C(366, 'B', 'hd_a', 'wr_a', off=(-5, 0), stop=5, spark=16, shake=5, dirx=1, lead=8, tail=8, sfx='claw_block', power=1.0),
    C(380, 'B', 'hd_a', 'chest', off=(-66, 0), whiff=True, react=False, lead=4, tail=4),                 # jab: Meruem leans away
    C(388, 'B', 'hd_a', 'hc', off=(-6, -26), whiff=True, react=False, lead=4, tail=4),                   # swipe: Meruem ducks under it
    C(395, 'M', 'tail', 'an_a', off=(0, 60), whiff=True, react=False, lead=8, tail=8),                    # tail sweeps under the leaping Beru
    C(410, 'B', 'to_a', 'wr_a', off=(-4, 0), aparts={'legs'}, stop=4, spark=18, shake=7, dirx=1, lead=8, tail=10, sfx='kick_guard', power=1.3),
    C(438, 'B', 'hd_a', 'hd_a', off=(-6, 0), stop=2, spark=9, shake=2, dirx=1, lead=3, tail=3, sfx='parry', power=0.7),
    C(446, 'B', 'hd_b', 'hd_b', off=(3, 0), stop=2, spark=9, shake=2, dirx=1, lead=3, tail=3, sfx='parry', power=0.7),
    C(454, 'B', 'hd_a', 'hd_a', off=(-6, 0), stop=2, spark=9, shake=2, dirx=1, lead=3, tail=3, sfx='parry', power=0.8),
    C(462, 'B', 'hd_a', 'hd_a', off=(9, 0), stop=2, spark=10, shake=3, dirx=1, lead=6, tail=2, sfx='catch', power=0.9),
] + [C(o, 'B', 'hd_a', 'hd_a', off=(9, 0), whiff=True, react=False, lead=1, tail=1) for o in range(465, 470)] + [
    C(470, 'M', 'kn_a', 'hip', off=(0, -16), aparts={'legs'}, stop=5, spark=18, shake=7, dirx=-1, lead=5, tail=6, sfx='knee', power=1.3, blood=0),
    C(482, 'M', 'hd_a', 'hc', off=(0, 0), stop=3, spark=17, shake=8, dirx=-1, lead=6, tail=8, sfx='backhand', power=1.4),
    C(537, 'M', 'tail', 'chest', off=(-8, 0), stop=4, spark=16, shake=6, dirx=-1, lead=8, tail=10, sfx='tail', power=1.3),
]
strikes = [S(395), S(537)]

# ============================================================================ camera (sim frames)
cams = [
    (0, 2, 'pan', (9.2, 11.3, 0, S(150), 0.9), 26),
    (S(154), 3, 'fix', (11.3, 0.7)),
    (S(304), 4, 'fix', (BX, 0.5)),
    (S(346), 3, 'follow', (('B', 'M'), 0.7)),
    (S(404), 4, 'follow', (('B', 'M'), 0.55)),
    (S(420), 3, 'follow', (('B', 'M'), 0.7)),
    (S(458), 4, 'follow', (('B', 'M'), 0.55)),
    (S(488), 3, 'follow', (('B', 'M'), 0.7)),
    (S(557), 3, 'follow', (('B', 'M'), 0.7), 44),
    (S(628), 4, 'follow', (('B',), 0.5)),
    (S(658), 2, 'follow', (('B', 'M'), 0.9)),
    (S(698), 6, 'head', 'B'),
]

shot = Shot3('scene01', N, {'M': mer, 'B': beru}, cams, contacts=contacts, strikes=strikes, track='M',
             landings=[(S(56), 'B', 1.0), (S(427), 'B', 0.6), (S(556), 'B', 0.7)], props=((5.0,), ()))


# ============================================================================ world, dialogue, effects
BEAM_A, BEAM_B = S(597), S(628)
world = World(cars=(18.8,))

dlg = Dialogue()                       # ALL LINES ARE PROPOSED (project rule), timing = original storyboard beats
dlg.add(156, 'MERUEM', ['That scent... you belong to someone.', 'Tell me, insect: whom do you serve?'], until=223)
dlg.add(223, 'BERU', ['Jinwoo. My king.', 'I kneel to no one else.'], until=265)
dlg.add(265, 'MERUEM', ['A king who sends his soldier to die alone.', 'How pitiful.'], until=307)
dlg.add(307, 'BERU', ["DON'T YOU DARE MOCK HIM!"], shout=True, until=345)
assert not dlg.check(), dlg.check()

sc = Scene('scene01', shot, world, CLK, total=TOTAL, dialogue=dlg)
sc.wounds['B'] = s1_beru_wounds(S(601), S(629))
sc.wounds['M'] = []
sc.freezes = {S(628): 8}
sc.flashes = {S(366): 'white', S(482): 'white', S(537): 'white', S(628): 'invert'}
sc.auras = [('B', S(310), S(370), 1.0, AURA_RAGE), ('B', S(518), S(545), 0.9, AURA_DASH), ('B', S(584), S(640), 1.0, AURA_RAGE),
            ('M', S(566), S(640), 1.0, AURA_MERUEM)]
sc.ghosts = [('B', S(356), S(366), (170, 70, 200)), ('B', S(393), S(410), (170, 70, 200)), ('B', S(524), S(537), (170, 70, 200)),
             ('B', S(584), S(601), (170, 70, 200))]
sc.leaks = []


def lines_at(o, who='B', dirn=1, n=7):
    f = S(o)
    sc.on(f, lambda c: c.timed('lines', 8, x=c.pt(who, 'hc')[0], y=c.pt(who, 'hip')[1], dir=dirn, n=n, len=110, gap=7, col=(226, 214, 255)))


for o in (356, 393, 524, 584):
    lines_at(o)


def cue_at(o, name, **kw):
    sc.on(S(o), lambda c: c.cue(name, **kw))


cue_at(26, 'swoop', who='B')                 # wings beat on the way down
cue_at(60, 'wing_flap', who='B')
cue_at(150, 'step', who='M', power=0.4)
cue_at(307, 'roar', who='B', power=1.0)
cue_at(310, 'aura_on', who='B')
cue_at(513, 'aura_on', who='B')
cue_at(393, 'whoosh', who='M', part='tail')
cue_at(566, 'aura_on', who='M')
cue_at(698, 'eyes_flare', who='B')


# Meruem's orb: a growing, pulsing charge at the palm
def orb(c):
    u = (c.f - S(560)) / float(S(597) - S(560))
    p = c.pt('M', 'hd_a', (-14, 0))
    c.timed('orb', 1, x=p[0], y=p[1], r=m(0.55), u=min(1.0, u), t=c.f)
    if c.f == S(560):
        c.cue('charge', who='M')


for f in range(S(560), S(597) + 1):
    sc.on(f, orb)


# the blast: a beam from the palm that pins Beru's crossed arms and drives him along the street
def beam(c):
    pa = c.pt('M', 'hd_a', (-6, 0))
    pb = c.pt('B', 'wr_a', (6, 0))
    k = min(1.0, (c.f - BEAM_A) / 4.0)
    pe = pa + (pb - pa) * k
    c.timed('beam', 1, xa=pa[0], ya=pa[1], xb=pe[0], yb=pe[1], th=m(0.62), t=c.f)
    if c.f == BEAM_A:
        c.cue('blast', who='M', power=1.5)
    if c.f > S(601):
        fx = c.fx
        x = to_px(c.cur['B'][1])[0]
        fx.dust(x, GY, 2, 3.0)
        fx.spark(pb[0], pb[1], 5)
    if c.f == S(601):
        c.cue('hit', who='M', dfn='B', sfx='beam', x=pb[0], power=1.4)
        c.world.scorch(pb[0], pb[1], 5)


for f in range(BEAM_A, BEAM_B + 1):
    sc.on(f, beam)


# wall slam: facade punched through, craters, debris, plume; the facade keeps coming down for a while
def slam(c):
    x, y = c.pt('B', 'hip')
    c.world.hole(x - 8, y - m(0.2), m(0.9))
    c.world.crack(x, GY + 2, m(1.4))
    c.world.crater(crater_x(x), 0.9, 0.6)
    c.fx.plume(x, y + m(0.4), 5, 30)
    c.fx.debris(x, y, 22, 6.0, dirx=-1.0)
    c.fx.spark(x, y, 26)
    c.ring(x, GY + 2, m(2.4), 18, (230, 214, 196), r0=10)
    c.cue('wall', who='B', x=x, power=1.8)


sc.on(BEAM_B, slam)


def fall_debris(c):
    p = c.pt('B', 'hip')
    if (c.f - BEAM_B) % 3 == 0:
        c.fx.debris(p[0] - 10, p[1] - m(0.6), 3, 2.2, dirx=-0.3)
        c.fx.plume(p[0], p[1], 1, 18)


for f in range(BEAM_B + 1, S(676)):
    sc.on(f, fall_debris)


def drop_in_rubble(c):
    x = to_px(c.cur['B'][1])[0]
    c.fx.dust(x, GY, 12, 5)
    c.fx.pebbles(x, GY - 2, 10, 20, 3)
    c.world.rubble(x - 30, x + 30, 0.35, count=10)
    c.cue('land', who='B', x=x, power=0.5)


sc.on(S(676), drop_in_rubble)


# ============================================================================ run
def handoff(out_dir, stats):
    world.save(os.path.join(out_dir, 'scene01_world_end.npz'))
    json.dump(dict(beru_wounds=sc.wounds['B'], note='Scene 2 starts from these wounds with t0=0; the world layer is scene01_world_end.npz'),
              open(os.path.join(out_dir, 'scene01_handoff.json'), 'w'), indent=1)


if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if mode == 'stills':
        fr = [int(v) for v in sys.argv[3].split(',')]
        render_scene(sc, stills=set(fr), still_dir=out)
    else:
        st = render_scene(sc, outs={'text': os.path.join(out, 'scene01_text.mp4'), 'clean': os.path.join(out, 'scene01_clean.mp4')})
        handoff(out, st)
        json.dump(dict(cues=sc.cues, dialogue=dlg.timing(), contacts=st['contacts'], cuts=st['cuts'], flash=st['flash'], frames=st['frames'], visible=st['visible'], cam=st['cam']),
                  open(os.path.join(out, 'scene01_stats.json'), 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
