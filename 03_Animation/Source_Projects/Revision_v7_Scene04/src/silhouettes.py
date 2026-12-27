"""Collision check of the existing Beru/Meruem artwork against approved Car A. Numbers only: the sprites are rendered in
memory by Scene 3's own code (read only), used as 1-bit masks, and never saved or drawn into any output."""
import os, sys, json, numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, '..', 'out')
V5 = os.path.join(HERE, '..', '..', 'Revision_v5_Scene03', 'src'); sys.path.insert(0, V5); sys.path.insert(0, HERE)
import cv2
import stage3, scene03
import scene4_full as S4
PPM = stage3.PPM
poses = {'B': {}, 'M': {}}
real_place = stage3.place
def place(img, root):
    px, py = real_place(img, root)
    c_ = sys._getframe(1)
    if c_.f_code.co_name != 'render_scene': return px, py
    who = c_.f_locals['w']
    a = img[..., 3] > 0 if img.ndim == 3 and img.shape[2] == 4 else (img != np.array(stage3.KEY)).any(2)
    ys, xs = np.nonzero(a); crop = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    off = int(round(px + xs.min() - root[0] * PPM / stage3.U))           # left edge relative to the root
    poses[who].setdefault((crop.shape, off, np.packbits(crop).tobytes()), (crop, off))
    return px, py
stage3.place = place
stage3.cv2.imwrite = lambda *a, **k: True                                  # no stills written
n = scene03.sc.total
stage3.render_scene(scene03.sc, stills=(0, n - 1), still_dir='/tmp')
res = {'source': 'every distinct Scene 3 V5 pose (Scene 3 is not approved)'}
for w in 'BM':
    P = list(poses[w].values()); hs = np.array([c.shape[0] for c, _ in P]) / PPM; ws = np.array([c.shape[1] for c, _ in P]) / PPM
    res[w] = dict(poses=len(P), height_m=[round(float(v), 2) for v in (hs.min(), np.median(hs), hs.max())], width_m=[round(float(v), 2) for v in (ws.min(), np.median(ws), ws.max())])

# ---- car test: the V6 sequence, frames 432-487
ns = S4.ns; m, GY = ns['m'], ns['GY']
def block_of(K, f): return ns['interp'](K, f)
rows = []
held = {w: {} for w in 'BM'}          # per pose: worst clearance over the frames where its owner is near the car
WIN = dict(B=(450, 478), M=(432, 450))
for f in range(420, 488):
    S4.tick(f)
    if f < 432: continue
    spr, X, Y = ns['place_car'](f); car = np.zeros((ns['CH'], ns['CW']), bool)
    k = (spr != ns['K3']).any(2); ys, xs = np.nonzero(k); car[ys + Y, xs + X] = True
    dist = cv2.distanceTransform((~car).astype(np.uint8), cv2.DIST_L2, 3)
    row = dict(f=f)
    for w, x, top in (('B', block_of(ns['BK'], f)[0], block_of(ns['BK'], f)[1]), ('M', block_of(ns['MK'], f)[0], block_of(ns['MK'], f)[1])):
        free, best, low_over = 0, 0.0, None
        for crop, off in poses[w].values():
            h, wd = crop.shape; X0, Y0 = m(x) + off, GY - h
            d = dist[Y0:GY, X0:X0 + wd][crop]
            over = int((d == 0).sum())
            if WIN[w][0] <= f <= WIN[w][1]:
                i = id(crop); held[w][i] = min(held[w].get(i, 99), 0.0 if over else float(d.min()) / PPM)
            if over == 0: free += 1; best = max(best, float(d.min()) / PPM)
            low_over = over if low_over is None else min(low_over, over)
        row[w] = dict(clear_poses=free, best_clearance_m=round(best, 2), fewest_overlap_px=low_over, placeholder_height_m=round(float(top), 2))
    rows.append(row)
res['frames'] = rows
for w in 'BM':
    bad = [r['f'] for r in rows if r[w]['clear_poses'] == 0]
    res[w]['frames_with_no_clear_pose'] = bad
    res[w]['poses_fitting_placeholder_height_min'] = int(sum(c.shape[0] / PPM <= min(r[w]['placeholder_height_m'] for r in rows) + .05 for c, _ in poses[w].values()))
for w in 'BM':
    P = {id(c): c for c, _ in poses[w].values()}
    low = sorted(held[w], key=lambda i: P[i].shape[0])[:20]
    res[w]['held_pose_test'] = dict(window=WIN[w], poses_clear_every_frame=sum(v > 0 for v in held[w].values()),
        lowest_20_poses_clear=sum(held[w][i] > 0 for i in low), lowest_pose_m=[round(P[low[0]].shape[1] / PPM, 2), round(P[low[0]].shape[0] / PPM, 2)],
        lowest_pose_worst_clearance_m=round(held[w][low[0]], 2), best_low20_worst_clearance_m=round(max(held[w][i] for i in low), 2))
json.dump(res, open(O + '/silhouette_checks.json', 'w'), indent=1)
for w in 'BM': print(w, {k: v for k, v in res[w].items()})
for w in "BM": print(w, res[w]["held_pose_test"])
