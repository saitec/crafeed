// What is loose in the air in front of every set: clay petals, each one a small curved sheet that tumbles and catches the light, and specks of
// dust or fireflies at many distances. They answer the same wind, camera and lamp as the set behind them.
import { rows } from './render.js'
const NP = 18, TAU = Math.PI * 2, clamp = (v, a, b) => Math.max(a, Math.min(b, v))
const PV = `#version 300 es
precision highp float; uniform vec2 V; uniform vec4 P[${NP}], R[${NP}]; out vec2 u; out vec3 n; out vec2 at; flat out float kind, a, far;
void main(){ vec4 p=P[gl_InstanceID], r=R[gl_InstanceID]; int c=gl_VertexID/6, k=gl_VertexID%6; vec2 g=vec2(c%6,c/6)+vec2(k==1||k==3||k==4,k==2||k==4||k==5), q=g/6.; u=q; vec2 e=q-.5;
  vec3 s=vec3(e.x,e.y*.82,.55*e.y*e.y-.75*e.x*e.x), N=normalize(vec3(1.5*e.x,-1.34*e.y,1.)); // cupped along, arched across
  float A=cos(r.x), B=sin(r.x), C=cos(r.y), D=sin(r.y), E=cos(r.z), F=sin(r.z); mat3 M=mat3(E,F,0,-F,E,0,0,0,1)*mat3(C,0,-D,0,1,0,D,0,C)*mat3(1,0,0,0,A,B,0,-B,A); s=M*s; n=M*N; vec2 w=p.xy+s.xy*p.z/(1.-s.z*.45); at=w; kind=r.w; a=p.w; far=p.z; gl_Position=vec4(w.x/V.x*2.-1.,1.-w.y/V.y*2.,0,1); }`
const PF = `#version 300 es
precision highp float; in vec2 u, at; in vec3 n; flat in float kind, a, far; out vec4 o; uniform sampler2D A, B, C; uniform vec4 lamp; uniform vec3 key;
void main(){ float b=smoothstep(70.,150.,far)*3.; vec4 t=kind<.5?texture(A,u,b):kind<1.5?texture(B,u,b):texture(C,u,b); if(t.a<.01) discard; vec3 N=normalize(n)*(gl_FrontFacing?1.:-1.), c=pow(t.rgb/t.a,vec3(2.2)); if(N.z<0.) N=-N; vec3 L=vec3(-.50,-.62,.60); float d=max(0.,dot(N,L)), back=max(0.,dot(-N,L)); vec2 g=(lamp.xy-at)/lamp.z; float l=exp(-dot(g,g))*lamp.w;
  c=c*(key*(.34+1.15*d+.45*back)+l*vec3(1.6,1.2,.8))+pow(max(0.,dot(N,normalize(L+vec3(0,0,1)))),22.)*.10*key; c=c/(c+.75)*1.62; o=vec4(pow(c,vec3(1./2.2)),1.)*t.a*a; }`
const MV = `#version 300 es
precision highp float; uniform vec2 V, cam; uniform vec4 lamp, band; uniform float t, dpr, fly, off; out vec4 c; flat out float soft; float h(float n){ return fract(sin(n*127.1)*43758.5453); }
void main(){ float f=float(gl_VertexID)+1., z=.25+h(f)*h(f+.5)*1.9; vec2 p=vec2(h(f+.1)+sin(t*(.11+.1*h(f+.6))+f)*.05,h(f+.2)-t*.008*z+sin(t*.19+f*2.)*.03-off/V.y); p=fract(p)*vec2(1.12,1.)-vec2(.06,0.); p.y=mix(band.x,band.y,p.y); p=p*V+cam*(z-.6)*1.6; vec2 g=(p-lamp.xy)/lamp.z; float near=exp(-dot(g,g))*lamp.w, tw=.5+.5*sin(t*(.7+h(f+.3))+f*2.);
  float big=step(1.45,z); soft=mix(0.,1.,big); c=fly>.5?vec4(1.,.66,.20,1.)*(tw*tw*.95):vec4(1.,.88,.64,1.)*(mix(.34,.10,big)*(.35+.65*tw)+near*mix(.75,.16,big)); float s=fly>.5?26.+22.*z:mix(2.2+3.4*z,16.+9.*z,big); gl_PointSize=s*dpr; gl_Position=vec4(p.x/V.x*2.-1.,1.-p.y/V.y*2.,0,1); }`
