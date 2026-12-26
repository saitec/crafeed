// Starts everything. Pages are .view elements switched by the address hash; every machine is a .m element (machine.js).
import { play, rest, seatOf, shop, wire } from './machine.js'
import { Sound } from './sound.js'
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], root = document.documentElement, calm = matchMedia('(prefers-reduced-motion: reduce)')
const press = (list, on) => list.forEach((b) => b.setAttribute('aria-pressed', b === on))
const show = (list, on) => list.forEach((e) => { e.hidden = e !== on })
/** calls f(true/false) when an element comes and goes */
const watch = (el, f, margin = '0px') => el && new IntersectionObserver(([e]) => f(e.isIntersecting), { rootMargin: margin }).observe(el)

// ---- light and dark, sound
const lamp = $('#lamp'), dark = (on, now) => { root.dataset.theme = on ? 'dark' : 'light'; lamp.setAttribute('aria-pressed', on); $('meta[name=theme-color]').content = on ? '#131216' : '#faf9fb'; shop.setDark(on, now) }
dark(root.dataset.theme === 'dark', true)
lamp.addEventListener('click', () => { const on = root.dataset.theme !== 'dark'; dark(on, calm.matches); try { localStorage.setItem('crafeed-lamp', on ? 'dark' : 'light') } catch {} })
const sound = new Sound(), snd = $('#snd'); sound.subs.push((on) => snd.setAttribute('aria-pressed', on)); sound.emit(); sound.wire(); snd.addEventListener('click', () => sound.set(!sound.on))

$$('.m').forEach(wire)

// ---- pages
const views = $$('.view'), burger = $('#burger'), nav = $('#nav'), menu = (on) => { root.classList.toggle('menu', on); burger.setAttribute('aria-expanded', on) }
history.scrollRestoration = 'manual'
const OLD = { story: 'how', results: 'work' }, seat = {} // where you were on each page, for the back button
let here = 'home', back = false
function go(first) {
  let id = decodeURIComponent(location.hash.slice(1)) || 'home'; id = OLD[id] ?? id; const view = views.find((v) => v.dataset.view === id), mark = !view && document.getElementById(id), page = view ?? mark?.closest('.view')
  menu(false); if (!view && !mark) return
  if (page && page.dataset.view !== here) { show(views, page); here = page.dataset.view; if (!first) page.classList.add('in') }
  document.title = here === 'home' ? 'Crafeed' : `${page?.dataset.title ?? $(`[data-view="${here}"]`).dataset.title} | Crafeed`
  $$('#nav a').forEach((a) => { const on = a.hash === '#' + here || (a.hash === '#work' && $(`[data-view="${here}"] .tale`)); on ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current') })
  if (view) scrollTo({ top: back ? seat[id] ?? 0 : 0, behavior: 'instant' }); else if (!first || id !== 'contact') mark.scrollIntoView({ behavior: first || calm.matches ? 'instant' : 'smooth' })
  if (view && !first) $('#main').focus({ preventScroll: true })
  back = false; shop.wake()
}
addEventListener('popstate', () => { back = !fresh; fresh = false }); let fresh = false
addEventListener('click', (e) => {
  const a = e.target.closest?.('a[href^="#"]'); if (!a) { if (root.classList.contains('menu') && !e.target.closest('header')) menu(false); return }
  seat[here] = scrollY; fresh = true
  if (a.dataset.pick) { const r = document.getElementById(a.dataset.pick); r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })) }
  if (a.dataset.to) { const t = a.dataset.to; setTimeout(() => document.getElementById(t)?.scrollIntoView({ behavior: 'instant' }), 60) }
  if (a.hash === location.hash) { e.preventDefault(); fresh = false; go() }
})
addEventListener('hashchange', () => go()); burger.addEventListener('click', () => menu(!root.classList.contains('menu'))); addEventListener('keydown', (e) => { if (e.key === 'Escape') menu(false) })
go(true)

