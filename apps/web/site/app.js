import { Scene, engine, wake, blow, wind as airNow, scenes, warm, ahead, letGo, opened, follow } from './meadow.js'
import { S, feel } from './feel.js'
import { drift } from './drift.js'
import { place } from './sets.js'
import { dig } from './dig.js'
import { flowers } from './flowers.js'
import { cards } from './cards.js'
import { moon } from './moon.js'
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)]
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches

// ---------------------------------------------------------------- header
const top = $('#top'), burger = $('#burger'), nav = $('#nav')
const setNav = (o) => { nav.classList.toggle('open', o); burger.setAttribute('aria-expanded', o) }
burger.onclick = () => setNav(!nav.classList.contains('open')); nav.onclick = () => setNav(false)
addEventListener('keydown', (e) => { if (e.key === 'Escape') setNav(false) })
{ const open = () => sceneOK && import('./panel.js').then((m) => m.panel(engine())); $('.pic').addEventListener('click', open); addEventListener('keydown', (e) => { if (e.key.toLowerCase() === 'p' && !e.ctrlKey && !e.metaKey && !e.altKey && !/INPUT|TEXTAREA/.test(e.target.tagName)) open() }) }

// ---------------------------------------------------------------- four pages in one document. The address keeps the name of the page
const views = $$('.view'), names = views.map((v) => v.dataset.view), shown = () => views.find((v) => !v.hidden)
const paint = () => { const f = shown().firstElementChild; top.classList.toggle('solid', scrollY > Math.min(90, f.offsetHeight * .45)); top.classList.toggle('away', $('#night').getBoundingClientRect().top < innerHeight * .35) }
const show = (name, from) => {
  const v = views.find((x) => x.dataset.view === name); if (!v) return false; const same = v === shown()
  const swap = () => { for (const x of views) x.hidden = x !== v; document.body.dataset.page = name; $$('nav a').forEach((a) => a.toggleAttribute('aria-current', a.hash === '#' + name)); document.title = { home: 'Crafeed', story: 'The story, Crafeed', results: 'Results, Crafeed', customers: 'Customers, Crafeed' }[name]; if (from) scrollTo({ top: 0, behavior: 'instant' }); paint(); if (from && sceneOK) ahead(); wake(); if (from) { const h = $('h1', v); h.tabIndex = -1; h.focus({ preventScroll: true }) } }
  if (from && !same && !calm && document.startViewTransition) { document.documentElement.style.setProperty('--ox', from[0] + 'px'); document.documentElement.style.setProperty('--oy', from[1] + 'px'); const m = document.startViewTransition(swap); for (const q of [m.ready, m.finished]) q.catch(() => {}) } else swap()
  return true
}
const go = (name) => { try { history.pushState(null, '', '#' + name) } catch {} }
document.addEventListener('click', (e) => {
  const a = e.target.closest?.('a[href^="#"]'); if (!a || e.metaKey || e.ctrlKey) return; const id = a.hash.slice(1)
  if (names.includes(id)) { e.preventDefault(); if (shown().dataset.view !== id) go(id); const b = a.getBoundingClientRect(); show(id, [e.clientX || b.left + b.width / 2, e.clientY || b.top + b.height / 2]);}
})
addEventListener('popstate', () => { const id = location.hash.slice(1); if (names.includes(id) || !id) show(id || 'home', [innerWidth / 2, 0]) })
if (names.includes(window.crafeedView)) { show(window.crafeedView); try { history.replaceState(null, '', '#' + window.crafeedView) } catch {} } else show('home')
addEventListener('scroll', paint, { passive: true }); addEventListener('resize', paint)

// ---------------------------------------------------------------- scene helpers
let sceneOK = true
const make = (sel, o) => { try { return new Scene($(sel), o) } catch (e) { sceneOK = false; console.warn('Meadow: showing the still instead.', e) } }

// ---------------------------------------------------------------- hero, morning
const h1 = $('#h1')
const room = { make, S, calm, wind: airNow }
const HOT = { warm: [1, .92, .66], cool: [1, .72, .42] }, DAY = { warm: [1, .92, .68], cool: [1, .97, .88] }
flowers('daisy', '#scene-hero', { make, calm, wind: airNow })

// ---------------------------------------------------------------- the story, and the one call to action
dig({ make, S, calm, wake }); flowers('dusk', '#scene-dusk', { make, calm, wind: airNow, warm: () => +$('#k-audit').checked })

