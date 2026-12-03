"""Exports pose sheets + Beru injury-state variants as transparent PNG (native res and x3 nearest). shortcut: wound/blood overlays not baked into sheets, see render."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
from scene02 import BP, MP, B, M
from pixrig import render_beru, render_meruem

OUT = os.path.join(HERE, '..', 'assets', 'sprites'); os.makedirs(OUT, exist_ok=True)

def tile(img):
    ys, xs = np.where(img[..., 3] > 0)
    return img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

def sheet(items, path, cols=6):
    tiles = [tile(i) for i in items]
    cw = max(t.shape[1] for t in tiles) + 8; ch = max(t.shape[0] for t in tiles) + 8
    rows = (len(tiles) + cols - 1) // cols
    S = np.zeros((rows * ch, cols * cw, 4), np.uint8)
    for i, t in enumerate(tiles):
        r, c = divmod(i, cols); S[r * ch + 4:r * ch + 4 + t.shape[0], c * cw + 4:c * cw + 4 + t.shape[1]] = t
    im = Image.fromarray(S); im.save(path)
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(path.replace('.png', '_x3.png'))

def pose_img(fn, P): return fn(P)[0].img

bn = list(BP); mn = list(MP)
sheet([pose_img(render_beru, B(**BP[k])) for k in bn], os.path.join(OUT, 'beru_poses.png'))
sheet([pose_img(render_meruem, M(**MP[k])) for k in mn], os.path.join(OUT, 'meruem_poses.png'))
# Beru injury continuity states (for Scene 3): intact, poisoned-arm stump A, torn wing, both
inj = [B(), B(sevA=1), B(wtear=1), B(sevA=1, wtear=1, regen=.4)]
sheet([pose_img(render_beru, P) for P in inj], os.path.join(OUT, 'beru_injury_states.png'), cols=4)
open(os.path.join(OUT, 'index.txt'), 'w').write('beru_poses: ' + ', '.join(bn) + '\nmeruem_poses: ' + ', '.join(mn) +
  '\nberu_injury_states: intact | right-forearm severed (sevA) | wing torn | severed+torn+regen 40%\n')
print(bn, mn)
