// Opens the built site in Chromium. run(async (page, seen) => {...}, { phone, query, hash, init, context })
const { chromium } = require('playwright'), { serve } = require('./serve.cjs')
const PHONE = { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 }, LAPTOP = { viewport: { width: 1440, height: 900 } }
async function run(fn, { phone, query = '', hash = '', init, clock, context = {}, args = [], dark } = {}) {
  const seen = [], s = await serve(0, (u, n) => seen.push([u, n])), b = await chromium.launch({ args: args.length ? args : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] })
  const c = await b.newContext({ ...(phone ? PHONE : LAPTOP), colorScheme: dark ? 'dark' : 'light', ...context }), p = await c.newPage(), errors = []
  p.on('pageerror', (e) => errors.push(e.message)); p.on('response', (r) => r.status() > 399 && errors.push('missing ' + r.url().replace(s.url, '')))
  try {
    if (clock) await p.clock.install(); if (init) await p.addInitScript(init); await p.goto(s.url + query + hash, { waitUntil: 'commit' })
    await p.waitForFunction(() => document.readyState === 'complete', null, { timeout: 60000 })
    if (!clock) await settled(p)
    await fn(p, seen, errors)
  } finally { await b.close(); s.close() }
}
/** the sheet that turns the pages has left the screen */
const settled = (p) => p.waitForFunction(() => !document.querySelector('#veil.on') && !document.documentElement.classList.contains('wait'), null, { timeout: 20000 })
module.exports = { run, settled, PHONE, LAPTOP }