// ---------------------------------------------------------------- golden hour
place('gold', '#scene-gold', { ...room, pal: [[1, .99, .96], [1, .77, .32], [1, .52, .38], [1, .56, .77]], light: { key: [1.7, 1.05, .55], sky: [.72, .52, .44], sun: [.55, -.34, -.76] }, rays: { d: [.80, .72], m: [.80, .72], reach: .40, gaps: .92, power: 1.7, hide: .62, warm: [1, .93, .68], cool: [1, .74, .42] } })

// ---------------------------------------------------------------- seven brands, one card at a time
cards({ make, S, calm, wind: airNow, room })

// ---------------------------------------------------------------- night: the ads are the lights
const night = place('night', '#scene-night', { ...room, flies: 1, petals: 0 })
{
  if (moon({ make, calm })) $('#seal').classList.add('live-moon')
  let rung = 0; $('#seal').addEventListener('pointerenter', () => { if (performance.now() - rung < 5000) return; rung = performance.now(); if (night) night.glow = 1 })
}
$('.chai img').addEventListener('click', (e) => { e.target.animate?.([{ rotate: '0deg' }, { rotate: '-7deg' }, { rotate: '5deg' }, { rotate: '-2deg' }, { rotate: '0deg' }], { duration: calm ? 0 : 620, easing: 'ease-out' }) })
feel({ blow, calm })

// ---------------------------------------------------------------- customers: a clear pond in the morning
place('pond', '#scene-pond', { ...room, petals: 9, pal: [[1, .99, .96], [1, .56, .77], [.70, .60, 1], [1, .77, .32]], rays: { d: [.10, .02], m: [.10, .02], reach: .34, gaps: .96, power: .95, hide: .86, warm: [1, .93, .72], cool: [.80, .90, 1] } })

// ---------------------------------------------------------------- the story page: dawn, and the logo's ribbon running through it
place('dawn', '#scene-dawn', { ...room, pal: [[1, .99, .96], [.70, .60, 1], [1, .56, .77]], light: { key: [1.35, 1.0, .82], sky: [.70, .62, .82], sun: [-.55, -.34, -.76] }, rays: { d: [.16, .56], m: [.16, .56], reach: .36, gaps: .9, power: 1.2, hide: .7, warm: [1, .92, .76], cool: [1, .84, .86] } })
{ // the ribbon: the same drawing as the loader, in full colour. It runs faster while you scroll
  const c = $('#ribbon'), g = c.getContext('2d'), R = window.crafeedRibbon; let run = 0, last = 0, raf = 0, on = false, y0 = 0, v = 0
  const draw = (now) => { raf = 0; const w = c.clientWidth, h = c.clientHeight; if (!w || !R) return; const dt = Math.min(.05, (now - last) / 1000 || 0), d = Math.min(2, devicePixelRatio || 1), nar = w < 900; last = now; if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d) }
    v += (Math.abs(scrollY - y0) * 9 - v) * .12; y0 = scrollY; run += dt * (62 + Math.min(900, v)); const k = (nar ? Math.min(w * .46, h * .24) : Math.min(w * .28, h * .46)) / 219; g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h); g.translate(nar ? w * .58 - 100 * k : w * .845 - 100 * k, (nar ? Math.max(h * .76, 596) : h * .43) - 111 * k); g.scale(k, k); R.draw(g, { far: Math.hypot(w, h) / k, run, now }); if (on && !calm) raf = requestAnimationFrame(draw) }
  const go = () => { if (!raf) raf = requestAnimationFrame(draw) }; const art = () => R?.load(['g2', 'w2', 'c3', 'w1', 'c4', 'o1', 'p1', 'w4', 'x2', 'c7', 'g1'], true); c.closest('.view').addEventListener('soon', art)
  new IntersectionObserver((e) => { on = e.at(-1).isIntersecting; if (on) { art(); go() } }).observe(c); new ResizeObserver(go).observe(c); if (calm) setTimeout(go, 2500)
}

// ---------------------------------------------------------------- the results page: the same evening, by the water
place('lake', '#scene-lake', { ...room, pal: [[1, .99, .96], [1, .77, .32], [1, .52, .38], [1, .56, .77]], light: { key: [1.7, 1.05, .55], sky: [.72, .52, .44], sun: [.12, -.42, -.90] }, rays: { d: [.56, .569], m: [.56, .65], reach: .38, gaps: .92, power: 1.5, hide: .7, ...HOT } })

