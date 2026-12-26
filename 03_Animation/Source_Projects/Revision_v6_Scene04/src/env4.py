"""Scene 4 environment and collision tests (Car A, shopfront, B2 collapse). One continuous simulation, frames 420-767.
Fighters are labelled placeholder rectangles. Scenes 1-3 are only read."""
import os, sys, math, json, subprocess, numpy as np, cv2
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); O = os.path.join(ROOT, 'out')
V5 = os.path.join(ROOT, '..', 'Revision_v5_Scene03'); sys.path.insert(0, os.path.join(V5, 'src'))
from world3 import World, KEY, RUBBLE
from stage21 import PPM, CW, CH, GY, m, car, BAYER
K3 = np.array(KEY, np.uint8); G9 = 9.8 / 576.0; L, H = 4.4, 1.45

# ------------------------------------------------------------ Scene 3 end state
def scene_world(lamps):
    w = World(cars=(), lamps=lamps); w.load(O + '/scene03_world_end.npz'); return w
W = scene_world((2.0, 7.4, 16.8, 25.0)); NOLAMP = scene_world((2.0, 7.4, 25.0))
saved_G = np.load(O + '/scene03_ground_end.npy')
carbox = np.zeros((CH, CW), bool); carbox[GY - m(2):GY + 4, m(18.6):m(23.5)] = True
assert (saved_G[~carbox] == W.G[~carbox]).all(), 'ground layer differs from Scene 3 outside the parked car'
# severed forearm: a Scene 3 prop, not part of the world - carried over as pixels from the existing last frame
x0c, y0c, zc = json.load(open(O + '/scene03_end.json'))['cam']
raw = subprocess.run(['ffmpeg', '-v', 'error', '-sseof', '-0.2', '-i', V5 + '/out/scene03/scene03_clean.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
last = np.frombuffer(raw[-1920 * 1080 * 3:], np.uint8).reshape(1080, 1920, 3)[zc // 2::zc, zc // 2::zc]
base = W.compose(0, x0c, y0c, 1920 // zc, 1080 // zc)
d = (np.abs(last.astype(int) - base.astype(int)).max(2) > 30).astype(np.uint8)
region = np.zeros_like(d); region[820 // zc:892 // zc, 1266 // zc:1415 // zc] = 1
ys, xs = np.nonzero(d & region); W.D[ys + y0c, xs + x0c] = np.c_[last[ys, xs], np.full(len(ys), 255)]
NOLAMP.D[:] = W.D
B0 = W.B.copy()

def rng_(s): return np.random.default_rng(s)
def interp(K, f):
    ks = sorted(K); return tuple(np.interp(f, ks, [K[k][i] for k in ks]) for i in range(len(K[ks[0]])))
def put(img, spr, X, Y, x0, y0):
    """keyed sprite, top-left at world pixel (X,Y)"""
    h, w = spr.shape[:2]; X, Y = int(X - x0), int(Y - y0); mask = np.zeros(img.shape[:2], bool)
    a, b, c, e = max(0, X), max(0, Y), min(img.shape[1], X + w), min(img.shape[0], Y + h)
    if a < c and b < e:
        s = spr[b - Y:e - Y, a - X:c - X]; k = (s != K3).any(2); img[b:e, a:c][k] = s[k]; mask[b:e, a:c] = k
    return mask

# ------------------------------------------------------------ car sprites (the project's car()), local canvas 8x8 m
C = m(8); LX, BY = m(4) - m(L) // 2, m(4) + m(H) // 2       # left edge and wheel row inside the canvas
def P(a, b): return (LX + m(a), BY - m(b))
def intact():
    c = np.full((C, C, 3), KEY, np.uint8); car(c, LX, BY); return c
def dented():
    c = intact(); cv2.fillPoly(c, [np.array([P(a, b) for a, b in ((.25, .26), (.45, .52), (.75, .40), (.95, .50), (1.05, .26))])], (24, 40, 66))
    cv2.polylines(c, [np.array([P(.25, .28), P(.45, .52), P(.75, .40), P(.95, .50)])], False, (150, 160, 190), 1); return c
def wreck(flat=1.0):
    src = dented(); yy, xx = np.mgrid[0:C, 0:C].astype(np.float32)
    u = (xx - LX) / PPM; v = (BY - yy) / PPM
    su = u.copy(); sv = v.copy()
    zig = 0.035 * np.sin(v * 23) + 0.015 * np.sin(v * 57)
    rear, front = u < 1.2, u > 3.3
    su[rear] = 1.2 - (1.2 - u[rear] + zig[rear]) / 0.62          # rear end crumpled short
    su[front] = 3.3 + (u[front] - 3.3 + zig[front]) / 0.78
    crush = 0.34 * np.clip(1 - np.abs(u - 2.3) / 1.1, 0, 1) + 0.05 * np.sin(u * 14) * (np.abs(u - 2.3) < 1.0)
    roof = v > 0.9; sv[roof] = 0.9 + (v[roof] - 0.9) * 0.5 / np.maximum(0.12, 0.5 - crush[roof])
    sv = sv / flat
    c = cv2.remap(src, (LX + su * PPM).astype(np.float32), (BY - sv * PPM).astype(np.float32), cv2.INTER_NEAREST, borderValue=KEY)
    glass = (c == (24, 30, 52)).all(2) | (c == (110, 120, 170)).all(2); c[glass] = (10, 8, 16)
    r = rng_(8)
    for _ in range(26):                                        # shards left in the frames
        gy_, gx_ = np.nonzero(glass)
        if len(gy_) == 0: break
        i = r.integers(len(gy_)); p = (int(gx_[i]), int(gy_[i])); cv2.line(c, p, (p[0] + int(r.integers(-6, 7)), p[1] + int(r.integers(-6, 7))), (170, 200, 235), 1)
    body = (c != K3).any(2)
    def facet(pts, col):
        o = c.copy(); cv2.fillPoly(o, [np.array([P(a, b * flat) for a, b in pts])], col); c[body] = o[body]
    D_, M_, Lt = (26, 44, 72), (38, 68, 104), (104, 148, 196)
    for tri, col in ((((.2, .9), (.95, .62), (.3, .5)), D_), (((.95, .62), (.3, .5), (.9, .3)), M_), (((.95, .62), (1.35, .92), (1.2, .55)), Lt),
                     (((1.7, .75), (2.55, .42), (2.75, .8)), D_), (((1.7, .75), (2.55, .42), (1.75, .38)), M_), (((2.55, .42), (2.75, .8), (3.05, .5)), Lt),
                     (((3.4, .85), (4.1, .55), (3.45, .45)), D_), (((3.45, .85), (4.2, .8), (4.1, .55)), Lt)):
        facet(tri, col)
        o = c.copy(); cv2.polylines(o, [np.array([P(a, b * flat) for a, b in tri])], True, (14, 12, 26), 1); c[body] = o[body]
    cv2.fillPoly(c, [np.array([P(a, b * flat) for a, b in ((2.95, .92), (3.75, 1.3), (3.95, 1.16), (3.55, .88))])], (30, 54, 86))   # popped hood
    cv2.polylines(c, [np.array([P(a, b * flat) for a, b in ((2.95, .92), (3.75, 1.3), (3.95, 1.16), (3.55, .88))])], True, (12, 10, 22), 1)
    cv2.ellipse(c, P(.82, .30 * flat), (m(.36), m(.34 * flat)), 0, 180, 360, (14, 10, 20), -1)   # rear wheel torn off
    under_ = (np.arange(C)[:, None] > P(0, .30 * flat)[1]) & (np.abs(np.arange(C)[None, :] - P(.82, 0)[0]) <= m(.36)); c[under_] = KEY
    cv2.circle(c, P(.82, .30 * flat), m(.09), (150, 152, 168), -1)
    cv2.ellipse(c, P(3.4, .27), (m(.33), m(.26)), 18, 0, 360, (10, 8, 18), -1); cv2.ellipse(c, P(3.4, .27), (m(.15), m(.11)), 18, 0, 360, (150, 152, 168), -1)
    return c
INTACT, DENT, WRECK, FLAT = intact(), dented(), wreck(), wreck(.72)

def rotated(spr, a):
    q = round(a / 3) * 3                                        # 3-degree steps keep hard pixels
    return cv2.warpAffine(spr, cv2.getRotationMatrix2D((m(4), m(4)), -q, 1.0), (C, C), flags=cv2.INTER_NEAREST, borderValue=KEY)
def lows(spr):
    k = (spr != K3).any(2); cols = np.nonzero(k.any(0))[0]; mid = (cols[0] + cols[-1]) // 2
    return np.nonzero(k[:, :mid].any(1))[0].max(), np.nonzero(k[:, mid:].any(1))[0].max()
REST_A = min(range(-18, 19, 3), key=lambda a: (abs(lows(rotated(WRECK, a))[0] - lows(rotated(WRECK, a))[1]), abs(a)))

# Car A path: same arc and same end pose as the approved test, re-timed for weight
S_KEYS = {444: 0, 447: .045, 450: .14, 455: .36, 460: .55, 464: .65, 469: .80, 474: 1.0}
def smooth_s(f):
    ks = sorted(S_KEYS); return float(np.mean([np.interp(f + d, ks, [S_KEYS[k] for k in ks]) for d in (-.7, 0, .7)])) if 446 < f < 473 else float(np.interp(f, ks, [S_KEYS[k] for k in ks]))
def pivot_front(a):
    t = math.radians(a); return 23.2 - (L / 2) * math.cos(t) + (H / 2) * math.sin(t), (L / 2) * math.sin(t) + (H / 2) * math.cos(t)
def carpose(f):
    """sprite, angle, centre x (m), centre y (m above road) or None = sit on the ground"""
    if f < 432: return INTACT, 0, 21.0, H / 2
    if f <= 444:                                               # tail load: lift, suspension sag, heave
        a = float(np.interp(f, [431, 433, 436, 438, 444], [0, 1, 9, 8, 18])); x, y = pivot_front(a)
        return (DENT if f >= 434 else INTACT), a, x, y - (0.05 if f in (432, 433, 437, 438) else 0)
    if f <= 474:
        s = smooth_s(f); return DENT, 18 + 27 * s, 21.33 - 6.33 * s, 1.37 + 0.70 * s + 11.025 * s * (1 - s)
    if f <= 476: return WRECK, 45, 15.0, None                  # hit-stop
    if f <= 482:
        u = ((f - 476) / 6) ** 2; return WRECK, 45 + (REST_A - 45) * u, 15.0 - 0.4 * u, None
    x = 14.6; a = REST_A + {483: 4, 484: 6, 485: 4, 486: 0, 487: 2}.get(f, 0)
    spr = FLAT if f >= 678 else WRECK
    return spr, (REST_A if f >= 678 else a), x, None
def place_car(f):
    spr, a, x, y = carpose(f); r = rotated(spr, a)
    X = m(x) - C // 2
    if y is None:
        lo = max(lows(r)); Y = GY - 1 - lo
    else:
        Y = GY - m(y) - C // 2
        if f >= 432: Y = min(Y, GY - 1 - max(lows(r)))         # never sinks through the road
    return r, X, Y

# ------------------------------------------------------------ shopfront damage, separate layers (world pixels, B2 only)
def poly(pts): return np.array([(m(a), GY - m(b)) for a, b in pts])
def blank(): return np.full((CH, CW, 3), KEY, np.uint8)
CAV = [(12.55, .05), (12.35, 1.1), (12.9, 1.75), (12.6, 2.55), (13.3, 3.45), (13.9, 3.05), (14.5, 3.75), (14.95, 2.75), (15.75, 2.45), (15.35, 1.7), (16.05, 1.05), (15.8, .05)]
cavity = blank(); cv2.fillPoly(cavity, [poly(CAV)], (20, 15, 28)); cv2.fillPoly(cavity, [poly([(13.0, .05), (13.0, 2.2), (15.5, 2.2), (15.5, .05)])], (44, 34, 48))
cavity[(cavity != (44, 34, 48)).any(2) & (cavity != (20, 15, 28)).any(2)] = KEY
inner = blank()
for h in (.55, 1.15, 1.75): cv2.line(inner, *map(tuple, poly([(13.0, h), (15.4, h - .06)])), (46, 36, 52), 3)
for x in (13.3, 14.1, 15.0): cv2.line(inner, *map(tuple, poly([(x, .05), (x + .08, 2.0)])), (34, 26, 40), 3)
k = (inner != K3).any(2) & (cavity != K3).any(2); cavity[k] = inner[k]
concrete = blank(); r = rng_(17)
wall = tuple(int(c) for c in W.blds[2]['wall'])
ring = CAV + CAV[:1]
for p, q in zip(ring[:-1], ring[1:-1] + ring[:1]):
    for _ in range(5):
        t = r.random(); cx, cy = p[0] + (q[0] - p[0]) * t, max(.08, p[1] + (q[1] - p[1]) * t)
        s = r.uniform(.07, .2); pts = [(cx + r.uniform(-s, s), cy + r.uniform(-s, s)) for _ in range(4)]
        col = ((150, 144, 160), wall, (170, 150, 140), (96, 90, 112))[int(r.integers(4))]
        hull = cv2.convexHull(poly(pts).astype(np.int32)); cv2.fillPoly(concrete, [hull], col); cv2.polylines(concrete, [hull], True, (30, 22, 34), 1)
for sx, sy in ((12.6, 2.6), (13.4, 3.45), (14.5, 3.75), (15.75, 2.45), (16.05, 1.05), (12.35, 1.2)):
    x, y = sx, sy
    for _ in range(4):
        nx, ny = x + (x - 14.2) * r.uniform(.1, .25) + r.uniform(-.2, .2), y + (y - 1.2) * r.uniform(.1, .3) + r.uniform(-.1, .2)
        cv2.line(concrete, *map(tuple, poly([(x, y), (nx, ny)])), (22, 16, 30), 2); x, y = nx, ny
frame = blank()
for pts in ([(13.65, 2.45), (13.45, 1.7), (13.9, 1.15)], [(14.5, 2.45), (14.35, 2.0), (13.75, 1.85)], [(15.3, 2.45), (15.55, 1.6), (15.2, .9), (15.5, .5)], [(15.9, 2.45), (16.9, 2.45), (16.9, .5), (15.9, .5)]):
    cv2.polylines(frame, [poly(pts)], False, (20, 18, 32), 5); cv2.polylines(frame, [poly(pts)], False, (96, 100, 130), 1)
for x, h in ((15.9, 1.9), (16.4, 1.3), (16.2, 2.2)):
    for dx, dy in ((.4, .3), (-.3, .35), (.25, -.45), (-.35, -.2)):
        cv2.line(frame, *map(tuple, poly([(x, h), (x + dx, h + dy)])), (170, 200, 235), 1)
# awning: move the existing pixels so they droop from the right end
aw = None
ay0, ay1, ax0, ax1 = GY - m(3.1), GY - m(2.45), m(13.45), m(17.2)
reg = W.B[ay0:ay1, ax0:ax1]
stripes = ((np.abs(reg.astype(int) - (150, 56, 70)).sum(2) < 40) | (np.abs(reg.astype(int) - (196, 176, 170)).sum(2) < 40))
if stripes.sum() > 200:
    ys, xs = np.nonzero(stripes); ys, xs = ys + ay0, xs + ax0
    awning = blank(); hinge = xs.max()
    cut = xs < m(15.9)
    ny = (ys + (np.maximum(0, m(15.9) - xs) * 0.42).astype(int)); awning[np.minimum(ny[cut], GY - 1), xs[cut]] = W.B[ys[cut], xs[cut]]
    aw = (ys[cut], xs[cut])
else:
    awning = blank()
front = blank(); r = rng_(23)
for _ in range(95):
    cx = r.uniform(12.2, 16.3); s = r.uniform(.05, .17); cy = r.uniform(0, .16) + (r.random() < .25) * r.uniform(0, .25) * (cx < 13.4)
    hull = cv2.convexHull(poly([(cx + r.uniform(-s, s), max(0, cy + r.uniform(-s, s))) for _ in range(5)]).astype(np.int32))
    cv2.fillPoly(front, [hull], RUBBLE[int(r.integers(len(RUBBLE)))]); cv2.polylines(front, [hull], True, (34, 26, 40), 1)
cv2.polylines(front, [poly([(12.5, 2.3), (13.05, 1.35), (12.75, .9), (13.2, .1)])], False, (20, 18, 32), 5)
LAYERS = dict(cavity=cavity, concrete=concrete, frame=frame, awning=awning, foreground=front)

# ------------------------------------------------------------ particles
dust, bits = [], []; R = rng_(3)
def puff(x, y, n, r, spread, life, up=.012):
    for _ in range(n):
        dust.append([x + R.uniform(-spread, spread), max(.1, y + R.uniform(-.3, .6)), R.uniform(-.035, .035), R.uniform(0, up), r * R.uniform(.6, 1.3), 0, life * R.uniform(.7, 1.2), int(R.integers(0, 3))])
def chips(x, y, n, kind=0, vx=.09, vy=.12):
    for _ in range(n): bits.append([x, y, R.uniform(-vx, vx), R.uniform(-.02, vy), kind])
BITCOL = [(150, 120, 108), (175, 205, 240), (150, 144, 160), (60, 90, 130)]
def particles():
    for p in dust: p[0] += p[2]; p[1] += p[3]; p[2] *= .95; p[3] *= .94; p[4] += .018 if p[5] < 20 else .006; p[5] += 1
    dust[:] = [p for p in dust if p[5] < p[6]]
    for q in bits:
        q[0] += q[2]; q[1] += q[3]; q[3] -= G9
        if q[1] < .03 and q[3] < 0: q[1], q[2], q[3] = .03, 0, 0
def draw_particles(view, x0, y0, f, thin=False):
    vh, vw = view.shape[:2]
    den = np.zeros((vh, vw), np.float32); by, bx = np.ogrid[:vh, :vw]
    for px, py, _, _, r, age, life, col in dust:
        w = (1 - age / life) * min(1, (age + 2) / 6)
        for j, (ox, oy, rr) in enumerate(((0, 0, .8), (.55, .1, .55), (-.5, -.15, .6), (.15, .45, .45))):
            X, Y, Rr = m(px + ox * r * (1 if (col + j) % 2 else -1)) - x0, GY - m(py + oy * r) - y0, max(2, m(r * rr))
            a, b, c, e = max(0, X - Rr), max(0, Y - Rr), min(vw, X + Rr + 1), min(vh, Y + Rr + 1)
            if a < c and b < e: den[b:e, a:c] += w * .55 * np.clip(1 - ((bx[:, a:c] - X) ** 2 + (by[b:e] - Y) ** 2) / Rr ** 2, 0, 1).astype(np.float32)
    wx = (np.arange(vw) + x0) / PPM; cap = np.ones(vw)
    if f >= 690: cap[np.abs(wx - 15.0) < 1.4] = .3
    if f >= 708: cap[np.abs(wx - 15.0) < 1.4] = .18
    if f >= 730: cap = np.minimum(cap, .2)
    lvl = np.minimum(den * 14, 13 * cap[None, :])
    dm = BAYER[(np.arange(vh)[:, None] + y0) & 3, (np.arange(vw)[None, :] + x0) & 3] < lvl
    view[dm] = (104, 96, 118); view[dm & (den > .55)] = (122, 112, 132); view[dm & (den > 1.1)] = (150, 138, 148)
    for px, py, vx, vy, kind in bits:
        X, Y = m(px) - x0, GY - m(py) - y0
        if 0 <= X < vw - 5 and 0 <= Y < vh - 5:
            if kind == 1: cv2.line(view, (X, Y), (X + int(vx * 60) + 2, Y - int(vy * 30) - 1), BITCOL[1], 1)
            else: view[Y:Y + 4, X:X + (6 if kind == 3 else 4)] = BITCOL[kind]

# ------------------------------------------------------------ collapse
b = W.blds[2]; X0b, X1b, TOP = b['x0'], b['x1'], b['top']; assert b['floors'] == 5
cxm = (X0b + X1b) / 2 / PPM
FLOORS = [(0, 3.6), (3.6, 6.8), (6.8, 10.0), (10.0, 13.2), (13.2, (GY - TOP) / PPM)]
SPLIT = 10.0
ST = dict()          # filled at frame 640 from the facade as it stands then
def cut_chunks():
    tex = ST['tex']; h, wd = tex.shape[:2]; yy, xx = np.mgrid[0:h, 0:wd]; rng = rng_(31)
    jx = cv2.resize(rng.uniform(-14, 14, (h // 16 + 1, wd // 16 + 1)).astype(np.float32), (wd, h)); jy = cv2.resize(rng.uniform(-14, 14, (h // 16 + 1, wd // 16 + 1)).astype(np.float32), (wd, h))
    owner = -np.ones((h, wd), int); chunks = []
    for k, (lo, hi) in enumerate(FLOORS):
        r0, r1 = max(0, h - m(hi)), h - m(lo)
        seeds = [(rng.uniform(0, wd), rng.uniform(r0, r1)) for _ in range(18)]
        lab = np.stack([((xx[r0:r1] + jx[r0:r1] - sx) ** 2 + ((yy[r0:r1] + jy[r0:r1] - sy) * 1.5) ** 2) for sx, sy in seeds]).argmin(0)
        for i in range(18):
            ys, xs = np.nonzero(lab == i)
            if len(ys) < 60: continue
            a, bb, c, e = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            msk = lab[a:bb, c:e] == i; spr = np.full((bb - a, e - c, 3), KEY, np.uint8); spr[msk] = tex[r0 + a:r0 + bb, c:e][msk]
            owner[r0 + a:r0 + bb, c:e][msk] = len(chunks)
            chunks.append(dict(spr=spr, k=k, u=(c + e) / 2 / PPM - wd / 2 / PPM, h=(h - (r0 + (a + bb) / 2)) / PPM, hh=(bb - a) / 2 / PPM,
                               state='built', jit=float(rng.uniform(0, .9)), vx=rng.uniform(-.025, .025), w=rng.uniform(-2.2, 2.2), a=0.0))
    ys, xs = np.nonzero((tex != K3).any(2) & (owner >= 0))
    ST.update(chunks=chunks, pix=(ys, xs, owner[ys, xs], (xs - wd / 2) / PPM, (h - ys) / PPM))
def pose(f):
    """lean (m at roof), twist (fraction of width lost at roof), one-side drop, stack drop (m), split angle (deg), split gap"""
    lean = float(np.interp(f, [652, 658, 664, 676, 690, 710], [0, -.12, -.45, -.65, -.7, -.7]))
    tw = float(np.interp(f, [654, 664, 680, 710], [0, .05, .12, .13]))
    tilt = float(np.interp(f, [656, 664, 680, 710], [0, .035, .06, .07]))
    t = max(0, f - 663); D = 0.5 * 0.82 * G9 * t * t
    psi = float(np.interp(f, [674, 682, 694, 710], [0, 2.5, 8, 11]))
    gap = float(np.interp(f, [674, 682, 694], [0, .18, .5]))
    return lean, tw, tilt, D, psi, gap
def world_of(u, h, f, jag=None):
    """local facade coords -> world metres, for the standing part"""
    lean, tw, tilt, D, psi, gap = pose(f); hr = np.clip(h / 17.0, 0, 1)
    x = cxm + u * (1 - tw * hr) + lean * hr ** 1.3
    y = h - D - tilt * u * np.clip(h / 6.0, 0, 1)
    ang = np.zeros_like(np.asarray(h, float)) + math.degrees(math.atan(tilt))
    top = np.asarray(h) > SPLIT + (0 if jag is None else jag)
    if psi > 0:
        t = math.radians(-psi); ox, oy = cxm + lean * (SPLIT / 17) ** 1.3 + 2.6, SPLIT - D
        rx = ox + (x - ox) * math.cos(t) - (y - oy) * math.sin(t)
        ry = oy + (x - ox) * math.sin(t) + (y - oy) * math.cos(t) + gap
        x = np.where(top, rx, x); y = np.where(top, ry, y); ang = np.where(top, ang - psi, ang)
    return np.clip(x, 11.42, 19.0), y, ang
def profile(x):
    if x < 11.3 or x > 18.9: return 0.0
    edge = min(1, (x - 11.3) / 1.2, (18.9 - x) / 1.0); dip = max(0, 1 - abs(x - 15.0) / 1.7)
    return 3.0 * edge * (1 - 0.62 * min(1, dip * 1.6))
def slab(seed):
    r = rng_(seed); w, h = int(r.integers(40, 90)), int(r.integers(9, 15))
    s = np.full((h, w, 3), (148, 142, 156), np.uint8); s[:2] = (188, 182, 196); s[-3:] = (92, 86, 104)
    for x in range(6, w - 4, 14): s[3:-3, x:x + 2] = (120, 114, 130)
    cv2.line(s, (0, h // 2), (7, h // 2 - 2), (60, 40, 36), 1); cv2.fillPoly(s, [np.array([(w, 0), (w - 9, h // 2), (w, h)])], KEY); return s
slabs = []
def collapse_step(f):
    impacts = ST.setdefault('impacts', {})
    for c in ST['chunks']:
        lo = FLOORS[c['k']][0]
        if c['state'] == 'built' and f >= 660:
            x, y, ang = world_of(c['u'], c['h'], f)
            base_now = y - (c['h'] - lo)
            if (c['k'] == 0 and f >= 660 + int(c['jit'] * 5)) or (c['k'] and base_now <= 2.0 + c['jit']):
                _, _, _, D, _, _ = pose(f); _, _, _, Dp, _, _ = pose(f - 1)
                c.update(state='fall', x=float(x), y=max(float(y), c['hh']), a=float(ang), vy=-(D - Dp) * .35, relf=f,
                         rest=profile(float(x)) * R.uniform(0, .82), vx=c['vx'] + (float(x) - 15.2) * .004)
                if R.random() < .3: chips(c['x'], c['y'], 6, 1 if R.random() < .5 else 0)
                if R.random() < .35: puff(c['x'], max(.3, c['y']), 1, .6, .3, 26, .01)
        elif c['state'] == 'fall':
            c['vy'] -= G9; c['x'] += c['vx']; c['y'] += c['vy']; c['a'] += c['w']
            half = c['spr'].shape[1] / 2 / PPM; c['x'] = min(18.95 - half, max(11.42 + half, c['x']))
            floor = c['rest'] + c['hh'] * .45
            if c['y'] <= floor:
                c['y'] = floor; c['state'] = 'rest'; c['a'] += R.uniform(-25, 25); c['landed'] = f; impacts.setdefault(c['k'], []).append(f)
                if R.random() < .55: puff(c['x'], max(.2, c['rest']), 2, .5 + .08 * c['k'], .3, 34, .02)
                chips(c['x'], c['rest'] + .3, 4)
                s = c['spr']
                if s.shape[0] > 60 and s.shape[1] > 50: c['spr'] = s[-int(s.shape[0] * R.uniform(.45, .75)):, :int(s.shape[1] * R.uniform(.55, .9))]
    # concrete floor slabs shed as each floor gives way
    for k in range(1, 5):
        rel = [c.get('relf') for c in ST['chunks'] if c['k'] == k and c.get('relf')]
        if rel and min(rel) == f:
            for i, u in enumerate((-2.3, 0.2, 2.2)):
                x, y, ang = world_of(u, FLOORS[k][0] + .1, f)
                slabs.append(dict(spr=slab(k * 10 + i), x=float(x), y=max(1.0, float(y)), a=float(ang), vy=-.05, vx=u * .006, w=R.uniform(-3, 3), rest=profile(float(x)) * R.uniform(.35, .85), state='fall'))
    for s in slabs:
        if s['state'] == 'fall':
            s['vy'] -= G9; s['x'] = min(18.2, max(12.0, s['x'] + s['vx'])); s['y'] += s['vy']; s['a'] += s['w']
            if s['y'] <= s['rest'] + .1: s['y'] = s['rest'] + .1; s['state'] = 'rest'; puff(s['x'], s['y'], 2, .5, .3, 30)
def rot(spr, a, outline=True):
    pad = int(math.hypot(*spr.shape[:2])) + 2; cv = np.full((pad, pad, 3), KEY, np.uint8); oy, ox = (pad - spr.shape[0]) // 2, (pad - spr.shape[1]) // 2
    cv[oy:oy + spr.shape[0], ox:ox + spr.shape[1]] = spr
    out = cv2.warpAffine(cv, cv2.getRotationMatrix2D((pad / 2, pad / 2), round(a / 6) * 6, 1), (pad, pad), flags=cv2.INTER_NEAREST, borderValue=KEY)
    if outline:
        k = (out != K3).any(2).astype(np.uint8); out[(k & ~cv2.erode(k, np.ones((3, 3), np.uint8))) > 0] = (30, 24, 36)
    return out
def piece(view, spr, x, y, x0, y0):
    top = GY - m(y) - spr.shape[0] // 2
    put(view, spr[:max(0, GY + 2 - top)], m(x) - spr.shape[1] // 2, top, x0, y0)     # nothing sinks into the road
def standing(view, f, x0, y0):
    ys, xs, own, u, h = ST['pix']; ch = ST['chunks']
    built = np.array([c['state'] == 'built' for c in ch]); keep = built[own]
    if not keep.any(): return
    jag = np.interp(u, np.linspace(-3.6, 3.6, 19), rng_(12).uniform(-.55, .55, 19))   # irregular break line
    x, y, _ = world_of(u[keep], h[keep], f, jag[keep]); cols = ST['tex'][ys[keep], xs[keep]].copy()
    if f >= 660:                                                # crack lines on the floor about to give way
        kk = np.array([c['k'] for c in ch])[own]; nextk = kk[keep].min()
        o = own.reshape(-1); edge = np.zeros(len(o), bool); edge[1:] = o[1:] != o[:-1]
        cols[edge[keep] & (kk[keep] <= nextk + (1 if f >= 668 else 0))] = (22, 16, 30)
    X = (x * PPM).astype(int) - x0; Y = (GY - y * PPM).astype(int) - y0
    vh, vw = view.shape[:2]
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        ok = (X + dx >= 0) & (X + dx < vw) & (Y + dy >= 0) & (Y + dy < min(vh, GY - y0))
        view[Y[ok] + dy, X[ok] + dx] = cols[ok]
FILL = [(rng_(41 + i).uniform(11.45, 18.8), rng_(900 + i).uniform(0, 1), int(rng_(i).integers(5, 15)), int(rng_(77 + i).integers(0, len(RUBBLE)))) for i in range(1100)]
def pile(view, amt, x0, y0):
    for x, u, sz, c in FILL:
        top = profile(x) * amt
        if top < .05: continue
        X, Y = m(x) - x0, GY - m(u * top * .92) - y0
        cv2.rectangle(view, (X - sz // 2, Y - sz // 2), (X + sz // 2, Y + sz // 3), RUBBLE[c], -1); cv2.line(view, (X - sz // 2, Y - sz // 2), (X + sz // 2, Y - sz // 2), (170, 164, 184), 1)

# ------------------------------------------------------------ placeholders (not character art)
MK = {420: (18.2, 1.70, 0), 431: (18.2, 1.60, 0), 437: (18.45, 1.50, 0), 441: (18.45, 1.20, 0), 462: (18.45, 1.20, 0), 470: (18.7, 1.55, 0), 474: (18.8, 1.70, 0), 500: (18.8, 1.70, 0), 643: (17.0, 1.70, 0), 655: (17.0, 1.7, 0), 665: (17.0, 1.3, 0), 668: (17.2, 1.8, .15), 674: (18.3, 2.2, .55), 682: (19.5, 1.2, 0), 696: (19.5, 1.7, 0), 767: (19.5, 1.7, 0)}
# x, top, width: lower first (446-450), then slide, rise past the landing zone
BK = {420: (14.8, 1.9, .7), 438: (15.1, 1.8, .7), 446: (15.3, 1.45, .8), 450: (15.5, 1.0, 1.0), 456: (15.8, .75, 1.3), 464: (16.5, .75, 1.3), 470: (17.4, .75, 1.3), 473: (17.8, .95, 1.1), 478: (17.9, 1.9, .7), 500: (17.9, 1.9, .7)}
TK = {643: (17.8, 2.5, 1.8, 1.6), 652: (15.0, 1.8, 1.0, 1.5), 662: (15.0, 1.3, .7, 1.5)}
RISE = {708: (15.0, 1.6, 1.2, 1.3), 714: (15.0, 1.8, 1.2, 1.3), 720: (15.0, 2.4, 1.2, 1.0), 723: (15.0, 2.4, 1.2, 1.0), 727: (15.0, 2.0, 1.2, 1.1), 729: (15.0, 2.0, 1.2, 1.1), 740: (15.0, 3.2, 1.2, .7), 767: (15.0, 3.2, 1.2, .7)}
def block(view, x, top, w, x0, y0, col, label, bottom=0.0, fill=False, shade=None):
    a = (m(x - w / 2) - x0, GY - m(top) - y0); bb = (m(x + w / 2) - x0, GY - m(bottom) - y0)
    mask = np.zeros(view.shape[:2], np.uint8); cv2.rectangle(mask, a, bb, 1, -1); mask = mask > 0
    if fill:
        view[mask] = (view[mask] * .55 + np.array(col) * .45).astype(np.uint8)
        if shade is not None: s = mask & shade; view[s] = (view[s] * .45).astype(np.uint8)
    cv2.rectangle(view, a, bb, col, 2); cv2.putText(view, label, (a[0], a[1] - 5), 0, .45, col, 1, cv2.LINE_8)
    return mask

# ------------------------------------------------------------ one world frame
def camera(f, cam):
    if cam == 'car': z, x0, y0 = 2, m(10.0), GY + m(1.0) - 540
    elif cam == 'shop': z = 3; x0, y0 = m(10.9), GY + m(.8) - 360
    elif 660 <= f < 708: z, x0, y0 = 1, 0, GY + m(.75) - 1080
    else: z = 2; x0, y0 = m(17.25) - 480, GY + m(1.0) - 540
    return z, x0, y0, 1920 // z, 1080 // z
lamp_hit = [None]; stump = [9.0]
log = []
def render(f, cam, check=False):
    z, x0, y0, vw, vh = camera(f, cam)
    world = W if (lamp_hit[0] is None or f < lamp_hit[0]) else NOLAMP
    spr, X, Y = place_car(f)
    collapsing = f >= 640 and 'chunks' in ST
    view = world.compose(f, x0, y0, vw, vh).copy()
    front_m = world.mG[y0:y0 + vh, x0:x0 + vw] | (world.D[y0:y0 + vh, x0:x0 + vw, 3] > 0)
    under = view.copy()                                          # things that live on the facade plane
    if collapsing:
        standing(under, f, x0, y0)
        if f < 664:
            for key in ('cavity', 'concrete', 'frame', 'awning'): put(under, LAYERS[key], 0, 0, x0, y0)
        for c in sorted((c for c in ST['chunks'] if c['state'] == 'fall'), key=lambda c: -c['k']): piece(under, rot(c['spr'], c['a']), c['x'], c['y'], x0, y0)
    elif f >= 475:
        for key in ('cavity', 'concrete', 'frame', 'awning'): put(under, LAYERS[key], 0, 0, x0, y0)
    view[~front_m] = under[~front_m]
    # car shadow on the ground
    k = (spr != K3).any(2); cols_ = np.nonzero(k.any(0))[0]
    sx0, sx1 = X + cols_[0], X + cols_[-1]; alt = max(0, (GY - (Y + np.nonzero(k.any(1))[0].max())) / PPM)
    shade = None
    if 434 <= f < 475:
        shade = np.zeros((vh, vw), np.uint8)
        cv2.ellipse(shade, ((sx0 + sx1) // 2 - x0, GY + 4 - y0), (int((sx1 - sx0) / 2 * (1 - .05 * alt)), 11), 0, 0, 360, 1, -1); shade = shade > 0
        strength = max(.3, .75 - .1 * alt); view[shade] = (view[shade] * (1 - strength)).astype(np.uint8)
        col_shade = np.zeros((vh, vw), bool); col_shade[:, max(0, sx0 - x0):max(0, sx1 - x0)] = True
    else:
        col_shade = None
    cm = put(view, spr, X, Y, x0, y0)
    if f >= 475 and f < 640:                                      # rear end is inside the shop: darken it there
        cav = np.zeros((CH, CW), np.uint8); cv2.fillPoly(cav, [poly(CAV)], 1)
        inside = cm & (cav[y0:y0 + vh, x0:x0 + vw] > 0) & (np.arange(vw)[None, :] + x0 < m(13.7))
        view[inside] = (view[inside] * .5).astype(np.uint8)
        rim = cm & ~np.roll(cm, 1, axis=0); view[rim] = (150, 186, 224)
        put(view, LAYERS['foreground'], 0, 0, x0, y0)
    if collapsing:
        amt = float(np.interp(f, [660, 668, 679, 688, 696, 705], [0, .2, .4, .65, .85, 1.0]))
        if f >= 660:
            pile(view, amt, x0, y0)
            for c in sorted((c for c in ST['chunks'] if c['state'] == 'rest'), key=lambda c: -c['y']): piece(view, rot(c['spr'], c['a']), c['x'], c['y'], x0, y0)
        elif f < 660:
            put(view, LAYERS['foreground'], 0, 0, x0, y0)
        for s in slabs: piece(view, rot(s['spr'], s['a']), s['x'], s['y'], x0, y0)
        if f >= 696:
            for r_, col in ((.31, (10, 8, 18)), (.15, (150, 152, 168))): cv2.circle(view, (m(13.1) - x0, GY - m(.45) - y0), m(r_), col, -1)
    if lamp_hit[0] and f >= lamp_hit[0]:                          # snapped pole: stump and falling head
        h0 = max(.5, lamp_hit[1]); s = (m(16.8) - x0, GY - y0)
        sh = min(h0, stump[0], .9 if collapsing and f >= 672 else 9)
        lean_ = min(.5, max(0, h0 - sh) * .12)
        cv2.line(view, s, (s[0] - m(lean_), GY - m(sh) - y0), (18, 16, 30), 6)
        t = (f - lamp_hit[0]) / 24; drop = min(h0 - .12, 4.9 * t * t); ang = min(1.5, 2.2 * t * t + 1.2 * t)
        bs = (m(16.8) - x0 + int(m(.9) * min(t, .8)), GY - m(h0 - drop) - y0); ln = m(5.2 - h0)
        tip = (int(bs[0] + ln * math.sin(ang)), int(bs[1] - ln * math.cos(ang)))
        if not (collapsing and f >= 672):
            cv2.line(view, bs, tip, (18, 16, 30), 6); cv2.rectangle(view, (tip[0] - 8, tip[1] - 3), (tip[0] + 8, tip[1] + 3), (255, 224, 150), -1)
    if 475 <= f < 640:                                            # detached rear wheel rolls away
        t = (f - 475) / 24; wx = max(10.6, 13.2 - 2.4 * t + .5 * t * t); c_ = (m(wx) - x0, GY - m(.31) - y0)
        for r_, col in ((.31, (10, 8, 18)), (.15, (150, 152, 168))): cv2.circle(view, c_, m(r_), col, -1)
        cv2.line(view, c_, (int(c_[0] + m(.27) * math.cos(t * 11)), int(c_[1] - m(.27) * math.sin(t * 11))), (10, 8, 18), 2)
    draw_particles(view, x0, y0, f)
    # placeholders
    mm = bm = None
    if f <= 500 or 643 <= f:
        if 643 <= f <= 662: x, top, bot, w_ = interp(TK, f); bm = block(view, x, top, w_, x0, y0, (255, 190, 90), 'B block', bot, fill=True)
        elif f >= 708: x, top, bot, w_ = interp(RISE, f); bm = block(view, x, top, w_, x0, y0, (255, 190, 90), 'B block', bot, fill=True)
        elif f <= 500: x, top, w_ = interp(BK, f); bm = block(view, x, top, w_, x0, y0, (255, 190, 90), 'B block', fill=True, shade=col_shade)
        x, top, bot = interp(MK, f); mm = block(view, x, top, .55, x0, y0, (120, 255, 160), 'M block', bot)
        if 432 <= f <= 447:                                       # tail reach marker to the car's rear underside (max 1.2 m)
            a = math.radians(round(carpose(f)[1] / 3) * 3); cx_, cy_ = X + C // 2, Y + C // 2
            lx, ly = -1.85, -.42
            rear = ((cx_ + (lx * math.cos(a) - ly * math.sin(a)) * PPM) / PPM, (GY - (cy_ - (lx * math.sin(a) + ly * math.cos(a)) * PPM)) / PPM)
            root = (interp(MK, f)[0] + .1, .8); dist_ = math.dist(root, rear); kk = min(1, 1.2 / dist_)
            end = (root[0] + (rear[0] - root[0]) * kk, root[1] + (rear[1] - root[1]) * kk)
            cv2.line(view, (m(root[0]) - x0, GY - m(root[1]) - y0), (m(end[0]) - x0, GY - m(end[1]) - y0), (120, 255, 160), 4)
            if check: log.append(('tail', f, round(dist_, 2)))
    if check and cam == 'car':
        dist = cv2.distanceTransform((~cm).astype(np.uint8), cv2.DIST_L2, 3)
        for name, msk in (('M', mm), ('B', bm)):
            ov = int((cm & msk).sum()); log.append((name, f, -ov if ov else round(float(dist[msk].min()) / PPM, 2)))
        log.append(('car', f, round(alt, 2)))
    shake = 0
    for t_, a_ in ((474, 11), (480, 5), (652, 8), (660, 4), (668, 6), (688, 7), (698, 8), (708, 6), (718, 7)):
        if 0 <= f - t_ < 6: shake = max(shake, int(a_ * (1 - (f - t_) / 6)))
    if shake: view = np.roll(view, shake if f % 2 else -shake, axis=0)
    cv2.putText(view, 'ENVIRONMENT TEST  frame %d' % f, (10, 20), 0, .5, (255, 255, 255), 1)
    return np.ascontiguousarray(view if z == 1 else np.repeat(np.repeat(view, z, 0), z, 1))

# ------------------------------------------------------------ simulate
def step(f):
    particles()
    if f == 433: puff(19.3, .2, 3, .25, .3, 22); chips(19.3, .4, 8, 2, .04, .08)
    if f in (437, 440, 443, 446): puff(18.3, .1, 2, .22, .2, 18)          # M braces
    if lamp_hit[0] is not None and f < 475:
        spr, X, Y = place_car(f); k = (spr != K3).any(2)[:, max(0, m(16.8) - 2 - X):max(0, m(16.8) + 8 - X)]
        if k.any(): stump[0] = min(stump[0], max(.3, (GY - (Y + np.nonzero(k.any(1))[0].max())) / PPM))
    if lamp_hit[0] is None and 444 < f < 475:
        spr, X, Y = place_car(f); k = (spr != K3).any(2)
        ly0, px = GY - m(5.2), m(16.8)
        sub = k[max(0, ly0 - Y):max(0, GY - Y), max(0, px - 2 - X):max(0, px + 8 - X)]
        if sub.any():
            ys = np.nonzero(sub.any(1))[0]; low = (GY - (Y + max(0, ly0 - Y) + ys.max())) / PPM
            lamp_hit[0] = None; lamp_hit[:] = [f, round(low, 2)]; chips(16.8, low, 14, 1)
    if f == 475:
        chips(16.3, .15, 30, 2); chips(13.4, 3.2, 45, 0, .1, .1); chips(14.6, 1.5, 120, 1, .14, .14); chips(14.6, 1.2, 25, 3, .1, .13); chips(13.0, 2.6, 30, 2)
        for x_, y_, n_ in ((16.2, .2, 6), (13.2, 3.0, 5), (14.6, 1.4, 4)): puff(x_, y_, n_, .4, .35, 20)
        if aw is not None:
            W.B[aw] = W.B[aw[0].min() - 2, aw[1]]; NOLAMP.B[aw] = W.B[aw]      # original awning pixels move to its own layer
    if f in (481, 483): puff(13.0, .2, 3, .32, .4, 18); puff(16.2, .2, 2, .3, .3, 16); chips(13.0, .2, 14, 2, .06, .08)
    if f == 640:
        ST['tex'] = W.B[TOP:GY, X0b:X1b].copy(); cut_chunks()
        for w_ in (W, NOLAMP): w_.B[TOP:GY, X0b:X1b] = KEY; w_.mB = (w_.B != KEY).any(2); w_.D[:GY - 20, X0b:X1b] = 0
    if f == 652: chips(15.0, 1.6, 50, 1); puff(15.0, 1.2, 6, .5, .6, 36)
    if f == 660:
        for x_ in (12.3, 13.4, 16.6, 17.8): puff(x_, .5, 5, .55, .4, 50)
        chips(13.5, 1.6, 40, 1); chips(16.5, 1.6, 40, 1)
    if f >= 660: collapse_step(f)

def video(path, frames):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for v in frames: p.stdin.write(v.tobytes())
    p.stdin.close(); assert p.wait() == 0
def sheet(path, frames, first, picks, cols=3, w=640):
    t = []
    for f in picks:
        s = cv2.resize(frames[f - first], (w, w * 9 // 16), interpolation=cv2.INTER_AREA).copy(); cv2.putText(s, str(f), (8, 44), 0, .9, (255, 255, 0), 2); t.append(s)
    while len(t) % cols: t.append(np.zeros_like(t[0]))
    cv2.imwrite(path, cv2.cvtColor(np.vstack([np.hstack(t[i:i + cols]) for i in range(0, len(t), cols)]), cv2.COLOR_RGB2BGR))

car_f, shop_f, col_f = [], [], []
for f in range(420, 768):
    step(f)
    if f <= 500: car_f.append(render(f, 'car', check=True))
    if 464 <= f <= 500: shop_f.append(render(f, 'shop'))
    if f >= 640: col_f.append(render(f, 'col', check=True))
video(O + '/car_a_collision.mp4', car_f); sheet(O + '/car_a_frames.png', car_f, 420, [431, 436, 443, 447, 452, 458, 463, 468, 472, 474, 479, 500])
video(O + '/shopfront_destruction.mp4', shop_f); video(O + '/shopfront_destruction_half_speed.mp4', [v for v in shop_f for _ in (0, 1)])
sheet(O + '/shopfront_frames.png', shop_f, 464, [468, 472, 474, 476, 479, 482, 485, 490, 500])
video(O + '/collapse_v6.mp4', col_f); sheet(O + '/collapse_v6_frames.png', col_f, 640, [650, 660, 668, 674, 680, 686, 692, 698, 704, 708, 720, 727, 732, 740, 767])
# separate layers, transparent PNGs cropped to the B2 ground floor
os.makedirs(O + '/layers', exist_ok=True)
crop = (slice(GY - m(4.4), GY + 8), slice(m(10.9), m(17.9)))
def rgba(img): return cv2.cvtColor(np.dstack([img, ((img != K3).any(2) * 255).astype(np.uint8)]), cv2.COLOR_RGBA2BGRA)
os.makedirs(O + '/layers', exist_ok=True)
for name, img in LAYERS.items(): cv2.imwrite(O + '/layers/shop_%s.png' % name, rgba(img[crop]))
for name, spr in (('car_intact', INTACT), ('car_dented', DENT), ('car_wreck', WRECK), ('car_wreck_flattened', FLAT)):
    ys, xs = np.nonzero((spr != K3).any(2)); cv2.imwrite(O + '/layers/%s.png' % name, rgba(spr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]))

# ------------------------------------------------------------ checks
res = {}
for n in ('M', 'B'):
    v = [(x[2], x[1]) for x in log if x[0] == n and 432 <= x[1] <= 500]
    res[n + '_min_clearance_m'] = min(v); res[n + '_overlap_frames'] = [f for c, f in v if c < 0]
res['tail_reach_m'] = [(x[1], x[2]) for x in log if x[0] == 'tail'][::3]
res['lamp_hit_frame_height'] = list(lamp_hit); res['lamp_stump_after_crash_m'] = round(min(stump[0], lamp_hit[1]), 2); res['rest_angle'] = REST_A
spr, X, Y = place_car(500); lo = lows(spr); res['wreck_lowest_row_vs_road_px'] = [int(Y + lo[0] - GY), int(Y + lo[1] - GY)]
assert -12 <= min(res['wreck_lowest_row_vs_road_px']) and max(res['wreck_lowest_row_vs_road_px']) <= 0, 'wreck not grounded'
res['wreck_span_m'] = [round((X + np.nonzero((spr != K3).any(2).any(0))[0][i]) / PPM, 2) for i in (0, -1)]
res['floor_break_frames'] = {k + 1: [min(c['relf'] for c in ST['chunks'] if c['k'] == k), max(c['relf'] for c in ST['chunks'] if c['k'] == k)] for k in range(5)}
res['last_impact'] = max(max(v) for v in ST['impacts'].values()); res['chunks'] = len(ST['chunks']); res['slabs'] = len(slabs)
res['chunks_not_landed'] = sum(c['state'] != 'rest' for c in ST['chunks'])
res['rubble_right_edge_m'] = round(max(c['x'] + c['spr'].shape[1] / 2 / PPM for c in ST['chunks']), 2)
others = np.ones(CW, bool); others[X0b:X1b] = False
res['other_building_pixels_changed'] = int((W.B[:, others] != B0[:, others]).any(2).sum())
res['awning_layer_pixels'] = int((LAYERS['awning'] != K3).any(2).sum())
json.dump(res, open(O + '/qa_checks.json', 'w'), indent=1, default=int); print(json.dumps(res, default=int))