// ---- the ad you can look inside. One radius per layer: 0 is whole, small is the glass, huge is gone
{ const look = $('#look'), lays = $$('.lay', look).sort((a, b) => a.dataset.l - b.dataset.l), glass = $('.glass', look), [cx, cy, cr] = look.dataset.c.split(',').map(Number), dial = $$('.xray .dial button'), tell = $('#tell'), TEXT = $$('.tells p').map((p) => p.textContent)
  let depth = 0, W = 0, H = 0, G = 0, raf = 0, last = 0, t = 0, on = false, mine = false, till = 0, p = [.62, .5], q = [.62, .5], v = [0, 0], radius = lays.map(() => 0), speed = lays.map(() => 0)
  const lens = () => G * cr * .985, goal = (i) => i < depth ? Math.hypot(W, H) * 1.1 : i === depth && depth < 3 ? lens() : 0
  const draw = () => {
    const x = p[0] * W, y = p[1] * H; glass.style.transform = `translate3d(${(x - G * cx).toFixed(2)}px,${(y - G * cy).toFixed(2)}px,0)`
    lays.forEach((l, i) => { const r = radius[i], gone = r > Math.hypot(Math.max(x, W - x), Math.max(y, H - y)) + 60, under = i > 0 && radius[i - 1] < 1; l.style.visibility = gone || under ? 'hidden' : ''; if (l.firstElementChild.matches('.m')) rest(l.firstElementChild, gone || under); if (i) { const all = Math.hypot(W, H), open = Math.min(1, Math.max(0, (radius[i - 1] - G * .4) / (all * .8 - G * .4))); l.style.clipPath = open < 1 ? `inset(${(1.2 - open * 26).toFixed(2)}% round ${(8 + open * 8).toFixed(1)}%)` : '' } l.style.setProperty('--x', x.toFixed(1) + 'px'); l.style.setProperty('--y', y.toFixed(1) + 'px'); l.style.setProperty('--r', r.toFixed(1) + 'px') })
  }
  const tick = (now) => {
    raf = 0; if (!on) { last = 0; return } const dt = last ? Math.min((now - last) / 1000, .04) : 0; last = now; t += dt
    if (!mine && !calm.matches) q = [.56 + .25 * Math.sin(t * .47), .47 + .27 * Math.sin(t * .31 + .6)] // nobody is holding it, so it looks around by itself
    const k = mine ? 150 : 14, c = mine ? 21 : 7; let busy = !mine && !calm.matches
    for (let n = 0; n < 4; n++) { const h = dt / 4; for (const i of [0, 1]) { v[i] += ((q[i] - p[i]) * k - v[i] * c) * h; p[i] += v[i] * h } lays.forEach((_, i) => { const g = goal(i); speed[i] += ((g - radius[i]) * 60 - speed[i] * 15.5) * h; radius[i] = Math.max(0, radius[i] + speed[i] * h) }) }
    if (calm.matches) { p = [...q]; radius = lays.map((_, i) => goal(i)) }
    if (Math.abs(v[0]) + Math.abs(v[1]) > .0006 || radius.some((r, i) => Math.abs(r - goal(i)) > .3)) busy = true
    draw(); if (busy) run(); else last = 0
  }
  const run = () => { raf ||= requestAnimationFrame(tick) }
  const deeper = (d) => { if (d === depth) return; depth = d; press(dial, dial[d]); tell.textContent = TEXT[d]; look.dataset.d = d; if (d) setTimeout(() => play(lays[d].firstElementChild), 260); run() }
  const point = (e) => { const r = look.getBoundingClientRect(); q = [Math.min(1.02, Math.max(-.02, (e.clientX - r.left) / r.width)), Math.min(1.02, Math.max(-.02, (e.clientY - r.top) / r.height))]; mine = true; clearTimeout(till); run() }
  const letgo = () => { clearTimeout(till); till = setTimeout(() => { mine = false; t = 0; run() }, 1600) }
  look.addEventListener('pointermove', point, { passive: true }); look.addEventListener('pointerdown', point); look.addEventListener('pointerleave', letgo); look.addEventListener('pointercancel', letgo)
  look.addEventListener('click', () => deeper((depth + 1) % 4)); dial.forEach((b, i) => b.addEventListener('click', () => deeper(i)))
  new ResizeObserver(() => { W = look.clientWidth; H = look.clientHeight; G = glass.offsetWidth; if (!last) radius = lays.map((_, i) => goal(i)); draw(); run() }).observe(look); watch(look, (is) => { on = is; if (is) run() }, '40px') }

// ---- the stack opens as you scroll past it
{ const box = $('#stack'), items = $$('.tells li'), sheets = $$('.sheet', box); let on = false, raf = 0, was = -1
  const put = () => { raf = 0; if (!on) return; const r = box.getBoundingClientRect(), s = calm.matches ? 1 : Math.min(1, Math.max(0, (innerHeight * .92 - r.top) / (innerHeight * .62))), e = s * s * (3 - 2 * s); if (Math.abs(e - was) > .002) { was = e; box.style.setProperty('--s', e.toFixed(3)) } }
  const ask = () => { if (on) raf ||= requestAnimationFrame(put) }; addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); watch(box, (is) => { on = is; ask() }, '120px')
  const lift = (k) => { box.toggleAttribute('data-lift', k !== null); sheets.forEach((s) => s.classList.toggle('up', s.style.getPropertyValue('--i') === k)); items.forEach((l) => l.classList.toggle('up', l.dataset.k === k)) }
  for (const l of items) { l.addEventListener('pointerenter', (e) => { if (e.pointerType !== 'touch') { lift(l.dataset.k); const m = sheets.find((s) => s.style.getPropertyValue('--i') === l.dataset.k)?.querySelector('.m'); if (m) play(m) } }); l.addEventListener('pointerleave', () => lift(null)) } }