// ---------------------------------------------------------------- the customers page: six founders, six flowers
place('garden', '#scene-garden', { ...room, rays: { d: [.5, -.04], m: [.5, -.04], reach: .36, gaps: .96, power: .95, hide: .84, warm: [1, .93, .72], cool: [.80, .90, 1] } })

$$('[data-case]').forEach((a) => a.addEventListener('click', () => { const id = a.dataset.case; setTimeout(() => $('#' + id).scrollIntoView({ behavior: 'instant', block: 'start' }), calm || !document.startViewTransition ? 0 : 60) }))
$$('[data-jump]').forEach((a) => a.addEventListener('click', (e) => { e.preventDefault(); $('#' + a.dataset.jump).scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' }) }))
$$('.chips button').forEach((b) => b.addEventListener('click', () => { $$('.chips button').forEach((x) => x.setAttribute('aria-pressed', x === b)); const w = b.dataset.brand, main = ['Country Bean', 'Cosmix', 'NeceSera']; $$('.ads li').forEach((li) => { li.hidden = !(w === 'All of them' || li.dataset.of === w || (w === 'Everyone else' && !main.includes(li.dataset.of))) }) }))

// ---------------------------------------------------------------- five golden petals are hidden on the page
const petalsFound = new Set()
const wind = drift({ calm, skip: ['#hero', '#film', '#contact', '#night', '#work', '#cards', '#pond', '#fold', '#lake', '#garden'], ledges: '.case header' })
{
  const key = 'crafeed-petals', out = $('#found'), total = $$('.gp').length; try { JSON.parse(localStorage.getItem(key) || '[]').forEach((n) => petalsFound.add(n)) } catch {}
  const show = (say) => { const n = petalsFound.size; out.hidden = !n; if (!n) return; out.classList.toggle('all', n === total); out.innerHTML = `<svg viewBox="-20 -20 40 40" aria-hidden="true">${Array.from({ length: total }, (_, i) => `<path class="${i < n ? 'on' : ''}" transform="rotate(${i * 72})" d="M0-5C-9-9-8-17 0-19C8-17 9-9 0-5Z"/>`).join('')}<circle r="4.6"/></svg>${say ? `<span>${n === total ? 'You found them all! Tell us over chai.' : 'Ooh, a golden one. There are more.'}</span>` : ''}`; out.setAttribute('aria-label', `${n} of ${total} golden petals found`); clearTimeout(out.t); if (say) out.t = setTimeout(() => show(false), n === total ? 9000 : 3200) }
  $$('.gp').forEach((b) => { const n = +b.dataset.gold; if (petalsFound.has(n)) b.classList.add('got-it'); b.onclick = () => {
    if (petalsFound.has(n)) return; petalsFound.add(n); try { localStorage.setItem(key, JSON.stringify([...petalsFound])) } catch {}
    show(true); const im = $('img', b), r = im.getBoundingClientRect(), t = $('svg', out).getBoundingClientRect(), c = im.cloneNode(); c.style.cssText = `position:fixed;z-index:60;left:${r.left}px;top:${r.top}px;width:34px;height:34px;pointer-events:none;filter:${getComputedStyle(im).filter}`; document.body.append(c); b.classList.add('got-it')
    c.animate([{ transform: 'none' }, { transform: `translate(${(t.left - r.left) * .3}px,${(t.top - r.top) * .5 + 60}px) rotate(200deg) scale(1.5)`, offset: .45 }, { transform: `translate(${t.left - r.left}px,${t.top - r.top}px) rotate(540deg) scale(.6)` }], { duration: calm ? 1 : 1000, easing: 'cubic-bezier(.4,0,.2,1)' }).onfinish = () => { c.remove(); if (petalsFound.size === total) { wind.shower() } }
  } }); show(false)
}
if (!sceneOK) document.documentElement.classList.add('flat')

// ---------------------------------------------------------------- form: writes an email, sends nothing itself
{
  const roast = $('#k-audit'), swap = () => { const r = roast.checked; $('#contact').classList.toggle('warm', r); wake(); $$('[data-chai]').forEach((e) => { e.textContent = r ? e.dataset.roast : e.dataset.chai }); const b = $('#f-brand'); b.placeholder = r ? 'yourbrand.com' : 'your brand'; b.setAttribute('aria-label', r ? 'Where we can see your ads' : 'Your brand') }
  $$('[name=kind]').forEach((r) => r.addEventListener('change', swap)); swap()
  $$('[data-pick]').forEach((b) => b.addEventListener('click', () => { const r = $('#' + b.dataset.pick); if (!r.checked) { r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })) } }))
  const fit = (i) => { i.style.width = Math.max(i.placeholder.length, i.value.length, 4) * .93 + .4 + 'ch' }; $$('.say input').forEach((i) => { fit(i); i.addEventListener('input', () => fit(i)) }); roast.closest('fieldset').addEventListener('change', () => fit($('#f-brand')))
  const mail = (subject, body, msg, small) => { const a = document.createElement('a'); a.href = `mailto:hello@crafeed.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`; a.textContent = small ? 'Send it' : 'Open it'; msg.replaceChildren(...(small ? ['Your note is ready. ', a, ' and we\'ll write back.'] : ['We wrote the email to hello@crafeed.com for you. ', a, ' and hit send.'])); a.focus({ preventScroll: true }); wind.shower() }
  $('#drop').addEventListener('submit', (e) => {
    e.preventDefault(); const i = $('#d-email'), bad = !i.checkValidity(), msg = $('#d-msg'); i.setAttribute('aria-invalid', bad)
    if (bad) { msg.textContent = 'We need an email to write back to, like you@brand.com.'; i.focus(); return }
    mail('Write back to me', `Hi Crafeed,\n\nI'd like to talk about my ads. Write to me at ${i.value.trim()}.`, msg, true)
  })
  $('#form').addEventListener('submit', (e) => {
    e.preventDefault(); const f = e.target, bad = ['name', 'email'].map((n) => f.elements[n]).filter((i) => { const x = !i.checkValidity(); i.setAttribute('aria-invalid', x); return x }), msg = $('#msg')
    if (bad.length) { msg.textContent = bad[0].name === 'name' ? 'What should we call you?' : 'We need an email to write back to, like you@brand.com.'; bad[0].focus(); return }
    const v = new FormData(f), r = roast.checked, brand = v.get('brand').trim(), body = ['Hi Crafeed,', '', r ? "Go on, roast my ads. Put me down for the series." : "I'm up for chai and a chat.", '', `Name: ${v.get('name')}`, brand ? `${r ? 'My ads are at' : 'Brand'}: ${brand}` : null, `Email: ${v.get('email')}`, petalsFound.size === $$('.gp').length ? '\nP.S. I found all the golden petals.' : null].filter((x) => x !== null).join('\n')
    mail(v.get('kind') + ', ' + v.get('name'), body, msg)
  })
}

