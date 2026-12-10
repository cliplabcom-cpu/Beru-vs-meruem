"""
posebook.py - the v3 pose library shared by Scene 1 and Scene 2 (one source of truth, so both scenes pose the
characters identically). Angles are rig angles in the fighter's own facing frame: 0 forward, 90 down, -90 up.
Extends the poses proven in tests21.py; nothing here changes the rig, animator or scale.
"""
import sys
sys.dont_write_bytecode = True
from tests21 import B_STAND, M_STAND, pick, track, LEGS, ARMS, BODY

# ------------------------------------------------------------------ Beru
BP = dict(
    stand=dict(B_STAND),
    guard=dict(ta=-76, ha=-78, ua_a=44, fa_a=-48, ua_b=66, fa_b=-34, th_a=56, sh_a=108, th_b=94, sh_b=112),
    ready=dict(ta=-72, ha=-76, ua_a=36, fa_a=-62, ua_b=58, fa_b=-44, th_a=50, sh_a=112, th_b=98, sh_b=116, ca_a=0.6, ca_b=0.6),
    fall=dict(ta=-88, ha=-86, ua_a=-118, fa_a=-98, ua_b=-100, fa_b=-84, th_a=98, sh_a=108, th_b=106, sh_b=118, ft_a=44, ft_b=52),
    brake=dict(ta=-98, ha=-84, ua_a=22, fa_a=-28, ua_b=150, fa_b=120, th_a=62, sh_a=100, th_b=84, sh_b=108, ft_a=30, ft_b=36),
    reach=dict(ta=-86, ha=-80, ua_a=40, fa_a=0, ua_b=130, fa_b=100, th_a=56, sh_a=104, th_b=84, sh_b=108, ft_a=10, ft_b=12),
    deep=dict(ta=-48, ha=-66, th_a=22, sh_a=134, th_b=52, sh_b=142, ua_a=66, fa_a=72, ua_b=140, fa_b=118, ft_a=6, ft_b=8),
    crouch=dict(ta=-58, ha=-72, th_a=32, sh_a=128, th_b=58, sh_b=134, ua_a=112, fa_a=86, ua_b=128, fa_b=104),
    flare=dict(ta=-98, ha=-84, th_a=50, sh_a=116, th_b=74, sh_b=128, ua_a=26, fa_a=-30, ua_b=150, fa_b=120),
    wind=dict(ta=-56, ha=-74, th_a=34, sh_a=126, th_b=64, sh_b=134, ua_a=152, fa_a=118, ua_b=40, fa_b=-20, ca_a=1.0),
    lunge=dict(ta=-52, ha=-74, th_a=44, sh_a=104, th_b=140, sh_b=156, ua_a=-6, fa_a=-8, ua_b=140, fa_b=116, ft_b=50, ca_a=1.0),
    rebound=dict(ta=-86, ha=-84, th_a=50, sh_a=108, th_b=100, sh_b=116, ua_a=-46, fa_a=-80, ua_b=92, fa_b=30),
    dash=dict(ta=-52, ha=-72, th_a=104, sh_a=140, th_b=118, sh_b=154, ua_a=108, fa_a=70, ua_b=124, fa_b=92, ft_a=40, ft_b=48),
    jab=dict(ta=-66, ha=-80, ua_a=-4, fa_a=-6, ua_b=100, fa_b=70, th_a=44, sh_a=104, th_b=112, sh_b=124, ca_a=1.0),
    jabB=dict(ta=-70, ha=-80, ua_b=-4, fa_b=-8, ua_a=96, fa_a=60, th_a=76, sh_a=116, th_b=48, sh_b=106, ca_b=1.0),
    swipe=dict(ta=-60, ha=-76, ua_a=-70, fa_a=-20, ua_b=110, fa_b=84, th_a=40, sh_a=108, th_b=104, sh_b=120, ca_a=1.0),
    kick=dict(ta=-118, ha=-98, th_a=-14, sh_a=4, ft_a=-4, th_b=74, sh_b=126, ft_b=40, ua_a=-46, fa_a=-76, ua_b=150, fa_b=132),
    struck=dict(ta=-114, ha=-62, th_a=42, sh_a=96, th_b=76, sh_b=122, ua_a=18, fa_a=-14, ua_b=34, fa_b=8, mouth=1.0),
    fold=dict(ta=-102, ha=-100, th_a=34, sh_a=120, th_b=66, sh_b=140, ua_a=58, fa_a=36, ua_b=92, fa_b=70, mouth=1.0),
    low=dict(ta=-54, ha=-66, th_a=30, sh_a=124, th_b=70, sh_b=136, ua_a=72, fa_a=40, ua_b=108, fa_b=96, mouth=0.0),
    cross=dict(ta=-94, ha=-90, ua_a=14, fa_a=-132, ua_b=26, fa_b=-150, ca_a=0.2, ca_b=0.2, th_a=60, sh_a=104, th_b=96, sh_b=108),
    slam=dict(ta=-112, ha=-104, ua_a=60, fa_a=30, ua_b=80, fa_b=40, th_a=64, sh_a=100, th_b=92, sh_b=114, mouth=1.0),
    slump=dict(ta=-66, ha=-52, ua_a=82, fa_a=70, ua_b=96, fa_b=84, th_a=20, sh_a=130, th_b=36, sh_b=140, mouth=0.0),
    one=dict(ta=-64, ha=-62, ua_b=44, fa_b=-60, th_a=50, sh_a=112, th_b=90, sh_b=114),
)
BP['hurt_hi'] = BP['struck']

