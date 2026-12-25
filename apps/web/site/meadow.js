// The scenes: which windows are awake, how big they are, how fast they run, and where the camera is. sets.js, dig.js, cards.js, flowers.js and moon.js paint them.
// The rules that keep scrolling calm: a canvas stays where it is on the page and is never moved by script; it is only resized in the same
// breath as it is redrawn, so it never shows empty; under it lies a still with the same framing; and everything is loaded before you get there.
import { GL } from './render.js'
const still = matchMedia('(prefers-reduced-motion: reduce)'), hand = matchMedia('(hover:none)'), lerp = (a, b, k) => a + (b - a) * k, clamp = (v, a, b) => Math.max(a, Math.min(b, v))
let gl = null
export const engine = () => { if (!gl) { gl = new GL(); gl.busy = () => moving() || opening(); gl.wanted = (name) => scenes.some((s) => s.near && s.textures.includes(name)); gl.onback = () => { for (const s of scenes) { s.loading = null; s.ready = false; if (s.near) s.start() } } } return gl }
// scrolling: is the page moving right now, and the wind it makes
let rolled = -1e4; export const moving = () => performance.now() - rolled < 140; addEventListener('scroll', () => { rolled = performance.now() }, { passive: true })
// The first picture gets the line to itself. Nothing else is fetched until letGo, and while the loader wipes away nothing heavy happens
let hold = true, wipe = 0; const opening = () => performance.now() < wipe
export const letGo = () => { hold = false; for (const s of scenes) if (s.near) { s.start(); s.under() } }, opened = () => { wipe = performance.now() + 1400 }
let air = 0; export const wind = () => air; export const blow = (v) => { air = clamp(air + v, -1, 1) }
// a phone that tells us how it is held moves the camera too. It is measured against how you usually hold it, so there is no wrong way
const tilt = { x: 0, y: 0, a: null, b: null }
addEventListener('deviceorientation', (e) => { if (e.gamma === null || still.matches) return; const flat = Math.abs(e.beta) > 80 ? .3 : 1; tilt.a = lerp(tilt.a ?? e.gamma, e.gamma, .02); tilt.b = lerp(tilt.b ?? e.beta, e.beta, .02); tilt.x = lerp(tilt.x, clamp((e.gamma - tilt.a) / 16 * flat, -1, 1), .2); tilt.y = lerp(tilt.y, clamp((e.beta - tilt.b) / 16, -1, 1), .2) }, { passive: true })

