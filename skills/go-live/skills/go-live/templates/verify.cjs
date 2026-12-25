// Is the live site exactly what we built? Compares every file, and waits while the host catches up.
// node packages/site-checks/verify.cjs [address] [minutes to wait, default 6]
const DIST = require('path').join(__dirname, '../../apps/web/dist')
const { createHash } = require('crypto'), fs = require('fs'), path = require('path')
const base = (process.argv[2] || 'https://OWNER.github.io/REPO/').replace(/\/?$/, '/'), end = Date.now() + (+process.argv[3] || 6) * 60000, hash = (b) => createHash('sha256').update(b).digest('hex')
const files = fs.readdirSync(DIST, { recursive: true, withFileTypes: true }).filter((f) => f.isFile() && !f.name.startsWith('.')).map((f) => path.relative(DIST, path.join(f.parentPath, f.name)).split(path.sep).join('/'))
const same = async (f) => { try { const r = await fetch(`${base}${f}?v=${Date.now()}`, { cache: 'no-store', signal: AbortSignal.timeout(30000) }); return r.ok && hash(Buffer.from(await r.arrayBuffer())) === hash(fs.readFileSync(path.join(DIST, f))) } catch { return false } }
const round = async (list) => { const bad = [], todo = [...list]; await Promise.all(Array.from({ length: 12 }, async () => { for (let f; (f = todo.pop());) if (!(await same(f))) bad.push(f) })); return bad }
;(async () => {
  let bad = await round(files); while (bad.length && Date.now() < end) { console.log(`${bad.length} of ${files.length} files not there yet, waiting`); await new Promise((r) => setTimeout(r, 10000)); bad = await round(bad) }
  if (bad.length) { console.error('NOT LIVE: ' + bad.slice(0, 20)); process.exit(1) } console.log(`Live: all ${files.length} files at ${base} are the ones we built`)
})()
