"""
scene02.py (v4: PixelFX effects pass) - BERU vs MERUEM, Scene 2 on the v3 system (1920x1080, 24 fps, 720 output frames).
Choreography timing is the v2 Scene 2 timing (authored in SIM frames; v2 hit-stops are reproduced, N = 666 + 54 freeze frames = 720)
and the beat sheet / injury ledger in 02_Fight_Scenes/Scene_02_30s_Continuation/Storyboard_and_Continuity_Ledger.md.
Starts from Scene 1's saved street (scene01_world_end.npz) and Beru's Scene 1 wounds. ALL DIALOGUE IS PROPOSED (v2 lines kept, none rewritten).

  python3 scene02.py stills OUT 10,50,...     python3 scene02.py render OUT [world_npz]
"""
import sys, os, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from stage3 import *
from posebook import *
from dialog3 import Dialogue
from ledger import S1_END_BERU, S1_END_MERUEM
from envfix import crater_x, LEGACY

TOTAL = 720
HS = {164: 2, 198: 3, 254: 4, 258: 4, 272: 6, 356: 2, 362: 3, 380: 3, 416: 2, 428: 6, 458: 8, 538: 3, 542: 3, 640: 5}
N = TOTAL - sum(HS.values())
assert N == 666


def OUT(f):                        # first output frame of sim frame f
    return f + sum(n for g, n in HS.items() if g < f)


# ============================================================================ poses (every pose states g/rot/alt/wings so keys never leave stale values)
GB = dict(g=1, rot=0, alt=1.0, wopen=0.0, fly=0.0, brake=0.0, mouth=0.0, eyes=1.0)
BP2 = dict(
    slump=BP['slump'], low=BP['low'], crouch=BP['crouch'], ready=BP['ready'], deep=BP['deep'], flare=BP['flare'], wind=dict(BP['wind'], g=0, wopen=1.0, alt=3.0),
    hover=dict(ta=-86, ha=-84, ua_a=36, fa_a=-24, ua_b=52, fa_b=-14, th_a=84, sh_a=98, ft_a=50, th_b=96, sh_b=102, ft_b=55, ca_a=.5, ca_b=.5, g=0, wopen=1.0, fly=0.2, alt=3.0),
    dive=dict(BP['jab'], th_a=104, sh_a=140, ft_a=40, th_b=118, sh_b=154, ft_b=48, ta=-60, ha=-76, rot=50, g=0, wopen=1.0, fly=1.0, alt=2.0),
    diveB=dict(BP['jabB'], th_a=104, sh_a=140, ft_a=40, th_b=118, sh_b=154, ft_b=48, ta=-60, ha=-76, rot=50, g=0, wopen=1.0, fly=1.0, alt=2.0),
    hit=dict(BP['struck'], rot=-36, g=0, wopen=1.0, alt=1.6),
    tumble=dict(BP['struck'], g=0, wopen=1.0, fly=0.3, alt=2.0),
    down=dict(BP['slump'], rot=-82, g=0, alt=0.42, mouth=1.0),
    skid=dict(BP['rebound'], ta=-104, ha=-98, th_a=32, sh_a=92, th_b=68, sh_b=100, brake=0.8, wopen=0.7),
)
MP2 = dict(
    stand=MP['stand'], guard=MP['guard'], brace=MP['brace'], duck=MP['duck'], walk=MP['walk'], pity=MP['pity'], charge=MP['charge'],
    leap=dict(MP['guard'], th_a=62, sh_a=128, ft_a=20, th_b=76, sh_b=120, ft_b=30, g=0, alt=2.0),
    punch=dict(MP['parryB'], th_a=64, sh_a=100),
    catchB=dict(MP['catch'], ua_a=30, fa_a=-66, ca_a=.8, ua_b=-14, fa_b=-8, ca_b=.9),
    slamup=dict(MP['guard'], ta=-100, ha=-96, ua_a=38, fa_a=-60, ua_b=-102, fa_b=-92, ca_b=.9, th_a=74, sh_a=100, th_b=110, sh_b=84),
    slamdn=dict(MP['guard'], ta=-66, ha=-78, ua_a=44, fa_a=-50, ua_b=36, fa_b=46, ca_b=.9, th_a=58, sh_a=106, th_b=116, sh_b=80),
    rip0=dict(MP['guard'], ta=-72, ha=-80, ua_a=40, fa_a=-40, ua_b=20, fa_b=6, ca_b=.9, th_a=48, sh_a=74, th_b=112, sh_b=84),
    rip1=dict(MP['guard'], ta=-98, ha=-92, ua_a=40, fa_a=-40, ua_b=150, fa_b=120, ca_b=.9, th_a=40, sh_a=78, th_b=116, sh_b=84),
    rage=dict(MP['guard'], ta=-84, ha=-90, ua_a=70, fa_a=80, ca_a=.2, ua_b=-6, fa_b=-26, ca_b=.9, th_a=66, sh_a=100, th_b=110, sh_b=86),
    thrust=dict(MP['guard'], ta=-70, ha=-84, ua_a=70, fa_a=80, ca_a=.2, ua_b=-10, fa_b=-4, ca_b=1.0, th_a=56, sh_a=100, th_b=118, sh_b=84),
)
PA = dict(ua_a=64, fa_a=50, ca_a=.05)            # Meruem's poisoned arm A hangs heavy from f254