// One picture window on the page: its size, its pointer or finger, its camera, when it is near and when it is seen.
// size, blit and free are for a scene that is taller than any one canvas (the dig) and lays its picture down in tiles.
export class Scene {
  constructor(el, { paint, textures = [], progs = [], size, blit, free, behind }) {
    Object.assign(this, { el, paint, textures, progs, size, blit, free, behind, t: 0, off: 0, dt: 0, fresh: true, key: el.id, G: engine() }); if (!blit) { this.c = el.querySelector('canvas') || el.appendChild(document.createElement('canvas')); this.x2 = this.c.getContext('2d') }
    const p = this.ptr = { x: 0, y: 0, vx: 0, vy: 0, on: false }, host = this.host = el.closest('section,footer') || el; this.cam = { x: 0, y: 0 }; this.lamp = { x: 0, y: 0, k: 0, held: 0 }; for (const q of progs) this.G.begin(...q)
    const move = (X, Y) => { const r = this.box(), x = X - r.left, y = Y - r.top, now = performance.now(), dt = Math.max(8, now - (this.pt || 0)); if (dt < 120 && p.on) { p.vx = lerp(p.vx, (x - p.x) / dt * 1000, .5); p.vy = lerp(p.vy, (y - p.y) / dt * 1000, .5) } this.pt = now; p.x = x; p.y = y; p.on = true; clearTimeout(this.gone) }
    host.addEventListener('pointermove', (e) => { if (e.pointerType !== 'touch') move(e.clientX, e.clientY) }, { passive: true }); host.addEventListener('pointerleave', (e) => { if (e.pointerType !== 'touch') p.on = false })
    // a finger keeps its lamp while it scrolls, and leaves it burning for a moment after
    for (const n of ['touchstart', 'touchmove']) host.addEventListener(n, (e) => move(e.touches[0].clientX, e.touches[0].clientY), { passive: true }); for (const n of ['touchend', 'touchcancel']) host.addEventListener(n, () => { clearTimeout(this.gone); this.gone = setTimeout(() => { p.on = false }, 900) }, { passive: true })
    const watch = (rootMargin, f) => new IntersectionObserver((s) => f(s.at(-1).isIntersecting), { rootMargin }).observe(el)
    watch('140% 0px', (on) => { this.near = on; if (on) { if (!hold) { this.start(); this.under() } wake() } }); watch('0px', (on) => { this.seen = on; if (on) wake(); else this.fresh = true })
    watch('320% 0px', (on) => { if (on || !this.live) return; this.live = false; this.el.classList.remove('is-live', 'late'); this.free ? this.free() : (this.c.width = this.c.height = 0) }) // far away: give the memory back
    scenes.push(this); new ResizeObserver(() => this.resize()).observe(el); this.resize()
  }
  box() { const r = this.el.getBoundingClientRect(); return { left: r.left, top: r.top + this.off } }
  under() { this.el.classList.remove('later') } // fetch the still that lies under the canvas
  start() { return this.loading ||= Promise.all([...this.textures.map((n) => this.G.load(n)), this.G.built(this.progs.map((q) => q[0]))]).then(() => { this.ready = true; wake() }) }
  resize() { const [w, h] = this.size ? this.size() : [this.el.clientWidth, this.el.clientHeight]; if (!w || (w === this.w && h === this.h)) return; this.w = w; this.h = h; this.fit(); wake() }
  fit() { if (!this.w) return; const q = this.G.level; this.dpr = Math.min(devicePixelRatio || 1, [1, 1.4, 2, 2][q], Math.sqrt([.9e6, 1.4e6, 2.2e6, 3.8e6][q] / (this.w * this.h))) * this.G.res; if (this.grid) this.dpr = Math.floor(this.grid * this.dpr) / this.grid; this.dirty = true } // grid: a tile is a whole number of pixels tall
  frame(dt, dry) {
    this.t += dt; const { G, w, h, t, ptr: p, cam, lamp: L } = this, calm = still.matches, new_ = this.fresh, e = new_ ? 1 : 1 - Math.exp(-dt * 6), touch = hand.matches; p.vx *= .92; p.vy *= .92
    // the camera: scrolling lifts it, a cursor, a finger or the phone itself moves it, and left alone it drifts like someone holding it
    const r = this.host.getBoundingClientRect(), up = clamp((r.top + r.height / 2 - innerHeight / 2) / innerHeight, -1, 1), k = p.on ? 1 : 0, cx = clamp((p.on && !touch ? (p.x / w - .5) * 1.5 : p.on ? (p.x / w - .5) : 0) + tilt.x + Math.sin(t * .42) * (touch ? .55 : .28), -1.2, 1.2), cy = clamp(up * (touch ? .6 : .9) + (p.on && !touch ? (p.y / h - .5) * .5 : 0) + tilt.y * .7 + Math.sin(t * .31 + 1) * .12, -1.2, 1.2)
    if (calm) { cam.x = cam.y = 0 } else { cam.x += (cx - cam.x) * (new_ ? 1 : 1 - Math.exp(-dt * 3.2)); cam.y += (cy - cam.y) * (new_ ? 1 : 1 - Math.exp(-dt * (touch ? 3 : 5))) }
    // the lamp: yours when you are here, and a slow wander of its own when nobody holds it
    const lx = k ? p.x : w * (.5 + .40 * Math.sin(t * .37 + 1)), ly = k ? p.y : clamp(innerHeight * .5 - this.box().top, h * .25, h * .75) + h * .16 * Math.sin(t * .53), f = new_ ? 1 : 1 - Math.exp(-dt * (k ? 8 : 1.8)); L.x += (lx - L.x) * f; L.y += (ly - L.y) * f; L.k = calm ? 0 : L.k + ((k ? 1 : touch ? .75 : .35) - L.k) * e; L.held = lerp(L.held, k, e); this.fresh = false
    const W = Math.round(w * this.dpr), H = Math.round(h * this.dpr); this.px = [W, H]
    // a scene taller than the screen, or half scrolled away, only draws what can be seen and a good margin around it
    let a = 0, b = H; if (this.live && !this.blit && !dry && !this.dirty && this.c.width === W && this.c.height === H) { const top = this.el.getBoundingClientRect().top, more = innerHeight * .3; a = clamp(Math.floor((-top - more) * this.dpr), 0, H); b = clamp(Math.ceil((innerHeight - top + more) * this.dpr), 0, H); if (b - a < 8) return }
    G.open(W, H, a, b); let ok; try { ok = this.paint(G, this, dt) } catch (err) { console.warn('Meadow: showing the still instead.', err); this.dead = true; this.host.classList.add('flat'); this.el.classList.remove('is-live'); return }
    if (ok === false || G.g.isContextLost()) return; this.dirty = false; if (dry) return
    if (this.blit) this.blit(G); else { const c = this.c; if (c.width !== W || c.height !== H) { c.width = W; c.height = H } else this.x2.clearRect(0, a, W, b - a); this.x2.drawImage(G.canvas, 0, a, W, b - a, 0, a, W, b - a) }
    if (!this.live) { this.live = true; this.el.classList.toggle('late', !!this.seen); this.el.classList.add('is-live') } // only a picture you are already looking at fades in
  }
}
export const scenes = []; let raf = 0, last = 0, turn = 0
const able = (s) => s.ready && s.w && !s.dead
// While the loader runs: draw every scene of this page once, so the graphics card has met them all, and start at a sharpness with room to spare.
export async function warm(list, later) { if (!gl || still.matches) return; const g = gl.g, px = new Uint8Array(4), wait = () => g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px); for (const [i, s] of list.entries()) { if (!able(s)) continue; s.frame(.016, !s.near); wait(); if (!later && !i && !gl.locked && gl.level) { const t = performance.now(); s.frame(.016); s.frame(.016); wait(); gl.bench = (performance.now() - t) / 2; const to = gl.bench > 26 ? 0 : gl.bench > 13 ? 1 : gl.level; if (to < gl.level) { gl.level = gl.best = to; refit() } } await new Promise((ok) => setTimeout(ok, 0)) } }
// The rest of the page, in the order you will reach it: fetched two at a time, and drawn once each while the page stands still, so the graphics card
// has met every set before you do. One that is about to be seen does not wait.
export async function follow(list) {
  const calmly = async (s) => { for (const t = performance.now(); (moving() || opening()) && performance.now() - t < (s.near ? 500 : 6000);) await new Promise((ok) => setTimeout(ok, 120)) }
  for (const [i, s] of list.entries()) { s.under(); list[i + 1]?.start(); await s.start(); await calmly(s); if (!s.live) await warm([s], true) }
}
// a page has just been swapped in: have its first picture ready before anyone sees it
export const ahead = () => { for (const s of scenes) { s.resize(); if (!able(s) || !s.el.clientWidth) continue; const r = s.el.getBoundingClientRect(); if (r.top < innerHeight && r.bottom > 0) { s.fresh = true; s.frame(0) } } }
export const refit = () => { for (const s of scenes) s.fit() }
// Keep it smooth: draw a little softer before dropping frames, and only change that while the page is standing still. If softer is no faster the phone is holding the clock (low power mode), so go back to sharp.
let slow = 0, frames = 0, from = 0
const pace = (ms) => { gl.ms = ms; if (gl.locked || gl.capped) return; if (ms > 21.5) { if (gl.res > .72) { from ||= ms; gl.res -= .1; refit() } else if (ms > from * .85) { gl.capped = true; gl.res = 1; refit() } else if (gl.level > 1) { gl.level--; gl.res = 1; from = 0; refit() } } }
function loop(now) {
  if (now - last < 10.5 && last <= now) { raf = requestAnimationFrame(loop); return } // a 120 Hz screen: every other turn is plenty, and half the battery
  if (gl && now - last < 250) { slow += now - last; if (++frames >= 45 && !moving()) { pace(slow / frames); slow = frames = 0 } }
  const dt = Math.min(.05, (now - last) / 1000 || .016); last = now; raf = 0; if (document.documentElement.classList.contains('loading') || gl?.lost) return; air *= Math.exp(-dt * 3.2)
  const on = scenes.filter((s) => s.seen && able(s)), next = scenes.find((s) => s.near && !s.seen && !s.live && able(s)); for (const s of on) s.dt += dt
  if (still.matches) { for (const s of on) if (s.dirty) s.frame(0) } else if (on.length) { const n = hand.matches || gl.ms > 15 ? [on[turn++ % on.length], ...on.filter((s) => !s.live || s.behind?.())] : on; for (const s of new Set(n)) { s.frame(Math.min(.1, s.dt)); s.dt = 0 } } // two pictures in view on a phone take turns, unless one of them has to move on
  if (next) next.frame(0) // the one you are about to reach
  if ((on.length || next) && !document.hidden) raf = requestAnimationFrame(loop)
}
export function wake() { if (!raf && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(loop) } }
document.addEventListener('visibilitychange', wake)
