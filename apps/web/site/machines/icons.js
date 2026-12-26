// The small machines (packages/forge/icons.py). One spring, one job each: every move is what the service does.
import { clamp, move, mul, rotate, scale, stretch } from "./math.js";
import { TAU, turned } from "./toys.js";
import { rig } from "./customers.js";
const S = { x: 3, y: 5, a: 0.28 }, HIGH = { x: 6, y: 9, a: 0.32 };
/** a spring between two ends that have moved: a by p, b by q */
const coil = (a, b, p, q) => mul(move(q[0], q[1]), stretch(a, [a[0] + p[0] - q[0], a[1] + p[1] - q[1]], b));
const O = [0, 0], down = (k) => [0, k];

export const ICONS = {
  // press the back, the bell pulls in; let go and it shouts, three times, quieter each time
  megaphone: rig(0.24, (r, at) => {
    const b = r.add(0, 420, 7), c = r.add(0, 700, 24), [x, y] = at.dir;
    return {
      press() { b.target = -17; c.target = 13; },
      release() { b.target = 0; b.v = 480; c.target = 0; c.v = -160; },
      paint(p) { const k = clamp(b.x, -20, 20), m = [x * k, y * k], q = clamp(c.x, -4, 14); p.piece("push", { at: move(x * q, y * q), shadow: S }); p.body(); p.piece("spring", { at: coil(at.a, at.b, O, m) }); p.piece("mouth", { at: move(...m), shadow: HIGH }); },
    };
  }),
  // it's a click pencil: click, and the lead is out and ready
  pencil: rig(0.2, (r, at) => {
    const c = r.add(0, 800, 22), l = r.add(0, 420, 13), [x, y] = at.dir;
    return {
      press() { c.target = 15; l.target = 18; },
      release() { c.target = 0; c.v = -260; l.target = 0; l.v = 210; },
      paint(p) { const k = clamp(l.x, -9, 21), q = clamp(c.x, -4, 21), m = [x * k, y * k]; p.piece("lead", { at: move(...m), shadow: S }); p.piece("click", { at: move(x * q, y * q), shadow: S }); p.body(); p.piece("spring", { at: coil(at.a, at.b, O, m) }); p.piece("lead", { at: move(...m), shadow: S }); p.piece("cap"); },
    };
  }),
  // the belt starts, the box rolls along a bit, hops, and comes back for the next one
  parcel: rig(0.28, (r, at) => {
    const w = r.add(0, 26, 6), x = r.add(0, 90, 9), y = r.add(0, 260, 8);
    return {
      casts: () => [{ name: "box", x: clamp(x.x, -14, 34), y: clamp(y.x, -14, 3) }],
      press() { w.target -= 0.4; x.target = -9; y.target = 3; },
      release() { w.target += 0.4 + TAU; w.v = 13; x.target = 0; x.v = 330; y.target = 0; y.v = -210; },
      paint(p) { p.body(); at.r.forEach((c, i) => p.piece(`r${i + 1}`, { ...turned(c, w.x, 3), shadow: S })); const k = clamp(x.x, -14, 34); p.piece("box", { at: mul(move(k, clamp(y.x, -14, 3)), rotate([256, at.floor], clamp(x.v, -300, 300) * 0.00012)), shadow: S }); },
    };
  }),
  // rev it: the wheels spin up, the box hops, and off it goes
  scooter: rig(0.3, (r, at) => {
    const w = r.add(0, 14, 3.2), b = r.add(0, 260, 9);
    return {
      press() { w.target -= 0.5; b.target = 3; },
      release() { w.target += 0.5 + TAU * 2; w.v = 16; b.target = 0; b.v = -230; },
      paint(p) { p.body(); p.piece("box", { at: mul(move(0, clamp(b.x, -14, 4)), rotate(at.box, clamp(b.v, -260, 260) * 0.00022)), shadow: S }); p.piece("wa", { ...turned(at.A, w.x, 5), shadow: S }); p.piece("wb", { ...turned(at.B, w.x, 5), shadow: S }); p.piece("cap"); },
    };
  }),
  // press the seal, the flap gives, the letter pops up to be read
  envelope: rig(0.3, (r, at) => {
    const l = r.add(0, 260, 9), f = r.add(1, 210, 11);
    return {
      press() { l.target = 13; f.target = 0.97; },
      release() { l.target = 0; l.v = -520; f.target = 1; f.v = -7.5; },
      paint(p) { const k = clamp(l.x, -30, 15), s = clamp(f.x, 0.42, 1.03); p.body(); p.piece("spring", { at: coil([at.cx, at.a], [at.cx, at.b], down(k), O) }); p.piece("letter", { at: move(0, k), shadow: S }); p.piece("flap", { at: scale([256, at.hinge], 1, s), shadow: { x: 5, y: 9, a: 0.24 } }); },
    };
  }),
  // pull the awning, it rolls back out; the door opens and a bag pops up in the window. Come in
  shop: rig(0.28, (r, at) => {
    const a = r.add(1, 170, 9), d = r.add(1, 60, 8), y = r.add(0, 240, 7);
    return {
      press() { a.target = 0.88; y.target = 7; },
      release() { a.target = 1; a.v = 4.4; d.target = 0.62; r.cue.after(0.75, () => { d.target = 1; }); y.target = 0; y.v = -330; },
      paint(p) {
        const k = clamp(y.x, -30, 9); p.body(); p.piece("spring", { at: coil([at.cx, at.a], [at.cx, at.b], down(k), O) }); p.piece("pop", { at: move(0, k), shadow: S });
        p.piece("door", { at: scale([at.hinge, 350], clamp(d.x, 0.55, 1.02), 1), shadow: S }); p.piece("awn", { at: scale([256, at.top], 1, clamp(a.x, 0.6, 1.12)), shadow: HIGH }); p.piece("cap");
      },
    };
  }),
  // arm up, arm down, clap: and the play key jumps
  clapper: rig(0.34, (r, at) => {
    const a = r.add(0, 420, 17), k = r.add(0, 260, 7);
    return {
      casts: () => [{ name: "stick", turn: clamp(a.x, -0.24, 0.24), c: at.hinge }],
      press() { a.target = -0.2; },
      release() { a.target = 0.235; a.v = 5; r.cue.after(0.09, () => { k.v = -430; }); r.cue.after(0.5, () => { a.target = 0; }); },
      paint(p) { const s = clamp(k.x, -20, 22); p.body(); p.piece("spring", { at: coil(at.b, at.a, [s, 0], O) }); p.piece("play", { at: move(s, 0), shadow: S }); p.piece("stick", { at: rotate(at.hinge, clamp(a.x, -0.24, 0.24)), shadow: HIGH }); p.piece("cap"); },
    };
  }),
  // pulled down on its spring, then up it goes: and they're off
  flag: rig(0.3, (r, at) => {
    const c = r.add(0, 210, 6.5), w = r.add(0, 90, 4);
    return {
      casts: () => [{ name: "cloth", y: clamp(c.x, -24, 34) }],
      press() { c.target = 30; w.target = 0.05; },
      release() { c.target = 0; c.v = -330; w.target = 0; w.v = -1.7; },
      paint(p) { const k = clamp(c.x, -24, 34), x = at.pole; p.body(); p.piece("spring", { at: coil([x, at.a], [x, at.b], down(k), O) }); p.piece("cloth", { at: mul(move(0, k), rotate([x, at.mid[1]], clamp(w.x, -0.13, 0.13))), shadow: HIGH }); },
    };
  }),
  // in goes the coin, wag goes the tail, up comes another one
  piggy: rig(0.26, (r, at) => {
    const c = r.add(0, 90, 11), t = r.add(0, 260, 4), seen = (y) => (y < 0 ? clamp(1 + (y + 16) / 40) : clamp((192 - y) / 26));
    return {
      casts: () => [{ name: "coin", y: clamp(c.x, -60, 194), a: clamp(1 - c.x / 40) * seen(c.x) }],
      press() { c.target = -14; },
      // in it goes, down onto the pile, and the next one comes in from above
      release() { c.target = 200; c.v = 520; t.v = 9; r.cue.after(0.8, () => { c.x = -58; c.v = 0; c.target = 0; }); },
      paint(p) { p.piece("tail", { at: rotate(at.tail, clamp(t.x, -0.5, 0.5)), shadow: S }); p.body(); p.piece("coin", { at: move(0, clamp(c.x, -60, 194)), alpha: seen(c.x), shadow: { ...S, a: S.a * seen(c.x) } }); p.piece("cap"); },
    };
  }),
  // press and the parasol dips. Let go: it pops up, and the old ad rocks back in its chair, in no hurry at all
  lounger: rig(0.28, (r, at) => {
    const d = r.add(0, 210, 7), a = r.add(0, 60, 2.6), [ux, uy] = [at.pole[0] - at.top[0], at.pole[1] - at.top[1]].map((v, _, q) => v / Math.hypot(...q));
    return {
      casts: () => { const k = clamp(d.x, -14, 26); return [{ name: "shade", x: ux * k, y: uy * k }]; },
      press() { d.target = 22; a.target = 0.05; },
      release() { d.target = 0; d.v = -320; a.target = 0; a.v = -3.4; },
      paint(p) { const k = clamp(d.x, -14, 26); p.body(); p.piece("spring", { at: coil(at.a, at.b, [ux * k, uy * k], O) }); p.piece("ad", { at: rotate(at.foot, clamp(a.x, -0.17, 0.2)), shadow: S }); p.piece("shade", { at: move(ux * k, uy * k), shadow: HIGH }); },
    };
  }),
  // the glass leans in, and there it is: the review everyone skipped, turning to face you
  review: rig(0.24, (r, at) => {
    const g = r.add(0, 420, 8), s = r.add(0, 34, 5), [x, y] = at.dir;
    return {
      press() { g.target = -13; s.target = -0.5; },
      release() { g.target = 0; g.v = 460; s.target = 0; s.v = 8; },
      paint(p) { const k = clamp(g.x, -15, 18); p.body(); p.piece("spring", { at: coil(at.b, at.a, O, [x * k, y * k]) }); p.piece("slug", { at: move(x * k, y * k), shadow: S }); p.piece("star", { at: mul(rotate(at.c, s.x), scale(at.c, 1 + clamp(s.v, -6, 6) * 0.012, 1 + clamp(s.v, -6, 6) * 0.012)), shadow: S }); },
    };
  }),
};
