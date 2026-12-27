// npm run check            everything
// node packages/site-checks/check.cjs weight scroll     only these
const fs = require('fs'), path = require('path'), { DIST, WEB } = require('./serve.cjs'), { run, settled } = require('./browser.cjs')
const must = (ok, why) => { if (!ok) throw new Error(why) }, KB = 1024
const BUDGET = { phone: 700 * KB, laptop: 1100 * KB, file: 600 * KB } // bytes needed before the page opens, and the heaviest single file

const tests = {
  // every file the page names is there, and none is too heavy
  async files() {
    const text = ['index.html', 'site.css', ...fs.readdirSync(DIST).filter((f) => f.endsWith('.js'))].map((f) => fs.readFileSync(path.join(DIST, f), 'utf8')).join('\n')
    const named = new Set([...text.matchAll(/(?:src="|href="|url\(|')(\.?\/?(?:img|snd|fonts|machines)\/[\w./-]+\.\w+)/g)].map((m) => m[1].replace(/^\.\//, ''))); must(named.size > 50, 'found hardly any files, the pattern must be broken')
    const gone = [...named].filter((f) => !fs.existsSync(path.join(DIST, f))); must(!gone.length, 'missing: ' + gone)
    const fat = fs.readdirSync(DIST, { recursive: true }).filter((f) => fs.statSync(path.join(DIST, f)).size > BUDGET.file); must(!fat.length, 'over 600 KB: ' + fat)
    return named.size + ' named files, all there'
  },
  // copy rules that are easy to break by accident, in the page and in what search engines read
  async words() {
    const t = fs.readFileSync(path.join(DIST, 'index.html'), 'utf8').replace(/<script[\s\S]*?<\/script>/g, '')
    const bad = ['—', 'in-house', 'cutting-edge', 'seamless', 'supercharge', 'Lorem'].filter((w) => t.includes(w)); must(!bad.length, 'the page says: ' + bad.join(', ')); return 'no banned words'
  },
  async weightPhone() { return weight(true) }, async weightLaptop() { return weight(false) },
  async pagesPhone() { return pages({ viewport: { width: 360, height: 780 } }, true) }, async pagesLaptop() { return pages({}, false) },
  // the form writes an email and sends nothing
  async form() {
    await run(async (p, _, errors) => {
      await p.evaluate(() => document.querySelector('#k-audit').click()); await p.fill('#f-name', 'Test'); await p.fill('#f-brand', 'acme.co'); await p.fill('#f-email', 'a@b.co'); await p.click('#form [type=submit]')
      const to = decodeURIComponent(await p.getAttribute('#msg a', 'href')); must(to.startsWith('mailto:hello@crafeed.com') && to.includes('acme.co'), 'odd email: ' + to.slice(0, 120)); must(!errors.length, errors.join())
    }); return 'writes the right email'
  },
  // the feed at the top: it likes, saves, rolls and pays out, the headline types, and the button turns into one box for an email
  async hello() {
    await run(async (p, _, errors) => {
      await press(p); const paid = () => p.textContent('#paid a:not([hidden])'), was = await paid(), H = () => p.evaluate(() => document.documentElement.scrollHeight), look = () => p.evaluate(async () => { const { Workshop } = await import('./machines/workshop.js'); return [...Workshop.shared.seats].find((s) => s.name === 'feed').rig.look() })
      const at = async (n) => { const [x, y] = await p.evaluate(async (n) => { const f = (await import('./machines/sheets.js')).default.feed, r = document.querySelector('.ad .m').getBoundingClientRect(), [a, b, c, d] = f.bounds, q = Array.isArray(f.at[n][0]) ? f.at[n][0] : f.at[n]; return [r.left + (q[0] - a) / (c - a) * r.width, r.top + (q[1] - b) / (d - b) * r.height] }, n); return [x, y] }
      const tap = async (n) => { await p.mouse.click(...await at(n), { delay: 80 }); await p.waitForTimeout(400) }
      await tap('heart'); must((await look()).liked[0] === 1, 'the heart does nothing'); must(await paid() !== was, 'a like brings no result'); await tap('save'); must((await look()).saved[0] === 1, 'it does not save'); await tap('roll'); must((await look()).goal === 1, 'the wheel does not roll it')
      await tap('story'); must((await look()).who[0] === 0, 'a first look changes the story'); const a = await at('talk'), b = await at('love'); await p.mouse.move(a[0], a[1] + 40); await p.mouse.down(); await p.mouse.move(b[0], b[1], { steps: 6 }); await p.waitForTimeout(200); await p.mouse.up(); must((await look()).goal === 2, 'pulling does not roll it')
      const word = await p.textContent('#types'); await p.waitForFunction((w) => { const t = document.querySelector('#types').textContent; return t.length > 3 && t !== w && !w.startsWith(t) }, word, { timeout: 15000 })
      const h = await H(), wide = () => p.evaluate(() => document.querySelector('.grow').offsetWidth), small = await wide(); await p.hover('.grow'); await p.waitForTimeout(900); must(await wide() > small + 100, 'the button does not grow'); await p.mouse.move(5, 5); await p.waitForTimeout(1500); must(await wide() === small, 'it does not shrink back'); await p.focus('#hi-open'); await p.keyboard.press('Enter'); await p.waitForTimeout(800); must(await p.evaluate(() => document.activeElement.id === 'hi-mail'), 'the email box is not ready to type in'); await p.fill('#hi-mail', 'a@b.co'); await p.click('#hi [type=submit]'); const to = decodeURIComponent(await p.getAttribute('#hi-msg a', 'href')); must(to.startsWith('mailto:hello@crafeed.com') && to.includes('a@b.co'), 'odd email: ' + to); must(await H() === h, 'the page changed its height'); must(!errors.length, errors.join())
    }); return 'likes, saves, rolls, types, grows, says hello'
  },
  // every machine on the site is packed, comes alive, can be pressed, and settles again
  async machines() {
    const names = [...new Set([...fs.readFileSync(path.join(DIST, 'index.html'), 'utf8').matchAll(/data-m="(\w+)"/g)].map((m) => m[1]))]
    await run(async (p, _, errors) => {
      const bad = await p.evaluate(async (names) => {
        const { Seat, Workshop } = await import('./machines/workshop.js'), shop = Workshop.shared, bad = []; for (const s of [...shop.seats]) shop.seats.delete(s)
        for (const n of names) {
          const c = document.createElement('canvas'), s = new Seat(n, c, () => {}); s.visible = s.near = true; shop.add(s); s.fit(180); for (let i = 0; i < 400 && !s.shown; i++) await new Promise((r) => setTimeout(r, 25))
          const ink = () => c.getContext('2d').getImageData(0, 0, c.width, c.height).data.reduce((a, v, i) => a + (i % 4 === 3 && v > 200), 0); if (!s.shown || ink() < 300) { bad.push(n + ' is empty'); shop.seats.delete(s); continue }
          s.rig.press(); for (let i = 0; i < 60; i++) s.advance(1 / 60, false); s.rig.release(); for (let i = 0; i < 300; i++) s.advance(1 / 60, false); s.dirty = true; await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))
          if (ink() < 300 || [s.rig.x, s.rig.y, s.rig.zoom].some((q) => !Number.isFinite(q.x) || Math.abs(q.x - q.target) > .5)) bad.push(n + ' never settles'); shop.seats.delete(s)
        } return bad }, names); must(!bad.length, bad.join(', ')); must(!errors.length, errors.join())
    }); return names.length + ' machines work'
  },
  // creative, strategy and sales stand on one shaft: press one and the push goes down the line. On a phone the last one is off the screen, and what you can't see doesn't run
  async layers() {
    for (const phone of [false, true]) await run(async (p, _, errors) => {
      await p.waitForTimeout(1200); await p.evaluate(() => document.querySelector('#train').scrollIntoView({ block: 'center', behavior: 'instant' }))
      const m = await p.evaluate(() => { const mid = (e) => { const r = e.getBoundingClientRect(); return r.top + r.height / 2 }, S = mid(document.querySelector('.shaft')), P = [...document.querySelectorAll('.part')]
        return { off: [...document.querySelectorAll('.bead')].map((b) => Math.abs(mid(b) - S)), apart: P.slice(1).every((q, i) => q.querySelector('.m').getBoundingClientRect().left > P[i].querySelector('.m').getBoundingClientRect().right + 8), words: P.every((q) => q.querySelector('p').textContent.length > 40), n: P.length } })
      must(m.n === 3 && m.apart && m.words, 'the three do not stand side by side'); must(m.off.every((d) => d < 3), 'a bead sits off the shaft by ' + m.off)
      await p.evaluate(() => { window.woke = new Set(); new MutationObserver(() => { for (const e of document.querySelectorAll('#train [data-live]')) window.woke.add(e.dataset.m) }).observe(document.querySelector('#train'), { subtree: true, attributes: true }) })
      await p.click('.part:nth-child(1) .m'); await p.waitForFunction((n) => window.woke.size === n, phone ? 2 : 3, { timeout: 20000 }).catch(async () => { throw new Error(`the push stopped after ${await p.evaluate(() => [...window.woke])}${phone ? ' on a phone' : ''}`) }); must(!errors.length, errors.join())
    }, { phone }); return 'one press goes down the line'
  },
  // nothing runs until you touch it, one press wakes one machine, and then it goes quiet again
  async rest() {
    await run(async (p, _, e) => { await p.waitForTimeout(2500); const shop = () => p.evaluate(async () => { const { Workshop } = await import('./machines/workshop.js'); return { live: document.querySelectorAll('.m canvas').length, busy: !!Workshop.shared.raf } })
      let s = await shop(); must(!s.live && !s.busy, 'something runs before anyone touched it'); await press(p); s = await shop(); must(s.live === 1, s.live + ' machines woke up'); await p.waitForTimeout(12000); must(!(await shop()).busy, 'it never goes quiet'); must(!e.length, e.join()) }); return 'quiet, awake, quiet'
  },
  // light and dark follow the device until the switch is pressed. Then the switch wins, also on the next visit, and none of it moves the page
  async dark() { await run(async (p, _, errors) => { const at = () => p.evaluate(() => [document.documentElement.dataset.theme, scrollY, document.documentElement.scrollHeight].join()); must((await at()).startsWith('dark'), 'a dark device gets a light page')
    await p.evaluate(() => scrollTo({ top: 4000, behavior: 'instant' })); await p.waitForTimeout(1500); const a = await at(); await p.emulateMedia({ colorScheme: 'light' }); await p.waitForTimeout(500); must(await at() === a.replace('dark', 'light'), `it went from ${a} to ${await at()}`); const l = await (await p.$('#lights')).boundingBox(), flip = async () => { await p.mouse.click(l.x + 22, l.y + 22); await p.waitForTimeout(900) }; await flip(); must(await at() === a, `the switch went from ${a} to ${await at()}`); must(await p.getAttribute('#lights', 'aria-pressed') === 'false', 'the switch says the lights are on'); await p.reload(); await settled(p); must((await at()).startsWith('dark'), 'it forgot'); await flip(); must((await at()).startsWith('light'), 'it does not come back on'); must(!errors.length, errors.join()) }, { dark: true }); return 'follows the device, then the switch' },
  // from page to page: the sheet covers the old one, the new one is under it, and a second press on the way still lands on the last page asked for. Back brings you to where you were
  async turns() { for (const phone of [false, true]) await run(async (p, _, errors) => {
    const here = () => p.evaluate(() => [...document.querySelectorAll('.view')].find((v) => !v.hidden).dataset.view); await p.evaluate(() => scrollTo({ top: 1500, behavior: 'instant' })); await p.waitForTimeout(300)
    await p.evaluate(() => document.querySelector('#nav a[href="#work"]').click()); await p.waitForTimeout(120); must(await p.evaluate(() => document.querySelector('#veil').classList.contains('on')), 'no sheet'); await settled(p); must(await here() === 'work' && await p.evaluate(() => scrollY === 0), 'it did not land on work')
    await p.evaluate(() => { document.querySelector('#nav a[href="#about"]').click(); setTimeout(() => document.querySelector('#nav a[href="#services"]').click(), 200) }); await p.waitForTimeout(400); await settled(p); must(await here() === 'services', 'the last press lost')
    await p.goBack(); await p.waitForTimeout(100); await settled(p); await p.goBack(); await p.waitForTimeout(100); await settled(p); await p.goBack(); await p.waitForTimeout(100); await settled(p); must(await here() === 'home', 'back went to ' + await here()); must(Math.abs(await p.evaluate(() => scrollY) - 1500) < 60, 'back forgot the place: ' + await p.evaluate(() => scrollY)); must(!errors.length, errors.join())
  }, { phone }); return 'lands, keeps up, remembers' },
  // bad days: no WebGL, less motion asked for, the graphics card taken away
  async noWebGL() { await run(async (p, _, e) => { await p.waitForTimeout(800); await p.click('.ad .m'); await p.waitForTimeout(600); must(await p.evaluate(() => { const m = document.querySelector('.ad .m'); return !m.hasAttribute('data-live') && [...m.querySelectorAll('img')].some((i) => i.complete && i.naturalWidth && i.checkVisibility({ opacityProperty: true })) }), 'no picture'); must(!e.length, e.join()) }, { args: ['--disable-gpu', '--disable-webgl', '--disable-3d-apis'] }); return 'shows the pictures' },
  async lessMotion() { await run(async (p, _, e) => { await p.waitForTimeout(1200); await p.click('.part:nth-child(1) .m'); await p.waitForTimeout(150); must(await p.evaluate(() => !document.querySelector('.bead').getAnimations().length), 'the beads still run'); must(!e.length, e.join()) }, { phone: true, context: { reducedMotion: 'reduce' } }); return 'stands still' },
  async lostCard() { await run(async (p, _, e) => { await press(p)
    const n = await p.evaluate(async () => { const { Workshop } = await import('./machines/workshop.js'), x = Workshop.shared.gl.getExtension('WEBGL_lose_context'); x.loseContext(); await new Promise((r) => setTimeout(r, 300)); const n = document.querySelectorAll('.m[data-live]').length; x.restoreContext(); return n }); must(n === 0, n + ' machines did not fall back to their picture')
    await p.waitForTimeout(500); await press(p); must(!e.length, e.join()) }); return 'falls back, then recovers' },
  // a thumb flicking down the page: nothing blanks, pops in or changes the page's height
  async scroll() {
    let said; await run(async (p, _, errors) => {
      await p.waitForTimeout(2500); const c = await p.context().newCDPSession(p), touch = (type, y) => c.send('Input.dispatchTouchEvent', { type, touchPoints: y === undefined ? [] : [{ x: 195, y }] })
      await p.evaluate(() => { const M = window.M = { blank: 0, pops: 0, height: 0, shift: 0 }; let H = document.documentElement.scrollHeight; new PerformanceObserver((l) => { for (const e of l.getEntries()) M.shift += e.value }).observe({ type: 'layout-shift' })
        const look = () => { const on = (r) => r.width > 30 && r.bottom > 90 && r.top < innerHeight - 90 && r.right > 0 && r.left < innerWidth; for (const s of document.querySelectorAll('.m')) if (on(s.getBoundingClientRect()) && !s.hasAttribute('data-live') && !s.querySelector('img').complete) M.blank++; for (const i of document.images) if (!i.closest('.m') && on(i.getBoundingClientRect()) && !i.complete) M.pops++; const h = document.documentElement.scrollHeight; if (h !== H) { M.height++; H = h } requestAnimationFrame(look) }; look() })
      const from = Date.now(); while (Date.now() - from < 25000) { await touch('touchStart', 700); for (let y = 700; y > 150; y -= 55) { await touch('touchMove', y); await p.waitForTimeout(12) } await touch('touchEnd'); await p.waitForTimeout(80) }
      const m = await p.evaluate(() => ({ ...window.M, y: scrollY })); must(m.y > 1500, 'it hardly scrolled: ' + m.y); must(!m.blank && !m.pops && !m.height && m.shift < .01, JSON.stringify(m)); must(!errors.length, errors.join()); said = 'calm for ' + (m.y | 0) + ' px'
    }, { phone: true }); return said
  },
}
// one press on the ad at the top, and wait until it is alive
const press = async (p) => { await p.evaluate(() => scrollTo({ top: 0, behavior: 'instant' })); await p.click('.ad .m', { delay: 120 }); await p.waitForSelector('.ad .m[data-live]', { state: 'attached', timeout: 30000 }) }
// how much has to arrive before the first machine is alive and the words are in their own letters. The press comes as early as it can
async function weight(phone) {
  let n; await run(async (p, seen) => { await p.waitForFunction(() => document.fonts.status === 'loaded'); await press(p); n = seen.reduce((a, x) => a + x[1], 0) }, { phone })
  const max = phone ? BUDGET.phone : BUDGET.laptop; must(n > 100 * KB, 'measured nothing'); must(n < max, `${n >> 10} KB before the first machine runs, the most is ${max >> 10}`); return `alive after ${n >> 10} KB`
}
// every page: no sideways scroll, no tiny text, no tiny buttons, nothing missing
async function pages(context, phone) {
  let count; await run(async (p, _, errors) => {
    const views = await p.evaluate(() => [...document.querySelectorAll('.view')].map((v) => v.dataset.view)); count = views.length
    for (const v of views) {
      await p.evaluate((v) => { location.hash = v }, v); await p.waitForTimeout(60); await settled(p)
      const h = await p.evaluate(() => document.documentElement.scrollHeight); for (let y = 0; y < h; y += 2500) { await p.evaluate((y) => scrollTo({ top: y, behavior: 'instant' }), y); await p.waitForTimeout(40) }
      const r = await p.evaluate(() => { const on = (e) => { const r = e.getBoundingClientRect(); return r.width && r.height && getComputedStyle(e).visibility !== 'hidden' }, reach = (e) => { e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2; return [-11.5, 0, 11.5].every((d) => e.contains(document.elementFromPoint(x, y + d))) }, // what a thumb really hits
          name = (e) => (e.className || e.id || e.textContent).toString().trim().slice(0, 24)
        scrollTo({ left: 400, top: scrollY, behavior: 'instant' }); const wide = scrollX; scrollTo({ left: 0, top: scrollY, behavior: 'instant' })
        return { wide, dead: [...document.querySelectorAll('a[href^="#"]')].filter((a) => a.hash && !document.querySelector(a.hash) && !document.querySelector(`[data-view="${a.hash.slice(1)}"]`)).map(name), small: [...document.querySelectorAll('p,a,span,h3,b,small,label,button')].filter((e) => on(e) && !e.closest('[aria-hidden],.post') && !e.childElementCount && e.textContent.trim() && parseFloat(getComputedStyle(e).fontSize) < 13).map(name), tiny: [...document.querySelectorAll('a,button,input')].filter((e) => on(e) && !e.closest('p') && e.getBoundingClientRect().height < 23.5 && !reach(e)).map(name) } })
      must(r.wide <= 0, `${v} scrolls sideways by ${r.wide} px`); must(!r.dead.length, `${v} has dead links: ${r.dead}`); must(!r.small.length, `${v} has tiny text: ${r.small}`); must(!r.tiny.length, `${v} has tiny buttons: ${r.tiny}`)
    } must(!errors.length, errors.join('; '))
  }, { phone, context }); return count + ' pages fit'
}

;(async () => {
  const want = process.argv.slice(2), todo = Object.entries(tests).filter(([n]) => !want.length || want.some((w) => n.toLowerCase().startsWith(w.toLowerCase()))); let failed = 0
  const worker = async () => { for (let t; (t = todo.shift());) { const [n, f] = t, at = Date.now(); try { const say = await f(); console.log(`ok    ${n.padEnd(13)} ${say} (${((Date.now() - at) / 1000).toFixed(0)} s)`) } catch (e) { failed++; console.log(`FAIL  ${n.padEnd(13)} ${e.message.split('\n')[0]}`) } } }
  await Promise.all([worker(), worker()]); console.log(failed ? `\n${failed} failed` : '\nall good'); process.exit(failed ? 1 : 0)
})()