# ------------------------------------------------------------------ Meruem
MP = dict(
    stand=dict(M_STAND),
    guard=dict(ta=-94, ha=-92, ua_a=34, fa_a=-62, ua_b=70, fa_b=-30, th_a=66, sh_a=100, th_b=112, sh_b=96),
    block=dict(ta=-94, ha=-92, ua_a=34, fa_a=-62, ua_b=70, fa_b=-30, th_a=66, sh_a=100, th_b=112, sh_b=96),
    give=dict(ta=-100, ha=-96, ua_a=46, fa_a=-72, ua_b=70, fa_b=-30, th_a=58, sh_a=108, th_b=112, sh_b=96),
    leanback=dict(ta=-116, ha=-104, ua_a=30, fa_a=-50, ua_b=64, fa_b=-26, th_a=60, sh_a=104, th_b=108, sh_b=100),
    duck=dict(ta=-52, ha=-70, ua_a=40, fa_a=-50, ua_b=74, fa_b=-24, th_a=34, sh_a=126, th_b=58, sh_b=134),
    coil=dict(ta=-110, ha=-84, th_a=70, sh_a=104, th_b=108, sh_b=98, ua_a=54, fa_a=34, ua_b=128, fa_b=96),
    whip=dict(ta=-60, ha=-96, th_a=64, sh_a=102, th_b=112, sh_b=96, ua_a=124, fa_a=96, ua_b=62, fa_b=40),
    parryA=dict(ta=-92, ha=-92, ua_a=-2, fa_a=-24, ua_b=74, fa_b=-26, th_a=64, sh_a=100, th_b=112, sh_b=96),
    parryB=dict(ta=-92, ha=-92, ua_a=62, fa_a=-34, ua_b=-6, fa_b=-30, th_a=64, sh_a=100, th_b=112, sh_b=96),
    catch=dict(ta=-96, ha=-92, ua_a=-8, fa_a=-12, ua_b=60, fa_b=-30, th_a=62, sh_a=104, th_b=112, sh_b=96),
    knee=dict(ta=-100, ha=-94, ua_a=-6, fa_a=-12, ua_b=70, fa_b=-36, th_a=-30, sh_a=64, ft_a=30, th_b=96, sh_b=98),
    load=dict(ta=-98, ha=-90, ua_a=138, fa_a=36, ua_b=48, fa_b=-26, th_a=70, sh_a=100, th_b=110, sh_b=100, shr_a=-4.0, pro_a=-3.0),
    backhand=dict(ta=-70, ha=-84, ua_a=2, fa_a=-4, ua_b=128, fa_b=64, th_a=52, sh_a=104, th_b=122, sh_b=118, shr_a=2.0, pro_a=6.0),
    charge=dict(ta=-94, ha=-92, ua_a=-14, fa_a=-24, ua_b=36, fa_b=-36, th_a=70, sh_a=100, th_b=112, sh_b=94, ca_a=0.1),
    blast=dict(ta=-90, ha=-92, ua_a=-6, fa_a=-4, ua_b=14, fa_b=-6, th_a=76, sh_a=100, th_b=116, sh_b=96, ca_a=0.0),
    brace=dict(ta=-102, ha=-94, ua_a=30, fa_a=-70, ua_b=60, fa_b=-20, th_a=84, sh_a=104, th_b=104, sh_b=84),
    skid=dict(ta=-104, ha=-96, ua_a=40, fa_a=-66, ua_b=64, fa_b=-26, th_a=40, sh_a=96, th_b=96, sh_b=108),
    pity=dict(ta=-90, ha=-86, ua_a=80, fa_a=58, ua_b=40, fa_b=-8, th_a=80, sh_a=94, th_b=100, sh_b=90),
    walk=dict(M_STAND, ta=-91, ha=-90),
)

# ------------------------------------------------------------------ aura colours (outline halos around the sprite)
AURA_RAGE = ((120, 24, 70), (214, 56, 110), (255, 150, 170))        # Scene 1: red / violet
AURA_DASH = ((90, 30, 120), (170, 70, 200), (236, 180, 255))
AURA_MERUEM = ((50, 140, 110), (120, 120, 220), (190, 255, 210))
