"""compare_v3_v4.py - same output frame from the V3 baseline MP4 and the v4 MP4, side by side.  python3 compare_v3_v4.py OUT_ROOT
Timing is identical by construction (QC checks it), so every pair is the same story beat: what changed is the effects layer."""
import sys, os, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
V3 = os.path.join(HERE, '..', '..', 'Revision_v3', 'out', 'scene02', 'scene02_clean.mp4')
V4 = os.path.join(OUT, 'scene02', 'scene02_clean.mp4')
PAIRS = [(166, 'claw rake'), (201, 'tail strike'), (260, 'poison stab'), (404, 'tail sweep'), (457, 'road slam'), (493, 'forearm ripped off'),
         (672, 'Rage Blast: gather'), (692, 'Rage Blast: release'), (704, 'Rage Blast: aftermath'), (719, 'last frame')]


def grab(path, idx):
    cap = cv2.VideoCapture(path); out = {}
    i = 0
    while True:
        ok, im = cap.read()
        if not ok: break
        if i in idx: out[i] = cv2.resize(im, (800, 450), interpolation=cv2.INTER_AREA)
        i += 1
    return out


idx = {f for f, _ in PAIRS}
a, b = grab(V3, idx), grab(V4, idx)
rows = []
for f, t in PAIRS:
    r = np.hstack([a[f], b[f]])
    for x, lab in ((8, 'V3  f%d  %s' % (f, t)), (808, 'V4  f%d  %s' % (f, t))):
        cv2.putText(r, lab, (x, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4, cv2.LINE_AA); cv2.putText(r, lab, (x, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)
    rows.append(r)
os.makedirs(os.path.join(OUT, 'sheets'), exist_ok=True)
cv2.imwrite(os.path.join(OUT, 'sheets', 'v3_vs_v4_effects.png'), np.vstack(rows))
print('compare sheet', len(rows), 'pairs')