def _keys(table, tr_pose, gbase):
    out, prev_g, prev_f = [], None, None
    for f, name, ease, kw in table:
        d = dict(gbase); d.update(tr_pose[name]); d.update(kw)
        if prev_g is not None and d['g'] != prev_g and f - prev_f > 3:
            out.append((f - 1, {'g': prev_g}, 'lin'))              # g changes in one frame, not over the whole gap
        out.append((f, d, 'ain' if ease == 'in' else ease))
        prev_g, prev_f = d['g'], f
    return out


def B_(f, name, ease='io', **kw): return (f, name, ease, kw)
def M_(f, name, ease='io', **kw): return (f, name, ease, kw)


# ---------------------------------------------------------------- Beru (hip height alt in metres, xm along the street)
bt = [
    B_(0, 'slump', xm=4.45, alt=0.75, ha=-60), B_(14, 'low', 'io', xm=4.45), B_(28, 'crouch', 'io', xm=4.45, ca_a=.2),
    B_(36, 'crouch', 'out', xm=4.5, ta=-52), B_(50, 'ready', 'out', xm=4.7, eyes=1.6), B_(84, 'ready', 'io', xm=5.0, ca_a=.9, eyes=1.6),
    B_(100, 'ready', 'io', xm=5.0), B_(108, 'deep', 'in', xm=5.0, wopen=0.5), B_(114, 'deep', 'io', xm=5.0, ta=-42, wopen=0.8),
    # launch: straight up, then hover high on the left
    B_(118, 'hover', 'out', xm=5.05, alt=1.5, fly=0.6), B_(124, 'hover', 'out', xm=5.4, alt=2.6, fly=0.8), B_(139, 'hover', 'io', xm=6.0, alt=3.8, fly=0.4),
    B_(150, 'hover', 'io', xm=5.8, alt=4.2, fly=0.2), B_(156, 'wind', 'in', xm=5.5, alt=4.3, g=0, wopen=1.0, fly=0.0),
    # PASS 1: dive from the upper left, claws rake the guard arm (164), skid past
    B_(160, 'dive', 'in', xm=6.2, alt=3.6, rot=25), B_(164, 'dive', 'out', xm=8.1, alt=1.9, rot=52), B_(168, 'dive', 'out', xm=9.7, alt=1.35, rot=60),
    B_(172, 'dive', 'out', xm=11.2, alt=1.2, rot=35), B_(175, 'skid', 'out', xm=12.0, alt=1.1, g=1), B_(184, 'skid', 'out', xm=12.6, ta=-96, wopen=0.4),
    # PASS 2: low skim from behind, Meruem tail-whips him (198)
    B_(186, 'crouch', 'in', xm=12.6, face=-1.0), B_(190, 'dive', 'out', xm=12.4, alt=1.15, face=-1.0, rot=35), B_(198, 'dive', 'in', xm=11.2, alt=1.25, face=-1.0, rot=40),
    B_(202, 'hit', 'out', xm=12.0, alt=1.7, face=-1.0, rot=-40), B_(210, 'tumble', 'out', xm=12.9, alt=2.5, face=-1.0, rot=-240),
    B_(218, 'tumble', 'out', xm=13.3, alt=2.9, face=-1.0, rot=-330), B_(226, 'hover', 'io', xm=13.1, alt=4.0, face=-1.0, rot=0),
    # PASS 3: zig-zag feints, then the real attack: claw blocked (252), stab + poison (254), tail answers (258)
    B_(231, 'hover', 'in', xm=11.5, alt=4.3, face=-1.0), B_(235, 'hover', 'in', xm=9.5, alt=3.7, face=-1.0), B_(240, 'hover', 'io', xm=8.4, alt=3.9, face=1.0),
    B_(246, 'wind', 'in', xm=8.0, alt=3.9, face=1.0), B_(250, 'dive', 'in', xm=8.7, alt=2.4, face=1.0, rot=40), B_(253, 'diveB', 'out', xm=9.2, alt=1.9, face=1.0, rot=50),
    B_(257, 'diveB', 'io', xm=9.6, alt=1.7, face=1.0, rot=55), B_(259, 'hit', 'out', xm=9.9, alt=1.7, face=1.0, rot=-30),
    B_(264, 'tumble', 'out', xm=11.4, alt=1.8, face=1.0, rot=-60), B_(268, 'tumble', 'out', xm=12.2, alt=1.9, face=1.0, rot=-20), B_(272, 'hit', 'out', xm=12.45, alt=1.9, face=1.0, rot=-80),
    B_(280, 'down', 'io', xm=12.5, alt=0.42, rot=-82), B_(300, 'down', 'io', xm=12.5, alt=0.42, rot=-82, ca_a=.4),
    B_(310, 'crouch', 'out', xm=12.45, rot=0, alt=1.0), B_(320, 'ready', 'out', xm=12.3, ta=-60, wopen=0.4),
    B_(330, 'hover', 'out', xm=12.0, alt=1.8, face=-1.0), B_(344, 'hover', 'io', xm=12.1, alt=4.0, face=-1.0, fly=0.2),
    # AERIAL EXCHANGE: rake across Meruem's chest (356), his punch answers (362), tail answers the back attack (380)
    B_(350, 'wind', 'in', xm=12.3, alt=4.1, face=-1.0, wopen=1.0), B_(354, 'dive', 'in', xm=11.8, alt=3.9, face=-1.0, rot=35), B_(356, 'dive', 'out', xm=10.6, alt=3.8, face=-1.0, rot=40),
    B_(359, 'dive', 'out', xm=9.9, alt=3.5, face=-1.0, rot=30), B_(362, 'hit', 'out', xm=9.1, alt=3.4, face=-1.0, rot=-30),
    B_(366, 'tumble', 'out', xm=8.1, alt=3.2, face=-1.0, rot=-50), B_(371, 'hover', 'io', xm=8.0, alt=3.3, face=-1.0, rot=0),
    B_(374, 'hover', 'in', xm=9.2, alt=3.9, face=1.0), B_(377, 'wind', 'in', xm=11.0, alt=3.8, face=-1.0),
    B_(380, 'dive', 'in', xm=10.7, alt=3.6, face=-1.0, rot=35), B_(384, 'hit', 'out', xm=11.5, alt=3.2, face=-1.0, rot=-30),
    B_(390, 'tumble', 'out', xm=11.9, alt=3.0, face=-1.0, rot=-200), B_(398, 'tumble', 'io', xm=10.2, alt=2.8, face=-1.0, rot=-330),
    B_(404, 'hover', 'io', xm=7.7, alt=3.0, face=1.0, rot=0), B_(408, 'wind', 'in', xm=7.5, alt=2.9, face=1.0), B_(412, 'dive', 'in', xm=8.0, alt=2.2, face=1.0, rot=38),
    # catch (416): hand-lock, slam (428), pin, rip (458)
    B_(416, 'dive', 'out', xm=8.6, alt=1.9, face=1.0, rot=20), B_(421, 'dive', 'io', xm=8.7, alt=2.3, face=1.0, rot=0, ua_a=-84, fa_a=-80),
    B_(425, 'dive', 'in', xm=8.7, alt=1.6, face=1.0, rot=40), B_(428, 'down', 'out', xm=8.5, alt=0.55, face=1.0, rot=-82),
    B_(444, 'down', 'io', xm=8.5, alt=0.5, face=1.0, rot=-82, ca_a=.4), B_(456, 'down', 'io', xm=8.5, alt=0.5, face=1.0, rot=-82, ca_a=1.0),
    B_(457, 'down', 'lin', sevA=0), B_(458, 'down', 'out', xm=8.3, alt=0.5, face=1.0, sevA=1),
    B_(468, 'down', 'out', xm=7.2, alt=0.45, face=1.0, sevA=1), B_(476, 'crouch', 'out', xm=7.1, rot=0, alt=1.0, sevA=1), B_(490, 'ready', 'out', xm=7.3, ta=-58, sevA=1),
    B_(500, 'ready', 'io', xm=7.5, sevA=1, eyes=1.6), B_(506, 'flare', 'out', xm=7.5, sevA=1, wopen=1.0, eyes=1.7), B_(514, 'deep', 'in', xm=7.5, sevA=1, wopen=1.0),
    B_(518, 'hover', 'out', xm=7.6, alt=2.0, sevA=1, fly=0.6),
    # afterimage pressure dashes, then the real strike on Meruem's face (538); backhand sends him tumbling (542), wing torn (543)
    B_(524, 'hover', 'in', xm=9.4, alt=3.4, sevA=1, fly=1.0), B_(529, 'hover', 'in', xm=7.6, alt=2.4, sevA=1, fly=1.0), B_(533, 'wind', 'in', xm=7.2, alt=2.8, sevA=1),
    B_(536, 'diveB', 'in', xm=8.4, alt=1.8, sevA=1, rot=40), B_(538, 'diveB', 'out', xm=9.4, alt=1.35, sevA=1, rot=50, wtear=0.0),
    B_(541, 'hit', 'out', xm=9.0, alt=1.4, sevA=1, rot=-30, wtear=0.0), B_(543, 'hit', 'lin', xm=8.9, alt=1.9, sevA=1, rot=-35, wtear=1.0),
    B_(548, 'tumble', 'out', xm=7.2, alt=1.9, sevA=1, rot=-70, wtear=1.0), B_(556, 'skid', 'out', xm=5.9, alt=1.1, sevA=1, ta=-96, wtear=1.0),
    B_(566, 'ready', 'out', xm=5.6, sevA=1, wtear=1.0, wopen=0.2, rot=0),
    B_(576, 'hover', 'io', xm=5.7, alt=1.8, sevA=1, wtear=1.0, fly=0.1), B_(624, 'hover', 'io', xm=5.7, alt=1.9, sevA=1, wtear=1.0, fly=0.1),
    B_(630, 'wind', 'in', xm=5.6, alt=1.9, sevA=1, wtear=1.0, fly=0.0), B_(634, 'dive', 'in', xm=6.4, alt=1.7, sevA=1, wtear=1.0, rot=40),
    B_(640, 'dive', 'out', xm=9.2, alt=1.6, sevA=1, wtear=1.0, rot=45),
    B_(642, 'hit', 'out', xm=9.1, alt=1.6, sevA=1, wtear=1.0, rot=-30), B_(652, 'tumble', 'out', xm=8.9, alt=1.8, sevA=1, wtear=1.0, rot=-70),
    B_(666, 'tumble', 'io', xm=8.5, alt=1.6, sevA=1, wtear=1.0, rot=-110),
]
beru_keys = _keys(bt, BP2, GB)
beru_keys += [(458, {'regen': 0.0}, 'lin'), (470, {'regen': 0.0}, 'lin'), (590, {'regen': 0.5}, 'lin')]   # shadow regeneration: 0 -> 50% by ~590, never beyond
beru_keys.sort(key=lambda k: k[0])
BERU_BASE = dict(BP['slump'], xm=4.45, alt=0.75, g=1, rot=0, face=1.0, wopen=0.0, fly=0.0, brake=0.0, eyes=1.0, sevA=0, regen=0.0, wtear=0.0, wfold=138.0)
beru = track('B', BERU_BASE, beru_keys)

