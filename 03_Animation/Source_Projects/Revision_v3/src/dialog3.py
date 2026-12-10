"""
dialog3.py - portrait dialogue boxes drawn on a 640x360 native canvas and scaled x3 (same pixel size as Scene 1).
Fix over Scene 1: the original cut lines off mid-word when the next box opened. Here every line gets a typing speed
that finishes inside its slot, and `check()` proves it (typed-complete frame <= next start - 1).
ALL DIALOGUE HERE IS PROPOSED, NOT ORIGINAL (project rule). Text boxes appear only in the *_text.mp4 versions.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pixrig import render_beru, render_meruem, BERU_DEF, MERUEM_DEF, make_pose

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
FPS = 24


def portraits():
    out = {}
    for who, fn, P in (('BERU', render_beru, make_pose(BERU_DEF, f=1, eyes=1.5)), ('MERUEM', render_meruem, make_pose(MERUEM_DEF, f=1))):
        pt, o = fn(P, parts={'head'})
        hc = o['hc'] + np.array([220, 220])
        x0, y0 = int(hc[0]) - 20, int(hc[1]) - 27
        crop = pt.img[y0:y0 + 46, x0:x0 + 38]
        bg = np.zeros((46, 38, 3), np.uint8)
        bg[:] = (26, 22, 48)
        a = crop[..., 3] > 0
        bg[a] = crop[..., :3][a]
        out[who] = bg
    return out


class Dialogue:
    def __init__(self):
        self.items = []
        self.por = portraits()
        self.font = ImageFont.truetype(FONT, 9)

    def add(self, start, who, lines, cps=None, hold=24, shout=False, until=None, margin=14):
        """start = OUTPUT frame the box opens; lines = explicit line breaks.
        until = output frame the next box opens: typing speed is fitted so the text is complete `margin` frames before it,
        and the box stays up until then (no cut-off lines, which Scene 1 had)."""
        total = sum(len(l) for l in lines)
        if cps is None:
            cps = float(np.clip(total / max(0.5, (until - start - margin) / FPS), 18.0, 44.0)) if until else 24.0
        typed = int(np.ceil(total / cps * FPS)) + 1
        end = until if until else start + typed + hold
        self.items.append(dict(start=start, who=who, lines=lines, cps=cps, shout=shout, typed=start + typed, end=end))
        return end

    def timing(self):
        return [dict(who=i['who'], text=' / '.join(i['lines']), open_frame=i['start'], typed_frame=i['typed'], close_frame=i['end'],
                     open_s=round(i['start'] / FPS, 2), typed_s=round(i['typed'] / FPS, 2), close_s=round(i['end'] / FPS, 2),
                     chars_per_s=i['cps']) for i in self.items]

    def check(self):
        """every line fully typed and readable before the next box opens"""
        bad = []
        for a, b in zip(self.items, self.items[1:]):
            if a['typed'] >= b['start']:
                bad.append((a['who'], a['typed'], b['start']))
        return bad

    def overlay(self, out_frame):
        """RGBA 360x640 overlay for this output frame, or None"""
        for it in self.items:
            if it['start'] <= out_frame < it['end']:
                return self._draw(it, out_frame)
        return None

    def _draw(self, it, frame):
        im = Image.new('RGBA', (640, 360), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.fontmode = '1'
        W, x, y, h = 612, 14, 8, 58
        jit = (frame % 2) if it['shout'] and frame < it['typed'] + 6 else 0
        d.rectangle((x, y + jit, x + W, y + h + jit), fill=(10, 8, 24, 255), outline=(112, 104, 168, 255))
        d.rectangle((x + 2, y + 2 + jit, x + W - 2, y + h - 2 + jit), outline=(40, 34, 74, 255))
        pc = (150, 232, 176) if it['who'] == 'MERUEM' else (255, 150, 96)
        d.rectangle((x + 5, y + 5 + jit, x + 49, y + h - 5 + jit), fill=(26, 22, 48, 255), outline=(112, 104, 168, 255))
        im.paste(Image.fromarray(self.por[it['who']]), (x + 6, y + 6 + jit))
        d.text((x + 58, y + 5 + jit), it['who'], font=self.font, fill=pc)
        n = int((frame - it['start']) * it['cps'] / FPS) + 1
        ty = y + 19 + jit
        done = True
        for ln in it['lines']:
            seg = ln[:max(0, n)]
            done &= len(seg) >= len(ln)
            d.text((x + 58, ty), seg, font=self.font, fill=(255, 236, 214) if it['shout'] else (232, 234, 244))
            n -= len(ln)
            ty += 13
        if done and (frame // 8) % 2 == 0:
            d.polygon([(x + W - 14, y + h - 12), (x + W - 6, y + h - 12), (x + W - 10, y + h - 7)], fill=(232, 234, 244, 255))
        return np.array(im)

    def apply(self, big, out_frame):
        """composite onto a 1080x1920x3 frame (scaled x3, hard pixels)"""
        ov = self.overlay(out_frame)
        if ov is None:
            return big
        ov = np.repeat(np.repeat(ov, 3, 0), 3, 1)
        a = ov[..., 3] > 0
        big[a] = ov[..., :3][a]
        return big
