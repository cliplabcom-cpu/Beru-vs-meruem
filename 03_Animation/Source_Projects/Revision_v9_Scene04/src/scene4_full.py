"""Scene 4 V9 (V8 plus scenery fixes and foreground mattes): production background and effects for frames 0-767 (32 s, 1920x1080, 24 fps).
Built on V7, which runs V6 unchanged. Outputs: clean plate, effects layer with alpha, environment composite, guide with boxes.
No character art. Usage: python3 scene4_full.py   (needs ../Revision_v6_Scene04/out from scene3_end.py)"""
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
                ('cap[np.abs(wx - 15.0) < 1.4] = .18', 'cap = np.minimum(cap, np.interp(np.abs(wx - 15.0), [1.0, 1.8], [.18, 1]))'),
                # V8: particles move to the effects layer; boxes and labels only in the guide; chunk landings eased; loose wheel falls over
                ('    draw_particles(view, x0, y0, f)\n', '    props(view, f, x0, y0)\n'),
                ('if V6P(f):', 'if GUIDE[0] and V6P(f):'),
                ('if not V6P(f): story(', 'if GUIDE[0] and not V6P(f): story('),
                ('if shake: view = np.roll(view, shake if f % 2 else -shake, axis=0)', 'SHIFT[0] = (shake if f % 2 else -shake) if shake else 0\n    view = np.roll(view, SHIFT[0], axis=0)'),
                ("cv2.putText(view, 'ENVIRONMENT PREVIEW", "if GUIDE[0]: cv2.putText(view, 'ENVIRONMENT PREVIEW"),
                ("for c in sorted((c for c in ST['chunks'] if c['state'] == 'rest'), key=lambda c: -c['y']): piece(view, rot(c['spr'], c['a']), c['x'], c['y'], x0, y0)", 'restdebris(view, f, x0, y0)'),
                ('if f >= 475:                                                  # detached rear wheel rolls away\n', 'if f >= 475: loose_wheel(view, f, x0, y0)\n    if False:\n'),
                # V9 S4-07: softer wreck facets, same silhouette (V7's option)
                ('(26, 44, 72), (38, 68, 104), (104, 148, 196)', '(42, 74, 114), (48, 84, 128), (66, 106, 156)'),
                ('cv2.polylines(o, [np.array([P(a, b * flat) for a, b in tri])], True, (14, 12, 26), 1); c[body] = o[body]', 'pass'),
                # V9 S4-09/13: the lamp pole is knocked over behind the car, and stays until rubble covers it
                ('cm = put(view, spr, X, Y, x0, y0)', 'pole(view, f, x0, y0); cm = put(view, spr, X, Y, x0, y0)'),
                ('if lamp_hit[0] and f >= lamp_hit[0]:', 'if False:'),
                # V9 S4-13: shopfront damage is part of the facade that breaks up (V8 chunks showed an intact window again)
                ("ST['tex'] = W.B[TOP:GY, X0b:X1b].copy(); cut_chunks()", "ST['tex'] = facade(TOP, X0b, X1b); cut_chunks()"),
                ('if f < 664:', 'if False:'),
                ('standing(under, f, x0, y0)\n', "interior(under, f, x0, y0)\n        standing(under, f, x0, y0)\n"),
                # V9 S4-06: stepped, uneven brick break instead of an even zigzag
                ("jag = np.interp(u, np.linspace(-3.6, 3.6, 19), rng_(12).uniform(-.55, .55, 19))", "jag = brickline(u)"),
                # V9 S4-14: thinner dust where Meruem gets clear
                ('    if f >= 730: cap = np.minimum(cap, .2)\n', '    if f >= 730: cap = np.minimum(cap, .2)\n    if 664 <= f < 708: cap = np.minimum(cap, np.interp(np.abs(wx - 18.6), [1.0, 2.0], [.35, 1]))\n'),
                # V9 S4-17: the buried wreck wheel sits low in the pile instead of on its face
                ('GY - m(.45) - y0), m(r_)', 'GY - m(.22) - y0), m(r_)')):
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
def brickline(u):                                              # uneven, continuous break (stepped values left square holes)
    r = np.random.default_rng(12); kx = np.sort(r.uniform(-3.6, 3.6, 17)); return np.interp(u, kx, r.uniform(-.7, .5, 17))