# ---------------------------------------------------------------- Meruem
GM = dict(g=1, rot=0, alt=0.95, face=-1.0)
mt = [
    M_(0, 'walk', xm=10.35), M_(52, 'walk', 'lin', xm=9.35), M_(58, 'stand', 'io', xm=9.2), M_(100, 'stand', 'io', xm=9.2, ua_a=70, fa_a=54),
    M_(140, 'guard', 'io', xm=9.2), M_(158, 'guard', 'io', xm=9.2),
    M_(162, 'brace', 'out', xm=9.3), M_(168, 'brace', 'io', xm=9.38), M_(176, 'guard', 'io', xm=9.5), M_(178, 'guard', 'io', xm=9.5, face=1.0),
    M_(187, 'guard', 'io', xm=9.5, face=1.0, tb=146, tc=-5), M_(190, 'guard', 'io', xm=9.5, face=1.0, tb=150, tc=-5), M_(192, 'guard', 'io', xm=9.5, face=1.0, tb=222, tc=-8),
    M_(195, 'guard', 'in', xm=9.5, face=1.0, tb=300, tc=-9), M_(198, 'guard', 'out', xm=9.5, face=1.0, tb=372, tc=-1),
    M_(204, 'guard', 'io', xm=9.5, face=1.0, tb=330, tc=-4), M_(214, 'guard', 'io', xm=9.5, face=1.0, tb=176, tc=-6),
    M_(236, 'guard', 'io', xm=9.5, face=1.0), M_(238, 'guard', 'io', xm=9.5, face=-1.0), M_(246, 'guard', 'io', xm=9.5, face=-1.0),
    M_(251, 'guard', 'in', xm=9.45, face=-1.0, ua_a=14, fa_a=-96), M_(256, 'guard', 'io', xm=9.35, face=-1.0, ua_a=14, fa_a=-96, tb=224, tc=-8),
    M_(258, 'guard', 'out', xm=9.35, face=-1.0, ua_a=14, fa_a=-96, tb=375, tc=-1),
    M_(268, 'guard', 'io', xm=9.35, face=-1.0, tb=300, tc=-3, **PA), M_(278, 'stand', 'io', xm=9.3, face=-1.0, ha=-78, tb=172, tc=-5, **PA),
    M_(300, 'stand', 'io', xm=9.3, face=-1.0, ha=-74, **PA), M_(316, 'stand', 'io', xm=9.25, face=-1.0, ha=-90, **PA),
    M_(322, 'duck', 'io', xm=9.2, face=1.0, **PA), M_(334, 'duck', 'in', xm=9.2, face=1.0, **PA),
    # leaps up to meet Beru in the air
    M_(337, 'leap', 'out', xm=9.4, face=1.0, alt=1.9, **PA), M_(345, 'leap', 'out', xm=9.8, face=1.0, alt=3.3, **PA), M_(352, 'leap', 'io', xm=10.0, face=1.0, alt=3.8, **PA),
    M_(357, 'leap', 'io', xm=10.0, face=1.0, alt=3.7, **PA), M_(360, 'punch', 'in', xm=9.95, face=-1.0, g=0, alt=3.65, **PA), M_(366, 'punch', 'io', xm=9.8, face=-1.0, g=0, alt=3.5, **PA),
    M_(372, 'leap', 'io', xm=9.7, face=-1.0, alt=3.4, tb=205, tc=-6, **PA), M_(377, 'leap', 'in', xm=9.7, face=-1.0, alt=3.4, tb=250, tc=-8, **PA),
    M_(380, 'leap', 'out', xm=9.7, face=-1.0, alt=3.3, tb=160, tc=-1, **PA), M_(386, 'leap', 'io', xm=9.75, face=-1.0, alt=3.0, tb=190, tc=-5, **PA),
    M_(394, 'leap', 'in', xm=9.8, face=-1.0, alt=1.1, **PA), M_(396, 'duck', 'out', xm=9.8, face=-1.0, **PA), M_(402, 'catchB', 'out', xm=9.7, face=-1.0, **PA), M_(414, 'catchB', 'io', xm=9.65, face=-1.0, **PA),
    M_(416, 'catchB', 'io', xm=9.65, face=-1.0, **PA), M_(420, 'slamup', 'out', xm=9.65, face=-1.0, **PA), M_(425, 'slamdn', 'in', xm=9.65, face=-1.0, **PA), M_(428, 'slamdn', 'io', xm=9.65, face=-1.0, **PA),
    M_(436, 'rip0', 'io', xm=9.65, face=-1.0, **PA), M_(452, 'rip0', 'io', xm=9.65, face=-1.0, **PA), M_(456, 'rip1', 'in', xm=9.65, face=-1.0, **PA), M_(458, 'rip1', 'out', xm=9.65, face=-1.0, **PA),
    M_(466, 'stand', 'io', xm=9.9, face=-1.0, ha=-84, **PA), M_(480, 'stand', 'io', xm=10.35, face=-1.0, ha=-84, **PA), M_(506, 'stand', 'io', xm=10.4, face=-1.0, ha=-86, **PA),
    M_(520, 'guard', 'io', xm=10.4, face=-1.0, **PA), M_(535, 'guard', 'io', xm=10.4, face=-1.0, **PA), M_(538, 'guard', 'out', xm=10.42, face=-1.0, **PA),
    M_(541, 'punch', 'in', xm=10.4, face=-1.0, **PA), M_(545, 'punch', 'io', xm=10.4, face=-1.0, **PA), M_(556, 'guard', 'io', xm=10.4, face=-1.0, **PA),
    M_(566, 'rage', 'out', xm=10.4, face=-1.0, **PA), M_(626, 'rage', 'io', xm=10.4, face=-1.0, **PA),
    M_(637, 'rage', 'in', xm=10.4, face=-1.0, **PA), M_(640, 'thrust', 'out', xm=10.4, face=-1.0, **PA), M_(666, 'thrust', 'io', xm=10.4, face=-1.0, **PA),
]
MER_BASE = dict(MP['walk'], xm=10.35, face=-1.0, aura=0.0, smirk=0.0, g=1, rot=0, alt=0.95)
mer = track('M', MER_BASE, _keys(mt, MP2, GM))


