"""Checks on the V8 composite: approved V6 motion unchanged, cuts, Scene 3 join, car motion, rubble bounds."""
import os, sys, json, subprocess, math, numpy as np, cv2
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, '..', 'out'); IMG = os.path.join(HERE, '..', 'images'); sys.path.insert(0, HERE)
import scene4_full as S4
res = {}
# 1. same simulation as V6? run V6's unmodified code beside V7's
a, b = S4.load(patched=False), S4.ns
for f in range(768):
    S4.tick(f)
    if f >= 420: a['step'](f)
    if 420 <= f < 500:
        x, y = a['place_car'](f)[1:], b['place_car'](f)[1:]; assert x == y, ('car', f)
key = lambda n: [(c['state'], round(c.get('x', 0), 6), round(c.get('y', 0), 6), round(c['a'], 6), c.get('relf'), c.get('landed'), c['spr'].shape) for c in n['ST']['chunks']]
assert key(a) == key(b), 'collapse differs from V6'
assert [(s['x'], s['y'], s['a']) for s in a['slabs']] == [(s['x'], s['y'], s['a']) for s in b['slabs']]
res['car_path_identical_to_v6_frames'] = '420-499'; res['collapse_final_state_identical_to_v6'] = True; res['chunks'] = len(b['ST']['chunks']); res['slabs'] = len(b['slabs'])
res['rubble_right_edge_m'] = round(max(c['x'] + c['spr'].shape[1] / 2 / b['PPM'] for c in b['ST']['chunks']), 2)
# 2. image jumps
d = np.load(O + '/small.npz'); diffs, small = d['diffs'], d['small']
med = np.median(diffs[1:])
spikes = [(f, round(float(diffs[f]), 1)) for f in range(1, 768) if diffs[f] > 8]
res['declared_cuts'] = S4.CUTS; res['frame_jumps_over_8'] = spikes
res['jumps_not_at_a_cut'] = [(f, v) for f, v in spikes if f not in S4.CUTS]
res['exact_duplicate_frames'] = int((diffs[1:] == 0).sum())
# 3. camera speed inside segments (art px per frame)
cams = [S4.camera(f, '') for f in range(768)]
res['max_camera_step_px'] = max((round(math.dist(cams[f][1:3], cams[f - 1][1:3]) , 1), f) for f in range(1, 768) if f not in S4.CUTS)
# 4. car motion: centre step per frame through launch and landing
pos = []
for f in range(440, 492):
    spr, ang, x, y = b['carpose'](f)
    r, X, Y = b['place_car'](f); k = (r != b['K3']).any(2); ys, xs = np.nonzero(k)
    pos.append((f, (X + xs.mean()) / 64, (b['GY'] - Y - ys.mean()) / 64, ang))
res['car_step_m_and_deg'] = [(f, round(math.dist((x, y), (px, py)), 2), round(abs(an - pa), 1)) for (pf, px, py, pa), (f, x, y, an) in zip(pos, pos[1:])]
# 5. Scene 3 join: its last frame beside our first
raw = subprocess.run(['ffmpeg', '-v', 'error', '-sseof', '-0.2', '-i', S4.V6 + '/../Revision_v5_Scene03/out/scene03/scene03_clean.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout
last = np.frombuffer(raw[-1920 * 1080 * 3:], np.uint8).reshape(1080, 1920, 3).copy(); first = cv2.imread(O + '/frame000.png')
diff = (np.abs(last.astype(int) - first.astype(int)).max(2) > 30)
diff[:60] = False                                                    # our on-screen label
res['join_pixels_differing_pct'] = round(float(diff.mean() * 100), 2)
mark = (first * .35).astype(np.uint8); mark[diff] = (0, 0, 255)
def tag(im, t):
    im = cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA); cv2.rectangle(im, (0, 500), (960, 540), (0, 0, 0), -1); cv2.putText(im, t, (10, 527), 0, .7, (255, 255, 255), 2); return im
cv2.imwrite(IMG + '/scene3_to_scene4_join.png', np.vstack([tag(last, 'Scene 3 V5 last frame (not approved)'), tag(first, 'Scene 4 V8 composite frame 0 (no characters)'), tag(mark, 'red = pixels that differ')]))
json.dump(res, open(O + '/full_checks.json', 'w'), indent=1, default=int)
print(json.dumps({k: v for k, v in res.items()}, default=int))
