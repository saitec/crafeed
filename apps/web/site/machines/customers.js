// What every customer's logo does when you press it. Four beats each time: wind up against the move, let go, overshoot, settle.
// `at` holds the places the forge wrote down (packages/forge/customers.py), so no numbers are copied by hand.
import { clamp, move, mul, rotate, scale, smooth, stretch } from "./math.js";
import { TAU, Toy, turned } from "./toys.js";

/** f gets the rig and its places, and answers with what to do: press, release, paint, and if it needs them update, casts. */
export const rig = (windup, f) => (at, sheet) => {
  const r = new Toy(), o = f(r, at, sheet), press = r.press, release = r.release;
  r.windup = windup;
  r.press = () => { press.call(r); r.zoom.target = 0.982; r.y.target = 4; o.press?.(); };
  r.release = () => { release.call(r); r.zoom.target = 1; r.zoom.v = 0.55; r.y.target = 0; r.y.v = -170; o.release?.(); };
  r.paint = o.paint;
  if (o.casts) r.casts = o.casts;
  if (o.update) r.update = o.update;
  // a few never quite stand still, unless you asked for less motion
  if (o.always || o.busy) { const rests = () => Object.getOwnPropertyDescriptor(Object.getPrototypeOf(Object.getPrototypeOf(r)), "awake").get.call(r); Object.defineProperty(r, "awake", { get: () => (o.busy?.() ?? !r.calm) || rests() }); }
  return r;
};
const S = { x: 3, y: 5, a: 0.26 }, far = { x: 6, y: 9, a: 0.24 };
const row = (r, n, k, c) => Array.from({ length: n }, () => r.add(0, k, c));

