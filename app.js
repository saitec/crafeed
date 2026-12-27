// Starts everything. Pages are .view elements switched by the address hash; every machine is a .m element (machine.js).
import { play, relight, seat, wake } from './machine.js'
import { Sound } from './sound.js'
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], root = document.documentElement, calm = matchMedia('(prefers-reduced-motion: reduce)')
const press = (list, on) => list.forEach((b) => b.setAttribute('aria-pressed', b === on))
const show = (list, on) => list.forEach((e) => { e.hidden = e !== on })
/** a picture that waits in data-src until it is needed */
const fetchPic = (i) => { if (i?.dataset.src) { i.src = i.dataset.src; i.removeAttribute('data-src') } return i }
/** a row of choices: f(index, was) runs when another one is picked */
const choice = (list, f) => { let at = 0; const go = (i) => { if (i === at) return; const was = at; at = i; press(list, list[i]); f(i, was) }; list.forEach((b, i) => b.addEventListener('click', () => go(i))); return { go, next: () => go((at + 1) % list.length) } }

// ---- the lights, and the sound with them: lights on, the buttons click. Lights off, all quiet. Until somebody presses it, the device decides
{ const dusk = matchMedia('(prefers-color-scheme: dark)'), lights = $('#lights'), sound = new Sound(), saved = () => { try { return localStorage.getItem('crafeed-lights') } catch { return null } }
  const paint = () => { const dark = root.dataset.theme === 'dark'; $('meta[name=theme-color]').content = dark ? '#141317' : '#faf9fb'; lights.setAttribute('aria-pressed', !dark); sound.set(!dark); relight() }
  const turnTo = async (dark) => {
    // the other pictures are fetched and unpacked first, so nothing blinks. Half a second is as long as anybody waits
    const soon = $$(`.m img.${dark ? 'dusk' : 'day'}`).filter((i) => { const r = i.closest('.m').getBoundingClientRect(); return r.width && r.bottom > -200 && r.top < innerHeight + 200 })
    await Promise.race([Promise.all(soon.map((i) => { i.loading = 'eager'; return i.decode().catch(() => {}) })), new Promise((r) => setTimeout(r, 500))])
    root.classList.add('dimming'); root.dataset.theme = dark ? 'dark' : 'light'; paint(); setTimeout(() => root.classList.remove('dimming'), 420)
  }
  paint(); sound.wire(); dusk.addEventListener('change', () => { if (!saved()) turnTo(dusk.matches) })
  lights.addEventListener('click', () => { const dark = root.dataset.theme !== 'dark'; try { localStorage.setItem('crafeed-lights', dark ? 'off' : 'on') } catch {} turnTo(dark) }) }

