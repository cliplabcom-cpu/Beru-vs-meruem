"""Scene 4 V7: continuous environment-integrated preview, frames 0-767, 32 s.
Runs the V6 code unchanged up to its main loop, then adds the shots V6 never rendered. Fighters are labelled boxes.
Usage: python3 scene4_full.py   (needs ../Revision_v6_Scene04/out from scene3_end.py)"""
import os, sys, math, json, subprocess, numpy as np, cv2
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); V7 = os.path.join(HERE, '..'); O = os.path.join(V7, 'out')
V6 = os.path.join(V7, '..', 'Revision_v6_Scene04'); V6PY = os.path.join(V6, 'src', 'env4.py')
SRC = open(V6PY).read().split('car_f, shop_f, col_f = [], [], []')[0]

def load(patched=True):
    src = SRC
    if patched:
        for old, new in (
                ('if f <= 500 or 643 <= f:', 'if V6P(f):'),
                ('    shake = 0\n', '    if not V6P(f): story(view, f, x0, y0)\n    shake = 0\n'),
                ('for t_, a_ in ((474, 11),', 'for t_, a_ in SHAKES + ((474, 11),'),
                ("'ENVIRONMENT TEST  frame %d' % f", "'ENVIRONMENT PREVIEW - boxes are NOT characters   f%d  %s' % (f, shot(f))"),
                # V6 test stopped at 500; past that the parabola rolled the wheel back right. Stop it where it first reaches 10.6 m.
                ('t = (f - 475) / 24; wx', 't = min((f - 475) / 24, 1.652); wx'),
                ('if 475 <= f < 640:                                            # detached', 'if f >= 475:                                                  # detached'),
                # keep the wreck lighting until the collapse starts (V6 switched it off at the 640 camera cut)
                ('if f >= 475 and f < 640:', 'if 475 <= f < 660:'),
                # the thinned-dust column over Beru had hard vertical edges: ramp it over 0.8 m instead
                ('cap[np.abs(wx - 15.0) < 1.4] = .3', 'cap = np.minimum(cap, np.interp(np.abs(wx - 15.0), [1.0, 1.8], [.3, 1]))'),
                ('cap[np.abs(wx - 15.0) < 1.4] = .18', 'cap = np.minimum(cap, np.interp(np.abs(wx - 15.0), [1.0, 1.8], [.18, 1]))')):
            assert src.count(old) == 1, old
            src = src.replace(old, new)
    ns = {'__file__': V6PY, '__name__': 'env4', 'V6P': lambda f: 420 <= f <= 487 or f >= 643,
          'SHAKES': ((60, 3), (72, 3), (134, 2), (152, 3), (212, 4), (304, 9), (330, 5), (384, 2), (408, 2), (431, 2), (532, 5), (543, 3), (556, 6), (564, 4), (583, 3))}
    exec(compile(src, V6PY, 'exec'), ns)
    return ns

