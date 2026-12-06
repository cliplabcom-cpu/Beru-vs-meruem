"""
scene02.py - BERU vs MERUEM, Scene 2 (30 s, 24 fps, 640x360 native -> 1920x1080).
Usage:  python scene02.py preview 10,60,164     -> PNGs of chosen OUTPUT frames (native res, x3)
        python scene02.py render                 -> full render (text + no-text MP4, cue json, ledger json)
"""
import sys, os, json, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import cv2
from PIL import Image
from pixrig import *
from world import *
from wounds import draw_wounds, anchors
from anim import Animator

OUT = os.path.join(HERE, '..')
FPS = 24
TOTAL = 720
BX0, MX0 = 470, 770          # start positions (Beru in the rubble, Meruem walking in)


def B(**k): return make_pose(BERU_DEF, **k)
def M(**k): return make_pose(MERUEM_DEF, **k)
def Y(h): return GROUND - h


# ============================================================================ pose library
BP = {}
BP['crouch'] = dict(ta=-30, ha=-22, ua_a=78, fa_a=100, ua_b=90, fa_b=112, ca_a=.7, ca_b=.7, th_a=15, sh_a=132, ft_a=8, th_b=40, sh_b=125, ft_b=6, wa=-170, wb=-174, wl=.8, eyes=2)
BP['rise'] = dict(ta=-50, ha=-42, ua_a=60, fa_a=82, ua_b=76, fa_b=96, ca_a=.6, ca_b=.6, th_a=38, sh_a=118, ft_a=8, th_b=62, sh_b=112, ft_b=8, wa=-166, wb=-170, wl=.86, eyes=2)
BP['ready'] = dict(ta=-70, ha=-62, ua_a=28, fa_a=-72, ua_b=48, fa_b=-60, ca_a=.5, ca_b=.5, th_a=50, sh_a=115, ft_a=8, th_b=100, sh_b=80, ft_b=14, wa=-160, wb=-168, wl=.9, eyes=1)
BP['coil'] = dict(ta=-24, ha=-40, ua_a=125, fa_a=150, ua_b=135, fa_b=160, ca_a=.9, ca_b=.9, th_a=12, sh_a=136, ft_a=8, th_b=34, sh_b=128, ft_b=6, wa=-128, wb=-142, wl=1.0, wblur=.3, eyes=2)
BP['up'] = dict(g=0, rot=0, ta=-86, ha=-84, ua_a=72, fa_a=44, ua_b=82, fa_b=62, ca_a=.5, ca_b=.5, th_a=84, sh_a=98, ft_a=50, th_b=96, sh_b=102, ft_b=55, wa=-112, wb=-128, wl=1.0, wblur=1.0, eyes=1)
BP['hover'] = dict(BP['up'], rot=10, ua_a=36, fa_a=-24, ua_b=52, fa_b=-14, wblur=.9)
BP['wind'] = dict(g=0, rot=92, ta=-82, ha=-80, ua_a=140, fa_a=168, ua_b=150, fa_b=172, ca_a=1, ca_b=1, th_a=92, sh_a=98, ft_a=80, th_b=100, sh_b=104, ft_b=86, wa=-130, wb=-142, wl=1.05, wblur=.5, eyes=2)
BP['dive'] = dict(g=0, rot=118, ta=-82, ha=-88, ua_a=-80, fa_a=-76, ua_b=-70, fa_b=-66, ca_a=1, ca_b=1, th_a=96, sh_a=100, ft_a=96, th_b=104, sh_b=108, ft_b=100, wa=-150, wb=-160, wl=.95, wblur=.45, eyes=2)
BP['dash'] = dict(BP['dive'], rot=86)
BP['skid'] = dict(ta=-104, ha=-98, ua_a=22, fa_a=44, ua_b=36, fa_b=58, ca_a=.6, ca_b=.6, th_a=32, sh_a=92, ft_a=-6, th_b=68, sh_b=100, ft_b=10, wa=-140, wb=-150, wl=1.0, eyes=2)
BP['hit'] = dict(g=0, rot=-36, ta=-82, ha=-100, ua_a=-120, fa_a=-150, ua_b=-100, fa_b=-130, ca_a=1, ca_b=1, th_a=70, sh_a=118, ft_a=40, th_b=84, sh_b=130, ft_b=50, wa=-120, wb=-136, wl=1.05, wblur=.2, eyes=2, mouth=1)
BP['tumble'] = dict(g=0, rot=0, ta=-70, ha=-60, ua_a=60, fa_a=110, ua_b=70, fa_b=120, ca_a=.8, ca_b=.8, th_a=40, sh_a=124, ft_a=40, th_b=60, sh_b=128, ft_b=50, wa=-130, wb=-146, wl=1.0, wblur=.2, eyes=2, mouth=1)
BP['down'] = dict(g=1, gy=14, rot=82, ta=-82, ha=-90, ua_a=-80, fa_a=-76, ua_b=-60, fa_b=-40, ca_a=1, ca_b=.6, th_a=96, sh_a=92, ft_a=80, th_b=84, sh_b=100, ft_b=70, wa=-172, wb=-176, wl=.7, eyes=2, mouth=1)
BP['flare'] = dict(ta=-90, ha=-104, ua_a=22, fa_a=8, ua_b=160, fa_b=172, ca_a=1, ca_b=1, th_a=70, sh_a=100, ft_a=6, th_b=104, sh_b=96, ft_b=10, wa=-120, wb=-136, wl=1.06, wblur=.45, eyes=2, mouth=1)

MP = {}
MP['stand'] = dict()
MP['guard'] = dict(ta=-82, ha=-88, ua_a=22, fa_a=-84, ca_a=.8, ua_b=50, fa_b=-30, th_a=70, sh_a=100, ft_a=-4, th_b=112, sh_b=86, ft_b=0, tb=176, tc=-6, tw=3)
MP['brace'] = dict(ta=-98, ha=-94, ua_a=30, fa_a=-70, ca_a=.8, ua_b=60, fa_b=-20, th_a=84, sh_a=104, ft_a=0, th_b=104, sh_b=84, ft_b=0, tb=184, tc=-4, tw=3)
MP['crouch'] = dict(ta=-52, ha=-60, ua_a=96, fa_a=70, ua_b=100, fa_b=76, th_a=34, sh_a=128, ft_a=6, th_b=46, sh_b=124, ft_b=4, tb=196, tc=-3, tw=2)
MP['leap'] = dict(g=0, ta=-78, ha=-84, ua_a=24, fa_a=-66, ca_a=.8, ua_b=44, fa_b=-46, th_a=62, sh_a=128, ft_a=20, th_b=76, sh_b=120, ft_b=30, tb=190, tc=-5, tw=2)
MP['punch'] = dict(ta=-74, ha=-84, ua_a=36, fa_a=-62, ua_b=-6, fa_b=-2, ca_b=.9, th_a=64, sh_a=104, ft_a=2, th_b=114, sh_b=84, ft_b=0, tb=178, tc=-6, tw=2)
MP['catch'] = dict(ta=-76, ha=-86, ua_a=30, fa_a=-66, ca_a=.8, ua_b=-14, fa_b=-8, ca_b=.9, th_a=62, sh_a=104, ft_a=2, th_b=108, sh_b=84, ft_b=0, tb=180, tc=-6, tw=2)
MP['slamup'] = dict(ta=-100, ha=-96, ua_a=38, fa_a=-60, ua_b=-102, fa_b=-92, ca_b=.9, th_a=74, sh_a=100, ft_a=0, th_b=110, sh_b=84, ft_b=0, tb=186, tc=-4, tw=2)
MP['slamdn'] = dict(ta=-66, ha=-78, ua_a=44, fa_a=-50, ua_b=36, fa_b=46, ca_b=.9, th_a=58, sh_a=106, ft_a=0, th_b=116, sh_b=80, ft_b=0, tb=170, tc=-6, tw=2)
MP['rip0'] = dict(ta=-72, ha=-80, ua_a=40, fa_a=-40, ua_b=20, fa_b=6, ca_b=.9, th_a=48, sh_a=74, ft_a=-10, th_b=112, sh_b=84, ft_b=0, tb=172, tc=-5, tw=2)
MP['rip1'] = dict(ta=-98, ha=-92, ua_a=40, fa_a=-40, ua_b=150, fa_b=120, ca_b=.9, th_a=40, sh_a=78, ft_a=-6, th_b=116, sh_b=84, ft_b=0, tb=190, tc=-5, tw=2)
MP['rage'] = dict(ta=-84, ha=-90, ua_a=70, fa_a=80, ca_a=.2, ua_b=-6, fa_b=-26, ca_b=.9, th_a=66, sh_a=100, ft_a=0, th_b=110, sh_b=86, ft_b=0, tb=178, tc=-6, tw=1)
MP['thrust'] = dict(ta=-70, ha=-84, ua_a=70, fa_a=80, ca_a=.2, ua_b=-10, fa_b=-4, ca_b=1, th_a=56, sh_a=100, ft_a=0, th_b=118, sh_b=84, ft_b=0, tb=168, tc=-6, tw=1)