// ---- pages
const views = $$('.view'), burger = $('#burger'), menu = (on) => { root.classList.toggle('menu', on); burger.setAttribute('aria-expanded', on) }
history.scrollRestoration = 'manual'
const OLD = { story: 'how', results: 'work', look: 'layers', stack: 'layers' }, place = {} // where you were on each page, for the back button
let here = 'home', back = false, fresh = false
function swap(first) {
  let id = decodeURIComponent(location.hash.slice(1)) || 'home'; id = OLD[id] ?? id; const view = views.find((v) => v.dataset.view === id), mark = !view && document.getElementById(id), page = view ?? mark?.closest('.view')
  menu(false); if (!view && !mark) return
  if (page && page.dataset.view !== here) { show(views, page); here = page.dataset.view; }
  document.title = here === 'home' ? 'Crafeed' : `${page?.dataset.title ?? $(`[data-view="${here}"]`).dataset.title} | Crafeed`
  $$('#nav a').forEach((a) => { const on = a.hash === '#' + here || (a.hash === '#work' && $(`[data-view="${here}"] .tale`)); on ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current') })
  if (view) scrollTo({ top: back ? place[id] ?? 0 : 0, behavior: 'instant' }); else if (!first || id !== 'contact') mark.scrollIntoView({ behavior: first || calm.matches ? 'instant' : 'smooth' })
  if (view && !first) $('#main').focus({ preventScroll: true })
  back = false
}
// From one page to the next: a sheet rises over the old page, the mark rides along its line while the pictures of the new one arrive, and the sheet leaves upwards.
// Only transforms move, so the graphics card does all of it
const veil = $('#veil'), [tint, sheet, ride] = veil.children, soft = 'cubic-bezier(.7, 0, .2, 1)', nap = (ms) => new Promise((r) => setTimeout(r, ms))
const glide = (el, frames, duration, delay = 0, easing = soft) => el.animate(frames, { duration, delay, easing, fill: 'both' }), Y = (a, b) => [{ transform: `translate3d(0, ${a}, 0)` }, { transform: `translate3d(0, ${b}, 0)` }]
/** everything you are about to see is there. Nobody waits longer than a second for it */
const ready = () => Promise.race([Promise.all([document.fonts.ready, ...$$('img').filter((i) => { const r = i.getBoundingClientRect(); return r.width && r.bottom > 0 && r.top < innerHeight }).map((i) => { i.loading = 'eager'; return i.decode().catch(() => {}) })]), nap(1000)])
const rideOn = (ms) => { for (const a of ride.getAnimations({ subtree: true })) a.cancel(); ride.style.opacity = 1; ride.firstElementChild.animate([{ transform: 'translateX(-110px) rotate(-7deg)' }, { transform: 'translateX(0) rotate(5deg)', offset: .55 }, { transform: 'translateX(110px) rotate(0)' }], { duration: ms, easing: 'cubic-bezier(.45, 0, .2, 1)', fill: 'both' }); ride.lastElementChild.animate([{ transform: 'scaleX(0)' }, { transform: 'scaleX(1)' }], { duration: ms, easing: 'cubic-bezier(.45, 0, .2, 1)', fill: 'both' }) }
const leave = async () => {
  const view = views.find((v) => !v.hidden); glide(ride, [{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateY(-60px)' }], 260); glide(sheet, Y('0', '-136%'), 660); glide(tint, Y('0', '-118%'), 660)
  await view.animate([{ transform: 'translate3d(0, 9vh, 0)' }, { transform: 'none' }], { duration: 860, easing: 'cubic-bezier(.16, 1, .3, 1)' }).finished.catch(() => {})
}
let turning = null, again = false
async function turn() {
  if (turning) { again = true; return } turning = true; veil.classList.add('on'); const old = views.find((v) => !v.hidden)
  try {
    glide(tint, Y('118%', '0'), 500); old.animate([{ transform: 'none' }, { transform: 'translate3d(0, -7vh, 0)' }], { duration: 540, easing: soft }); ride.style.opacity = 0; setTimeout(() => { rideOn(620); glide(ride, [{ opacity: 0, transform: 'translateY(70px)' }, { opacity: 1, transform: 'none' }], 320, 0, 'cubic-bezier(.16, 1, .3, 1)') }, 260)
    await glide(sheet, Y('136%', '0'), 500).finished; do { again = false; swap(); await Promise.all([ready(), nap(300)]) } while (again); await leave()
  } finally { veil.classList.remove('on'); turning = null; if (again) { again = false; go() } }
}
const pageOf = () => { let id = decodeURIComponent(location.hash.slice(1)) || 'home'; id = OLD[id] ?? id; return (views.find((v) => v.dataset.view === id) ?? document.getElementById(id)?.closest('.view'))?.dataset.view }
function go() { const to = pageOf(); if (turning || (to && to !== here && !calm.matches)) turn(); else swap() }
addEventListener('popstate', () => { back = !fresh; fresh = false })
addEventListener('click', (e) => {
  const a = e.target.closest?.('a[href^="#"]'); if (!a) { if (root.classList.contains('menu') && !e.target.closest('header')) menu(false); return }
  place[here] = scrollY; fresh = true
  if (a.dataset.pick) { const r = document.getElementById(a.dataset.pick); r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })) }
  if (a.dataset.to) { const t = a.dataset.to; setTimeout(() => document.getElementById(t)?.scrollIntoView({ behavior: 'instant' }), 60) }
  if (a.hash === location.hash) { e.preventDefault(); fresh = false; go() }
})
addEventListener('hashchange', () => go()); burger.addEventListener('click', () => menu(!root.classList.contains('menu'))); addEventListener('keydown', (e) => { if (e.key === 'Escape') menu(false) })
swap(true)
// the first time, the same sheet is already there
{ const open = () => root.classList.remove('wait'); if (calm.matches) open(); else { turning = true; veil.classList.add('on'); rideOn(640); Promise.all([ready(), nap(560)]).then(() => { open(); return leave() }).finally(() => { veil.classList.remove('on'); turning = null; if (again) { again = false; go() } }) } }

// ---- from one part of the page to the next: each part glides into its place once, the first time you get there
if (!calm.matches) { const io = new IntersectionObserver((es) => { let i = 0; for (const e of es) if (e.isIntersecting) { const el = e.target; io.unobserve(el); el.style.transitionDelay = `${Math.min(i++, 3) * 80}ms`; el.classList.add('here'); setTimeout(() => { el.classList.remove('rise', 'here'); el.style.transitionDelay = '' }, 1400) } }, { rootMargin: '0px 0px -7% 0px' })
  for (const el of $$('.view > section:not(:first-child) > *, .view > section:not(:first-child) > .words > *, .contact form > *')) { if (el.matches('.words')) continue; el.classList.add('rise'); io.observe(el) } }

// ---- the feed pays out. Every like brings the next customer's result
{ const all = $$('#paid a'), feed = $('.ad .m'); let n = 0; const next = () => { n = (n + 1) % all.length; show(all, all[n]) }
  feed.addEventListener('like', next); feed.addEventListener('click', () => seat(feed).then((s) => { if (!s) next() }))   // without WebGL a press on the picture still brings one
  feed.addEventListener('keydown', (e) => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); seat(feed).then((s) => { if (!s) return; s.rig.roll(d); s.dirty = true; wake() }) } })
  // one button at a time: the one in the header waits until the big one has gone
  new IntersectionObserver((e) => document.documentElement.classList.toggle('atop', e.at(-1).isIntersecting), { rootMargin: '-72px 0px 0px' }).observe($('#hi')) }

