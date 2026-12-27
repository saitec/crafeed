// npm run film             films the built site: docs/film/*.mp4 (laptop and phone) and docs/gifs/*.gif
// node packages/site-checks/film.cjs laptop-layers     films only scenes that match. Films are only joined on a full run
// The page's clock is stepped one frame at a time, so the film is smooth however slow the computer is. Needs ffmpeg.
const path = require('path'), fs = require('fs'), os = require('os'), { spawn, execFileSync } = require('child_process'), { run } = require('./browser.cjs')
const DOCS = path.join(__dirname, '../../docs'), FILM = path.join(DOCS, 'film'), GIFS = path.join(DOCS, 'gifs'), TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'film-')), FPS = 30
for (const d of [FILM, GIFS]) fs.mkdirSync(d, { recursive: true })
const ease = (t) => t * t * (3 - 2 * t)

// what happens in each scene. c is the camera crew below
const SCENES = {
  top: { at: '.ad', do: async (c, phone) => { await c.wait(.4); await c.feed('love'); await c.wait(1); await c.feed('heart'); await c.wait(.9); await c.feed('story', 0); await c.wait(.4); await c.feed('roll'); await c.wait(1.1); await c.feed('love'); await c.wait(1); await c.feed('save'); await c.wait(.5); await c.pull(-420); await c.wait(1); await c.feed('love'); await c.wait(1.3); if (!phone) { await c.point('.grow'); await c.wait(1.6) } } },
  layers: { at: '#layers', do: async (c, phone) => { await c.wait(.7); await c.press('.part:nth-child(1) .m', .3); await c.wait(2.6); if (phone) { await c.swipe('#train', 1); await c.wait(.3); await c.press('.part:nth-child(2) .m', .3); await c.wait(1.8); await c.swipe('#train', 1); await c.wait(.3) } await c.press('.part:nth-child(3) .m', .3); await c.wait(2.6) } },
  sorter: { at: '#sort .wide', do: async (c) => { await c.wait(.5); await c.press('#sort .wide .m', .5); await c.wait(3.4) } },
  monday: { at: '#monday', do: async (c) => { await c.wait(.5); await c.press('#monday .m', .3); await c.wait(1.6); await c.press('#monday .m', .3); await c.wait(1.8) } },
  services: { at: '.do', do: async (c) => { await c.wait(.5); for (const i of [1, 2, 3, 5]) { await c.press(`.do .tool >> nth=${i}`, .2); await c.wait(1.1) } await c.wait(.5) } },
  results: { at: '.proof', foot: '.story', do: async (c) => { await c.wait(.8); for (const i of [2, 3, 4]) { await c.press(`.story .pick button:nth-of-type(${i})`); await c.wait(1.5) } } },
  customers: { at: '#table', do: async (c) => { await c.wait(.5); await c.toss('petsy', 120, 170); await c.wait(1); await c.toss('perfora', -230, 60); await c.wait(1); await c.toss('phool', 60, 190); await c.wait(1.2); await c.scroll('#tidy'); await c.wait(.2); await c.press('#tidy'); await c.wait(1.8) } },
  pages: { do: async (c, phone) => { await c.wait(.4); if (phone) { await c.press('#burger'); await c.wait(.5) } await c.press('#nav a[href="#work"]'); await c.wait(2.4); if (phone) { await c.press('#burger'); await c.wait(.5) } await c.press('#nav a[href="#services"]'); await c.wait(2.4); await c.press('.brand'); await c.wait(2.2) } },
}
const LEAVE_OUT = { phone: ['results', 'monday'] }