# ============================================================================ contacts (sim frames)
def C(f, att, limb, target, **kw):
    d = dict(att=att, dfn='M' if att == 'B' else 'B', f=f, limb=limb, target=target)
    d.update(kw)
    return d


contacts = [
    C(164, 'B', 'hd_a', 'el_a', off=(-2, 0), stop=2, spark=16, shake=5, dirx=1, lead=10, tail=8, sfx='claw_rake', power=1.1, blood=14),
    C(198, 'M', 'tail', 'chest', off=(0, 0), stop=3, spark=16, shake=7, dirx=1, lead=8, tail=10, sfx='tail', power=1.3, blood=10),
    C(252, 'B', 'hd_a', 'wr_a', off=(-2, 0), stop=0, spark=12, shake=2, dirx=1, lead=6, tail=4, sfx='clack', power=0.8),
    C(254, 'B', 'hd_b', 'wr_a', off=(1, -1), stop=4, spark=16, shake=5, dirx=1, lead=4, tail=4, sfx='stab', power=1.2, blood=16),
    C(258, 'M', 'tail', 'chest', off=(0, 0), stop=4, spark=18, shake=8, dirx=1, lead=8, tail=10, sfx='tail', power=1.4, blood=12),
    C(356, 'B', 'hd_a', 'chest', off=(0, 0), stop=2, spark=16, shake=5, dirx=-1, lead=10, tail=8, sfx='claw_rake', power=1.1, blood=14),
    C(362, 'M', 'hd_b', 'hc', off=(0, 0), stop=3, spark=17, shake=7, dirx=-1, lead=6, tail=8, sfx='punch', power=1.3, blood=8),
    C(380, 'M', 'tail', 'chest', off=(0, 0), stop=3, spark=16, shake=7, dirx=-1, lead=8, tail=10, sfx='tail', power=1.3, blood=10),
    C(416, 'B', 'hd_a', 'hd_b', off=(2, 0), stop=2, spark=12, shake=4, dirx=-1, lead=8, tail=2, sfx='catch', power=0.9),
] + [C(f, 'B', 'hd_a', 'hd_b', off=(2, 0), whiff=True, lock=True, react=False, lead=1, tail=1) for f in range(417, 458)] + [
    C(538, 'B', 'hd_b', 'hc', off=(-3, 1), stop=3, spark=14, shake=4, dirx=-1, lead=8, tail=6, sfx='claw_rake', power=1.0, blood=10),
    C(542, 'M', 'hd_b', 'chest', off=(4, 0), stop=3, spark=17, shake=7, dirx=-1, lead=4, tail=8, sfx='punch', power=1.3, blood=10),
    C(640, 'B', 'chest', 'hd_b', off=(-6, 0), stop=5, spark=26, shake=12, dirx=-1, lead=6, tail=6, sfx='boom', power=2.0),
]
strikes = [198, 258, 380]
for c_ in contacts:                     # whiff-lock / tail contacts need `stop` only when real
    if c_.get('whiff'):
        c_['stop'] = 0

