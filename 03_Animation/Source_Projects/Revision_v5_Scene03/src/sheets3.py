"""sheets3.py - key-frame contact sheets + character consistency sheets for Scene 2 (v4).  python3 sheets3.py OUT_ROOT"""
import sys, os, glob, importlib
sys.dont_write_bytecode = True
import numpy as np, cv2
from stage3 import *
OUT = os.path.join(sys.argv[1], 'sheets'); os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(OUT, '_stills'); os.makedirs(TMP, exist_ok=True)


def lab(img, text, y=22):
    cv2.putText(img, text, (8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(img, text, (8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)


def grid(cells, cols, path, w=640):
    h = int(w * 9 / 16); rows = (len(cells) + cols - 1) // cols
    sheet = np.zeros((rows * h, cols * w, 3), np.uint8)
    for i, (img, text) in enumerate(cells):
        c = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA); lab(c, text)
        sheet[(i // cols) * h:(i // cols + 1) * h, (i % cols) * w:(i % cols + 1) * w] = c
    cv2.imwrite(path, cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR))


KEYS = {   # output frame, caption
    'scene01': [(0, 'empty street'), (22, 'Beru drops in'), (60, 'Beru lands'), (150, 'Meruem enters'), (250, 'stand-off'), (330, 'rage transformation'),
                (366, 'first clash'), (395, 'tail sweep'), (410, 'flying kick vs guard'), (446, 'jab flurry parried'), (484, 'backhand throw'), (537, 'tail whip mid-dash'),
                (575, 'orb charge'), (612, 'beam'), (630, 'wall slam'), (700, 'survives in rubble')],
    'scene02': [(30, 'Beru climbs out'), (110, 'aerial pass'), (164, 'claw rake'), (198, 'tail strike'), (254, 'poison stab'), (290, 'wall slam'),
                (362, 'punch'), (416, 'catch'), (458, 'forearm ripped off'), (500, 'severed arm on the road'), (543, 'wing torn'), (590, 'aura / backhand'), (672, 'Rage Blast: aura gathers'), (692, 'Rage Blast: release flash'), (704, 'Rage Blast: aura shell'), (719, 'last frame')],
}
for name, keys in ((k, v) for k, v in KEYS.items() if k == 'scene02') if '--all' in sys.argv else []:
    mod = importlib.import_module(name)
    d = os.path.join(TMP, name); os.makedirs(d, exist_ok=True)
    render_scene(mod.sc, stills={f for f, _ in keys}, still_dir=d)
    cells = [(cv2.cvtColor(cv2.imread(os.path.join(d, '%s_%04d.png' % (name, f))), cv2.COLOR_BGR2RGB), 'f%d  %s' % (f, t)) for f, t in keys]
    grid(cells, 4, os.path.join(OUT, '%s_keyframes.png' % name))
    print('keyframe sheet', name)

# consistency: same sprite renderer, same scale K, wounds drawn as in the scenes
def sprite_row(mod, who, sim_frames):
    sc, sim = mod.sc, mod.shot.solve()
    cells = []
    for f in sim_frames:
        P, root, o, _ = sim[f][who]
        pt, o_un = RENDER[who](P, parts=None, k=K[who])
        img = pt.img.copy()
        draw_wounds(img, o_un, sc.wounds[who], f, BLOOD[who], K[who], P.get('yaw', 1.0))
        cells.append(img)
    return cells

rows = []
for who, nm in (('B', 'Beru'), ('M', 'Meruem')):
    for name, frames in (('scene01', [60, 200, 330, 395, 500, 640]), ('scene02', [20, 160, 300, 440, 560, 650])):
        mod = importlib.import_module(name)
        frames = [min(f, mod.shot.N - 1) for f in frames]
        rows.append((nm + ' - ' + name, sprite_row(mod, who, frames)))
def crop(img):
    ys, xs = np.where(img[..., 3] > 0)
    return img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
rows = [(t, [crop(c) for c in r]) for t, r in rows]
H = max(i.shape[0] for _, r in rows for i in r) + 6; W = max(i.shape[1] for _, r in rows for i in r) + 6
sheet = np.full((len(rows) * (H + 24), 6 * W, 3), 40, np.uint8)
for ri, (t, cells) in enumerate(rows):
    y0 = ri * (H + 24)
    bar = np.full((24, sheet.shape[1], 3), 40, np.uint8); lab(bar, t + '   (same sprite scale in every cell; wounds drawn as in the scene)', 17); sheet[y0:y0 + 24] = bar
    for ci, img in enumerate(cells):
        a = img[..., 3:4] / 255.0
        yb = y0 + 24 + H - 3; xb = ci * W + (W - img.shape[1]) // 2
        tile = sheet[yb - img.shape[0]:yb, xb:xb + img.shape[1]]
        tile[:] = (img[..., :3] * a + tile * (1 - a)).astype(np.uint8)
sheet = cv2.resize(sheet, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
cv2.imwrite(os.path.join(OUT, 'character_consistency.png'), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR))
print('consistency sheet', sheet.shape)
