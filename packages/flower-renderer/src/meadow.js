// The meadows: grass on a real plain that runs to the horizon, with every flower standing where layout.js says. Some hold a photo.
import * as THREE from '../lib/three.module.min.js'
import { V, rng, daisy, framed, stem, speck, grass, pad, lily, leaf, squircle, KIND } from './plant.js'
import { LAYOUT } from './layout.js'
// where the sun is, how strong and what colour, then what the sky gives from above, the sides, the front and the ground
const DAY = { sun: [-6.5, 11.5, -9.5], power: 5200, col: 0xffe6bd, amb: [0xeef2f6, .27], up: [.40, .46, .58], side: [.26, .29, .33], front: [0.25, 0.26, 0.27], down: [.13, .15, .06], dry: 0, mix: ['white', 'white', 'pink', 'butter', 'blush', 'white', 'lilac', 'rose'] }
export const LIGHT = {
  garden: { ...DAY, sun: [-3.5, 13, -8.5] }, pond: DAY,
  gold: { sun: [5.2, 5.6, -13], power: 5200, col: 0xffa64a, amb: [0xffc690, .29], up: [.46, .30, .22], side: [.42, .26, .14], front: [0.25, 0.18, 0.15], down: [.16, .10, .03], dry: .8, mix: ['white', 'butter', 'coral', 'pink', 'white', 'butter'] },
  lake: { sun: [1.4, 5.8, -13.5], power: 5200, col: 0xffa64a, amb: [0xffc690, .29], up: [.46, .30, .22], side: [.42, .26, .14], front: [0.25, 0.18, 0.15], down: [.16, .10, .03], dry: .8, mix: ['white', 'butter', 'coral', 'pink'] },
  dawn: { sun: [-6.5, 5.6, -12.5], power: 4200, col: 0xffc9a0, amb: [0xf0dcf4, .33], up: [.36, .33, .54], side: [.36, .28, .34], front: [0.24, 0.21, 0.28], down: [.12, .11, .08], dry: .15, mix: ['white', 'lilac', 'pink', 'blush', 'lilac', 'white'] },
  night: { sun: [1.5, 13, -8.5], power: 900, col: 0xa9c4ff, amb: [0x8fa4e8, .13], up: [.06, .08, .17], side: [.05, .06, .13], front: [0.04, 0.04, 0.10], down: [.02, .02, .05], dry: 0, mix: ['white', 'lilac', 'blush', 'white'] }
}
export async function meadow(layer, E, name, ph, W, H, extra) {
  const K = LAYOUT[name + (ph ? 'm' : 'd')], L = LIGHT[name], FW = ph ? 4.4 : 10.59, FH = FW * K.aspect, cam = E.camera
  cam.near = 1; cam.far = 90; cam.fov = 2 * Math.atan(FH / 28) * 180 / Math.PI; cam.aspect = W / H; cam.position.set(0, 0, 14); cam.lookAt(0, 0, 0); cam.setViewOffset(W, H, 0, (.5 - K.hor) * H, W, H); cam.updateMatrixWorld(); cam.updateProjectionMatrix()
  // the photos, printed on a slightly domed disc that shows them as they are
  const maps = {}; await Promise.all(K.stems.filter((q) => q[6]).map(async (q) => { const t = maps[q[6]] = await new THREE.TextureLoader().loadAsync(`/photo/${q[6]}.webp`); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8 }))
  const at = (u, v, z = 0) => { const k = (14 - z) / 14; return V((u - .5) * FW * k, (K.hor - v) * FH * k, z) }, foot = K.water || 1.02, h = (foot - K.hor) * FH, wide = (z) => FW * .54 * (14 - z) / 14, tall = K.water ? (ph ? .55 : .62) : (ph ? .72 : .66)
  const S = K.stems.map((s, i) => ({ u: s[2], v: s[3], fu: s[0], r: s[4] * FW, kind: s[5], ad: s[6], i, z: s[6] ? -.15 - (i % 3) * .28 : K.water ? -.5 - (i % 4) * .5 : .35 - (i % 4) * .5 }))
  // the plain
  layer('far', (m) => { const R = rng(3); for (let i = 0; i < 9000; i++) { const z = -13 - Math.pow(R(), 1.7) * 60; grass(m, { p: V((R() * 2 - 1) * wide(z), -h, z), h: tall * (.7 + R() * .8), w: .10 + (-z) * .006, seed: i, dry: L.dry, nu: 3 }) } for (let i = 0; i < 700; i++) { const z = -13 - Math.pow(R(), 1.5) * 45; speck(m, { p: V((R() * 2 - 1) * wide(z), -h + tall * (.8 + R() * .5), z), r: .17 + R() * .13, kind: L.mix[i % L.mix.length], seed: i }) } }, { half: 1 })
  layer('mid', (m) => { const R = rng(4); for (let i = 0; i < 11000; i++) { const z = -3.6 - R() * 10; grass(m, { p: V((R() * 2 - 1) * wide(z), -h, z), h: tall * (.6 + R() * .8), w: .045 + R() * .03, seed: 20000 + i, dry: L.dry, nu: 4 }) } for (let i = 0; i < 190; i++) { const z = -4 - R() * 9; speck(m, { p: V((R() * 2 - 1) * wide(z), -h + tall * (.75 + R() * .6), z), r: .13 + R() * .13, kind: L.mix[i % L.mix.length], seed: 900 + i }) } }, { half: 1 })
  const near = K.water ? .55 : 2.3
  layer('main', (m) => { const R = rng(5), n = ph ? 8500 : 15000
    for (let i = 0; i < n; i++) { const z = near - Math.pow(R(), .9) * (near + 3.8); grass(m, { p: V((R() * 2 - 1) * wide(z), -h - (K.water ? .28 * Math.max(0, z) : 0), z), h: tall * (.45 + R() * .75) * (K.water && z > .1 ? .8 : 1), w: .022 + R() * .024, seed: 50000 + i, dry: L.dry, nu: 6, lean: K.water && z > .1 ? .9 : .5 }) }
    for (let i = 0; i < (ph ? 160 : 300); i++) { const z = near - R() * (near + 3); leaf(m, { p: V((R() * 2 - 1) * wide(z), -h + R() * .1, z), dir: V((R() - .5) * 1.6, .8 + R(), R() * .7), L: .28 + R() * .34, seed: 300 + i }) }
    for (let i = 0; i < (ph ? 14 : 34); i++) { const z = near * .6 - R() * 3.6, p = V((R() * 2 - 1) * wide(z), -h + tall * (.7 + R() * .55), z), r = .11 + R() * .12; daisy(m, { p, face: V((R() - .5) * .8, .6 + R() * .6, .8), r, kind: L.mix[i % L.mix.length], seed: 700 + i, fine: 0, thick: .014, root: V(p.x + (R() - .5) * .2, -h, z - .05) }) }
    for (const f of S) { const p = at(f.u, f.v, f.z), k = (14 - f.z) / 14, r = f.r * k, R2 = rng(f.i * 7 + 3), root = V(p.x + (at(f.fu, .5, f.z).x - p.x) + (R2() - .5) * r * .4, -h - .05, f.z - .12)
      if (f.ad) { const q = framed(m, { p, face: V((.5 - f.u) * .34 + (R2() - .5) * .10, .10 + R2() * .08, 1), r: r * .97, kind: f.kind, root, seed: f.i + 1 }); extra.push({ map: maps[f.ad], ...q, r: r * .97 }) }
      else { const face = V((R2() - .5) * .9, .22 + R2() * .45, 1); daisy(m, { p, face, r: r * 1.02, kind: f.kind, seed: 40 + f.i, thick: .018 + r * .02 }); stem(m, p, face, root, r, 60 + f.i) } } })
  if (K.water) layer('pads', (m) => { const R = rng(9), n = ph ? 11 : 24, put = []; for (let i = 0, g = 0; i < n && g < 900; g++) { const z = 1.1 + Math.pow(R(), 1.3) * 4.2, x = Math.sign(R() - .5) * (1 - Math.pow(R(), 1.6) * .85) * wide(z), r = .26 + R() * .26; if (put.some((q) => Math.hypot(q[0] - x, q[1] - z) < (q[2] + r) * 1.02)) continue; put.push([x, z, r]); i++; pad(m, { p: V(x, -h - .12, z), r, seed: i }); if (i % 6 === 2) lily(m, { p: V(x + r * .2, -h - .07, z - r * .1), r: r * .46, seed: i }) } })
  else layer('front', (m) => { const R = rng(12); for (let i = 0; i < (ph ? 5 : 9); i++) { const z = 5.6 + R() * 2.2, k = (14 - z) / 14, x = (i + .15 + R() * .7) / (ph ? 5 : 9); if (x > .38 && x < .62 && !ph) continue; daisy(m, { p: V((x - .5) * FW * 1.05 * k, (K.hor - 1.0 - R() * .05) * FH * k, z), face: V((R() - .5) * .6, .6 + R() * .4, .8), r: .24 + R() * .13, kind: L.mix[i % L.mix.length], seed: 500 + i, fine: 1 }) }
    for (let i = 0; i < 500; i++) { const z = 3.4 + R() * 4, k = (14 - z) / 14; grass(m, { p: V((R() * 2 - 1) * FW * .54 * k, (K.hor - 1.14) * FH * k, z), h: FH * k * (.05 + R() * .085), w: .03 + R() * .02, seed: 90000 + i, dry: L.dry }) } }, { half: 1 })
  E.focus = V(0, 0, -.1); E.aperture = .11; E.subject = V(0, -h * .5, -.4); E.reach = Math.max(6.5, FW * .62)
  E.softbox({ at: L.sun, to: [0, -h * .4, -.4], w: 2.6, h: 2.6, power: L.power, color: L.col, angle: 34, blend: .3, near: 4, far: 36, bias: -.00025, map: E.shadow }); E.bounce = L.amb
  E.room = (d) => { const up = Math.max(0, d.y), dn = Math.max(0, -d.y), f = Math.max(0, d.z), s = 1 - Math.abs(d.y); return [0, 1, 2].map((i) => L.up[i] * up + L.side[i] * s + L.front[i] * f + L.down[i] * dn) }
}
export function photo(e) {
  const n = 72, p = [], u = [], c = [], ix = [], im = e.map.image, s = Math.min(im.width, im.height), A = 12; p.push(0, 0, e.r * .175); u.push(.5, .5); c.push(1, 1, 1)
  for (let k = 1; k <= A; k++) for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI, q = k / A, b = e.rc * squircle(a) * q, x = Math.sin(a) * b, y = Math.cos(a) * b, sh = (1 - .30 * Math.pow(q, 9)) * (1.02 + .06 * (y - x) / e.rc); p.push(x, y, e.r * (.175 - .065 * q * q)); u.push(.5 + x / e.rc * .5 * s / im.width, .5 + y / e.rc * .5 * s / im.height); c.push(sh, sh, sh); if (k === 1) ix.push(0, 1 + (i + 1) % n, 1 + i); else { const o = 1 + (k - 2) * n, t = o + n, j = (i + 1) % n; ix.push(o + i, t + j, t + i, o + i, o + j, t + j) } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.setIndex(ix); g.applyMatrix4(e.M); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: e.map, vertexColors: true, side: THREE.DoubleSide })); m.material.color.setScalar(1.25); m.frustumCulled = false; return m
}
