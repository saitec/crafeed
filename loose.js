// What is loose in the air in front of a set: petals (petals.js moves them) and specks of dust or fireflies at many distances.
import { Petals, PETALS, WET } from './petals.js'
const R = Math.random
export const TINT = { white: [1, .99, .96], pink: [1, .56, .77], blush: [1, .76, .87], rose: [1, .30, .58], magenta: [1, .22, .60], coral: [1, .52, .38], butter: [1, .77, .32], lilac: [.70, .60, 1] }
const MV = `#version 300 es
precision highp float; uniform vec2 V, cam; uniform vec4 lamp, band; uniform float t, dpr, fly, off; out vec4 c; flat out float soft; float h(float n){ return fract(sin(n*127.1)*43758.5453); }
void main(){ float f=float(gl_VertexID)+1., z=.25+h(f)*h(f+.5)*1.9; vec2 p=vec2(h(f+.1)+sin(t*(.11+.1*h(f+.6))+f)*.05,h(f+.2)-t*.008*z+sin(t*.19+f*2.)*.03-off/V.y); p=fract(p)*vec2(1.12,1.)-vec2(.06,0.); p.y=mix(band.x,band.y,p.y); p=p*V+cam*(z-.6)*1.6; vec2 g=(p-lamp.xy)/lamp.z; float near=exp(-dot(g,g))*lamp.w, tw=.5+.5*sin(t*(.7+h(f+.3))+f*2.);
  float big=0.; soft=mix(0.,1.,big); c=fly>.5?vec4(1.,.66,.20,1.)*(tw*tw*.95):vec4(1.,.88,.64,1.)*(mix(.34,.10,big)*(.35+.65*tw)+near*mix(.75,.16,big)); float s=fly>.5?26.+22.*z:mix(2.2+3.4*z,16.+9.*z,big); gl_PointSize=s*dpr; gl_Position=vec4(p.x/V.x*2.-1.,1.-p.y/V.y*2.,0,1); }`
const MF = `#version 300 es
precision highp float; in vec4 c; flat in float soft; uniform float fly; out vec4 o; void main(){ float d=length(gl_PointCoord-.5)*2.; float k=fly>.5?exp(-d*d*9.)*.55*smoothstep(1.,.7,d)+smoothstep(.16,.05,d):mix(smoothstep(1.,.1,d),smoothstep(1.,.88,d)*(.7+.5*smoothstep(.4,.95,d)),soft); o=vec4(c.rgb*k,0.); }`
export const AIR = [['mote', MV, MF]], LOOSE = (wet) => wet ? [...PETALS, ...WET] : PETALS
export class Loose {
  // n: how busy, pal: petal colours, light: how the petals are lit, floor: where the words start, petals fade before it
  constructor({ n = 0, pal = [[1, .99, .96]], light = {}, fly = 0, band = [0, 1], floor = 1, calm }) { Object.assign(this, { n: calm ? 0 : n, pal, fly, band, floor, calm, wait: 0 }); this.pets = n && !calm ? new Petals({ ...light, small: innerWidth < 700 }) : null }
  size(small) { const r = R(); return (small ? 8 : 10) + r * r * (small ? 11 : 17) }
  // a tapped flower lets go all at once, and its neighbours feel it
  burst(x, y, s, kind) { const P = this.pets; if (!P) return; for (const [n, k] of [[9, 1], [6, 1.5], [3, 2.2]]) P.shed(x, y, s * .75, n, TINT[kind] || this.pal[0], this.size(innerWidth < 700) * k * .9, { vy: -70, burst: 210 }); P.wave(x, y, 1) }
  draw(G, s, dt, { cam, air, lamp, water = 0, heads = [] }) {
    const { w, h, ptr, t } = s, small = w < 700, P = this.pets
    if (P) { P.air.step(dt, ptr, w, h); this.wait -= dt
      if (!this.begun) { this.begun = 1; for (let i = 0; i < this.n; i++) P.shed(R() * w, R() * h * .7, 30, 1, this.pal[R() * this.pal.length | 0], this.size(small)) }
      if (this.wait < 0) { this.wait = (6 + R() * 6) / (this.n * (small ? .8 : 1.3)); const f = heads.length && R() < .45 ? heads[R() * heads.length | 0] : null; f ? P.shed(f[0], f[1], f[2], 1, TINT[f[3]] || this.pal[0], this.size(small)) : P.shed(R() * w * 1.2 - w * .15, -40, 30, 1 + (R() < .25), this.pal[R() * this.pal.length | 0], this.size(small)) }
      for (const q of P.waves) for (const [i, f] of heads.entries()) { const d = Math.hypot(f[0] - q[0], f[1] - q[1]); q.seen ??= new Set(); if (d > 40 && !q.seen.has(i) && q[2] * 820 > d) { q.seen.add(i); if (R() < .7) P.shed(f[0], f[1], f[2] * .7, 1 + (R() * 3 | 0), TINT[f[3]] || this.pal[0], this.size(small), { vx: (f[0] - q[0]) / d * 110, vy: -30 }) } }
      P.move(G, dt, w, h, { t, wind: air, water }); P.draw(G, w, h, { t, cam, lamp, water, floor: this.floor < 1 ? h * this.floor : 1e5 }) }
    if (!this.calm) G.draw(G.prog('mote', MV, MF), { V: [w, h], cam, lamp: lamp.slice(0, 4), off: s.off, band: [...this.band, 0, 0], t, dpr: s.dpr, fly: this.fly }, {}, { n: this.fly ? 26 : small ? 46 : 80, how: 'add' })
  }
}