cams = [
    (0, 3, 'follow', (('B', 'M'), 0.7)),
    (112, 2, 'follow', (('B', 'M'), 0.9), 34),
    (158, 3, 'follow', (('B', 'M'), 0.8), 34),
    (170, 2, 'follow', (('B', 'M'), 0.9)),
    (186, 3, 'follow', (('B', 'M'), 0.75)),
    (206, 2, 'follow', (('B', 'M'), 0.9)),
    (244, 3, 'follow', (('B', 'M'), 0.75)),
    (264, 2, 'follow', (('B', 'M'), 0.9), 34),
    (271, 4, 'follow', (('B',), 0.5)),
    (286, 3, 'follow', (('B', 'M'), 0.75)),
    (330, 2, 'follow', (('B', 'M'), 0.9)),
    (352, 3, 'follow', (('B', 'M'), 0.8), 34),
    (366, 2, 'follow', (('B', 'M'), 0.9)),
    (392, 3, 'follow', (('B', 'M'), 0.75)),
    (414, 4, 'follow', (('B', 'M'), 0.55)),
    (470, 3, 'follow', (('B', 'M'), 0.75)),
    (518, 2, 'follow', (('B', 'M'), 0.9), 34),
    (534, 3, 'follow', (('B', 'M'), 0.75)),
    (550, 2, 'follow', (('B', 'M'), 0.9)),
    (570, 3, 'follow', (('B', 'M'), 0.75)),
    (630, 3, 'follow', (('B', 'M'), 0.7), 40),
    (640, 2, 'follow', (('B', 'M'), 0.9), 40),
]

