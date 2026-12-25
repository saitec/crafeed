// The brands, one after the other. The page holds still while you scroll, and your scroll moves the cards: each one comes up out of the
// meadow, turns to face you with its other ads floating at their own distances, tells you what happened, and leaves over your shoulder while
// the sky takes the next brand's colour. Everything here is worked out from where the page is, so it runs backwards just as well.
import { VIEW } from './film.js'
import { place } from './sets.js'
import { wake } from './meadow.js'
const $$ = (s, r) => [...r.querySelectorAll(s)], clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k, ease = (k) => k * k * (3 - 2 * k), LEAD = .92, STEP = .82
const CV = VIEW + `uniform vec4 at, turn; uniform vec2 size; uniform vec3 off; out vec2 u; out vec3 n; out vec2 w; void main(){ u=vec2(gl_VertexID&1,gl_VertexID>>1); vec3 p=vec3((u-.5)*size+off.xy,off.z); float a=cos(turn.x), b=sin(turn.x), c=cos(turn.y), d=sin(turn.y), e=cos(turn.z), f=sin(turn.z); mat3 M=mat3(1,0,0,0,a,b,0,-b,a)*mat3(c,0,-d,0,1,0,d,0,c)*mat3(e,f,0,-f,e,0,0,0,1); p=M*p; n=M*vec3(0,0,1); float F=1300., s=F/(F-p.z-at.z); w=at.xy+p.xy*s; gl_Position=vec4((w.x/V.x*2.-1.)/s,(1.-w.y/V.y*2.)/s,0.,1./s); }`
const CF = VIEW + `in vec2 u, w; in vec3 n; out vec4 o; uniform sampler2D T; uniform vec2 size; uniform vec4 lamp, kind; uniform float fit; uniform vec3 ink; void main(){ vec2 h=size*.5, q=abs((u-.5)*size)-h+kind.x; float d=length(max(q,0.))+min(max(q.x,q.y),0.)-kind.x;
  if(kind.y>2.5){ float a=0.; for(int i=0;i<9;i++) a+=texture(T,u+vec2(i%3-1,i/3-1)*.011,3.4).a; o=vec4(ink,1.)*a/9.*kind.z; return; } // the flowers' own soft shade on the card
  if(kind.y>1.5){ float a=1.-smoothstep(-2.1,-.9,d); o=vec4(ink,1.)*a*kind.z; return; } // the side of the card, its own colour in shade
  if(kind.y>.5){ float e=kind.x, k=e*.5; vec2 b=h-e*3., z=abs((u-.5)*size)-b; float v=length(max(z+k,0.))+min(max(z.x,z.y)+k,0.)-k, t=clamp(.5-v/(e*3.4),0.,1.); o=vec4(ink,1.)*t*t*t*(t*(t*6.-15.)+10.)*kind.z; return; } // one soft shadow, tinted by what it falls on
  float r=size.x/size.y/fit; vec2 t=(u-.5)*(r>1.?vec2(1.,1./r):vec2(r,1.))+.5; vec4 c=texture(T,t,-.5); float a=kind.w>.5?1.:1.-smoothstep(-1.5,-.3,d); vec3 N=normalize(n), L=normalize(vec3(-.35,-.55,.75)); float dif=max(0.,dot(N,L)); vec2 g=(lamp.xy-w)/lamp.z; float l=exp(-dot(g,g))*lamp.w;
  float gl=pow(max(0.,1.-abs(dot(vec2(u.x-.5,(u.y-.5)*1.4),vec2(.8,.6))+N.x*1.5+N.y*1.1-.12)*3.2),3.); // a window of light that slides across the face when it turns
  c.rgb*=.56+.50*dif; c.rgb+=c.a*(gl*.16+l*.13); if(kind.w<.5) c.rgb+=(1.-smoothstep(.4,1.8,-d))*max(0.,.45-u.y)*.5; // a hair of light along the top edge only
  o=vec4(min(c.rgb,c.a),c.a)*a*kind.z; }`
