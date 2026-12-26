// Gives every .m in the page its seat in the workshop: size, sight, hover, press, let go.
import { Seat, Workshop } from './machines/workshop.js'
import SHEETS from './machines/sheets.js'
const shop = Workshop.shared, wake = () => shop.wake(), seats = new Map(), calm = matchMedia('(prefers-reduced-motion: reduce)')
shop.calm = calm.matches; calm.addEventListener('change', () => { shop.calm = calm.matches })
export { shop }
export const seatOf = (el) => seats.get(el)
/** plays a machine once, as if someone had pressed it */
export const play = (el) => { const s = seats.get(el); if (s?.visible) { s.rig.play(); shop.played(s); wake() } }
const near = new IntersectionObserver((es) => { for (const e of es) seats.get(e.target).near = e.isIntersecting; wake() }, { rootMargin: '600px 0px' })
const seen = new IntersectionObserver((es) => { for (const e of es) { const s = seats.get(e.target); s.inView = e.isIntersecting; s.visible = s.inView && !s.off } wake() }, { rootMargin: '30px 0px' })
const size = new ResizeObserver((es) => { for (const e of es) { const s = seats.get(e.target.parentNode); if (e.contentRect.width) s.fit(e.contentRect.width) } wake() })
/** a machine nobody can see right now stops, whatever the scroll position says */
export const rest = (el, off) => { const s = seats.get(el); if (!s || s.off === off) return; s.off = off; s.visible = !!s.inView && !off; s.dirty = true; wake() }
export function wire(el) {
  if (SHEETS[el.dataset.m]?.fake) return
  const box = el.firstElementChild, s = new Seat(el.dataset.m, box.lastElementChild, !el.hasAttribute('data-quiet'), (on) => el.toggleAttribute('data-live', on)); seats.set(el, s); shop.add(s)
  size.observe(box); near.observe(el); seen.observe(el)
  // a picture inside a button listens to the whole button
  const hit = el.matches('button') ? el : el.closest('button,a,.look') ?? el
  const aim = (e) => { const r = box.getBoundingClientRect(); s.aim(e.clientX - r.left, e.clientY - r.top, r.width) }
  const up = () => { if (!s.rig.held) return; s.rig.release(); shop.played(s); wake() }
  hit.addEventListener('pointerenter', (e) => { if (e.pointerType !== 'touch') { s.rig.hover = true; wake() } })
  hit.addEventListener('pointermove', aim, { passive: true })
  hit.addEventListener('pointerleave', () => { s.rig.hover = false; s.dirty = true; up(); wake() })
  hit.addEventListener('pointerdown', (e) => { if (e.button === 0 && !s.off) { s.rig.press(); wake() } })
  hit.addEventListener('pointerup', up); hit.addEventListener('pointercancel', up)
  hit.addEventListener('focus', () => { if (hit.matches(':focus-visible')) { s.rig.hover = true; wake() } }); hit.addEventListener('blur', () => { s.rig.hover = false; s.dirty = true; wake() })
  hit.addEventListener('click', (e) => { if (e.detail === 0 && !s.off) { s.rig.play(); shop.played(s); wake() } })
  return s
}
