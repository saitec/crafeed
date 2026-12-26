// Crafeed's own machines (packages/forge/crafeed.py). Same rules as the customers': wind up, let go, overshoot, settle.
import { clamp, move, mul, rotate, scale, smooth, stretch } from "./math.js";
import { TAU, turned } from "./toys.js";
import { rig } from "./customers.js";
const S = { x: 3, y: 5, a: 0.28 }, D2 = Math.PI / 180;
const row = (r, n, k, c) => Array.from({ length: n }, () => r.add(0, k, c));

export const OURS = {
  // press the ad: the wheels turn, the lift takes a coin up, it rolls down, rings the bell and joins the queue again
  bag: rig(0.3, (r, at) => {
    const key = r.add(0, 520, 20), gear = r.add(0, 60, 9), bell = r.add(0, 700, 5), R = at.r, [lx, ly] = at.lift, TOP = at.top[1];
    // where the middle of a coin runs: up in the lift, along the top rail, past the bell, along the bottom rail, into the lift
    const over = ([[x0, y0], [x1, y1]]) => { const l = Math.hypot(x1 - x0, y1 - y0), n = [(y1 - y0) / l, -(x1 - x0) / l], k = (n[1] < 0 ? 1 : -1) * (R + 6.5); return [[x0 + n[0] * k, y0 + n[1] * k], [x1 + n[0] * k, y1 + n[1] * k]]; };
    const [a0, a1] = over(at.rail1), [b0, b1] = over(at.rail2), way = [[lx, ly], [lx, TOP], a0, a1, [(a1[0] + b0[0]) / 2 - 10, (a1[1] + b0[1]) / 2], b0, b1, [lx, ly]], len = [0];
    for (let i = 1; i < way.length; i++) len.push(len[i - 1] + Math.hypot(way[i][0] - way[i - 1][0], way[i][1] - way[i - 1][1]));
    const END = len.at(-1), UP = len[1], GAP = 2 * R + 3, where = (d) => { let i = 1; while (i < way.length - 1 && d > len[i]) i++; const t = (d - len[i - 1]) / (len[i] - len[i - 1]); return [way[i - 1][0] + (way[i][0] - way[i - 1][0]) * t, way[i - 1][1] + (way[i][1] - way[i - 1][1]) * t]; };
    // the queue. The first one stands in the lift
    let coins = [0, 1, 2].map((i) => ({ d: END - i * GAP, v: 0, a: 0 })), cup = 0, hold = false, go = 0;
    return {
      press() { key.target = 1; gear.target -= 0.16; },
      release() { key.target = 0; gear.target += 0.16 + TAU; go = Math.min(3, go + 1); },
      busy: () => go > 0 || cup > 0.5 || coins.some((c) => c.v > 4),
      update(h) {
        if (!hold && go && cup < 0.5 && coins[0].d > END - 1) { hold = true; go--; coins[0].d = 0; coins[0].v = 0; }
        if (hold) { const c = coins[0]; c.d = Math.min(UP, c.d + 620 * h); cup = c.d; if (c.d >= UP) { hold = false; c.v = 130; coins.push(coins.shift()); } }
        else cup = Math.max(0, cup - 900 * h);
        coins.forEach((c, i) => {
          if (hold && !i) return;
          // nobody gets on while the lift is away, and nobody jumps the queue
          const j = hold ? i - 1 : i, stop = Math.min((hold || cup > 0.5 ? END - GAP : END) - j * GAP, j ? coins[i - 1].d - GAP : END);
          if (c.d >= stop - 0.5 && Math.abs(c.v) < 60) { c.d = Math.min(c.d, stop + 0.5); c.v = 0; return; }
          const fall = c.d > len[3] && c.d < len[5], was = c.d; c.v += (fall ? 1500 : c.d < len[2] ? 700 : 420) * h; c.v = Math.min(c.v, 760); c.d += c.v * h; c.a -= (c.d - was) / R;
          if (was < len[3] - R * 0.4 && c.d >= len[3] - R * 0.4) bell.v = 26;
          if (c.d >= stop) { c.d = stop; c.v = c.v > 160 ? -c.v * 0.12 : 0; }
        });
        for (const c of coins) if (c.v === 0) c.a -= Math.sin(c.a) * Math.min(1, 7 * h);
      },
      paint(p) {
        p.body(); const g = gear.x;
        p.piece("bell", { at: rotate(at.bell, bell.x * 0.16, 1 + Math.abs(bell.x) * 0.05), shadow: S, lit: clamp(Math.abs(bell.x) * 0.5, 0, 0.35) });
        p.piece("gearA", { ...turned(at.A, g, 14), shadow: S }); p.piece("gearB", { ...turned(at.B, -g * 1.4, 10), shadow: S }); p.piece("gearC", { ...turned(at.C, g, 14), shadow: S });
        p.piece("key", { at: rotate(at.key, 0, 1 - clamp(key.x, -0.2, 1.2) * 0.07), shadow: { x: 4 - key.x * 3, y: 7 - key.x * 5, a: 0.3 }, lit: clamp(key.x, 0, 1) * 0.12 });
        for (const c of coins) { const [x, y] = where(c.d), m = move(x - lx, y - ly); p.piece("coin", { at: m, shadow: { x: 5, y: 8, a: 0.32 } }); p.piece("sign", { at: mul(m, rotate(at.coin, c.a)) }); }
        p.piece("cup", { at: move(0, -cup), shadow: { x: 4, y: 7, a: 0.3 } });
      },
    };
  }),
  // pull the arm back, let it kick the reel, and the tape runs and coasts
  play: rig(0.28, (r, at) => {
    const arm = r.add(0, 420, 13); let a = 0, v = 0;
    return {
      press() { arm.target = 24; v = -1.4; },
      release() { arm.target = 0; arm.v = -420; v = 15; },
      busy: () => Math.abs(v) > 0.05,
      update(h) { v -= v * h * (r.held ? 0 : 1.25); if (Math.abs(v) < 0.05 && !r.held) v = 0; a += v * h; },
      paint(p) {
        const d = clamp(arm.x, -5, 30); p.body(); p.piece("spring", { at: stretch(at.arm, [at.arm[0] + d, at.arm[1]], at.stop), shadow: S });
        p.piece("reel", { ...turned(at.reel, a, 3), shadow: { x: 8, y: 11, a: 0.34 } }); p.piece("arm", { at: move(d, 0), shadow: S });
      },
    };
  }),
  // it thinks in steps: one, two, and then it sees it
  knight: rig(0.3, (r, at) => {
    const g = r.add(0, 190, 11), e = r.add(0, 260, 12), step = TAU / 15 * 2;
    return {
      press() { g.target -= 0.16; e.target = 1; },
      release() { g.target += 0.16 + step; g.v += 5; for (const t of [0.24, 0.48]) r.cue.after(t, () => { g.target += step; g.v += 5; }); r.cue.after(0.62, () => { e.target = 0; e.v = -9; }); },
      paint(p) {
        p.body(); p.piece("gearA", { ...turned(at.A, g.x, 15), shadow: { x: 5, y: 8, a: 0.32 } }); p.piece("gearB", { ...turned(at.B, -g.x * 1.5, 10), shadow: { x: 5, y: 8, a: 0.32 } });
        const k = clamp(e.x, -0.5, 1.2); p.piece("eye", { at: move(k * 3.5, k * 5) });
      },
    };
  }),
  // the hammer swings back, and lets the bell have it
  tag: rig(0.3, (r, at) => {
    const REST = 0.09, h = r.add(REST, 300, 9), b = r.add(0, 1500, 8); let rung = 1;
    return {
      press() { h.target = 0.46; rung = 0; },
      release() { h.target = REST; h.v = -9; },
      update() { if (h.x < 0) { h.x = 0; if (h.v < -1) { if (!rung) { rung = 1; b.v = 330; } h.v *= -0.45; } } },
      paint(p) {
        const a = h.x, q = clamp(b.x, -7, 7); p.body(); p.piece("spring", { at: stretch([306, 560], [306 + a * 16, 560], [158, 560]), shadow: S });
        p.piece("bell", { at: move(q * 0.8, -q * 0.5), shadow: { x: 9, y: 13, a: 0.36 }, lit: Math.min(0.4, Math.abs(q) * 0.08) }); p.piece("hammer", { at: rotate(at.hinge, a), shadow: { x: 5, y: 8, a: 0.32 } }); p.piece("cap");
      },
    };
  }),
  bead: rig(0, () => ({ paint(p) { p.body(); } })),
  // the disk ducks in and springs out again
  mac: rig(0.22, (r, at) => {
    const d = r.add(0, 190, 13), w = r.add(0, 30, 6), c = r.add(1, 420, 9), l = r.add(0, 60, 14);
    return {
      press() { d.target = 22; l.target = 1; },
      release() { d.target = 0; d.v = -520; w.target += TAU / 3; w.v = 7; c.v = 5; r.cue.after(0.5, () => { l.target = 0; }); },
      paint(p) { p.body(); p.piece("disk", { at: move(0, clamp(-d.x, -26, 34)), shadow: { x: 4, y: 6, a: 0.3 } }); p.piece("cone", { at: scale(at.cone, c.x, c.x), shadow: S }); p.piece("led", { lit: 0.4 + l.x }); p.piece("wheelA", { ...turned(at.A, w.x, 13), shadow: S }); p.piece("wheelB", { ...turned(at.B, -w.x, 13), shadow: S }); p.piece("cap"); },
    };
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
      update(h) { t += h; },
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
  // turn the page, and it's Monday again. It's always Monday
  calendar: rig(0.42, (r, at) => {
    const f = r.add(1, 120, 9), g = r.add(0, 40, 7), [n1, n2] = at.n;
    return {
      casts: () => [{ name: "page", y: (clamp(f.x, 0.12, 1.03) - 1) * 60 }],
      press() { f.target = 0.88; g.target = -0.25; },
      release() { f.target = 0.16; f.v = -3; g.target = 0; g.v = 9; r.cue.after(0.42, () => { f.target = 1; }); },
      paint(p) { const q = clamp(f.x, 0.12, 1.03); p.body(); p.piece("g1", { ...turned(at.g[0], g.x, n1), shadow: S }); p.piece("g2", { ...turned(at.g[1], -g.x * n1 / n2, n2), shadow: S }); p.piece("page", { at: scale(at.hinge, 1, q), lit: (1 - q) * 0.12, shadow: { x: 4, y: 5 + (1 - q) * 10, a: 0.3 } }); p.piece("cap", { shadow: S }); },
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
      paint(p) { p.body(); const f0 = r.fade(), w = (s, a) => (Math.sin(t * s) * a + Math.sin(t * s * 1.73 + 1) * a * 0.6) * f0, g = clamp(f.x, -0.3, 0.12); p.piece("mid", { at: mul(rotate(at.base, w(4.3, 0.018)), scale(at.base, 1 + g * 0.3 + w(3.1, 0.012), 1 + g + w(5.7, 0.022))), lit: 0.25 }); p.piece("core", { at: mul(rotate(at.base, w(6.1, 0.03)), scale(at.base, 1 + g * 0.5, 1 + g * 1.3 + w(7.3, 0.04))), lit: 0.3 }); p.piece("knob", { ...turned(at.knob, k.x, 14), shadow: S }); },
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
      // it comes with a few in it already. Same seed, same balls, so the picture and the live one agree
      left = 22; for (let i = 0; i < 1100; i++) step(1 / 120); for (const b of B) { b.vx = b.vy = 0; b.still = 1; }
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
  // a steel rod. Nobody presses it
  rail: rig(0, () => ({ paint(p) { p.body(); } })),
  // the light switch, from merins-corner: the glowing wire warms up and cools down
  bulb: rig(0.16, (r) => {
    const heat = r.add(1, 130, 13), c = r.add(0, 420, 11); r.lit = true;
    return {
      press() { c.target = 9; },
      release() { c.target = 0; c.v = -300; if (r.lit) heat.v = 9; },
      update() { heat.target = r.lit ? 1 : 0; },
      paint(p) { const at = stretch([307, 186], [307 - c.x, 186], [205, 186]); p.body(); p.piece("coil", { at }); if (heat.x > 0.01) p.piece("hot", { at, alpha: clamp(heat.x) }); },
    };
  }),
  // sound on, sound off, also from merins-corner
  speaker: rig(0.16, (r) => {
    const cone = r.add(0, 520, 11), waves = row(r, 2, 260, 13), loud = r.add(1, 160, 17), c = [262, 256]; r.loud = true;
    return {
      press() { cone.target = -20; },
      release() { cone.target = 0; cone.v = 560; waves.forEach((w, i) => r.cue.after(0.05 + i * 0.09, () => { w.v = 430; })); },
      update() { loud.target = r.loud ? 1 : 0; },
      casts: () => waves.map((w, i) => ({ name: `wave${i + 1}`, x: w.x, a: clamp(loud.x) })),
      paint(p) {
        const d = clamp(cone.x, -26, 16), k = 0.86 + 0.14 * loud.x; p.body(); p.piece("cone", { at: move(d, 0), shadow: S }); p.piece("spring", { at: stretch([196, 256], [196 + d, 256], [126, 256]) });
        waves.forEach((w, i) => { if (loud.x > 0.01) p.piece(`wave${i + 1}`, { at: mul(move(w.x, 0), scale(c, k, k)), alpha: clamp(loud.x) }); });
      },
    };
  }),
};