const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255)
export function cards({ make, S, calm, wind, room }) {
  const sec = document.querySelector('#cards'), stage = sec.querySelector('.stage'), tells = $$('.tell', sec), tabs = $$('.tabs button', sec), meet = sec.querySelector('.meet'), N = tells.length
  const C = innerWidth < 700 ? 'cardm_' : 'card_' // phones get smaller prints of the same cards
  const B = tells.map((e) => { const s = e.dataset, p = rgb(s.paper); return { face: C + s.key, grow: C + s.key + '_f', m: +s.m, side: s.side ? s.side.split(',') : [], hi: p, edge: p.map((v) => mix(v, 1, .55)), lo: p.map((v, i) => mix(v, [1, .93, .84][i], s.on === '#fff' ? .14 : .42)), dark: s.on !== '#fff' } })
  if (calm || innerHeight < 520) return
  sec.classList.add('live'); let P = null, now = -2
  const ratio = {}, want = () => { const r = sec.getBoundingClientRect(), h = stage.offsetHeight; return !h ? -LEAD : clamp(-r.top / (h * STEP), 0, N - 1 + LEAD + .3) - LEAD }
  // the words belong to the same clock as the cards
  const say = () => { for (let i = 0; i < N; i++) { const u = P - i, k = 1 - ease(clamp((Math.abs(u) - .29) / .17)), s = tells[i].style; if (tells[i].k !== k) { tells[i].k = k; s.opacity = k; s.visibility = k ? 'visible' : 'hidden' } if (k) s.transform = `translateY(${(-u * 70).toFixed(1)}px)` }
    const m = ease(clamp((-.42 - P) / .28)); meet.style.opacity = m; meet.style.visibility = m ? 'visible' : 'hidden'; meet.style.transform = `translateY(${((-LEAD - P) * 110).toFixed(1)}px)`; const at = Math.round(clamp(P, -1, N - 1)); if (at !== now) { now = at; tabs.forEach((t, i) => t.setAttribute('aria-pressed', i === at)); stage.style.color = at < 0 ? '' : tells[at].dataset.on; stage.style.setProperty('--bar', (at + 1) / N) } }
  const colour = (i, k) => i < 0 ? [.62, .55, .86] : B[Math.min(i, N - 1)][k]
  const step = (s, dt) => { const to = want(); P = P === null || s.away || Math.abs(to - P) > 2.5 ? to : P + (to - P) * (1 - Math.exp(-dt * 13)); if (Math.abs(to - P) < .0004) P = to; s.away = false; say() }
  const spot = (w, h) => w / h < .95 ? { x: w * .5, y: h * .655, h: Math.min(h * .455, w * 1.12) } : { x: w * .715, y: h * .475, h: Math.min(h * .66, w * .46) }
  const scene = place('dawn', '#scene-cards', { ...room, petals: 8, pal: [[1, .99, .96], [1, .74, .86]], light: { sky: [.72, .70, .76] }, textures: [...new Set(B.flatMap((b) => [b.face, b.grow, ...b.side]))], progs: [['card', CV, CF]],
    rays: { d: [.16, .56], m: [.16, .56], reach: .46, gaps: .92, power: 1.5, hide: .75, warm: [1, .95, .84], cool: [1, .93, .88] },
    sky(s, dt) { step(s, dt); const f = Math.floor(P), k = ease(clamp((P - f - .30) / .40)), c = (n) => colour(f, n).map((v, i) => mix(v, colour(f + 1, n)[i], k)), at = spot(s.w, s.h); const go = ease(clamp((P + .86) / .62)), lo = c('lo'); return { dye: go * .97, hi: c('hi'), lo, k: go, power: mix(1.5, .70, go), cool: lo.map((v) => mix(v, 1, mix(.95, .30, go))), sun: [at.x + s.w * .06 * Math.sin(P * 1.7), at.y - at.h * .20 + at.h * .10 * Math.cos(P * 2.3)] } },
    over(G, s, dt, { lamp }) {
      const { w, h, t, cam } = s, g = spot(w, h), H = g.h, card = G.prog('card', CV, CF), tall = w / h < .95; if (!G.has(B.flatMap((b) => [b.face, b.grow, ...b.side]))) return true
      const put = (T, fit, x, y, z, sw, sh, r, rad, tone, flat = 0, a = 1, off = [0, 0, 0]) => { const all = { V: [w, h], at: [x, y, z, 0], turn: [...r, 0], size: [sw, sh], lamp, fit }, go = (o) => G.draw(card, { ...all, off, ink: [0, 0, 0], ...o }, { T }, { n: 4, strip: true, how: 'over' })
        if (!flat) { const e = H * .034 + sh * .012; go({ at: [x + H * .012, y + H * .042, z - 24, 0], size: [sw + e * 6, sh + e * 6], kind: [e, 1, .36 * a, 0], ink: tone.map((v) => v * .22) }); for (const q of [-5, -3.4, -1.7]) go({ off: [0, 0, q * H / 620], kind: [rad, 2, a, 0], ink: tone.map((v) => v * (q < -4 ? .60 : .72)) }) }
        go({ kind: [rad, 0, a, flat] }) }
      for (let i = N; i--;) { const u = P - i; if (Math.abs(u) > .84) continue; const b = B[i], k = ease(clamp((Math.abs(u) - .20) / .62)), come = u < 0 ? k : 0, go = u > 0 ? k : 0, d = i % 2 ? 1 : -1, bob = Math.sin(t * .7 + i) * H * .008, lift = u * H * .16
        const X = g.x + come * d * H * .16 - go * d * (tall ? w * 1.35 : H * .22), Y = g.y + come * h * 1.02 - go * (tall ? H * .16 : g.y + H * .95) + bob, Z = -come * 520 + go * 330, R = [come * .95 - go * .55 + cam.y * .05 + (calm ? 0 : Math.sin(t * .5 + i) * .025), -d * (.16 + come * .5 - go * .4) + cam.x * .20, d * (.035 + come * .22 + go * .10)]
        const one = (n, q) => { const T = b.side[n], im = G.tex[T]?.size || [1, 1], f = im[0] / im[1], sh = H * q.s, sw = Math.min(sh * f, H * .46); put(T, f, X + q.x * H * b.m * (tall ? .74 : 1), Y + q.y * H - lift * q.z, Z + q.z * 190, sw, sw / f, [R[0] * 1.1, R[1] * 1.4 + d * .1, R[2] + q.r * b.m + Math.sin(t * .6 + n * 2 + i) * .02], H * .026, b.edge) }
        if (b.side[1]) one(1, { x: -.47, y: -.24, z: -.9, s: .34, r: -.12 })
        put(b.face, .75, X, Y, Z, H * .75, H, R, H * .062, b.hi)
        if (b.side[0]) one(0, { x: .47, y: .02, z: .9, s: .33, r: .10 })
        const q = H / 10, at = [-.4 * b.m * q, 3.85 * q]; G.draw(card, { V: [w, h], off: [at[0] + H * .008, at[1] + H * .02, 1], at: [X, Y, Z, 0], turn: [...R, 0], size: [11.7 * q, 7 * q], lamp, fit: 11.7 / 7, kind: [0, 3, .26, 1], ink: b.hi.map((v) => v * .2) }, { T: b.grow }, { n: 4, strip: true, how: 'over' })
        put(b.grow, 11.7 / 7, X, Y, Z, 11.7 * q, 7 * q, R, 0, b.hi, 1, 1, [-.4 * b.m * q, 3.85 * q, H * .10]) // the flowers stand a little in front of the card, so they slide over it when it turns
      }
      return true
    } })
  if (!scene) { sec.classList.remove('live'); return }
  scene.away = true; new IntersectionObserver((e) => { if (!e.at(-1).isIntersecting) scene.away = true }).observe(sec)
  addEventListener('scroll', () => { if (scene.dead && scene.seen) { P = want(); say() } }, { passive: true }); P = want(); say()
  const to = (i) => { const top = sec.getBoundingClientRect().top + scrollY; scrollTo({ top: top + (i + LEAD) * stage.offsetHeight * STEP, behavior: 'smooth' }) }
  tabs.forEach((b, i) => b.addEventListener('click', () => { to(i); wake() }))
  return scene
}