export const CUSTOMERS = {
  // three drawers fire one after another, two marbles run round
  beco: rig(0.4, (r, at) => {
    const pins = row(r, 3, 420, 14), c = r.add(0, 34, 2.6), o = r.add(0, 12, 3.4);
    return {
      press() { for (const s of pins) s.target = -26; c.target = -1.1; o.target -= 0.5; },
      release() { pins.forEach((s, i) => r.cue.after(i * 0.07, () => { s.target = 0; s.v = 520; })); c.target = 0; c.v = 9; o.target += 0.5 + TAU * 2; o.v = 15; },
      paint(p) {
        p.body();
        pins.forEach((s, i) => { const d = clamp(s.x, -34, 13), y = at.y[i]; p.piece(`spring${i + 1}`, { at: stretch([at.x[i], y], [at.x[i] + d, y], [at.x0, y]) }); p.piece(`pin${i + 1}`, { at: move(d, 0), shadow: S, lit: clamp(s.x / 40, 0, 0.4) }); });
        p.piece("cap");
        // the C is open: its marble rocks between the two ends
        const a = clamp(c.x, -2.35, 2.35); if (a !== c.x) { c.x = a; c.v *= -0.5; }
        const put = (C, R, t) => move(C[0] - R * Math.cos(t) - (C[0] - R), C[1] - R * Math.sin(t) - C[1]);
        p.piece("ball1", { at: put(at.C, at.rc, a), shadow: { x: 3, y: 5, a: 0.4 } }); p.piece("ball2", { at: put(at.O, at.ro, o.x), shadow: { x: 3, y: 5, a: 0.4 } });
      },
    };
  }),
  // the tail winds up and wags, the plunger in the t hops
  petsy: rig(0.34, (r, at) => {
    const tail = r.add(0, 130, 3.4), hop = r.add(0, 420, 11);
    return {
      press() { tail.target = -0.13; hop.target = 24; },
      release() { tail.target = 0; tail.v = 5.2; hop.target = 0; hop.v = -560; },
      casts: () => [{ name: "tail", turn: tail.x, c: at.hinge }],
      paint(p) { const y = clamp(hop.x, -22, 28); p.body(); p.piece("spring", { at: stretch([at.cx, at.y0], [at.cx, at.y0 + y], [at.cx, at.y1]) }); p.piece("rod", { at: move(0, y), shadow: S }); p.piece("cap"); p.piece("tail", { at: rotate(at.hinge, tail.x) }); },
    };
  }),
  // two plungers, one down while the other is up
  perfora: rig(0.36, (r, at) => {
    const a = r.add(0, 380, 11), b = r.add(0, 380, 11), one = (p, n, s, [x, y0, y1]) => { const y = clamp(s.x, -26, 40); p.piece("spring" + n, { at: stretch([x, y0 - 2], [x, y0 - 2 + y], [x, y1]) }); p.piece("rod" + n, { at: move(0, y), shadow: S }); };
    return {
      press() { a.target = 34; b.target = 12; },
      release() { a.target = b.target = 0; a.v = -640; r.cue.after(0.12, () => { b.v = -620; }); },
      paint(p) { p.body(); one(p, "a", a, at.a); one(p, "b", b, at.b); p.piece("cap"); },
    };
  }),
  // the marigold closes, then opens
  phool: rig(0.42, (r, at) => {
    const open = r.add(1, 110, 8), turn = r.add(0, 26, 6);
    return {
      press() { open.target = 0.7; turn.target -= 0.7; },
      release() { open.target = 1; open.v = 4.2; turn.target += 0.7 + (TAU * 11) / 11; turn.v = 9; },
      paint(p) { const s = clamp(open.x, 0.6, 1.1); p.piece("ink"); p.body(); p.piece("big", { ...turned(at.c, turn.x, 11, s), shadow: S }); p.piece("small", { at: rotate(at.c, -turn.x * 1, 0.4 + 0.6 * s), shadow: S }); p.piece("cap"); },
    };
  }),
  // the swirl whips round like a shaker
  cosmix: rig(0.36, (r, at) => {
    const w = r.add(0, 18, 4.6), sh = r.add(0, 900, 14);
    return {
      press() { w.target -= 0.9; },
      release() { w.target += 0.9 + TAU * 2; w.v = 20; for (let i = 0; i < 6; i++) r.cue.after(i * 0.05, () => { sh.v += i % 2 ? -260 : 260; }); },
      update() { r.x.x = sh.x * 0.5; r.x.v = 0; },
      paint(p) { p.body(); p.piece("whirl", { at: rotate(at.c, w.x), shadow: S }); p.piece("cap"); },
    };
  }),
  // both necks crane up to see what is going on
  oddgiraffe: rig(0.32, (r) => {
    const neck = r.add(0, 90, 6.5), dot = r.add(0, 160, 7);
    return {
      press() { neck.target = 7; dot.target = 5; },
      release() { neck.target = -34; neck.v = -420; dot.v = -520; dot.target = 0; r.cue.after(0.75, () => { if (!r.held) neck.target = 0; }); },
      update() { if (neck.x > 8) { neck.x = 8; neck.v *= -0.3; } },
      casts: () => [{ name: "neck", y: neck.x }],
      paint(p) { p.piece("rods"); p.body(); p.piece("neck", { at: move(0, neck.x) }); p.piece("dot", { at: move(0, clamp(dot.x, -40, 8)), shadow: S }); },
    };
  }),
  // the lids drop, then it is wide awake; the eyes follow your pointer
  sleepyowl: rig(0.5, (r, at) => {
    const lid = r.add(0.42, 190, 13), ex = r.add(0, 90, 12), ey = r.add(0, 90, 12), R = at.r + 5;
    const L = (p, n, c) => { const k = clamp(lid.x, 0.02, 1); p.piece(n, { at: scale([c[0], c[1] - R], 1, k), alpha: smooth(0.03, 0.14, k) }); };
    return {
      press() { lid.target = 1; },
      release() { lid.target = 0; lid.v = -9; r.cue.after(1.5, () => { if (!r.held && !r.hover) lid.target = 0.42; }); },
      update() { const on = r.hover ? 1 : 0, dx = r.pointer[0] - 256, dy = r.pointer[1] - at.L[1], d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / 120) * 7 * on; ex.target = (dx / d) * k; ey.target = (dy / d) * k; if (!r.held && !r.cue.busy) lid.target = r.hover ? 0.12 : 0.42; },
      paint(p) { p.body(); p.piece("ink"); const m = move(ex.x, ey.x); p.piece("eyeL", { at: m }); p.piece("eyeR", { at: m }); L(p, "lidL", at.L); L(p, "lidR", at.R); },
    };
  }),
  // three drops jump
  juicychemistry: rig(0.26, (r) => {
    const d = row(r, 3, 210, 7);
    return {
      press() { for (const s of d) s.target = 9; },
      release() { d.forEach((s, i) => r.cue.after(i * 0.09, () => { s.target = 0; s.v = -620; })); },
      paint(p) { p.piece("ink"); p.body(); d.forEach((s, i) => { const y = clamp(s.x, -44, 10), k = 1 - y * 0.006; p.piece(`drop${i + 1}`, { at: move(0, y), shadow: { x: 3 - y * 0.08, y: 5 - y * 0.3, a: 0.26 }, lit: clamp(-y / 40) * 0.6 * k }); }); },
    };
  }),
  // the beans rattle
  countrybean: rig(0.34, (r, at) => {
    const n = at.bean.length, x = row(r, n, 380, 9), a = row(r, n, 90, 5);
    return {
      press() { x.forEach((s) => { s.target = 5; }); r.turnBy.target = -0.012; },
      release() { r.turnBy.target = 0; r.turnBy.v = 0.5; x.forEach((s, i) => r.cue.after(i * 0.03, () => { s.target = 0; s.v = -230 - (i % 3) * 60; a[i].v = i % 2 ? 11 : -11; })); },
      paint(p) { p.body(); at.bean.forEach((c, i) => p.piece(`bean${i + 1}`, { at: mul(move(0, clamp(x[i].x, -13, 6)), rotate(c, a[i].x)), shadow: { x: 3, y: 4, a: 0.36 } })); },
    };
  }),
  // stretchy: the two halves slide past each other and give
  necesera: rig(0.36, (r) => {
    const s = r.add(0, 170, 8), k = () => clamp(s.x, -30, 30);
    return {
      press() { s.target = 20; },
      release() { s.target = 0; s.v = -520; r.stretch.v = 0.7; },
      casts: () => [{ name: "a", y: k() }, { name: "b", y: -k() }],
      paint(p) { p.piece("ink"); p.piece("a", { at: move(0, k()) }); p.piece("b", { at: move(0, -k()) }); },
    };
  }),
  // the plant folds, then opens in the light
  myavni: rig(0.4, (r, at) => {
    const o = r.add(0, 90, 6.5), m = r.add(1, 150, 9);
    return {
      press() { o.target = 0.3; m.target = 0.88; },
      release() { o.target = 0; o.v = -4.4; m.target = 1; m.v = 2.6; },
      paint(p) { p.body(); p.piece("ink"); p.piece("left", { at: rotate(at.base, o.x), shadow: S }); p.piece("right", { at: rotate(at.base, -o.x), shadow: S }); p.piece("mid", { at: scale(at.base, 0.5 + 0.5 * m.x, m.x), shadow: S }); },
    };
  }),
  // the motif turns a quarter and the corners fly out and back
  dressfolk: rig(0.36, (r, at) => {
    const t = r.add(0, 60, 8.5), out = r.add(0, 190, 9), Q = Math.PI / 2, d = { w: [-1, 0], n: [0, -1], s: [0, 1] };
    return {
      press() { t.target -= 0.3; out.target = -9; },
      release() { t.target += 0.3 + Q * 2; t.v = 9; out.target = 0; out.v = 760; },
      casts: () => [{ name: "motif", turn: t.x - Math.round(t.x / Q) * Q, c: at.c }],
      paint(p) { p.piece("ink"); const o = clamp(out.x, -12, 44); for (const n in d) p.piece(n, { at: move(d[n][0] * o, d[n][1] * o), shadow: S }); p.piece("motif", turned(at.c, t.x, 4)); },
    };
  }),
  // two ears flap
  animall: rig(0.32, (r, at) => {
    const f = r.add(0, 170, 5.5), e = r.add(0, 260, 9);
    return {
      press() { f.target = -0.1; e.target = 6; },
      release() { f.target = 0; f.v = 5; e.target = 0; e.v = -300; },
      casts: () => [{ name: "left", turn: -f.x, c: at.L }, { name: "right", turn: f.x, c: at.R }],
      paint(p) { p.piece("ink"); p.piece("left", { at: rotate(at.L, -f.x) }); p.piece("right", { at: rotate(at.R, f.x) }); p.piece("eyes", { at: move(0, clamp(e.x, -16, 8)), shadow: S }); p.piece("nose", { at: move(0, clamp(e.x * 0.6, -10, 6)), shadow: S }); },
    };
  }),
  // a wave runs down the keyboard
  chaika: rig(0.3, (r, at, sheet) => {
    const k = row(r, 6, 700, 22), c = k.map((_, i) => { const s = sheet.sprites[`k${i + 1}`]; return [s[4] + s[2] / 2, s[5] + s[3] / 2]; });
    // under your finger, the nearest key goes down first
    return {
      press() { const x = r.hover ? r.pointer[0] : c[0][0], n = c.reduce((b, q, i) => (Math.abs(q[0] - x) < Math.abs(c[b][0] - x) ? i : b), 0); k[n].target = 1; r.first = n; },
      release() { k.forEach((s, i) => { s.target = 0; r.cue.after(0.05 + Math.abs(i - r.first) * 0.075, () => { s.target = 1; r.cue.after(0.11, () => { s.target = 0; s.v = -9; }); }); }); },
      paint(p) { p.body(); k.forEach((s, i) => { const d = clamp(s.x, -0.35, 1); p.piece(`k${i + 1}`, { at: mul(move(d * 5, d * 5), scale(c[i], 1 - d * 0.03, 1 - d * 0.03)), shadow: { x: 5 - d * 4, y: 6 - d * 5, a: 0.34 } }); }); },
    };
  }),
  // two pairs of drawers
  dekorcompany: rig(0.36, (r) => {
    const d = r.add(0, 190, 9), k = () => clamp(d.x, -9, 34);
    return {
      press() { d.target = -7; },
      release() { d.target = 20; d.v = 640; r.cue.after(0.7, () => { if (!r.held) d.target = 0; }); },
      casts: () => [{ name: "left", x: -k() }, { name: "right", x: k() }],
      paint(p) { p.piece("bars", { shadow: S }); p.piece("left", { at: move(-k(), 0) }); p.piece("right", { at: move(k(), 0) }); p.body(); p.piece("ink"); },
    };
  }),
  // the ribbon on the G waves
  gudhgrams: rig(0.32, (r, at) => {
    const w = r.add(0, 120, 4.6), t = r.add(0, 240, 9);
    return {
      press() { w.target = 0.12; t.target = 5; },
      release() { w.target = 0; w.v = -4.4; t.target = 0; t.v = -260; },
      paint(p) { p.piece("ink", { at: move(0, clamp(t.x, -16, 8)) }); p.body(); p.piece("ribbon", { at: rotate(at.root, w.x), shadow: S }); },
    };
  }),
  // it gets lighter than air
  heelium: rig(0.42, (r) => {
    const u = r.add(0, 46, 5), w = r.add(0, 120, 6);
    return {
      press() { u.target = 9; },
      release() { u.target = 0; u.v = -300; w.v = 1.1; },
      casts: () => { const y = Math.min(12, u.x), a = 1 - 0.55 * smooth(0, 50, -y); return [{ name: "left", x: -y * 0.3, y: y - y * 0.5, a }, { name: "right", x: -y * 0.3, y: y - y * 0.5, a }]; },
      paint(p) { p.piece("ink"); const y = Math.min(12, u.x), t = w.x * 0.05; p.piece("pole", { shadow: S }); p.piece("left", { at: mul(move(0, y), rotate([256, 190], t)) }); p.piece("right", { at: mul(move(0, y), rotate([256, 190], -t)) }); },
    };
  }),
  // one big key
  ketofy: rig(0.24, (r, at) => {
    const k = r.add(1, 520, 15);
    return {
      press() { k.target = 0.9; },
      release() { k.target = 1; k.v = 4.6; },
      paint(p) { p.body(); p.piece("ink"); const s = k.x; p.piece("key", { at: scale(at.c, s, s), shadow: { x: 9 * s - 4, y: 12 * s - 6, a: 0.36 } }); },
    };
  }),
  // a balance that finds its level again
  wellversed: rig(0.34, (r, at) => {
    const t = r.add(0, 150, 4.6), legs = at.legs;
    return {
      press() { const left = r.hover && r.pointer[0] < 256; t.target = left ? -0.16 : 0.16; },
      release() { const a = Math.sign(t.target) || 1; t.target = 0; t.v = -3.6 * a; },
      paint(p) { p.body(); p.piece("ink"); const a = clamp(t.x, -0.3, 0.3); legs.forEach(([x, y0, y1], i) => p.piece(i ? "sb" : "sa", { at: stretch([x, y0], [x, y0 + (x - at.c[0]) * Math.sin(a)], [x, y1]) })); p.piece("cap"); p.piece("w", { at: rotate(at.c, a), shadow: { x: 6, y: 9, a: 0.32 } }); },
    };
  }),
  // a heartbeat runs along the wire and the letters feel it
  knya: rig(0.2, (r, at, sheet) => {
    const k = row(r, 4, 260, 9), go = r.add(0, 3.6, 3.8), P = at.path, len = P.slice(1).map((q, i) => Math.hypot(q[0] - P[i][0], q[1] - P[i][1])), all = len.reduce((a, b) => a + b, 0), x = [0, 1, 2, 3].map((i) => { const s = sheet.sprites[`k${i + 1}`]; return s[4] + s[2] / 2; }); let was = 0;
    const on = (u) => { let d = clamp(u) * all, i = 0; while (i < len.length - 1 && d > len[i]) d -= len[i++]; const t = d / len[i]; return [P[i][0] + (P[i + 1][0] - P[i][0]) * t, P[i][1] + (P[i + 1][1] - P[i][1]) * t]; };
    return {
      press() { for (const s of k) s.target = 5; },
      release() { for (const s of k) s.target = 0; go.target = go.target > 0.5 ? 0 : 1; go.v = go.target ? 2.2 : -2.2; },
      update() { const q = on(go.x)[0]; x.forEach((c, i) => { if ((was - c) * (q - c) < 0) k[i].v = -330; }); was = q; },
      paint(p) { p.body(); k.forEach((s, i) => { const y = clamp(s.x, -26, 7); p.piece(`k${i + 1}`, { at: move(0, y), shadow: { x: 3 - y * 0.1, y: 5 - y * 0.4, a: 0.26 }, lit: clamp(-y / 26) * 0.7 }); }); const q = on(go.x); p.piece("pulse", { at: move(q[0] - P[0][0], q[1] - P[0][1]), shadow: S, lit: 0.5 }); },
    };
  }),
  // it paws the ground and charges
  mcleodrussel: rig(0.48, (r, at) => {
    const g = r.add(0, 260, 10), t = r.add(0, 200, 9);
    return {
      press() { g.target = 17; t.target = 0.09; for (let i = 0; i < 4; i++) r.cue.after(0.1 * i, () => { g.v += i % 2 ? 90 : -90; }); },
      release() { g.target = t.target = 0; g.v = -780; t.v = -2.4; },
      paint(p) { p.body(); p.piece("ink"); p.piece("rhino", { at: mul(move(clamp(g.x, -24, 20), 0), rotate(at.foot, -t.x)), shadow: { x: 5, y: 8, a: 0.34 } }); },
    };
  }),
  // the o falls, bounces, and is put back
  newtonschool: rig(0.3, (r, at) => {
    const y = r.add(0, 0, 0); let up = r.add(0, 120, 12), falling = false;
    return {
      press() { falling = false; up.target = -26; },
      release() { falling = true; up.target = up.x; up.v = 0; y.x = up.x; y.v = -120; r.cue.after(1.35, () => { if (r.held) return; falling = false; up.x = y.x; up.v = 0; up.target = 0; }); },
      update(h) { if (!falling) { y.x = up.x; y.v = 0; return; } y.v += 2300 * h; if (y.x > 86 && y.v > 0) { y.x = 86; y.v *= -0.58; if (Math.abs(y.v) < 40) y.v = 0; } y.target = y.x; },
      casts: () => [{ name: "apple", x: y.x * 0.02, y: y.x }],
      paint(p) { const q = clamp((y.x - 80) / 8) * clamp(Math.abs(y.v) / 500) * 0.1; p.body(); p.piece("apple", { at: mul(move(0, y.x), scale([at.c[0], at.c[1] + 40], 1 + q, 1 - q)) }); },
    };
  }),
  // the lotus closes and opens
  parvati: rig(0.44, (r, at) => {
    const o = r.add(0, 74, 6), m = r.add(1, 130, 8);
    return {
      press() { o.target = 0.34; m.target = 0.9; },
      release() { o.target = 0; o.v = -3.6; m.target = 1; m.v = 2.2; },
      casts: () => [{ name: "left", turn: o.x, c: at.base }, { name: "right", turn: -o.x, c: at.base }, { name: "mid", sx: m.x, sy: m.x, c: at.base }],
      paint(p) { p.piece("ink"); p.piece("left", { at: rotate(at.base, o.x) }); p.piece("right", { at: rotate(at.base, -o.x) }); p.piece("mid", { at: scale(at.base, m.x, m.x) }); },
    };
  }),
  // pop
  polkapop: rig(0.42, (r, at) => {
    const z = r.add(1, 210, 8), s = r.add(0, 34, 5.5), l = r.add(0, 150, 5), f = r.add(0, 60, 4.5);
    return {
      press() { z.target = 0.9; s.target -= 0.3; },
      release() { z.target = 1; z.v = 4.4; s.target += 0.3 + TAU / 6 * 2; s.v = 5; l.v = -7; f.v = -260; },
      casts: () => [{ name: "pop", sx: z.x, sy: z.x, c: at.c }],
      paint(p) { p.body(); p.piece("pop", turned(at.c, s.x, 6, z.x)); p.piece("fizz", { at: mul(move(0, clamp(f.x, -30, 8)), scale(at.c, z.x, z.x)), shadow: S }); p.piece("leaf", { at: rotate(at.stem, l.x * 0.5), shadow: S }); },
    };
  }),
  // autumn: the leaf comes loose, turns and lands
  raisinglobal: rig(0.36, (r, at) => {
    const t = r.add(0, 30, 4), z = r.add(1, 120, 9);
    return {
      press() { t.target -= 0.4; z.target = 0.93; },
      release() { t.target += 0.4 + TAU; t.v = 6; z.target = 1; z.v = 1.8; },
      paint(p) { p.body(); p.piece("ink"); const k = clamp(z.x, 0.88, 1.09); p.piece("leaf", { at: rotate(at.c, t.x, k), shadow: { x: 8 * k - 2, y: 12 * k - 4, a: 0.34 } }); },
    };
  }),
  // pull it apart and it snaps back
  sfhealth: rig(0.46, (r, at) => {
    const d = r.add(0, 240, 9), k = () => clamp(d.x, -7, 34);
    return {
      press() { d.target = 27; },
      release() { d.target = 0; d.v = -620; },
      update() { if (d.x < -7) { d.x = -7; d.v *= -0.45; r.x.v = 60; } },
      casts: () => [{ name: "top", x: -k() * 0.35, y: -k() }, { name: "bot", x: k() * 0.35, y: k() }],
      paint(p) { p.piece("ink"); p.piece("coils", { at: scale(at.m, 1, 1 + k() / 60) }); p.piece("bot", { at: move(k() * 0.35, k()) }); p.piece("top", { at: move(-k() * 0.35, -k()) }); },
    };
  }),
  // a star is born
  starstuck: rig(0.4, (r, at) => {
    const t = r.add(0, 40, 5.6), z = r.add(1, 190, 8), o = r.add(0, 230, 9), d = { a: [-1, -1], b: [1, -1], c: [-1, 1], d: [1, 1] }, k = () => clamp(o.x, -5, 30);
    return {
      press() { t.target -= 0.4; z.target = 0.84; o.target = -4; },
      release() { t.target += 0.4 + (TAU / 5) * 5; t.v = 12; z.target = 1; z.v = 6; o.target = 0; o.v = 460; },
      casts: () => Object.entries(d).map(([name, [x, y]]) => ({ name, x: x * k(), y: y * k() })),
      paint(p) { p.piece("ink"); for (const n in d) p.piece(n, { at: move(d[n][0] * k(), d[n][1] * k()) }); p.piece("star", { ...turned(at.c, t.x, 5, z.x), shadow: { x: 5, y: 7, a: 0.34 } }); },
    };
  }),
  // up, up
  tuna: rig(0.34, (r) => {
    const a = r.add(0, 210, 8.5), b = r.add(0, 210, 8.5), A = () => clamp(a.x, -46, 12), B = () => clamp(b.x, -34, 9);
    return {
      press() { a.target = 10; b.target = 6; },
      release() { a.target = b.target = 0; a.v = -780; r.cue.after(0.09, () => { b.v = -520; }); },
      casts: () => [{ name: "low", y: B() }, { name: "up", y: A() }],
      paint(p) { p.piece("ink"); p.piece("low", { at: move(0, B()) }); p.piece("up", { at: move(0, A()) }); },
    };
  }),
  // steam: the S sways, the V nods
  vsmani: rig(0.36, (r, at) => {
    const s = r.add(1, 150, 6), t = r.add(0, 80, 3.6), v = r.add(0, 170, 7);
    return {
      press() { s.target = 0.93; v.target = 5; },
      release() { s.target = 1; s.v = 1.9; t.v = 0.9; v.target = 0; v.v = -230; },
      casts: () => [{ name: "s", turn: t.x, sy: s.x, c: at.foot }, { name: "v", y: clamp(v.x, -18, 7) }],
      paint(p) { p.piece("ink"); p.body(); p.piece("v", { at: move(0, clamp(v.x, -18, 7)) }); p.piece("s", { at: mul(rotate(at.foot, t.x), scale(at.foot, 1, s.x)) }); },
    };
  }),
};
