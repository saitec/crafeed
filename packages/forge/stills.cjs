// node packages/forge/stills.cjs [names]   The pictures the page is made of: every machine at rest, by day (.still) and by night (.dark), plus a small one of each (.i) for beside words. The big ones come in half size too (.m) for phones.
// They are painted by the very code that runs the live ones, so nothing shifts when a machine wakes up. Run it after pack.py.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'), { serve, WEB } = require('../site-checks/serve.cjs')
const OUT = path.join(WEB, 'site/machines'), SHEETS = JSON.parse(fs.readFileSync(path.join(OUT, 'sheets.json'))), want = process.argv.slice(2), names = Object.keys(SHEETS).filter((n) => n !== 'frame' && (!want.length || want.includes(n)))
const BIG = 'feed play knight tag mac sorter calendar chai flame mark'.split(' '), width = (n) => { const w = SHEETS[n].cell[0] + 128; return Math.round(w * ('feed play knight tag'.split(' ').includes(n) ? 2 : BIG.includes(n) ? 1.5 : w > 700 ? 1 : 1.2)) }
;(async () => {
  fs.cpSync(path.join(WEB, 'site'), path.join(WEB, 'dist'), { recursive: true }); fs.writeFileSync(path.join(WEB, 'dist/machines/sheets.js'), 'export default ' + JSON.stringify(SHEETS)); const s = await serve(), b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage(), tmp = fs.mkdtempSync('/tmp/stills-')
  p.on('pageerror', (e) => console.error(e.message)); await p.route('**/blank', (r) => r.fulfill({ contentType: 'text/html', body: '<!DOCTYPE html>' })); await p.goto(s.url + 'blank')
  for (const n of names) {
    const got = await p.evaluate(async ([n, w]) => {
      const { Seat, Workshop } = await import('/machines/workshop.js'), shop = Workshop.shared; shop.boot(); shop.stop(); const o = []
      for (const [dark, size] of [[0, w], [1, w], [0, 340], [1, 340]]) {
        const c = document.createElement('canvas'), q = new Seat(n, c, () => {}); q.fit(size); shop.dark = shop.darkGoal = dark; if (n === 'bulb') { q.rig.lit = !dark; q.advance(2, true) }
        for (let i = 0; i < 400 && !(shop.fetchSheet(n, 'big'), shop.tex.get(n).big); i++) { await new Promise((r) => setTimeout(r, 20)); shop.jobs.splice(0).forEach((j) => j()) }
        shop.paint([q]); o.push(c.toDataURL('image/png').split(',')[1])
      } return o }, [n, width(n)])
    got.forEach((g, i) => fs.writeFileSync(path.join(tmp, `${n}.${['still', 'dark', 'still.i', 'dark.i'][i]}.png`), Buffer.from(g, 'base64'))); process.stdout.write(n + ' ')
  }
  await b.close(); s.close()
  execFileSync('python3', ['-I', '-c', `import sys,os\nfrom PIL import Image\nd,o,b=sys.argv[1:]\nfor f in os.listdir(d): \n i=Image.open(d+'/'+f); k=dict(quality=80,method=6,alpha_quality=82); i.save(o+'/'+f[:-4]+'.webp',**k)\n if f.split('.')[0] in b.split() and '.i.' not in f: i.resize((i.width*5//8,i.height*5//8),Image.LANCZOS).save(o+'/'+f[:-4]+'.m.webp',**k)`, tmp, OUT, BIG.join(' ')]); fs.rmSync(tmp, { recursive: true }); console.log('\ndone')
})()
