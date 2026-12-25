// The meadow at seven times of day. Each is one picture, painted once by the full renderer with its flowers all grown, plus a map of how near
// everything is. The light is made here, live: sunbeams that really pass behind the flowers and flicker as leaves would make them flicker. The
// camera moves through the picture, stems bend, water runs, and a card can stand between the hills and the nearest flowers.
import { PLACES } from './places.js'
import { rows } from './render.js'
import { VIEW, NOISE, FULL, DEPTH, dials } from './film.js'
import { Loose, LOOSE, AIR } from './loose.js'
const NS = 20, NR = 6, clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k
// Drawn first and small, because it changes slowly: how much sun gets through on the way here (r), and how far the stems and the wind push this spot (g)
const SLOW = VIEW + `in vec2 v; out vec4 o; uniform vec4 T[${NS}], sun, ray; uniform vec2 N[${NS}]; uniform float t, ns, still, ground, water, span, fore;` + NOISE + DEPTH + `
void main(){ vec2 p=O+vec2(v.x,1.-v.y)*V; float x=0., a=0.;
  for(int i=0;i<${NS};i++){ if(float(i)>=ns) break; vec4 s=T[i]; vec2 n=N[i]; float k=clamp((s.y-p.y)/(s.y-s.w),0.,1.45), c=mix(s.x,s.z,min(k,1.)), r=mix(.35,1.,smoothstep(.55,.85,k))*n.x, d=abs(p.x-c); if(k>0.&&d<r*1.7) x-=n.y*k*k*smoothstep(1.7,1.,d/r)*smoothstep(1.45,1.3,k); } // stems bend, heads follow
  if(still<.5){ float wet=water>0.?smoothstep(water-.004,water+.03,p.y/S.y):0., g=smoothstep(ground,ground+.10,p.y/S.y)*(1.-wet); x+=g*(n2(vec2(p.x*.006-t*.55,p.y*.004))-.5)*S.y*.009; }
  if(ray.x>0.){ vec2 to=sun.xy-p; float r=length(to)/S.y, j=h2(gl_FragCoord.xy); for(int i=0;i<16;i++){ float k=(float(i)+j)/16.*.94, s=r*(1.-k); a+=skyAt(p+to*k,1.5)*(exp(-s*s/(sun.z*sun.z))+.07*exp(-s*1.6)); } }
  float m=0.; if(fore>.5) for(int i=0;i<9;i++) m=max(m,textureLod(Z,vec2((p.x+float(i%3-1)*14.)/S.x,half2((p.y+float(i/3-1)*14.)/S.y,0.)),1.).r); // is anything near the lens around here?
  o=vec4(sqrt(clamp(a/17.2,0.,1.)),.5+.5*x/span,m,1.); }`