def bk(t, name, x=None, e='smooth', st=1, **ov):
    d = dict(BP[name]); d.update(ov)
    if x is not None:
        d['x'] = x
    return (t, B(**d), e, st)


def mk(t, name, x=None, e='smooth', st=1, **ov):
    d = dict(MP[name]); d.update(ov)
    if x is not None:
        d['x'] = x
    return (t, M(**d), e, st)


# ============================================================================ choreography keys (SIM frames)
# Meruem starts facing LEFT (f=-1); Beru faces RIGHT.  Meruem stand x = MX
MX = 762
BK = [
    bk(0, 'crouch', BX0), bk(14, 'crouch', BX0, ta=-33, ha=-25), bk(28, 'crouch', BX0, ca_a=.2, ta=-31), bk(36, 'rise', BX0 + 4, e='out'),
    bk(50, 'ready', BX0 + 16), bk(66, 'ready', BX0 + 24, ta=-68, ha=-60), bk(84, 'ready', BX0 + 32, ta=-72, ha=-64, ca_a=.9),
    bk(100, 'ready', BX0 + 32, ta=-66, ha=-58), bk(108, 'coil', BX0 + 32, e='in'), bk(114, 'coil', BX0 + 32, ta=-18, th_a=6),
    bk(118, 'up', BX0 + 34, e='out', y=Y(92)), bk(124, 'up', BX0 + 46, y=Y(135), e='out'), bk(139, 'up', 556, y=Y(182), e='smooth'), bk(147, 'up', 540, y=Y(246), e='out'),
    bk(150, 'hover', 520, y=Y(256), e='smooth', st=2), bk(156, 'wind', 480, y=Y(262), e='in'),
    # PASS 1: dive from upper-left, claw rakes Meruem's guard arm (contact f164)
    bk(160, 'dive', 520, y=Y(250), e='in'), bk(164, 'dive', 628, y=338 + 0),
    bk(168, 'dive', 764, y=426, rot=104, e='out'), bk(172, 'dive', 900, y=470, rot=92, e='out'),
    bk(176, 'skid', 958, e='out'), bk(184, 'skid', 1010, e='out', ta=-96),
    # PASS 2: low skim from behind, Meruem tail-whips him (contact f198)
    bk(186, 'crouch', 1012, f=-1, e='in'), bk(190, 'dash', 1010, y=Y(52), f=-1, e='out'), bk(198, 'dash', 900, y=474, f=-1, e='in'),
    bk(202, 'hit', 930, y=424, f=-1, e='out'), bk(210, 'tumble', 1010, y=330, rot=240, f=-1, e='out'),
    bk(218, 'tumble', 1040, y=300, rot=330, f=-1, e='out'), bk(226, 'hover', 1030, y=Y(236), f=-1, e='smooth'),
    # PASS 3: zig-zag feints, then the real attack (stab + poison) f252-254
    bk(231, 'hover', 880, y=Y(262), f=-1, e='in', st=1), bk(235, 'hover', 700, y=Y(228), f=-1, e='in'), bk(240, 'hover', 640, y=Y(236), f=1, e='smooth', st=2),
    bk(246, 'wind', 600, y=Y(246), f=1, e='in'), bk(250, 'dive', 668, y=316, f=1, e='in'), bk(253, 'dive', 700, y=340, f=1, e='out'),
    bk(257, 'dive', 728, y=352, rot=124, f=1, e='smooth'),
    bk(259, 'hit', 748, y=352, f=1, e='out'), bk(264, 'tumble', 860, y=336, rot=-60, f=1, e='out'), bk(268, 'tumble', 940, y=360, rot=-20, f=1, e='out'),
    bk(272, 'hit', 978, y=410, rot=-80, f=1, e='out'),
    bk(280, 'down', 985, e='smooth', gy=14), bk(300, 'down', 985, e='smooth', gy=14),
    bk(310, 'crouch', 982, e='out'), bk(320, 'rise', 970, e='out'), bk(330, 'up', 930, y=Y(120), e='out'), bk(344, 'hover', 900, y=Y(280), e='smooth', st=2),
    # ---------------- AERIAL EXCHANGE (f332-416)
    bk(332, 'up', 950, y=Y(150), f=-1, e='out'), bk(344, 'hover', 965, y=182, f=-1, e='smooth', st=2),
    bk(350, 'wind', 990, y=146, f=-1, e='in'), bk(354, 'dive', 952, y=128, f=-1, e='in'), bk(356, 'dive', 922, y=131, f=-1, e='out'),
    bk(359, 'dive', 820, y=180, rot=104, f=-1, e='out'), bk(362, 'hit', 740, y=190, f=-1, e='out'),
    bk(366, 'tumble', 672, y=150, rot=-50, f=-1, e='out'), bk(371, 'hover', 660, y=160, f=-1, e='smooth'),
    bk(373, 'hover', 780, y=118, f=1, e='in'), bk(376, 'hover', 900, y=170, f=1, e='in'),
    bk(377, 'wind', 904, y=172, f=-1, e='hold'), bk(380, 'dash', 868, y=205, f=-1, e='in'),
    bk(384, 'hit', 860, y=150, f=-1, e='out'), bk(390, 'tumble', 800, y=160, rot=-200, f=-1, e='out'), bk(398, 'tumble', 650, y=214, rot=-330, f=-1, e='smooth'),
    bk(404, 'hover', 612, y=246, rot=0, f=1, e='smooth'), bk(408, 'wind', 590, y=240, f=1, e='in'),
    bk(412, 'dive', 652, y=270, rot=140, f=1, e='in'), bk(416, 'dive', 720, y=310, rot=140, f=1, e='out'),
    # grapple: positions are overridden by contact snaps (hand-to-hand lock f410-458); poses only
    bk(421, 'dive', 720, y=250, rot=0, f=1, ua_a=-84, fa_a=-80), bk(425, 'dive', 720, y=250, rot=40, f=1), bk(428, 'down', 700, f=1),
    bk(444, 'down', 700, f=1, ca_a=.4), bk(456, 'down', 700, f=1, ca_a=1, mouth=1),
    # after the arm is torn off Beru is thrown back, then pushes himself up on his one arm
    bk(458, 'down', 640, f=1, e='out'), bk(468, 'down', 636, f=1, e='smooth'), bk(476, 'crouch', 640, f=1, e='out'), bk(490, 'rise', 648, f=1, e='out'),
    bk(500, 'ready', 660, f=1, ua_b=48, fa_b=-60), bk(506, 'flare', 662, f=1), bk(514, 'coil', 662, f=1, e='in'),
    bk(518, 'up', 668, f=1, y=Y(110), e='out'),
    # multi-direction pressure (afterimage dashes) then the real strike on Meruem's poisoned side
    bk(524, 'hover', 790, y=Y(250), f=1, e='in'), bk(529, 'hover', 650, y=Y(150), f=1, e='in'), bk(533, 'wind', 600, y=Y(190), f=1, e='in'),
    bk(536, 'dive', 700, y=300, f=1, e='in'), bk(538, 'dive', 770, y=340, f=1, e='out'),
    bk(541, 'hit', 740, y=360, f=1, e='out'), bk(548, 'tumble', 640, y=350, rot=-70, f=1, e='out'), bk(556, 'skid', 560, f=1, e='out', ta=-96),
    bk(566, 'ready', 566, f=1, ua_b=48, fa_b=-60, e='out'), bk(576, 'hover', 570, y=Y(70), e='smooth', st=2),
    bk(600, 'hover', 574, y=Y(96), e='smooth', st=2), bk(624, 'hover', 574, y=Y(108), e='smooth', st=2),
    bk(630, 'wind', 560, y=Y(112), e='in'), bk(634, 'dash', 640, y=Y(112), e='in'), bk(640, 'dash', 770, y=Y(108), e='out'),
    bk(666, 'dash', 790, y=Y(108), e='smooth'),
]

