// Every machine on the page is a picture until you touch it. Then the painter (machines/workshop.js) puts a live canvas over that one,
// and when it has settled it costs nothing again. Nothing here runs on its own and nothing follows the scroll.
const KEEP = 6 // machines that stay warm. The oldest one goes back to being a picture, once you can't see it
const seats = new Map(), calm = matchMedia('(prefers-reduced-motion: reduce)'), root = document.documentElement
let shop = null, boot = null, Seat = null
const start = () => boot ??= import('./machines/workshop.js').then((m) => { shop = m.Workshop.shared; Seat = m.Seat; shop.calm = calm.matches; shop.setDark(root.dataset.theme === 'dark'); shop.boot() })
calm.addEventListener('change', () => { if (shop) shop.calm = calm.matches })

const seen = new IntersectionObserver((es) => { for (const e of es) { const s = seats.get(e.target); if (s) { s.visible = s.near = e.isIntersecting; shop.wake() } } })
const size = new ResizeObserver((es) => { for (const e of es) { const s = seats.get(e.target.parentNode); if (s && e.contentRect.width) { s.fit(e.contentRect.width); shop.wake() } } })
/** back to a picture */
const drop = (el) => { const s = seats.get(el); if (!s) return; seats.delete(el); shop.seats.delete(s); seen.unobserve(el); size.unobserve(el.firstElementChild); el.removeAttribute('data-live'); s.canvas.remove() }
/** gives a machine its canvas, or finds the one it has. Resolves to nothing when there is no WebGL */
export async function seat(el) {
  await start(); if (shop.broken) return null; const had = seats.get(el); if (had) { seats.delete(el); seats.set(el, had); return had }
  const box = el.firstElementChild, c = document.createElement('canvas'), s = new Seat(el.dataset.m, c, (on) => el.toggleAttribute('data-live', on))
  c.setAttribute('aria-hidden', 'true'); c.width = c.height = 8; box.append(c); s.rig.tell = (what) => el.dispatchEvent(new CustomEvent(what)); s.visible = s.near = true; s.fit(box.clientWidth); seats.set(el, s); shop.add(s); seen.observe(el); size.observe(box)
  for (const [old, o] of seats) { if (seats.size <= KEEP) break; if (!o.visible && !o.rig.awake) drop(old) }
  return s
}
export const wake = () => shop?.wake()
/** plays a machine once, as if someone had pressed it */
export const play = (el, set) => el && seat(el).then((s) => { if (!s) return; set?.(s.rig); s.rig.play(); s.dirty = true; shop.wake() })
/** the lamp went on or off: every live one goes back to its picture, which is already lit the right way */
export const relight = (keep) => { if (!shop) return; shop.setDark(root.dataset.theme === 'dark'); for (const el of [...seats.keys()]) if (el !== keep) drop(el); shop.wake() }

// ---- one set of listeners for the whole page
const HIT = 'button,a,.m', hitOf = (e) => e.target.closest?.(HIT), inside = (hit) => !hit || hit.hasAttribute('data-still') ? [] : hit.matches('.m') ? [hit] : [...hit.querySelectorAll('.m')].slice(0, 1)
let over = null, held = null
const light = (hit, on) => { for (const el of inside(hit)) seat(el).then((s) => { if (s) { s.rig.hover = on && over === hit; s.dirty = true; shop.wake() } }) }
const enter = (hit) => { if (hit === over) return; const was = over; over = hit; if (was) for (const el of inside(was)) { const s = seats.get(el); if (s) { s.rig.hover = false; shop.wake() } } if (hit) light(hit, true) }
const up = () => { if (!held) return; const h = held; held = null; for (const el of inside(h)) seat(el).then((s) => { if (s?.rig.held) { s.rig.release(); shop.wake() } }) }
addEventListener('pointerover', (e) => { if (e.pointerType === 'mouse') enter(hitOf(e)) }, { passive: true })
document.addEventListener('pointerleave', () => enter(null)); addEventListener('blur', up)
addEventListener('pointerdown', (e) => { if (e.button) return; const h = hitOf(e); if (!inside(h).length) return; held = h
  for (const el of inside(h)) { const r = el.firstElementChild.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height; seat(el).then((s) => { if (!s) return; s.rig.pointer = [s.origin[0] + x * s.span[0], s.origin[1] + y * s.span[1]]; if (held === h) s.rig.press(); else s.rig.play(); shop.wake() }) } }, { passive: true })
// some machines can be pulled as well as pressed: they get to hear where the finger goes
addEventListener('pointermove', (e) => { if (!held) return; for (const el of inside(held)) { const s = seats.get(el); if (!s?.rig.held || !s.rig.drag) continue; const r = el.firstElementChild.getBoundingClientRect(); s.rig.drag([s.origin[0] + (e.clientX - r.left) / r.width * s.span[0], s.origin[1] + (e.clientY - r.top) / r.height * s.span[1]], e.pointerType === 'touch'); shop.wake() } }, { passive: true })
addEventListener('pointerup', up, { passive: true }); addEventListener('pointercancel', () => { if (held) for (const el of inside(held)) seats.get(el)?.rig.cancel?.(); up() }, { passive: true })
addEventListener('click', (e) => { if (e.detail === 0) for (const el of inside(hitOf(e))) play(el, (r) => { r.pointer = null }) }) // a key has no down and up

// the painter arrives when the page has nothing better to do, so the first press answers at once
addEventListener('load', () => (window.requestIdleCallback ?? ((f) => setTimeout(f, 1200)))(() => navigator.connection?.saveData || start(), { timeout: 4000 }))
