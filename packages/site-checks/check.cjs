// npm run check            everything
// node packages/site-checks/check.cjs weight scroll     only these
const fs = require('fs'), path = require('path'), { DIST, WEB } = require('./serve.cjs'), { run } = require('./browser.cjs')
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
  // every machine on the site is packed, comes alive, can be pressed, and settles again
  async machines() {
    const names = [...new Set([...fs.readFileSync(path.join(DIST, 'index.html'), 'utf8').matchAll(/data-m="(\w+)"/g)].map((m) => m[1]))]
    await run(async (p, _, errors) => {
      const bad = await p.evaluate(async (names) => {
        const { Seat, Workshop } = await import('./machines/workshop.js'), shop = Workshop.shared, bad = []; for (const s of [...shop.seats]) shop.seats.delete(s)
        for (const n of names) {
          const c = document.createElement('canvas'), s = new Seat(n, c, false, () => {}); s.visible = s.near = true; shop.add(s); s.fit(180); for (let i = 0; i < 400 && !s.shown; i++) await new Promise((r) => setTimeout(r, 25))
          const ink = () => c.getContext('2d').getImageData(0, 0, c.width, c.height).data.reduce((a, v, i) => a + (i % 4 === 3 && v > 200), 0); if (!s.shown || ink() < 300) { bad.push(n + ' is empty'); shop.seats.delete(s); continue }
          s.rig.press(); for (let i = 0; i < 60; i++) s.advance(1 / 60, false); s.rig.release(); for (let i = 0; i < 300; i++) s.advance(1 / 60, false); s.dirty = true; await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))
          if (ink() < 300 || [s.rig.x, s.rig.y, s.rig.zoom].some((q) => !Number.isFinite(q.x) || Math.abs(q.x - q.target) > .5)) bad.push(n + ' never settles'); shop.seats.delete(s)
        } return bad }, names); must(!bad.length, bad.join(', ')); must(!errors.length, errors.join())
    }); return names.length + ' machines work'
  },
  // the ad opens layer by layer, and starts again
  async layers() {
    await run(async (p, _, errors) => { const at = () => p.evaluate(() => [document.querySelector('.xray [aria-pressed=true]').textContent, ...[...document.querySelectorAll('.look .lay')].map((l) => l.style.visibility === 'hidden' ? 0 : 1)].join()), seen = []
      for (let i = 0; i < 4; i++) { await p.evaluate(() => document.querySelector('#look').click()); await p.waitForTimeout(3500); seen.push(await at()) }
      must(seen.map((s) => s.split(',')[0]).join() === 'Creative,Strategy,Sales,The ad', seen.join(' | ')); must(seen[2].endsWith('1,0,0,0'), 'the last layer is covered: ' + seen[2]); must(!errors.length, errors.join()) }); return 'all the way in and out'
  },
  // dark stays dark on the next visit
  async dark() { await run(async (p) => { await p.click('#lamp'); await p.reload(); await p.waitForFunction(() => document.querySelector('.m[data-live]'), null, { timeout: 40000 }); must(await p.evaluate(() => document.documentElement.dataset.theme === 'dark'), 'forgot it was dark'); await p.click('#lamp'); must(await p.evaluate(() => document.documentElement.dataset.theme === 'light'), 'stuck in the dark') }); return 'remembered' },
  // bad days: no WebGL, less motion asked for, the graphics card taken away
  async noWebGL() { await run(async (p, _, e) => { await p.waitForTimeout(800); must(await p.evaluate(() => !document.querySelector('.m[data-live]') && [...document.querySelectorAll('.look .m img')].every((i) => getComputedStyle(i).opacity === '1')), 'no stills'); must(!e.length, e.join()) }, { args: ['--disable-gpu', '--disable-webgl', '--disable-3d-apis'], live: false }); return 'shows the stills' },
  async lessMotion() { await run(async (p, _, e) => { const t = () => p.evaluate(() => document.querySelector('.glass').style.transform); await p.waitForTimeout(1500); const a = await t(); await p.waitForTimeout(900); must(a === await t(), 'the magnifying glass still moves'); must(!e.length, e.join()) }, { phone: true, context: { reducedMotion: 'reduce' } }); return 'stands still' },
  async lostCard() { await run(async (p, _, e) => {
    const n = await p.evaluate(async () => { const { Workshop } = await import('./machines/workshop.js'), x = Workshop.shared.gl.getExtension('WEBGL_lose_context'); x.loseContext(); await new Promise((r) => setTimeout(r, 300)); const n = document.querySelectorAll('.m[data-live]').length; x.restoreContext(); return n }); must(n === 0, n + ' machines did not fall back to their picture')
    await p.waitForFunction(() => document.querySelector('.m[data-live]'), null, { timeout: 30000 }); must(!e.length, e.join()) }); return 'falls back, then recovers' },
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
// how much has to arrive before the first machine is alive and the words are in their own letters
async function weight(phone) {
  let n; await run(async (p, seen) => { n = await (await p.waitForFunction(() => window.first, null, { timeout: 20000 })).jsonValue(); n = seen.filter(([u]) => n.includes(u.slice(1) || 'index.html')).reduce((a, x) => a + x[1], 0) },
    { phone, init: `const go=()=>{if(document.querySelector('.look [data-m=creative][data-live]')&&document.fonts.status==='loaded'){window.first=['index.html',...performance.getEntriesByType('resource').filter(e=>e.name.startsWith(location.origin)&&e.responseEnd).map(e=>e.name.replace(location.origin+'/',''))]}else setTimeout(go,30)};go()` })
  const max = phone ? BUDGET.phone : BUDGET.laptop; must(n > 100 * KB, 'measured nothing'); must(n < max, `${n >> 10} KB before the first machine runs, the most is ${max >> 10}`); return `alive after ${n >> 10} KB`
}
// every page: no sideways scroll, no tiny text, no tiny buttons, nothing missing
async function pages(context, phone) {
  let count; await run(async (p, _, errors) => {
    const views = await p.evaluate(() => [...document.querySelectorAll('.view')].map((v) => v.dataset.view)); count = views.length
    for (const v of views) {
      await p.evaluate((v) => { location.hash = v }, v); await p.waitForTimeout(350)
      const h = await p.evaluate(() => document.documentElement.scrollHeight); for (let y = 0; y < h; y += 2500) { await p.evaluate((y) => scrollTo({ top: y, behavior: 'instant' }), y); await p.waitForTimeout(40) }
      const r = await p.evaluate(() => { const on = (e) => { const r = e.getBoundingClientRect(); return r.width && r.height && getComputedStyle(e).visibility !== 'hidden' }, name = (e) => (e.className || e.id || e.textContent).toString().trim().slice(0, 24)
        scrollTo({ left: 400, top: scrollY, behavior: 'instant' }); const wide = scrollX; scrollTo({ left: 0, top: scrollY, behavior: 'instant' })
        return { wide, dead: [...document.querySelectorAll('a[href^="#"]')].filter((a) => a.hash && !document.querySelector(a.hash) && !document.querySelector(`[data-view="${a.hash.slice(1)}"]`)).map(name), small: [...document.querySelectorAll('p,a,span,h3,b,small,label,button')].filter((e) => on(e) && !e.closest('[aria-hidden],.post') && !e.childElementCount && e.textContent.trim() && parseFloat(getComputedStyle(e).fontSize) < 13).map(name), tiny: [...document.querySelectorAll('a,button,input')].filter((e) => on(e) && !e.closest('p') && e.getBoundingClientRect().height < 23.5).map(name) } })
      must(r.wide <= 0, `${v} scrolls sideways by ${r.wide} px`); must(!r.dead.length, `${v} has dead links: ${r.dead}`); must(!r.small.length, `${v} has tiny text: ${r.small}`); must(!r.tiny.length, `${v} has tiny buttons: ${r.tiny}`)
    } must(!errors.length, errors.join('; '))
  }, { phone, context }); return count + ' pages fit'
}

;(async () => {
  const want = process.argv.slice(2), todo = Object.entries(tests).filter(([n]) => !want.length || want.some((w) => n.toLowerCase().startsWith(w.toLowerCase()))); let failed = 0
  const worker = async () => { for (let t; (t = todo.shift());) { const [n, f] = t, at = Date.now(); try { const say = await f(); console.log(`ok    ${n.padEnd(13)} ${say} (${((Date.now() - at) / 1000).toFixed(0)} s)`) } catch (e) { failed++; console.log(`FAIL  ${n.padEnd(13)} ${e.message.split('\n')[0]}`) } } }
  await Promise.all([worker(), worker()]); console.log(failed ? `\n${failed} failed` : '\nall good'); process.exit(failed ? 1 : 0)
})()