# Meruem: poisoned left arm (A) hangs heavy from f254 onward
PA = dict(ua_a=64, fa_a=50, ca_a=.05)
MK = [
    mk(0, 'stand', 905, tw=3), mk(56, 'stand', MX), mk(100, 'stand', MX, ua_a=70, fa_a=54), mk(140, 'guard', MX), mk(158, 'guard', MX),
    mk(162, 'brace', MX + 10, e='out'), mk(168, 'brace', MX + 18), mk(176, 'guard', MX + 22), mk(178, 'guard', MX + 22, f=1),
    mk(187, 'guard', MX + 22, f=1, tb=146, tc=-5), mk(190, 'guard', MX + 22, f=1, tb=150, tc=-5), mk(192, 'guard', MX + 22, f=1, tb=222, tc=-8), mk(195, 'guard', MX + 22, f=1, tb=300, tc=-9, e='in'),
    mk(198, 'guard', MX + 22, f=1, tb=372, tc=-1, e='out'), mk(204, 'guard', MX + 22, f=1, tb=330, tc=-4), mk(214, 'guard', MX + 22, f=1, tb=176, tc=-6),
    mk(236, 'guard', MX + 22, f=1), mk(238, 'guard', MX + 22, f=-1), mk(246, 'guard', MX + 22, f=-1),
    mk(251, 'guard', MX + 20, f=-1, ua_a=14, fa_a=-96, e='in'), mk(256, 'guard', MX + 12, f=-1, ua_a=14, fa_a=-96, tb=224, tc=-8),
    mk(258, 'guard', MX + 12, f=-1, ua_a=14, fa_a=-96, tb=375, tc=-1, e='out'),
    mk(268, 'guard', MX + 12, f=-1, tb=300, tc=-3, **PA), mk(278, 'stand', MX + 10, f=-1, ha=-78, tb=172, tc=-5, **PA),
    mk(300, 'stand', MX + 10, f=-1, ha=-74, **PA), mk(316, 'stand', MX + 8, f=-1, ha=-90, **PA),
    mk(322, 'crouch', MX + 6, f=1, **PA), mk(334, 'crouch', MX + 4, f=1, e='in', **PA),
    mk(337, 'leap', 772, f=1, y=Y(120), g=0, e='out', **PA), mk(345, 'leap', 792, f=1, y=Y(240), g=0, e='out', **PA),
    mk(352, 'leap', 800, f=1, y=Y(272), g=0, **PA), mk(357, 'leap', 800, f=1, y=Y(268), g=0, **PA),
    mk(360, 'punch', 796, f=-1, y=Y(266), g=0, ua_a=64, fa_a=50, ca_a=.05), mk(366, 'punch', 786, f=-1, y=Y(254), g=0, e='smooth', ua_a=64, fa_a=50, ca_a=.05),
    mk(372, 'leap', 782, f=-1, y=Y(246), g=0, tb=205, tc=-6, **PA), mk(377, 'leap', 782, f=-1, y=Y(242), g=0, tb=250, tc=-8, e='in', **PA),
    mk(380, 'leap', 782, f=-1, y=Y(240), g=0, tb=160, tc=-1, e='out', **PA), mk(386, 'leap', 784, f=-1, y=Y(220), g=0, tb=190, tc=-5, **PA),
    mk(394, 'leap', 788, f=-1, y=Y(60), g=0, e='in', **PA), mk(396, 'crouch', 790, f=-1, **PA), mk(402, 'catch', 790, f=-1, e='out', **PA),
    mk(414, 'catch', 790, f=-1, **PA),
    mk(416, 'catch', 790, f=-1, **PA), mk(420, 'slamup', 790, f=-1, e='out', **PA), mk(425, 'slamdn', 790, f=-1, e='in', **PA), mk(428, 'slamdn', 790, f=-1, **PA),
    mk(436, 'rip0', 790, f=-1, **PA), mk(452, 'rip0', 790, f=-1, **PA), mk(456, 'rip1', 790, f=-1, e='in', **PA), mk(458, 'rip1', 790, f=-1, e='out', **PA),
    mk(466, 'stand', 806, f=-1, ha=-84, **PA), mk(480, 'stand', 842, f=-1, ha=-84, **PA), mk(506, 'stand', 846, f=-1, ha=-86, **PA),
    mk(520, 'guard', 846, f=-1, **PA), mk(535, 'guard', 846, f=-1, **PA), mk(538, 'guard', 848, f=-1, e='out', **PA),
    mk(541, 'punch', 846, f=-1, e='in', **PA), mk(545, 'punch', 846, f=-1, **PA), mk(556, 'guard', 846, f=-1, e='smooth', **PA),
    mk(566, 'rage', 846, f=-1, e='out', **PA), mk(626, 'rage', 846, f=-1, e='smooth', **PA),
    mk(637, 'rage', 846, f=-1, e='in', **PA), mk(640, 'thrust', 846, f=-1, e='out', **PA), mk(666, 'thrust', 846, f=-1, **PA),
]


# ============================================================================ contact snaps, hitstop, camera, dialogue
# (t0 = start ramp, t1 = contact (full weight), t2 = end of hold; weight then releases over 6 frames)
SNAPS = [
    dict(t0=160, t1=164, t2=165, who='B', mp='hd_a', tw='M', tp='el_a', off=(-2, 0)),          # pass 1: claws rake the guard arm
    dict(t0=194, t1=198, t2=199, who='B', mp='chest', tw='M', tp='tail', off=(0, 0)),           # pass 2: tail whip
    dict(t0=248, t1=252, t2=253, who='B', mp='hd_a', tw='M', tp='fa_a_mid', off=(0, 0)),        # pass 3: blocked claw
    dict(t0=252, t1=254, t2=256, who='B', mp='hd_b', tw='M', tp='fa_a_mid', off=(1, -1)),       # pass 3: stab + poison
    dict(t0=255, t1=258, t2=259, who='B', mp='chest', tw='M', tp='tail', off=(0, 0)),           # tail whip answers
    dict(t0=352, t1=356, t2=357, who='B', mp='hd_a', tw='M', tp='chest', off=(0, 0)),           # air: rake across the chest
    dict(t0=359, t1=362, t2=363, who='M', mp='hd_b', tw='B', tp='hc', off=(0, 0)),              # air: Meruem's punch
    dict(t0=377, t1=380, t2=381, who='B', mp='chest', tw='M', tp='tail', off=(0, 0)),           # air: tail answers the back attack
    dict(t0=410, t1=416, t2=458, who='B', mp='hd_a', tw='M', tp='hd_b', off=(0, 0)),            # catch -> slam -> pin -> rip (hand lock)
    dict(t0=532, t1=538, t2=539, who='B', mp='hd_b', tw='M', tp='hc', off=(-3, 1)),             # face cut
    dict(t0=539, t1=542, t2=543, who='M', mp='hd_b', tw='B', tp='hc', off=(0, 0)),              # Meruem's backhand
    dict(t0=634, t1=640, t2=641, who='B', mp='chest', tw='M', tp='hd_b', off=(-6, 0)),          # the final collision with the palm
]
HS = {164: 2, 198: 3, 254: 4, 258: 4, 272: 6, 356: 2, 362: 3, 380: 3, 416: 2, 428: 6, 458: 8, 538: 3, 542: 3, 640: 5}
S_END = TOTAL - sum(HS.values())
PLAN, FIRST_OUT = [], {}
for _f in range(S_END):
    FIRST_OUT[_f] = len(PLAN)
    PLAN.append((_f, False))
    for _ in range(HS.get(_f, 0)):
        PLAN.append((_f, True))
assert len(PLAN) == TOTAL

