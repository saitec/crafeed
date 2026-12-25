import * as THREE from '../lib/three.module.min.js'
import { Film, material } from './film.js'
import { Mesh, V, rng, daisy, bud, leaf, blade } from './plant.js'
import { blossom } from './tree.js'
import { meadow, photo } from './meadow.js'
import { LAYOUT } from './layout.js'
import { bunch } from './bunch.js'
const Q = new URLSearchParams(location.search), W = +Q.get('w'), N = +Q.get('n'), set = Q.get('set'), only = Q.get('only').split(',').filter(Boolean), PH = Q.get('ph') === '1', FIELD = set in { gold: 1, pond: 1, night: 1, lake: 1, garden: 1, dawn: 1 }, BUNCH = set.startsWith('x_'), extra = [], H = Math.round(FIELD ? W * LAYOUT[set + (PH ? 'm' : 'd')].aspect : BUNCH ? W * +(Q.get('a') ?? 1) : PH ? W * 2 : W * .625)
const E = new Film(document.querySelector('canvas'), { width: 64, height: 40, shadow: W > 1200 ? 3072 : 1536 }), mat = material(), out = []
// a layer: its own mesh, the box it can reach, and for a flower the foot and the neck it leans about
const layer = (name, build, o = {}) => out.push({ name, build, ...o })
if (set === 'daisy') daisies(); else if (FIELD) await meadow(layer, E, set, PH, W, H, extra); else if (BUNCH) bunch(layer, E, set.slice(2), W, H); else blossom(layer, E, PH)
function daisies() {
  const F = PH ? [
    [-1.05, 1.18, .30, .86, 'pink', [.26, .08, 1], -.80], [-.62, 2.30, -.55, .46, 'white', [-.46, .66, .55], -.45], [.62, 1.98, .05, .66, 'white', [.18, .16, 1], .45], [1.72, 2.42, -.6, .46, 'rose', [.30, .80, .5], 1.45],
    [1.12, .50, .45, .92, 'blush', [-.14, .06, 1], .85], [-.62, -.32, .60, .74, 'white', [.20, .22, 1], -.5], [-1.86, .10, .15, .56, 'rose', [.46, .40, .9], -1.6], [.62, -1.02, .75, .56, 'pink', [-.12, .48, 1], .6],
    [-2.12, 1.98, -.4, .48, 'white', [.44, .30, .8], -1.8], [1.98, -.58, .55, .62, 'white', [-.34, .34, 1], 1.85], [-1.72, -1.10, .75, .56, 'blush', [.30, .50, 1], -1.5]]
  : [ // x, y, z, r, kind, face, where the stem starts. Big ones near, small ones behind, and nobody lines up for a school photo
    [-4.55, 1.30, .25, .88, 'pink', [.30, .10, 1], -3.7], [-3.02, 2.02, -.7, .52, 'white', [-.50, .62, .55], -2.45], [-2.70, .50, .55, .98, 'white', [.24, .06, 1], -2.3], [-1.28, 1.62, -.5, .56, 'rose', [.55, .34, .8], -1.4],
    [-1.05, -.38, .75, .62, 'white', [-.30, .52, 1], -.9], [.20, 1.62, .35, 1.04, 'blush', [-.16, .02, 1], .30], [1.02, .02, .60, .70, 'white', [.30, .34, 1], .8], [1.86, 1.98, -.8, .50, 'white', [-.10, .86, .5], 1.6],
    [2.75, 2.34, -.6, .58, 'rose', [.42, .50, .62], 2.3], [3.02, .78, .50, 1.00, 'white', [-.14, .05, 1], 2.75], [1.92, -.62, .80, .54, 'blush', [-.12, .60, 1], 1.9], [4.62, 1.52, -.3, .70, 'white', [-.60, .30, .8], 4.0],
    [4.36, -.18, .55, .78, 'pink', [-.30, .26, 1], 4.2], [-4.20, -.42, .70, .62, 'rose', [.34, .50, 1], -3.8], [5.40, .52, -.3, .60, 'white', [-.50, .60, .60], 4.9], [-5.45, .30, -.2, .60, 'white', [.5, .5, .70], -4.9]]
  const B = PH ? [[.25, 2.85, -.2, .19, [.22, .95, .3], .1], [-.98, .82, -.1, .20, [-.1, .8, .6], -.85], [1.22, -.62, .5, .20, [.1, .7, .7], 1.15], [-1.0, -.52, .5, .21, [-.1, .7, .7], -.95]]
  : [[-1.88, 1.66, -.1, .22, [.15, .8, .5], -1.7], [1.18, 2.42, -.2, .18, [.22, .95, .3], .85], [-1.86, -.52, .5, .24, [-.1, .7, .7], -1.75], [3.70, 1.86, -.1, .20, [.2, .85, .5], 3.35], [-3.50, .72, -.1, .20, [-.2, .9, .4], -3.05], [3.05, -.52, .5, .22, [.1, .7, .7], 3.0], [-5.05, 1.62, -.2, .17, [-.2, .9, .4], -4.5], [.02, -.62, .55, .20, [.1, .7, .7], .05]]
  const foot = (x) => V(x, -2.75, -.25)
  // far away
  layer('back', (m) => { const R = rng(5), K = ['pink', 'white', 'rose', 'white', 'coral', 'pink']; for (let i = 0; i < 46; i++) { const z = -4 - R() * 9, s = (14 - z) / 14, x = (R() - .5) * 11.5 * s, y = (-.55 + R() * 1.25 - Math.abs(R() - .5) * .3) * s; if (z > -6 && y > -.2) continue; daisy(m, { p: V(x, y, z), face: V((R() - .5) * .9, .35 + R() * .5, 1), r: .8 + R() * .3, kind: K[i % 6], seed: 100 + i, fine: 0, root: V(x * .97, y - 3, z) }) }
    for (let i = 0; i < 620; i++) { const z = -2.2 - R() * 9, s = (14 - z) / 14; leaf(m, { p: V((R() - .5) * 11.6 * s, (-3.2 + R() * 2.75) * s, z), dir: V((R() - .5) * 1.4, .4 + R(), R() * .5), L: .9 + R() * .9, seed: i, fine: 0 }) } }, { half: 1 })
  layer('bush', (m) => { const R = rng(8); for (let i = 0; i < 560; i++) { const x = (R() - .5) * 11.4, hill = .35 * Math.sin(x * .9 + 2) + .25 * Math.sin(x * 2.1), y = -3.1 + R() * (2.15 + hill); leaf(m, { p: V(x, y, -1.5 + R() * 1.1), dir: V((R() - .5) * 1.7, .35 + R(), R() * .9), L: .55 + R() * .5, seed: i }) } for (let i = 0; i < 420; i++) blade(m, { p: V((R() - .5) * 11.4, -3.2, -1.4 + R() * 1.1), h: 1.7 + R() * 1.5, w: .035 + R() * .04, lean: V((R() - .5) * .9, 0, R() * .4), seed: i }) })
  const all = [...F.map((f, i) => [f[2], (m) => daisy(m, { p: V(f[0], f[1], f[2]), face: V(...f[5]), r: f[3], kind: f[4], root: foot(f[6]), seed: i + 1 }), f, 'f' + i, f[3], f[6]]), ...B.map((b, i) => [b[2], (m) => bud(m, { p: V(b[0], b[1], b[2]), r: b[3], face: V(...b[4]), root: foot(b[5]), seed: i + 1 }), b, 'b' + i, b[3], b[5]])].sort((a, b) => a[0] - b[0])
  for (const [, build, f, name, r, fx] of all) { const lo = foot(fx), hi = V(f[0], f[1], f[2]), pad = r * 1.32; layer(name, build, { reach: [V(Math.min(lo.x - .3, hi.x - pad), -2.6, hi.z), V(Math.max(lo.x + .3, hi.x + pad), hi.y + pad, hi.z)], foot: lo, neck: hi, r }) }
  layer('tuft', (m) => { const R = rng(21); for (let i = 0; i < 330; i++) { const x = (R() - .5) * 11, hill = .22 * Math.sin(x * 1.3 + 1), y = -3.1 + R() * (1.25 + hill); leaf(m, { p: V(x, y, .15 + R() * .9), dir: V((R() - .5) * 1.7, .3 + R(), R()), L: .5 + R() * .45, seed: 900 + i }) } for (let i = 0; i < 260; i++) blade(m, { p: V((R() - .5) * 11, -3.1, .1 + R() * .9), h: 1.0 + R() * 1.15, w: .035 + R() * .035, lean: V((R() - .5) * 1.0, 0, R() * .5), seed: 700 + i }) })
  layer('front', (m) => { const R = rng(33), K = ['pink', 'blush', 'coral', 'white', 'rose', 'blush', 'pink']; for (let i = 0; i < (PH ? 0 : 9); i++) { const z = 4.8 + R() * 3.6, s = (14 - z) / 14, x = ((i + R() * .8) / 9 - .5) * 11.8 * s, y = (-2.45 - R() * .9) * s; daisy(m, { p: V(x, y, z), face: V((R() - .5), .5 + R() * .5, .8), r: .34 + R() * .12, kind: K[i % 7], seed: 200 + i, fine: 0, root: V(x, y - 2, z) }) }
    if (PH) for (let i = 0; i < 5; i++) { const z = 4.4 + R() * 3.4, s = (14 - z) / 14; daisy(m, { p: V((i / 4 - .5) * 5.2 * s, (-2.5 - R() * .5) * s, z), face: V(R() - .5, .5 + R() * .4, .8), r: .34 + R() * .14, kind: K[i % 7], seed: 300 + i, fine: 0 }) }
    if (PH) for (let i = 0; i < 900; i++) { const z = 3.4 + R() * 4, s = (14 - z) / 14; leaf(m, { p: V((R() - .5) * 6 * s, (-1.95 - R() * 4.2) * s, z), dir: V((R() - .5) * 1.4, .4 + R(), R() * .5), L: .45 + R() * .4, seed: i + 50, fine: 0, c: [.035 + R() * .05, .13 + R() * .12, .015 + R() * .025] }) }
    for (let i = 0; i < 420; i++) { const z = 3.6 + R() * 4.5, s = (14 - z) / 14; leaf(m, { p: V((R() - .5) * 11.6 * s, (-3.9 + R() * 1.5) * s, z), dir: V((R() - .5) * 1.4, .4 + R(), R() * .5), L: .4 + R() * .4, seed: i, fine: 0, c: [.035 + R() * .05, .13 + R() * .12, .015 + R() * .025] }) } }, { half: 1 })
  const c = E.camera; c.fov = 26.6; c.near = 1; c.far = 60; c.position.set(0, -.35, 14); c.lookAt(0, 0, 0); E.focus = V(0, 0, .15); E.aperture = .30; E.subject = V(0, -.4, 0); E.reach = 8
  // The sun stands behind the flowers, high on the left, so it comes through the petals. The open sky in front fills the faces
  E.softbox({ at: [-7.5, 12.5, -9.5], to: [0, -.2, 0], w: 2.8, h: 2.8, power: +(Q.get('sun') ?? 4000), color: 0xffe6bd, angle: 34, blend: .3, near: 5, far: 34, bias: -.00025, map: E.shadow })
  E.bounce = [0xeef2f6, +(Q.get('amb') ?? .44)]
  E.room = (d) => { const up = Math.max(0, d.y), dn = Math.max(0, -d.y), f = Math.max(0, d.z), h = 1 - Math.abs(d.y); return [.40 * up + .26 * h + .34 * f + .13 * dn, .46 * up + .29 * h + .35 * f + .15 * dn, .58 * up + .33 * h + .37 * f + .06 * dn] }
}
const cam = E.camera; cam.aspect = W / H; if (PH && !FIELD) { cam.fov = 34.9; cam.position.set(0, set === 'daisy' ? -1.0 : -1.5, 14); cam.lookAt(0, set === 'daisy' ? -.9 : -1.5, 0) } cam.updateMatrixWorld(); cam.updateProjectionMatrix(); cam.updateMatrixWorld()
const px = (v) => { const q = v.clone().project(cam); return [q.x * .5 + .5, .5 - q.y * .5] }
let tris = 0; const L = []; out.forEach((l, i) => { const m = new Mesh(); l.build(m); const g = m.geo(); tris += m.i.length / 3; const o = new THREE.Mesh(g, mat); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.layers.set(i % 30 + 1); o.userData.casts = l.half ? 'far' : 'set'; E.scene.add(o); l.id = i % 30 + 1; l.group = o; if (l.name === 'main') for (const e of extra) { const q = photo(e); q.layers.set(l.id); E.scene.add(q) }
  if (l.reach) { const [a, b] = [px(l.reach[0]), px(l.reach[1])]; l.box = [Math.max(0, a[0]), Math.max(0, b[1]), Math.min(1, b[0]), Math.min(1, a[1])] } else l.box = l.span ?? [0, 0, 1, 1]
  if (!only.length || only.includes(l.name)) L.push(l) })
