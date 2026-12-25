// Flowers, buds, leaves, grass and twigs as real geometry. Everything goes into one mesh per layer: colour, how much light passes through, shine.
import * as THREE from '../lib/three.module.min.js'
export const V = (x, y, z) => new THREE.Vector3(x, y, z), PI = Math.PI, mix = (a, b, k) => a + (b - a) * k, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), ss = (a, b, x) => { const t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t) }
export const rng = (s) => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 }
export const hex = (h) => { const c = new THREE.Color(h); return [c.r, c.g, c.b] }
export const lerp3 = (a, b, k) => [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)], mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k]
export class Mesh {
  constructor() { this.p = []; this.n = []; this.c = []; this.m = []; this.q = []; this.i = [] }
  // grid of points f(u,v) -> {p:Vector3, c:[r,g,b], tr, ro, q:[along,across,kind,seed]}
  grid(nu, nv, f, M, wrap = false) {
    const b = this.p.length / 3, P = [], w = nv + 1
    for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) { const g = f(i / nu, j / nv); if (M) g.p.applyMatrix4(M); P.push(g.p); this.p.push(g.p.x, g.p.y, g.p.z); this.c.push(...g.c); this.m.push(g.tr ?? 0, g.ro ?? .5); this.q.push(...(g.q ?? [0, 0, 0, 0])) }
    const at = (i, j) => P[cl(i, 0, nu) * w + (wrap ? (j + nv) % nv : cl(j, 0, nv))], a = V(), d = V()
    for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) { a.subVectors(at(i + 1, j), at(i - 1, j)); d.subVectors(at(i, j + 1), at(i, j - 1)); d.cross(a).normalize(); this.n.push(d.x, d.y, d.z) }
    for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const k = b + i * w + j; this.i.push(k, k + 1, k + w, k + 1, k + w + 1, k + w) }
  }
  geo() { const g = new THREE.BufferGeometry(), A = (n, a, k) => g.setAttribute(n, new THREE.BufferAttribute(new Float32Array(a), k)); A('position', this.p, 3); A('normal', this.n, 3); A('color', this.c, 3); A('aM', this.m, 2); A('aQ', this.q, 4); g.setIndex(this.i.length > 65535 * 3 || this.p.length > 196605 ? new THREE.BufferAttribute(new Uint32Array(this.i), 1) : this.i); return g }
}
export const place = (p, face, spin = 0, s = 1) => { const q = new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), face.clone().normalize()).multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), spin)); return new THREE.Matrix4().compose(p, q, V(s, s, s)) }
export const rot = (ax, a) => new THREE.Matrix4().makeRotationAxis(ax, a), tr = (x, y, z) => new THREE.Matrix4().makeTranslation(x, y, z)
// petal lying along +y, its face to +z
export function petal(ms, { L, W, lift = .1, droop = .2, cup = .2, ridge = .05, tip = .8, base = .42, notch = .035, twist = 0, side = 0, col, seed = 0, tr: T = .8, ro = .5, nu = 13, nv = 9, wave = .03, round = 2 }, M) {
  ms.grid(nu, nv, (u0, v0) => { const u = mix(u0, 1 - Math.pow(1 - u0, 2.1), .75), v = v0 * 2 - 1, w = W * .5 * mix(base, 1, ss(0, tip * .72, u)) * (u > tip ? Math.pow(Math.max(0, 1 - Math.pow((u - tip) / (1 - tip), round)), 1 / round) : 1), env = ss(0, .2, u) * (1 - ss(.86, 1, u) * .6), y = u * L * (1 - notch * (1 - Math.abs(Math.cos(v * PI * 1.5 + seed))) * ss(.75, 1, u))
    let z = L * (lift * Math.sin(u * PI * .62) - droop * u * u) + W * (cup * v * v * env - ridge * Math.cos(v * PI * 3) * env) + L * wave * Math.sin(u * 4.1 + seed * 2.3 + v * 1.4) * u, x = v * w + side * L * u * u
    if (twist) { const a = twist * u, c = Math.cos(a), s = Math.sin(a), X = x * c - z * s; z = x * s + z * c; x = X } return { p: V(x, y, z), c: col(u, v), tr: T, ro, q: [u, v, 1, seed] } }, M)
}
export function ball(ms, r, M, c, T = .3, ro = .5, n = 5, sq = 1) { ms.grid(n, n + 2, (u, v) => { const t = u * PI, a = -v * 2 * PI; return { p: V(r * Math.sin(t) * Math.cos(a), r * Math.sin(t) * Math.sin(a), r * sq * Math.cos(t)), c, tr: T, ro } }, M, true) }
export function tube(ms, pts, r, c, { seg = 22, sides = 8, tr: T = .15, ro = .5, bump = 0, seed = 1, kind = 0 } = {}) {
  const C = pts.length === 3 ? new THREE.QuadraticBezierCurve3(...pts) : new THREE.CatmullRomCurve3(pts), F = C.computeFrenetFrames(seg, false), R = typeof r === 'function' ? r : () => r, col = typeof c === 'function' ? c : () => c
  ms.grid(seg, sides, (u, v) => { const i = Math.round(u * seg), a = v * 2 * PI, q = R(u) * (1 + bump * Math.sin(a * 3 + u * 31 + seed) * .5 + bump * Math.sin(u * 87 + a * 2 + seed * 3) * .5), p = C.getPointAt(u); return { p: p.addScaledVector(F.normals[i], Math.cos(a) * q).addScaledVector(F.binormals[i], Math.sin(a) * q), c: col(u, a), tr: T, ro, q: [u, v, kind, seed] } }, null, true); return C
}
export const GREEN = hex('#4c8a34'), DEEP = hex('#1f5a2a'), LIME = hex('#8fb84c'), SUN = hex('#ff9a10'), EGG = hex('#ffc022'), OCH = hex('#d9780c')
export const KIND = {
  white: { a: hex('#fffdf6'), b: hex('#f1efe2'), t: hex('#ffffff') }, pink: { a: hex('#ff74b6'), b: hex('#ffe0ec'), t: hex('#ff5aa8') }, rose: { a: hex('#ff3d92'), b: hex('#ffb4d4'), t: hex('#f02a80') }, blush: { a: hex('#ffa6d0'), b: hex('#fff4f7'), t: hex('#ff94c6') }, magenta: { a: hex('#ee2f8d'), b: hex('#ffc0de'), t: hex('#d81b74') }, coral: { a: hex('#ff7a5a'), b: hex('#ffc09a'), t: hex('#ff6248') },
  lilac: { a: hex('#a990ff'), b: hex('#efe6ff'), t: hex('#9277f4') }, butter: { a: hex('#ffd23c'), b: hex('#ffe98c'), t: hex('#ffc21a') }
}
// p: the middle of the face, face: where it looks, root: where the stem leaves the ground
export function daisy(ms, { p, face, r = .78, kind = 'white', root, seed = 1, fine = 1, open = 1, thick = .034 }) {
  const R = rng(seed * 7919), K = KIND[kind], M = place(p, face, R() * 6.28), n = 16 + Math.floor(R() * 5), rc = r * .31, nu = fine ? 18 : 7, nv = fine ? 10 : 3
  for (let ring = 0; ring < 2; ring++) for (let i = 0; i < (ring ? Math.round(n * .55) : n); i++) { const cnt = ring ? Math.round(n * .55) : n, a = (i + (ring ? .5 : 0) + (R() - .5) * .42) / cnt * 2 * PI, L = (r - rc * .72) * mix(.90, 1.07, R()) * (ring ? .95 : 1), sh = mix(.93, 1.03, R()), s = R() * 40
    petal(ms, { L, W: r * mix(.215, .29, R()), lift: mix(.08, .30, R()) * open - (ring ? .02 : 0), droop: mix(.06, .42, R()), cup: mix(.0, .34, R()), ridge: .055, twist: (R() - .5) * .35, side: (R() - .5) * .12, seed: s, nu, nv, tr: .85, ro: .52, col: (u, v) => mul(lerp3(lerp3(K.b, K.a, ss(.05, .55, u)), K.t, ss(.6, 1, u) * .5), sh * (1 - .05 * ss(.3, 0, u))) },
      M.clone().multiply(rot(V(0, 0, 1), a)).multiply(tr(0, rc * .72, ring ? -.03 * r : .0)).multiply(rot(V(1, 0, 0), mix(-.10, .10, R()) + (ring ? -.07 : 0)))) }
  // the middle: a dome of tiny florets in a sunflower spiral, open ones at the rim, tight ones in the centre
  const N = fine ? 300 : 60, dome = rc * .78; ball(ms, rc * .97, M.clone().multiply(new THREE.Matrix4().makeScale(1, 1, .79)), mul(SUN, 1.05), .8, .6, fine ? 12 : 6)
  for (let i = 0; i < N; i++) { const t = (i + .5) / N, a = i * 2.399963, q = Math.sqrt(t), rr = rc * q, z = dome * Math.sqrt(Math.max(0, 1 - q * q * .93)), nx = V(Math.cos(a) * q, Math.sin(a) * q, .35 + .9 * (1 - q)).normalize(), F = M.clone().multiply(place(V(Math.cos(a) * rr, Math.sin(a) * rr, z), nx)), s = rc * (fine ? .082 : .16) * mix(.82, 1.2, R()), c = mul(lerp3(lerp3(LIME, EGG, .88), lerp3(EGG, SUN, .8), ss(.02, .5, t)), mix(.92, 1.12, R()))
    ball(ms, s, F.multiply(new THREE.Matrix4().makeScale(1, 1, 1.35)), mul(c, 1.25), .9, .55, fine ? 4 : 3); if (fine && t > .38) for (let k = 0; k < 3; k++) { const b = k * 2.09 + a; ball(ms, s * .42, F.clone().multiply(tr(Math.cos(b) * s * .95, Math.sin(b) * s * .95, s * .95)), mul(EGG, 1.06), .5, .5, 3) } }
  // the green cup behind it, in scales
  for (let k = 0; k < 2; k++) for (let i = 0; i < 13; i++) petal(ms, { L: rc * (k ? 1.02 : 1.2), W: rc * .42, lift: 0, droop: -.28, cup: .3, ridge: .02, nu: 4, nv: 3, tip: .5, seed: i, tr: .25, ro: .55, col: (u) => lerp3(mul(GREEN, .9), LIME, u * .5) }, M.clone().multiply(rot(V(0, 0, 1), (i + k * .5) / 13 * 6.283)).multiply(tr(0, rc * .12, -.17 * r - k * .025)))
  if (root) { const back = p.clone().addScaledVector(face.clone().normalize(), -.16 * r), d = back.distanceTo(root), neck = back.clone().addScaledVector(face.clone().normalize(), -d * .22).add(V(0, -d * .20, 0)); const L = [root, root.clone().lerp(neck, .55).add(V((R() - .5) * .25, 0, (R() - .5) * .1)), neck, back]; tube(ms, L, (u) => thick * mix(1.12, .92, u) * (1 + .7 * ss(.93, 1, u)), (u, a) => mul(lerp3(GREEN, LIME, .25 + .25 * u), 1 + .10 * Math.cos(a * 5)), { seg: 30, sides: 10, tr: .2, ro: .46, bump: .05, seed }); return back }
}
export function bud(ms, { p, face, r = .26, root, seed = 1, kind = 'gold', fine = 1 }) {
  const R = rng(seed * 331), M = place(p, face, R() * 6), n = 15, c0 = kind === 'gold' ? SUN : KIND[kind].a, c1 = kind === 'gold' ? EGG : KIND[kind].b; ball(ms, r * .86, M, mul(c0, .85), .3, .55, 9)
  for (let k = 0; k < 2; k++) for (let i = 0; i < n; i++) ms.grid(9, 4, (u, v0) => { const v = v0 * 2 - 1, t = mix(2.35, .10 + k * .08, u), a = v * .24 * (1 - .55 * u * u) + .10 * Math.sin(u * 3 + i), q = r * (1.0 - k * .05 + .06 * (1 - v * v)) * (1 + .05 * Math.sin(i * 4.1 + u * 5)); return { p: V(q * Math.sin(t) * Math.cos(a), q * Math.sin(t) * Math.sin(a), q * Math.cos(t) * 1.02), c: mul(lerp3(c0, c1, u * .8 + .1 * (1 - v * v)), .95 + .08 * Math.sin(i * 7.7)), tr: .5, ro: .5, q: [u, v, 1, i] } }, M.clone().multiply(rot(V(0, 0, 1), (i + k * .5) / n * 6.283)))
  for (let i = 0; i < 11; i++) ms.grid(5, 3, (u, v0) => { const v = v0 * 2 - 1, t = mix(3.0, 1.75, u), a = v * .27 * (1 - u * .6), q = r * 1.06; return { p: V(q * Math.sin(t) * Math.cos(a), q * Math.sin(t) * Math.sin(a), q * Math.cos(t)), c: lerp3(GREEN, LIME, u * .6), tr: .25, ro: .5 } }, M.clone().multiply(rot(V(0, 0, 1), i / 11 * 6.283)))
  if (root) { const back = p.clone().addScaledVector(face.clone().normalize(), -r * .95), d = back.distanceTo(root), neck = back.clone().addScaledVector(face.clone().normalize(), -d * .25).add(V(0, -d * .15, 0)); tube(ms, [root, root.clone().lerp(neck, .5).add(V((R() - .5) * .2, 0, 0)), neck, back], (u) => .030 * (1 + .8 * ss(.92, 1, u)), lerp3(GREEN, LIME, .4), { seg: 22, sides: 8 }) }
}
// a feathered leaf, like the ones a daisy bush really has
export function leaf(ms, { p, dir, up = V(0, 1, .4), L = .7, seed = 1, fine = 1, c = null }) {
  const R = rng(seed * 13), y = dir.clone().normalize(), x = y.clone().cross(up).normalize(), z = x.clone().cross(y), M = new THREE.Matrix4().makeBasis(x, y, z).setPosition(p), g = c ?? lerp3(DEEP, lerp3(GREEN, LIME, R() * .5), .35 + R() * .65), col = (u, v) => mul(g, 1 + .16 * Math.exp(-v * v * 40) + .1 * u)
  const lobe = (y0, a, l, w) => petal(ms, { L: l, W: w, lift: .12, droop: .22 + R() * .15, cup: .35, ridge: 0, tip: .55, base: .35, notch: .12, nu: fine ? 6 : 4, nv: fine ? 4 : 2, seed: R() * 9, tr: .55, ro: .42, col }, M.clone().multiply(tr(0, y0 * L, -.18 * L * y0 * y0)).multiply(rot(V(0, 0, 1), a)))
  lobe(0, 0, L * .98, L * .10); lobe(.62, 0, L * .42, L * .20); for (const [h, l] of [[.24, .26], [.42, .36], [.60, .34]]) for (const s of [-1, 1]) lobe(h, s * mix(.75, 1.0, R()), L * l * mix(.85, 1.1, R()), L * .15)
}
export function blade(ms, { p, h = 1.4, w = .05, lean = V(.3, 0, .1), seed = 1 }) {
  const R = rng(seed * 31), a = R() * 3, c = lerp3(lerp3(DEEP, GREEN, R()), LIME, R() * .45), sx = Math.cos(a), sz = Math.sin(a), b = .2 + R() * .5
  ms.grid(10, 2, (u, v0) => { const v = v0 * 2 - 1, q = w * .5 * (1 - Math.pow(u, 2.2)) * mix(.75, 1, ss(0, .3, u)); return { p: V(p.x + lean.x * h * u * u + v * q * sx, p.y + h * u * (1 - b * .3 * u * u), p.z + lean.z * h * u * u + v * q * sz + Math.abs(v) * q * .5), c: mul(c, mix(.55, 1.15, u) * (1 + (v0 === .5 ? .12 : 0))), tr: .6, ro: .4, q: [u, v, 0, seed] } })
}