BT, MT = Track(BK), Track(MK)
PUNCH = [(164, 1.35), (198, 1.2), (254, 1.45), (272, 1.2), (356, 1.2), (362, 1.25), (428, 1.25), (458, 1.55), (538, 1.35), (640, 1.2)]
CK = [(0, dict(fo=1.0, z=1.75), 'smooth'), (24, dict(fo=1.0, z=1.75), 'smooth'), (62, dict(fo=0.0, z=1.0), 'smooth'), (84, dict(fo=0.0, z=1.0), 'smooth')]
for pf, pz in PUNCH:
    CK += [(pf - 3, dict(fo=0.0, z=1.0), 'smooth'), (pf, dict(fo=1.0, z=pz), 'out'), (pf + 10, dict(fo=1.0, z=pz * 0.94), 'smooth'), (pf + 20, dict(fo=0.0, z=1.0), 'smooth')]
CK += [(666, dict(fo=1.0, z=1.2), 'smooth')]
# keep keys strictly increasing & drop collisions
CK.sort(key=lambda k: k[0])
_ck, _last = [], -99
for k in CK:
    if k[0] > _last:
        _ck.append(k); _last = k[0]
CT = Track(_ck)

PHOTON = Track([(0, 0.0, 'smooth'), (126, 0.0, 'smooth'), (150, 0.4, 'smooth'), (198, 0.6, 'smooth'), (254, 0.85, 'smooth'), (560, 0.85, 'smooth'), (666, 0.6, 'smooth')])
LOCKS = [(186, 197), (240, 252), (372, 379), (404, 416), (524, 538)]

WB = [dict(t0=0, part='fa_a', u=.5, kind='scorch', len=5), dict(t0=0, part='fa_b', u=.55, kind='scorch', len=5),
      dict(t0=0, part='pauld', u=0, kind='crack', ang=35, len=9), dict(t0=0, part='head', u=.55, s=-2, kind='cut', ang=70, len=7, drip=9),
      dict(t0=0, part='torso', u=.6, s=2, kind='crack', ang=25, len=12),
      dict(t0=198, part='torso', u=.75, s=3, kind='crack', ang=-30, len=13), dict(t0=198, part='head', u=.7, s=0, kind='cut', ang=80, len=6, drip=8),
      dict(t0=272, part='lg_a', u=.5, kind='crack', ang=60, len=8), dict(t0=362, part='head', u=.3, s=2, kind='crack', ang=20, len=9),
      dict(t0=380, part='torso', u=.3, s=-3, kind='cut', ang=40, len=12, drip=10), dict(t0=428, part='torso', u=.45, s=1, kind='crack', ang=-50, len=14),
      dict(t0=542, part='torso', u=.5, s=-2, kind='cut', ang=60, len=12, drip=12)]
WM = [dict(t0=164, part='ua_a', u=.85, kind='slash', ang=40, len=12, drip=10),
      dict(t0=254, part='fa_a', u=.55, kind='puncture'),
      dict(t0=254, part='fa_a', u=.55, kind='veins', toward='shoulder', reach=1.45, grow=150),
      dict(t0=356, part='torso', u=.62, s=-2, kind='slash', ang=55, len=16, drip=14),
      dict(t0=538, part='head', u=.55, s=2, kind='cut', ang=-35, len=11, drip=14)]


def _portraits():
    out = {}
    for who, fn, P in (('BERU', render_beru, B(f=1, eyes=1.5)), ('MERUEM', render_meruem, M(f=1))):
        pt, o = fn(P, parts={'head'})
        hc = o['hc'] + np.array([220, 220])
        x0, y0 = int(hc[0]) - 20, int(hc[1]) - 27
        crop = pt.img[y0:y0 + 46, x0:x0 + 38]
        bg = np.zeros((46, 38, 3), np.uint8); bg[:] = (26, 22, 48)
        a = crop[..., 3] > 0
        bg[a] = crop[..., :3][a]
        out[who] = bg
    return out


DLG = None


def build_dialogue():
    d = Dialogue(_portraits())
    # PROPOSED lines (not original dialogue) - flagged in the production report
    d.add(FIRST_OUT[30], 'MERUEM', ['Still standing. Show me more.'], hold=25)
    d.add(FIRST_OUT[90], 'BERU', ["I'll tear you apart."], hold=25)
    d.add(FIRST_OUT[274], 'MERUEM', ['Poison. Clever.', 'I have read your pattern.'], hold=30)
    d.add(FIRST_OUT[478], 'BERU', ['One arm... is enough.'], hold=30)
    return d


# ============================================================================ simulation context + events
class Ctx:
    pass


def pt_of(c, who, key):
    r, o = (c.rb, c.ob) if who == 'B' else (c.rm, c.om)
    if key == 'tail':
        return r + o['tail'][-1]
    if key.endswith('_mid'):
        a, b = {'fa': ('el', 'wr'), 'ua': ('sh', 'el')}[key[:2]]
        s = key[2:4]
        return r + (o[a + s] + o[b + s]) / 2
    return r + o[key]


def impact(c, p, hit, cols, n=26, dirx=1, shake=4, cue='slash', star=20, invert=False, spread=60, speed=(2, 7)):
    c.anim[hit].kick(dirx, shake * 1.4, c.pose[hit]['f'])
    c.fx.blood(p[0], p[1], n, cols, dirx=dirx, spread=spread, speed=speed)
    c.fx.spark(p[0], p[1], 8)
    c.fx.star(p[0], p[1], star, 4)
    c.fx.ring(p[0], p[1], r1=star * 1.6, life=7, th=1)
    c.shake = max(c.shake, shake)
    c.flash[hit] = c.out_i + 1
    c.focus = (p[0], p[1])
    c.fx.cue(c.out_i, cue, p[0])
    if invert:
        c.inv.add(c.out_i)


def ev_pass1(c):
    p = pt_of(c, 'B', 'hd_a')
    c.fx.slash3(p[0] - 6, p[1] + 2, 38, length=40)
    impact(c, p, 'M', BLOOD_M, n=30, dirx=1, shake=4, cue='slash')


def ev_land_skid(c):
    p = pt_of(c, 'B', 'an_a')
    c.fx.dust(p[0], GROUND + 6, n=9, r0=5, r1=18, spread=26, vx=-2.5)
    c.fx.cue(c.out_i, 'skid', p[0])


def ev_tail1(c):
    p = pt_of(c, 'M', 'tail')
    c.fx.smear([pt_of(c, 'M', 'hip') + c.om['tail'][i] - c.om['hip'] for i in range(len(c.om['tail']))], [(255, 255, 255), (170, 255, 200), (110, 170, 150)], life=5, th=3)
    impact(c, p, 'B', BLOOD_B, n=22, dirx=-1, shake=6, cue='tail', star=24)
    c.fx.debris(p[0], p[1] + 20, 8)


def ev_clack(c):
    p = pt_of(c, 'B', 'hd_a')
    c.fx.spark(p[0], p[1], 12, col=(255, 255, 255))
    c.fx.star(p[0], p[1], 14, 3, col=(255, 240, 200))
    c.fx.cue(c.out_i, 'clack', p[0])
    c.shake = max(c.shake, 2)


def ev_stab(c):
    p = pt_of(c, 'B', 'hd_b')
    impact(c, p, 'M', BLOOD_M, n=34, dirx=1, shake=5, cue='stab', star=22)
    c.fx.ring(p[0], p[1], r1=30, life=10, col=(180, 120, 255), th=1)
    c.fx.cue(c.out_i + 1, 'poison', p[0])
    c.poison_hit = c.f


def ev_tail2(c):
    p = pt_of(c, 'M', 'tail')
    c.fx.smear([pt_of(c, 'M', 'hip') + c.om['tail'][i] - c.om['hip'] for i in range(len(c.om['tail']))], [(255, 255, 255), (170, 255, 200), (110, 170, 150)], life=5, th=3)
    impact(c, p, 'B', BLOOD_B, n=26, dirx=1, shake=7, cue='tail', star=26)


