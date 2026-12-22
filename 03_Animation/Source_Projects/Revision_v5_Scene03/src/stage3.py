"""
stage3.py - v3 scene runner on top of the v2.1 baseline (stage21 / anim / pixrig are used UNCHANGED).

Adds what v2.1 did not have: persistent world damage (world3), modular effects (fx3), injuries (wounds3),
dialogue boxes (dialog3), hit reactions that kick the defender's follow-through springs, auras, afterimages,
a severed-limb prop, hit-stop + impact frames, and a CUE LOG (every sound-worthy event with its output frame)
that audio3 turns into the soundtrack, so picture and sound cannot drift apart.

Authoring is done in OUTPUT frames through Clock.S(): hit-stop frames are inserted after contacts, so a beat
written for output frame 354 lands on output frame 354 whatever freezes came before it.
"""
import json, math, os, subprocess, sys
sys.dont_write_bytecode = True
import numpy as np
import cv2
from stage21 import (PPM, U, K, GY, CW, CH, FPS, FK, GFN, RENDER, Shot, Track, STANCE, Camera, animator, root_of, to_px, place,
                     shadow, blit, contact_pixels, beru_wings, EASE, clamp, m, HEIGHT)
from pixrig import GROUND, BLOOD_M, BLOOD_B, make_pose, BERU_DEF, render_beru
from world3 import World
import stage21
from fx3 import FX3, draw_timed, aura, tinted_ghost
from fx4 import draw_timed4          # v4: PixelFX sheets + impact lines (registers itself into fx3.TIMED)
from wounds3 import draw_wounds

GRAV = 0.9 * PPM * 9.8 / (FPS * FPS)
BLOOD = dict(M=BLOOD_M, B=BLOOD_B)


def contact_pixels3(c, cur):
    """like stage21.contact_pixels, but the attacking part set can be named (aparts) for knees / kicks"""
    att, dfn = c['att'], c['dfn']
    parts = c.get('aparts') or ({'tail'} if c['limb'] == 'tail' else ({'foreA', 'foreB'} if att == 'B' else {'armA', 'armB'}))
    masks = []
    for who, p in ((att, parts), (dfn, c.get('dparts'))):
        P, root = cur[who][0], cur[who][1]
        img = stage21.sprite(who, P, parts=p)
        full = np.zeros((CH, CW), bool)
        x, y = place(img, root)
        ys, xs = np.nonzero(img[..., 3])
        ys, xs = ys + y, xs + x
        ok = (ys >= 0) & (ys < CH) & (xs >= 0) & (xs < CW)
        full[ys[ok], xs[ok]] = True
        masks.append(full)
    both = masks[0] & masks[1]
    if both.any():
        yy, xx = np.nonzero(both)
        return int(both.sum()), (float(xx.mean()), float(yy.mean())), 0.0
    dist = cv2.distanceTransform((~masks[1]).astype(np.uint8), cv2.DIST_L2, 3)
    return 0, None, (float(dist[masks[0]].min()) if masks[0].any() else 1e9)


class Camera3(Camera):
    """Camera plus mode 'pan' arg=(x_from_m, x_to_m, f0, f1, bottom_alt_m) and a 6th tuple item = per-cut speed limit."""

    def __init__(self, cams):
        super().__init__([c[:4] for c in cams])
        self.full = cams

    def view(self, f, cur):
        i = max(j for j, c in enumerate(self.cams) if c[0] <= f)
        c = self.full[i]
        self.LIMIT = c[4] if len(c) > 4 else 26
        if c[2] != 'pan':
            return super().view(f, cur)
        _, z, _, (xa, xb, f0, f1, alt) = c[:4]
        vw, vh = 1920 // z, 1080 // z
        u = clamp((f - f0) / max(1, f1 - f0), 0, 1)
        u = u * u * (3 - 2 * u)
        target = np.array([m(xa + (xb - xa) * u) - vw / 2, GY + m(alt) - vh])
        if i != self.idx:
            self.pos, self.vel, self.idx = target.copy(), np.zeros(2), i
            self.cuts.append(f)
        else:
            self.vel = self.vel * 0.55 + (target - self.pos) * 0.12
            sp = np.hypot(*self.vel)
            if sp > self.LIMIT:
                self.vel *= self.LIMIT / sp
            self.pos += self.vel
        x0 = int(round(clamp(self.pos[0], 0, CW - vw)))
        y0 = int(round(clamp(self.pos[1], 0, CH - vh)))
        return x0, y0, vw, vh, z


