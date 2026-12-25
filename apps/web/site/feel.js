// Small things you feel more than see: glints that follow the cursor, magnetic buttons, and letters that part like grass.
import { Sound } from './sound.js'
export const S = new Sound()
const $$ = (s, r = document) => [...r.querySelectorAll(s)]
const fine = matchMedia('(hover:hover) and (pointer:fine)').matches

export function feel({ blow, calm }) {
  // ---- sound switch
  const btns = $$('.snd'); btns.forEach((b) => b.addEventListener('click', () => S.set(!S.on))); S.subs.push((on) => btns.forEach((b) => { b.setAttribute('aria-pressed', on) })); S.emit(); S.wire()
  document.addEventListener('visibilitychange', () => { if (S.c) document.hidden ? S.c.suspend() : S.on && S.c.resume() })

  // ---- fast scrolling is wind
  let y0 = scrollY, t0 = performance.now()
  if (!calm) addEventListener('scroll', () => { const t = performance.now(), dt = Math.max(8, t - t0), v = (scrollY - y0) / dt; y0 = scrollY; t0 = t; if (dt < 200) blow(Math.max(-.12, Math.min(.12, v * .035))) }, { passive: true })

  if (calm) return

  // ---- light: every glossy surface knows where the cursor is
  const lit = $$('.btn,.gold'); let hot = null
  if (fine) document.addEventListener('pointermove', (e) => {
    const a = e.target.closest?.('.btn,.gold')
    if (hot && hot !== a) { if (hot.matches('.btn')) hot.style.translate = ''; }
    hot = a; if (!a) return; const r = a.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; a.style.setProperty('--mx', x.toFixed(0) + 'px'); a.style.setProperty('--my', y.toFixed(0) + 'px')
    if (a.matches('.btn')) a.style.translate = `${((x / r.width - .5) * 12).toFixed(1)}px ${((y / r.height - .5) * 9).toFixed(1)}px`
    if (a.matches('.gold')) { const d = a.querySelector('.roas dd').getBoundingClientRect(); a.style.setProperty('--gx', (e.clientX - d.left).toFixed(0) + 'px'); a.style.setProperty('--gy', (e.clientY - d.top).toFixed(0) + 'px') }
  }, { passive: true })
  document.documentElement.addEventListener('pointerleave', () => { if (hot) { hot.style.translate = ''; hot = null } }); lit.forEach((e) => e.classList.add('lit'))

  // ---- headings: words rise as they arrive
  if (fine) for (const h of $$('h2')) {
    if (h.closest('.beat') || h.offsetParent && h.getBoundingClientRect().top < innerHeight) continue; let i = 0
    for (const n of [...h.childNodes]) if (n.nodeType === 3) n.replaceWith(...n.textContent.split(/(\s+)/).filter(Boolean).map((w) => { if (!w.trim()) return ' '; const s = document.createElement('span'); s.className = 'w'; s.style.setProperty('--i', i++); s.textContent = w; return s }))
    h.classList.add('rise'); new IntersectionObserver((e, o) => { if (e.at(-1).isIntersecting) { h.classList.add('in'); o.disconnect() } }, { rootMargin: '0px 0px -12% 0px' }).observe(h)
  }

  // ---- letters part like grass around the cursor, then spring back
  const field = (h) => {
    const label = h.textContent.replace(/\s+/g, ' ').trim(), all = [], lines = [...h.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim()).map((n) => { const r = document.createRange(), t = n.textContent; return [n, [...t].map((c, i) => { r.setStart(n, i); r.setEnd(n, i + 1); return [c, r.getBoundingClientRect().left] })] })
    const fs = parseFloat(getComputedStyle(h).fontSize); h.setAttribute('aria-label', label); h.setAttribute('role', h.matches('p') ? 'text' : 'heading'); if (!h.matches('p')) h.setAttribute('aria-level', 1)
    for (const [n, cs] of lines) { const ln = document.createElement('span'); ln.className = 'ln'; ln.setAttribute('aria-hidden', 'true'); for (const [c] of cs) { if (c.trim()) { const s = document.createElement('span'); s.className = 'ch'; s.textContent = c; ln.append(s); all.push({ e: s, x: 0, y: 0, vx: 0, vy: 0 }) } else ln.append(' ') } n.replaceWith(ln)
      const ch = [...ln.children], want = cs.filter(([c]) => c.trim()).map((q) => q[1]); ch.forEach((s, i) => { const d = (want[i] - want[0]) - (s.getBoundingClientRect().left - ch[0].getBoundingClientRect().left); if (i && Math.abs(d) < fs * .2) s.style.marginLeft = (d / fs).toFixed(4) + 'em' }) } // keep the kerning
    h.classList.add('chars'); for (const n of ['animationend', 'animationcancel']) h.addEventListener(n, (e) => { if (e.target === all.at(-1).e) h.classList.add('grown') }) // once is lovely, every visit home is a refresh
    all.forEach((c, i) => c.e.style.setProperty('--i', i))
    let raf = 0, px = -1e4, py = 0, pv = 0
    const tick = () => { let busy = false; for (const c of all) { const cx = c.r.x, cy = c.r.y, dx = cx - px, dy = cy - py, R = fs * 1.15, d = Math.hypot(dx, dy); let fx = 0, fy = 0; if (d < R) { const k = (1 - d / R) ** 2; fx = dx / (d + 9) * k * fs * .28; fy = dy / (d + 9) * k * fs * .22 - k * fs * .05 } c.vx = (c.vx + (fx - c.x) * .16) * .80; c.vy = (c.vy + (fy - c.y) * .16) * .80; c.x += c.vx; c.y += c.vy; if (Math.abs(c.vx) + Math.abs(c.vy) + Math.abs(c.x) + Math.abs(c.y) > .06) busy = true; c.e.style.transform = `translate(${c.x.toFixed(2)}px,${c.y.toFixed(2)}px) rotate(${(c.x * 34 / fs * 2).toFixed(2)}deg)` } raf = busy ? requestAnimationFrame(tick) : 0 }
    const host = h.closest('section,footer'), box = () => { const o = h.getBoundingClientRect(); return o }
    const measure = () => { const o = box(); for (const c of all) { const r = c.e.getBoundingClientRect(); c.r = { x: r.left - o.left + r.width / 2 - c.x, y: r.top - o.top + r.height / 2 - c.y } } }; new ResizeObserver(measure).observe(h); setTimeout(measure, 1900)
    if (fine) { host.addEventListener('pointermove', (e) => { const o = box(); px = e.clientX - o.left; py = e.clientY - o.top; const near = px > -fs && px < o.width + fs && py > -fs && py < o.height + fs; if (near && !raf && all[0].r) raf = requestAnimationFrame(tick) }, { passive: true }); host.addEventListener('pointerleave', () => { px = -1e4 }) }
  }
  const late = document.querySelector('.last'); document.fonts.ready.then(() => { field(document.querySelector('h1')); field(late); new IntersectionObserver((e) => { if (e.at(-1).isIntersecting) late.classList.add('in') }, { threshold: .3 }).observe(late) })
}