def ev_wall(c):
    for b in c.world.buildings:
        b.pop('hold', None)
    c.world.smash(962, 1008)
    c.fx.cue(c.out_i + 2, 'crumble', 985)
    p = np.array([978.0, 424.0])
    c.fx.dust(p[0], p[1], n=16, r0=8, r1=26, spread=30, life=(20, 36))
    c.fx.debris(p[0], p[1], 26, dirx=-1, spread=100, speed=(2, 8))
    c.fx.blood(p[0], p[1], 20, BLOOD_B, dirx=-1, spread=80)
    c.fx.ring(p[0], p[1], r1=60, life=9, th=2)
    c.shake = 8
    c.flash['B'] = c.out_i + 1
    c.focus = (p[0] - 20, p[1])
    c.inv.add(c.out_i)
    c.fx.cue(c.out_i, 'wall', p[0])


def ev_dust_ring(c, who='B', key='an_a', n=10, big=1.0, cue=None, crater=False):
    p = pt_of(c, who, key)
    c.fx.dust(p[0], GROUND + 4, n=n, r0=5 * big, r1=20 * big, spread=24 * big)
    c.fx.ring(p[0], GROUND + 8, r1=46 * big, life=10, col=(180, 168, 196), ell=0.18)
    c.fx.debris(p[0], GROUND, int(8 * big), spread=80)
    if crater:
        c.world.crater(p[0], w=int(54 * big), seed=c.f)
        c.world.smash(p[0] - 36 * big, p[0] + 36 * big, 'fg')
    c.shake = max(c.shake, int(3 * big))
    if cue:
        c.fx.cue(c.out_i, cue, p[0])


def ev_ex1(c):
    p = pt_of(c, 'B', 'hd_a')
    c.fx.slash3(p[0] + 4, p[1], 0, length=36, curve=-0.4)
    impact(c, p, 'M', BLOOD_M, n=32, dirx=-1, shake=5, cue='slash', star=22)


def ev_ex2(c):
    p = pt_of(c, 'M', 'hd_b')
    impact(c, p, 'B', BLOOD_B, n=24, dirx=-1, shake=6, cue='punch', star=24)
    c.fx.debris(p[0], p[1], 6, dirx=-1)


def ev_catch(c):
    p = pt_of(c, 'M', 'hd_b')
    c.fx.spark(p[0], p[1], 10, col=(255, 255, 255))
    c.fx.ring(p[0], p[1], r1=26, life=7, th=1)
    c.fx.cue(c.out_i, 'catch', p[0])
    c.shake = max(c.shake, 3)


def ev_slam(c):
    p = pt_of(c, 'B', 'hip')
    c.world.crater(p[0], w=84, seed=3)
    c.world.smash(p[0] - 70, p[0] + 70, 'fg')
    c.world.smash(p[0] - 34, p[0] + 34)
    c.fx.cue(c.out_i + 3, 'crumble', p[0], vol=0.8)
    c.fx.dust(p[0], GROUND + 4, n=18, r0=7, r1=26, spread=40, life=(20, 34))
    c.fx.ring(p[0], GROUND + 8, r1=80, life=10, col=(190, 176, 200), th=2, ell=0.2)
    c.fx.debris(p[0], GROUND, 20, spread=90, speed=(2, 8))
    c.fx.blood(p[0], p[1], 28, BLOOD_B, dirx=1, spread=80)
    c.shake = 11
    c.flash['B'] = c.out_i + 2
    c.focus = (p[0], p[1])
    c.inv.add(c.out_i)
    c.fx.cue(c.out_i, 'slam', p[0])


def ev_rip(c):
    p = pt_of(c, 'B', 'el_a')
    c.severed = dict(pos=p.copy(), vel=np.array([-3.4, -6.2]), rot=40.0, rotv=22.0, landed=False, t0=c.f)
    c.fx.blood(p[0], p[1], 60, BLOOD_B, dirx=-1, spread=75, speed=(3, 10), up=0.7, size=(1, 3))
    c.fx.blood(p[0], p[1], 30, BLOOD_M, dirx=1, spread=50, speed=(1, 4))     # spray catches Meruem too
    c.fx.star(p[0], p[1], 30, 5)
    c.fx.ring(p[0], p[1], r1=56, life=9, col=(220, 150, 255), th=2)
    c.shake = 13
    c.flash['B'] = c.out_i + 3
    c.focus = (p[0], p[1])
    c.inv.add(c.out_i)
    c.inv.add(c.out_i + 3)
    c.fx.cue(c.out_i, 'rip', p[0])
    c.fx.cue(c.out_i + 6, 'scream', p[0])


def ev_facecut(c):
    p = pt_of(c, 'B', 'hd_b')
    c.fx.slash3(p[0] - 4, p[1] - 2, -35, length=26, curve=0.6)
    impact(c, p, 'M', BLOOD_M, n=26, dirx=-1, shake=4, cue='slash', star=18)


def ev_backhand(c):
    p = pt_of(c, 'M', 'hd_b')
    impact(c, p, 'B', BLOOD_B, n=26, dirx=-1, shake=7, cue='punch', star=24)
    c.fx.debris(p[0], p[1], 6, dirx=-1)


def ev_boom(c):
    p = pt_of(c, 'M', 'hd_b')
    c.boom = (p[0] - 8, p[1], c.f)
    c.world.smash(p[0] - 150, p[0] + 120)
    c.world.smash(p[0] - 110, p[0] + 90, 'fg')
    for r1, d in ((70, 0), (118, 3), (160, 6)):
        c.fx.ring(p[0] - 8, p[1], r1=r1, life=10 + d, col=(255, 255, 255) if d == 0 else (170, 255, 200), th=2 if d == 0 else 1)
    c.fx.dust(p[0], GROUND + 2, n=22, r0=8, r1=30, spread=90, life=(20, 36), vx=3)
    c.fx.debris(p[0], p[1] + 40, 30, spread=170, speed=(3, 11))
    c.fx.spark(p[0], p[1], 28, col=(170, 255, 210), speed=(4, 14))
    c.shake = 12
    c.flash_full = c.out_i
    c.inv.add(c.out_i)
    c.focus = (p[0], p[1])
    c.fx.cue(c.out_i, 'boom', p[0])


EV = {164: [ev_pass1], 176: [ev_land_skid], 198: [ev_tail1], 252: [ev_clack], 254: [ev_stab], 258: [ev_tail2], 272: [ev_wall],
      117: [lambda c: ev_dust_ring(c, 'B', 'an_a', 12, 1.0, 'launch', True)], 337: [lambda c: ev_dust_ring(c, 'M', 'an_a', 14, 1.2, 'leap', True)],
      356: [ev_ex1], 362: [ev_ex2], 380: [ev_tail2], 396: [lambda c: ev_dust_ring(c, 'M', 'an_a', 14, 1.3, 'land', True)], 416: [ev_catch], 428: [ev_slam],
      458: [ev_rip], 538: [ev_facecut], 542: [ev_backhand], 640: [ev_boom]}


# ============================================================================ per-frame state evaluation
def clamp(v, a, b): return max(a, min(b, v))


def eval_pose(c, f):
    pb = dict(BT.at(f)); pm = dict(MT.at(f))
    for P in (pb, pm):
        if P['g'] < 0.5:
            P['y'] = GROUND - (GROUND - P['y']) * 0.82
    if f >= 458:
        pb['sevA'] = 1
        pb['regen'] = clamp((f - 470) / 120.0, 0, 1) * 0.5     # shadow regeneration: slow and only partial by the end of Scene 2
    if f >= 543:
        pb['wtear'] = 1.0
    if f >= 566:
        pm['aura'] = clamp((f - 566) / 60.0, 0, 1) * 0.85 + (0.15 if f >= 640 else 0)
    return pb, pm


def apply_snaps(c, f, rb, rm, pb, pm):
    c.snap_focus = None
    for s in SNAPS:
        if f < s['t0']:
            continue
        if f < s['t1']:
            u = (f - s['t0']) / float(s['t1'] - s['t0']); w = u * u * (3 - 2 * u)
        elif f <= s['t2']:
            w = 1.0
        else:
            w = max(0.0, 1.0 - (f - s['t2']) / 6.0)
        if w <= 0:
            continue
        c.rb, c.rm = rb, rm
        mover = s['who']
        tgt = pt_of(c, s['tw'], s['tp']) + np.array(s['off'], float)
        cur = pt_of(c, mover, s['mp'])
        d = (tgt - cur) * w
        if f <= s['t2'] + 8:
            c.snap_focus = (tgt + cur) / 2.0 + d / 2.0
        if mover == 'B':
            rb = rb + d
        else:
            rm = rm + d
    return rb, rm


