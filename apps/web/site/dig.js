// The story, told by going down. Under the meadow the scene is still: the seeds that never came up, the ants with their headlamps (our agents),
// two people with a watering can (the humans), and at the bottom the seed all of it grew from, our mark. The one thing that moves is a small
// ray of light. It slips in from above and goes down with you as you scroll, stops by each of them, and the words light up as it gets there.
// The set is one handmade model, path traced once, with its kinds of light kept apart so they can be mixed here, live.
import { SET } from './digset.js'
import { rows } from './render.js'
import { VIEW, TONE, NOISE, FULL, dials } from './film.js'
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], mix = (a, b, k) => a + (b - a) * k, clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), NL = 2, NW = 11
const SOIL = VIEW + `in vec2 v; out vec4 o; uniform sampler2D A, B, C, D; uniform vec4 L[${NL}], W[${NW}], ray, from; uniform float lap, t, base, seedk;` + NOISE + TONE + `
vec3 lamp(vec2 u){ vec3 a=texture(A,vec2(u.x,u.y/lap)).rgb, b=texture(B,vec2(u.x,1.-(1.-u.y)/lap)).rgb; return dec(mix(a,b,smoothstep(.499,.501,u.y))); }
void main(){ vec2 p=O+vec2(v.x,1.-v.y)*V; float e0=p.y, e1=S.y-p.y; if(e0<140.) e0-=10.+30.*n2(vec2(p.x*.02,1.))+16.*n2(vec2(p.x*.09,4.))+7.*n2(vec2(p.x*.31,6.)); if(e1<60.) e1-=8.+26.*n2(vec2(p.x*.018,9.))+14.*n2(vec2(p.x*.08,3.))+7.*n2(vec2(p.x*.29,2.)); float al=smoothstep(-1.,1.2,min(e0,e1)); if(al<=0.){ o=vec4(0); return; }
  vec2 q=p; for(int i=0;i<${NW};i++){ if(W[i].w==0.) continue; vec2 d=p-W[i].xy; float l=dot(d,d)/(W[i].z*W[i].z); if(l<1.){ float k=smoothstep(1.,.45,l), a=-W[i].w*k, c=cos(a), s=sin(a); q=W[i].xy+vec2(d.x*c-d.y*s,d.x*s+d.y*c); } } // a seed you have just tapped
  vec2 u=q/S; float g=base; for(int i=0;i<${NL};i++){ vec2 d=p-L[i].xy; g+=L[i].w*exp(-dot(d,d)/(L[i].z*L[i].z)); }
  // the ray: a pool of sun where it lands, warmer at the rim, and the shaft it came down, which only shows where there is dust to catch it
  vec2 d=(p-ray.xy)/vec2(ray.z,ray.z*.80), ax=ray.xy-from.xy; float len=length(ax); vec2 dir=ax/len, rel=p-from.xy; float r=length(d)*(1.+.10*(n2(p*.012)-.5)), pool=exp(-r*r*1.1)*.70+smoothstep(1.05,.45,r)*.80, z=dot(rel,dir)/len, x=dot(rel,vec2(-dir.y,dir.x))/mix(from.z,ray.z*.70,clamp(z,0.,1.2));
  float shaft=exp(-x*x*2.2)*smoothstep(-.05,.34,z)*smoothstep(1.16,.70,z); if(shaft>.002) shaft*=(.62+.55*n2(vec2(x*3.1+3.,t*.10))+.40*(n2(vec2(x*9.,t*.16+4.))-.5))*(.65+.7*n2(p*vec2(.010,.006)+vec2(t*.05,-t*.04)));
  vec2 gm=p/26.+vec2(t*.07,-t*.11), ci=floor(gm), cf=fract(gm)-.5; float id=h2(ci), mote=smoothstep(.11,.0,length(cf-(vec2(h2(ci+7.),h2(ci+3.))-.5)*.7))*step(.70,id)*(.35+.65*pow(.5+.5*sin(t*(.9+id*2.)+id*40.),3.));
  vec3 c=lamp(u)*(g+pool*ray.w*mix(vec3(1.22,.90,.58),vec3(1.12,1.04,.90),smoothstep(1.,.2,r)))*pic.x+(dec(texture(C,u).rgb)*(seedk+pool*.5)+dec(texture(D,u).rgb)*(.75+pool*.7))*pic.y;
  c=agx(c*1.27); float b=(shaft*(.44+mote*.9)+pool*.035)*from.w*pic.y; c=c*(1.-b*.6)+vec3(1.,.90,.70)*b; c+=(h2(gl_FragCoord.xy)-.5)*.022*pic.z; c*=mix(.55,1.,smoothstep(0.,70.,e0)); o=vec4(clamp(c,0.,1.)*al,al); }`