E.scene.add(new THREE.AmbientLight(...E.bounce)); for (const l of [...E.lights, E.sky]) l.userData.sees = ['set']
E.scene.traverse((o) => { if (o.isLight) o.layers.enableAll() }); E.scene.environment = null
if (Q.get('sky')) E.lights.forEach((l) => l.userData.power = 0)
if (Q.get('nos')) E.sky.castShadow = false
console.log('triangles', tris, 'layers', L.length)
E.begin(L, W, H); let t0 = performance.now()
const post = async (n, b) => { await fetch('/' + n, { method: 'POST', body: b }) }
const step = async (i) => { E.hold0(); E.sample(i, N); E.release(); if (i % 8 === 7 || i < 2) { E.r.getContext().finish(); console.log(i + 1, '/', N, ((performance.now() - t0) / 1000).toFixed(0) + 's') } if (i + 1 < N) return setTimeout(() => step(i + 1), 0)
  const meta = { W, H, layers: [] }; for (const l of L) { await post(`${set}${PH ? '_m' : ''}_${l.name}.raw`, E.take(l)); meta.layers.push({ name: l.name, x: l.x, y: l.y, w: l.w, h: l.h, foot: l.foot && px(l.foot), neck: l.neck && px(l.neck), r: l.r }) } await post(`${set}${PH ? '_m' : ''}.json`, JSON.stringify(meta)); console.log('done', ((performance.now() - t0) / 1000).toFixed(0) + 's'); window.finished = true }
step(0)