def cast_shadows(view, near_sel, sprites, x0, y0):
    H, W = view.shape[:2]
    sil = np.zeros((H, W), bool)
    for img, root in sprites:
        px, py = int(round(root[0])) - 220 - x0 + 22, int(round(root[1])) - 220 - y0 + 8
        ax0, ay0, ax1, ay1 = max(0, px), max(0, py), min(W, px + 440), min(H, py + 440)
        if ax1 > ax0 and ay1 > ay0:
            sil[ay0:ay1, ax0:ax1] |= img[ay0 - py:ay1 - py, ax0 - px:ax1 - px, 3] > 0
    sel = sil & near_sel
    view[sel] = (view[sel] * 0.55).astype(np.uint8)


def approach_track(measured, lead=18):
    """Spread each contact correction over `lead` frames, so a fighter moves INTO a hit instead of being pulled."""
    keys = sorted(measured.items())

    def at(f):
        ease_ = lambda u: u * u * (3 - 2 * u)
        zero = np.zeros(2)
        if not keys:
            return zero
        if f < keys[0][0]:
            u = (f - (keys[0][0] - lead)) / lead
            return keys[0][1] * ease_(u) if u > 0 else zero
        for (a, va), (b, vb) in zip(keys, keys[1:]):
            if a <= f < b:
                if b - a <= 2 * lead:
                    return va + (vb - va) * ease_((f - a) / (b - a))
                if f < a + lead:
                    return va * (1 - ease_((f - a) / lead))
                return vb * ease_((f - (b - lead)) / lead) if f > b - lead else zero
        a, va = keys[-1]
        return va * (1 - ease_((f - a) / lead)) if f < a + lead else zero
    return at


def shadow(view, x, y, w, x0, y0):
    H, W = view.shape[:2]
    if w < 6:
        return
    m = np.zeros((H, W), np.uint8)
    cv2.ellipse(m, (int(x - x0), int(y - y0)), (int(w), max(2, int(w * .14))), 0, 0, 360, 255, -1, cv2.LINE_8)
    yy, xx = np.mgrid[0:H, 0:W]
    sel = (m > 0) & (BAYER[(yy + int(y0)) & 3, (xx + int(x0)) & 3] < 13)
    view[sel] = (view[sel] * 0.45).astype(np.uint8)


