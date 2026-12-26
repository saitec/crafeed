// What every machine is built on. From merins-corner.
import { move, mul, rotate, smooth, stretch } from "./math.js";
import { LOOP, Rig } from "./rigs.js";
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
}