class Clock:
    """output frame -> sim frame, given the freezes (output_frame_of_contact, n_frames)"""

    def __init__(self, stops_out):
        self.st = sorted(stops_out)

    def S(self, o):
        sub = 0
        for oj, n in self.st:
            if o > oj + n:
                sub += n
            elif o > oj:
                sub += o - oj
        return o - sub

    @property
    def total(self):
        return sum(n for _, n in self.st)


class Shot3(Shot):
    """Shot with hit reactions: the defender's torso/head/arm springs are kicked on the contact frame."""

    def simulate(self):
        an = {w: animator(w) for w in self.actors}
        if 'M' in an:
            an['M'].strikes = [(t, self.theta[i]) for i, t in enumerate(self.strikes)]
        kicks = {}
        for c in self.contacts:
            kicks.setdefault(c['f'], []).append(c)
        out, heads = [], {}
        hyaw, facing = 1.0, None
        for f in range(self.N):
            cur = {}
            for w, tr in self.actors.items():
                P = tr.at(f)
                P['f'] = 1 if P['face'] >= 0 else -1
                P['yaw'] = abs(P['face'])
                P['x'] = P['xm'] * U + self.offset[w][f, 0]
                P['y'] = GROUND - P['alt'] * U + self.offset[w][f, 1]
                other = heads.get('B' if w == 'M' else 'M')
                a = an[w]
                for c in kicks.get(f, ()):
                    if c['dfn'] == w and c.get('react', True):
                        a.kick(c.get('dirx', 1), c.get('kick', c.get('shake', 5)), P['f'])
                a.tight = any(abs(f - c['f']) <= 4 and c['att'] == w for c in self.contacts)
                P = a.apply(P, f, None if (self.track == w) else other, calm=not a.tight)
                # walk cycle: arms swing against the stepping leg, torso counter-rotates (v2.1 walked with hanging arms)
                xb = getattr(a, 'x_before', None)
                moving = xb is not None and 1.2 < abs(P['x'] - xb) <= 7.5 and P.get('g', 1) > 0.9 and abs(P['rot']) < 12
                if moving and a.step is not None:
                    a.swing_sign = 1.0 if a.step['k'] == 'a' else -1.0
                a.swing = getattr(a, 'swing', 0.0) + ((getattr(a, 'swing_sign', 0.0) if moving else 0.0) - getattr(a, 'swing', 0.0)) * 0.22
                if abs(a.swing) > 0.02:
                    sw = a.swing
                    P['ua_a'] -= 15 * sw; P['ua_b'] += 15 * sw
                    P['fa_a'] -= 7 * sw; P['fa_b'] += 7 * sw
                    P['ta'] += 1.6 * abs(sw)
                a.x_before = P['x']
                if self.track == w and other is not None:
                    root0, o0 = root_of(w, P)
                    d = other - (root0 + o0['hc'])
                    if facing is not None and facing != P['f']:
                        hyaw = -hyaw
                    facing = P['f']
                    ahead = d[0] * P['f']
                    elev = math.degrees(math.atan2(d[1], abs(d[0]) + 1e-6))
                    P['look'] = clamp(elev / 40, -1, 1)
                    hyaw += ((1.0 if ahead > -0.25 * U else -1.0) - hyaw) * 0.28
                    P['hyaw'] = hyaw
                    self._tilt = getattr(self, '_tilt', 0.0)
                    self._tilt += (clamp(elev * 0.6, -34, 20) - self._tilt) * 0.2
                    P['ha'] += self._tilt
                root, o = root_of(w, P)
                if w == 'M':
                    a.secondary(P, root, o, f)
                    o = FK[w](P)
                else:
                    head = root + o['hc']
                    vel = np.zeros(2) if a.head_prev is None else head - a.head_prev
                    acc = vel - a.head_vel
                    a.head_prev, a.head_vel = head.copy(), vel
                    a._antennae(P, acc, vel, f)
                    beru_wings(P, f)
                cur[w] = (dict(P), root.copy(), o, list(a.footfalls))
            heads = {w: v[1] + v[2]['hc'] for w, v in cur.items()}
            out.append(cur)
        return out


