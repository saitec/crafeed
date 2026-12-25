// Opens the built site like a visitor would. Change DIST and PAGES, then add the one thing this site exists to do.
const http = require('http'), fs = require('fs'), path = require('path'), { chromium } = require('playwright')
const DIST = path.join(__dirname, '../../apps/web/dist'), PAGES = ['index.html'], HEAVIEST = 600 * 1024
// A site that switches pages by hash needs its own rule for dead links: here, a [data-view] counts as a target.
const TYPE = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', svg: 'image/svg+xml', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg' }
const must = (ok, why) => { if (!ok) throw new Error(why) }

;(async () => {
  const server = http.createServer((q, r) => { const f = path.join(DIST, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')); if (!f.startsWith(DIST) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.statusCode = 404; return r.end() } r.setHeader('content-type', TYPE[path.extname(f).slice(1)] || ''); r.end(fs.readFileSync(f)) })
  await new Promise((ok) => server.listen(0, ok)); const url = `http://localhost:${server.address().port}/`, browser = await chromium.launch(); let failed = 0
  const check = async (name, f) => { try { await f(); console.log('ok    ' + name) } catch (e) { failed++; console.log('FAIL  ' + name + '  ' + e.message.split('\n')[0]) } }

  await check('files', async () => { const fat = fs.readdirSync(DIST, { recursive: true }).filter((f) => fs.statSync(path.join(DIST, f)).isFile() && fs.statSync(path.join(DIST, f)).size > HEAVIEST); must(!fat.length, 'too heavy: ' + fat) })
  for (const width of [360, 1440]) for (const name of PAGES) await check(`${name} at ${width}`, async () => {
    const p = await browser.newPage({ viewport: { width, height: 800 } }), errors = []
    try {
      p.on('pageerror', (e) => errors.push(e.message)); p.on('response', (r) => r.status() > 399 && errors.push('missing ' + r.url().replace(url, '')))
      await p.goto(url + name); await p.waitForTimeout(500)
      const r = await p.evaluate(() => ({ wide: document.documentElement.scrollWidth - innerWidth, dead: [...document.querySelectorAll('a[href^="#"]')].filter((a) => a.hash && !document.getElementById(a.hash.slice(1)) && !document.querySelector(`[data-view="${a.hash.slice(1)}"]`)).map((a) => a.hash) }))
      must(r.wide <= 0, `scrolls sideways by ${r.wide} px`); must(!r.dead.length, 'dead links: ' + r.dead); must(!errors.length, errors.join('; '))
    } finally { await p.close() }
  })
  await browser.close(); server.close(); console.log(failed ? `\n${failed} failed` : '\nall good'); process.exit(failed ? 1 : 0)
})()