const MF = `#version 300 es
precision highp float; in vec4 c; flat in float soft; uniform float fly; out vec4 o; void main(){ float d=length(gl_PointCoord-.5)*2.; float k=fly>.5?exp(-d*d*9.)*.55*smoothstep(1.,.7,d)+smoothstep(.16,.05,d):mix(smoothstep(1.,.1,d),smoothstep(1.,.88,d)*(.7+.5*smoothstep(.4,.95,d)),soft); o=vec4(c.rgb*k,0.); }`
export const LOOSE = ['petal0', 'petal1', 'petal3'], AIR = [['petal', PV, PF], ['mote', MV, MF]]
export class Loose {
  constructor({ n = 0, kinds = [0, 1, 2], key = [1, .96, .88], fly = 0, band = [0, 1], floor = 1, calm }) { Object.assign(this, { n: calm ? 0 : n, kinds, key, fly, band, floor, calm }) // floor: where the words start, petals fade before it
    this.P = [] }
  add(x, y, vx, vy, s) { if (this.calm || this.P.length >= NP) return; const r = Math.random; this.P.push({ x, y, vx, vy, s, a: [r() * TAU, r() * TAU, r() * TAU], w: [(r() - .5) * 3, 1 + r() * 2, (r() - .5) * 1.6], k: this.kinds[r() * this.kinds.length | 0], ph: r() * TAU, l: 0 }) }
  // a tapped flower lets a few go
  burst(x, y, s) { for (let i = 0; i < 7; i++) { const a = -Math.PI * Math.random(), v = 90 + Math.random() * 190; this.add(x + Math.cos(a) * s * .6, y + Math.sin(a) * s * .5, Math.cos(a) * v, Math.sin(a) * v - 60, 20 + Math.random() * 16) } }
  draw(G, s, dt, { cam, air, lamp }) {
    const { w, h, ptr } = s, small = w < 700, want = Math.min(NP - 7, Math.round(this.n * (small ? .8 : 1))), t = s.t, sp = Math.hypot(ptr.vx, ptr.vy); if (!this.begun) { this.begun = 1; for (let i = 0; i < want; i++) this.add(Math.random() * w, Math.random() * h * .8, 0, 20, this.size(small)) } else if (this.P.length < want && Math.random() < dt * 1.2) this.add(Math.random() * w * 1.2 - w * .1, -50, 0, 30, this.size(small))
    for (const p of this.P) { p.l += dt; const z = p.s / 34, f = Math.sin(t * 1.3 + p.ph); p.vx += ((f * 34 + 10) * z - p.vx * .8) * dt; p.vy += ((38 + 20 * Math.cos(t * 1.9 + p.ph)) * z - air * 900 * z - p.vy * .9) * dt; if (sp > 60) { const dx = p.x - ptr.x, dy = p.y - ptr.y, k = Math.exp(-(dx * dx + dy * dy) / 14000) * dt * 4; p.vx += ptr.vx * k; p.vy += ptr.vy * k; p.w[2] += k * 6 }
      p.x += p.vx * dt; p.y += p.vy * dt; const q = 1 + Math.hypot(p.vx, p.vy) / 160; for (let i = 0; i < 3; i++) p.a[i] += p.w[i] * dt * .55 * q } // faster through the air, faster it tumbles
    this.P = this.P.filter((p) => p.y < h * this.floor + 70 && p.x > -120 && p.x < w + 120 && p.y > -260).sort((a, b) => a.s - b.s); const L = [lamp[0], lamp[1], lamp[2], lamp[3]]
    if (this.P.length && G.has(LOOSE)) for (const back of [1, 0]) G.draw(G.prog('petal', PV, PF), { V: [w, h], P: rows(this.P.map((p) => [p.x + cam[0] * p.s / 34, p.y + cam[1] * p.s / 34, p.s, clamp(p.l * 2, 0, 1) * clamp((h * this.floor - p.y) / 90, 0, 1)]), NP), R: rows(this.P.map((p) => [...p.a, p.k]), NP), lamp: L, key: this.key }, { A: LOOSE[0], B: LOOSE[1], C: LOOSE[2] }, { n: 216, copies: this.P.length, how: 'over', cull: back ? 'far' : 'near' })
    if (!this.calm) G.draw(G.prog('mote', MV, MF), { V: [w, h], cam, lamp: L, off: s.off, band: [...this.band, 0, 0], t, dpr: s.dpr, fly: this.fly }, {}, { n: this.fly ? 26 : small ? 46 : 80, how: 'add' })
  }
  size(small) { const r = Math.random(); return (small ? 20 : 24) + r * r * (small ? 44 : 70) }
}
