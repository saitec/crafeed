import * as THREE from '../lib/three.module.min.js'
import { Film, material } from './film.js'
import { Mesh, V, rng, daisy, bud, leaf, blade } from './plant.js'
import { blossom } from './tree.js'
const Q = new URLSearchParams(location.search), W = +Q.get('w'), N = +Q.get('n'), set = Q.get('set'), only = Q.get('only').split(',').filter(Boolean), PH = Q.get('ph') === '1', H = Math.round(PH ? W * 2 : W * .625)
const E = new Film(document.querySelector('canvas'), { width: 64, height: 40, shadow: W > 1200 ? 3072 : 1536 }), mat = material(), out = []
// a layer: its own mesh, the box it can reach, and for a flower the foot and the neck it leans about
const layer = (name, build, o = {}) => out.push({ name, build, ...o })
if (set === 'daisy') daisies(); else blossom(layer, E, PH)
function daisies() {
  const F = PH ? [
    [-1.28, 1.42, -.05, .68, 'pink', [-.24, .20, 1], -.95], [-.30, 2.12, -.2, .60, 'white', [-.50, .78, .46], -.2], [.72, 1.45, .1, .76, 'pink', [.20, .10, 1], .55], [-.38, .45, .25, .72, 'white', [.10, .16, 1], -.35], [1.78, 2.02, -.25, .62, 'rose', [.10, .92, .40], 1.5],
    [1.62, .55, .18, .74, 'white', [.24, .18, 1], 1.45], [-1.72, .05, .2, .66, 'rose', [-.10, .34, 1], -1.6], [.58, -.32, .42, .60, 'blush', [-.16, .36, 1], .6], [-2.25, .98, -.2, .56, 'white', [-.45, .5, .7], -2.0], [2.32, -.25, .3, .60, 'pink', [.2, .3, 1], 2.1]]
  : [ // x, y, z, r, kind, face, where the stem starts
    [-4.30, 1.42, -.05, .70, 'pink', [-.30, .22, 1], -3.35], [-2.92, 1.72, -.2, .66, 'white', [-.62, .74, .40], -2.15], [-2.62, .22, .22, .78, 'white', [.22, .20, 1], -2.3], [-1.02, 1.02, -.1, .66, 'rose', [.36, .26, 1], -1.25],
    [-1.02, -.30, .34, .66, 'white', [-.24, .40, 1], -.9], [.30, 1.80, .1, .84, 'pink', [-.12, .12, 1], .35], [.72, .28, .32, .78, 'white', [.05, .24, 1], .6], [1.72, 1.22, -.05, .70, 'white', [-.34, .22, 1], 1.45],
    [2.62, 2.16, -.25, .76, 'rose', [.16, .90, .40], 2.2], [3.02, .72, .18, .84, 'white', [.20, .16, 1], 2.75], [2.02, -.38, .42, .62, 'blush', [-.12, .42, 1], 1.95], [4.36, 1.10, .0, .72, 'white', [.42, .22, 1], 3.75],
    [3.98, -.30, .35, .66, 'pink', [-.26, .36, 1], 4.0], [-4.05, -.12, .35, .72, 'rose', [.28, .36, 1], -3.6], [5.22, .30, -.2, .62, 'white', [.50, .60, .60], 4.7], [-5.22, .42, -.15, .62, 'white', [-.55, .55, .70], -4.7]]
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
  layer('front', (m) => { const R = rng(33), K = ['pink', 'blush', 'coral', 'white', 'rose', 'blush', 'pink']; for (let i = 0; i < 22; i++) { const z = 4.8 + R() * 3.6, s = (14 - z) / 14, x = ((i + R()) / 24 - .5) * 11.4 * s, y = (-2.35 - R() * 1.2) * s; daisy(m, { p: V(x, y, z), face: V((R() - .5), .5 + R() * .5, .8), r: .34 + R() * .12, kind: K[i % 7], seed: 200 + i, fine: 0, root: V(x, y - 2, z) }) }
    if (PH) for (let i = 0; i < 26; i++) { const z = 4.4 + R() * 3.4, s = (14 - z) / 14; daisy(m, { p: V((R() - .5) * 5.6 * s, (-3.1 - R() * 2.6) * s, z), face: V(R() - .5, .5 + R() * .4, .8), r: .34 + R() * .14, kind: K[i % 7], seed: 300 + i, fine: 0 }) }
    if (PH) for (let i = 0; i < 420; i++) { const z = 3.4 + R() * 4, s = (14 - z) / 14; leaf(m, { p: V((R() - .5) * 6 * s, (-2.6 - R() * 3.2) * s, z), dir: V((R() - .5) * 1.4, .4 + R(), R() * .5), L: .45 + R() * .4, seed: i + 50, fine: 0, c: [.02 + R() * .03, .16 + R() * .10, .10 + R() * .05] }) }
    for (let i = 0; i < 420; i++) { const z = 3.6 + R() * 4.5, s = (14 - z) / 14; leaf(m, { p: V((R() - .5) * 11.6 * s, (-3.9 + R() * 1.5) * s, z), dir: V((R() - .5) * 1.4, .4 + R(), R() * .5), L: .4 + R() * .4, seed: i, fine: 0, c: [.02 + R() * .03, .16 + R() * .10, .10 + R() * .05] }) } }, { half: 1 })
  const c = E.camera; c.fov = 26.6; c.near = 1; c.far = 60; c.position.set(0, -.35, 14); c.lookAt(0, 0, 0); E.focus = V(0, 0, .15); E.aperture = .30; E.subject = V(0, -.4, 0); E.reach = 8
  E.softbox({ at: [-7, 10.5, 10.5], to: [0, -.6, 0], w: 4.2, h: 4.2, power: 1020, color: 0xfff3dc, angle: 34, blend: .3, near: 5, far: 34, bias: -.00025, map: E.shadow })
  E.bounce = [0xf2f0e4, .50]
  E.room = (d) => { const up = Math.max(0, d.y), dn = Math.max(0, -d.y), f = Math.max(0, d.z), h = 1 - Math.abs(d.y); return [.42 * up + .30 * h + .16 * f + .11 * dn, .48 * up + .33 * h + .16 * f + .15 * dn, .60 * up + .37 * h + .16 * f + .07 * dn] }
}
const cam = E.camera; cam.aspect = W / H; if (PH) { cam.fov = 34.9; cam.position.set(0, set === 'daisy' ? -1.0 : -1.5, 14); cam.lookAt(0, set === 'daisy' ? -.9 : -1.5, 0) } cam.updateMatrixWorld(); cam.updateProjectionMatrix(); cam.updateMatrixWorld()
const px = (v) => { const q = v.clone().project(cam); return [q.x * .5 + .5, .5 - q.y * .5] }
let tris = 0; const L = []; out.forEach((l, i) => { const m = new Mesh(); l.build(m); const g = m.geo(); tris += m.i.length / 3; const o = new THREE.Mesh(g, mat); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.layers.set(i % 30 + 1); o.userData.casts = l.half ? 'far' : 'set'; E.scene.add(o); l.id = i % 30 + 1; l.group = o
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
