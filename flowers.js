// The top of the page and the end of it: daisies in daylight, and crab apple blossom at dusk.
// Every flower, bud and twig was modelled and filmed on its own with a real lens (the set lives outside this folder), so each is a separate
// cut-out here. A stem leans from its foot and carries its head with it as one stiff piece. Nothing in the picture is warped or rippled.
import { FIELD } from './fieldset.js'
import { Petals, PETALS } from './petals.js'
const clamp = (v, a, b) => Math.max(a, Math.min(b, v))
const NOISE = `float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }`
const SKY = ['f_sky', `#version 300 es
out vec2 v; void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); v=p*.5+.5; gl_Position=vec4(p,0,1); }`, `#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform vec3 hi,lo; uniform float t,grain;${NOISE} void main(){ o=vec4(mix(lo,hi,v.y)+(h2(gl_FragCoord.xy+fract(t)*61.)-.5)*.018*grain,1.); }`]
// one cut-out: a strip of rows, so the stem can curve. turn is how far the head has leaned, foot and neck are where the stem starts and ends
const CUT = ['f_cut', `#version 300 es
uniform vec4 box,uv,stem; uniform vec2 V,by; uniform float turn,r; out vec2 u,s;
void main(){ vec2 c=vec2(gl_VertexID&1,float(gl_VertexID/2)/22.), p=box.xy+c*box.zw; u=uv.xy+c*uv.zw;
  if(turn!=0.){ vec2 ax=stem.zw-stem.xy; float L=length(ax), l=max(1.,L-r); vec2 d=ax/L, n=vec2(-d.y,d.x); float t=clamp(dot(p-stem.xy,d)/l,0.,1.), a=turn*t, C=cos(a), S=sin(a); vec2 q=p-stem.xy-d*t*l; p=stem.xy+d*t*l+n*turn*l*t*t*.5+vec2(q.x*C-q.y*S,q.x*S+q.y*C); }
  p+=by; s=p/V; gl_Position=vec4(s.x*2.-1.,1.-s.y*2.,0,1); }`, `#version 300 es
precision highp float; in vec2 u,s; out vec4 o; uniform sampler2D A; uniform vec4 melt; uniform vec3 tint; uniform float t,grain,lit;${NOISE}
void main(){ vec4 c=texture(A,u); c.rgb*=tint*lit; c.rgb=mix(c.rgb,melt.rgb*c.a,melt.a*smoothstep(.55,1.,s.y)); c.rgb+=(h2(gl_FragCoord.xy+fract(t)*61.)-.5)*.018*grain*c.a; o=clamp(c,0.,1.); }`]
// by day the sky is a small picture: a sun just out of frame and thin high cloud. The same file lies under the canvas
const DAY = ['f_day', SKY[1], `#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D A; uniform float t,grain;${NOISE} void main(){ o=vec4(texture(A,vec2(v.x,1.-v.y)).rgb+(h2(gl_FragCoord.xy+fract(t)*61.)-.5)*.018*grain,1.); }`]
export const LOOK = {
  daisy: { sky: 'sky', melt: [.035, .17, .075, .55], size: .0135, light: {}, pets: [[1, .995, .97], [1, .56, .77], [1, .995, .97], [1, .74, .87]] },
  dusk: { hi: [.205, .29, .535], lo: [.365, .44, .70], hi2: [.42, .24, .40], lo2: [.93, .52, .42], melt: [0, 0, 0, 0], size: .0062, light: { slim: .80, round: 1, key: [1.6, .92, .58], sky: [.62, .56, .70], sun: [.55, -.30, -.78], fall: 34, side: 20 }, pets: [[1, .62, .64], [1, .50, .58], [1, .76, .74]] }
}
export function flowers(name, sel, { make, calm, wind, warm = () => 0 }) {
  const Q = LOOK[name], el = document.querySelector(sel), pick = (w, h) => w / h < .95 ? 'm' : 'd', first = pick(innerWidth, innerHeight), pic = (f) => `${name}_${f}`, need = (f) => Q.sky ? [pic(f), `${Q.sky}_${f}`] : [pic(f)], R = Math.random, P = calm ? null : new Petals({ ...Q.light, small: innerWidth < 700 }); let F, K, W, H, O, A, st = [], next = 1.6, k = warm()
  const fit = (w, h) => { F = pick(w, h); K = FIELD[name][F]; A = calm ? 0 : Math.min(26, w * (F === 'm' ? .05 : .014)); W = name === 'dusk' ? w + A * 2 : Math.max(w + A * 2, (h + A * 2) / K.a); H = W * K.a; O = [(w - W) / 2, name === 'dusk' ? -A : F === 'm' ? 0 : Math.min(0, (h - H) * (w / h > 1.9 ? .10 : .42) - A * .3)]; if (st.k !== F) { st = K.l.map((l, i) => ({ ...l, i, a: 0, v: 0 })); st.k = F } }
  // under the canvas lies a still of the same flowers in the same place, for the moment before it wakes and for anyone without WebGL
  const lay = () => { const w = el.clientWidth, h = el.clientHeight; if (!w) return; fit(w, h); Object.assign(el.style, { backgroundImage: `url(img/${name}${F === 'm' ? 'm' : ''}.webp)`, backgroundSize: `${W}px ${H}px`, backgroundPosition: `${O[0]}px ${O[1]}px`, backgroundRepeat: 'no-repeat' }) }; new ResizeObserver(lay).observe(el); lay()
  const shed = (l, n, o = {}) => P?.shed(O[0] + l.n[0] * W, O[1] + l.n[1] * H, l.r * W * .7, n, l.c || Q.pets[(l.i * 7 + n) % Q.pets.length], Math.max(name === 'dusk' ? 9 : 11, W * Q.size), o)
  const scene = make(sel, { textures: need(first), progs: [Q.sky ? DAY : SKY, CUT, ...(calm ? [] : PETALS)],
    paint(G, s, dt) {
      fit(s.w, s.h); if (!G.has(need(F))) { if (F === first) return false; F = first; K = FIELD[name][F]; H = W * K.a; if (!G.has(need(F))) return false; if (st.k !== F) { st = K.l.map((l, i) => ({ ...l, i, a: 0, v: 0 })); st.k = F } }
      const { w, h, ptr, t } = s, V = [w, h], air = wind(), grain = G.set.grain ? 1 : 0, tex = { A: pic(F) }; k = calm ? warm() : k + (warm() - k) * (1 - Math.exp(-dt * 2.4))
      const blend = (a, b) => a.map((x, i) => x + ((b ?? a)[i] - x) * k), tint = [1 + .06 * k, 1 - .05 * k, 1 - .16 * k]
      if (P) { P.air.step(dt, ptr, w, h); P.move(G, dt, w, h, { t, wind: air }) }
      if (Q.sky) G.draw(G.prog(...DAY), { t, grain }, { A: `${Q.sky}_${F}` }); else G.draw(G.prog(...SKY), { hi: blend(Q.hi, Q.hi2), lo: blend(Q.lo, Q.lo2), t, grain })
      const cut = (l, turn) => { const z = l.z, by = [-s.cam.x * A * z * .9, s.cam.y * A * z * .55]; G.draw(G.prog(...CUT), { V, box: [O[0] + l.b[0] * W, O[1] + l.b[1] * H, l.b[2] * W, l.b[3] * H], uv: l.u, stem: l.f ? [O[0] + l.f[0] * W, O[1] + l.f[1] * H, O[0] + l.n[0] * W, O[1] + l.n[1] * H] : [0, 0, 1, 1], turn, r: l.f ? l.r * W * (name === 'dusk' ? 0 : .9) : 0, by, melt: l.z > 1 ? Q.melt : [0, 0, 0, 0], tint, t, grain, lit: 1 }, tex, { n: 46, how: 'over', strip: true }) }
      for (const l of st) {
        if (l.z > 1) petals(G, s, dt)
        if (l.f && !calm) { // a stem: it leans away from you and comes back once. A slow breeze crosses the picture and tips them one after another
          const x = O[0] + l.n[0] * W, y = O[1] + l.n[1] * H, r = Math.max(l.r * W, 34), dx = ptr.x - x, d = Math.hypot(dx, ptr.y - y); let want = .014 * Math.sin(t * .55 + l.i * 2.4) + .045 * Math.max(0, Math.sin(t * .42 - l.n[0] * 3.1)) ** 6 + clamp(air, -.4, .4) * .10 * (l.i % 2 ? 1 : .6)
          if (ptr.on && d < r * 1.5) { const q = (1 - d / (r * 1.5)) ** .7, up = l.n[1] < l.f[1] ? 1 : -1; want += (Math.abs(ptr.vx) > 40 ? Math.sign(ptr.vx) : dx > 0 ? -1 : 1) * q * .15 * up; if (!l.on) { l.on = 1; shed(l, 1 + (R() * 2.2 | 0), { vx: clamp(ptr.vx * .12, -90, 90) }) } } else if (d > r * 1.8) l.on = 0
          for (const q of P?.waves || []) { const D = Math.hypot(x - q[0], y - q[1]); if (Math.abs(D - q[2] * 820) < 60) { l.v += (x > q[0] ? 1 : -1) * 9 * dt * Math.exp(-q[2] * 2); if (q !== l.hit && D > 40) { l.hit = q; if (R() < .8 && l.r) shed(l, 1 + (R() * 3 | 0), { vx: (x - q[0]) / D * 120, vy: -30 }) } } } // a gust from a tapped flower
          l.v += ((want - l.a) * 46 - l.v * 10.5) * dt; l.a += l.v * dt // stiff: it settles without swinging
          if (Math.abs(l.a) < 1e-4) l.a = 1e-4
        }
        cut(l, l.f ? l.a : 0)
      }
      if (!st.some((l) => l.z > 1)) petals(G, s, dt)
    } })
  const petals = (G, s, dt) => {
    if (!P) return; next -= dt; if (next < 0) { next = 1 + R() * 1.6; const heads = st.filter((l) => l.f && l.r); if (heads.length) shed(heads[R() * heads.length | 0], 1 + (R() < .3)) } P.draw(G, s.w, s.h, { t: s.t, cam: [-s.cam.x * A, s.cam.y * A * .6] })
  }
  if (!scene) return null
  scene.host.addEventListener('pointerdown', (ev) => { if (calm || ev.target.closest('a,button,input,label')) return; const b = scene.box(), x = ev.clientX - b.left, y = ev.clientY - b.top, l = [...st].reverse().find((l) => l.f && Math.hypot(O[0] + l.n[0] * W - x, O[1] + l.n[1] * H - y) < Math.max(l.r * W * 1.1, 30)); if (l) { l.v += (O[0] + l.n[0] * W > x ? 1 : -1) * 1.5; shed(l, 9, { vy: -60, burst: 200 }); shed(l, 5, { vy: -90, burst: 320 }); P.wave(O[0] + l.n[0] * W, O[1] + l.n[1] * H) } })
  return scene
}
