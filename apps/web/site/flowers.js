// The top of the page and the end of it: daisies in daylight, and crab apple blossom at dusk.
// Every flower, bud and twig was modelled and filmed on its own with a real lens (the set lives outside this folder), so each is a separate
// cut-out here. A stem leans from its foot and carries its head with it as one stiff piece. Nothing in the picture is warped or rippled.
import { FIELD } from './fieldset.js'
import { rows } from './render.js'
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), NP = 40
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
// loose petals: thin ones off a daisy, round ones off the blossom
const PETAL = ['f_petal', `#version 300 es
uniform vec4 P[${NP}],K[${NP}]; uniform vec2 V; uniform float slim; out vec2 q; flat out vec4 k; out float f;
void main(){ vec4 p=P[gl_InstanceID]; k=K[gl_InstanceID]; q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; f=cos(k.w); vec2 e=q*vec2(slim*max(.16,abs(f)),1.)*p.z; float C=cos(p.w),S=sin(p.w); e=vec2(e.x*C-e.y*S,e.x*S+e.y*C)+p.xy; gl_Position=vec4(e.x/V.x*2.-1.,1.-e.y/V.y*2.,0,1); }`, `#version 300 es
precision highp float; in vec2 q; flat in vec4 k; in float f; out vec4 o;
void main(){ float w=.42+.58*sqrt(max(0.,1.-pow((q.y+.25)/1.25,2.)))*smoothstep(-1.1,-.2,q.y), e=abs(q.x)/max(w,.01), a=smoothstep(1.,.80,e)*smoothstep(1.,.90,abs(q.y)); float rib=.95+.05*cos(q.x*13.); vec3 c=k.rgb*rib*mix(.74,1.06,smoothstep(-1.,1.,q.x*sign(f)+q.y*-.4+.4)); o=vec4(clamp(c,0.,1.)*a,a); }`]
export const LOOK = {
  daisy: { hi: [.235, .51, .86], lo: [.44, .67, .915], melt: [.07, .42, .58, .55], slim: .30, size: .0062, pets: [[1, .995, .97], [1, .56, .77], [1, .995, .97], [1, .70, .85]], speed: [16, 62] },
  dusk: { hi: [.205, .29, .535], lo: [.365, .44, .70], hi2: [.42, .24, .40], lo2: [.93, .52, .42], melt: [0, 0, 0, 0], slim: .78, size: .0060, pets: [[1, .56, .56], [.98, .44, .50], [1, .70, .66]], speed: [20, 40] }
}
export function flowers(name, sel, { make, calm, wind, warm = () => 0 }) {
  const Q = LOOK[name], el = document.querySelector(sel), pick = (w, h) => w / h < .95 ? 'm' : 'd', first = pick(innerWidth, innerHeight), pic = (f) => `${name}_${f}`, R = Math.random; let F, K, W, H, O, A, st = [], P = [], next = 1.6, k = warm()
  const fit = (w, h) => { F = pick(w, h); K = FIELD[name][F]; A = calm ? 0 : Math.min(26, w * (F === 'm' ? .05 : .014)); W = name === 'dusk' ? w + A * 2 : Math.max(w + A * 2, (h + A * 2) / K.a); H = W * K.a; O = [(w - W) / 2, name === 'dusk' ? -A : F === 'm' ? 0 : Math.min(0, (h - H) * (w / h > 1.9 ? .10 : .42) - A * .3)]; if (st.k !== F) { st = K.l.map((l, i) => ({ ...l, i, a: 0, v: 0 })); st.k = F } }
  // under the canvas lies a still of the same flowers in the same place, for the moment before it wakes and for anyone without WebGL
  const lay = () => { const w = el.clientWidth, h = el.clientHeight; if (!w) return; fit(w, h); Object.assign(el.style, { backgroundImage: `url(img/${name}${F === 'm' ? 'm' : ''}.webp)`, backgroundSize: `${W}px ${H}px`, backgroundPosition: `${O[0]}px ${O[1]}px`, backgroundRepeat: 'no-repeat' }) }; new ResizeObserver(lay).observe(el); lay()
  const shed = (l, n, vx = 0) => { for (let i = 0; i < n && P.length < NP; i++) { const a = R() * 6.3, c = Q.pets[(l.i * 7 + i) % Q.pets.length], own = l.c ? l.c : c; P.push({ x: O[0] + l.n[0] * W + Math.cos(a) * l.r * W * .7, y: O[1] + l.n[1] * H + Math.sin(a) * l.r * W * .6, vx: vx + (R() - .5) * 40, vy: 8 + R() * 20, s: Math.max(8.5, W * Q.size) * (.8 + R() * .5), a: a + 1.57, va: (R() - .5) * 2, f: R() * 6, vf: 1.5 + R() * 2.2, c: own }) } }
  const scene = make(sel, { textures: [pic(first)], progs: [SKY, CUT, PETAL],
    paint(G, s, dt) {
      fit(s.w, s.h); if (!G.has([pic(F)])) { if (F === first) return false; F = first; K = FIELD[name][F]; H = W * K.a; if (!G.has([pic(F)])) return false; if (st.k !== F) { st = K.l.map((l, i) => ({ ...l, i, a: 0, v: 0 })); st.k = F } }
      const { w, h, ptr, t } = s, V = [w, h], air = wind(), grain = G.set.grain ? 1 : 0, tex = { A: pic(F) }; k = calm ? warm() : k + (warm() - k) * (1 - Math.exp(-dt * 2.4))
      const blend = (a, b) => a.map((x, i) => x + ((b ?? a)[i] - x) * k), tint = [1 + .06 * k, 1 - .05 * k, 1 - .16 * k]
      G.draw(G.prog(...SKY), { hi: blend(Q.hi, Q.hi2), lo: blend(Q.lo, Q.lo2), t, grain })
      const cut = (l, turn) => { const z = l.z, by = [-s.cam.x * A * z * .9, s.cam.y * A * z * .55]; G.draw(G.prog(...CUT), { V, box: [O[0] + l.b[0] * W, O[1] + l.b[1] * H, l.b[2] * W, l.b[3] * H], uv: l.u, stem: l.f ? [O[0] + l.f[0] * W, O[1] + l.f[1] * H, O[0] + l.n[0] * W, O[1] + l.n[1] * H] : [0, 0, 1, 1], turn, r: l.f ? l.r * W * (name === 'dusk' ? 0 : .9) : 0, by, melt: l.z > 1 ? Q.melt : [0, 0, 0, 0], tint, t, grain, lit: 1 }, tex, { n: 46, how: 'over', strip: true }) }
      for (const l of st) {
        if (l.z > 1) petals(G, s, dt, V, air)
        if (l.f && !calm) { // a stem: it leans away from you and comes back once. A slow breeze crosses the picture and tips them one after another
          const x = O[0] + l.n[0] * W, y = O[1] + l.n[1] * H, r = Math.max(l.r * W, 34), dx = ptr.x - x, d = Math.hypot(dx, ptr.y - y); let want = .014 * Math.sin(t * .55 + l.i * 2.4) + .045 * Math.max(0, Math.sin(t * .42 - l.n[0] * 3.1)) ** 6 + clamp(air, -.4, .4) * .10 * (l.i % 2 ? 1 : .6)
          if (ptr.on && d < r * 1.5) { const q = (1 - d / (r * 1.5)) ** .7, up = l.n[1] < l.f[1] ? 1 : -1; want += (Math.abs(ptr.vx) > 40 ? Math.sign(ptr.vx) : dx > 0 ? -1 : 1) * q * .15 * up; if (!l.on) { l.on = 1; shed(l, 1 + (R() * 2.2 | 0), clamp(ptr.vx * .12, -90, 90)) } } else if (d > r * 1.8) l.on = 0
          l.v += ((want - l.a) * 46 - l.v * 10.5) * dt; l.a += l.v * dt // stiff: it settles without swinging
          if (Math.abs(l.a) < 1e-4) l.a = 1e-4
        }
        cut(l, l.f ? l.a : 0)
      }
      if (!st.some((l) => l.z > 1)) petals(G, s, dt, V, air)
    } })
  const petals = (G, s, dt, V, air) => {
    if (calm) return; next -= dt; if (next < 0) { next = 1.4 + R() * 2.4; const heads = st.filter((l) => l.f && l.r); if (heads.length) shed(heads[R() * heads.length | 0], 1) }
    const [side, fall] = Q.speed; P = P.filter((p) => p.y < s.h + 30 && p.x > -40 && p.x < s.w + 40); for (const p of P) { p.f += p.vf * dt; p.a += p.va * dt; p.vx += (side + Math.sin(p.f * .7) * 26 + air * 160 - p.vx) * dt * 1.2; p.vy += (fall * (.8 + .4 * Math.abs(Math.cos(p.f))) - p.vy) * dt * 1.5; p.x += p.vx * dt; p.y += p.vy * dt }
    if (P.length) G.draw(G.prog(...PETAL), { P: rows(P.map((p) => [p.x, p.y, p.s, p.a]), NP), K: rows(P.map((p) => [...p.c, p.f]), NP), V, slim: Q.slim }, {}, { n: 4, copies: P.length, how: 'over', strip: true })
  }
  if (!scene) return null
  scene.host.addEventListener('pointerdown', (ev) => { if (calm || ev.target.closest('a,button,input,label')) return; const b = scene.box(), x = ev.clientX - b.left, y = ev.clientY - b.top, l = [...st].reverse().find((l) => l.f && Math.hypot(O[0] + l.n[0] * W - x, O[1] + l.n[1] * H - y) < Math.max(l.r * W * 1.1, 30)); if (l) { l.v += (O[0] + l.n[0] * W > x ? 1 : -1) * 1.5; shed(l, 7) } })
  return scene
}