shot = Shot3('scene02', N, {'M': mer, 'B': beru}, cams, contacts=contacts, strikes=strikes, track='M',
             landings=[(117, 'B', 1.0), (176, 'B', 0.7), (396, 'M', 1.1), (310, 'B', 0.4)], props=((), ()))


# ============================================================================ world (Scene 1's street, handed over), wounds, dialogue
if LEGACY:   # approved V3 street (crater fault included): only for proving the join against the approved V4 Scene 2
    WORLD_NPZ = os.path.join(HERE, '..', '..', 'Revision_v3', 'out', 'scene01', 'scene01_world_end.npz')
else:        # v5 street, produced by this folder's scene01.py (crater fix applied)
    WORLD_NPZ = os.path.join(HERE, '..', 'out', 'scene01', 'scene01_world_end.npz')
world = World(cars=(18.8,))
SCENE1_WORLD_LOADED = False
if os.path.exists(os.environ.get('S1_WORLD', WORLD_NPZ)):
    world.load(os.environ.get('S1_WORLD', WORLD_NPZ))
    SCENE1_WORLD_LOADED = True

dlg = Dialogue()                           # PROPOSED lines (v2 Scene 2 wording kept verbatim; none rewritten)
dlg.add(OUT(30), 'MERUEM', ['Still standing. Show me more.'], until=OUT(90))
dlg.add(OUT(90), 'BERU', ["I'll tear you apart."], until=OUT(90) + 40)
dlg.add(OUT(274), 'MERUEM', ['Poison. Clever.', 'I have read your pattern.'], until=OUT(274) + 64)
dlg.add(OUT(478), 'BERU', ['One arm... is enough.'], until=OUT(478) + 48)
assert not dlg.check(), dlg.check()

sc = Scene('scene02', shot, world, Clock([]), total=TOTAL, dialogue=dlg)
sc.wounds['B'] = list(S1_END_BERU) + [
    dict(t0=198, part='torso', u=.75, s=3, kind='crack', ang=-30, len=13), dict(t0=198, part='head', u=.7, s=0, kind='cut', ang=80, len=6, drip=8),
    dict(t0=272, part='lg_a', u=.5, kind='crack', ang=60, len=8), dict(t0=362, part='head', u=.3, s=2, kind='crack', ang=20, len=9),
    dict(t0=380, part='torso', u=.3, s=-3, kind='cut', ang=40, len=12, drip=10), dict(t0=428, part='torso', u=.45, s=1, kind='crack', ang=-50, len=14),
    dict(t0=542, part='torso', u=.5, s=-2, kind='cut', ang=60, len=12, drip=12)]
sc.wounds['M'] = list(S1_END_MERUEM) + [
    dict(t0=164, part='ua_a', u=.85, kind='slash', ang=40, len=12, drip=10),
    dict(t0=254, part='fa_a', u=.55, kind='puncture'), dict(t0=254, part='fa_a', u=.55, kind='veins', reach=1.45, grow=150),
    dict(t0=356, part='torso', u=.62, s=-2, kind='slash', ang=55, len=16, drip=14),
    dict(t0=538, part='head', u=.55, s=2, kind='cut', ang=-35, len=11, drip=14)]