ns = load()
W, NOLAMP, m, GY, CW, CH, KEY, K3 = [ns[k] for k in ('W', 'NOLAMP', 'm', 'GY', 'CW', 'CH', 'KEY', 'K3')]
put, puff, chips, block = ns['put'], ns['puff'], ns['chips'], ns['block']
NOLAMP.D = W.D                                   # one decal layer for both lamp states
# V6 lifted the severed forearm out of Scene 3's last frame by rectangle and took the tip of Meruem's tail with it. Drop the green pixels.
def strip_tail_tip():
    x0c, y0c, zc = json.load(open(V6 + '/out/scene03_end.json'))['cam']
    ys, xs = slice(820 // zc + y0c, 892 // zc + y0c), slice(1266 // zc + x0c, 1415 // zc + x0c)
    reg, orig = W.D[ys, xs], np.load(V6 + '/out/scene03_world_end.npz')['D'][ys, xs]
    r_, g_, b_ = (reg[..., i].astype(int) for i in range(3))
    green = ((g_ > b_ + 8) & (g_ >= r_) & (reg[..., 3] > 0)).astype(np.uint8)
    k_ = cv2.dilate(green, np.ones((3, 3), np.uint8)) > 0                      # and its dark outline
    k_ &= (green > 0) | (reg[..., :3].astype(int).sum(2) < 120)
    reg[k_] = orig[k_]; return int(green.sum())
TAIL_PX = strip_tail_tip(); assert 20 < TAIL_PX < 400, TAIL_PX

SHOTS = ((0, 'refusal'), (48, 'breakout'), (120, 'wall kick'), (168, 'flurry'), (240, 'tail whip/grab'), (304, 'slam'), (360, 'chase'),
         (432, 'car'), (480, 'balcony'), (544, 'drop'), (596, 'catch'), (640, 'throw'), (660, 'collapse'), (708, 'rise'))
ns['shot'] = lambda f: [n for s, n in SHOTS if s <= f][-1]

# ------------------------------------------------------------ camera: integer zoom, smooth follow inside a segment, cuts as storyboard V2.1
def cx(metres, z): return int(np.clip(m(metres) - (1920 // z) // 2, 0, CW - 1920 // z))
Y3, Y2 = 776, GY + m(1.0) - 540
SEG = ((0, 3, {0: (39, Y3), 47: (39, Y3), 119: (cx(6.6, 3), Y3)}),            # frame 0 = Scene 3's last camera
       (120, 2, {120: (cx(7.5, 2), Y2), 168: (cx(8.5, 2), Y2), 240: (cx(9.5, 2), Y2), 335: (cx(10.0, 2), Y2)}),
       (336, 3, {336: (cx(11.0, 3), Y3), 359: (cx(11.0, 3), Y3)}),
       (360, 2, {360: (cx(11.8, 2), Y2), 408: (cx(15.0, 2), Y2), 420: (m(10.0), Y2), 500: (m(10.0), Y2),
                 540: (cx(17.25, 2), Y2), 552: (cx(17.25, 2), 548), 566: (cx(17.25, 2), 560), 582: (cx(17.25, 2), Y2), 618: (cx(17.25, 2), Y2), 624: (cx(17.25, 2), Y2)}),
       (625, 3, {625: (cx(17.5, 3), Y3), 639: (cx(17.5, 3), Y3)}),
       (640, 2, {640: (cx(17.25, 2), Y2)}),
       (660, 1, {660: (0, GY + m(.75) - 1080)}),
       (708, 2, {708: (cx(17.25, 2), Y2)}))
CUTS = [s[0] for s in SEG[1:]]
def camera(f, cam):
    _, z, K = [s for s in SEG if s[0] <= f][-1]
    ks = sorted(K)
    if f >= ks[-1]: x0, y0 = K[ks[-1]]
    else:
        i = max(i for i, k in enumerate(ks) if k <= f); a, b = ks[i], ks[i + 1]
        t = (f - a) / (b - a); t = t * t * (3 - 2 * t)
        x0, y0 = (round(K[a][j] + (K[b][j] - K[a][j]) * t) for j in (0, 1))
    return z, x0, y0, 1920 // z, 1080 // z
ns['camera'] = camera

# ------------------------------------------------------------ placeholders for the shots V6 did not cover: frame: (x, bottom, top, width), metres
BKS = {0: (4.84, 0, 1.6, .7), 31: (4.84, 0, 1.3, .9), 48: (4.8, 0, 1.3, .9), 59: (6.0, .2, 1.8, 1.0), 63: (6.0, .2, 1.8, 1.0), 71: (6.7, .5, 1.6, 1.0), 75: (6.7, .5, 1.6, 1.0),
       96: (6.8, 0, 1.3, .9), 119: (6.8, 0, 1.4, .9), 123: (6.8, 0, 1.2, .9), 134: (6.0, 2.9, 4.4, .8), 138: (6.0, 2.9, 4.4, .8), 152: (7.8, 1.6, 3.1, 1.0), 167: (7.2, 0, 1.3, 1.0),
       176: (8.0, 0, 1.8, .7), 188: (8.8, 0, 1.0, 1.0), 200: (8.3, 0, 1.8, .7), 212: (8.8, 0, 1.8, .7), 224: (7.9, 0, 1.0, 1.0), 239: (7.9, 0, 1.9, .7), 252: (8.2, 0, 1.9, .7),
       260: (8.6, .9, 2.4, .9), 272: (8.8, 0, 1.7, .7), 280: (9.0, .2, 1.6, .9), 292: (9.6, 2.4, 3.6, .9), 304: (9.0, 0, .55, 1.6), 309: (9.0, 0, .55, 1.6), 315: (9.0, 0, 1.0, 1.0),
       322: (9.6, 0, 1.2, 1.0), 330: (10.7, .3, 1.7, 1.0), 335: (10.7, .3, 1.7, 1.0), 343: (10.6, 0, 1.3, 1.0), 359: (10.6, 0, 1.8, .7), 384: (12.2, 0, 1.5, 1.0),
       396: (12.8, .5, 1.9, 1.0), 408: (13.8, 0, 1.3, 1.0), 420: (14.8, 0, 1.9, .7),
       488: (17.9, 0, 1.9, .7), 495: (15.4, 1.35, 3.35, .7), 503: (15.6, 1.35, 3.0, .8), 512: (16.3, 3.4, 5.0, .8), 516: (16.0, 2.6, 4.2, .8), 531: (16.6, 3.6, 5.3, .8),
       536: (16.6, 3.0, 4.8, .9), 543: (16.8, 2.8, 4.6, .9), 546: (16.8, 3.0, 4.2, .9), 550: (17.0, 6.0, 7.6, .8), 556: (17.0, 5.9, 7.4, .9), 560: (17.0, 5.9, 7.4, .9),
       570: (16.3, 5.2, 6.8, .8), 595: (16.3, 5.2, 6.4, .8), 599: (16.4, 5.0, 6.4, .8), 612: (17.4, 2.3, 3.6, .9), 618: (17.9, 1.7, 3.1, .9), 624: (17.9, 1.7, 3.1, .9),
       631: (18.1, .4, 2.0, .7), 639: (18.2, .6, 2.2, .7), 642: (17.8, 1.8, 2.5, 1.8)}
MKS = {0: (6.30, 0, 1.7, .55), 59: (6.3, 0, 1.7, .55), 72: (6.5, 0, 1.65, .6), 96: (7.8, 0, 1.7, .55), 119: (7.9, 0, 1.7, .55), 152: (8.3, 0, 1.6, .6), 167: (8.6, 0, 1.7, .55),
       239: (9.9, 0, 1.7, .55), 279: (9.9, 0, 1.7, .55), 283: (10.4, 0, 1.45, .7), 303: (10.4, 0, 1.4, .7), 315: (10.4, 0, 1.7, .55), 330: (11.1, 0, 1.6, .6),
       343: (12.0, 0, 1.3, .8), 359: (12.0, 0, 1.6, .55), 372: (13.2, .9, 2.6, .55), 384: (14.4, 0, 1.3, .6), 396: (15.8, 1.0, 2.7, .55), 408: (17.0, 0, 1.4, .6),
       420: (18.2, 0, 1.7, .55), 488: (18.8, 0, 1.3, .6), 496: (18.0, 3.0, 4.7, .55), 503: (17.6, 3.6, 5.3, .55), 543: (17.6, 3.6, 5.3, .55), 546: (17.3, 4.5, 6.1, .55),
       556: (17.0, 4.5, 6.0, .6), 560: (17.0, 4.5, 6.0, .6), 570: (17.0, 2.6, 4.3, .55), 583: (17.0, 0, 1.2, .7), 596: (17.0, 0, 1.2, .7), 606: (17.0, 0, 1.7, .55),
       639: (17.0, 0, 1.7, .55), 642: (17.0, 0, 1.7, .55)}
CONTACTS = {60: (7.2, 1.3), 72: (7.3, 1.1), 152: (8.3, 1.55), 176: (8.6, 1.2), 188: (9.0, .35), 212: (9.3, 1.45), 280: (9.4, 1.0), 304: (9.0, .15), 330: (10.9, 1.1),
            478: (18.5, 1.4), 512: (17.1, 4.6), 532: (17.0, 4.5), 556: (17.0, 6.0)}            # 618 grip: deliberately no flash
def story_box(f, K):
    ks = sorted(K); return [float(np.interp(f, ks, [K[k][i] for k in ks])) for i in range(4)]

# ------------------------------------------------------------ props that move (balcony, window)
def cut_balcony():
    """lift the 16.4-18.0 balcony's iron out of the building layer, heal the wall from the pixel beside it"""
    xa, xb, ya, yb = m(16.3), m(18.1), GY - m(4.65), GY - m(3.52)
    reg = W.B[ya:yb, xa:xb]
    iron = (reg.astype(int).sum(2) < 90) & (reg != K3).any(2)
    spr = np.full((yb - ya + 8, xb - xa, 3), KEY, np.uint8); spr[:yb - ya][iron] = reg[iron]
    cols_ = np.nonzero(iron.any(0))[0]; spr[yb - ya - 4:yb - ya + 6, cols_[0]:cols_[-1] + 1] = (112, 100, 108); spr[yb - ya - 4:yb - ya - 2, cols_[0]:cols_[-1] + 1] = (160, 146, 150)
    for row, bad in zip(reg, iron):
        good = np.nonzero(~bad)[0]
        for x in np.nonzero(bad)[0]: row[x] = row[good[np.abs(good - x).argmin()]]
    return spr, xa, ya, int(iron.sum())
BALC = dict()
def hit_window():
    for w_ in (W, NOLAMP):
        xa, xb, ya, yb = m(16.62), m(17.82), GY - m(6.05), GY - m(4.55)
        cv2.fillPoly(w_.B, [np.array([(xa + 4, yb - 2), (xa + 12, ya + 30), (xa + 30, ya + 52), (xa + 41, ya + 18), (xb - 20, ya + 40), (xb - 6, yb - 2)])], (12, 9, 18))
        for a, b in (((xa + 30, ya + 52), (xa - 8, ya + 8)), ((xb - 20, ya + 40), (xb + 9, ya + 14)), ((xa + 12, ya + 30), (xa - 10, yb - 8))):
            cv2.line(w_.B, a, b, (30, 22, 34), 2)
        cv2.line(w_.B, (xa, yb), (xa + 34, yb + 5), (86, 68, 72), 4); cv2.line(w_.B, (xa + 34, yb + 5), (xb, yb - 1), (86, 68, 72), 4)
def tilt_lamp(deg, orig):
    xa, xb, ya, yb = m(7.4) - 80, m(7.4) + 96, GY - m(5.6), GY - 16
    for w_, o in orig:
        spr = o.copy()
        w_.G[ya:yb, xa:xb] = cv2.warpAffine(spr, cv2.getRotationMatrix2D((m(7.4) - xa, yb - ya), -deg, 1), (xb - xa, yb - ya), flags=cv2.INTER_NEAREST, borderValue=KEY)
        w_.mG = (w_.G != K3).any(2)
LAMP74 = [(w_, w_.G[GY - m(5.6):GY - 16, m(7.4) - 80:m(7.4) + 96].copy()) for w_ in (W, NOLAMP)]
HYD = [(w_, w_.G[GY - m(1.0):GY - 16, m(17.5) - 16:m(17.5) + 16].copy()) for w_ in (W, NOLAMP)]
def groove(xa, xb, dy):
    cv2.line(W.D, (m(xa), GY + dy), (m(xb), GY + dy + 2), (22, 18, 34, 255), 3); cv2.line(W.D, (m(xa), GY + dy - 2), (m(xb), GY + dy), (150, 144, 160, 255), 1)

def events(f):
    """environment damage and particles before 420 and between 501 and 639. Own random generator, so V6's sequence is untouched."""
    if f == 36: chips(4.75, 1.5, 14, 0, .03, .03)
    if f == 60: puff(6.9, .15, 3, .2, .2, 18)
    if f == 72: puff(7.3, .15, 4, .25, .3, 22); W.rubble(m(6.9), m(7.9), .12, count=8)
    if 72 < f <= 96 and f % 4 == 0:
        x = 6.3 + (f - 72) / 24 * 1.4
        for dy in (3, 9): groove(x, x + .25, dy)
    if f == 96: puff(6.8, .1, 3, .25, .25, 18)
    if f == 134:
        chips(6.0, 3.4, 24, 0, .06, .08); puff(6.1, 3.4, 5, .35, .25, 28)
        for a, b in (((6.0, 3.5), (6.7, 4.0)), ((6.0, 3.5), (6.8, 3.2)), ((6.0, 3.5), (6.4, 2.7)), ((6.3, 3.7), (6.5, 4.1))):
            for w_ in (W, NOLAMP): cv2.line(w_.B, (m(a[0]), GY - m(a[1])), (m(b[0]), GY - m(b[1])), (22, 18, 30), 2)
    if f == 167: puff(7.2, .15, 4, .3, .3, 22)
    if f in (188, 224): W.crack(m(8.7 if f == 188 else 7.9), GY + 3, 22, n=4); puff(8.6, .1, 2, .2, .2, 16)
    if f == 260:
        for x, y in ((8.6, .5), (9.0, .8), (9.4, .6)): puff(x, y, 2, .28, .15, 20)
    if f == 304: W.crater(m(9.0), .8); puff(9.0, .2, 9, .5, .6, 40, .03); chips(9.0, .2, 45, 2, .12, .14)
    if 310 <= f <= 316: tilt_lamp(9 * (f - 309) / 7, LAMP74)
    if f == 330: puff(10.9, .9, 3, .25, .2, 18); chips(10.9, 1.0, 16, 0)
    if f == 338: groove(11.0, 12.0, 4); groove(11.1, 11.95, 11); puff(11.8, .1, 4, .3, .3, 26)
    if f in (384, 408, 431):
        x = {384: 14.4, 408: 17.0, 431: 18.2}[f]; W.crack(m(x), GY + 2, 34); puff(x, .12, 4, .3, .3, 22); chips(x, .1, 10, 2, .05, .07)
    for w_, o in HYD:                                              # hydrant shakes at the two nearby landings
        if f in range(384, 390) or f in range(408, 414):
            dx = 0 if f in (389, 413) else (2 if f % 2 else -2)
            w_.G[GY - m(1.0):GY - 16, m(17.5) - 16:m(17.5) + 16] = np.roll(o, dx, axis=1); w_.mG = (w_.G != K3).any(2)
    if f == 512: chips(17.1, 4.6, 8, 1)
    if f == 532: puff(16.5, 4.2, 3, .3, .2, 22); chips(16.6, 4.3, 18, 0, .08, .08)
    if f == 534:
        spr, xa, ya, n = cut_balcony(); NOLAMP.B[ya:ya + spr.shape[0] - 8, xa:xa + spr.shape[1]] = W.B[ya:ya + spr.shape[0] - 8, xa:xa + spr.shape[1]]
        for w_ in (W, NOLAMP): w_.mB = (w_.B != K3).any(2)
        BALC.update(spr=spr, x=xa, y=ya, pixels=n)
    if f in (538, 540, 541): chips(16.5 if f == 538 else 17.9, 4.4, 4, 1); chips(17.0, 3.7, 3, 2)
    if f == 543: puff(16.8, 3.6, 5, .4, .5, 30, .005); puff(17.7, 3.6, 3, .3, .3, 26); chips(17.2, 3.6, 25, 2, .07, .06)
    if f == 561: hit_window(); chips(17.2, 5.0, 40, 1, .1, .08)
    if f == 564:
        puff(17.2, .25, 10, .6, .7, 40, .025); chips(17.2, .2, 35, 2, .11, .12); W.rubble(m(16.5), m(18.0), .35, count=34)
    if f == 570: chips(16.2, 5.9, 8, 0, .03, .03); puff(16.2, 5.9, 2, .25, .2, 20)
    if f == 583: W.crater(m(17.0), .55, depth=.6); puff(17.0, .15, 6, .45, .5, 30)

def balcony_pose(f):
    """extra sag angle (deg) and drop (m) of the torn balcony: bends 534, hangs, breaks free 543, lands 564"""
    a = float(np.interp(f, [533, 534, 538, 541, 543, 564], [0, 3, 5, 9, 12, 34]))
    d = float(np.interp(f, [537, 541, 543], [0, .05, .12])) if f < 543 else .12 + (3.4 - .12) * ((f - 543) / 21) ** 2
    return a, d
def story(view, f, x0, y0):
    if BALC and f < 564:
        a, d = balcony_pose(f); spr = BALC['spr']; h, w = spr.shape[:2]; pad = int(math.hypot(h, w)) + 2
        cv = np.full((pad, pad, 3), KEY, np.uint8); cv[(pad - h) // 2:(pad - h) // 2 + h, (pad - w) // 2:(pad - w) // 2 + w] = spr
        cv = cv2.warpAffine(cv, cv2.getRotationMatrix2D((pad / 2, pad / 2), round(-a / 3) * 3, 1), (pad, pad), flags=cv2.INTER_NEAREST, borderValue=KEY)
        put(view, cv, BALC['x'] + w // 2 - pad // 2, BALC['y'] + h // 2 - pad // 2 + m(d), x0, y0)
    elif BALC and f < 640:                                          # broken slab on the pavement
        for x, y, a, wd in ((16.75, .2, 8, 1.0), (17.65, .14, -14, .7)):
            pts = cv2.boxPoints(((m(x) - x0, GY - m(y) - y0), (m(wd), 14), a)).astype(np.int32)
            cv2.fillPoly(view, [pts], (112, 100, 108)); cv2.polylines(view, [pts], True, (28, 22, 36), 2)
        for k in range(5):
            x = 16.5 + .28 * k; cv2.line(view, (m(x) - x0, GY - y0), (m(x + .18) - x0, GY - m(.34 - .04 * k) - y0), (18, 14, 28), 3)
    if f <= 642 or 488 <= f <= 500:
        for K, col, name in ((BKS, (255, 190, 90), 'B block'), (MKS, (120, 255, 160), 'M block')):
            x, bot, top, w_ = story_box(f, K)
            block(view, x, top, w_, x0, y0, col, name, bot)
    for t, (x, y) in CONTACTS.items():                              # contact marker, 4 frames
        if 0 <= f - t < 4:
            c = (m(x) - x0, GY - m(y) - y0); r = 14 - 3 * (f - t)
            for dx, dy in ((1, 0), (0, 1), (.7, .7), (.7, -.7)):
                cv2.line(view, (c[0] - int(dx * r), c[1] - int(dy * r)), (c[0] + int(dx * r), c[1] + int(dy * r)), (255, 244, 200), 2)
    if 618 <= f <= 624: cv2.circle(view, (m(17.6) - x0, GY - m(1.85) - y0), 7, (255, 255, 255), 2)
ns['story'] = story

R_STORY = np.random.default_rng(11)
def tick(f):
    """one simulation step: V6's own step (it starts at 420), then this file's events with their own generator"""
    if f < 420: ns['particles']()
    else: ns['step'](f)
    keep, ns['R'] = ns['R'], R_STORY
    events(f)
    ns['R'] = keep

# ------------------------------------------------------------ main
if __name__ == '__main__':
    os.makedirs(O, exist_ok=True)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', O + '/scene04_full.mp4'], stdin=subprocess.PIPE)
    small, diffs, prev = [], [], None
    for f in range(768):
        tick(f)
        v = ns['render'](f, 'full', check=(420 <= f <= 500))
        if f == 652: v = v // 2 + 128                              # one white frame, as storyboard
        p.stdin.write(v.tobytes())
        s = cv2.resize(v, (480, 270), interpolation=cv2.INTER_AREA)
        diffs.append(0 if prev is None else float(np.abs(s.astype(int) - prev.astype(int)).mean())); prev = s.astype(np.uint8); small.append(s)
        if f == 0: cv2.imwrite(O + '/frame000.png', cv2.cvtColor(v, cv2.COLOR_RGB2BGR))
    p.stdin.close(); assert p.wait() == 0
    np.savez_compressed(O + '/small.npz', small=np.array(small), diffs=np.array(diffs))
    assert BALC['pixels'] > 500, 'balcony not found'
    print('ok, balcony pixels', BALC['pixels'], 'lamp', ns['lamp_hit'], 'stump', ns['stump'])
