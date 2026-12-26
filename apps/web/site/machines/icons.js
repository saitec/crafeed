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
      press() { b.target = -11; c.target = 9; },
      release() { b.target = 0; b.v = 420; c.target = 0; c.v = -160; },
      paint(p) { const k = clamp(b.x, -13, 17), m = [x * k, y * k], q = clamp(c.x, -4, 11); p.piece("cap", { at: move(x * q, y * q), shadow: S }); p.body(); p.piece("spring", { at: coil(at.a, at.b, O, m) }); p.piece("mouth", { at: move(...m), shadow: HIGH }); },
    };
  }),
  // it's a click pencil: click, and the lead is out and ready
  pencil: rig(0.2, (r, at) => {
    const c = r.add(0, 800, 22), l = r.add(0, 420, 13), [x, y] = at.dir;
    return {
      press() { c.target = 15; l.target = 13; },
      release() { c.target = 0; c.v = -260; l.target = 0; l.v = 210; },
      paint(p) { const k = clamp(l.x, -9, 16), q = clamp(c.x, -4, 17), m = [x * k, y * k]; p.piece("lead", { at: move(...m), shadow: S }); p.piece("click", { at: move(x * q, y * q), shadow: S }); p.body(); p.piece("spring", { at: coil(at.a, at.b, O, m) }); p.piece("lead", { at: move(...m), shadow: S }); p.piece("cap"); },
    };
  }),
  // squeeze it shut, then the flaps fly open and the good bit jumps up
  parcel: rig(0.28, (r, at) => {
    const g = r.add(0, 300, 9), f = r.add(0, 190, 11), t = r.add(0, 260, 13);
    return {
      press() { g.target = 13; f.target = 0; t.target = 3; },
      release() { g.target = 0; g.v = -560; f.target = 0; f.v = 9.5; t.target = 0; t.v = -330; },
      paint(p) {
        const k = clamp(g.x, -34, 16), o = clamp(f.x, 0, 0.62); p.body(); at.sx.forEach((x, i) => p.piece(`s${i + 1}`, { at: coil([x, at.a], [x, at.b], down(k), O) })); p.piece("gift", { at: move(0, k), shadow: S });
        p.piece("flapL", { at: rotate(at.hl, -o), shadow: S }); p.piece("flapR", { at: rotate(at.hr, o), shadow: S }); p.piece("tape", { at: move(0, clamp(t.x, -26, 4)), shadow: HIGH });
      },
    };
  }),
  // rev it: the wheels spin up, the box hops, the headlamp comes on
  scooter: rig(0.3, (r, at) => {
    const w = r.add(0, 14, 3.2), b = r.add(0, 260, 9), h = r.add(0, 60, 12);
    return {
      press() { w.target -= 0.5; b.target = 3; },
      release() { w.target += 0.5 + TAU * 2; w.v = 16; b.target = 0; b.v = -210; h.target = 1; r.cue.after(1.1, () => { h.target = 0; }); },
      paint(p) { p.body(); p.piece("crank", { ...turned(at.crank, w.x, 1), shadow: S }); p.piece("box", { at: mul(move(0, clamp(b.x, -14, 4)), rotate(at.box, clamp(b.v, -260, 260) * 0.00022)), shadow: S, lit: h.x * 0.12 }); p.piece("wa", { ...turned(at.A, w.x, 5), shadow: S }); p.piece("wb", { ...turned(at.B, w.x, 5), shadow: S }); },
    };
  }),
  // press the seal, the flap gives, the letter pops up to be read
  envelope: rig(0.3, (r, at) => {
    const l = r.add(0, 260, 9), f = r.add(1, 210, 11);
    return {
      press() { l.target = 13; f.target = 0.97; },
      release() { l.target = 0; l.v = -520; f.target = 1; f.v = -7.5; },
      paint(p) { const k = clamp(l.x, -30, 15), s = clamp(f.x, 0.42, 1.03); p.body(); at.sx.forEach((x, i) => p.piece(`s${i + 1}`, { at: coil([x, at.a], [x, at.b], down(k), O) })); p.piece("letter", { at: move(0, k), shadow: S }); p.piece("flap", { at: scale([256, at.hinge], 1, s), shadow: { x: 5, y: 9, a: 0.24 } }); },
    };
  }),
  // the handle is on springs: picked up, put down, picked up. The tag swings
  bag: rig(0.24, (r, at) => {
    const h = r.add(0, 300, 9), t = r.add(0, 70, 3.2);
    return {
      press() { h.target = 16; t.target = 0.12; },
      release() { h.target = 0; h.v = -430; t.target = 0; t.v = -3.6; },
      paint(p) { const k = clamp(h.x, -24, 18); p.body(); at.sx.forEach((x, i) => p.piece(`s${i + 1}`, { at: coil([x, at.a], [x, at.b], down(k), O) })); p.piece("handle", { at: move(0, k), shadow: S }); p.piece("tag", { at: rotate(at.tag, clamp(t.x, -0.5, 0.5)), shadow: S }); },
    };
  }),
  // arm up, arm down, clap: and the play key jumps
  clapper: rig(0.34, (r, at) => {
    const a = r.add(0, 420, 17), k = r.add(0, 260, 7);
    return {
      press() { a.target = -0.2; },
      release() { a.target = 0.235; a.v = 5; r.cue.after(0.09, () => { k.v = -430; }); r.cue.after(0.5, () => { a.target = 0; }); },
      paint(p) { const s = clamp(k.x, -20, 22); p.body(); p.piece("spring", { at: coil(at.b, at.a, [s, 0], O) }); p.piece("play", { at: move(s, 0), shadow: S }); p.piece("stick", { at: rotate(at.hinge, clamp(a.x, -0.24, 0.24)), shadow: HIGH }); },
    };
  }),
  // pulled down on its spring, then up it goes: and they're off
  flag: rig(0.3, (r, at) => {
    const c = r.add(0, 210, 6.5), w = r.add(0, 90, 4);
    return {
      press() { c.target = 30; w.target = 0.05; },
      release() { c.target = 0; c.v = -330; w.target = 0; w.v = -1.7; },
      paint(p) { const k = clamp(c.x, -24, 34), x = at.pole; p.body(); p.piece("spring", { at: coil([x, at.a], [x, at.b], down(k), O) }); p.piece("cloth", { at: mul(move(0, k), rotate([x, at.mid[1]], clamp(w.x, -0.13, 0.13))), shadow: HIGH }); },
    };
  }),
  // in goes the coin, wag goes the tail, up comes another one
  piggy: rig(0.26, (r, at) => {
    const c = r.add(0, 240, 14), t = r.add(0, 260, 4);
    return {
      press() { c.target = -14; },
      release() { c.target = 66; c.v = 420; t.v = 9; r.cue.after(0.75, () => { c.target = 0; }); },
      paint(p) { p.piece("tail", { at: rotate(at.tail, clamp(t.x, -0.5, 0.5)), shadow: S }); p.piece("coin", { at: move(0, clamp(c.x, -18, 72)), shadow: S }); p.body(); p.piece("cap"); },
    };
  }),
  // one bar left. It gives you one more go
  battery: rig(0.3, (r, at) => {
    const c = r.add(0, 230, 6), g = r.add(0.12, 40, 9);
    return {
      press() { c.target = 15; g.target = 0; },
      release() { c.target = 0; c.v = -300; g.target = 1; r.cue.after(0.7, () => { g.target = 0.12; }); },
      paint(p) { const k = clamp(c.x, -9, 18); p.body(); p.piece("spring", { at: coil([256, at.a], [256, at.b], down(k), O) }); p.piece("cell", { at: move(0, k), shadow: S, lit: Math.max(0, g.x) * 0.7 }); },
    };
  }),
};