sc.freezes = {272: 6, 428: 6, 458: 8}
sc.flashes = {164: 'white', 198: 'white', 258: 'white', 272: 'invert', 362: 'white', 380: 'white', 428: 'invert', 458: 'invert', 542: 'white', 640: 'invert'}
sc.auras = [('M', 566, 666, 1.0, AURA_MERUEM), ('B', 506, 520, 1.0, AURA_RAGE), ('B', 630, 645, 1.0, AURA_DASH)]
sc.ghosts = [('B', 156, 172, (170, 70, 200)), ('B', 188, 200, (170, 70, 200)), ('B', 231, 258, (170, 70, 200)), ('B', 350, 360, (170, 70, 200)),
             ('B', 377, 382, (170, 70, 200)), ('B', 524, 540, (170, 70, 200)), ('B', 630, 640, (170, 70, 200))]
sc.leaks = [('B', 'el_a', 459, 3)]                        # the stump keeps bleeding


# ============================================================================ v4 PixelFX layer
# effect per attack, from the attacker's own limb/ability only: no new attacks, just a better read of the existing ones.
#   claw_rake / clack -> hit-spark | stab (poison) -> crit-hit in Beru's violet | tail slap -> crit-hit in Meruem's mint
#   punch / catch / backhand -> blunt-hit (dust) + hit-spark.  `lift` = pixels the sheet's flare sits above its pivot.
LIFT = {'hit-spark': 20, 'crit-hit': 26, 'blunt-hit': 22}


def pfx(c, name, x, y, flip=False, **kw):
    base = name.split('__')[0]
    c.timed('pfx', 60, sheet=name, x=float(x), y=float(y) + LIFT.get(base, 0), flip=flip, **kw)


HIT_FX = {'claw_rake': ['hit-spark__beru'], 'clack': ['hit-spark__mer'], 'stab': ['crit-hit__beru'], 'tail': ['crit-hit__mer'],
          'punch': ['blunt-hit__dust', 'hit-spark__mer'], 'catch': ['blunt-hit__dust']}


def on_hit(c, con, pt):
    for name in HIT_FX.get(con.get('sfx'), ['hit-spark__mer']):
        pfx(c, name, pt[0], pt[1], flip=con.get('dirx', 1) < 0)


def on_land(c, who, power, x):
    if power >= 1.0:
        c.timed('pfx', 60, sheet='heavy-landing__dust', x=float(x), y=float(GY + 2), flip=False, gain=0.9)


sc.on_hit, sc.on_land = on_hit, on_land


def cue_at(f, name, **kw):
    sc.on(f, lambda c: c.cue(name, **kw))


def lines_at(f, dirn=1):
    sc.on(f, lambda c: c.timed('lines', 8, x=c.pt('B', 'hc')[0], y=c.pt('B', 'hip')[1], dir=dirn, n=7, len=110, gap=7, col=(226, 214, 255)))


for f_, d_ in ((158, 1), (188, -1), (232, -1), (246, 1), (350, -1), (377, -1), (524, 1), (532, -1), (630, 1)):
    lines_at(f_, d_)

cue_at(117, 'launch', who='B', power=1.0)
cue_at(150, 'wing_flap', who='B')
cue_at(176, 'skid', who='B')
cue_at(255, 'poison', who='M')
cue_at(337, 'leap', who='M', power=1.2)
cue_at(465, 'scream', who='B', power=1.0)
cue_at(506, 'roar', who='B', power=0.8)
cue_at(566, 'aura_on', who='M')
cue_at(615, 'charge', who='M')


def launch(c):
    x = to_px(c.cur['B'][1])[0]
    c.world.crater(crater_x(x), 0.8, 0.7)
    c.fx.pebbles(x, GY - 2, 14, 30, 4)


sc.on(117, launch)


def poison(c):
    p = c.pt('B', 'hd_b')
    c.ring(p[0], p[1], m(1.1), 10, (180, 120, 255), r0=4)


sc.on(255, poison)


def wall(c):                                        # Beru is driven into the facade
    x, y = c.pt('B', 'hip')
    c.world.hole(x - 6, y - m(0.15), m(0.95))
    c.world.crack(x, GY + 2, m(1.5))
    c.world.crater(crater_x(x), 0.9, 0.6)
    c.fx.plume(x, y + m(0.4), 5, 30)
    c.fx.debris(x, y, 22, 6.0, dirx=-1.0)
    c.fx.spark(x, y, 24)
    c.fx.blood(x, y, 14, BLOOD_B, dirx=-1, spread=3.0, speed=4.0)
    pfx(c, 'blunt-hit__dust', x - 6, y, flip=True)
    c.timed('pfx', 90, sheet='ground-slam__dust', x=float(x), y=float(GY + 2), flip=False, rate=1.0, gain=0.9)
    c.cue('wall', who='B', x=x, power=1.8)


sc.on(272, wall)


def wall_fall(c):
    p = c.pt('B', 'hip')
    if (c.f - 272) % 3 == 0:
        c.fx.debris(p[0] - 8, p[1] - m(0.6), 3, 2.2, dirx=-0.3)


for f_ in range(273, 300):
    sc.on(f_, wall_fall)