const PIC = VIEW + `in vec2 v; out vec4 o; uniform sampler2D A, L; uniform vec4 R[${NR}], lamp, sun, ray, low; uniform vec3 warm, cool, hi, lo; uniform float t, nr, still, water, dye, front, turn, span;` + NOISE + DEPTH + `
vec3 slow(vec2 p){ vec2 u=(p-O)/V; return texture(L,clamp(vec2(u.x,1.-u.y)*low.xy,low.zw,low.xy-low.zw)).rgb; }
void main(){ vec2 p=O+vec2(v.x,1.-v.y)*V; if(front>0.&&slow(p).b<front-.12){ o=vec4(0); return; } vec2 a0=look(p,cam.xy,cam.z), q=a0; float cut=1.; if(front>0.){ cut=smoothstep(front,front+.05,nearAt(a0)); if(cut<=0.){ o=vec4(0); return; } } // second time round: only what stands in front of the card
  float wet=water>0.?smoothstep(water-.004,water+.03,a0.y/S.y):0.; q.x+=(slow(a0).g*2.-1.)*span;
  if(still<.5&&wet>0.){ vec2 w=vec2(sin(p.y*.055+t*1.1+sin(p.x*.012)*2.),cos(p.x*.03+p.y*.05-t*.9)); q+=wet*w*S.y*vec2(.0017,.0010); }
  float spark=0.; if(wet>0.) for(int i=0;i<${NR};i++){ if(float(i)>=nr) break; vec4 r=R[i]; vec2 d=(p-r.xy)*vec2(1.,2.3); float l=length(d), w=exp(-pow((l-r.z*S.y*.17)/(S.y*.016),2.))*r.w*exp(-r.z*1.5), f=sin((l-r.z*S.y*.17)/(S.y*.0062)); q+=wet*w*f*normalize(d+1e-3)*S.y*.007; spark+=wet*w*max(0.,f)*.35; }
  if(front>0.) cut*=1.-smoothstep(.02,.5,skyAt(q,0.)); vec2 u=q/S, dl=lamp.xy-p; vec3 c=texture(A,u).rgb; float open=skyAt(q,0.), l=exp(-dot(dl,dl)/(lamp.z*lamp.z))*lamp.w*mix(.25,1.,1.-open);
  if(dye>0.) c=mix(c,mix(hi,lo,smoothstep(.0,.72,u.y)),dye*open);
  c+=c*(1.-c)*l*.85*pic.y+spark*vec3(.85,.95,1.); if(wet>0.&&still<.5){ float g=n2(vec2(p.x*.05+t*.5,p.y*.22-t*1.1))*n2(vec2(p.x*.07-t*.4,p.y*.27+t*.7)); c+=wet*smoothstep(.46,.66,g)*(.10+l*.5)*vec3(1.,.96,.84); }
  c*=mix(.12,1.,pic.x);
  // Sunbeams. Walk from here to the sun and add up the open sky on the way. Leaves nobody can see, in three sizes, cut the light into broad shafts
  // with fine ones inside. Dust hangs unevenly, and a shaft only shows where there is dust.
  if(ray.x>0.){ vec2 to=sun.xy-p, d=-to/S.y; float r=length(d), a=slow(p+(h2(gl_FragCoord.yx+7.)-.5)*V/vec2(textureSize(L,0))/low.xy).r; vec2 e=d/max(r,.001); float w=t*.05+turn;
    float leaf=n2(e*3.6+vec2(w,-w*.6)+r*.3)*.36+n2(e*10.-vec2(w,-w*.6)*1.7+r*.55)*.36+n2(e*27.+vec2(w,-w*.6)*3.+r*.8)*.28; leaf=mix(1.,smoothstep(.38,.70,leaf)*1.5+smoothstep(.56,.74,leaf)*1.3,ray.y);
    float live=still>.5?.93:.93+.07*sin(t*1.9+sin(t*.73)*2.)+.05*(n2(vec2(t*1.4,3.))-.5), smoke=.74+.52*n2(vec2(d.x*2.6-t*.05,d.y*3.4+t*.02))*(.6+.8*n2(d*7.+vec2(t*.09,0.)));
    float beam=1.-exp(-a*a*1.075*leaf*ray.x*live*smoke*(1.+r*1.5)), cs=1./sqrt(1.+r*r*1.4), hg=.422/pow(1.578-1.52*cs,1.5)*.095; beam*=mix(.86,1.25,clamp(hg,0.,1.))*(1.-(1.-open)*ray.z); beam+=(exp(-r*r*700.)*1.1+exp(-r*13.)*.50+exp(-r*3.6)*.13)*live*(1.-(1.-open)*.55)*min(1.,ray.x*.6); beam=clamp(beam*pic.y*sun.w,0.,1.);
    vec3 k=mix(cool,warm,exp(-r*1.15)); c=c*(1.-beam*.80)+k*beam*.97; }
  vec2 e=v-.5; c*=1.-dot(e,e)*.34*pic.w; c+=(h2(gl_FragCoord.xy+fract(t)*61.)-.5)*.022*pic.z; c=clamp(c,0.,1.); o=vec4(c,1.)*cut; }`