// ---- the last word of the headline types itself. It waits while nobody can see it, and stands still for people who asked for less motion
{ const el = $('#types'), words = el.dataset.words.split(' '); let w = 0, n = words[0].length, back = false, t = 0, on = false
  const step = () => { t = 0; if (!on || document.hidden || calm.matches) return; let wait = 55
    if (!back && n === words[w].length) { back = true; wait = 1900 } else if (back && !n) { back = false; w = (w + 1) % words.length; wait = 260 } else { n += back ? -1 : 1; wait = back ? 45 : 85 + Math.random() * 60; if (!back && n === words[w].length) wait = 0 }
    el.textContent = words[w].slice(0, n) || '\u200b'; t = setTimeout(step, wait) }
  const go = () => { clearTimeout(t); if (calm.matches) { n = words[w].length; back = false; el.textContent = words[w] } t = setTimeout(step, 1200) }
  new IntersectionObserver((e) => { on = e.at(-1).isIntersecting; if (on) go() }).observe(el); document.addEventListener('visibilitychange', go); calm.addEventListener('change', go) }

// ---- the first hello: point at the button and it grows into a box for your email. It writes the mail, you send it
{ const form = $('#hi'), pill = $('.grow', form), open = $('#hi-open'), mail = $('#hi-mail'), send = $('#hi-send'), msg = $('#hi-msg'); let t = 0
  const set = (on) => { clearTimeout(t); if (!on && (mail.value || pill.contains(document.activeElement))) return; pill.classList.toggle('open', on); open.setAttribute('aria-expanded', on); open.tabIndex = on ? -1 : 0; mail.tabIndex = send.tabIndex = on ? 0 : -1 }
  pill.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') set(true) }); pill.addEventListener('pointerleave', () => { clearTimeout(t); t = setTimeout(set, 500, false) }); pill.addEventListener('focusout', () => { clearTimeout(t); t = setTimeout(() => { if (!pill.matches(':hover')) set(false) }, 300) })
  const write = () => { set(true); mail.focus({ preventScroll: true }) }; open.addEventListener('click', write); pill.addEventListener('click', (e) => { if (e.target === pill) write() }); mail.addEventListener('input', () => { pill.classList.remove('bad'); msg.textContent = '' })
  form.addEventListener('submit', (e) => { e.preventDefault(); const to = mail.value.trim()
    if (!/^\S+@\S+\.\S+$/.test(to)) { pill.classList.remove('bad'); void pill.offsetWidth; pill.classList.add('bad'); write(); msg.textContent = to ? 'That email looks a bit off. Try again?' : 'Pop your email in first.'; return }
    const a = document.createElement('a'); a.href = `mailto:hello@crafeed.com?subject=${encodeURIComponent('Chai and a chat')}&body=${encodeURIComponent(`Hi Crafeed,\n\nLet's grab chai. Write to me at ${to}.`)}`; a.textContent = 'Open it'; msg.replaceChildren('All written. ', a, ' and hit send.'); a.focus({ preventScroll: true }); a.click() }) }

// ---- creative, strategy, sales, on one shaft. Press one and it knocks a bead into the next, and that one goes too
{ const line = $('#train .line'), P = $$('.part .m', line), beads = $$('.bead', line); let busy = false
  const x = (el) => { const r = el.getBoundingClientRect(), o = line.getBoundingClientRect(); return [r.left - o.left, r.right - o.left] }
  const place = () => beads.forEach((b, i) => { b.style.left = `${(x(P[i])[1] + x(P[i + 1])[0]) / 2}px` })
  const knock = (i, way) => { const b = beads[way > 0 ? i : i - 1], next = P[i + way]; if (!b || !next) return
    const w = b.offsetWidth / 2, mid = parseFloat(b.style.left), far = way > 0 ? x(next)[0] - w - mid : x(next)[1] + w - mid
    b.animate([{ transform: 'none', easing: 'cubic-bezier(.4, 0, 1, .7)' }, { transform: `translateX(${far}px)`, offset: .3, easing: 'cubic-bezier(.1, .7, .2, 1)' }, { transform: `translateX(${-far * .16}px)`, offset: .72, easing: 'ease-in-out' }, { transform: 'none' }], 760)
    setTimeout(() => { play(next); setTimeout(() => knock(i + way, way), 420) }, 200) }
  P.forEach((m, i) => m.addEventListener('click', () => { if (calm.matches || busy) return; busy = true; setTimeout(() => { busy = false }, 1700); setTimeout(() => { knock(i, 1); knock(i, -1) }, 120) }))
  new ResizeObserver(place).observe(line); place() }

// ---- choices with an answer under them
{ const p = $$('#do .tell > p'); choice($$('.tool'), (i) => show(p, p[i])) }
{ const mac = $('.mac'), slides = $$('.slide'), tales = $$('.story .tell > div')
  const c = choice($$('.story .pick button'), (i) => { fetchPic($('img', slides[i])); mac.classList.add('swap'); setTimeout(() => { show(slides, slides[i]); show(tales, tales[i]); mac.classList.remove('swap') }, calm.matches ? 0 : 170) })
  $('.m', mac).addEventListener('click', c.next); $$('.story .pick button').forEach((b) => b.addEventListener('click', () => play($('.m', mac)))) }
{ const q = $$('.talk > div'); choice($$('.founders .pick button'), (i) => show(q, q[i])) }
{ const b = $$('.ads .pick button'), li = $$('.ads .grid li'), named = b.slice(1, -1).map((x) => x.dataset.brand); choice(b, (i) => li.forEach((l) => { l.hidden = i > 0 && (i === b.length - 1 ? named.includes(l.dataset.of) : l.dataset.of !== b[i].dataset.brand) })) }
for (const r of $$('.reel')) { const im = $$('img', r); let n = 0; new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { o.disconnect(); fetchPic(im[1]).loading = 'eager' } }, { rootMargin: '250% 0px' }).observe(r); r.addEventListener('click', () => { const was = im[n]; n = (n + 1) % im.length; fetchPic(im[n]); fetchPic(im[(n + 1) % im.length]); im.forEach((i) => { i.classList.toggle('off', i === was); i.classList.toggle('on', i === im[n]) }) }) }
{ const b = $$('.bet'), call = $('.call'); for (const x of b) x.addEventListener('click', () => { press(b, x); call.innerHTML = x.dataset.call }) }
for (const d of $$('.ask details')) d.addEventListener('toggle', () => { if (d.open) for (const o of $$('details', d.parentNode)) if (o !== d) o.open = false })

// ---- the table. Drag one, throw it, and it slides into the others. It only runs while something is sliding
{ const table = $('#table'), T = $$('.spot > .m', table).map((el) => ({ el, x: 0, y: 0, vx: 0, vy: 0, home: false })); let raf = 0, last = 0, hold = null
  const measure = () => { const W = table.clientWidth, H = table.clientHeight; for (const t of T) { const s = t.el.parentNode; t.w = t.el.offsetWidth; t.h = t.el.offsetHeight; t.l = s.offsetLeft + t.el.offsetLeft; t.t = s.offsetTop + t.el.offsetTop; t.lo = [-t.l, -t.t]; t.hi = [W - t.l - t.w, H - t.t - t.h] } }
  const paint = (t) => { t.el.style.transform = t.x || t.y ? `translate3d(${t.x.toFixed(1)}px,${t.y.toFixed(1)}px,0)` : '' }
  const step = (h) => {
    let busy = !!hold
    for (const t of T) { if (t === hold) continue
      if (t.home) { t.vx += (-t.x * 90 - t.vx * 15) * h; t.vy += (-t.y * 90 - t.vy * 15) * h } else { const f = Math.exp(-3.2 * h); t.vx *= f; t.vy *= f }
      if (Math.hypot(t.vx, t.vy) < 5 && (!t.home || Math.hypot(t.x, t.y) < .5)) { t.vx = t.vy = 0; if (t.home) t.x = t.y = 0; t.home = false; continue }
      busy = true; t.x += t.vx * h; t.y += t.vy * h; if (t.home) continue
      if (t.x < t.lo[0]) { t.x = t.lo[0]; t.vx *= -.55 } if (t.x > t.hi[0]) { t.x = t.hi[0]; t.vx *= -.55 } if (t.y < t.lo[1]) { t.y = t.lo[1]; t.vy *= -.55 } if (t.y > t.hi[1]) { t.y = t.hi[1]; t.vy *= -.55 } }
    for (const a of T) if (a === hold || a.vx || a.vy) for (const b of T) { if (a === b || a.home || b.home) continue
      const dx = b.l + b.x + b.w / 2 - a.l - a.x - a.w / 2, dy = b.t + b.y + b.h / 2 - a.t - a.y - a.h / 2, ox = (a.w + b.w) / 2 * .94 - Math.abs(dx), oy = (a.h + b.h) / 2 * .9 - Math.abs(dy); if (ox <= 0 || oy <= 0) continue
      const k = ox < oy ? 'x' : 'y', v = 'v' + k, n = Math.sign(k === 'x' ? dx : dy) || 1, o = Math.min(ox, oy), i = k === 'x' ? 0 : 1; b[k] = Math.min(b.hi[i], Math.max(b.lo[i], b[k] + n * o * (a === hold ? 1 : .5))); if (a !== hold) a[k] -= n * o * .5
      const rel = (a[v] - b[v]) * n; if (rel > 0) { const j = rel * .8; b[v] += n * j; if (a !== hold) a[v] -= n * j } }
    return busy
  }
  const tick = (now) => { raf = 0; const dt = Math.min((now - last) / 1000, .034) || .016; last = now; const busy = step(dt / 2) | step(dt / 2); T.forEach(paint); if (busy) raf = requestAnimationFrame(tick) }, run = () => { if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick) } }
  for (const t of T) { let sx = 0, sy = 0, id = -1, moved = false, lx = 0, ly = 0, lt = 0
    t.el.addEventListener('pointerdown', (e) => { if (e.button) return; sx = e.clientX - t.x; sy = e.clientY - t.y; lx = e.clientX; ly = e.clientY; lt = e.timeStamp; id = e.pointerId; moved = false })
    t.el.addEventListener('pointermove', (e) => { if (e.pointerId !== id) return; const nx = e.clientX - sx, ny = e.clientY - sy
      if (!moved) { if (Math.hypot(e.clientX - lx, e.clientY - ly) < 6) return; moved = true; measure(); hold = t; t.home = false; t.el.setPointerCapture(id); t.el.classList.add('held') }
      const dt = Math.max(8, e.timeStamp - lt) / 1000; t.vx = t.vx * .4 + (e.clientX - lx) / dt * .6; t.vy = t.vy * .4 + (e.clientY - ly) / dt * .6; lx = e.clientX; ly = e.clientY; lt = e.timeStamp; t.x = Math.min(t.hi[0], Math.max(t.lo[0], nx)); t.y = Math.min(t.hi[1], Math.max(t.lo[1], ny)); run() })
    const drop = (e) => { if (e.pointerId !== id) return; id = -1; if (hold !== t) return; hold = null; t.el.classList.remove('held'); if (e.timeStamp - lt > 90 || calm.matches) t.vx = t.vy = 0; const s = Math.hypot(t.vx, t.vy); if (s > 2600) { t.vx *= 2600 / s; t.vy *= 2600 / s } run() }
    t.el.addEventListener('pointerup', drop); t.el.addEventListener('pointercancel', drop); t.el.addEventListener('dragstart', (e) => e.preventDefault())
    t.el.addEventListener('keydown', (e) => { const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; if (!d) return; e.preventDefault(); measure(); t.home = false; t.vx = d[0] * 620; t.vy = d[1] * 620; run() }) }
  $('#tidy').addEventListener('click', () => { for (const t of T) { t.home = true; if (calm.matches) t.x = t.y = 0 } run() })
  addEventListener('resize', () => { for (const t of T) { t.x = t.y = t.vx = t.vy = 0; paint(t) } }) }

