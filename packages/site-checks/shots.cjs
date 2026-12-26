// npm run shots            every screenshot in docs/screenshots, taken again from the built site
// node packages/site-checks/shots.cjs phone     only names that match "phone"
const path = require('path'), fs = require('fs'), { run } = require('./browser.cjs')
const OUT = path.join(__dirname, '../../docs/screenshots'); fs.mkdirSync(OUT, { recursive: true })
// name: [page, where to stop, dark, what to do first]
const STOPS = { 'home-top': ['home', 0], 'home-inside': ['home', 0, false, () => document.querySelectorAll('.xray .dial button')[1].click()], 'home-layers': ['home', '#stack'], 'home-sorter': ['home', '#sort .big'], 'home-services': ['home', '#do'], 'home-results': ['home', '.proof .split'], 'home-founders': ['home', '#words'], 'home-score': ['home', '.way:nth-child(3)', false, () => document.querySelectorAll('.bet button')[0].click()], 'home-shelf': ['home', '.rail'], 'home-customers': ['home', '#shelf .logos'], 'home-ways': ['home', '.way:nth-child(2)'], 'home-monday': ['home', '.way:nth-child(4)'], 'home-note': ['home', '#contact'], 'home-roast': ['home', '#contact', false, () => document.querySelector('#k-audit').click()], 'home-end': ['home', 'footer'],
  'dark-top': ['home', 0, true], 'dark-sorter': ['home', '#sort .big', true], 'dark-services': ['home', '#do', true], 'dark-results': ['home', '.proof .split', true], 'dark-customers': ['home', '#shelf .logos', true], 'dark-note': ['home', '#contact', true],
  'work': ['work', 0], 'work-ads': ['work', '#ads'], 'case': ['cosmix', 0], 'case-pictures': ['cosmix', '.tale .pics'], 'customers': ['customers', 0], 'customers-shelves': ['customers', '.aisles'], 'services': ['services', 0], 'how': ['how', 0], 'how-life': ['how', '.life'], 'about': ['about', 0], 'reading': ['reading', 0], 'questions': ['questions', 0] }
;(async () => {
  const only = new RegExp(process.argv[2] || '.'), jobs = []
  for (const phone of [false, true]) for (const [n, s] of Object.entries(STOPS)) if (only.test(`${phone ? 'phone' : 'laptop'}-${n}`)) jobs.push([phone, n, ...s])
  const worker = async () => { for (let j; (j = jobs.shift());) { const [phone, name, v, at, dark, first] = j
    await run(async (p) => {
      await p.waitForTimeout(3000)
      if (first) await p.evaluate(first)
      await p.evaluate(([v, at]) => { const e = typeof at === 'string' && document.querySelector(`[data-view="${v}"] ${at}, main > ${at}, body > ${at}`); if (e) scrollTo({ top: e.getBoundingClientRect().top + scrollY - Math.max(90, (innerHeight + 76 - e.offsetHeight) / 2), behavior: 'instant' }) }, [v, at])
      await p.waitForTimeout(5000); const f = `${phone ? 'phone' : 'laptop'}-${name}.jpg`; await p.screenshot({ path: path.join(OUT, f), type: 'jpeg', quality: 84, timeout: 90000 }); console.log(f) }, { phone, live: false, hash: '#' + v, init: `localStorage.setItem('crafeed-lamp','${dark ? 'dark' : 'light'}')`, context: { deviceScaleFactor: 2 } }) } }
  await Promise.all([worker(), worker()])
})().catch((e) => { console.error(e.message); process.exit(1) })