export const MEADOW = ['set', FULL, PIC], SMALL = ['slow', FULL, SLOW]
export function place(name, sel, { make, S, calm, wind, rays, flies = 0, petals = 9, pal, light, floor, zoom = 1, textures = [], progs = [], over = null, sky = null }) {
  const pick = (w, h) => w / h < .95 ? 'm' : 'd', pics = (f) => ['l', 'z'].map((x) => `${name}${f}_${x}`), first = pick(innerWidth, innerHeight), loose = new Loose({ n: petals, pal, light, fly: flies, band: flies ? [.30, .62] : [0, 1], floor, calm }); let K, F, W, H, A, O = [0, 0], stems = [], rips = []
  // the picture is a little bigger than its window, so there is something to see when the camera moves
  const fit = (w, h) => { F = pick(w, h); K = PLACES[name][F]; A = calm ? 0 : F === 'm' ? Math.min(29, w * .054) : w * .017; const m = A * .75; W = Math.max(w + m * 2, (h + m * 2) / K.aspect) * zoom; H = W * K.aspect; O = [(W - w) * .5, H - h - m]; stems = K.stems.slice(0, NS).map(([bx, by, hx, hy, r, kind], i) => stems[i]?.k === F ? stems[i] : { k: F, bx, by, hx, hy, r, kind, a: 0, v: 0, i }) }
  // the still under the canvas is laid out exactly like the live picture, so one can take over from the other and nothing jumps
  const el = document.querySelector(sel), lay = () => { const w = el.clientWidth, h = el.clientHeight; if (!w) return; fit(w, h); Object.assign(el.style, { backgroundImage: `url(img/${name}${F === 'm' ? 'm' : ''}.webp)`, backgroundSize: `${W}px ${H}px`, backgroundPosition: `${-O[0]}px ${-O[1]}px` }) }; new ResizeObserver(lay).observe(el); lay()
  const scene = make(sel, { textures: [...pics(first), ...textures], progs: [MEADOW, SMALL, ...AIR, ...(petals && !calm ? LOOSE(PLACES[name].d.water) : []), ...progs],
    paint(G, s, dt) {
      fit(s.w, s.h); let T = pics(F); if (!G.has(T)) { T = pics(first); if (F !== first || !G.has(T)) return false }
      const { w, h, ptr, t, lamp: L } = s, air = wind(), c = [-s.cam.x * A, s.cam.y * A], big = Math.max(W, 1000), lx = L.x + O[0], ly = L.y + O[1], lit = [Math.max(130, Math.min(w, h) * .30), L.k * .95]; s.glow = (s.glow || 0) * Math.exp(-dt * 1.2)
      for (const f of stems) { const x = f.hx * W, y = f.hy * H, r = f.r * W; if (ptr.on && !calm) { const d = Math.hypot(ptr.x + O[0] - x, ptr.y + O[1] - y); if (d < r * 1.3) { f.v += clamp(ptr.vx, -900, 900) * dt * .9; f.near = 1 } else f.near = 0 } const g = loose.pets?.air.at(x - O[0], y - O[1]); if (g) f.v += clamp(g[0], -400, 400) * dt * r * .012; for (const q of loose.pets?.waves || []) { const dx = x - O[0] - q[0], d = Math.hypot(dx, y - O[1] - q[1]); if (Math.abs(d - q[2] * 820) < 70) f.v += Math.sign(dx) * r * 26 * dt * Math.exp(-q[2] * 2) } f.v += (-f.a * 26 - f.v * 2.6 + (f.i % 2 ? 1 : -.6) * air * r * 14) * dt; f.a = clamp(f.a + f.v * dt, -r * .5, r * .5); f.off = f.a + (calm ? 0 : big * .0028 * (Math.sin(t * (.8 + f.i % 4 * .11) + f.i * 1.9) + .5 * Math.sin(t * 1.9 + f.i)) * (1 + Math.abs(air) * 3)) }
      rips = rips.filter((r) => (r[2] += dt) < 3.4); if (K.water && !calm) { if (Math.random() < dt * .45) rips.push([O[0] + Math.random() * w, H * mix(K.water + .06, .97, Math.random()), .01, .6]); if (ptr.on && ly > (K.water + .02) * H && Math.hypot(ptr.vx, ptr.vy) > 160 && t - (s.rt || 0) > .24) { s.rt = t; rips.push([ptr.x + O[0], ptr.y + O[1], .01, .6]);  } }
      const far = [c[0] * -K.piv, c[1] * -K.piv], q = rays?.[F], d = sky?.(s, dt), set = { V: [w, h], S: [W, H], O, cam: [...c, K.piv], T: rows(stems.map((f) => [f.bx * W, f.by * H, f.hx * W, f.hy * H]), NS), N: rows(stems.map((f) => [f.r * W, f.off]), NS, 2), R: rows(rips.slice(-NR), NR), nr: Math.min(NR, rips.length), span: H * .005 + 4.3 * Math.max(...stems.map((f) => Math.abs(f.off))), lamp: [lx, ly, ...lit], t, ns: stems.length, still: calm ? 1 : 0, ground: K.hor, water: K.water || 0, front: 0, fore: over ? 1 : 0, turn: calm ? 0 : s.cam.y * .10, // beams turn a little as you scroll
        sun: q ? [mix(q[0] * W, O[0] + (d?.sun[0] || 0), d?.k || 0) + far[0], mix(q[1] * H, O[1] + (d?.sun[1] || 0), d?.k || 0) + far[1], rays.reach, 1 + s.glow] : [0, 0, 1, 0], ray: q ? [d?.power || rays.power, rays.gaps, rays.hide, 0] : [0, 0, 0, 0], warm: rays?.warm || [1, 1, 1], cool: d?.cool || rays?.cool || [1, 1, 1], dye: d?.dye || 0, hi: d?.hi || [0, 0, 0], lo: d?.lo || [0, 0, 0], ...dials(G) }
      set.low = G.sketch(G.prog(...SMALL), set, { Z: T[1] }); const tex = { A: T[0], Z: T[1], L: 'low' }; G.draw(G.prog(...MEADOW), set, tex)
      if (over?.(G, s, dt, { c, F, lamp: [L.x, L.y, ...lit] })) G.draw(G.prog(...MEADOW), { ...set, front: K.front || .5 }, tex, { how: 'over' })
      loose.draw(G, s, dt, { cam: c, air, lamp: [L.x, L.y, ...lit], water: K.water ? K.water * H - O[1] : 0, heads: stems.map((f) => [f.hx * W - O[0], f.hy * H - O[1], f.r * W, f.kind]) })
    } })
  if (!scene) return null
  scene.host.addEventListener('pointerdown', (ev) => { if (calm || ev.target.closest('a,button,input,label')) return; const r = scene.box(), x = ev.clientX - r.left + O[0], y = ev.clientY - r.top + O[1]; const f = stems.find((f) => Math.hypot(f.hx * W - x, f.hy * H - y) < f.r * W * 1.1); if (f) { f.v += (f.hx * W > x ? 1 : -1) * Math.max(W * .11, 70); loose.burst(f.hx * W - O[0], f.hy * H - O[1], f.r * W, f.kind); if (flies) scene.glow = 1 } else if (K.water && y > K.water * H && y < H) { rips.push([x, y, .01, 1.2]) } })
  return scene
}
