// Rage Blast, phase 2 (release). Scene-scale rework of the library's plasma-explosion for a spherical AURA detonation
// (no lightning): the release flash, rings and flare are adapted from Sprite Fusion's open-source energy
// (https://www.spritefusion.com/pixel-art-vfx/energy), MIT License, Copyright (c) 2026 Hugo Duprez.
// Origin = centre of the blast; the road is `floor` px below it. Palette = Meruem's aura (mint / blue-violet).
import { Particles, Lights, Bits, B, P, PF, Rng, fit, band, flare, sparkle, clamp, smooth, ease, noise, TAU, WHITE, hex, mix } from "../../core/index.js";
import { cull } from "./_lib.js";

const K = 3.3;
export const meta = {
  name: "Rage release",
  desc: "A spherical aura detonation: white flash, boiling mint-violet ball thinning to a shell, shock rings, a road shock wave with dust and thrown chunks, then falling motes.",
  tags: ["explosion", "aura", "energy", "shockwave", "one-shot"],
  size: [700, 560],
  origin: [350, 230],
  duration: 3.0,
  loop: false,
  fps: 30,
  bg: "dark",
  options: {
    palette: ["#07101a", "#143a3a", "#2a7a62", "#52c496", "#9af0c0", "#d8ffe8", "#ffffff"],
    accent: ["#140a30", "#38208a", "#6a56d8", "#a898ff", "#e0d8ff"],
    dust: "#8c7f9e", chunk: "#5a5470", floor: 72, seed: 21,
  },
};

const BALL = 0.6;
const shell = (t) => (5 + 30 * ease.outCubic(clamp(t / BALL))) * K * 1.5;   // the ball itself is 1.5x the ring scale: the aura sphere should swallow both fighters

