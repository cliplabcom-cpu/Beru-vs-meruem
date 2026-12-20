"""
The five v2.1 approval tests (silent). Not scene footage.
  python3 tests21.py OUTDIR [T1 T3 ...]
"""
import json, os, sys
sys.dont_write_bytecode = True
from stage21 import Shot, Track, STANCE, render_shot, FPS


def track(who, start, keys):
    return Track(dict(STANCE[who], **start), keys)


def keys_from(base_pose, frame, names, ease='io'):
    return (frame, {n: base_pose[n] for n in names}, ease)


# ---- standing poses (rig angles: 0 = forward, 90 = down, -90 = up, in the fighter's own facing frame)
B_STAND = dict(ta=-80, ha=-80, ua_a=62, fa_a=-5, ua_b=82, fa_b=15, th_a=66, sh_a=108, th_b=96, sh_b=104, ft_a=8, ft_b=10)
M_STAND = dict(ta=-89, ha=-91, ua_a=80, fa_a=58, ua_b=104, fa_b=82, th_a=80, sh_a=94, th_b=100, sh_b=90, ft_a=4, ft_b=2)
LEGS = ('th_a', 'sh_a', 'th_b', 'sh_b')
ARMS = ('ua_a', 'fa_a', 'ua_b', 'fa_b')
BODY = ('ta', 'ha') + ARMS + LEGS + ('ft_a', 'ft_b')


def pick(pose, names=BODY):
    return {n: pose[n] for n in names}


def t1_scale():
    b = track('B', dict(B_STAND, xm=10.7, face=1), [(30, {'ca_a': 0.4}), (44, {'ca_a': 1.0, 'ha': -72}), (64, {'ca_a': 0.3, 'ha': -80})])
    mm = track('M', dict(M_STAND, xm=13.9, face=-1), [(18, {'xm': 13.9}), (54, {'xm': 12.9}, 'io')])
    return Shot('T1_scale', 84, {'M': mm, 'B': b}, [(0, 2, 'fix', (10.5, 0.9)), (46, 3, 'fix', (11.2, 0.7))], props=((5.0,), ()))


def t2_flight():
    crouch = dict(ta=-58, ha=-72, th_a=32, sh_a=128, th_b=58, sh_b=134, ua_a=112, fa_a=86, ua_b=128, fa_b=104)
    push = dict(ta=-76, ha=-84, th_a=86, sh_a=94, th_b=100, sh_b=104, ua_a=130, fa_a=110, ua_b=140, fa_b=122)
    cruise = dict(ta=-62, ha=-74, th_a=104, sh_a=140, th_b=118, sh_b=154, ua_a=108, fa_a=70, ua_b=124, fa_b=92, ft_a=40, ft_b=48)
    flare = dict(ta=-98, ha=-84, th_a=50, sh_a=116, th_b=74, sh_b=128, ua_a=26, fa_a=-30, ua_b=150, fa_b=120)
    dive = dict(ta=-66, ha=-84, th_a=116, sh_a=132, th_b=130, sh_b=150, ua_a=20, fa_a=6, ua_b=42, fa_b=20, ft_a=40, ft_b=50)
    reach = dict(ta=-86, ha=-80, th_a=56, sh_a=104, th_b=84, sh_b=108, ua_a=40, fa_a=0, ua_b=130, fa_b=100, ft_a=10, ft_b=12)
    deep = dict(ta=-48, ha=-66, th_a=22, sh_a=134, th_b=52, sh_b=142, ua_a=66, fa_a=72, ua_b=140, fa_b=118, ft_a=6, ft_b=8)
    b = track('B', dict(B_STAND, xm=8.0, face=1), [
        (10, dict(pick(B_STAND), xm=8.0, wopen=0.0)), (22, dict(pick(B_STAND, ('ua_b',)), **crouch)), (24, {'wopen': 1.0}),
        (27, dict(crouch, g=1, alt=0.8, xm=8.0)),
        (31, dict(push, g=0, alt=1.5, xm=8.25), 'ain'),
        (44, dict(cruise, alt=3.0, xm=9.8, rot=18, fly=0.5, ft_a=40), 'lin'),
        (66, dict(cruise, alt=4.3, xm=14.6, rot=30, fly=1.0), 'ain'),
        (68, {'brake': 0.0, 'face': 1.0}),
        (80, dict(flare, alt=4.7, xm=17.4, rot=-14, fly=0.0, brake=1.0), 'out'),
        (85, {'face': 1.0}), (90, {'face': -1.0}, 'lin'),
        (94, dict(flare, alt=4.8, xm=17.5, rot=0, brake=0.2), 'io'),
        (104, dict(dive, alt=4.1, xm=16.2, rot=46, fly=1.0, brake=0.0), 'ain'),
        (116, dict(dive, alt=1.7, xm=12.9, rot=52), 'lin'),
        (122, dict(reach, alt=0.95, xm=11.9, rot=0, fly=0.0, brake=1.0, g=0), 'out'),
        (124, dict(reach, g=1, xm=11.75), 'lin'),
        (129, dict(deep, xm=11.6, brake=0.0), 'out'),
        (134, {'wopen': 1.0}),
        (150, dict(pick(B_STAND), xm=11.6), 'io'), (150, {'wopen': 0.0}),
    ])
    return Shot('T2_beru_flight', 164, {'B': b}, [(0, 3, 'follow', (('B',), 0.7)), (30, 2, 'follow', (('B',), 0.8)), (114, 3, 'follow', (('B',), 0.7))],
                landings=[(124, 'B', 1.0)], props=((3.2, 18.2), ()))