def slam(c):                                        # Meruem slams Beru into the road
    x = to_px(c.cur['B'][1])[0]
    c.world.crater(crater_x(x), 1.4, 1.0)
    c.world.crack(x, GY + 2, m(2.4))
    c.fx.dust(x, GY, 22, 6.0)
    c.fx.debris(x, GY - 4, 22, 6.0)
    c.fx.plume(x, GY - 4, 5, 28)
    c.fx.blood(x, GY - 20, 22, BLOOD_B, dirx=1, spread=3, speed=4.5)
    c.timed('pfx', 90, sheet='ground-slam__dust', x=float(x), y=float(GY + 2), flip=False, rate=1.0)
    c.timed('burst', 7, x=float(x), y=float(GY - 24), n=7, lines=26, seed=11)
    c.cue('slam', who='M', x=x, power=1.8)


sc.on(428, slam)


def rip(c):                                         # the forearm comes away
    p = c.pt('B', 'el_a')
    c.spawn_prop(x=float(p[0]), y=float(p[1]), vx=-3.4, vy=-6.2, ang=40.0, spin=22.0, face=1, rest_ang=8.0)
    c.fx.blood(p[0], p[1], 60, BLOOD_B, dirx=-1.0, spread=3.5, speed=7.0)
    c.fx.blood(p[0], p[1], 24, BLOOD_M, dirx=1.0, spread=2.5, speed=4.0)
    pfx(c, 'crit-hit__mer', p[0], p[1], flip=True)
    c.timed('burst', 9, x=float(p[0]), y=float(p[1]), n=9, lines=34, seed=7)
    c.cue('rip', who='M', x=p[0], power=1.8)


sc.on(458, rip)


def wing_tear(c):
    p = c.pt('B', 'sh_b') if False else c.pt('B', 'hc', (-10, 14))
    c.fx.debris(p[0], p[1], 14, 4.5, dirx=-1.0, cols=((170, 120, 214), (110, 70, 160), (60, 40, 100)))
    pfx(c, 'hit-spark__beru', p[0], p[1], flip=True)
    c.cue('tear', who='B', x=p[0], power=1.2)


sc.on(543, wing_tear)


def gather(c):                                      # Rage Blast phase 1: aura dragged in to a point at Meruem's hand (615-640 = 25 frames)
    p = c.pt('M', 'hd_b', (-12, 0))
    c.timed('pfx', 1, sheet='rage-gather__aura', x=float(p[0]), y=float(p[1]), flip=False, frame=int((c.f - 615) * 1.25), layer='back')
    if c.f % 4 == 0:
        c.fx.pebbles(to_px(c.cur['M'][1])[0], GY - 2, 2, 60, 3)


for f_ in range(615, 640):
    sc.on(f_, gather)


def boom(c):                                        # Rage Blast phase 2: spherical aura detonation on contact with Beru; the scene ends inside it
    p = c.pt('M', 'hd_b', (-12, 0))
    c.timed('pfx', 120, sheet='rage-release__aura', x=float(p[0]), y=float(p[1]), flip=False, rate=0.5)
    c.timed('burst', 10, x=float(p[0]), y=float(p[1]), n=10, lines=40, seed=3, r0=40)
    if LEGACY:
        c.world.scorch(p[0], p[1], 14)                 # V4 fault: painted at the aura's height, over a shop window
    else:
        c.world.scorch(p[0], GY + 24, 176, squash=0.11)   # v5: flat charred halo on the road under the blast (reaches past the crater rim)
    c.world.crater(crater_x(p[0]), 2.2, 1.2)
    c.world.crack(p[0], GY + 2, m(3.0))
    c.fx.plume(p[0], p[1] + m(0.8), 3, 60)
    c.fx.debris(p[0], p[1], 32, 9.0, dirx=-0.6)
    c.cue('boom', who='M', x=p[0], power=2.2)


sc.on(640, boom)


# ============================================================================ run
def handoff(out_dir, stats):
    world.save(os.path.join(out_dir, 'scene02_world_end.npz'))
    sev = [p for p in sc.props]
    json.dump(dict(beru_wounds=sc.wounds['B'], meruem_wounds=sc.wounds['M'],
                   severed_forearm=[dict(x=p['x'], y=p['y'], rest=p['rest'], ang=p['ang']) for p in sev],
                   beru_state=dict(sevA=1, wtear=1.0, regen=0.5, note='regen is capped at 50% (ledger); stump leaks'),
                   meruem_state=dict(poisoned_arm='A', veins_reach=1.45, aura=1.0)),
              open(os.path.join(out_dir, 'scene02_handoff.json'), 'w'), indent=1)


if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 4 and mode == 'render':
        pass
    if mode == 'stills':
        fr = [int(v) for v in sys.argv[3].split(',')]
        render_scene(sc, stills=set(fr), still_dir=out)
    else:
        st = render_scene(sc, outs={'text': os.path.join(out, 'scene02_text.mp4'), 'clean': os.path.join(out, 'scene02_clean.mp4')})
        handoff(out, st)
        json.dump(dict(cues=sc.cues, dialogue=dlg.timing(), contacts=st['contacts'], cuts=st['cuts'], flash=st['flash'], frames=st['frames'], visible=st['visible'], cam=st['cam'],
                       scene1_world_loaded=SCENE1_WORLD_LOADED),
                  open(os.path.join(out, 'scene02_stats.json'), 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
