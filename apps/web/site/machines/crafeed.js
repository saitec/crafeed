// Crafeed's own machines (packages/forge/crafeed.py). Same rules as the customers': wind up, let go, overshoot, settle.
import { clamp, move, mul, rotate, scale, smooth, stretch } from "./math.js";
import { TAU, turned } from "./toys.js";
import { rig } from "./customers.js";
const S = { x: 3, y: 5, a: 0.28 }, D2 = Math.PI / 180;
const row = (r, n, k, c) => Array.from({ length: n }, () => r.add(0, k, c));

export const OURS = {
  // what every customer sits in: a steel race with balls that never quite stop. Press and they fly round, then coast
  coin: rig(0.2, (r, at) => {
    const N = 26, [cx, cy] = at.c, R = at.r; let a = Math.random() * TAU, v = 0.1;
    Object.defineProperty(r, "slow", { get: () => !r.hover && !r.held && Math.abs(v) < 0.3 && r.lamp.x < 0.01 });
    return {
      always: true,
      press() { v = -0.9; },
      release() { v = 9; },
      update(h) { const rest = r.calm ? 0 : r.hover ? 0.9 : 0.1; v += (rest - v) * h * (r.held ? 0 : 1.25); a = (a + v * h) % TAU; },
      paint(p) { p.body(); for (let i = 0; i < N; i++) { const t = a + i / N * TAU, at2 = move(cx + R * Math.sin(t) - at.ball[0], cy - R * Math.cos(t) - at.ball[1]); p.piece(i ? "ball" : "gem", { at: at2, shadow: { x: 3, y: 5, a: 0.5 }, lit: i ? 0 : r.lamp.x * 0.7 }); } },
    };
  }),
  // the tape is always about to play; press and it runs, then coasts
  creative: rig(0.24, (r, at) => {
    const key = r.add(0, 700, 22); let a = 0, v = 0.35;
    return {
      always: true,
      press() { key.target = 1; v = -1.6; },
      release() { key.target = 0; v = 15; },
      update(h) { const rest = r.hover ? 2.4 : 0.35; v += (rest - v) * h * (r.held ? 0 : 1.1); a += v * h; },
      paint(p) { p.body(); p.piece("reelL", { ...turned(at.L, a, 3), shadow: S }); p.piece("reelR", { ...turned(at.R, a * 1.35, 3), shadow: S }); const k = clamp(key.x, -0.2, 1); p.piece("key", { at: mul(move(k * 3, k * 4), scale(at.key, 1 - k * 0.05, 1 - k * 0.05)), shadow: { x: 7 - k * 5, y: 9 - k * 7, a: 0.36 }, lit: k * 0.5 }); },
    };
  }),
  // the dial clicks on to the next person, a lamp comes on and the faders find their place
  strategy: rig(0.26, (r, at) => {
    let n = 2, was = 2; const k = r.add(0, 170, 11), f = row(r, 3, 150, 11), glow = row(r, 5, 80, 14), P = [[0, 0, 0], [30, -20, 14], [-12, 26, -30], [40, 8, -52], [6, -14, 22]]; glow[2].x = glow[2].target = 1;
    const go = (i) => { n = (i + 5) % 5; k.target = (at.a[n] - at.a[2]) * D2; glow.forEach((g, j) => (g.target = j === n ? 1 : 0)); f.forEach((s, j) => r.cue.after(0.05 * j, () => { s.target = P[n][j]; s.v += (j % 2 ? -1 : 1) * 60; })); };
    r.go = go;
    return {
      press() { k.target -= 0.12; },
      release() { go(r.next ?? n + 1); r.next = null; },
      paint(p) { p.body(); for (let i = 0; i < 5; i++) p.piece(`lamp${i + 1}`, { lit: glow[i].x * 1.1, shadow: glow[i].x > 0.5 ? undefined : undefined }); p.piece("knob", { ...turned(at.c, k.x, 24), shadow: { x: 7, y: 10, a: 0.36 } }); f.forEach((s, i) => p.piece(`fader${i + 1}`, { at: move(clamp(s.x, -74, 74), 0), shadow: { x: 4, y: 7, a: 0.34 } })); },
    };
  }),
  // a coin drops, the bell rings, the wheels move on by one
  sales: rig(0.3, (r, at) => {
    const g = r.add(0, 60, 9), b = r.add(0, 900, 7), h = r.add(0, 260, 13), T = []; let count = 0, y = 0, v = 0, fall = false;
    const drop = () => { count = count >= 4 ? 1 : count + 1; y = -240; v = 0; fall = true; };
    return {
      press() { h.target = 0.3; g.target -= 0.2; },
      release() { h.target = 0; h.v = -7; g.target += 0.2 + TAU / 11 * 3; g.v = 5; r.cue.after(0.09, () => { b.v = 190; }); drop(); },
      update(dt) { if (!fall) return; v += 2600 * dt; y += v * dt; const floor = -(count - 1) * at.step; if (y > floor) { y = floor; if (v > 160) { v *= -0.26; } else { v = 0; fall = false; } } },
      paint(p) {
        p.body(); p.piece("gearA", { ...turned(at.A, g.x, 22), shadow: S }); p.piece("gearB", { ...turned(at.B, -g.x * 22 / 14, 14), shadow: S }); p.piece("cap");
        const s = clamp(b.x, -12, 12) * 0.35; p.piece("bell", { at: move(s, -s * 0.5), shadow: { x: 6, y: 9, a: 0.34 }, lit: Math.min(0.5, Math.abs(s) * 0.12) }); p.piece("hammer", { at: rotate(at.hinge, h.x), shadow: S });
        for (let i = 0; i < Math.max(1, count); i++) p.piece("coin", { at: move([0, -1.6, 1.4, -0.6][i % 4], i === count - 1 ? y : -i * at.step), shadow: { x: 3, y: 4, a: 0.22 } });
      },
    };
  }),
  // the disk ducks in and springs out again
  mac: rig(0.22, (r, at) => {
    const d = r.add(0, 190, 13), w = r.add(0, 30, 6), c = r.add(1, 420, 9), l = r.add(0, 60, 14);
    return {
      press() { d.target = 22; l.target = 1; },
      release() { d.target = 0; d.v = -520; w.target += TAU / 3; w.v = 7; c.v = 5; r.cue.after(0.5, () => { l.target = 0; }); },
      paint(p) { p.body(); p.piece("disk", { at: move(0, clamp(-d.x, -26, 34)), shadow: { x: 4, y: 6, a: 0.3 } }); p.piece("cone", { at: scale(at.cone, c.x, c.x), shadow: S }); p.piece("led", { lit: 0.4 + l.x }); p.piece("wheelA", { ...turned(at.A, w.x, 12), shadow: S }); p.piece("wheelB", { ...turned(at.B, -w.x, 12), shadow: S }); p.piece("cap"); },
    };
  }),
  loupe: rig(0.2, (r, at) => {
    const s = r.add(0, 260, 12);
    return { press() { s.target = 14; }, release() { s.target = 0; s.v = -260; }, paint(p) { p.body(); const k = clamp(s.x, -8, 20) * 0.7; p.piece("spring", { at: stretch(at.b, [at.a[0] + k, at.a[1] + k], at.a) }); } };
  }),
  // the feed unfolds and folds
  mark: rig(0.4, (r, at) => {
    const o = r.add(0, 120, 8), t = r.add(0, 24, 5), dir = { a: [0.5, -0.8], b: [0.9, 0.35], c: [-0.8, 0.6] }, k = () => clamp(o.x, -7, 40);
    return {
      press() { o.target = -6; },
      release() { o.target = 0; o.v = 640; t.target += TAU; t.v = 9; },
      casts: () => Object.entries(dir).map(([name, [x, y]]) => ({ name, x: x * k(), y: y * k() })),
      paint(p) { for (const n of ["c", "b", "a"]) p.piece(n, { at: move(dir[n][0] * k(), dir[n][1] * k()) }); },
    };
  }),
  // a sip, a slosh, and it fills up again
  chai: rig(0.44, (r, at) => {
    const lvl = r.add(0, 60, 9), sl = r.add(0, 90, 3.6); let t = 0;
    return {
      always: true,
      press() { lvl.target = 74; sl.target = 0.05; },
      release() { lvl.target = 0; sl.target = 0; sl.v = -1.5; },
      update(h) { t += h; sl.v += (r.tiltX?.x ?? 0) * -2.2 * h * 10; },
      paint(p) {
        const l = clamp(lvl.x, -6, 90), a = clamp(sl.x, -0.06, 0.06), y = l, w = 1 - l * 0.00085;
        for (let i = 0; i < 3; i++) { const q = (t * 0.22 + i / 3) % 1; p.piece(`steam${i + 1}`, { at: mul(move(Math.sin(t * 0.9 + i * 2) * 5, 14 - q * 26), scale([206 + i * 50, 78], 1, 0.8 + 0.3 * q)), alpha: smooth(0, 0.3, q) * smooth(1, 0.55, q) * 0.4 }); }
        p.body(); const top = [at.top[0], at.top[1]], m = mul(rotate([256, 176 + y], a), move(0, 0));
        p.piece("tea", { at: mul(m, stretch([256, 176], [256, 176 + y], [256, 414])), lit: 0.1 });
        at.bub.forEach((b, i) => { const q = (t * (0.14 + i * 0.05) + i * 0.37) % 1, by = 392 - q * (212 - y); p.piece(`bub${i + 1}`, { at: move(256 + (b[0] - 256) * 0.9 + Math.sin(t * 2 + i) * 3 - b[0], by - b[1]), alpha: smooth(0, 0.12, q) * smooth(1, 0.9, q) }); });
        p.piece("foam", { at: mul(m, mul(move(0, y), scale(top, w, 1))), shadow: { x: 2, y: 4, a: 0.2 } }); p.piece("cap", { alpha: 0.2 });
      },
    };
  }),
  // wind it, let go, and it runs back to the top
  timer: rig(0.42, (r, at) => {
    const h = r.add(0, 30, 6), c = r.add(0, 600, 18), [n1, n2, n3] = at.n; let t = 0;
    return {
      always: true,
      press() { c.target = 9; h.target = 2.5; },
      release() { c.target = 0; c.v = -200; h.target = 0; h.v = -9; },
      update(dt) { t += dt; if (!r.held && Math.abs(h.v) < 0.05 && Math.abs(h.x - h.target) < 0.05) h.target = (Math.floor(t * 1) % 30) * Math.PI / 30; },
      paint(p) { const a = h.x; p.piece("crown", { at: move(0, clamp(c.x, -5, 12)), shadow: S }); p.body(); const G = at.g; p.piece("g1", { ...turned(G[0], a * 3, n1), shadow: S }); p.piece("g2", { ...turned(G[1], -a * 3 * n1 / n2, n2), shadow: S }); p.piece("g3", { ...turned(G[2], a * 5, n3), shadow: S }); p.piece("hand", { at: rotate(at.c, a), shadow: { x: 6, y: 9, a: 0.36 } }); p.piece("cap"); },
    };
  }),
  // turn it up
  flame: rig(0.34, (r, at) => {
    const k = r.add(0, 120, 10), f = r.add(0, 70, 6); let t = 0;
    return {
      always: true,
      press() { k.target = -0.5; f.target = -0.2; },
      release() { k.target += 0.5 + TAU / 4; k.v = 10; f.target = 0; f.v = 4; },
      update(h) { t += h; },
      paint(p) { p.body(); const w = (s, a) => Math.sin(t * s) * a + Math.sin(t * s * 1.73 + 1) * a * 0.6, g = clamp(f.x, -0.3, 0.12); p.piece("mid", { at: mul(rotate(at.base, w(4.3, 0.018)), scale(at.base, 1 + g * 0.3 + w(3.1, 0.012), 1 + g + w(5.7, 0.022))), lit: 0.25 }); p.piece("core", { at: mul(rotate(at.base, w(6.1, 0.03)), scale(at.base, 1 + g * 0.5, 1 + g * 1.3 + w(7.3, 0.04))), lit: 0.3 }); p.piece("knob", { ...turned(at.knob, k.x, 14), shadow: S }); },
    };
  }),
  // pour, bounce, sort. Every ball is an ad.
  sorter: (at, sheet) => {
    const R = 13, r = rig(0.3, (r) => {
      const gate = r.add(0, 130, 9), B = [], L = ["ba", "bb", "bc", "bd"], W = at.wall, seg = at.funnel; let wait = 0, seed = 7, left = 0;
      const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647), S1 = (a, b, x, y) => { const dx = b[0] - a[0], dy = b[1] - a[1], t = clamp(((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)); return [a[0] + dx * t, a[1] + dy * t]; };
      const put = (x, y) => { B.push({ x, y, vx: (rnd() - 0.5) * 160, vy: 40, k: L[(rnd() * 4) | 0], a: 0, still: 0, out: 0 }); if (B.length > 46) { const old = B.find((b) => !b.out && b.still > 0.3) ?? B[0]; old.out = 0.001; } };
      r.pour = (n) => { left = Math.min(60, left + n); }; r.balls = B; r.count = () => B.reduce((o, b) => (b.y > 500 && (b.x > at.div[1][0] && b.x < at.div[2][0] ? o.mid++ : o.side++), o), { mid: 0, side: 0 });
      const hit = (b, cx, cy, d, e) => { const nx = b.x - cx, ny = b.y - cy, l = Math.hypot(nx, ny); if (l >= d || !l) return false; const ux = nx / l, uy = ny / l, vn = b.vx * ux + b.vy * uy; b.x = cx + ux * d; b.y = cy + uy * d; if (vn < 0) { b.vx -= (1 + e) * vn * ux; b.vy -= (1 + e) * vn * uy; } return true; };
      const step = (h) => {
        if (left > 0 && (wait -= h) <= 0) { left--; wait = 0.07; put(500 + rnd() * 100, 74); }
        for (const b of B) {
          b.vy += 1500 * h; b.x += b.vx * h; b.y += b.vy * h; b.vx *= 1 - 0.25 * h;
          for (const q of at.pegs) if (Math.abs(q[0] - b.x) < 26 && Math.abs(q[1] - b.y) < 26 && hit(b, q[0], q[1], R + 9.5, 0.42)) b.vx += (rnd() - 0.5) * 50;
          for (const [x0, y0, x1, y1] of seg) { const c = S1([x0, y0], [x1, y1], b.x, b.y); hit(b, c[0], c[1], R + 6.5, 0.25); }
          for (const [x, y0] of at.div) { const c = S1([x, y0 + 6], [x, 640], b.x, b.y); hit(b, c[0], c[1], R + 6, 0.2); }
          { const g = gate.x, c = at.gate, d = Math.hypot(b.x - c[0], b.y - c[1]); if (d < 60) { hit(b, c[0], c[1], R + 21, 0.2); for (let i = 0; i < 4; i++) { const a = i * TAU / 4 + 0.4 + g, e = [c[0] + 44 * Math.cos(a), c[1] + 44 * Math.sin(a)], q = S1(c, e, b.x, b.y); if (hit(b, q[0], q[1], R + 6, 0.2)) { b.vx -= gate.v * (q[1] - c[1]) * 0.12; b.vy += gate.v * (q[0] - c[0]) * 0.12; } } } }
          if (b.x < W[0] + R) { b.x = W[0] + R; b.vx = Math.abs(b.vx) * 0.4; } if (b.x > W[2] - R) { b.x = W[2] - R; b.vx = -Math.abs(b.vx) * 0.4; }
          const fl = (b.x > 486 && b.x < 614 ? 612 : W[3]) - R; if (b.y > fl) { b.y = fl; b.vy = b.vy > 60 ? -b.vy * 0.3 : 0; b.vx *= 0.96; }
        }
        for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) { const a = B[i], b = B[j], dx = b.x - a.x, dy = b.y - a.y; if (Math.abs(dx) > 26 || Math.abs(dy) > 26) continue; const l = Math.hypot(dx, dy); if (l >= 2 * R || !l) continue; const ux = dx / l, uy = dy / l, o = (2 * R - l) / 2, v = (b.vx - a.vx) * ux + (b.vy - a.vy) * uy; a.x -= ux * o; a.y -= uy * o; b.x += ux * o; b.y += uy * o; if (v < 0) { const k = v * 0.6; a.vx += k * ux; a.vy += k * uy; b.vx -= k * ux; b.vy -= k * uy; } }
        for (let i = B.length - 1; i >= 0; i--) { const b = B[i]; b.still = Math.hypot(b.vx, b.vy) < 30 ? b.still + h : 0; if (b.out) { b.out += h * 2.4; if (b.out >= 1) B.splice(i, 1); } }
      };
      return {
        press() { gate.target -= 0.4; },
        release() { gate.target += 0.4 + TAU / 4 * 2; gate.v = 9; r.pour(14); r.onpour?.(); },
        busy: () => left > 0 || B.some((b) => b.still < 0.8 || b.out),
        update(h) { step(h); },
        paint(p) { p.body(); for (const b of B) { const i = L.indexOf(b.k), win = b.y > 520 && b.x > at.div[1][0] && b.x < at.div[2][0], a = 1 - b.out, o = at.ball[i]; const m = win ? move(b.x - at.gold[0], b.y - at.gold[1]) : move(b.x - o[0], b.y - o[1]); p.piece(win ? "gold" : b.k, { at: m, alpha: a, shadow: { x: 4, y: 7, a: 0.36 * a } }); } p.piece("gate", { ...turned(at.gate, gate.x, 4), shadow: S }); },
      };
    })(at, sheet);
    return r;
  },
};