def hit_b(at, back_to, from_x):
    """Beru struck in the chest: torso thrown back, head whips, arms trail, knees give, slides, recovers"""
    struck = dict(ta=-114, ha=-62, th_a=42, sh_a=96, th_b=76, sh_b=122, ua_a=18, fa_a=-14, ua_b=34, fa_b=8, mouth=1.0)
    fold = dict(ta=-102, ha=-100, th_a=34, sh_a=120, th_b=66, sh_b=140, ua_a=58, fa_a=36, ua_b=92, fa_b=70, mouth=1.0)
    low = dict(ta=-54, ha=-66, th_a=30, sh_a=124, th_b=70, sh_b=136, ua_a=72, fa_a=40, ua_b=108, fa_b=96, mouth=0.0)
    return [(at, {'xm': from_x, 'mouth': 0.0}), (at + 3, struck, 'out'), (at + 10, dict(fold, xm=back_to), 'out'),
            (at + 18, dict(low), 'io'), (at + 36, dict(pick(B_STAND), mouth=0.0), 'io')]


def t3_tail():
    guard = dict(ta=-76, ha=-78, ua_a=44, fa_a=-48, ua_b=66, fa_b=-34, th_a=56, sh_a=108, th_b=94, sh_b=112)
    coil = dict(ta=-110, ha=-84, th_a=70, sh_a=104, th_b=108, sh_b=98, ua_a=54, fa_a=34, ua_b=128, fa_b=96)
    whip = dict(ta=-60, ha=-96, th_a=64, sh_a=102, th_b=112, sh_b=96, ua_a=124, fa_a=96, ua_b=62, fa_b=40)
    t = 44
    mm = track('M', dict(M_STAND, xm=12.4, face=-1), [
        (26, dict(pick(M_STAND), xm=12.4)), (37, coil, 'io'), (t, dict(whip, xm=12.05), 'ain'), (t + 6, dict(whip, ta=-56), 'out'),
        (t + 14, dict(coil, ta=-94), 'io'), (t + 30, dict(pick(M_STAND), xm=12.3), 'io')])
    b = track('B', dict(guard, xm=10.9, face=1), [(t, dict(guard))] + hit_b(t, 9.6, 10.9))
    return Shot('T3_tail', 96, {'M': mm, 'B': b}, [(0, 3, 'fix', (11.3, 0.7))],
                contacts=[dict(att='M', dfn='B', f=t, limb='tail', target='chest', off=(20, 0), stop=4, spark=15, shake=5, dirx=-1)],
                strikes=[t], props=((4.0, 14.6), ()))


def t4_tracking():
    fly = dict(ta=-62, ha=-70, th_a=104, sh_a=140, th_b=118, sh_b=154, ua_a=108, fa_a=70, ua_b=124, fa_b=92, ft_a=40, ft_b=48,
               g=0, wopen=1.0, fly=0.7, rot=20)
    b = track('B', dict(fly, xm=7.6, alt=2.1, face=1), [
        (16, {'xm': 8.4, 'alt': 2.5}), (44, {'xm': 11.6, 'alt': 3.25}, 'io'), (66, {'xm': 14.4, 'alt': 3.35}, 'lin'),
        (96, {'xm': 17.0, 'alt': 2.7, 'rot': 4, 'fly': 0.1, 'brake': 0.8}, 'out')])
    mm = track('M', dict(M_STAND, xm=12.6, face=-1), [
        (30, {'ta': -89, 'xm': 12.6}), (54, {'ta': -93}),
        (72, {'ta': -93, 'ua_a': 80, 'ua_b': 104, 'xm': 12.6, 'th_a': 80, 'th_b': 100}),
        (66, {'face': -1.0}), (76, {'ua_a': 92, 'ua_b': 92, 'face': -0.7}), (82, {'face': 1.0}, 'lin'), (86, {'xm': 12.85, 'ta': -92}),
        (104, {'ta': -88, 'ua_a': 66, 'fa_a': 30, 'ua_b': 110, 'th_a': 72, 'th_b': 106})])
    return Shot('T4_meruem_tracking', 120, {'M': mm, 'B': b},
                [(0, 3, 'fix', (12.0, 0.7)), (48, 6, 'head', 'M'), (78, 3, 'fix', (13.4, 0.7))], track='M', props=((5.5, 15.6), ()))


