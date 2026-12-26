// Opens the built site in Chromium. run(async (page, seen) => {...}, { phone, query, hash, init, context })
const { chromium } = require('playwright'), { serve } = require('./serve.cjs')
const PHONE = { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 }, LAPTOP = { viewport: { width: 1440, height: 900 } }
async function run(fn, { phone, query = '', hash = '', init, context = {}, args = [], live = true } = {}) {
  const seen = [], s = await serve(0, (u, n) => seen.push([u, n])), b = await chromium.launch({ args: args.length ? args : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] })
  const c = await b.newContext({ ...(phone ? PHONE : LAPTOP), ...context }), p = await c.newPage(), errors = []
  p.on('pageerror', (e) => errors.push(e.message)); p.on('response', (r) => r.status() > 399 && errors.push('missing ' + r.url().replace(s.url, '')))
  try {
    if (init) await p.addInitScript(init); await p.goto(s.url + query + hash, { waitUntil: 'commit' })
    await p.waitForFunction((live) => document.readyState === 'complete' && (!live || document.querySelector('.m[data-live]')), live, { timeout: 60000 })
    await fn(p, seen, errors)
  } finally { await b.close(); s.close() }
}
module.exports = { run, PHONE, LAPTOP }