def facade(top, xa, xb):
    full = W.B.copy(); full[(ns['LAYERS']['cavity'] != K3).any(2)] = KEY           # the hole is absence, not a falling black piece
    for key in ('concrete', 'frame', 'awning'):
        k = (ns['LAYERS'][key] != K3).any(2); full[k] = ns['LAYERS'][key][k]
    return full[top:GY, xa:xb]
def interior(view, f, x0, y0):                                 # dark shop interior fades out as the wall gives way
    a = float(np.interp(f, [660, 668], [1, 0]))
    if a:
        t = view.copy(); put(t, ns['LAYERS']['cavity'], 0, 0, x0, y0); view[:] = cv2.addWeighted(t, a, view, 1 - a, 0)
def pole(view, f, x0, y0):
    hit = ns['lamp_hit'][0]
    if hit is None or f < hit: return
    t = (f - hit) / 24; bx, by = 16.8 - min(t, 1.0) * 1.4, max(.12, .9 - 4.9 * t * t); a = min(1.55, t + 2.6 * t * t)
    P = lambda x, y: (m(x) - x0, GY - m(y) - y0)
    cv2.line(view, P(16.8, 0), P(16.72, .9), (18, 16, 30), 6)
    tip = P(bx - 4.3 * math.sin(a), by + 4.3 * math.cos(a)); cv2.line(view, P(bx, by), tip, (18, 16, 30), 6)
    cv2.rectangle(view, (tip[0] - 8, tip[1] - 3), (tip[0] + 8, tip[1] + 3), (255, 224, 150), -1)
ns['brickline'], ns['facade'], ns['pole'], ns['interior'] = brickline, facade, pole, interior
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
    if f == HYD_F:
        for w_, o in HYD: w_.G[GY - m(1.0):GY - 16, m(17.5) - 16:m(17.5) + 16] = KEY; w_.mG = (w_.G != K3).any(2)
        chips(17.5, .3, 10, 2, .08, .08); puff(17.5, .2, 3, .25, .2, 20)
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
    if f in (676, 682, 688):                                        # grit and bricks spill from the break line
        h = 10.0 - .5 * .82 * ns['G9'] * (f - 663) ** 2
        for x in (12.6, 14.1, 15.6, 17.0): chips(x, h, 7, 0, .05, .03); puff(x, h, 1, .3, .2, 18)
    if f in (714, 724, 732): chips(15.0, 2.0, 12, 0, .07, .08); puff(15.0, 1.6, 3, .3, .5, 24)
    if f == 583: W.crater(m(17.0), .55, depth=.6); puff(17.0, .15, 6, .45, .5, 30)

def balcony_pose(f):
    """extra sag angle (deg) and drop (m) of the torn balcony: bends 534, hangs, breaks free 543, lands 564"""
    a = float(np.interp(f, [533, 534, 538, 541, 543, 564], [0, 3, 5, 9, 12, 34]))
    d = float(np.interp(f, [537, 541, 543], [0, .05, .12])) if f < 543 else .12 + (3.4 - .12) * ((f - 543) / 21) ** 2
    return a, d