def t5_collision():
    t1, t2 = 32, 52
    wind = dict(ta=-56, ha=-74, th_a=34, sh_a=126, th_b=64, sh_b=134, ua_a=152, fa_a=118, ua_b=40, fa_b=-20, ca_a=1.0)
    lunge = dict(ta=-52, ha=-74, th_a=44, sh_a=104, th_b=140, sh_b=156, ua_a=-6, fa_a=-8, ua_b=140, fa_b=116, ft_b=50, ca_a=1.0)
    rebound = dict(ta=-86, ha=-84, th_a=50, sh_a=108, th_b=100, sh_b=116, ua_a=-46, fa_a=-80, ua_b=92, fa_b=30)
    b = track('B', dict(B_STAND, xm=8.6, face=1), [
        (12, dict(pick(B_STAND), xm=8.6, ca_a=0.4, wopen=0.0)), (22, dict(wind, xm=8.45), 'io'), (24, {'wopen': 1.0, 'g': 1, 'alt': 0.9}),
        (t1 - 6, dict(g=0, alt=1.12, xm=9.3, fly=0.8), 'lin'), (t1, dict(lunge, g=0, alt=1.0, xm=10.72), 'ain'),
        (t1 + 3, dict(rebound, xm=10.85, fly=0.0), 'out'),
        (t1 + 10, dict(pick(B_STAND), xm=11.2, g=1, alt=0.95, wopen=1.0, ca_a=0.4), 'io'),
        (t1 + 18, {'wopen': 0.0}), (t2 - 4, dict(ta=-96, ua_a=104, fa_a=44, ua_b=118, fa_b=70), 'io')] + hit_b(t2, 9.8, 11.2))
    block = dict(ta=-94, ha=-92, ua_a=34, fa_a=-62, ua_b=70, fa_b=-30, th_a=66, sh_a=100, th_b=112, sh_b=96)
    give = dict(block, ta=-100, ha=-96, ua_a=46, fa_a=-72, th_a=58, sh_a=108)
    load = dict(ta=-98, ha=-90, ua_a=138, fa_a=36, ua_b=48, fa_b=-26, th_a=70, sh_a=100, th_b=110, sh_b=100, shr_a=-4.0, pro_a=-3.0)
    punch = dict(ta=-70, ha=-84, ua_a=2, fa_a=-4, ua_b=128, fa_b=64, th_a=52, sh_a=104, th_b=122, sh_b=118, shr_a=2.0, pro_a=6.0, wr_a=0.0)
    mm = track('M', dict(M_STAND, xm=12.4, face=-1), [
        (21, dict(pick(M_STAND), xm=12.4, shr_a=0.0, pro_a=0.0)), (t1 - 3, block, 'io'), (t1, dict(block, xm=12.4)),
        (t1 + 3, dict(give, xm=12.65), 'out'), (t1 + 8, dict(block, xm=12.65)),
        (t2 - 7, dict(load, xm=12.45), 'io'), (t2 - 4, dict(load, ta=-100)),
        (t2, dict(punch, xm=12.05), 'ain'), (t2 + 5, dict(punch, ta=-66, ua_a=-6, fa_a=-12), 'out'),
        (t2 + 14, dict(block, shr_a=0.0, pro_a=0.0), 'io'), (t2 + 32, dict(pick(M_STAND)), 'io')])
    return Shot('T5_collision', 106, {'M': mm, 'B': b}, [(0, 3, 'fix', (10.8, 0.7)), (t2 - 8, 4, 'fix', (11.0, 0.55)), (t2 + 14, 3, 'fix', (10.8, 0.7))],
                contacts=[dict(att='B', dfn='M', f=t1, limb='hd_a', target='wr_a', off=(-5, 0), stop=3, spark=13, shake=4, dirx=1, lead=8, tail=8),
                          dict(att='M', dfn='B', f=t2, limb='hd_a', target='chest', off=(20, 0), stop=5, spark=17, shake=6, dirx=-1, lead=6, tail=10)],
                props=((4.0, 14.8), ()))


TESTS = dict(T1=t1_scale, T2=t2_flight, T3=t3_tail, T4=t4_tracking, T5=t5_collision)
LABEL = dict(T1='V2.1 TEST 1  SCALE', T2='V2.1 TEST 2  BERU FLIGHT', T3='V2.1 TEST 3  TAIL ATTACK',
             T4='V2.1 TEST 4  MERUEM TRACKING', T5='V2.1 TEST 5  COLLISION')

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for key in sys.argv[2:] or TESTS:
        shot = TESTS[key]()
        st = render_shot(shot, os.path.join(out, shot.name + '.mp4'), label=LABEL[key])
        st.pop('sim')
        print(shot.name, st['frames'], 'frames, cuts at', st['cuts'])
        for c in st['contacts']:
            print('   contact', json.dumps(c))