// A daisy grown round a picture. The middle is a soft square, so the petals start further out at its corners. Gives back what the photo needs.
export const squircle = (a, n = 4.6) => Math.pow(Math.pow(Math.abs(Math.sin(a)), n) + Math.pow(Math.abs(Math.cos(a)), n), -1 / n)
export function framed(ms, { p, face, r = 1, kind = 'white', root, seed = 1, q = 1 }) {
  const R = rng(seed * 4409), K = KIND[kind], M = place(p, face, 0), rc = r * .625
  for (let ring = 0; ring < 3; ring++) { const cnt = [27, 25, 21][ring]; for (let i = 0; i < cnt; i++) { const a = (i + ring * .37 + (R() - .5) * .5) / cnt * 2 * PI, s = rc * squircle(a), L = (r * mix(1.0, squircle(a), .42) - s * .86) * mix(.90, 1.10, R()) * [1, .97, .88][ring], sh = mix(.92, 1.04, R()), sd = R() * 40
    petal(ms, { L, W: r * mix(.215, .275, R()), lift: mix(.10, .34, R()) * (ring === 2 ? 1.35 : 1), droop: mix(.10, .46, R()) * (ring === 2 ? .5 : 1), cup: mix(.05, .36, R()), ridge: .055, twist: (R() - .5) * .4, side: (R() - .5) * .14, seed: sd, nu: 14, nv: 8, tr: .85, ro: .52, col: (u, v) => mul(lerp3(lerp3(K.b, K.a, ss(.05, .55, u)), K.t, ss(.6, 1, u) * .5), sh * (1 - .05 * ss(.3, 0, u))) },
      M.clone().multiply(rot(V(0, 0, 1), a)).multiply(tr(0, s * .86, -.035 * r * (1 - ring))).multiply(rot(V(1, 0, 0), mix(-.12, .10, R()) + (ring === 2 ? .10 : 0)))) } }
  ms.grid(2, 60, (u, v) => { const a = v * 2 * PI, b = rc * squircle(a) * mix(.80, 1.05, u); return { p: V(Math.sin(a) * b, Math.cos(a) * b, r * (.085 - .02 * u)), c: mul(SUN, 1.2), tr: .8, ro: .6 } }, M)
  // the rim: a narrow band of tiny florets, the same ones a plain daisy has
  for (let i = 0; i < 170; i++) { const a = i / 170 * 2 * PI + (R() - .5) * .03, b = rc * squircle(a) * mix(.925, 1.02, R()), F = M.clone().multiply(place(V(Math.sin(a) * b, Math.cos(a) * b, r * mix(.105, .135, R())), V(Math.sin(a) * .5, Math.cos(a) * .5, 1).normalize())), s = r * .027 * mix(.8, 1.25, R()); ball(ms, s, F.multiply(new THREE.Matrix4().makeScale(1, 1, 1.5)), mul(lerp3(EGG, SUN, R() * .5), 1.35), .9, .55, 4) }
  if (root) stem(ms, p, face, root, r, seed)
  return { M, rc: rc * .965 }
}
export function stem(ms, p, face, root, r, seed) {
  const R = rng(seed * 61), back = p.clone().addScaledVector(face.clone().normalize(), -.10 * r), d = back.distanceTo(root), neck = back.clone().add(V((R() - .5) * .1 * r, -d * .3, -.12 * r)), w = .022 + r * .030
  const C = tube(ms, [root, root.clone().lerp(neck, .5).add(V((R() - .5) * .22 * d * .4, 0, 0)), neck, back], (u) => w * mix(1.15, .9, u), (u, a) => mul(lerp3(GREEN, LIME, .2 + .25 * u), 1 + .10 * Math.cos(a * 5)), { seg: 26, sides: 9, tr: .2, ro: .46, bump: .05, seed })
  for (let i = 0; i < 7; i++) { const u = mix(.06, .62, (i + R() * .6) / 7), q = C.getPointAt(u), a = i * 2.4 + R(); leaf(ms, { p: q, dir: V(Math.cos(a), .7 + R() * .5, Math.sin(a) * .6 + .2), L: r * mix(.42, .72, R()) * (1.1 - u * .6), seed: seed * 17 + i }) }
}
// far off, a flower is a small ragged disc and a yellow dot
export function speck(ms, { p, r = .2, kind = 'white', seed = 1 }) {
  const R = rng(seed * 97), K = KIND[kind], M = place(p, V((R() - .5) * .8, .5 + R() * .7, .8), R() * 6); ms.grid(2, 20, (u, v) => { const a = v * 2 * PI, q = r * u * (u > .9 ? .80 + .20 * Math.cos(v * 10 * 2 * PI) : 1); return { p: V(Math.sin(a) * q, Math.cos(a) * q, .12 * r * u), c: lerp3(K.b, K.a, u * .8), tr: .8, ro: .6 } }, M); ball(ms, r * .3, M.clone().multiply(tr(0, 0, .05 * r)), mul(EGG, 1.1), .7, .6, 3)
}
export function grass(ms, { p, h = .6, w = .03, seed = 1, dry = 0, nu = 5, lean = .5 }) {
  const R = rng(seed * 53 + 7), a = R() * 6.283, la = R() * 6.283, k = lean * (.25 + R()), sx = Math.cos(a) , sz = Math.sin(a) * .6, dx = Math.cos(la) * k, dz = Math.sin(la) * k * .7, c = lerp3(lerp3(lerp3(DEEP, GREEN, .25 + R() * .75), LIME, R() * .5), hex('#d9b65a'), R() < .06 + dry * .5 ? .3 + R() * .6 : dry * .35), bend = .25 + R() * .45
  ms.grid(nu, 2, (u, v0) => { const v = v0 * 2 - 1, q = w * .5 * (1 - Math.pow(u, 2.4)) + .0015; return { p: V(p.x + dx * h * u * u + v * q * sx, p.y + h * u * (1 - bend * .45 * u * u), p.z + dz * h * u * u + v * q * sz), c: mul(c, mix(.42, 1.18, u) * (v0 === .5 ? 1.1 : 1)), tr: .75, ro: .42 } })
}
export function pad(ms, { p, r = .5, seed = 1 }) { const R = rng(seed * 29), t0 = R() * 6.28, c = lerp3(DEEP, lerp3(GREEN, LIME, R() * .6), .55 + R() * .4); ms.grid(8, 40, (u, v) => { const a = t0 + mix(.13, 6.15, v), q = r * u * (1 + .025 * Math.sin(a * 5 + seed)); return { p: V(p.x + Math.cos(a) * q, p.y + .012 + .02 * r * u * u * (1 + Math.sin(a * 3 + seed)), p.z + Math.sin(a) * q), c: mul(c, (.9 + .18 * Math.pow(Math.abs(Math.cos(a * 6.5)), 14) * (1 - u) + .12 * u) ), tr: .3, ro: .34 } }) }
export function lily(ms, { p, r = .3, seed = 1 }) { const R = rng(seed * 11), M = place(p, V(0, 1, .12)); for (let k = 0; k < 4; k++) for (let i = 0; i < 9 - k; i++) petal(ms, { L: r * (1 - k * .12), W: r * .40, lift: .10, droop: -.10, cup: .45, ridge: 0, tip: .42, round: 1.35, base: .55, notch: 0, wave: .01, nu: 10, nv: 7, seed: i + k * 9, tr: .7, col: (u) => lerp3(hex('#ff9fc4'), hex('#fff6fa'), ss(0, .65, u)) }, M.clone().multiply(rot(V(0, 0, 1), (i + k * .5 + R() * .2) / (9 - k) * 6.283)).multiply(tr(0, r * .10, .02 * k)).multiply(rot(V(1, 0, 0), .16 + k * .32))); ball(ms, r * .17, M.clone().multiply(tr(0, 0, r * .16)), mul(EGG, 1.3), .8, .6, 6) }
