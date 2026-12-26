// From saitec/merins-corner, written there in TypeScript. The six cursors and what every machine can do.
import { Spring, apply, clamp, move, mul, rotate, scale, smooth, stretch } from "./math.js";
import { Bulb, CONE, NECK, halfWidth } from "./sand.js";
export class Cue {
  list = [];
  after(delay, f) {
    this.list.push([delay, f]);
  }
  get busy() {
    return this.list.length > 0;
  }
  step(h) {
    if (!this.list.length) return;
    for (const e of this.list) e[0] -= h;
    const due = this.list.filter((e) => e[0] <= 0);
    this.list = this.list.filter((e) => e[0] > 0);
    for (const e of due) e[1]();
  }
}
export const LOOP = 8;
const TURN = { arrow: 0.2, hand: 1.1, caret: 2.3, lens: 3.3, move: 4.3, hourglass: 6.3 };
export class Rig {
  /** which sheet its pictures live on; the six originals share the photo */
  sheet = "";
  /** pieces that throw a shadow of their own */
  casts() {
    return [];
  }
  /** rotation of the whole toy, used for its live shadow */
  spin = 0;
  hover = false;
  held = false;
  pointer = [0, 0];
  lift = new Spring(0, 220, 22);
  tiltX = new Spring(0, 160, 18);
  tiltY = new Spring(0, 160, 18);
  /** The body itself: it winds up, lunges and recoils with its mechanism. */
  x = new Spring(0, 260, 22);
  y = new Spring(0, 260, 22);
  turnBy = new Spring(0, 220, 20);
  zoom = new Spring(1, 280, 24);
  stretch = new Spring(0, 320, 22);
  /** the lamp under the plastic: 0 resting, 1 pressed */
  lamp = new Spring(0, 90, 15);
  /** stays lit, for a choice that is on */
  on = false;
  next = -1;
  cue = new Cue();
  springs = [];
  /** anything still moving? a toy at rest costs nothing */
  get awake() {
    if (this.cue.busy || this.hover || this.held) return true;
    for (const s of [this.lift, this.tiltX, this.tiltY, this.x, this.y, this.turnBy, this.zoom, this.stretch, this.lamp, ...this.springs])
      if (Math.abs(s.v) > 4e-3 || Math.abs(s.x - s.target) > 15e-4) return true;
    return false;
  }
  add(x, k, c) {
    const s = new Spring(x, k, c);
    this.springs.push(s);
    return s;
  }
  /** true at the one moment per loop when nothing on this toy is moving */
  get resting() {
    return true;
  }
  play() {
  }
  press() {
    this.held = true;
  }
  release() {
    this.held = false;
    this.lamp.v = 9;
  }
  idle(t) {
    if (this.next < 0) this.next = this.beat[1];
    if (t < this.next - 1e-4) return;
    this.next += this.beat[0];
    if (!this.held) this.play();
  }
  step(h, t, calm) {
    const on = this.hover ? 1 : 0;
    this.calm = calm;
    this.lift.target = on * (this.held ? 0.35 : 1);
    this.tiltY.target = calm ? 0 : on * clamp((this.pointer[0] - this.centre[0]) / (this.half ?? 200), -1, 1) * -34 / (this.half ?? 200);
    this.tiltX.target = calm ? 0 : on * clamp((this.pointer[1] - this.centre[1]) / 200, -1, 1) * -0.17;
    this.lamp.target = this.held ? 1 : this.hover ? 0.5 : this.on ? 0.55 : 0;
    this.lamp.step(h);
    this.cue.step(h);
    for (const b of [this.x, this.y, this.turnBy, this.zoom, this.stretch]) b.step(h);
    this.lift.step(h);
    this.tiltX.step(h);
    this.tiltY.step(h);
    this.update?.(h);
    for (const s of this.springs) s.step(h);
  }
}
class Arrow extends Rig {
  cell = [0, 0, 512, 512];
  centre = [280, 250];
  beat = [LOOP, TURN.arrow];
  lever = this.add(0, 260, 8.5);
  /** Winds up away from the tip, then jabs at it. */
  play() {
    this.lever.target = -0.56;
    this.x.target = 8;
    this.y.target = 11;
    this.cue.after(0.32, () => this.release());
  }
  press() {
    super.press();
    this.lever.target = -0.56;
    this.x.target = 8;
    this.y.target = 11;
  }
  release() {
    super.release();
    this.lever.target = this.x.target = this.y.target = 0;
    this.lever.v = 10;
    this.x.v = -240;
    this.y.v = -350;
    this.zoom.v = 0.5;
  }
  update() {
    const l = this.lever;
    if (l.x > 0.3) {
      l.x = 0.3;
      l.v *= -0.6;
    }
    if (l.x < -0.64) {
      l.x = -0.64;
      l.v *= -0.4;
    }
  }
  paint(p) {
    const pivot = [244.5, 245];
    const turn = rotate(pivot, this.lever.x);
    const tip = [271.5, 290];
    p.body();
    p.part({ src: [245, 285, 345, 408], mask: "b", at: stretch(tip, apply(turn, tip), [324.2, 399.5]) });
    p.part({ src: [215, 218, 296, 308], mask: "g", at: turn, shadow: { x: 3, y: 4, a: 0.3 } });
    p.part({ src: [220, 220, 270, 270], mask: "c" });
    p.part({ src: [305, 380, 344, 420], mask: "c" });
  }
}
class Hand extends Rig {
  cell = [512, 0, 1024, 512];
  centre = [746, 245];
  beat = [LOOP, TURN.hand];
  button = this.add(0, 1100, 38);
  cam = this.add(0, 380, 17);
  /** Rears up, then double-taps. */
  play() {
    this.zoom.target = 1.03;
    this.y.target = -5;
    this.cue.after(0.22, () => this.press());
    this.cue.after(0.42, () => this.release());
    this.cue.after(0.7, () => this.press());
    this.cue.after(0.94, () => this.release());
  }
  press() {
    super.press();
    this.button.target = 1;
    this.zoom.target = 0.97;
    this.y.target = 5;
    this.turnBy.target = -0.02;
  }
  release() {
    super.release();
    this.button.target = this.y.target = this.turnBy.target = 0;
    this.zoom.target = 1;
  }
  update() {
    this.cam.target = this.button.x;
  }
  paint(p) {
    const axle = [782.3, 321.7];
    const turn = rotate(axle, -0.25 * this.cam.x);
    const drop = 13.5 * this.cam.x;
    p.body();
    p.part({ src: [698, 56, 741, 97], mask: "g", at: move(0, 15 * this.button.x), clip: [690, 40, 750, 92.8] });
    p.part({ src: [698, 117, 740, 203], mask: "b", at: stretch([719, 199], [719, 199 + drop], [719, 117]) });
    p.part({ src: [705, 206, 785, 292], mask: "b", at: move(0, drop), to: { at: turn, y: [222, 268] } });
    p.part({ src: [699, 192, 738, 222], mask: "g", at: move(0, drop) });
    p.part({ src: [690, 246, 840, 378], mask: "g", at: turn });
    p.part({ src: [762, 301, 803, 342], mask: "c" });
  }
}
class Caret extends Rig {
  cell = [1024, 0, 1536, 512];
  centre = [1256.5, 248];
  beat = [LOOP, TURN.caret];
  slide = this.add(0, 260, 9.5);
  /** Coils up, squashes flat, then springs off the wall. */
  play() {
    this.slide.target = -24;
    this.stretch.target = 0.02;
    this.cue.after(0.26, () => this.press());
    this.cue.after(0.66, () => this.release());
  }
  press() {
    super.press();
    this.slide.target = 40;
    this.stretch.target = -0.04;
    this.y.target = 6;
  }
  release() {
    super.release();
    this.slide.target = this.stretch.target = this.y.target = 0;
    this.slide.v = -620;
    this.stretch.v = 0.9;
    this.y.v = -300;
  }
  paint(p) {
    const y = clamp(this.slide.x, -58, 45);
    p.body();
    p.part({ src: [1244, 120, 1270, 270], mask: "b", at: stretch([1257, 266], [1257, 266 + y], [1257, 124]) });
    p.part({ src: [1232, 286, 1282, 378], mask: "b", at: stretch([1257, 289], [1257, 289 + y], [1257, 373]) });
    p.part({ src: [1230, 258, 1284, 296], mask: "g", at: move(0, y), shadow: { x: 2, y: 5, a: 0.24 } });
    p.part({ src: [1230, 92, 1284, 132], mask: "c" });
    p.part({ src: [1230, 366, 1284, 403], mask: "c" });
  }
}
const QUARTER = Math.PI / 2;
const relight = (angle) => {
  const turns = Math.round(angle / QUARTER - 0.5);
  const a = angle - turns * QUARTER;
  return { a, w: smooth(0.12, 0.88, a / QUARTER) };
};
class Lens extends Rig {
  cell = [0, 512, 512, 1024];
  centre = [264, 746];
  beat = [LOOP, TURN.lens];
  turn = this.add(0, 110, 14.5);
  size = this.add(1, 260, 17);
  slug = this.add(0, 340, 13);
  /** Pulls the plus in, then whips it half a turn while the handle swings. */
  play() {
    this.press();
    this.cue.after(0.34, () => this.release());
  }
  press() {
    super.press();
    this.size.target = 0.76;
    this.slug.target = -7;
    this.turnBy.target = 0.05;
    this.zoom.target = 0.98;
  }
  release() {
    super.release();
    this.size.target = this.zoom.target = 1;
    this.slug.target = this.turnBy.target = 0;
    this.slug.v = 190;
    this.turnBy.v = -1.1;
    this.zoom.v = 0.8;
    this.turn.target += 2 * QUARTER;
  }
  paint(p) {
    p.body();
    const c = [227.3, 694.95];
    const src = [140, 603, 315, 787];
    const { a, w } = relight(this.turn.x);
    const s = Math.min(1.11, this.size.x);
    const across = 82.1 + 4.25 * w, down = 86.35 - 4.25 * w;
    p.part({
      src,
      mask: "g",
      shadow: { x: 5, y: 7, a: 0.27 },
      at: mul(rotate(c, a, s), scale(c, across / 82.1, down / 86.35)),
      fade: { at: mul(rotate(c, a - QUARTER, s), scale(c, down / 82.1, across / 86.35)), w }
    });
    const d = clamp(this.slug.x, -9, 7);
    p.part({ src: [325, 808, 420, 912], mask: "b", at: move(d * 0.68, d * 0.73), shadow: { x: -2, y: 3, a: 0.3 } });
    p.part({ src: [396, 890, 430, 926], mask: "c" });
  }
}
class Move extends Rig {
  cell = [512, 512, 1024, 1024];
  centre = [758, 735];
  beat = [LOOP, TURN.move];
  hub = this.add(0, 100, 15);
  arms = [0, 1, 2, 3].map(() => this.add(0, 340, 21));
  reach = [0, 0, 0, 0];
  static DIR = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  lunge(i) {
    this.reach = [0, 0, 0, 0].map((_, j) => j === i ? 22 : -5);
    this.x.target = Move.DIR[i][0] * 10;
    this.y.target = Move.DIR[i][1] * 10;
    this.hub.target += QUARTER;
  }
  /** Points up, right, down, left, then pulls everything in and bursts once. */
  play() {
    for (let i = 0; i < 4; i++) this.cue.after(i * 0.32, () => this.lunge(i));
    this.cue.after(1.3, () => this.gather());
    this.cue.after(1.62, () => this.burst());
  }
  gather() {
    this.reach = [-28, -28, -28, -28];
    this.x.target = this.y.target = 0;
    this.zoom.target = 0.96;
    this.turnBy.target = -0.05;
  }
  burst() {
    this.reach = [23, 23, 23, 23];
    this.zoom.target = 1;
    this.zoom.v = 1.1;
    this.turnBy.target = 0;
    this.turnBy.v = 0.8;
    this.hub.target += 2 * QUARTER;
    this.cue.after(0.42, () => {
      if (!this.held) this.reach = [0, 0, 0, 0];
    });
  }
  press() {
    super.press();
    this.gather();
  }
  release() {
    super.release();
    this.burst();
  }
  update() {
    const dx = this.pointer[0] - 758, dy = this.pointer[1] - 729;
    const l = Math.max(60, Math.hypot(dx, dy));
    this.arms.forEach((s, i) => {
      const [x, y] = Move.DIR[i];
      const aim = this.hover ? Math.max(0, (x * dx + y * dy) / l) * 18 : 0;
      s.target = this.reach[i] || aim;
    });
  }
  paint(p) {
    p.body();
    const [n, e, s, w] = this.arms.map((a2) => clamp(a2.x, -40, 27));
    const X = 758, Y = 729;
    p.part({ src: [744, 638, 772, 702], mask: "b", at: stretch([X, 645], [X, 645 - n], [X, 700]) });
    p.part({ src: [744, 758, 772, 825], mask: "b", at: stretch([X, 818], [X, 818 + s], [X, 760]) });
    p.part({ src: [662, 718, 730, 746], mask: "b", at: stretch([670, Y], [670 - w, Y], [728, Y]) });
    p.part({ src: [786, 718, 851, 746], mask: "b", at: stretch([844, Y], [844 + e, Y], [788, Y]) });
    const shadow = { x: 3, y: 4, a: 0.2 };
    p.part({ src: [733, 610, 783, 651], mask: "g", at: move(0, -n), shadow });
    p.part({ src: [733, 812, 783, 852], mask: "g", at: move(0, s), shadow });
    p.part({ src: [636, 704, 676, 758], mask: "g", at: move(-w, 0), shadow });
    p.part({ src: [838, 704, 878, 758], mask: "g", at: move(e, 0), shadow });
    const { a, w: k } = relight(this.hub.x);
    const src = [718, 688, 799, 769];
    const c = [758.2, 728.7];
    p.part({ src, mask: "c", at: rotate(c, a), fade: { at: rotate(c, a - QUARTER), w: k }, shadow: { x: 3, y: 4, a: 0.35 } });
  }
}
const DRAIN = 6;
const FALL = (t) => 42 * t + 260 * t * t;
class Hourglass extends Rig {
  cell = [1024, 512, 1536, 1024];
  centre = NECK;
  bulbs = [new Bulb(true), new Bulb(false)];
  /** sand in the bulb currently above / below */
  vol = [this.bulbs[0].area(-77, 0), this.bulbs[1].area(69, CONE)];
  flow = (this.vol[0] + this.vol[1]) / DRAIN;
  /** flips on its turn, just after the last grain lands */
  beat = [LOOP, TURN.hourglass];
  slope = [0, CONE];
  angle = this.add(0, 80, 14.5);
  /** sand lags behind the glass */
  slosh = this.add(0, 62, 11.5);
  scroll = [0, 0];
  stream = [9, -1];
  // age of its head, age of its tail
  clock = 0;
  play() {
    if (this.angle.target || this.winding) return;
    this.winding = true;
    this.turnBy.target = -0.1;
    this.zoom.target = 0.97;
    this.cue.after(0.28, () => this.tumble());
  }
  winding = false;
  get awake() {
    return true;
  }
  /** seconds since the sand last started to run, 0..1 over the drain; -1 while it tumbles */
  get run() {
    return this.angle.target ? -1 : Math.min(1, Math.max(0, this.stream[0]) / DRAIN);
  }
  /** just landed, sand not yet falling */
  get resting() {
    return !this.angle.target && this.stream[0] === 0;
  }
  tumble() {
    this.winding = false;
    this.turnBy.target = 0;
    this.zoom.target = 1;
    this.zoom.v = 1;
    this.angle.target = Math.PI;
    this.slosh.target = Math.PI;
    if (this.stream[0] >= 0 && this.stream[1] < 0) this.stream[1] = 0;
  }
  press() {
    super.press();
    this.play();
  }
  step(h, t, calm) {
    super.step(h, t, calm);
    this.spin = this.angle.x;
    this.clock += h;
    const turning = this.angle.target !== 0;
    if (turning && Math.PI - this.angle.x < 2e-3 && Math.abs(this.angle.v) < 0.02 && Math.abs(this.slosh.x - Math.PI) < 0.01) {
      this.angle.x = this.angle.target = this.angle.v = 0;
      this.slosh.x = this.slosh.target = this.slosh.v = 0;
      this.vol.reverse();
      this.slope.reverse();
      this.spin = 0;
      this.stream = [0, -1];
      this.clock = 0;
      this.scroll = [0, 0];
    }
    const goal = turning ? [0, 0] : [0, CONE];
    const rate = turning ? 5 : 1.6;
    if (turning || this.stream[0] > 0.4) this.slope = this.slope.map((s, i) => s + (goal[i] - s) * Math.min(1, h * rate));
    if (calm && !turning) return;
    if (!turning && this.vol[0] > 0) {
      this.stream[0] += h;
      const d = Math.min(this.vol[0], this.flow * h);
      this.vol[0] -= d;
      if (this.stream[0] > 0.3) this.vol[1] += d;
      else this.late += d;
      this.scroll[0] += h * 22;
      this.scroll[1] += h * 30;
      if (this.late > 0 && this.stream[0] > 0.3) {
        const k = Math.min(this.late, d);
        this.late -= k;
        this.vol[1] += k;
      }
      if (this.vol[0] <= 0) this.stream[1] = 0;
    } else if (this.stream[1] >= 0) {
      this.stream[1] += h;
      this.vol[1] += this.late;
      this.late = 0;
    }
  }
  late = 0;
  /** The toy looks the same upside down, so near the end the upright photo fades in. */
  paint(p) {
    const a = this.angle.x;
    const w = smooth(0.4, 0.62, a / Math.PI);
    const old = 1 - smooth(0.6, 0.78, a / Math.PI);
    if (old > 0) this.glass(p, a, false, old);
    if (w > 0) this.glass(p, a - Math.PI, true, w);
  }
  glass(p, spin, swapped, alpha) {
    p.body(spin, alpha);
    const lean = swapped ? this.slosh.x - Math.PI : this.slosh.x;
    const g = [Math.sin(lean), Math.cos(lean)];
    const i = swapped ? 1 : 0;
    const still = 1 - smooth(0, 0.5, Math.min(Math.abs(lean), Math.PI - Math.abs(lean)));
    const vh = this.vol[i], vl = this.vol[1 - i], sh = this.slope[i], sl = this.slope[1 - i];
    const H = vh > 1 ? this.bulbs[0].level(vh, g[0], g[1], sh) : 1e4;
    const L = vl > 1 ? this.bulbs[1].level(vl, g[0], g[1], sl) : 1e4;
    const hw = vh > 1 ? halfWidth(NECK[1] + clamp(H, -134, 0)) : 1;
    const flat = 1 - clamp(sh / CONE);
    const rim = Math.min(8, hw * 0.12) * still * flat;
    const [head, tail] = this.stream;
    p.sand({
      gravity: g,
      hi: [H, sh, rim, hw],
      lo: [L, sl, 0, 100],
      scroll: swapped ? [0, 0] : this.scroll,
      stream: swapped ? [0, -1, 0] : [tail < 0 ? -14 : FALL(tail), head < 0 ? -1 : Math.min(FALL(head), L < 1e3 ? L + 4 : 137), this.clock],
      alpha
    }, spin);
  }
}
export const CURSORS = {
  arrow: () => new Arrow(),
  hand: () => new Hand(),
  caret: () => new Caret(),
  lens: () => new Lens(),
  move: () => new Move(),
  hourglass: () => new Hourglass()
};
