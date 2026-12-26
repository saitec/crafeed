// A tiny server for apps/web/dist. Run on its own (npm run dev) it also rebuilds when a source file changes.
const http = require('http'), fs = require('fs'), path = require('path'), zlib = require('zlib'), { execFileSync } = require('child_process')
const WEB = path.join(__dirname, '../../apps/web'), DIST = path.join(WEB, 'dist')
const TYPE = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', svg: 'image/svg+xml', webp: 'image/webp', mp3: 'audio/mpeg', woff2: 'font/woff2', txt: 'text/plain' }
const serve = (port = 0, seen = () => {}) => new Promise((ok) => {
  const s = http.createServer((q, r) => {
    const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(DIST, u === '/' ? 'index.html' : u), e = path.extname(f).slice(1)
    if (!f.startsWith(DIST) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.statusCode = 404; return r.end() }
    let b = fs.readFileSync(f); const h = { 'content-type': TYPE[e] || 'application/octet-stream', 'cache-control': 'no-cache' }
    if (/html|js|css|svg/.test(e)) { b = zlib.gzipSync(b); h['content-encoding'] = 'gzip' } // what a real host does, so weights are honest
    seen(u, b.length); r.writeHead(200, h); r.end(b)
  }).listen(port, () => ok(Object.assign(s, { url: `http://localhost:${s.address().port}/` })))
})
module.exports = { serve, DIST, WEB }
if (require.main === module) {
  const build = () => { try { process.stdout.write(execFileSync('python3', [path.join(WEB, 'build.py')])) } catch (e) { console.error(String(e.stderr || e.message)) } }
  build(); serve(+process.env.PORT || 5173).then((s) => console.log('Crafeed is at ' + s.url))
  let t; for (const p of ['site', 'build.py', 'words.py', 'reading']) fs.watch(path.join(WEB, p), { recursive: true }, () => { clearTimeout(t); t = setTimeout(build, 200) })
}