// ---- balls, services, computer, founders, filters
{ const el = $('#sort .m'), s = seatOf(el); let started = false; watch(el, (is) => { if (is && !started && s) { started = true; s.rig.pour(calm.matches ? 0 : 22) } }, '-20% 0px') }
{ const b = $$('.tool'), p = $$('.dos p'); b.forEach((x, i) => x.addEventListener('click', () => { press(b, x); show(p, p[i]); b.forEach((y) => { const s = seatOf($('.m', y)); if (s) { s.rig.on = y === x; s.dirty = true } }); shop.wake() })) }
{ const mac = $('.mac'), slides = $$('.slide'), tales = $$('.story [data-case]'), b = $$('.disks button'); let n = 0
  const load = (i) => { if (i === n) return; n = i; press(b, b[i]); mac.classList.add('swap'); setTimeout(() => { show(slides, slides[i]); show(tales, tales[i]); mac.classList.remove('swap') }, calm.matches ? 0 : 190) }
  $('.m', mac).addEventListener('click', () => load((n + 1) % slides.length)); b.forEach((x, i) => x.addEventListener('click', () => { if (i !== n) play($('.m', mac)); load(i) })) }
{ const b = $$('.faces button'), q = $$('.talk>div'); b.forEach((x, i) => x.addEventListener('click', () => { press(b, x); show(q, q[i]) })) }
{ const b = $$('.chips button'), li = $$('.grid li'), named = b.slice(1, -1).map((x) => x.dataset.brand); b.forEach((x, i) => x.addEventListener('click', () => { press(b, x); li.forEach((l) => { l.hidden = i && (i === b.length - 1 ? named.includes(l.dataset.of) : l.dataset.of !== x.dataset.brand) }) })) }
for (const b of $$('.bet button')) b.addEventListener('click', () => { const t = b.closest('.bet'), ok = b.dataset.v === t.dataset.right, c = $('.call', t); press($$('button', t), b); t.classList.toggle('fed', b.dataset.v === 'feed'); t.classList.toggle('fixed', b.dataset.v === 'fix'); c.textContent = ok ? c.dataset.yes : c.dataset.no })
for (const d of $$('.ask details')) d.addEventListener('toggle', () => { if (d.open) for (const o of $$('details', d.parentNode)) if (o !== d) o.open = false })

// ---- the note at the bottom
{ const form = $('#form'), msg = $('#msg'), roast = $('#k-audit')
  const pick = () => { const k = roast.checked ? 'roast' : 'chai'; form.dataset.kind = k; for (const e of $$('[data-chai]', form)) e.textContent = e.dataset[k]; for (const e of $$('[data-for]', form)) e.hidden = e.dataset.for !== $('input[name=kind]:checked', form).id; shop.wake() }
  form.addEventListener('change', (e) => { if (e.target.name === 'kind') { pick(); requestAnimationFrame(() => play($('[data-for]:not([hidden]) .m', form))) } }); pick()
  const grow = (i) => { i.size = Math.max(4, (i.value || i.placeholder).length) }; for (const i of $$('.mad input', form)) { grow(i); i.addEventListener('input', () => { grow(i); i.classList.remove('bad') }) }
  form.addEventListener('submit', (e) => {
    e.preventDefault(); const f = new FormData(form), g = (k) => (f.get(k) ?? '').trim(), name = $('#f-name'), mail = $('#f-email'), bad = !g('name') ? name : !/^\S+@\S+\.\S+$/.test(g('email')) ? mail : null
    if (bad) { bad.classList.remove('bad'); void bad.offsetWidth; bad.classList.add('bad'); bad.focus(); msg.textContent = bad === name ? 'We need something to call you.' : 'That email looks a bit off. Try again?'; return }
    const a = document.createElement('a'), body = `Hi Crafeed,\n\nI'm ${g('name')}${g('brand') ? ` from ${g('brand')}` : ''}.${g('spend') ? ` We spend ${g('spend')} on ads a month.` : ''}\n\n${g('kind') === 'Roast My Ads' ? 'Please roast my ads.' : "Let's grab chai."}\n\nWrite to me at ${g('email')}.`
    a.href = `mailto:hello@crafeed.com?subject=${encodeURIComponent(`${g('kind')}${g('brand') ? `, ${g('brand')}` : ''}`)}&body=${encodeURIComponent(body)}`; a.textContent = 'Open it'; msg.replaceChildren('We wrote the email for you. ', a, ' and hit send.'); a.focus({ preventScroll: true }); play($('[data-for]:not([hidden]) .m', form))
  }) }