// where the light goes, top to bottom: along the seeds, to the ants, to the two with the watering can, to the mark
const WAY = { d: [[.52, 0], [.60, .055], [.80, .12], [.66, .20], [.70, .30], [.735, .385], [.72, .48], [.755, .585], [.72, .70], [.731, .845], [.731, 1]], m: [[.5, 0], [.32, .15], [.66, .185], [.36, .245], [.5, .33], [.5, .43], [.5, .54], [.5, .652], [.5, .76], [.5, .89], [.5, 1]] }
const along = (way, y) => { let i = 1; while (i < way.length - 1 && way[i][1] < y) i++; const a = way[i - 1], b = way[i], k = clamp((y - a[1]) / (b[1] - a[1])); return mix(a[0], b[0], k * k * (3 - 2 * k)) }
export function dig({ make, S, calm, wake }) {
  const sec = $('#film'), el = $('#scene-story'), list = $$('.seed', sec), pop = $('#verdict'), hint = $('#dug')
  let K = null, W = 1, H = 1, vh = 1, y0 = 0, T = 1, N = 1, mid = 0, open = -1, seeds = [], fall = null, was = 0; const seen = new Set()
  const layout = () => { W = sec.clientWidth; if (!W) return; const wide = W >= 700, k = wide ? SET.d : SET.m; H = Math.round(W * k.aspect); if (Math.abs(sec.clientHeight - H) > 1) sec.style.height = H + 'px'; vh = Math.max(innerHeight, vh * (was === W)); T = Math.ceil(vh / 4); N = Math.min(6, Math.ceil(H / T)); was = W
    if (K !== k) { K = k; seeds = k.seeds.map((p) => ({ x: p[0], y: p[1], a: 0, v: 0 })) }
    const z = W * (wide ? .068 : .15); list.forEach((b, i) => { const p = k.seeds[i] || k.ants[i - k.seeds.length]; b.hidden = !p; if (!p) return; const s = Math.max(48, i < k.seeds.length ? z : z * 1.2); b.style.cssText = `width:${s}px;height:${s * 1.1}px;transform:translate(${p[0] * W}px,${p[1] * H}px) translate(-50%,-50%)` }); if (open >= 0) tell(open, 1) }
  // The set is far taller than a screen, so its picture lies on the page in tiles that never move. Each frame draws the few you can see, in one
  // go, and cuts that into the tiles. Under them is the still, so a tile that is not drawn yet is never a hole.
  const tiles = []
  const at = (top) => clamp(Math.floor((-top - T * .5) / T), 0, Math.max(0, Math.ceil(H / T) - N)) * T
  const place = () => { const top = sec.getBoundingClientRect().top; mid = clamp(vh / 2 - top, -vh, H + vh); const y = at(top), d = y - y0; if (!d) return; y0 = y; if (scene) { scene.off = y; scene.ptr.y -= d; scene.lamp.y -= d } }
  const blit = (G) => { const s = scene, tw = s.px[0], th = Math.round(T * s.dpr), i0 = Math.round(y0 / T)
    for (let j = 0; j < N; j++) { const i = i0 + j; if (i * T >= H) break; const c = tiles[i] ||= el.appendChild(Object.assign(document.createElement('canvas'), { ariaHidden: 'true' })), g = c.g ||= c.getContext('2d'), hp = Math.min(th + 1, s.px[1] - j * th, Math.ceil((H - i * T) * s.dpr)); if (hp <= 0) break; if (c.at !== T) { c.at = T; c.style.cssText = `top:${i * T}px;width:100%` } if (c.width !== tw || c.height !== hp) { c.width = tw; c.height = hp; c.style.height = hp / th * T + 'px' } else g.clearRect(0, 0, tw, hp); g.drawImage(G.canvas, 0, j * th, tw, hp, 0, 0, tw, hp) }
    tiles.forEach((c, i) => { if (c.width && (i < i0 - 6 || i > i0 + N + 6)) c.width = c.height = 0 }) }
  const names = () => ['a', 'b', 'w', 'g'].map((n) => K.name + '_' + n)
  if (sec.clientWidth) layout(); else K = innerWidth >= 700 ? SET.d : SET.m

  const scene = make('#scene-story', { textures: names(), progs: [['soil', FULL, SOIL]], size: () => [sec.clientWidth && W, N * T], blit, behind: () => at(sec.getBoundingClientRect().top) !== y0, free() { fall = null; for (const c of tiles) if (c) c.width = c.height = 0 },
    paint(G, s, dt) {
      const X = names(); if (!G.has(X)) return false; place(); const { w, h, lamp: L } = s, wide = W >= 700, hot = seeds[open]
      for (const q of seeds) { q.v += (-q.a * 95 - q.v * 5) * dt; q.a += q.v * dt; if (Math.abs(q.a) + Math.abs(q.v) < .004) q.a = q.v = 0 }
      const to = clamp(mid + vh * .04, H * .012, H * (wide ? .845 : .89)); fall = fall === null || calm || !dt || Math.abs(to - fall) > vh ? to : fall + (to - fall) * (1 - Math.exp(-dt * 9)) // it trails you by a breath
      const x = along(WAY[wide ? 'd' : 'm'], fall / H) * W, r = W * (wide ? .125 : .31), up = Math.max(vh * .62, r * 2.4)
      G.draw(G.prog('soil', FULL, SOIL), { V: [w, h], S: [W, H], O: [0, y0], L: rows([[L.x, y0 + L.y, W * (wide ? .11 : .24), L.held], hot ? [hot.x * W, hot.y * H, W * (wide ? .05 : .11), 1.5] : [0, 0, 1, 0]], NL), W: rows(seeds.map((q) => [q.x * W, q.y * H, W * (wide ? .036 : .078), q.a]), NW), ray: [x, fall, r, G.still ? 0 : 1.75], from: [x - up * (wide ? .34 : .20), fall - up, W * (wide ? .012 : .03), G.still ? 0 : 1], lap: K.lap, t: calm ? 3 : s.t, base: wide ? .50 : .52, seedk: .75, ...dials(G) }, { A: X[0], B: X[1], C: X[2], D: X[3] })
    } })

  // the words are dim until the light gets to them, then they stay lit
  if (!calm) {
    const L = $$('.lay', sec).map((box) => { const w = []; for (const b of $$('h2, p:not(.hint)', box)) b.replaceChildren(...b.textContent.split(' ').flatMap((q, i) => { const e = document.createElement('span'); e.className = 'wd'; e.textContent = q; w.push(e); return i ? [' ', e] : [e] })); return { box, w, n: -1 } })
    const read = () => { if (!sec.clientWidth) return; for (const l of L) { const r = l.box.getBoundingClientRect(); if (r.bottom < -vh || r.top > vh * 2) continue; const n = Math.round(clamp((vh * .92 - r.top) / (vh * .46)) * l.w.length); if (n !== l.n) { l.n = n; l.w.forEach((e, i) => e.classList.toggle('lit', i < n)) } } }
    sec.classList.add('told'); addEventListener('scroll', read, { passive: true }); addEventListener('resize', read); read()
  }

  // ---- dig one up: what it was, and what the thumb thought of it
  const tell = (i, quiet) => { open = i; list.forEach((b, j) => b.setAttribute('aria-expanded', j === i)); if (scene) scene.dirty = true; wake(); if (i < 0) { pop.classList.remove('on'); return }
    const b = list[i], n = K.seeds.length, s = i < n ? K.seeds[i] : K.ants[i - n], X = s[0] * W, Y = s[1] * H; const h = document.createElement('b'), p = document.createElement('span'); h.textContent = b.dataset.ad; p.textContent = b.dataset.why; pop.replaceChildren(h, p)
    const bw = pop.offsetWidth, x = clamp(X - bw * .5, 16, W - bw - 16); pop.style.left = x + 'px'; pop.style.top = Y - b.offsetHeight * .5 - 10 + 'px'; pop.style.setProperty('--tip', clamp(X - x, 26, bw - 26) + 'px'); pop.classList.add('on'); if (quiet) return
    if (i >= n) return; seen.add(i); seeds[i].v += (i & 1 ? 1 : -1) * 5; hint.textContent = seen.size === n ? 'You dug up all of them. You may need a chai.' : seen.size === 1 ? 'There are more. There are always more.' : 'Keep digging. They had it coming.' }
  list.forEach((b, i) => b.addEventListener('click', (e) => { e.stopPropagation(); tell(open === i ? -1 : i) })); sec.addEventListener('click', () => open >= 0 && tell(-1)); addEventListener('keydown', (e) => { if (e.key === 'Escape' && open >= 0) tell(-1) })

  // only a new width moves anything. A browser bar sliding away must not
  const again = () => { if (!sec.clientWidth) return; const T0 = T; if (sec.clientWidth === was && innerHeight <= vh) return; layout(); if (T !== T0) { for (const c of tiles) if (c) { c.at = 0; c.width = c.height = 0 } y0 = 0; if (scene) scene.off = 0 } if (scene) { scene.grid = T; scene.w = 0; scene.resize(); scene.dirty = true } wake() }
  again(); new ResizeObserver(again).observe(sec); addEventListener('resize', again); document.fonts?.ready.then(() => open >= 0 && tell(open, 1)); if (calm) addEventListener('scroll', () => { if (sec.clientWidth) { if (scene) scene.dirty = true; wake() } }, { passive: true })
}