def balcony_put(view, f, x0, y0):
        a, d = balcony_pose(f); spr = BALC['spr']; h, w = spr.shape[:2]; pad = int(math.hypot(h, w)) + 2
        cv = np.full((pad, pad, 3), KEY, np.uint8); cv[(pad - h) // 2:(pad - h) // 2 + h, (pad - w) // 2:(pad - w) // 2 + w] = spr
        cv = cv2.warpAffine(cv, cv2.getRotationMatrix2D((pad / 2, pad / 2), round(-a / 3) * 3, 1), (pad, pad), flags=cv2.INTER_NEAREST, borderValue=KEY)
        return put(view, cv, BALC['x'] + w // 2 - pad // 2, BALC['y'] + h // 2 - pad // 2 + m(d), x0, y0)
def props(view, f, x0, y0):
    if BALC and f < 564: balcony_put(view, f, x0, y0)
    elif BALC and f < 640:                                          # broken slab on the pavement
        for x, y, a, wd in ((16.1, .2, 8, .8), (17.95, .14, -14, .7)):
            pts = cv2.boxPoints(((m(x) - x0, GY - m(y) - y0), (m(wd), 14), a)).astype(np.int32)
            cv2.fillPoly(view, [pts], (112, 100, 108)); cv2.polylines(view, [pts], True, (28, 22, 36), 2)
        for k in range(5):
            x = 15.75 + .25 * k if k < 3 else 17.6 + .25 * (k - 3); cv2.line(view, (m(x) - x0, GY - y0), (m(x + .18) - x0, GY - m(.34 - .04 * k) - y0), (18, 14, 28), 3)
    if f >= HYD_F:                                                 # sheared-off hydrant tumbles clear and stays down
        t = min(1.0, (f - HYD_F) / 14); hx, hy = 17.5 + 3.1 * t, .45 * (1 - t) + .2 * t + 2.2 * 4 * t * (1 - t)
        o = HYD[0][1]; ys, xs = np.nonzero((o != K3).any(2)); spr = o[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        put_rot(view, spr, hx, hy, -450 * t, x0, y0)
def story(view, f, x0, y0):
    if f <= 642 or 488 <= f <= 500:
        for K, col, name in ((BKS, (255, 190, 90), 'B block'), (MKS, (120, 255, 160), 'M block')):
            x, bot, top, w_ = story_box(f, K)
            block(view, x, top, w_, x0, y0, col, name, bot)
    if 618 <= f <= 624: cv2.circle(view, (m(17.6) - x0, GY - m(1.85) - y0), 7, (255, 255, 255), 2)
ns['story'] = story; ns['props'] = props
HYD_F = 466                                                          # Beru's slide reaches the hydrant
def put_rot(view, spr, x, y, deg, x0, y0):
    pad = int(math.hypot(*spr.shape[:2])) + 2; cv = np.full((pad, pad, 3), KEY, np.uint8); oy, ox = (pad - spr.shape[0]) // 2, (pad - spr.shape[1]) // 2
    cv[oy:oy + spr.shape[0], ox:ox + spr.shape[1]] = spr
    cv = cv2.warpAffine(cv, cv2.getRotationMatrix2D((pad / 2, pad / 2), round(deg / 6) * 6, 1), (pad, pad), flags=cv2.INTER_NEAREST, borderValue=KEY)
    put(view, cv, m(x) - pad // 2, GY - m(y) - pad // 2, x0, y0)

def loose_wheel(view, f, x0, y0):
    t = min((f - 475) / 24, 1.652); wx = max(10.6, 13.2 - 2.4 * t + .5 * t * t)
    k = min(1.0, max(0.0, (f - 515) / 10)) ** 2                          # it stops, then drops flat
    half = 1 - .68 * k; c_ = (m(wx) - x0, GY - m(.31 * half) - y0)
    for r_, col in ((.31, (10, 8, 18)), (.15, (150, 152, 168))): cv2.ellipse(view, c_, (m(r_), max(2, m(r_ * half))), 0, 0, 360, col, -1)
    if k == 0: cv2.line(view, c_, (int(c_[0] + m(.27) * math.cos(t * 11)), int(c_[1] - m(.27) * math.sin(t * 11))), (10, 8, 18), 2)

# ------------------------------------------------------------ chunk landings (V8): V6 cropped a chunk and turned it in one frame.
# The main piece still ends exactly where V6 put it; the trimmed parts now fall on as their own pieces and the turn takes 4 frames.
OFF, R_OFF, _collapse = [], np.random.default_rng(23), ns['collapse_step']
def turned(ox, oy, deg):
    a = math.radians(round(deg / 6) * 6); return ox * math.cos(a) + oy * math.sin(a), -ox * math.sin(a) + oy * math.cos(a)
def collapse_step(f):
    chunks = ns['ST']['chunks']; before = [(c['state'], c['spr'], c['a']) for c in chunks]
    _collapse(f)
    for c, (st, spr, a0) in zip(chunks, before):
        if st != 'fall' or c['state'] != 'rest': continue
        H, Wd = spr.shape[:2]; h, w = c['spr'].shape[:2]; ang = a0 + c['w']
        c['ease'] = (f, c['a'] - ang, (w - Wd) / 2, (H - h) / 2)
        parts = [(spr[:H - h], 0, -h / 2), (spr[H - h:, w:], w / 2, (H - h) / 2)]
        assert sum(p.shape[0] * p.shape[1] for p, _, _ in parts) + h * w == H * Wd
        for part, ox, oy in parts:
            if min(part.shape[:2]) < 4: continue
            dx, dy = turned(ox, oy, ang); half = part.shape[1] / 2 / 64
            y = c['y'] - dy / 64
            OFF.append(dict(spr=part, x=min(18.95 - half, max(11.42 + half, c['x'] + dx / 64)), y=y, a=ang, vx=R_OFF.uniform(-.025, .025), vy=0.0,
                            w=R_OFF.uniform(-4, 4), rest=min(y, c['rest'] * R_OFF.uniform(.5, 1) + .15), half=half, state='fall', born=f))
    for o in OFF:
        if o['state'] == 'fall' and o['born'] != f:
            o['vy'] -= ns['G9']; o['y'] += o['vy']; o['x'] = min(18.95 - o['half'], max(11.42 + o['half'], o['x'] + o['vx'])); o['a'] += o['w']
            if o['y'] <= o['rest']: o['y'] = o['rest']; o['state'] = 'rest'
ns['collapse_step'] = collapse_step
def restdebris(view, f, x0, y0):
    for o in OFF: ns['piece'](view, ns['rot'](o['spr'], o['a']), o['x'], o['y'], x0, y0)
    for c in sorted((c for c in ns['ST']['chunks'] if c['state'] == 'rest'), key=lambda c: -c['y']):
        f0, snap, ex, ey = c.get('ease', (-9, 0, 0, 0)); k = max(0.0, 1 - (f - f0) / 4); a = c['a'] - snap * k
        dx, dy = turned(ex * k, ey * k, a)
        ns['piece'](view, ns['rot'](c['spr'], a), c['x'] + dx / 64, c['y'] - dy / 64, x0, y0)
# Loose blocks over x = 15 m: still until 714, heave, then slide off one by one.  (rest x, y, turn) -> (end x, y, turn), release frame
LIDS = (((14.55, 1.45, 12), (13.75, 1.7, 70), 726), ((15.55, 1.5, -18), (16.3, 1.55, -75), 729), ((15.05, 1.35, 4), (15.9, 1.05, -40), 738),
        ((14.8, 1.95, -9), (14.0, 1.85, 96), 722), ((15.35, 2.0, 21), (16.45, 1.85, -110), 724), ((14.95, 1.7, -30), (14.15, 1.2, 35), 733))
def lid_sprite(i):
    if i % 3 == 2: return ns['slab'](200 + i)
    r = np.random.default_rng(40 + i); tex = ns['ST']['tex']; w, h = int(r.integers(44, 62)), int(r.integers(26, 36))
    spr = tex[20 + 40 * i:20 + 40 * i + h, 30 + 55 * (i % 3):30 + 55 * (i % 3) + w].copy()
    spr[(spr == KEY).all(2)] = (96, 74, 68)
    mask = np.zeros((h, w), np.uint8)
    cv2.fillPoly(mask, [np.array([(0, r.integers(8)), (w // 2, 0), (w - 1, r.integers(10)), (w - r.integers(1, 9), h - 1), (r.integers(2, 12), h - 1)], np.int32)], 1)
    spr[mask == 0] = KEY; return spr
def lids(view, f, x0, y0):
    if f < 696: return
    for i, ((x, y, a), (ex, ey, ea), rel) in enumerate(LIDS):
        heave = float(np.interp(f, [713, 716, 718, 721, rel], [0, .1, .03, .14, .16]))
        t = min(1.0, max(0.0, (f - rel) / 11))
        px = x + (ex - x) * t; py = (y + heave) * (1 - t) + ey * t + .5 * 4 * t * (1 - t); ang = a + (ea - a) * t + (4 if 714 <= f < rel and f % 2 else 0)
        ns['piece'](view, ns['rot'](lid_sprite(i), ang), px, py, x0, y0)
_rest = restdebris
def restdebris_lids(view, f, x0, y0): _rest(view, f, x0, y0); lids(view, f, x0, y0)
ns['restdebris'] = restdebris_lids; ns['loose_wheel'] = loose_wheel
GUIDE, SHIFT = [True], [0]; ns['GUIDE'], ns['SHIFT'] = GUIDE, SHIFT

# ------------------------------------------------------------ PixelFX impact sprites (patch-gg/pixelfx, MIT; see effects/)
def sheet_frames(name):
    a = cv2.imread(os.path.join(V7, 'effects', name + '.png'), -1); d = json.load(open(os.path.join(V7, 'effects', name + '.json')))['meta']['pixelfx']
    (w, h), c = d['frameSize'], d['columns']
    return [cv2.cvtColor(a[i // c * h:(i // c + 1) * h, i % c * w:(i % c + 1) * w], cv2.COLOR_BGRA2RGBA) for i in range(d['frames'])]
FXS = {'spark': (sheet_frames('hit-spark'), (46, 45)), 'blunt': (sheet_frames('blunt-hit'), (64, 49))}   # frames, impact centre
# frame: (x m, height m, effect, mirrored when the blow travels right to left)
HITS = {60: (7.2, 1.3, 'spark', False), 72: (7.3, 1.1, 'blunt', False), 152: (8.3, 1.55, 'spark', False), 176: (8.6, 1.2, 'spark', False),
        188: (9.0, .35, 'spark', False), 212: (9.3, 1.45, 'blunt', True), 280: (9.4, 1.0, 'blunt', True), 330: (10.9, 1.1, 'spark', False),
        478: (18.5, 1.4, 'spark', False), 512: (17.1, 4.6, 'spark', False), 532: (17.0, 4.5, 'blunt', True), 556: (17.0, 6.0, 'blunt', False)}
def fx_layer(f):
    z, x0, y0, vw, vh = camera(f, '')
    can = np.full((vh, vw, 3), KEY, np.uint8); ns['draw_particles'](can, x0, y0, f)
    out = np.dstack([can, ((can != K3).any(2) * 255).astype(np.uint8)])
    out[out[..., 3] == 0] = 0
    for t, (x, y, kind, mirror) in HITS.items():
        frames, (ax, ay) = FXS[kind]; age = (f - t) / 24; i = int(round(age * 30))
        if f < t or i >= len(frames) or age > .34: continue
        spr = frames[i]
        if mirror: spr, ax = spr[:, ::-1], spr.shape[1] - 1 - ax
        fade = 1.0 if age < .17 else max(0.0, 1 - (age - .17) / .17)      # gone before the sheet's sparks reach its own floor line
        X, Y = m(x) - x0 - ax, GY - m(y) - y0 - ay
        x1, y1, x2, y2 = max(0, X), max(0, Y), min(vw, X + spr.shape[1]), min(vh, Y + spr.shape[0])
        if x1 >= x2 or y1 >= y2: continue
        src = spr[y1 - Y:y2 - Y, x1 - X:x2 - X].astype(np.float32); dst = out[y1:y2, x1:x2].astype(np.float32)
        sa = src[..., 3:] / 255 * fade; da = dst[..., 3:] / 255; oa = sa + da * (1 - sa)
        rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
        out[y1:y2, x1:x2] = np.dstack([rgb, oa * 255]).round().astype(np.uint8)
    out = np.roll(out, SHIFT[0], axis=0)
    return np.repeat(np.repeat(out, z, 0), z, 1) if z > 1 else out
def over(bg, fx):
    a = fx[..., 3:].astype(np.uint16); return ((fx[..., :3] * a + bg * (255 - a) + 127) // 255).astype(np.uint8)

MATTES = ('car', 'balcony_rail', 'shopfront', 'rubble')
def mattes(f, plate):
    """what may sit in front of a fighter, cut from the finished plate, so matte over plate changes nothing"""
    z, x0, y0, vw, vh = camera(f, ''); out = {}
    for name in MATTES:
        s = np.full((vh, vw, 3), KEY, np.uint8)
        if name == 'car' and 360 <= f < 660:
            spr, X, Y = ns['place_car'](f); put(s, spr, X, Y, x0, y0)
        elif name == 'shopfront' and 475 <= f < 660: put(s, ns['LAYERS']['foreground'], 0, 0, x0, y0)
        elif name == 'balcony_rail' and 480 <= f < 564:
            if BALC: balcony_put(s, f, x0, y0)
            else:
                xa, ya = m(16.3), GY - m(4.65); reg = W.B[ya:GY - m(3.52), xa:m(18.1)]
                iron = np.full(reg.shape, KEY, np.uint8); k = (reg.astype(int).sum(2) < 90) & (reg != K3).any(2); iron[k] = reg[k]
                put(s, iron, xa, ya, x0, y0)
        elif name == 'rubble' and f >= 660 and 'ST' in ns and 'chunks' in ns['ST']:
            keep = ns['FILL']; amt = float(np.interp(f, [660, 668, 679, 688, 696, 705], [0, .2, .4, .65, .85, 1.0]))
            ns['FILL'] = [p for p in keep if ns['profile'](p[0]) * amt * p[1] * .92 < 1.1]; ns['pile'](s, amt, x0, y0); ns['FILL'] = keep
            for c in OFF + [c for c in ns['ST']['chunks'] if c['state'] == 'rest']:
                if c['y'] <= 1.35: ns['piece'](s, ns['rot'](c['spr'], c['a']), c['x'], c['y'], x0, y0)
            lids(s, f, x0, y0)
        a = np.roll((s != K3).any(2).astype(np.uint8) * 255, SHIFT[0], axis=0)
        if z > 1: a = np.repeat(np.repeat(a, z, 0), z, 1)
        rgba = np.dstack([plate, a]); rgba[a == 0] = 0; out[name] = rgba
    return out

def boxes(f):
    """the placeholder positions render() draws, metres: who -> (x, feet, top, width)"""
    I, out = ns['interp'], {}
    if 420 <= f <= 487:
        x, top, w = I(ns['BK'], f); out['B'] = (x, 0, top, w)
    elif 643 <= f <= 662: x, top, bot, w = I(ns['TK'], f); out['B'] = (x, bot, top, w)
    elif f >= 708: x, top, bot, w = I(ns['RISE'], f); out['B'] = (x, bot, top, w)
    elif f <= 642: x, bot, top, w = story_box(f, BKS); out['B'] = (x, bot, top, w)
    if 420 <= f <= 487 or f >= 643: x, top, bot = I(ns['MK'], f); out['M'] = (x, bot, top, .55)
    else: x, bot, top, w = story_box(f, MKS); out['M'] = (x, bot, top, w)
    return out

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
    def enc(path, pix, codec): return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', pix, '-s', '1920x1080', '-r', '24', '-i', '-', *codec, path], stdin=subprocess.PIPE)
    h264 = ['-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p']
    out = dict(composite=enc(O + '/scene04_full.mp4', 'rgb24', h264), guide=enc(O + '/guide.mp4', 'rgb24', h264), plate=enc(O + '/plate.mp4', 'rgb24', h264),
               fx=enc(O + '/fx_alpha.mov', 'rgba', ['-c:v', 'qtrle', '-pix_fmt', 'argb']))
    for n in MATTES: out['matte_' + n] = enc(O + '/matte_%s.mov' % n, 'rgba', ['-c:v', 'qtrle', '-pix_fmt', 'argb'])
    small, diffs, prev, rows, fxn, seen = [], [], None, [], 0, {n: [] for n in MATTES}
    for f in range(768):
        tick(f)
        GUIDE[0] = True; g = ns['render'](f, 'full', check=(420 <= f <= 500))
        GUIDE[0] = False; plate = ns['render'](f, 'full')
        fx = fx_layer(f); comp, guide = over(plate, fx), over(g, fx); fxn += bool(fx[..., 3].any())
        if f == 652: comp, guide = comp // 2 + 128, guide // 2 + 128     # one white frame, as storyboard
        for name, v in (('composite', comp), ('guide', guide), ('plate', plate), ('fx', fx)): out[name].stdin.write(np.ascontiguousarray(v).tobytes())
        for n, v in mattes(f, plate).items():
            out['matte_' + n].stdin.write(np.ascontiguousarray(v).tobytes())
            if v[..., 3].any(): seen[n].append(f)
        s_ = cv2.resize(comp, (480, 270), interpolation=cv2.INTER_AREA)
        diffs.append(0 if prev is None else float(np.abs(s_.astype(int) - prev.astype(int)).mean())); prev = s_.astype(np.uint8); small.append(s_)
        if f == 0: cv2.imwrite(O + '/frame000.png', cv2.cvtColor(comp, cv2.COLOR_RGB2BGR))
        z, x0, y0 = camera(f, '')[:3]; bx = boxes(f)
        row = [f, '%.3f' % (f / 24), ns['shot'](f), z, x0, y0, SHIFT[0] * z]
        for who in 'BM':
            if who in bx:
                x, bot, top, w = bx[who]
                row += [round(x, 2), round(bot, 2), round(top, 2), round(w, 2), (m(x) - x0) * z, (GY - m(bot) - y0) * z, (GY - m(top) - y0) * z]
            else: row += [''] * 7
        rows.append(row + (['%s at x %.2f m, height %.2f m' % ('claw/guard' if HITS[f][2] == 'spark' else 'heavy hit', *HITS[f][:2])] if f in HITS else ['']))
    for name, p in out.items(): p.stdin.close(); assert p.wait() == 0, name
    np.savez_compressed(O + '/small.npz', small=np.array(small), diffs=np.array(diffs))
    import csv
    with open(os.path.join(O, 'positions.csv'), 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(['frame', 'time_s', 'shot', 'zoom', 'camera_x_artpx', 'camera_y_artpx', 'shake_y_screenpx'] +
                    [f'{w}_{k}' for w in ('beru', 'meruem') for k in ('x_m', 'feet_m', 'top_m', 'width_m', 'screen_x', 'screen_feet_y', 'screen_top_y')] + ['contact'])
        wr.writerows(rows)
    v8csv = os.path.join(V7, '..', 'Revision_v8_Scene04', 'handoff', 'Scene04_v8_character_positions.csv')
    print('positions identical to V8:', open(v8csv).read().split() == open(O + '/positions.csv').read().split())
    print('matte frames', {n: (v[0], v[-1], len(v)) if v else None for n, v in seen.items()}); assert all(seen.values())
    assert BALC['pixels'] > 500, 'balcony not found'
    assert len(OFF) > 50 and all(o['x'] + o['half'] <= 19.03 for o in OFF), len(OFF)
    print('ok; offcut pieces', len(OFF), 'still falling', sum(o['state'] == 'fall' for o in OFF), 'fx frames', fxn, 'lamp', ns['lamp_hit'])