def run(preview=None, write=False, outdir=None, track=None, measure=None):
    random.seed(3)
    world = World(11, landmarks=((250, 36, 122), (440, 40, 105), (640, 34, 128), (962, 46, 118), (1180, 44, 126)))
    # Scene 1 aftermath: the hole Beru was driven through + rubble pile at its base
    world.smash(396, 500, instant=True)
    tower = next(b for b in world.buildings if b['x'] == 962)
    tower['hold'] = True                  # stays standing until the wall-slam beat crashes into it
    rr = random.Random(2)
    for _ in range(140):
        world.rubble(rr.randint(396, 520), rr.randint(508, 534), rr)
    for _ in range(18):
        x, y, w, h = rr.randint(400, 510), rr.randint(500, 521), rr.randint(2, 6), rr.randint(2, 4)
        cv2.rectangle(world.near, (x, y), (x + w, y + h), rr.choice([(80, 76, 104, 255), (52, 48, 78, 255), (100, 96, 126, 255)]), -1)
    fx = FX(world, 5)
    dlg = build_dialogue()
    c = Ctx()
    c.world, c.fx = world, fx
    c.anim = {'B': Animator('B', 1), 'M': Animator('M', 2)}
    c.wing = []
    c.lift, c.vis = 0.0, []
    c.camx = []                            # camera centre per output frame, for stereo panning
    # aim every tail strike at where Beru's body is keyed to be on the contact frame
    for s in SNAPS:
        if s['tp'] == 'tail':
            pb_c, pm_c = dict(BT.at(s['t1'])), dict(MT.at(s['t1']))
            for P_ in (pb_c, pm_c):
                if P_['g'] < 0.5:
                    P_['y'] = GROUND - (GROUND - P_['y']) * 0.82
            rb_c, ob_c = solve_root(pb_c, beru_fk, beru_ground_y)
            rm_c, om_c = solve_root(pm_c, meruem_fk, meruem_ground_y)
            d = (rb_c + ob_c['chest']) - (rm_c + om_c['tail'][0])
            theta = math.degrees(math.atan2(d[1], d[0] * pm_c['f']))
            c.anim['M'].strikes.append((s['t1'], theta))
            c.tail_report = getattr(c, 'tail_report', []) + [(s['t1'], round(theta), round(float(np.hypot(*d))), pm_c['f'])]
    tip_prev, whoosh_at = None, -99
    c.rb = c.rm = c.ob = c.om = None
    c.shake, c.flash, c.inv, c.focus = 0, {'B': -1, 'M': -1}, set(), (BX0 + 22, 428)
    c.severed, c.boom, c.flash_full, c.poison_hit = None, None, -99, None
    c.f = 0
    cam_f = np.array([620.0, 380.0])
    hist = []
    cache = None
    prev = dict(B=None, M=None)
    procs = []
    if write:
        for name in ('text', 'notext'):
            procs.append(subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-',
                                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                                           os.path.join(outdir, 'scene02_%s_silent.mp4' % name)], stdin=subprocess.PIPE))
    rng = random.Random(9)
    for out_i, (f, is_hs) in enumerate(PLAN):
        c.out_i, c.f = out_i, f
        if not is_hs:
            pb, pm = eval_pose(c, f)
            c.rb = c.rm = None
            # velocities for secondary motion
            calm = f < 117 or 282 <= f < 322 or 548 <= f < 626
            aB, aM = c.anim['B'], c.anim['M']
            for who, P_, an in (('B', pb, aB), ('M', pm, aM)):
                an.tight = any(s['who'] == who and s['t0'] <= f <= s['t1'] for s in SNAPS)
                if track:
                    off = track[who](f)
                    P_['x'] += float(off[0])             # before foot planting, so grounded fighters STEP there
                    if P_['g'] < 0.5:
                        P_['y'] += float(off[1])
            if 280 <= f < 306 or 428 <= f < 470:
                pb['down'] = True
            pb = aB.apply(pb, f, aM.head_prev, calm)
            pm = aM.apply(pm, f, aB.head_prev, calm)
            c.pose = {'B': pb, 'M': pm}
            rb, ob = solve_root(pb, beru_fk, beru_ground_y)
            rm, om = solve_root(pm, meruem_fk, meruem_ground_y)
            aM.secondary(pm, rm, om, f)
            om = meruem_fk(pm)
            c.ob, c.om = ob, om
            raw = {'B': rb.copy(), 'M': rm.copy()}
            rb, rm = apply_snaps(c, f, rb, rm, pb, pm)
            if measure is not None:
                for s in SNAPS:
                    if f in (s['t1'], s['t2']):
                        measure[s['who']][f] = (rb if s['who'] == 'B' else rm) - raw[s['who']]
            aB.secondary(pb, rb, ob, f)
            for k, r in (('B', rb), ('M', rm)):
                pv = prev[k]
                v = (r - pv) if pv is not None else np.zeros(2)
                (pb if k == 'B' else pm)['vx'] = float(v[0]); (pb if k == 'B' else pm)['vy'] = float(v[1])
                prev[k] = r
            c.rb, c.rm, c.ob, c.om = rb, rm, ob, om
            c.pb, c.pm = pb, pm
            # footfalls: dust, grit, a small shake and a thud, each tied to the foot that landed
            for key, an, weight in (('B', aB, 0.8), ('M', aM, 1.0)):
                for fx_x, strength in an.footfalls:
                    fx.dust(fx_x, GROUND + 4, n=2 + int(3 * strength), r0=3, r1=11, spread=13, life=(12, 22))
                    fx.debris(fx_x, GROUND + 2, int(3 * strength), spread=180, speed=(0.8, 2.2))
                    world.smash(fx_x - 5, fx_x + 5, 'fg') if strength > 0.9 and f < 60 else None
                    c.shake = max(c.shake, 1.4 * strength * weight)
                    fx.cue(out_i, 'step', fx_x, vol=strength * weight)
            if pb['g'] < 0.5:
                c.wing.append((out_i, float(rb[0]), float(np.hypot(pb.get('vx', 0), pb.get('vy', 0)))))
            tip = rm + om['tail'][-1]
            if tip_prev is not None and np.hypot(*(tip - tip_prev)) > 17 and f - whoosh_at > 10:
                fx.cue(out_i, 'tailwhoosh', tip[0])
                whoosh_at = f
            tip_prev = tip
            # a thrown body brings down whatever it ploughs into
            if pb['mouth'] > 0.5 and np.hypot(pb.get('vx', 0), pb.get('vy', 0)) > 7:
                if world.smash(rb[0] - 16, rb[0] + 16, y=rb[1]):
                    fx.cue(out_i, 'crumble', rb[0])
                    c.shake = max(c.shake, 5)
            world.step_destruction(fx)
            # sprites
            spB, ob2 = render_beru(pb); draw_wounds(spB.img, ob2, WB, f, BLOOD_B)
            spM, om2 = render_meruem(pm); draw_wounds(spM.img, om2, WM, f, BLOOD_M)
            c.ob, c.om = ob2, om2
            speed = float(np.hypot(*(prev_beru_root_delta(hist, rb))))
            hist.append((spB.img.copy(), rb.copy()))
            hist = hist[-8:]
            # events (positions already snapped)
            if f >= 62:
                sf = getattr(c, 'snap_focus', None)
                c.focus = (float(sf[0]), float(sf[1])) if sf is not None else (float(cam_f[0]), float(cam_f[1]))
            for fn in EV.get(f, []):
                fn(c)
            # continuous emitters ------------------------------------------------------------
            if f >= 458 and pb['sevA']:
                stump = rb + ob2['el_a']
                if f < 490:
                    fx.blood(stump[0], stump[1], max(0, 5 - (f - 458) // 7), BLOOD_B, dirx=-1, spread=60, speed=(1.5, 4.5), up=.5)
                if f % 3 == 0:
                    fx.dust(stump[0], stump[1], n=1, r0=3, r1=10, col=(112, 72, 196), life=(14, 24), rise=.6, spread=3)
            for wl, who_o, cols, rt in ((WB, ob2, BLOOD_B, rb), (WM, om2, BLOOD_M, rm)):
                A = anchors(who_o)
                for w in wl:
                    age = f - w['t0']
                    if 0 < age < 260 and w['kind'] in ('slash', 'cut', 'puncture') and rng.random() < 0.11:
                        p0, p1 = A[w['part']]
                        q = p0 + (p1 - p0) * w.get('u', .5) - np.array([220, 220]) + rt
                        fx.blood(q[0], q[1] + 3, 1, cols, spread=10, speed=(0.1, 0.7), up=0, stick=True, size=(1, 1))
            if speed > 13:
                fx.lines(rb[0], rb[1], 1 if pb['f'] == 1 else -1, n=3, length=(30, 80), life=3, spread=46)
                if rb[1] > GROUND - 120 and speed > 9:
                    fx.dust(rb[0], GROUND + 4, n=1, r0=4, r1=12, spread=10)
            # severed arm prop physics
            if c.severed is not None:
                s = c.severed
                if not s['landed']:
                    s['vel'][1] += 0.5; s['pos'] += s['vel']; s['rot'] += s['rotv']
                    if s['pos'][1] >= GROUND + 4:
                        s['pos'][1] = GROUND + 8; s['landed'] = True; s['rot'] = 8.0; s['t_land'] = f
                        world.pool(s['pos'][0], BLOOD_B, 9)
                        fx.dust(s['pos'][0], GROUND + 6, n=4, r0=3, r1=10, spread=8)
                        fx.cue(out_i, 'thud', s['pos'][0])
                elif f % 5 == 0 and f < s['t_land'] + 60:
                    fx.blood(s['pos'][0], s['pos'][1], 1, BLOOD_B, spread=40, speed=(0.3, 1), stick=True, size=(1, 1))
            fx.step()
            if f < 62 and f % 7 == 3:
                fx.debris(rng.randint(420, 480), 440, 2, spread=30, speed=(0.2, 1.2))
                fx.dust(rng.randint(430, 470), 470, n=1, r0=3, r1=9, life=(16, 26), spread=10)
            cache = (spB.img, spM.img)
            # camera follow target
            tx = (rb[0] + rm[0]) / 2.0
            ty = clamp(0.55 * min(rb[1], rm[1]) + 0.45 * max(rb[1], rm[1]) + 14, 268, 380)
            cam_f += (np.array([tx, ty]) - cam_f) * 0.2
            c.sp = (spB.img, spM.img)
            c.pose_f = pb['f']
        # ------------------------------------------------------------------ render the output frame
        cv = CT.at(f)
        z, fo = cv['z'], cv['fo']
        cx = (1 - fo) * cam_f[0] + fo * c.focus[0]
        cy = (1 - fo) * cam_f[1] + fo * c.focus[1]
        vw = int(round(640 / z)); vh = int(round(360 / z))
        vw -= vw % 2; vh = int(round(vw * 9 / 16))
        amp = c.shake if (c.shake > 0.5) else 0
        sx = rng.randint(-int(amp), int(amp)) if amp else 0
        sy = rng.randint(-int(amp), int(amp)) if amp else 0
        c.shake *= 0.74
        cy = max(cy, 262)
        highest = min(c.rb[1], c.rm[1]) - 112                    # top of the higher fighter's body
        y0f = max(cy - vh / 2, min(highest, 468 - vh))             # keep rooftops in frame when they fit
        # never crop a fighter vertically: lift (and if needed widen) the shot, leaving room for the dialogue box
        head = 68 if any(it['start'] - 4 <= out_i < it['end'] for it in dlg.items) else 8   # screen px at 360p
        pts = [np.array([r + o[k] for k in ('hc', 'chest', 'hip')]) for r, o in ((c.rb, c.ob), (c.rm, c.om))]
        left = cx - vw / 2
        seen = [p for p in pts if left < p[2, 0] < left + vw]
        lift = 0.0
        if seen:
            top = min(p[:, 1].min() for p in seen) - 20
            bot = max(p[:, 1].max() for p in seen) + 14
            fit = (bot - top) / (354.0 - head) * 360          # view height needed for both
            if fit > vh:
                vh = min(int(math.ceil(fit)), WH); vw = int(round(vh * 16 / 9)); vw -= vw % 2; vh = int(round(vw * 9 / 16))
            hi = top - head * vh / 360.0                      # camera top must be at or above this
            lo = bot - vh * 354 / 360.0                       # and at or below this
            lift = max(min(y0f, hi), lo) - y0f
        c.lift += (lift - c.lift) * (0.6 if abs(lift) > abs(c.lift) else 0.18)
        y0f += c.lift
        x0 = int(clamp(cx - vw / 2 + sx, 0, WW - vw)); y0 = int(clamp(y0f + sy, -SKY_UP, WH - vh))
        view = world.compose(x0, y0, vw, vh)
        box_h = 68 if head > 8 else 0
        c.vis.append([bool(((p[:, 0] >= x0) & (p[:, 0] < x0 + vw) & (p[:, 1] >= y0 + box_h * vh / 360.0) & (p[:, 1] < y0 + vh)).all()) for p in pts]
                     + [bool(x0 <= p[2, 0] < x0 + vw) for p in pts])
        c.camx.append((x0 + vw / 2.0, vw))
        rb, rm = c.rb, c.rm
        # shadows
        for r, o, P in ((rb, c.ob, c.pb), (rm, c.om, c.pm)):
            low = r[1] + max(o['an_a'][1], o['an_b'][1])
            h = max(0.0, GROUND - low)
            shadow(view, r[0], GROUND + 9, 52 * (1 - min(h, 240) / 300.0), x0, y0)
        cast_shadows(view, world.near_sel, ((c.sp[0], rb), (c.sp[1], rm)), x0, y0)
        fx.draw(view, x0, y0)
        # afterimages (Beru, when moving fast)
        spd = float(np.hypot(*prev_beru_root_delta(hist, rb)))
        if spd > 13 and len(hist) > 6:
            for k, lv in ((6, .10), (4, .18), (2, .30)):
                blit(view, hist[-k][0], hist[-k][1], x0, y0, ghost=((176, 128, 255), lv))
        sp_b, sp_m = c.sp
        blit(view, sp_m, rm, x0, y0, flash=0.45 if out_i <= c.flash['M'] else 0.0)
        lock = any(a <= f <= b for a, b in LOCKS)
        blit(view, sp_b, rb, x0, y0, flash=0.45 if out_i <= c.flash['B'] else 0.0, outline=((140, 255, 190), .55) if lock else None)
        world.compose_fg(view, x0, y0)
        # severed forearm (drawn over the rooftops so it stays readable)
        if c.severed is not None:
            s = c.severed
            Pp = B(f=1, rot=s['rot'], ua_a=0, fa_a=-10, ca_a=0.5 + (0.4 * math.sin(f * .7) if s['landed'] else 0.2))
            ptp, op = render_beru(Pp, parts={'foreA'})
            blit(view, ptp.img, s['pos'] - op['el_a'], x0, y0)
        # Photon (aura-particle sensing): motes around Meruem, expanding ripples, never a projectile
        ph = PHOTON.at(f)
        if ph > 0.05 and not is_hs or (is_hs and ph > 0.05):
            ch = rm + c.om['chest']
            n = int(10 + 26 * ph)
            for i in range(n):
                a = i * 2.399 + f * (0.045 + 0.02 * (i % 3))
                rad = 26 + (i * 13 % 34) * (0.8 + 0.2 * math.sin(f * .1 + i))
                px_, py_ = ch[0] + math.cos(a) * rad * 1.15, ch[1] + math.sin(a) * rad * .9
                col = [(150, 255, 190), (190, 150, 255), (255, 255, 255)][i % 3]
                xx_, yy_ = int(px_ - x0), int(py_ - y0)
                if 0 <= xx_ < vw - 1 and 0 <= yy_ < vh - 1:
                    near_b = np.hypot(px_ - rb[0], py_ - rb[1]) < 70
                    view[yy_, xx_] = (255, 255, 255) if near_b else col
                    if near_b:
                        view[yy_, xx_ + 1] = col
            if f % 18 == 0 and not is_hs and ph > .3:
                fx.ring(ch[0], ch[1], r1=58, life=14, col=(130, 235, 175), th=1, ell=0.85)
        # Rage Blast: a compressed aura sphere (NOT a beam). Charge f566-640, then a detonation at the palm.
        if 566 <= f < 640:
            p = rm + c.om['hd_b'] + np.array([-9.0, -2.0])
            u = (f - 566) / 74.0
            r = 2 + 15 * u ** 0.8
            if not is_hs:
                for _ in range(2):
                    a = rng.uniform(0, 6.283); r0_ = rng.uniform(46, 64)
                    fx.parts.append(dict(k='spark', x=p[0] + math.cos(a) * r0_, y=p[1] + math.sin(a) * r0_, vx=-math.cos(a) * r0_ / 9, vy=-math.sin(a) * r0_ / 9, g=0,
                                         life=9, age=0, col=rng.choice([(150, 255, 190), (190, 150, 255), (255, 255, 255)]), sz=1, stick=False, cols=None))
            FX._dcircle(view, p[0] - x0, p[1] - y0, r * 1.9, (150, 120, 255), .3)
            FX._dcircle(view, p[0] - x0, p[1] - y0, r * 1.4, (110, 255, 170), .55)
            cv2.circle(view, (int(p[0] - x0), int(p[1] - y0)), int(r), (235, 255, 240), -1, cv2.LINE_8)
            cv2.circle(view, (int(p[0] - x0), int(p[1] - y0)), int(r * .55), (255, 255, 255), -1, cv2.LINE_8)
            if f == 566:
                fx.cue(out_i, 'charge', p[0])
        if c.boom is not None:
            bx, by, bf = c.boom
            u = clamp((f - bf) / 12.0, 0, 1)
            r = 14 + 74 * (1 - (1 - u) ** 2)
            fade = clamp((f - bf - 8) / 26.0, 0, 0.55)
            cvp = (int(bx - x0), int(by - y0))
            FX._dcircle(view, cvp[0], cvp[1], r * 1.25, (170, 130, 255), 0.45 - fade * .5)
            FX._dcircle(view, cvp[0], cvp[1], r * 1.05, (110, 255, 170), 0.75 - fade * .7)
            cv2.circle(view, cvp, int(r * .78), (232, 255, 240) if fade < .3 else (190, 235, 210), -1 if fade < .35 else 2, cv2.LINE_8)
            if fade < .35:
                cv2.circle(view, cvp, int(r * .5), (255, 255, 255), -1, cv2.LINE_8)
        # white flash on the detonation
        if c.flash_full >= 0 and 0 <= out_i - c.flash_full < 12:
            a = 1.0 - (out_i - c.flash_full) / 12.0
            view[:] = (view * (1 - a * .9) + 255 * a * .9).astype(np.uint8)
        # impact-frame invert
        if out_i in c.inv:
            view = 255 - view
        frame = cv2.resize(view, (1920, 1080), interpolation=cv2.INTER_NEAREST)
        key = np.zeros((360, 640, 3), np.uint8); key[:] = (255, 0, 255)
        box = dlg.draw(out_i, key.copy())
        frame_t = frame
        if box is not None and (box != key).any():
            big = cv2.resize(box, (1920, 1080), interpolation=cv2.INTER_NEAREST)
            m = (big != (255, 0, 255)).any(axis=2)
            frame_t = frame.copy()
            frame_t[m] = big[m]
        if preview is not None and out_i in preview:
            Image.fromarray(frame_t).resize((640, 360), Image.NEAREST).save(os.path.join(outdir, 'prev_%04d.png' % out_i))
        if write:
            procs[0].stdin.write(frame_t.tobytes())
            procs[1].stdin.write(frame.tobytes())
        if preview is not None and out_i >= max(preview):
            break
    for p in procs:
        p.stdin.close(); p.wait()
    return c


def measure_contacts(passes=4, verbose=False):
    """Simulate repeatedly, accumulating how far each contact still is from touching (hits depend on each other)."""
    total = {'B': {}, 'M': {}}
    track = None
    for i in range(passes):
        m = {'B': {}, 'M': {}}
        run(preview={TOTAL - 1}, outdir=os.environ.get('SCRATCH', '/tmp'), measure=m, track=track)
        for who in m:
            for f_, d in m[who].items():
                total[who][f_] = total[who].get(f_, 0) + d
        if verbose:
            print('pass', i + 1, {(w, f_): int(np.hypot(*d)) for w in m for f_, d in sorted(m[w].items()) if np.hypot(*d) > 3})
        track = {k: approach_track(v) for k, v in total.items()}
    return track


def prev_beru_root_delta(hist, rb):
    if len(hist) < 2:
        return np.zeros(2)
    return hist[-1][1] - hist[-2][1]


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'preview'
    od = sys.argv[3] if len(sys.argv) > 3 else os.environ.get('SCRATCH', '/tmp')
    if mode == 'preview':
        fr = set(FIRST_OUT[int(x)] for x in sys.argv[2].split(','))   # arguments are SIM frames
        run(preview=fr, outdir=od, track=measure_contacts())
    else:
        os.makedirs(os.path.join(OUT, 'render'), exist_ok=True)
        os.makedirs(os.path.join(OUT, 'audio'), exist_ok=True)
        c = run(write=True, outdir=os.path.join(OUT, 'render'), track=measure_contacts())
        json.dump(c.wing, open(os.path.join(OUT, 'audio', 'wing.json'), 'w'))
        json.dump(c.camx, open(os.path.join(OUT, 'audio', 'camx.json'), 'w'))
        json.dump([dict(frame=a, name=b, x=(None if x is None else float(x)), vol=v) for (a, b, x, v) in c.fx.cues], open(os.path.join(OUT, 'audio', 'cues.json'), 'w'), indent=1)
        print('rendered', len(PLAN), 'frames; cues', len(c.fx.cues))
