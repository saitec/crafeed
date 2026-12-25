// The one WebGL 2 context every scene shares: programs, pictures, and how sharp to draw. It asks for nothing a phone might not have.
// A program that fails takes down the one scene that uses it, never the page.
const LOW = /swiftshader|llvmpipe|software|basic render/i, SET = { grain: 1, edges: 1 }
export class GL {
  constructor() {
    const c = this.canvas = document.createElement('canvas'), g = this.g = c.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' })
    if (!g) throw new Error('WebGL 2 is not available')
    const info = g.getExtension('WEBGL_debug_renderer_info'); this.who = String(g.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : g.RENDERER)); let kept = null, set = {}; try { kept = localStorage.getItem('crafeed-quality'); set = JSON.parse(localStorage.getItem('crafeed-picture') || '{}') } catch {}
    const say = new URLSearchParams(location.search).get('q') ?? kept; this.set = { ...SET, ...set }; this.locked = say !== null; this.res = 1; this.view = this.peek = 0
    this.best = this.level = say !== null ? Math.max(0, Math.min(3, +say || 0)) : LOW.test(this.who) ? 0 : matchMedia('(pointer:coarse)').matches ? 2 : 3; this.boot()
    // phones take the graphics card away from a page in the background. Build everything again when it comes back
    c.addEventListener('webglcontextlost', (e) => { e.preventDefault(); this.lost = true }); c.addEventListener('webglcontextrestored', () => { this.boot(); this.lost = false; this.onback?.() })
  }
  boot() { this.progs = {}; this.made = {}; this.queue = []; this.pumping = false; this.tex = {}; this.cur = null; this.va = this.g.createVertexArray(); this.g.bindVertexArray(this.va) }
  // start building a program without waiting for it. The graphics driver does the work on its own threads
  begin(name, v, f, feed) { if (this.made[name] || this.lost) return this.made[name]; const g = this.g, P = g.createProgram(), sh = [[g.VERTEX_SHADER, v], [g.FRAGMENT_SHADER, f]].map(([k, s]) => { const x = g.createShader(k); g.shaderSource(x, s); g.compileShader(x); g.attachShader(P, x); return x }); if (feed) g.transformFeedbackVaryings(P, feed, g.INTERLEAVED_ATTRIBS); g.linkProgram(P); return this.made[name] = { P, sh } }
  // resolves when all of these have been built
  built(names) { const ext = this.g.getExtension('KHR_parallel_shader_compile'); if (!ext) return Promise.resolve(); return new Promise((ok) => { const look = () => this.lost || names.every((n) => !this.made[n] || this.g.getProgramParameter(this.made[n].P, ext.COMPLETION_STATUS_KHR)) ? ok() : setTimeout(look, 30); look() }) }
  prog(name, v, f, feed) {
    const had = this.progs[name]; if (had) return had; const g = this.g, { P, sh } = this.begin(name, v, f, feed)
    if (!g.getProgramParameter(P, g.LINK_STATUS) && !g.isContextLost()) throw new Error(name + ': ' + (sh.map((x) => g.getShaderInfoLog(x)).join('') || g.getProgramInfoLog(P)))
    const e = { P, u: {}, unit: {} }; let t = 0; g.useProgram(P); this.cur = e; for (let i = g.getProgramParameter(P, g.ACTIVE_UNIFORMS) || 0; i--;) { const q = g.getActiveUniform(P, i), n = q.name.replace('[0]', ''); e.u[n] = g.getUniformLocation(P, q.name); if (q.type === g.SAMPLER_2D) { e.unit[n] = t; g.uniform1i(e.u[n], t++) } } return this.progs[name] = e
  }
  // a picture: fetched and unpacked off the page's own thread, then handed to the graphics card, one a frame and never in the middle of a scroll
  load(name) { return (this.tex[name] ||= { ready: this.bring(name) }).ready }
  async bring(name) {
    const src = `img/${name}.webp`; let im; try { im = await createImageBitmap(await (await fetch(src)).blob(), { premultiplyAlpha: 'premultiply', colorSpaceConversion: 'none' }) } catch { im = new Image(); im.src = src; try { await im.decode() } catch { return false } }
    return new Promise((ok) => { this.queue.push([name, im, ok, performance.now()]); this.pump() })
  }
  pump() {
    if (this.pumping || !this.queue.length) return; this.pumping = true; const next = () => { this.pumping = false; if (!this.queue.length) return; if (this.busy?.() && performance.now() - this.queue[0][3] < (this.wanted?.(this.queue[0][0]) ? 500 : 6000)) return this.pump(); const [name, im, ok] = this.queue.shift(); this.put(name, im); ok(true); this.pump() }; document.hidden ? setTimeout(next, 16) : requestAnimationFrame(next)
  }
  put(name, im) {
    const g = this.g, e = this.tex[name]; if (this.lost || !e) return; e.t = g.createTexture(); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, e.t); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL, g.NONE); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, im); g.generateMipmap(g.TEXTURE_2D); e.size = [im.width, im.height]; im.close?.()
    for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v)
  }
  has(names) { return names.every((n) => (this.tex[n] || this.load(n), this.tex[n].t)) }
  // start drawing one scene's window, w by h real pixels. Only rows from a to b are touched: what is off the screen keeps its last picture
  open(w, h, a = 0, b = h) { const c = this.canvas, g = this.g; if (c.width < w || c.height < h) { c.width = Math.max(w, c.width); c.height = Math.max(h, c.height) } this.W = w; this.H = h; g.bindFramebuffer(g.FRAMEBUFFER, null); g.viewport(0, c.height - h, w, h); g.disable(g.BLEND); g.enable(g.SCISSOR_TEST); g.scissor(0, c.height - b, w, b - a); this.rows = [a, b]; g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT) }
  // a small picture drawn first, for what changes slowly across the window. The big one reads it as `low`. Gives back how much of it is in use
  sketch(p, set, tex, k = 4) {
    const g = this.g, w = Math.ceil(this.W / k), h = Math.ceil(this.H / k); let e = this.tex.low
    if (!e || e.size[0] < w || e.size[1] < h) { const size = [Math.max(w, e?.size[0] || 0), Math.max(h, e?.size[1] || 0)]; if (e) g.deleteTexture(e.t); e = this.tex.low = { t: g.createTexture(), fb: e?.fb || g.createFramebuffer(), size }; g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, e.t); g.texStorage2D(g.TEXTURE_2D, 1, g.RGB10_A2, ...size)
      for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v); g.bindFramebuffer(g.FRAMEBUFFER, e.fb); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, e.t, 0) }
    const c = this.canvas; g.bindFramebuffer(g.FRAMEBUFFER, e.fb); g.viewport(0, 0, w, h); const [a, b] = this.rows, y0 = Math.max(0, Math.floor((this.H - b) / k) - 24), y1 = Math.min(h, Math.ceil((this.H - a) / k) + 24); g.scissor(0, y0, w, y1 - y0); this.draw(p, set, tex); g.bindFramebuffer(g.FRAMEBUFFER, null); g.viewport(0, c.height - this.H, this.W, this.H); g.scissor(0, c.height - b, this.W, b - a); return [w / e.size[0], h / e.size[1], .5 / e.size[0], .5 / e.size[1]]
  }
  // draw n corners with a program. Numbers and lists become its uniforms, tex its pictures. how: 'over' blends, 'add' is light
  draw(p, set, tex = {}, { n = 3, copies = 0, how = '', strip = false, cull = '', va = null, feed = false } = {}) {
    const g = this.g, u = p.u; if (this.cur !== p) { this.cur = p; g.useProgram(p.P) } let i = 0; for (const k in tex) if (p.unit[k] !== undefined) { g.activeTexture(g.TEXTURE0 + p.unit[k]); g.bindTexture(g.TEXTURE_2D, this.tex[tex[k]].t) }
    for (const k in set) { const v = set[k]; if (u[k] === undefined) continue; typeof v === 'number' ? g.uniform1f(u[k], v) : v.length > 4 ? g[`uniform${v.of || 4}fv`](u[k], v) : g[`uniform${v.length}fv`](u[k], v) }
    if (how) { g.enable(g.BLEND); g.blendFunc(g.ONE, how === 'add' ? g.ONE : g.ONE_MINUS_SRC_ALPHA) } else g.disable(g.BLEND); g.bindVertexArray(va || this.va); if (cull) { g.enable(g.CULL_FACE); g.cullFace(cull === 'far' ? g.FRONT : g.BACK) } const m = strip ? g.TRIANGLE_STRIP : how === 'add' && !strip ? g.POINTS : g.TRIANGLES; if (feed) { g.beginTransformFeedback(g.POINTS); g.drawArrays(g.POINTS, 0, n); g.endTransformFeedback() } else copies ? g.drawArraysInstanced(m, 0, n, copies) : g.drawArrays(m, 0, n); if (cull) g.disable(g.CULL_FACE)
  }
}
// a list of numbers of a fixed length, as a shader wants it: rows of `of`
export const rows = (list, max, of = 4) => { const a = new Float32Array(max * of); list.slice(0, max).forEach((r, i) => a.set(r, i * of)); a.of = of; return a }
