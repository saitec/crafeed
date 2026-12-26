// From saitec/merins-corner, written there in TypeScript. Meta, the lamp, the letter, the speaker and the play key.
import { Spring, apply, clamp, move, mul, rotate, scale, smooth, stretch } from "./math.js";
import { LOOP, Rig } from "./rigs.js";
import ROAD from "./road.js";
export const TAU = Math.PI * 2;
const relight = (angle, n) => {
  const q = TAU / n, turns = Math.round(angle / q - 0.5), a = angle - turns * q;
  return { a, b: a - q, w: smooth(0.12, 0.88, a / q) };
};
export const turned = (c, angle, n, s = 1) => {
  const { a, b, w } = relight(angle, n);
  return { at: rotate(c, a, s), fade: { at: rotate(c, b, s), w } };
};
export const link = (a, b, a2, b2) => {
  const dx = b2[0] - b[0], dy = b2[1] - b[1];
  return mul(move(dx, dy), stretch(a, [a2[0] - dx, a2[1] - dy], b));
};
export const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k];
export class Toy extends Rig {
  cell = [0, 0, 512, 512];
  centre = [256, 256];
  beat = [LOOP, 0];
  /** how long the wind-up is held when it plays by itself */
  windup = 0.34;
  play() {
    this.press();
    this.cue.after(this.windup, () => this.release());
  }
}const LAP = ROAD.length / 2;
const road = (t) => {
  const u = (t % 1 + 1) % 1 * LAP, i = Math.floor(u), f = u - i, j = (i + 1) % LAP;
  return [ROAD[2 * i] * (1 - f) + ROAD[2 * j] * f, ROAD[2 * i + 1] * (1 - f) + ROAD[2 * j + 1] * f];
};
class Meta extends Toy {
  sheet = "meta";
  at = 0.02;
  speed = this.add(0.07, 9, 3.2);
  gap = this.add(1 / 3, 60, 10);
  still = false;
  get awake() {
    return !this.still || super.awake;
  }
  press() {
    super.press();
    this.speed.target = 0.015;
    this.gap.target = 0.052;
    this.zoom.target = 0.975;
    this.y.target = 5;
  }
  release() {
    super.release();
    this.speed.target = 0.07;
    this.speed.v = 6.2;
    this.gap.target = 1 / 3;
    this.zoom.target = 1;
    this.zoom.v = 0.8;
    this.y.target = 0;
    this.y.v = -330;
    this.turnBy.v = 0.7;
  }
  step(h, t, calm) {
    super.step(h, t, calm);
    this.still = calm;
    if (!calm || this.held) this.at += h * this.speed.x;
  }
  paint(p) {
    p.body();
    for (let i = 0; i < 3; i++) {
      const [x, y] = road(this.at - i * this.gap.x);
      p.piece(`ball${i + 1}`, { at: move(x - 70 - i * 40, y - 256), shadow: { x: 4, y: 6, a: 0.42 } });
    }
  }
}
export class Bulb extends Toy {
  sheet = "bulb";
  lit = true;
  heat = this.add(1, 130, 13);
  coil = this.add(0, 420, 11);
  windup = 0.16;
  press() {
    super.press();
    this.coil.target = 9;
    this.zoom.target = 0.96;
    this.y.target = 5;
  }
  release() {
    super.release();
    this.coil.target = 0;
    this.coil.v = -300;
    this.zoom.target = 1;
    this.zoom.v = 1;
    this.y.target = 0;
    this.y.v = -230;
    this.turnBy.v = 1;
    if (this.lit) this.heat.v = 9;
  }
  update() {
    this.heat.target = this.lit ? 1 : 0;
  }
  paint(p) {
    const at = stretch([307, 186], [307 - this.coil.x, 186], [205, 186]);
    p.body();
    p.piece("coil", { at });
    if (this.heat.x > 0.01) p.piece("hot", { at, alpha: clamp(this.heat.x) });
  }
}
export class Envelope extends Toy {
  sheet = "envelope";
  open = false;
  flap = this.add(0, 90, 13);
  letter = this.add(0, 190, 13);
  windup = 0.26;
  press() {
    super.press();
    if (!this.open) this.letter.target = 16;
    this.zoom.target = 0.985;
  }
  release() {
    super.release();
    this.zoom.target = 1;
    this.zoom.v = 0.6;
    this.y.v = -200;
    this.flap.target = Math.PI;
    this.cue.after(0.16, () => {
      this.letter.target = -104;
      this.letter.v = -700;
    });
    this.cue.after(1.7, () => this.settle());
  }
  settle() {
    if (this.open || this.held) return;
    this.letter.target = 0;
    this.cue.after(0.3, () => {
      if (!this.open) this.flap.target = 0;
    });
  }
  casts() {
    return [{ name: "flapup_", a: smooth(0.1, 1, -Math.cos(this.flap.x)) }];
  }
  paint(p) {
    const y = clamp(this.letter.x, -132, 22), c = Math.cos(clamp(this.flap.x, -0.12, Math.PI + 0.12)), D = 128;
    p.body();
    if (c < -0.02) p.piece("flapup_", { at: scale([256, D], 1, -c) });
    const s = Math.max(-26, Math.min(22, y));
    p.piece("spring1", { at: stretch([146, 300], [146, 300 + s], [146, 366]) });
    p.piece("spring2", { at: stretch([366, 300], [366, 300 + s], [366, 366]) });
    p.piece("letter", { at: move(0, y), shadow: { x: 3, y: 5, a: 0.22 } });
    p.piece("cap");
    if (c > 0.02) p.piece("flap", { at: scale([256, D], 1, c), alpha: y < -4 ? 0.9 : 1 });
  }
}
export class Speaker extends Toy {
  sheet = "speaker";
  on = true;
  cone = this.add(0, 520, 11);
  waves = [0, 1].map(() => this.add(0, 260, 13));
  loud = this.add(1, 160, 17);
  windup = 0.16;
  press() {
    super.press();
    this.cone.target = -20;
    this.zoom.target = 0.985;
  }
  release() {
    super.release();
    this.cone.target = 0;
    this.cone.v = 560;
    this.zoom.target = 1;
    this.x.v = -160;
    this.waves.forEach((w, i) => this.cue.after(0.05 + i * 0.09, () => {
      w.v = 430;
    }));
  }
  update() {
    this.loud.target = this.on ? 1 : 0.2;
  }
  wave(i) {
    const c = [262, 256], k = this.loud.x, s = 0.86 + 0.14 * k;
    return { c, s, x: this.waves[i].x, a: clamp(k) };
  }
  casts() {
    return [0, 1].map((i) => {
      const w = this.wave(i);
      return { name: `wave${i + 1}`, x: w.x, a: w.a };
    });
  }
  paint(p) {
    const d = clamp(this.cone.x, -26, 16);
    p.body();
    p.piece("cone", { at: move(d, 0), shadow: { x: 3, y: 5, a: 0.26 } });
    p.piece("spring", { at: stretch([196, 256], [196 + d, 256], [126, 256]) });
    for (const i of [0, 1]) {
      const w = this.wave(i);
      if (w.a > 0.01) p.piece(`wave${i + 1}`, { at: mul(move(w.x, 0), scale(w.c, w.s, w.s)), alpha: w.a });
    }
  }
}
class Play extends Toy {
  sheet = "play";
  key = this.add(1, 420, 14);
  reel = this.add(0, 16, 4.4);
  windup = 0.24;
  press() {
    super.press();
    this.key.target = 0.88;
    this.zoom.target = 0.985;
    this.y.target = 4;
    this.reel.target -= 0.5;
  }
  release() {
    super.release();
    this.key.target = 1;
    this.key.v = 5.5;
    this.zoom.target = 1;
    this.y.target = 0;
    this.y.v = -200;
    this.reel.target += 0.5 + TAU * 2;
    this.reel.v = 16;
  }
  paint(p) {
    const c = [249, 256], s = this.key.x;
    p.body();
    p.piece("reel1", { ...turned([118, 256], this.reel.x, 3), shadow: { x: 3, y: 4, a: 0.28 } });
    p.piece("reel2", { ...turned([394, 256], this.reel.x, 3), shadow: { x: 3, y: 4, a: 0.28 } });
    p.piece("cap");
    p.piece("key", { at: scale(c, s, s), shadow: { x: 4 * s, y: 7 * s, a: 0.32 } });
  }
}export const TOYS = { meta: () => new Meta(), bulb: () => new Bulb(), envelope: () => new Envelope(), speaker: () => new Speaker(), play: () => new Play() };