export function create(o) {
  const C = fit(o.palette, 7), V = fit(o.accent, 5), R = new Rng(o.seed), FL = o.floor, floor = () => FL;
  const DUST = hex(o.dust), CH = hex(o.chunk);
  const ps = new Particles({ rng: R, ground: floor, sparks: [C[6], C[5], C[4], V[3]] }), lights = new Lights(), bits = new Bits({ ground: floor });
  const [W, H] = meta.size, [OX, OY] = meta.origin;
  lights.add(0, 0, 96 * K, C[4], 1, 0.7);
  lights.add(0, 0, 40 * K, WHITE, 0.9, 0.12);
  lights.add(0, 0, 70 * K, V[2], 0.5, 1.2);
  lights.add(0, FL, 60 * K, C[3], 0.5, 0.5);
  for (let i = 0; i < 70; i++) {                                   // motes flung out of the core
    const a = R.range(0, TAU), sp = R.range(140, 360) * K * 0.8;
    ps.spawn(P.MOTE, Math.cos(a) * 4, Math.sin(a) * 4, Math.cos(a) * sp, Math.sin(a) * sp, R.range(0.2, 0.46), R.pick([C[6], C[5], C[4], V[3]]), R.range(0.9, 1.5));
  }
  for (let i = 0; i < 44; i++) {                                   // slow flakes of aura that hang and drift
    const a = R.range(0, TAU), sp = R.range(40, 140) * K * 0.7;
    ps.spawn(P.FLAKE, Math.cos(a) * 10, Math.sin(a) * 10, Math.cos(a) * sp, Math.sin(a) * sp, R.range(1.0, 2.0), R.pick([C[5], V[3], V[4]]), R.range(0.8, 1.8));
  }
  // road: a skirt of dust rolling out both ways, a tall plume, chunks of road thrown up and out
  for (let i = 0; i < 30; i++) {
    const s = R.sign();
    ps.spawn(P.SMOKE, s * R.range(10, 40), FL - R.range(2, 10), s * R.range(160, 420), -R.range(2, 24), R.range(1.6, 2.6), DUST, R.range(7, 12) * 1.4, R.range(0.04, 0.22), PF.BIG);
  }
  for (let i = 0; i < 20; i++)
    ps.spawn(P.SMOKE, R.range(-30, 30), FL - R.range(2, 12), R.range(-60, 60), -R.range(60, 200), R.range(2.0, 2.9), mix(DUST, C[2], 0.25), R.range(10, 16) * 1.3, R.range(0.1, 0.3), PF.BIG);
  for (let i = 0; i < 26; i++) {
    const s = R.sign(), a = -Math.PI / 2 + s * R.range(0.15, 1.1), sp = R.range(260, 620);
    bits.add({ kind: B.CHUNK, x: s * R.range(8, 60), y: FL - 2, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, g: 1, drag: 0.3, bounce: 0.25, life: R.range(2.0, 2.8), a: R.range(0, TAU), va: R.range(-12, 12), s: R.range(1.6, 3.8) });
  }
  for (let i = 0; i < 120; i++) {
    const s = R.sign(), a = -Math.PI / 2 + s * R.range(0.1, 1.3), sp = R.range(200, 560);
    ps.spawn(P.GRIT, s * R.range(6, 70), FL - 1, Math.cos(a) * sp, Math.sin(a) * sp, R.range(1.0, 2.0), R.pick([CH, DUST, mix(CH, C[2], 0.3)]), R.chance(0.4) ? 2 : 1, R.range(0, 0.12));
  }
  let t = 0;
  return {
    update(dt) {
      t += dt;
      if (t > 0.12 && t < 1.0 && R.chance(40 * dt)) {               // the shell sheds sparkles as it thins
        const a = R.range(0, TAU), r = shell(t);
        ps.spawn(P.STAR, Math.cos(a) * r, Math.sin(a) * r, Math.cos(a) * R.range(10, 40), Math.sin(a) * R.range(10, 40), R.range(0.3, 0.7), R.chance(0.5) ? C[5] : V[4], R.range(0.6, 1.8));
      }
      bits.update(dt);
      ps.update(dt);
      cull(ps, -OX + 3, -OY + 3, W - OX - 3, H - OY - 3);
      lights.update(dt);
    },
    drawBack(p) {
      tilted(p, t, C, V, true);
      const f = t / 0.7;                                              // far half of the road shock wave
      if (f < 1) band(p, 0, FL, 20 + 290 * ease.outCubic(f), 0.16, Math.max(1, 5 * (1 - f)), 1.1 - f, [V[1], V[2], C[4], C[6]], (g) => Math.sin(g) < 0, f < 0.2);
      ps.draw(p, "back");
    },
    draw(p) {
      if (t < BALL) {
        const u = t / BALL, r = shell(t), hollow = smooth(0.35, 1, u), boil = Math.floor(t * 20);
        p.shade(-r - 3, -r - 3, r + 3, r + 3, (x, y, out) => {
          const d = Math.hypot(x, y), a = Math.atan2(y, x), edge = r * (1 + 0.1 * noise(a * 3 + boil * 0.7, 3));
          if (d > edge) return;
          const v = d / edge;
          if (v < hollow * 0.92) return;
          const n = noise(a * 4 + d * 0.1 + boil * 0.5, 5), w = v + n * 0.14, fil = Math.abs(Math.sin(a * 5 + d * 0.12 - t * 14 + n * 2.5)) < 0.1;
          out.k = 0.25 * (1 - u);
          if (v > 0.9) return V[2];
          if (fil && v > 0.3) return u < 0.5 ? WHITE : C[5];
          return w < 0.32 - u * 0.25 ? WHITE : w < 0.52 ? C[5] : w < 0.72 ? C[4] : w < 0.86 ? (u < 0.5 ? C[3] : V[3]) : V[2];
        });
        p.glow(0, 0, r * 1.6 + 6, C[4], 0.6 * (1 - u));
      }
      if (t < 0.07) p.circle(0, 0, (9 - t * 60) * K, WHITE);
      if (t < 0.3) flare(p, 0, 0, 52 * K * Math.pow(1 - t / 0.3, 1.3), 1 - t / 0.3, C);
      const u1 = t / 0.5;                                              // shock rings: a fast bright one, a slower violet one
      if (u1 < 1) {
        p.ring(0, 0, (8 + 84 * ease.outCubic(u1)) * K, Math.max(1, 6 * (1 - u1)), u1 < 0.25 ? WHITE : C[5], 1.15 - u1);
        p.glowRing(0, 0, (8 + 84 * ease.outCubic(u1)) * K, 9, C[4], 0.35 * (1 - u1));
      }
      const u2 = (t - 0.06) / 0.7;
      if (u2 > 0 && u2 < 1) p.ring(0, 0, (6 + 60 * ease.outCubic(u2)) * K, Math.max(1, 4 * (1 - u2)), V[3], 1.1 - u2);
      // aura tongues: long streaks licking out of the heart, re-struck every few frames, shorter as the charge runs out
      const left = 1 - smooth(0.12, 0.8, t), strike = Math.floor(t * 18);
      if (left > 0) {
        const r = new Rng(o.seed + strike * 31), n = 8 + Math.round(10 * left);
        for (let i = 0; i < n; i++) {
          const a = (i / n) * TAU + r.range(-0.2, 0.2), r0 = shell(t) * 0.9, L = r.range(18, 60) * K * (0.45 + 0.55 * left);
          p.line(Math.cos(a) * r0, Math.sin(a) * r0, Math.cos(a) * (r0 + L), Math.sin(a) * (r0 + L), (u) => (u < 0.4 ? C[5] : u < 0.75 ? C[4] : V[3]), (u) => left * (1 - u));
        }
      }
      tilted(p, t, C, V, false);
      const f = t / 0.7;                                               // near half of the road shock wave
      if (f < 1) band(p, 0, FL, 20 + 290 * ease.outCubic(f), 0.16, Math.max(1, 5 * (1 - f)), 1.1 - f, [V[1], V[2], C[4], C[6]], (g) => Math.sin(g) >= 0, f < 0.2);
      for (const b of bits.list) drawChunk(p, b, CH, C);
      ps.draw(p, "front");
      lights.draw(p);
    },
  };
}

function drawChunk(p, b, CH, C) {
  const s = b.s, c = Math.cos(b.a), n = Math.sin(b.a);
  const pts = [[-s, -s * 0.8], [s, -s * 0.6], [s * 0.8, s * 0.9], [-s * 0.9, s * 0.7]].map(([x, y]) => [b.x + x * c - y * n, b.y + x * n + y * c]);
  p.poly(pts, mix(CH, C[3], 0.15));
  p.line(pts[0][0], pts[0][1], pts[1][0], pts[1][1], mix(CH, WHITE, 0.35), 1);
}

function tilted(p, t, C, V, back) {
  const u = (t - 0.03) / 0.6;
  if (u <= 0 || u >= 1) return;
  band(p, 0, 4, (12 + 86 * ease.outCubic(u)) * K, 0.28, Math.max(1, 6 * (1 - u)), 1.15 - u, [V[1], V[2], C[4], C[5]], (g) => (Math.sin(g) < 0) === back, u < 0.15);
}
