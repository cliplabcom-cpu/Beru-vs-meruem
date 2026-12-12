"""
fx4.py - v4 effects: PixelFX sprite sheets composited into the v3 pixel view.

  pfx    plays a PixelFX sheet (sheets/<name>.png + .json, built by ../build_pixelfx_sheets.sh) at a world position.
         Age is in SIM frames, so a sheet holds still during hit-stop (the pixelfx "freeze on contact" rule).
         Sheets are 30 fps, the scene is 24 fps -> sheet frame = age * 1.25 * rate.
  burst  anime impact lines (port of pixelfx impacts/impact-frame, native resolution). Age is in OUTPUT frames, so it
         keeps animating through a freeze.
Registered into fx3.TIMED, so the scene code only says ctx.timed('pfx', ...). draw_timed4 passes the output index too.
"""
import os, json, math
import numpy as np
import cv2
import fx3

HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = os.path.join(HERE, '..', 'sheets')
_cache = {}


class Sheet:
    def __init__(self, name):
        img = cv2.imread(os.path.join(SHEETS, name + '.png'), cv2.IMREAD_UNCHANGED)
        assert img is not None and img.shape[2] == 4, 'sheet %s missing or not RGBA' % name
        self.img = cv2.cvtColor(img, cv2.COLOR_BGRA2RGBA)
        j = json.load(open(os.path.join(SHEETS, name + '.json')))
        fr = j['frames']
        fr = list(fr.values()) if isinstance(fr, dict) else fr
        self.rects = [(f['frame']['x'], f['frame']['y'], f['frame']['w'], f['frame']['h']) for f in fr]
        px = j['meta']['pixelfx']
        self.pivot, self.fps = tuple(px['pivot']), px['fps']
        self.n = len(self.rects)
        self._f = {}

    def frame(self, i, flip=False):
        k = (i, flip)
        if k not in self._f:
            x, y, w, h = self.rects[i]
            a = self.img[y:y + h, x:x + w]
            self._f[k] = (np.ascontiguousarray(a[:, ::-1]), w - 1 - self.pivot[0]) if flip else (a, self.pivot[0])
        return self._f[k]


def sheet(name):
    if name not in _cache:
        _cache[name] = Sheet(name)
    return _cache[name]


def blit_rgba(view, rgba, x, y, gain=1.0):
    """alpha-composite an RGBA sprite onto the RGB view with its top-left at (x, y); clipped"""
    h, w = view.shape[:2]
    sh, sw = rgba.shape[:2]
    xs, ys, xe, ye = max(0, x), max(0, y), min(w, x + sw), min(h, y + sh)
    if xe <= xs or ye <= ys:
        return
    s = rgba[ys - y:ye - y, xs - x:xe - x]
    a = (s[..., 3:4].astype(np.float32) / 255.0) * gain
    d = view[ys:ye, xs:xe]
    d[:] = (d * (1 - a) + s[..., :3] * a + 0.5).astype(np.uint8)


def fx_pfx(view, x0, y0, age, s):
    sh = sheet(s['sheet'])
    i = s['frame'] if 'frame' in s else int(age * 1.25 * s.get('rate', 1.0))
    if i >= sh.n:
        return
    img, px = sh.frame(i, s.get('flip', False))
    gain = s.get('gain', 1.0)
    if 'fade_from' in s:                                         # thin out the long tail (sheet frame index)
        gain *= max(0.0, 1.0 - max(0, i - s['fade_from']) / max(1, sh.n - 1 - s['fade_from']))
    blit_rgba(view, img, int(round(s['x'] - x0 - px)), int(round(s['y'] - y0 - sh.pivot[1])), gain)


def fx_burst(view, x0, y0, age, s):
    """black radial lines rushing at (x, y), then pulling out past the edges (age = output frames)"""
    n = s['n']
    u = age / n
    h, w = view.shape[:2]
    cx, cy = int(s['x'] - x0), int(s['y'] - y0)
    R = math.hypot(max(cx, w - cx), max(cy, h - cy))
    rng = np.random.default_rng(s.get('seed', 5))
    inner = s.get('r0', 26) + R * 0.8 * u ** 1.6
    for i in range(s.get('lines', 30)):
        a = rng.uniform(0, math.tau)
        L = R * rng.uniform(0.15, 0.45)
        r1 = inner * rng.uniform(0.85, 1.15)
        r2 = r1 + L * (1 - u * 0.6)
        wd = max(1, int(round((2 if i % 3 else 3) * (1 - u))))
        col = (12, 8, 26) if i % 4 else (226, 214, 255)
        cv2.line(view, (int(cx + math.cos(a) * r1), int(cy + math.sin(a) * r1)), (int(cx + math.cos(a) * r2), int(cy + math.sin(a) * r2)), col, wd, cv2.LINE_8)


fx3.TIMED['pfx'] = fx_pfx
fx3.TIMED['burst'] = fx_burst
OUT_AGED = {'burst'}


def draw_timed4(view, x0, y0, f, out_i, effects):
    for e in effects:
        age = (out_i - e['o0']) if e['kind'] in OUT_AGED else (f - e['f0'])
        dur = e['dur']
        if 0 <= age < dur:
            fx3.TIMED[e['kind']](view, x0, y0, age, e)