async function film(kind, name) {
  const phone = kind === 'phone', s = SCENES[name], file = path.join(TMP, `${kind}-${name}.mp4`)
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', FPS, '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', file], { stdio: ['pipe', 'inherit', 'inherit'] }), done = new Promise((ok, no) => ff.on('close', (n) => n ? no(new Error('ffmpeg failed on ' + name)) : ok()))
  await run(async (p, _, errors) => {
    await p.waitForTimeout(2500)
    // the part we film sits in the middle, or, if it is taller than the screen, with its foot just above the bottom edge
    if (s.at) await p.evaluate(([at, foot]) => { const e = document.querySelector(`[data-view="home"] ${at}, main > ${at}`), f = foot && document.querySelector(foot); if (!e) throw new Error('no ' + at); const y = (q) => q.getBoundingClientRect().top + scrollY
      scrollTo({ top: foot && y(f) + f.offsetHeight - y(e) > innerHeight - 80 ? y(f) + f.offsetHeight + 24 - innerHeight : y(e) - Math.max(80, (innerHeight + 70 - e.offsetHeight) / 2), behavior: 'instant' }) }, [s.at, s.foot ?? ''])
    await p.waitForTimeout(2500)
    await p.evaluate((phone) => { const d = document.createElement('div'); d.id = 'hand'; d.style.cssText = 'position:fixed;left:0;top:0;z-index:99999;pointer-events:none;will-change:transform'
      d.innerHTML = phone ? '<i style="display:block;width:44px;height:44px;margin:-22px;border-radius:50%;background:#8886;border:2px solid #fff9;box-sizing:border-box"></i>' : '<svg width="26" height="32" viewBox="0 0 26 32" style="display:block;filter:drop-shadow(0 2px 3px #0005)"><path d="M3 2v22l5.6-5.1 3.7 8.6 4.3-1.8-3.7-8.5h7.6z" fill="#111" stroke="#fff" stroke-width="2" stroke-linejoin="round"/></svg>'; document.body.append(d) }, phone)
    let x = p.viewportSize().width * .52, y = p.viewportSize().height * .8, down = 0, n = 0
    await p.clock.pauseAt(new Date(Date.now() + 500))
    const frame = async () => {
      await p.evaluate(([x, y, k, phone]) => { const h = document.getElementById('hand'); h.style.transform = `translate(${x}px,${y}px) scale(${k ? .86 : 1})`; if (phone) h.style.opacity = k ? 1 : .0 }, [x, y, down, phone])
      const ms = Math.round((n + 1) * 1000 / FPS) - Math.round(n * 1000 / FPS); n++
      await p.clock.runFor(ms)
      // transitions don't follow the page's clock, so they are moved by hand
      await p.evaluate((ms) => { for (const a of document.getAnimations()) { if (a.playState === 'running') a.pause(); const end = a.effect.getComputedTiming().endTime, to = (a.currentTime ?? 0) + ms; if (to >= end) a.finish(); else a.currentTime = to } }, ms)
      const b = await p.screenshot({ type: 'jpeg', quality: 96, timeout: 90000 }); if (!ff.stdin.write(b)) await new Promise((ok) => ff.stdin.once('drain', ok))
    }
    const spot = async (sel) => { const b = await p.locator(sel).first().boundingBox({ timeout: 5000 }), v = p.viewportSize(); if (!b) throw new Error('nothing at ' + sel); if (b.y + b.height / 2 > v.height || b.y < 0) throw new Error(sel + ' is off the screen, so nobody would see it pressed'); return [b.x + b.width / 2, b.y + b.height / 2] }
    const move = async (to, secs) => { const from = [x, y], N = Math.max(1, Math.round(secs * FPS)); for (let i = 1; i <= N; i++) { const k = ease(i / N); x = from[0] + (to[0] - from[0]) * k; y = from[1] + (to[1] - from[1]) * k; await p.mouse.move(x, y); await frame() } }
    const wait = async (secs) => { for (let i = 0; i < secs * FPS; i++) await frame() }
    const S = require('../../apps/web/site/machines/sheets.json').feed, onFeed = async ([a, b]) => { const r = await p.locator('.ad .m').boundingBox(), [x0, y0, x1, y1] = S.bounds; return [r.x + (a - x0) / (x1 - x0) * r.width, r.y + (b - y0) / (y1 - y0) * r.height] }
    const c = { wait,
      feed: async (what, i) => { const q = S.at[what]; await move(await onFeed(i === undefined ? q : q[i]), .55); down = 1; await p.mouse.down(); await wait(.12); down = 0; await p.mouse.up(); await frame() },
      point: async (sel) => { await move(await spot(sel), .6) },
      pull: async (d) => { const a = await onFeed([330, 790]), b = await onFeed([330, 790 + d]); await move(a, .4); down = 1; await p.mouse.down(); await move(b, .45); down = 0; await p.mouse.up(); await frame() },
      press: async (sel, hold = .1) => { await move(await spot(sel), .6); down = 1; await p.mouse.down(); await wait(hold); down = 0; await p.mouse.up(); await frame() },
      scroll: async (sel) => { const by = await p.evaluate((q) => Math.max(0, document.querySelector(q).getBoundingClientRect().bottom + 60 - innerHeight), sel), top = await p.evaluate(() => scrollY); for (let i = 1; i <= 24; i++) { await p.evaluate((t) => scrollTo({ top: t, behavior: 'instant' }), top + by * ease(i / 24)); await frame() } },
      swipe: async (sel, way) => { const from = await p.evaluate((q) => { const e = document.querySelector(q); e.style.scrollSnapType = 'none'; return e.scrollLeft }, sel), by = way * p.viewportSize().width * .82; for (let i = 1; i <= 20; i++) { await p.evaluate(([q, t]) => document.querySelector(q).scrollTo({ left: t, behavior: 'instant' }), [sel, from + by * ease(i / 20)]); await frame() } },
      toss: async (name, dx, dy) => { const a = await spot(`#table .m[data-m="${name}"]`), k = phone ? .45 : 1; await move(a, .5); down = 1; await p.mouse.down(); const N = 9; for (let i = 1; i <= N; i++) { x = a[0] + dx * k * (i / N) ** 1.6; y = a[1] + dy * k * (i / N) ** 1.6; await p.mouse.move(x, y); await frame() } down = 0; await p.mouse.up(); await frame() } }
    await s.do(c, phone); if (errors.length) throw new Error(errors[0])
  }, { phone, clock: true, context: phone ? { deviceScaleFactor: 2, hasTouch: false } : { viewport: { width: 1440, height: 810 }, deviceScaleFactor: 4 / 3 } })
  ff.stdin.end(); await done; console.log(`${kind}-${name}`); return file
}
const gif = (from, name, width) => { const to = path.join(GIFS, `${name}.gif`); execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', from, '-vf', `fps=15,scale=${width}:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=200:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle`, to]); console.log(`${name}.gif ${(fs.statSync(to).size / 1e6).toFixed(1)} MB`) }
;(async () => {
  const only = process.argv[2] && new RegExp(process.argv[2]), jobs = [], made = {}
  for (const kind of ['laptop', 'phone']) for (const n of Object.keys(SCENES)) if (!LEAVE_OUT[kind]?.includes(n) && (!only || only.test(`${kind}-${n}`))) jobs.push([kind, n])
  const all = [...jobs], worker = async () => { for (let j; (j = jobs.shift());) made[j.join('-')] = await film(...j) }
  await Promise.all([worker(), worker(), worker()])
  for (const [kind, n] of all) gif(made[`${kind}-${n}`], `${kind}-${n}`, kind === 'phone' ? 320 : 800)
  if (!only) for (const kind of ['laptop', 'phone']) { const list = path.join(TMP, kind + '.txt'), to = path.join(FILM, `${kind}.mp4`)
    fs.writeFileSync(list, all.filter((j) => j[0] === kind).map((j) => `file '${made[j.join('-')]}'`).join('\n'))
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, '-c:v', 'libx264', '-crf', '21', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', to]); execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', '2', '-i', to, '-frames:v', '1', '-q:v', '3', path.join(FILM, `${kind}.jpg`)]); console.log(`${kind}.mp4 ${(fs.statSync(to).size / 1e6).toFixed(1)} MB`) }
  fs.rmSync(TMP, { recursive: true, force: true })
})().catch((e) => { console.error(e.message); process.exit(1) })