// ---------------------------------------------------------------- the loader. It opens as soon as the first picture is ready and drawn. The rest
// of the page follows behind it in the order you scroll: sets first, then every picture below unpacked
{
  const L = window.crafeedLoader, pic = (src) => new Promise((ok) => { const i = new Image(); i.onload = i.onerror = ok; i.src = src }), mine = () => scenes.filter((s) => !s.el.closest('[hidden]')).sort((a, b) => a.el.getBoundingClientRect().top - b.el.getBoundingClientRect().top)
  const list = sceneOK ? mine() : [], lead = list[0], first = lead ? lead.textures.map((n) => lead.G.load(n)) : [pic('img/daisy.webp')], firstDone = lead?.start(); for (const f of first) f.then(() => L?.step(1 / first.length))
  Promise.all([...first, firstDone, document.fonts.ready, pic('img/logo-light.svg')]).then(() => sceneOK && warm([lead])).catch(() => {}).then(() => { L?.ready(); letGo(); return follow(list.slice(1)) }).then(() => unpack())
  // pictures further down are fetched and unpacked ahead of the scroll, one at a time, so none of them pops in
  const unpack = async () => { for (const i of document.querySelectorAll('img[loading=lazy]')) { if (i.closest('[hidden]')) continue; i.loading = 'eager'; try { await i.decode() } catch {} } }
  if (L) L.onopen = () => { opened(); wake() }
  // a page you are about to open starts loading when your finger or cursor gets to its link
  const peek = (e) => { const a = e.target.closest?.('a[href^="#"]'), v = a && views.find((x) => x.dataset.view === a.hash.slice(1)); if (!v || v.ready) return; v.ready = 1; v.dispatchEvent(new Event('soon')); if (sceneOK) for (const s of scenes) if (v.contains(s.el)) s.start(); for (const i of v.querySelectorAll('img[loading=lazy]')) i.loading = 'eager' }
  for (const n of ['pointerover', 'touchstart', 'focusin']) document.addEventListener(n, peek, { passive: true })
}
