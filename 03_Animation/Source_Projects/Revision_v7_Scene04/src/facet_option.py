"""PROPOSAL ONLY (not used in the preview): same wreck silhouette, facet shading without the dark outlines and at lower contrast."""
import os, sys, numpy as np, cv2
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scene4_full as S4
a = S4.load(patched=False)
src = S4.SRC
for old, new in (("(26, 44, 72), (38, 68, 104), (104, 148, 196)", "(42, 74, 114), (48, 84, 128), (66, 106, 156)"),
                 ("cv2.polylines(o, [np.array([P(a, b * flat) for a, b in tri])], True, (14, 12, 26), 1); c[body] = o[body]", "pass")):
    assert src.count(old) == 1; src = src.replace(old, new)
b = {'__file__': S4.V6PY, '__name__': 'opt'}; exec(compile(src, S4.V6PY, 'exec'), b)
k = lambda s: (s != a['K3']).any(2)
assert (k(a['WRECK']) == k(b['WRECK'])).all(), 'silhouette changed'
ys, xs = np.nonzero(k(a['WRECK']))
def crop(s, t):
    c = s[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(); c[(c == a['K3']).all(2)] = (60, 60, 60)
    c = cv2.resize(c, None, fx=4, fy=4, interpolation=0); cv2.putText(c, t, (10, 30), 0, .9, (255, 255, 0), 2); return c
cv2.imwrite(HERE + '/../images/car_wreck_facets_option.png', cv2.cvtColor(np.vstack([crop(a['WRECK'], 'current (approved)'), crop(b['WRECK'], 'option: softer shading, same silhouette')]), cv2.COLOR_RGB2BGR))
print('silhouette identical; pixels recoloured:', int((a['WRECK'] != b['WRECK']).any(2).sum()))
