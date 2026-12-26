// From saitec/merins-corner, written there in TypeScript. 
export const ID = [1, 0, 0, 1, 0, 0];
export const move = (x, y) => [1, 0, 0, 1, x, y];
export const mul = (m, n) => [
  m[0] * n[0] + m[2] * n[1],
  m[1] * n[0] + m[3] * n[1],
  m[0] * n[2] + m[2] * n[3],
  m[1] * n[2] + m[3] * n[3],
  m[0] * n[4] + m[2] * n[5] + m[4],
  m[1] * n[4] + m[3] * n[5] + m[5]
];
export const invert = (m) => {
  const k = 1 / (m[0] * m[3] - m[1] * m[2]);
  return [
    m[3] * k,
    -m[1] * k,
    -m[2] * k,
    m[0] * k,
    (m[2] * m[5] - m[3] * m[4]) * k,
    (m[1] * m[4] - m[0] * m[5]) * k
  ];
};
export const apply = (m, [x, y]) => [
  m[0] * x + m[2] * y + m[4],
  m[1] * x + m[3] * y + m[5]
];
const about = ([x, y], m) => mul(move(x, y), mul(m, move(-x, -y)));
export const rotate = (c, a, s = 1) => about(c, [Math.cos(a) * s, Math.sin(a) * s, -Math.sin(a) * s, Math.cos(a) * s, 0, 0]);
export const scale = (c, x, y) => about(c, [x, 0, 0, y, 0, 0]);
export const stretch = (from, to, pin) => {
  const v0 = [from[0] - pin[0], from[1] - pin[1]];
  const v1 = [to[0] - pin[0], to[1] - pin[1]];
  const l0 = Math.hypot(...v0);
  const l1 = Math.hypot(...v1);
  const c0 = v0[0] / l0, s0 = v0[1] / l0, c1 = v1[0] / l1, s1 = v1[1] / l1;
  const k = l1 / l0;
  return about(pin, mul([c1, s1, -s1, c1, 0, 0], mul([k, 0, 0, 1, 0, 0], [c0, -s0, s0, c0, 0, 0])));
};
export const bounds = (r, m) => {
  const p = [
    apply(m, [r[0], r[1]]),
    apply(m, [r[2], r[1]]),
    apply(m, [r[0], r[3]]),
    apply(m, [r[2], r[3]])
  ];
  const x = p.map((q) => q[0]);
  const y = p.map((q) => q[1]);
  return [Math.min(...x) - 1, Math.min(...y) - 1, Math.max(...x) + 1, Math.max(...y) + 1];
};
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (a, b, x) => {
  const t = clamp((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
export class Spring {
  constructor(x, k, c) {
    this.x = x;
    this.k = k;
    this.c = c;
    this.target = x;
  }
  x;
  k;
  c;
  v = 0;
  target;
  step(h) {
    this.v += ((this.target - this.x) * this.k - this.v * this.c) * h;
    this.x += this.v * h;
  }
}