# ============================================================================ scene description
class Scene:
    def __init__(self, name, shot, world, clock, total=720, dialogue=None, label=None):
        self.name, self.shot, self.world, self.clock, self.total = name, shot, world, clock, total
        self.dialogue = dialogue
        self.label = label
        self.events = {}        # sim frame -> [fn(ctx)]
        self.timed = []         # timed effects, f0 in SIM frames
        self.auras = []         # (who, f0, f1, peak, cols)
        self.ghosts = []        # (who, f0, f1, col)
        self.wounds = dict(M=[], B=[])
        self.flashes = {}       # sim frame of the contact -> 'white' | 'invert' (first frozen frame after it)
        self.freezes = {}       # extra non-contact freezes: sim frame -> n
        self.leaks = []         # (who, anchor key, f0, every_n_frames)
        self.props = []
        self.cues = []
        self.notes = []
        self.on_hit = None      # v4: fn(ctx, contact, point) replaces the v3 spark on a real hit
        self.on_land = None     # v4: fn(ctx, who, power, x) extra effect on a landing

    def on(self, f, fn):
        self.events.setdefault(f, []).append(fn)

    def aura_level(self, who, f):
        best, cols = 0.0, None
        for w, f0, f1, peak, c in self.auras:
            if w == who and f0 - 6 <= f <= f1 + 8:
                lv = peak * clamp((f - (f0 - 6)) / 6.0, 0, 1) * clamp(((f1 + 8) - f) / 8.0, 0, 1)
                if lv > best:
                    best, cols = lv, c
        return best, cols


class Ctx:
    def __init__(self, sc, f, cur, sim, fx, out_i):
        self.sc, self.f, self.cur, self.sim, self.fx, self.out_i = sc, f, cur, sim, fx, out_i
        self.world = sc.world

    def pt(self, who, key, off=(0, 0)):
        P, root, o, _ = self.cur[who]
        return to_px(root + o[key]) + np.array(off, float)

    def cue(self, kind, **kw):
        self.sc.cues.append(dict(out=self.out_i, sim=self.f, kind=kind, **kw))

    def timed(self, kind, dur, **kw):
        self.sc.timed.append(dict(kind=kind, f0=self.f, o0=self.out_i, dur=dur, **kw))

    def ring(self, x, y, r1, dur=14, col=(255, 200, 140), r0=6):
        self.timed('ring', dur, x=x, y=y, r0=r0, r1=r1, col=col)

    def spawn_prop(self, **kw):
        self.sc.props.append(dict(kw, born=self.f, landed=False, rest=False))


# ============================================================================ severed limb prop
def forearm_img(face, ang):
    P = make_pose(BERU_DEF, f=face, ua_a=0, fa_a=ang, ca_a=0.35, sevA=0)
    pt, o = render_beru(P, parts={'foreA'}, k=K['B'])
    ex, ey = 220 + o['el_a'][0] * K['B'], 220 + o['el_a'][1] * K['B']
    ys, xs = np.nonzero(pt.img[..., 3])
    return pt.img, ex, ey, ys.max() if len(ys) else ey


