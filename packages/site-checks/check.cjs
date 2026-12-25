// npm run check            everything
// node packages/site-checks/check.cjs weight scroll     only these
const fs = require('fs'), path = require('path'), { DIST, WEB } = require('./serve.cjs'), { run } = require('./browser.cjs')
const must = (ok, why) => { if (!ok) throw new Error(why) }, KB = 1024
const BUDGET = { phone: 700 * KB, laptop: 1100 * KB, file: 600 * KB } // bytes needed before the page opens, and the heaviest single file

const tests = {
  // every file the page names is there, and none is too heavy
  async files() {
    const text = ['index.html', 'site.css', ...fs.readdirSync(DIST).filter((f) => f.endsWith('.js'))].map((f) => fs.readFileSync(path.join(DIST, f), 'utf8')).join('\n')
    const named = new Set([...text.matchAll(/(?:src="|href="|url\(|')(\.?\/?(?:img|snd)\/[\w./-]+\.\w+)/g)].map((m) => m[1].replace(/^\.\//, ''))); must(named.size > 50, 'found hardly any files, the pattern must be broken')
    const gone = [...named].filter((f) => !fs.existsSync(path.join(DIST, f))); must(!gone.length, 'missing: ' + gone)
    const fat = fs.readdirSync(path.join(DIST, 'img'), { recursive: true }).filter((f) => fs.statSync(path.join(DIST, 'img', f)).size > BUDGET.file); must(!fat.length, 'over 600 KB: ' + fat)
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
  // bad days: no WebGL, less motion asked for, one broken shader
  async noWebGL() { await run(async (p, _, e) => { must(await p.evaluate(() => document.documentElement.classList.contains('flat') && getComputedStyle(document.querySelector('#scene-hero')).backgroundImage !== 'none'), 'no still in the hero'); must(!e.length, e.join()) }, { args: ['--disable-gpu', '--disable-webgl', '--disable-3d-apis'] }); return 'shows the stills' },
  async lessMotion() { await run(async (p, _, e) => { await p.waitForTimeout(1200); const t = () => p.evaluate(async () => (await import('./meadow.js')).scenes[0].t); const a = await t(); await p.waitForTimeout(800); must(a === await t(), 'the hero still moves'); must(!e.length, e.join()) }, { phone: true, context: { reducedMotion: 'reduce' } }); return 'stands still' },
  async brokenShader() {
    await run(async (p) => { await p.evaluate(() => document.querySelector('#work').scrollIntoView({ behavior: 'instant' })); await p.waitForFunction(async () => (await import('./meadow.js')).scenes.some((s) => s.dead), null, { timeout: 30000 }); const all = await p.evaluate(async () => (await import('./meadow.js')).scenes.map((s) => [s.key, !!s.live, !!s.dead])); const hero = all.find((s) => /hero/.test(s[0])); must(hero && !hero[2], 'the hero died too: ' + JSON.stringify(all)) },
      { phone: true, init: `const c=WebGL2RenderingContext.prototype,s=c.shaderSource;c.shaderSource=function(x,t){s.call(this,x,t.includes('uniform vec4 T[')?'broken':t)}` }); return 'only that scene falls back'
  },
  // the loose petals live on the graphics card: they fly, they come down on water and stay there, and they survive losing the card
  async petals() {
    const r = await run2(async () => {
      const { GL } = await import('./render.js'), { Petals } = await import('./petals.js'), G = new GL(), g = G.g, P = new Petals({}), w = 400, h = 300, water = 120
      const go = (sec) => { for (let t = 0; t < sec; t += .04) P.move(G, .04, w, h, { t, water }) }, at = () => { const b = P.set[0].b, d = new Float32Array(P.n * 16); g.bindBuffer(g.ARRAY_BUFFER, b); g.getBufferSubData(g.ARRAY_BUFFER, 0, d); g.bindBuffer(g.ARRAY_BUFFER, null); const o = { up: 0, wet: 0 }; for (let i = 0; i < P.n; i++) if (d[i * 16 + 3] < d[i * 16 + 6]) d[i * 16 + 11] < 0 ? o.up++ : o.wet++; return o }
      const seen = () => { G.open(w, h); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT); P.draw(G, w, h, { t: 1, water }); const px = new Uint8Array(w * h * 4); g.readPixels(0, G.canvas.height - h, w, h, g.RGBA, g.UNSIGNED_BYTE, px); let n = 0; for (let i = 3; i < px.length; i += 4) n += px[i] > 40; return n }
      P.shed(200, 40, 30, 20, [1, .5, .7], 16); go(.6); const a = at(), drawn = seen(); go(6); const b = at(), x = g.getExtension('WEBGL_lose_context'); x.loseContext(); await new Promise((r) => setTimeout(r, 60)); x.restoreContext(); await new Promise((r) => setTimeout(r, 200)); P.shed(200, 40, 30, 20, [1, .5, .7], 16); go(.6); return { a, b, drawn, again: at().up, error: g.getError(), broken: !!P.broken }
    }); must(r.a.up === 20 && r.drawn > 300 && r.b.wet > 5 && r.again === 20 && !r.error && !r.broken, JSON.stringify(r)); return `${r.a.up} let go, ${r.b.wet} afloat`
  },
  // a thumb flicking down the page: nothing blanks, pops in or changes the page's height
  async scroll() {
    let said; await run(async (p, _, errors) => {
      await p.waitForTimeout(2500); const c = await p.context().newCDPSession(p), touch = (type, y) => c.send('Input.dispatchTouchEvent', { type, touchPoints: y === undefined ? [] : [{ x: 195, y }] })
      await p.evaluate(() => { const M = window.M = { blank: 0, pops: 0, height: 0, shift: 0 }; let H = document.documentElement.scrollHeight; new PerformanceObserver((l) => { for (const e of l.getEntries()) M.shift += e.value }).observe({ type: 'layout-shift' })
        const look = () => { const on = (r) => r.width > 30 && r.bottom > 90 && r.top < innerHeight - 90; for (const s of document.querySelectorAll('.scene')) if (on(s.getBoundingClientRect()) && !s.classList.contains('is-live') && getComputedStyle(s).backgroundImage === 'none' && s.id !== 'scene-moon') M.blank++; for (const i of document.images) if (on(i.getBoundingClientRect()) && !i.complete) M.pops++; const h = document.documentElement.scrollHeight; if (h !== H) { M.height++; H = h } requestAnimationFrame(look) }; look() })
      const from = Date.now(); while (Date.now() - from < 25000) { await touch('touchStart', 700); for (let y = 700; y > 150; y -= 55) { await touch('touchMove', y); await p.waitForTimeout(12) } await touch('touchEnd'); await p.waitForTimeout(80) }
      const m = await p.evaluate(() => ({ ...window.M, y: scrollY })); must(m.y > 1500, 'it hardly scrolled: ' + m.y); must(!m.blank && !m.pops && !m.height && m.shift < .01, JSON.stringify(m)); must(!errors.length, errors.join()); said = 'calm for ' + (m.y | 0) + ' px'
    }, { phone: true }); return said
  },
}
const run2 = async (fn) => { let r; await run(async (p, _, e) => { r = await p.evaluate(fn); must(!e.length, e.join()) }, {}); return r }
// how much has to arrive before the loader is told to open
async function weight(phone) {
  let n; const s = []; await run(async (p, seen) => { await p.waitForFunction(() => window.readyAt, null, { timeout: 60000 }); const t = await p.evaluate(() => window.needed); n = seen.filter(([u]) => t.includes(u.slice(1) || 'index.html')).reduce((a, x) => a + x[1], 0) },
    { phone, query: '?q=0', init: `let L;Object.defineProperty(window,'crafeedLoader',{get:()=>L,set(v){const f=v.ready;v.ready=()=>{if(!window.readyAt){window.readyAt=performance.now();window.needed=['index.html',...performance.getEntriesByType('resource').filter(e=>e.name.startsWith(location.origin)&&e.responseEnd).map(e=>e.name.replace(location.origin+'/',''))]}f()};L=v}})` })
  const max = phone ? BUDGET.phone : BUDGET.laptop; must(n > 100 * KB, 'measured nothing'); must(n < max, `${n >> 10} KB before it opens, the most is ${max >> 10}`); return `opens after ${n >> 10} KB`
}
// every page: no sideways scroll, no tiny text, no tiny buttons, nothing missing
async function pages(context, phone) {
  await run(async (p, _, errors) => {
    for (const v of ['home', 'story', 'results', 'customers']) {
      await p.evaluate((v) => document.querySelector(`a[href="#${v}"]`).click(), v); await p.waitForTimeout(1200)
      const h = await p.evaluate(() => document.documentElement.scrollHeight); for (let y = 0; y < h; y += 2500) { await p.evaluate((y) => scrollTo({ top: y, behavior: 'instant' }), y); await p.waitForTimeout(60) }
      const r = await p.evaluate(() => { const on = (e) => { const r = e.getBoundingClientRect(); return r.width && r.height && getComputedStyle(e).visibility !== 'hidden' }, name = (e) => (e.className || e.id || e.textContent).toString().trim().slice(0, 24)
        return { wide: document.documentElement.scrollWidth - innerWidth, dead: [...document.querySelectorAll('a[href^="#"]')].filter((a) => a.hash && !document.querySelector(a.hash) && !document.querySelector(`[data-view="${a.hash.slice(1)}"]`)).map(name), small: [...document.querySelectorAll('p,a,span,h3,b,small,label,button')].filter((e) => on(e) && !e.childElementCount && e.textContent.trim() && parseFloat(getComputedStyle(e).fontSize) < 13).map(name), tiny: [...document.querySelectorAll('a,button,input')].filter((e) => on(e) && !e.closest('p') && e.getBoundingClientRect().height < 23.5).map(name) } })
      must(r.wide <= 0, `${v} scrolls sideways by ${r.wide} px`); must(!r.dead.length, `${v} has dead links: ${r.dead}`); must(!r.small.length, `${v} has tiny text: ${r.small}`); must(!r.tiny.length, `${v} has tiny buttons: ${r.tiny}`)
    } must(!errors.length, errors.join('; '))
  }, { phone, context }); return 'four pages fit'
}

;(async () => {
  const want = process.argv.slice(2), todo = Object.entries(tests).filter(([n]) => !want.length || want.some((w) => n.toLowerCase().startsWith(w.toLowerCase()))); let failed = 0
  const worker = async () => { for (let t; (t = todo.shift());) { const [n, f] = t, at = Date.now(); try { const say = await f(); console.log(`ok    ${n.padEnd(13)} ${say} (${((Date.now() - at) / 1000).toFixed(0)} s)`) } catch (e) { failed++; console.log(`FAIL  ${n.padEnd(13)} ${e.message.split('\n')[0]}`) } } }
  await Promise.all([worker(), worker()]); console.log(failed ? `\n${failed} failed` : '\nall good'); process.exit(failed ? 1 : 0)
})()
