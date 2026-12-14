"""Height comparison sheet, drawn with the same rigs and street as the animation.  python3 sheet21.py OUT.png"""
import sys
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from stage21 import *

stand = dict(
    M=dict(th_a=76, sh_a=94, th_b=104, sh_b=90, ft_a=4, ft_b=2, ta=-89, ha=-90, ua_a=80, fa_a=58, ua_b=112, fa_b=92, ca_a=1.0),
    B=dict(th_a=84, sh_a=100, th_b=96, sh_b=96, ft_a=6, ft_b=6, ta=-86, ha=-86, ua_a=70, fa_a=30, ua_b=92, fa_b=50),
)


def figure(who, x_m):
    P = dict(STANCE[who], **stand[who])
    P['x'], P['g'], P['gy'] = x_m * U, 1, 0
    P['f'] = 1 if who == 'B' else -1
    if who == 'B':
        beru_wings(P, 0)
    else:
        a = animator('M')
    root, o = root_of(who, P)
    if who == 'M':
        a.secondary(P, root, o, 0)
    return P, root


def main(out):
    street = build_street(cars=(4.3,), people=(10.0,))
    for who, x in (('M', 11.6), ('B', 13.9)):
        P, root = figure(who, x)
        img = sprite(who, P)
        blit(street, img, *place(img, root))
    x0, w, h = m(0.0), m(17.0), m(9.5)
    y0 = GY - m(8.4)
    view = street[y0:y0 + h, x0:x0 + w].copy()
    big = Image.fromarray(np.repeat(np.repeat(view, 2, 0), 2, 1))
    d = ImageDraw.Draw(big)
    f = ImageFont.load_default(size=26)
    s = ImageFont.load_default(size=20)
    Y = lambda v: (GY - m(v) - y0) * 2
    X = lambda v: (m(v) - x0) * 2
    for k in range(0, 17):                                    # metre ruler, left edge
        v = k * 0.5
        d.line([(0, Y(v)), (26 if k % 2 == 0 else 14, Y(v))], fill=(255, 255, 255), width=2)
        if k % 2 == 0:
            d.text((32, Y(v) - 12), '%d m' % (k // 2), font=s, fill=(255, 255, 255))
    for v, a, b, col, txt in ((1.45, 4.2, 9.0, (150, 200, 255), 'Car 1.45 m'), (1.70, 9.5, 10.5, (210, 210, 225), 'Human 1.70 m'),
                              (1.70, 10.9, 12.5, (160, 255, 200), 'Meruem 1.70 m*'), (2.00, 13.0, 14.9, (255, 190, 120), 'Beru 2.00 m*')):
        d.line([(X(a), Y(v)), (X(b), Y(v))], fill=col, width=2)
        ty = Y(2.75 if txt.startswith('Beru') else 2.45 if txt.startswith('Mer') else 2.15 if txt.startswith('Hum') else 1.95)
        d.text((X(a), ty), txt, font=f, fill=col, stroke_width=3, stroke_fill=(10, 8, 20))
    d.rectangle([0, big.height - 92, big.width, big.height], fill=(12, 10, 24))
    d.text((24, big.height - 80), 'SCALE SHEET v2.1  -  64 px = 1 m.  Door 2.1 m, window 1.5 m, upper floor 3.2 m, streetlight 5.2 m, car 4.4 x 1.45 m.', font=f, fill=(240, 235, 220))
    d.text((24, big.height - 44), '* Provisional art direction, not official canon. Height = ground to top of skull, standing upright; antennae and wings extend higher.', font=s, fill=(200, 190, 170))
    big.save(out)
    for who in 'MB':                                          # self-check: measured skull height
        P, root = figure(who, 5)
        head = sprite(who, P, parts={'head', 'legs', 'torso'})
        px, py = place(head, root)
        ys = np.nonzero(head[..., 3])[0] + py
        print(who, 'drawn height incl. head parts %.2f m, feet row offset %d px' % ((GY - ys.min()) / PPM, ys.max() - GY))


if __name__ == '__main__':
    main(sys.argv[1])