// ---- the note at the bottom
{ const form = $('#form'), msg = $('#msg'), roast = $('#k-audit')
  const pick = () => { const k = roast.checked ? 'roast' : 'chai'; form.dataset.kind = k; for (const e of $$('[data-chai]', form)) e.textContent = e.dataset[k]; for (const e of $$('[data-for]', form)) e.hidden = e.dataset.for !== $('input[name=kind]:checked', form).id }
  form.addEventListener('change', (e) => { if (e.target.name === 'kind') { pick(); requestAnimationFrame(() => play($('[data-for]:not([hidden]) .m', form))) } }); pick()
  const grow = (i) => { i.size = Math.max(4, (i.value || i.placeholder).length) }; for (const i of $$('.mad input', form)) { grow(i); i.addEventListener('input', () => { grow(i); i.classList.remove('bad') }) }
  form.addEventListener('submit', (e) => {
    e.preventDefault(); const f = new FormData(form), g = (k) => (f.get(k) ?? '').trim(), name = $('#f-name'), mail = $('#f-email'), bad = !g('name') ? name : !/^\S+@\S+\.\S+$/.test(g('email')) ? mail : null
    if (bad) { bad.classList.remove('bad'); void bad.offsetWidth; bad.classList.add('bad'); bad.focus(); msg.textContent = bad === name ? 'We need something to call you.' : 'That email looks a bit off. Try again?'; return }
    const a = document.createElement('a'), body = `Hi Crafeed,\n\nI'm ${g('name')}${g('brand') ? ` from ${g('brand')}` : ''}.${g('spend') ? ` We spend ${g('spend')} on ads a month.` : ''}\n\n${g('kind') === 'Roast My Ads' ? 'Please roast my ads.' : "Let's grab chai."}\n\nWrite to me at ${g('email')}.`
    a.href = `mailto:hello@crafeed.com?subject=${encodeURIComponent(`${g('kind')}${g('brand') ? `, ${g('brand')}` : ''}`)}&body=${encodeURIComponent(body)}`; a.textContent = 'Open it'; msg.replaceChildren('We wrote the email for you. ', a, ' and hit send.'); a.focus({ preventScroll: true }); play($('[data-for]:not([hidden]) .m', form))
  }) }