def step_prop(pr, sc, ctx, f):
    if pr['rest']:
        return
    pr['vy'] += GRAV
    pr['x'] += pr['vx']
    pr['y'] += pr['vy']
    pr['ang'] += pr['spin']
    _, ex, ey, by = forearm_img(pr['face'], pr['ang'])
    low = pr['y'] + (by - ey)
    if low >= GY + 5:
        pr['y'] -= low - (GY + 5)
        if not pr['landed']:
            pr['landed'] = True
            ctx.cue('thud', x=pr['x'], power=0.5)
            ctx.fx.blood(pr['x'], GY, 6, BLOOD_B, dirx=0, spread=3, speed=2.5)
            sc.world.stain(pr['x'] + 8, GY + 8, BLOOD_B[1], 10, 0.6)
        if abs(pr['vy']) > 1.6:
            pr['vy'] = -pr['vy'] * 0.32
            pr['vx'] *= 0.55
            pr['spin'] *= 0.5
        else:
            pr['vy'], pr['vx'], pr['spin'] = 0.0, 0.0, 0.0
            pr['rest'] = True
            pr['ang'] = pr.get('rest_ang', 8.0)
            sc.world.stain(pr['x'] + 10, GY + 9, BLOOD_B[0], 12, 0.5)


# ============================================================================ render
def render_scene(sc, outs=None, stills=(), still_dir=None):
    """outs = {'text': path, 'clean': path} (either may be omitted). Both versions are produced in ONE pass so they are frame-identical."""
    shot, world = sc.shot, sc.world
    sim = shot.solve() if shot.contacts else shot.simulate()
    fx, cam, rng = FX3(), Camera3(shot.cams), np.random.default_rng(11)
    stops = {}
    stats = dict(contacts=[], cam=[], cuts=[], visible=[], plan=[], flash=[], text=[])
    hits = {}
    for c in shot.contacts:
        n, pt, gap = contact_pixels3(c, sim[c['f']])
        stats['contacts'].append(dict(frame=c['f'], who=c['att'], limb=c['limb'], target=c['target'], overlap_px=n, gap_px=round(gap, 1),
                                      point=pt, stop=c.get('stop', 3), whiff=bool(c.get('whiff'))))
        hits[c['f']] = (c, pt)
        stops[c['f']] = stops.get(c['f'], 0) + (0 if c.get('whiff') else c.get('stop', 3))
    for f, n in sc.freezes.items():
        stops[f] = stops.get(f, 0) + n
    plan = []
    for f in range(shot.N):
        plan.append((f, False))
        plan += [(f, True)] * stops.get(f, 0)
    assert len(plan) == sc.total, 'plan %d != %d (sim frames %d, stops %d)' % (len(plan), sc.total, shot.N, sum(stops.values()))
    procs, win = {}, {}
    for kind, spec in (outs or {}).items():
        path, w0, w1 = (spec, 0, len(plan)) if isinstance(spec, str) else spec      # v5: (path, first_out_frame, end_out_frame) writes just that window
        win[kind] = (w0, w1)
        procs[kind] = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS),
                                        '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    draw_from = max(0, min([w[0] for w in win.values()] + [min(stills) if stills else len(plan)]) - 9)   # simulate everything, draw only what is wanted (+9 for the ghost history)
    shake, hist = 0.0, {w: [] for w in shot.actors}
    first_frozen = {}
    info = []
    x0 = y0 = vw = vh = z = 0
    stop_at = max(stills) if (stills and not procs) else None            # stills-only preview: no need to run past the last wanted frame
    for out_i, (f, frozen) in enumerate(plan):
        if stop_at is not None and out_i > stop_at:
            break
        cur = sim[f]
        ctx = Ctx(sc, f, cur, sim, fx, out_i)
        if not frozen:
            fx.step()
            world.step(f, fx)
            for (sx_, sy_, col) in fx.stains:
                world.stain(sx_, sy_, col, 4 + int(rng.integers(0, 4)), 0.7)
            fx.stains = []
            for w, (P, root, o, falls) in cur.items():
                for x, s in falls:
                    fx.dust(x * PPM / U, GY, int(2 + 3 * s), 1.4)
                    ctx.cue('step', who=w, x=x * PPM / U, power=s)
            for w, (P, root, o, _) in cur.items():
                if f and P['g'] > 0.9 and abs(root[0] - sim[f - 1][w][1][0]) > 7:
                    fx.dust((root + o['an_a'])[0] * PPM / U, GY, 1, 1.2)
            for lf, who, power in shot.landings:
                if f == lf:
                    x = to_px(cur[who][1])[0]
                    fx.dust(x, GY, int(14 * power), 5 * power)
                    fx.debris(x, GY - 3, int(9 * power), 4 * power)
                    fx.plume(x, GY - 4, int(2 + 3 * power), 14 * power)
                    world.crack(x, GY + 2, m(0.9) * power)
                    ctx.ring(x, GY + 2, int(m(1.6) * power), 16, (214, 190, 170), r0=8)
                    ctx.cue('land', who=who, x=x, power=power)
                    if sc.on_land:
                        sc.on_land(ctx, who, power, x)
                    shake = 5 * power
            if f in hits and hits[f][0].get('whiff'):
                if not hits[f][0].get('lock'):
                    ctx.cue('whoosh', who=hits[f][0]['att'], part=hits[f][0]['limb'])
            elif f in hits:
                c, pt = hits[f]
                if pt:
                    if sc.on_hit:
                        sc.on_hit(ctx, c, pt)
                    else:
                        fx.spark(pt[0], pt[1], c.get('spark', 16))
                    fx.debris(pt[0], pt[1], 5, 3.5, dirx=c.get('dirx', 0))
                    shake = max(shake, c.get('shake', 5))
                ctx.cue('hit', who=c['att'], dfn=c['dfn'], sfx=c.get('sfx', c['limb']), x=(pt[0] if pt else 0), power=c.get('power', 1.0))
                if c.get('blood'):
                    b = BLOOD[c['dfn']]
                    px_ = pt if pt else to_px(cur[c['dfn']][1])
                    fx.blood(px_[0], px_[1], c['blood'], b, dirx=c.get('dirx', 0) * 1.5, spread=2.5, speed=4.0)
            for fn in sc.events.get(f, ()):
                fn(ctx)
            for w, f0, every in [(l[0], l[2], l[3]) for l in sc.leaks]:
                pass
            for who, key, f0, every in sc.leaks:
                if f >= f0 and (f - f0) % every == 0:
                    p_ = ctx.pt(who, key)
                    fx.blood(p_[0], p_[1], 1, BLOOD[who], dirx=0, spread=0.4, speed=0.6)
            for pr in sc.props:
                step_prop(pr, sc, ctx, f)
            x0, y0, vw, vh, z = cam.view(f, cur)
        elif f in sc.flashes and f not in first_frozen:
            first_frozen[f] = out_i
        sg = 1 if out_i % 2 else -1
        sx, sy = (int(round(sg * shake)), int(round(-sg * shake * .45))) if shake >= 1 else (0, 0)
        if not frozen:
            shake *= 0.65
        stats['cam'].append((x0, y0, z))
        stats['plan'].append((f, frozen))
        if out_i < draw_from:
            stats['visible'].append({})
            info.append(None)
            continue
        vx0, vy0 = int(clamp(x0 + sx, 0, CW - vw)), int(clamp(y0 + sy, 0, CH - vh))
        view = world.compose(f, vx0, vy0, vw, vh)
        for w in cur:
            shadow(view, cur[w][1], w, vx0, vy0)
        draw_timed4(view, vx0, vy0, f, out_i, [e for e in sc.timed if e.get('layer') == 'back'])
        order = sorted(cur, key=lambda w: any(c['att'] == w and abs(f - c['f']) <= 5 for c in shot.contacts))
        if len(cur) == 2 and not any(abs(f - c['f']) <= 5 for c in shot.contacts):
            order = ['M', 'B']
        # severed props lie on the road, behind the fighters
        for pr in sc.props:
            if f >= pr['born']:
                img, ex, ey, by = forearm_img(pr['face'], pr['ang'])
                blit(view, img, int(round(pr['x'] - ex)) - vx0, int(round(pr['y'] - ey)) - vy0)
        vis = {}
        for w in order:
            P, root, o_ = cur[w][0], cur[w][1], cur[w][2]
            if not frozen:
                hist[w] = (hist[w] + [None])[-8:]
            pt, o_un = RENDER[w](P, parts=None, k=K[w])
            img = pt.img
            lv, cols = sc.aura_level(w, f)
            px, py = place(img, root)
            for gw, g0, g1, gcol in sc.ghosts:
                if gw == w and g0 <= f <= g1:
                    for j, (hf, himg, hx, hy) in enumerate(reversed([h for h in hist[w] if h])):
                        if j >= 3:
                            break
                        blit(view, tinted_ghost(himg, gcol, 0.55 - 0.15 * j, j), hx - vx0, hy - vy0)
            if lv > 0.02:
                blit(view, aura(img, cols, lv, f, K[w]), px - vx0, py - vy0)
            draw_wounds(img, o_un, sc.wounds[w], f, BLOOD[w], K[w], P.get('yaw', 1.0))
            blit(view, img, px - vx0, py - vy0)
            if not frozen:
                hist[w][-1] = (f, img.copy(), px, py)
            pts = [to_px(root + cur[w][2][k]) - (vx0, vy0) for k in ('hc', 'hip')]
            vis[w] = all(0 <= p[0] < vw and 0 <= p[1] < vh for p in pts)
        fx.draw(view, vx0, vy0)
        draw_timed4(view, vx0, vy0, f, out_i, [e for e in sc.timed if e.get('layer') != 'back'])
        stats['visible'].append(vis)
        big = np.ascontiguousarray(np.repeat(np.repeat(view, z, 0), z, 1))
        fl = sc.flashes.get(f)
        if fl and frozen and first_frozen.get(f) == out_i:
            big = (255 - big) if fl == 'invert' else (big.astype(np.int32) * 0.4 + 255 * 0.6).astype(np.uint8)
            stats['flash'].append((out_i, fl))
        clean = big
        withtext = sc.dialogue.apply(big.copy(), out_i) if sc.dialogue else big
        if sc.label:
            cv2.putText(clean, sc.label, (24, 1060), cv2.FONT_HERSHEY_PLAIN, 1.6, (255, 240, 190), 2, cv2.LINE_8)
            cv2.putText(withtext, sc.label, (24, 1060), cv2.FONT_HERSHEY_PLAIN, 1.6, (255, 240, 190), 2, cv2.LINE_8)
        assert clean.shape == (1080, 1920, 3)
        info.append(dict(cx=float(vx0 + vw / 2), z=int(z), wopen=float(cur['B'][0].get('wopen', 0)) if 'B' in cur else 0.0,
                         air=float(1 - cur['B'][0].get('g', 1)) if 'B' in cur else 0.0))
        if out_i in stills:
            cv2.imwrite(os.path.join(still_dir, '%s_%04d.png' % (sc.name, out_i)), cv2.cvtColor(withtext, cv2.COLOR_RGB2BGR))
        for kind, frame_img in (('text', withtext), ('clean', clean)):
            if kind in procs and win[kind][0] <= out_i < win[kind][1]:
                procs[kind].stdin.write(frame_img.tobytes())
    for pr_ in procs.values():
        pr_.stdin.close()
        assert pr_.wait() == 0
    stats['cuts'] = cam.cuts
    stats['frames'] = len(plan)
    stats['sim'] = sim
    stats['info'] = info
    return stats
