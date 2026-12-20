// Rage Blast, phase 1 (gather). Scene-scale rework of the library's implosion: the gathering streaks, pulse rings and
// core are adapted from Sprite Fusion's open-source energy charge (https://www.spritefusion.com/pixel-art-vfx/energy),
// MIT License, Copyright (c) 2026 Hugo Duprez. Scaled by K for 109 px tall characters; palette = Meruem's aura (mint / blue-violet).
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, WHITE, hex, mix } from "../../core/index.js";
import { cull } from "./_lib.js";

const K = 2.8;
export const meta = {
  name: "Rage gather",
  desc: "Aura is dragged in from all round and crushed into a white point at the hand: streaks and grit rush inward, a dark sphere and rings contract, and the core trembles in a held beat.",
  tags: ["energy", "charge", "aura", "collapse", "one-shot"],
  size: [560, 500],
  origin: [280, 250],
  duration: 1.04,
  loop: false,
  fps: 30,
  bg: "dark",
  options: { palette: ["#07101a", "#143a3a", "#2a7a62", "#52c496", "#9af0c0", "#d8ffe8", "#ffffff"], accent: ["#140a30", "#38208a", "#6a56d8", "#a898ff", "#e0d8ff"], seed: 12 },
};

const SUCK = 0.78, VOID = hex("#04060c");

export function create(o) {
  const C = fit(o.palette, 7), V = fit(o.accent, 5), R = new Rng(o.seed);
  const ps = new Particles({ rng: R, sparks: [C[6], C[5], C[4], V[3]] }), lights = new Lights();
  const grit = Array.from({ length: 90 }, () => {
    const t0 = R.range(0, 0.4);
    return { a: R.range(0, TAU), d: R.range(40, 86) * K, t0, T: R.range(0.3, SUCK - 0.04 - t0), spin: R.sign() * R.range(0.6, 1.6), c: R.pick([C[2], C[3], C[4], V[2], V[3], hex("#4a4458")]) };
  });
  let t = 0;
  return {
    update(dt) {
      t += dt;
      if (t < SUCK - 0.26) {
        const k = t / SUCK;
        for (let n = 0; n < 2 + Math.floor(k * 6); n++) {
          if (!R.chance(0.9)) continue;
          const a = R.range(0, TAU), D = R.range(34, 82) * (1 - 0.3 * k) * K, T = R.range(0.14, 0.24), v = (D * 3) / (Math.exp(3 * T) - 1);
          ps.spawn(P.STREAK, Math.cos(a) * D, Math.sin(a) * D, -Math.cos(a) * v, -Math.sin(a) * v, T, R.chance(0.5) ? C[5] : R.chance(0.5) ? C[4] : V[3]);
        }
        if (R.chance(16 * dt)) {
          const a = R.range(0, TAU), D = R.range(50, 80) * K;
          ps.spawn(P.VAPOUR, Math.cos(a) * D, Math.sin(a) * D, -Math.cos(a) * 90 * K, -Math.sin(a) * 90 * K, R.range(0.4, 0.6), C[3], R.range(3, 5) * K);
        }
      }
      ps.update(dt);
      cull(ps, -meta.origin[0] + 3, -meta.origin[1] + 3, meta.size[0] - meta.origin[0] - 3, meta.size[1] - meta.origin[1] - 3);
      lights.update(dt);
    },
    draw(p) {
      const k = clamp(t / SUCK), still = t > SUCK;
      if (k < 1) {
        const vr = 64 * K * (1 - ease.inCubic(k)) + 3;
        p.disc(0, 0, vr, VOID, 0.3 + 0.4 * k);
        p.ring(0, 0, vr + 1, 2, k < 0.5 ? C[3] : C[4], 0.5 + 0.5 * k);
        p.glowRing(0, 0, vr, 7, C[4], 0.18 + 0.3 * k);
      }
      for (let i = 0; i < 4; i++) {
        const u = (t - i * 0.17) / 0.34;
        if (u <= 0 || u >= 1) continue;
        p.ring(0, 0, (70 - i * 8) * K * (1 - ease.inQuad(u)) + 2, u > 0.7 ? 3 : 2, u > 0.6 ? C[5] : V[2], 0.4 + 0.6 * u);
      }
      for (const q of grit) {
        const u = (t - q.t0) / q.T;
        if (u <= 0 || u >= 1) continue;
        const d = q.d * (1 - ease.inCubic(u)), a = q.a + q.spin * ease.inQuad(u) * 2, x = Math.cos(a) * d, y = Math.sin(a) * d;
        const d2 = d + (4 * u * u + 0.5) * K;
        p.line(Math.cos(a - q.spin * 0.1) * d2, Math.sin(a - q.spin * 0.1) * d2, x, y, (v) => (v < 0.5 ? mix(q.c, VOID, 0.4) : q.c));
      }
      // core: hotter as it is crushed, then a white point trembling in the held beat
      const jit = still ? (Math.floor(t * 40) % 2 ? 1 : -1) : 0, cr = (still ? 1.6 : 1 + 3.5 * (1 - k) * k * 4) * 1.8;
      const fadeOut = 1 - smooth(meta.duration - 0.12, meta.duration - 0.03, t);
      p.disc(jit, 0, cr + 6, VOID, 0.85 * fadeOut);
      p.circle(jit, 0, (cr + 2) * fadeOut, C[4]);
      p.circle(jit, 0, cr * fadeOut, WHITE);
      p.glow(0, 0, (10 + 26 * k) * K, C[4], (0.3 + 0.5 * k) * fadeOut);
      if (still) p.glow(0, 0, 14, WHITE, (0.4 + 0.2 * Math.sin(t * 60)) * fadeOut);
      ps.draw(p);
      lights.draw(p);
    },
  };
}
