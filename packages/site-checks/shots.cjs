// npm run shots            every screenshot in docs/screenshots, taken again from the built site
// node packages/site-checks/shots.cjs phone     only names that match "phone"
const path = require('path'), fs = require('fs'), { run } = require('./browser.cjs')
const OUT = path.join(__dirname, '../../docs/screenshots'); fs.mkdirSync(OUT, { recursive: true })
// name: [page, where to stop: a selector, or how far down as a share of the page, screens past that]
const STOPS = { 'home-daisies': ['home', 0], 'home-underground': ['home', '#hero', 1.1], 'home-ray': ['home', '#hero', 1.7], 'home-numbers': ['home', '#scene-gold'], 'home-closer': ['home', '#cards'], 'home-card': ['home', '#cards', 1.6], 'home-card-two': ['home', '#cards', 3.4], 'home-founders': ['home', '#pond'], 'home-brands': ['home', '#pond', 1.6], 'home-form': ['home', '#form'], 'home-night': ['home', 1],
  'story-top': ['story', 0], 'story-middle': ['story', .4], 'results-top': ['results', 0], 'results-middle': ['results', .35], 'results-ads': ['results', .7], 'customers-top': ['customers', 0], 'customers-middle': ['customers', .5] }
;(async () => {
  const only = process.argv[2] || '.', jobs = []
  for (const phone of [false, true]) for (const v of ['home', 'story', 'results', 'customers']) { const stops = Object.entries(STOPS).filter(([n, s]) => s[0] === v && `${phone ? 'phone' : 'laptop'}-${n}`.match(new RegExp(only))); if (stops.length) jobs.push([phone, v, stops]) }
  const worker = async () => { for (let j; (j = jobs.shift());) { const [phone, v, stops] = j
    await run(async (p) => { await p.evaluate((v) => document.querySelector(`a[href="#${v}"]`).click(), v); await p.waitForTimeout(1500)
      for (const [name, [, at, more = 0]] of stops) {
        await p.evaluate(([at, more]) => { const e = typeof at === 'string' && document.querySelector(at), y = e ? e.getBoundingClientRect().top + scrollY - (e.offsetHeight < innerHeight ? (innerHeight - e.offsetHeight) / 2 : 0) : (at || 0) * (document.documentElement.scrollHeight - innerHeight); scrollTo({ top: y + more * innerHeight, behavior: 'instant' }) }, [at, more])
        await p.waitForTimeout(6000); const f = `${phone ? 'phone' : 'laptop'}-${name}.jpg`; await p.screenshot({ path: path.join(OUT, f), type: 'jpeg', quality: 82, timeout: 60000 }); console.log(f) } }, { phone, query: phone ? '?q=1' : '?q=0', context: { deviceScaleFactor: phone ? 2 : 1 } }) } }
  await Promise.all([worker(), worker()])
})().catch((e) => { console.error(e.message); process.exit(1) })
