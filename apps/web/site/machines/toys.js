// From saitec/merins-corner, written there in TypeScript. Meta, the speaker and the play key.
import { move, mul, rotate, smooth, stretch } from "./math.js";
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
export const TOYS = { meta: () => new Meta() };
