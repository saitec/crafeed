// The loader. The Crafeed mark is one ribbon folded into an arrow, so that is what runs here: the feed comes in along the top fold as ads,
// turns the corner, and leaves along the bottom fold as sales. Every file that arrives puts a real ad on the ribbon. When the page is
// ready the ribbon pulls itself in, what is left is the logo, the letters come out of its tip, and its shape opens the page.
(() => {
  const root = document.documentElement, calm = matchMedia('(prefers-reduced-motion: reduce)').matches
  let again = false; try { again = !!sessionStorage.getItem('crafeed-seen'); sessionStorage.setItem('crafeed-seen', 1) } catch {}
  const P = LOGO.map((d) => new Path2D(d)), [LOW, NOSE, TOP] = P, TYPE = P.slice(3), TAU = 6.2832, Q = Math.SQRT1_2
  const mix = (a, b, k) => a + (b - a) * k, clamp = (v) => Math.max(0, Math.min(1, v)), smooth = (k) => k * k * (3 - 2 * k), out = (k) => 1 - (1 - k) ** 4, back = (k) => 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2, inout = (k) => k < .5 ? 8 * k ** 4 : 1 - (-2 * k + 2) ** 4 / 2
  const rgb = (a, b, k, al = 1) => `rgba(${a.map((v, i) => mix(v, b[i], k) | 0)},${al})`, WHITE = [255, 255, 255], BLUE = [[26, 141, 255], [72, 164, 255], [20, 106, 191]]

  // ------------------------------------------------ the ribbon, in the logo's own units (219 tall). Also used on the story page
  const pics = [], cup = new Image(); cup.src = 'img/chai.webp'
  // while loading, everything is printed in one blue ink: only blues, greys and white until the meadow opens
  const inked = (im, w, h, fit) => { const c = document.createElement('canvas'), q = c.getContext('2d'); c.width = w; c.height = h; q.fillStyle = '#e6edf8'; q.fillRect(0, 0, w, h); const z = fit ? Math.min(w / im.naturalWidth, h / im.naturalHeight) * fit : Math.max(w / im.naturalWidth, h / im.naturalHeight), a = im.naturalWidth * z, b = im.naturalHeight * z; q.drawImage(im, (w - a) / 2, (h - b) / 2, a, b); q.globalCompositeOperation = 'color'; q.fillStyle = '#4d7fc9'; q.fillRect(0, 0, w, h); q.globalCompositeOperation = 'screen'; q.fillStyle = '#0c2458'; q.fillRect(0, 0, w, h); return c }
  // the loader itself runs on tiny copies, so it never holds up the first picture. big: the real ones, for the ribbon on the story page
  const load = (names, big) => names.forEach((n) => { let p = pics.find((p) => p.n === n); if (p && (p.big || !big)) return; const i = new Image(); if (!p) pics.push(p = { n, i, at: 0 }); p.big = big; i.onload = () => { p.i = i; p.ink = null; p.at ||= performance.now() }; i.src = `img/${big ? 'ad' : 't'}_${n}.webp` })
  const WIDE = 91.8, STEP = 104, INK = '#0e1440', SAID = ['Sold', 'Sold', 'chai', 'Sold', 'Back again', 'Sold', 'chai', 'Sold twice']
  const tile = (g, x, y, a, s, fn) => { g.save(); g.translate(x, y); g.rotate(a); g.scale(s, s); g.beginPath(); g.roundRect(-39, -44, 78, 88, 9); g.save(); g.shadowColor = '#04103a66'; g.shadowBlur = 14; g.shadowOffsetY = 5; g.fillStyle = '#fff'; g.fill(); g.restore(); g.clip(); fn(); g.restore() }
  // far: how much ribbon there is beyond the logo's own ends (0 = the logo). run: how far the feed has moved. white: 0 blue paper, 1 white. ink: how visible the cards are
  const ribbon = (g, { far = 900, run = 0, white = 0, ink = 1, now = 0, blue = false }) => {
    const e = far * Q, c = (i, k = 0) => rgb(BLUE[i].map((v) => Math.max(0, v + k)), WHITE.map((v) => v * [1, .94, .82][i]), white)
    const fade = (x0, y0, x1, y1, i) => { const G = g.createLinearGradient(x0, y0, x1, y1); G.addColorStop(0, c(i, 26)); G.addColorStop(.72, c(i)); G.addColorStop(1, c(i, -34 * (1 - white))); return G }
    // out along the bottom
    g.save(); g.beginPath(); g.moveTo(108.03, 111.48); g.lineTo(134.64, 138.09); g.bezierCurveTo(155.8, 159.25, 155.8, 193.55, 134.64, 214.71); g.lineTo(129.84 - e, 219.5 + e); g.lineTo(-e, 219.5 + e); g.closePath(); g.fillStyle = fade(60, 260, 128, 160, 1); g.fill(); g.clip()
    if (ink > .01) { g.globalAlpha = ink; const n0 = Math.floor(-run / STEP) - 1; for (let i = n0; ; i++) { const s = i * STEP + run % STEP + run - run % STEP; if (s > far + 260) break; if (s < -120) continue; const u = s - 26, id = ((i % SAID.length) + SAID.length) % SAID.length, word = SAID[id], x = 128 - u * Q, y = 156.4 + u * Q, pop = back(clamp((s + 60) / 120))
      tile(g, x, y, Math.PI / 4, .86 * pop, () => { const ch = word === 'chai'; g.fillStyle = ch ? (blue ? '#e6edf8' : '#ffe9c4') : '#fff'; g.fillRect(-40, -45, 80, 90); if (ch) { if (cup.naturalWidth) blue ? g.drawImage(cup.ink ||= inked(cup, 160, 180, .78), -40, -45, 80, 90) : g.drawImage(cup, -26, -35, 52, 67) } else { g.fillStyle = '#1a8dff'; g.beginPath(); g.arc(0, -12, 17, 0, TAU); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 5; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(-7.5, -11.5); g.lineTo(-2, -6); g.lineTo(8, -17); g.stroke(); g.fillStyle = INK; g.textAlign = 'center'; g.font = `600 ${word.length > 5 ? 14 : 21}px "Schibsted Grotesk",system-ui,sans-serif`; g.fillText(word, 0, 30) } }) } }
    g.restore()
    // in along the top
    g.save(); g.beginPath(); g.moveTo(172.96, 46.55); g.lineTo(108.03, 111.47); g.lineTo(-e, 3.45 - e); g.lineTo(129.83 - e, 3.45 - e); g.closePath(); g.fillStyle = fade(30, -30, 140, 79, 0); g.fill(); g.clip()
    if (ink > .01) { g.globalAlpha = ink; const s0 = ((run % STEP) + STEP) % STEP, k0 = Math.floor(run / STEP); for (let j = -1; j * STEP - s0 < far + 240; j++) { const s = j * STEP - s0 + 30, id = j + k0, x = 140.5 - 6 - s * Q, y = 79 - 6 - s * Q, L = pics.length, p = L && pics[((id * 3) % L + L) % L], ok = p && p.at, a = ok ? clamp((now - p.at) / 420) : 0
      tile(g, x, y, Math.PI / 4, .86, () => { g.fillStyle = ['#dfe7f3', '#c3d3ea', '#edf1f8', '#b4c6e2'][((id % 4) + 4) % 4]; g.fillRect(-40, -45, 80, 90); if (a) { const im = blue ? p.ink ||= inked(p.i, 156, 176) : p.i, w = im.naturalWidth || im.width, h = im.naturalHeight || im.height, z = Math.max(78 / w, 88 / h) * (1 + .25 * (1 - out(a))); g.globalAlpha = ink * a; g.drawImage(im, -w * z / 2, -h * z / 2, w * z, h * z); g.globalAlpha = ink } }) } }
    g.restore()
    // the corner: the back of the paper, in shade, with the light catching both folds
    const G = g.createLinearGradient(120, 60, 200, 170); G.addColorStop(0, c(2, -14 * (1 - white))); G.addColorStop(.55, c(2, 10)); G.addColorStop(1, c(2, -10)); g.save(); if (far > 1 || ink > .01) { g.shadowColor = `rgba(4,16,58,${.55 * Math.max(ink, clamp(far / 80))})`; g.shadowBlur = 16; g.shadowOffsetX = -5 } g.fillStyle = G; g.fill(NOSE); g.restore()
  }
  window.crafeedRibbon = { draw: ribbon, load }

  // ------------------------------------------------ loading
  const cv = document.createElement('canvas'), g = cv.getContext('2d')
  cv.id = 'loader'; cv.setAttribute('role', 'status'); cv.setAttribute('aria-label', 'Loading Crafeed'); document.body.append(cv); root.classList.add('loading')
  load(['g2', 'w2', 'c3', 'w1', 'c4', 'o1', 'p1', 'w4'])
  let readyAt = 0, W, H, D, t = 0, last = 0, real = 0, p = 0, ready = 0, fold = 0, open = 0, skip = 0, run = 0, speed = 0, gone = false
  const min = again ? .3 : 1.2, pace = again ? 1.6 : 1.3 // seconds of ribbon at the very least, and how briskly it folds
  const api = window.crafeedLoader = { step(share) { real = Math.min(1, real + share) }, ready() { real = 1; if (!ready) { ready = t + .001; readyAt = performance.now() } }, onopen: null }
  setTimeout(() => { if (!ready) root.classList.add('still'); api.ready() }, 12000) // never keep anyone waiting for a file that is not coming: open on the stills
  const stop = (e) => { if (!gone) e.preventDefault() }; for (const n of ['wheel', 'touchmove']) cv.addEventListener(n, stop, { passive: false })
  // every visit starts at the top: forget the old scroll spot and any #section left in the address, and hold the page there until the
  // loader has opened and the page has finished loading. The first touch, key or wheel after that ends the hold.
  let held = true; const home = () => { if (held && scrollY) scrollTo({ top: 0, behavior: 'instant' }) }, free = (e) => { if (gone && (!e || e.isTrusted)) held = false }
  try { history.scrollRestoration = 'manual'; window.crafeedView = location.hash.slice(1); if (location.hash) history.replaceState(history.state, '', location.pathname + location.search) } catch {}
  addEventListener('scroll', home, { passive: true }); for (const n of ['wheel', 'touchstart', 'pointerdown', 'keydown']) addEventListener(n, free, { passive: true, capture: true })
  const done = () => { home(); requestAnimationFrame(() => requestAnimationFrame(() => { home(); gone ? held = false : setTimeout(done, 100) })) }; if (document.readyState === 'complete') done(); else addEventListener('load', done)
  const hurry = () => { skip = 1 }; cv.addEventListener('pointerdown', hurry); addEventListener('keydown', hurry, { once: true })

  // everything left of a tall arrow edge whose tip is at x: the logo's own 45 degree corner, as big as the window
  const arrow = (x, fill) => { g.fillStyle = fill; g.beginPath(); g.moveTo(-9, -9); g.lineTo(x - H / 2 - 9, -9); g.lineTo(x - 26, H / 2 - 26); g.quadraticCurveTo(x, H / 2, x - 26, H / 2 + 26); g.lineTo(x - H / 2 - 9, H + 9); g.lineTo(-9, H + 9); g.fill() }

  function frame(now) {
    const late = ready && now - readyAt > 4500, dt = Math.min(late ? .3 : .09, (now - last) / 1000 || .016) * pace; last = now; t += dt
    if (innerWidth !== W || innerHeight !== H) { W = innerWidth; H = innerHeight; D = Math.min(2, devicePixelRatio || 1); cv.width = W * D; cv.height = H * D }
    p += (Math.max(real, Math.min(.16, t * .1)) - p) * (1 - Math.exp(-dt * (ready ? 7 : 4)))
    if (calm) { p = 1; fold = 1.9 } else if (!fold && ready && p > .985 && (t > min || skip)) fold = .001
    if (fold && !calm) fold = Math.min(1.9, fold + dt * (skip ? 1.9 : 1.12))
    if (!open && (calm ? ready : fold >= 1.9)) { open = .001; gone = true; cv.style.pointerEvents = 'none'; root.classList.remove('loading'); root.classList.add('landing'); api.onopen?.() }
    if (open) open = Math.min(1, open + dt / (calm ? .4 : 1.2))
    g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H); if (calm) g.globalAlpha = 1 - open
    const day = smooth(clamp(p * .75 + fold * .4)), sky = g.createLinearGradient(0, 0, 0, H); sky.addColorStop(0, rgb([9, 14, 52], [30, 98, 214], day)); sky.addColorStop(1, rgb([24, 32, 104], [104, 172, 255], day)); g.fillStyle = sky; g.fillRect(0, 0, W, H)
    const L = Math.min(W * .62, 540), k0 = L / 1265.63, lx = (W - L) / 2, ly = H * .48 - 110 * k0, big = Math.min(W * .46, H * .42) / 219, f = inout(clamp((fold - .55) / .62)), pull = inout(clamp(fold / .72))
    const k = mix(big, k0, f), x = mix(W * .52 - 100 * big, lx, f), y = mix(H * .5 - 111 * big, ly, f) // the mark, big in the middle, then in its place in the logo
    speed += ((fold ? 0 : 150 + 260 * clamp(p)) - speed) * (1 - Math.exp(-dt * (fold ? 3 : 2.4))); run += speed * dt
    if (f < 1) { const G = g.createRadialGradient(W * .52, H * .5, 0, W * .52, H * .5, 260 * big); G.addColorStop(0, `rgba(120,190,255,${.34 * (1 - f)})`); G.addColorStop(1, 'rgba(120,190,255,0)'); g.fillStyle = G; g.fillRect(0, 0, W, H) }
    if (open && !calm) { const X = (d) => mix(-80, W + H / 2 + 80, inout(clamp((open - d) / .74))); arrow(X(0), '#146abf'); arrow(X(.06), '#1a8dff'); arrow(X(.12), '#48a4ff'); arrow(X(.18), '#0e4b9d'); g.globalCompositeOperation = 'destination-out'; arrow(X(.24), '#000'); g.globalCompositeOperation = 'source-over' }
    if (!open || calm) {
      // letters leave from the tip, one behind the other
      if (fold > .9) { g.save(); g.translate(lx, ly); g.scale(k0, k0); g.beginPath(); g.rect(212, -40, 1100, 300); g.clip(); g.fillStyle = '#fff'; TYPE.forEach((d, i) => { const e = clamp((fold - 1.0 - i * .05) / .5); if (!e) return; g.save(); g.translate((1 - back(e)) * -(150 + i * 130), 0); g.globalAlpha *= clamp(e * 4); g.fill(d); g.restore() }); g.restore() }
      const kick = Math.sin(clamp((fold - .98) / .4) * Math.PI) * -16; g.save(); g.translate(x + kick * k, y); g.scale(k, k); ribbon(g, { far: (1 - pull) * (Math.hypot(W, H) / big), run, white: smooth(clamp((fold - .5) / .6)), ink: 1 - smooth(clamp((fold - .30) / .34)), now, blue: true }); g.restore()
    } else { const m = land(k0, lx, ly); if (m) { g.save(); g.globalAlpha *= m.a; g.translate(m.x, m.y); g.scale(m.k, m.k); ribbon(g, { far: 0, white: 1, ink: 0 }); g.fillStyle = '#fff'; TYPE.forEach((d) => g.fill(d)); g.restore() } }
    if (open < 1) requestAnimationFrame(frame); else { cv.remove(); root.classList.remove('landing') }
  }
  // the logo flies to the exact spot of the logo in the header
  const land = (k0, lx, ly) => { const b = document.querySelector('.brand img'), q = b && b.getBoundingClientRect(), e = inout(clamp((open - .02) / .7)), there = q && q.width && q.top > -20 && !document.querySelector('.top.solid')
    if (open >= .76 && there) { root.classList.remove('landing'); return null }
    return there ? { x: mix(lx, q.left, e), y: mix(ly, q.top, e), k: mix(k0, q.width / 1265.63, e), a: 1 } : { x: lx, y: ly, k: k0, a: 1 - clamp(open * 3) } }
  requestAnimationFrame(frame)
})()
