// From saitec/merins-corner, written there in TypeScript. What every machine can do.
import { Spring } from "./math.js";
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
export class Rig {
  /** pieces that throw a shadow of their own */
  casts() {
    return [];
  }
  /** rotation of the whole toy, used for its live shadow */
  spin = 0;
  hover = false;
  /** where you pressed, or null when it was a key */
  pointer = null;
  held = false;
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
  cue = new Cue();
  springs = [];
  /** anything still moving? a toy at rest costs nothing */
  get awake() {
    if (this.cue.busy || this.held) return true;
    for (const s of [this.x, this.y, this.turnBy, this.zoom, this.stretch, this.lamp, ...this.springs])
      if (Math.abs(s.v) > 4e-3 || Math.abs(s.x - s.target) > 15e-4) return true;
    return false;
  }
  add(x, k, c) {
    const s = new Spring(x, k, c);
    this.springs.push(s);
    return s;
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
  step(h, t, calm) {
    this.calm = calm;   // a machine is screwed to the page: your pointer lights it, only a press moves it
    this.lamp.target = this.held ? 1 : this.hover ? 0.5 : this.on ? 0.55 : 0;
    this.lamp.step(h);
    this.cue.step(h);
    for (const b of [this.x, this.y, this.turnBy, this.zoom, this.stretch]) b.step(h);
    this.update?.(h);
    for (const s of this.springs) s.step(h);
  }
}
