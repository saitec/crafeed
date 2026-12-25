// A few loose petals travel down the page with you. They land on the top edge of whatever is there,
// rest, and lift off again when the cursor or a fast scroll stirs the air.
export function drift({ calm, ledges, skip }) {
  if (calm) return { shower() {} }
  const cv = document.createElement('canvas'), g = cv.getContext('2d'); cv.id = 'drift'; cv.setAttribute('aria-hidden', 'true'); document.body.append(cv)
  const art = [0, 1, 3, 0, 1].map((n) => { const i = new Image(); i.src = `img/petal${n}.webp`; return i }), small = () => innerWidth < 760, R = Math.random, hand = matchMedia('(hover:none)').matches // on a phone the page scrolls on its own thread, so there they float in front of it and rest on nothing
  const drop = art.map((im) => { const c = document.createElement('canvas'); im.onload = () => { c.width = c.height = 128; const x = c.getContext('2d'); x.shadowColor = '#0e144030'; x.shadowBlur = 14; x.shadowOffsetY = 8; x.drawImage(im, 14, 12, 100, 100) }; if (im.complete && im.naturalWidth) im.onload(); return c })
  let ys = scrollY, W = 0, H = 0, D = 1, L = [], P = [], raf = 0, y0 = scrollY, gust = 0, last = 0, next = 0, mx = -1e4, my = 0, mv = 0
  const size = () => { if (innerWidth === W && innerHeight <= H) return; D = Math.min(2, devicePixelRatio || 1); W = innerWidth; H = innerHeight; cv.width = W * D; cv.height = H * D; cv.style.height = H + 'px'; look(); go() }
  // ledges in page coordinates, so petals stay put while you scroll
  const look = () => { L = hand ? [] : [...document.querySelectorAll(ledges)].map((e) => { const r = e.getBoundingClientRect(), q = parseFloat(getComputedStyle(e).borderTopLeftRadius) || 8; return { e, l: r.left + q, r: r.right - q, y: r.top + scrollY + (e.matches('.pack') ? 5 : 0) } }) }
  const bare = () => skip.some((s) => { const r = document.querySelector(s).getBoundingClientRect(); return r.top < H * .6 && r.bottom > H * .4 })
  const add = (x, y, o) => P.push({ x, y, vx: (R() - .5) * 30, vy: 40 + R() * 30, s: (small() ? 15 : 19) + R() * 13, a: R() * 6.3, va: (R() - .5) * 1.6, f: R() * 6.3, vf: 1.4 + R() * 2, im: drop[R() * drop.length | 0], rest: 0, k: 0, ...o })
  const lift = (p, fx, fy) => { p.rest = 0; p.free = 1.1; p.vx = fx; p.vy = fy; p.va = (R() - .5) * 7 }
  const frame = (t) => {
    const dt = Math.min(.04, (t - last) / 1000 || .016); last = t; const sy = scrollY, off = bare(); if (hand) { for (const p of P) p.y += (sy - ys) * .72; ys = sy } gust *= .94; mv *= .9
    if (!off && t > next && P.filter((p) => !p.rest && !p.free).length < (small() ? 3 : 5)) { next = t + 1100 + R() * 2200; add(R() * W, sy - 40) }
    g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H); let busy = !off
    P = P.filter((p) => p.y < sy + H * 1.6 && p.y > sy - H * 1.4 && p.x > -90 && p.x < W + 90)
    if (P.length > 46) P.splice(0, P.length - 46)
    for (const p of P) {
      const near = Math.hypot(p.x - mx, p.y - sy - my) < 70
      if (p.rest) {
        if (near && mv > 260) { lift(p, (p.x - mx) * 3 + (R() - .5) * 60, -130 - R() * 90) } else if (Math.abs(gust) > 34 && R() < .05) lift(p, (R() - .5) * 200, -80 - R() * 60)
      } else {
        if (p.free) p.free = Math.max(0, p.free - dt)
        p.f += p.vf * dt; p.a += p.va * dt; p.vx += (Math.sin(p.f * .8) * 46 - p.vx) * dt * 1.3 + (near && mv > 120 ? (p.x - mx) * dt * 22 : 0); p.vy += (52 + Math.cos(p.f) * 16 - p.vy) * dt * 1.6; const py = p.y; p.x += p.vx * dt; p.y += p.vy * dt
        if (!p.free && p.vy > 0) for (const l of L) if (p.x > l.l && p.x < l.r && py <= l.y && p.y > l.y && P.filter((q) => q.rest === l).length < 4) { p.rest = l; p.y = l.y; p.tilt = 1.35 + R() * .4; p.vx = p.vy = 0; break }
        busy = true
      }
      if (p.y < sy - 60 || p.y > sy + H + 60) continue
      if (p.im.width !== 128) continue
      p.k = Math.min(1, p.k + dt * 2.5); if (p.rest) p.a += (p.tilt - p.a) * .12
      const fold = p.rest ? .5 : .35 + .65 * Math.abs(Math.sin(p.f)); p.w = (p.w ?? fold) + (fold - (p.w ?? fold)) * .15
      g.save(); g.globalAlpha = p.k; g.translate(p.x, p.y - sy - (p.rest ? p.s * .16 : 0)); g.rotate(p.a); g.scale(p.w, 1); g.drawImage(p.im, -p.s * .64, -p.s * .62, p.s * 1.28, p.s * 1.28); g.restore()
    }
    cv.style.visibility = P.length ? '' : 'hidden'; raf = !document.hidden && (busy || P.some((p) => !p.rest)) ? requestAnimationFrame(frame) : 0
  }
  const go = () => { if (!raf && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(frame) } }
  addEventListener('scroll', () => { gust = scrollY - y0; y0 = scrollY; go() }, { passive: true }); addEventListener('resize', size); document.addEventListener('visibilitychange', go)
  let pt = 0; addEventListener('pointermove', (e) => { const t = performance.now(); mv = Math.max(mv, Math.hypot(e.clientX - mx, e.clientY - my) / Math.max(8, t - pt) * 1000); if (mx < -1e3) mv = 0; pt = t; mx = e.clientX; my = e.clientY; if (P.length) go() }, { passive: true })
  new ResizeObserver(look).observe(document.body); size(); go()
  return { shower() { for (let i = 0; i < 38; i++) add(R() * W, scrollY - 30 - R() * H * .7, { vy: 120 }); go() } }
}
