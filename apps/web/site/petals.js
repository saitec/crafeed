// Loose petals, and the air that carries them.
// The petals live on the graphics card: one pool per scene, moved there and drawn from there, so a few hundred cost about what twenty used to.
// A flower that sheds takes only slots whose petal has finished. The same petals are drawn twice over water, once in the air and once mirrored,
// and one that touches down floats, turns slowly and leaves its own rings.
import { rows } from './render.js'
const ES = 6, BS = 3, GW = 32, GH = 20, clamp = (v, a, b) => Math.max(a, Math.min(b, v))
// The air: a small box of real, swirling air. Your hand stirs it, petals and stems feel it, and it sleeps when nothing moves
export class Air {
  constructor() { const n = GW * GH; this.u = new Float32Array(n); this.v = new Float32Array(n); this.a = new Float32Array(n); this.b = new Float32Array(n); this.p = new Float32Array(n); this.d = new Float32Array(n); this.px = new Uint8Array(n * 4).fill(128); this.max = 0 }
  at(x, y) { if (!this.max) return [0, 0]; const i = clamp(x / this.w * GW, 0, GW - 1) | 0, j = clamp(y / this.h * GH, 0, GH - 1) | 0; return [this.u[j * GW + i], this.v[j * GW + i]] }
  step(dt, ptr, w, h) {
    this.w = w; this.h = h; const { u, v, a, b, p, d } = this, cx = w / GW, cy = h / GH, fast = ptr.on ? Math.hypot(ptr.vx, ptr.vy) : 0; if (fast < 50 && !this.max) return
    if (fast >= 50) { const gx = ptr.x / cx, gy = ptr.y / cy, k = Math.min(1, dt * 14), vx = clamp(ptr.vx, -1100, 1100) * .55, vy = clamp(ptr.vy, -1100, 1100) * .55; for (let j = Math.max(1, gy - 3 | 0); j < Math.min(GH - 1, gy + 4); j++) for (let i = Math.max(1, gx - 3 | 0); i < Math.min(GW - 1, gx + 4); i++) { const f = k * Math.exp(-((i + .5 - gx) ** 2 + (j + .5 - gy) ** 2) / 2.4), n = j * GW + i; u[n] += (vx - u[n]) * f; v[n] += (vy - v[n]) * f } }
    // it moves with itself, then is made to swirl instead of squash
    const fade = Math.exp(-dt * 1.1); let max = 0; for (let j = 1; j < GH - 1; j++) for (let i = 1; i < GW - 1; i++) { const n = j * GW + i, x = clamp(i - u[n] * dt / cx, 0, GW - 1.01), y = clamp(j - v[n] * dt / cy, 0, GH - 1.01), I = x | 0, J = y | 0, s = x - I, t = y - J, m = J * GW + I, f = (q) => ((q[m] * (1 - s) + q[m + 1] * s) * (1 - t) + (q[m + GW] * (1 - s) + q[m + GW + 1] * s) * t) * fade; a[n] = f(u); b[n] = f(v) }
    for (let j = 1; j < GH - 1; j++) for (let i = 1; i < GW - 1; i++) { const n = j * GW + i; d[n] = -.5 * (a[n + 1] - a[n - 1] + b[n + GW] - b[n - GW]) }
    for (let k = 0; k < 7; k++) for (let j = 1; j < GH - 1; j++) for (let i = 1; i < GW - 1; i++) { const n = j * GW + i; p[n] = (d[n] + p[n - 1] + p[n + 1] + p[n - GW] + p[n + GW]) * .25 }
    for (let j = 1; j < GH - 1; j++) for (let i = 1; i < GW - 1; i++) { const n = j * GW + i; u[n] = a[n] - .5 * (p[n + 1] - p[n - 1]); v[n] = b[n] - .5 * (p[n + GW] - p[n - GW]); max = Math.max(max, Math.abs(u[n]), Math.abs(v[n])) }
    if (max < 5 && fast < 50) { u.fill(0); v.fill(0); p.fill(0); max = 0 } this.max = max; const q = 127 / Math.max(1, max); for (let n = 0; n < u.length; n++) { this.px[n * 4] = 128 + u[n] * q; this.px[n * 4 + 1] = 128 + v[n] * q }
  }
  give(G) { const g = G.g; let e = G.tex.air; g.activeTexture(g.TEXTURE0); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); if (!e) { e = G.tex.air = { t: g.createTexture(), size: [GW, GH] }; g.bindTexture(g.TEXTURE_2D, e.t); g.texStorage2D(g.TEXTURE_2D, 1, g.RGBA8, GW, GH); for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v) } else g.bindTexture(g.TEXTURE_2D, e.t); g.texSubImage2D(g.TEXTURE_2D, 0, 0, 0, GW, GH, g.RGBA, g.UNSIGNED_BYTE, this.px) }
}
const HEAD = `#version 300 es
precision highp float; layout(location=0) in vec4 a0; layout(location=1) in vec4 a1; layout(location=2) in vec4 a2; layout(location=3) in vec4 a3; uniform vec2 V; uniform float t, water;
float h1(float n){ return fract(sin(n*91.345)*47453.5453); } float floatAt(float z){ return mix(water+V.y*.035,V.y*.97,z*z); }
` // a0: place, size, age. a1: speed, life, how near. a2: the way it is turned, and seconds since it landed (-1 in the air). a3: colour, a number of its own
const MOVE = ['p_move', HEAD + `uniform vec4 E[${ES}], D[${ES}], C[${ES}], B[${BS}]; uniform float dt, N, wind, fall, side, puff; uniform sampler2D F; out vec4 b0, b1, b2, b3;
vec2 curl(vec2 p){ float e=t*.13; return vec2(sin(p.y*1.7+e*3.)+.6*cos(p.y*3.1-p.x*1.3+e*5.),sin(p.x*1.9-e*2.)+.6*cos(p.x*2.7+p.y*1.1-e*4.)); }
void main(){ vec4 p=a0, v=a1, r=a2, c=a3; float id=float(gl_VertexID); gl_Position=vec4(0); gl_PointSize=1.;
  if(p.w>=v.z){ p.w=1e4; v.z=1.; for(int i=0;i<${ES};i++) if(mod(id-E[i].x+N,N)<E[i].y){ float s=id+t*7.13, a=6.2832*h1(s), q=h1(s+1.); vec2 d=vec2(cos(a),sin(a)); p=vec4(E[i].zw+d*D[i].x*(.35+.65*q),C[i].w*mix(.72,1.35,pow(h1(s+2.),2.)),0.); v=vec4(D[i].yz+d*D[i].w*(.35+h1(s+3.)),10.+7.*h1(s+4.),h1(s+5.)); r=vec4(6.28*h1(s+6.),6.28*h1(s+7.),a+1.57,-1.); c=vec4(C[i].rgb,h1(s+8.)); break; } }
  else { p.w+=dt; vec2 g=(texture(F,p.xy/V).rg-128./255.)*255./127.*puff; float o=c.w*6.28, sp=length(v.xy);
    if(r.w<0.){ float flat_=abs(cos(r.x)); vec2 want=vec2(side+wind*170.,fall*mix(1.35,.62,flat_))+curl(p.xy*.0042+o*.2)*vec2(20.,11.)+vec2(sin(t*1.5+o*3.)*30.*flat_,0.)+g; v.xy+=(want-v.xy)*(1.-exp(-dt*(1.25+length(g)*.012)));
      for(int i=0;i<${BS};i++) if(B[i].w>0.){ vec2 d=p.xy-B[i].xy; float l=length(d)+1., k=(l-B[i].z*820.)/95.; v.xy+=d/l*exp(-k*k)*B[i].w*exp(-B[i].z*2.2)*2700.*dt; r.y+=exp(-k*k)*dt*8.; }
      r.xyz+=vec3(1.1+c.w,.7-1.5*c.w,.9*(c.w-.5))*dt*(.75+sp/95.); p.xy+=v.xy*dt*mix(.75,1.2,v.w);
      if(water>0.&&v.y>0.&&p.y>=floatAt(v.w)&&p.y<floatAt(v.w)+40.){ r.w=0.; p.y=floatAt(v.w); v.xy*=vec2(.5,.08); } }
    else { r.w+=dt; v.xy*=exp(-dt*3.4); v.xy+=(g*.55+vec2(5.,0.)+curl(p.xy*.005)*3.)*dt*2.; float k=1.-exp(-dt*5.); r.x+=(1.18+.05*sin(t*2.+o)-r.x)*k; r.y+=(.06*sin(t*1.6+o*2.)-r.y)*k; r.z+=.12*(c.w-.5)*dt; p.xy+=v.xy*dt; if(r.w>9.) p.w=v.z; }
    if(p.y>V.y+90.||p.x<-160.||p.x>V.x+160.||p.y<-420.) p.w=v.z; }
  b0=p; b1=v; b2=r; b3=c; }`, `#version 300 es
precision mediump float; out vec4 o; void main(){ o=vec4(0); }`, ['b0', 'b1', 'b2', 'b3']]
// one petal: a thin sheet, cupped across, curled along, more so as it ages. The light behind it comes through
const LOOK = ['p_look', HEAD + `uniform vec2 cam; uniform float slim, mirror, floor_; out vec2 q; out vec3 n, col; out vec2 at; flat out float a, soft, seed;
void main(){ int c=gl_VertexID/6, k=gl_VertexID%6; vec2 g=(vec2(c%4,c/4)+vec2(k==1||k==3||k==4,k==2||k==4||k==5))/vec2(4.,6.)*2.-1.; q=g*1.08; float gone=step(a1.z,a0.w), age=a0.w/a1.z, o=a3.w*6.28, wet=step(0.,a2.w);
  float cup=mix(.75,.25,a3.w)*(1.-wet*.6), cr=mix(.18,.62,fract(a3.w*7.3))+.35*age+.10*sin(t*3.+o); vec3 s=vec3(q.x*slim,q.y,cup*q.x*q.x*slim-cr*q.y*q.y*.5*(1.-wet*.7)), N=normalize(vec3(-2.*cup*q.x,cr*q.y*(1.-wet*.7),1.));
  float w=.5*(fract(a3.w*3.7)-.5)*(q.y+1.), cw=cos(w), sw=sin(w); s.xz=vec2(s.x*cw-s.z*sw,s.x*sw+s.z*cw); N.xz=vec2(N.x*cw-N.z*sw,N.x*sw+N.z*cw);
  float A=cos(a2.x),B=sin(a2.x),C=cos(a2.y),D=sin(a2.y),E=cos(a2.z),F=sin(a2.z); mat3 M=wet>.5?mat3(1,0,0,0,A,B,0,-B,A)*mat3(E,F,0,-F,E,0,0,0,1):mat3(E,F,0,-F,E,0,0,0,1)*mat3(C,0,-D,0,1,0,D,0,C)*mat3(1,0,0,0,A,B,0,-B,A); s=M*s; n=M*N;
  float size=a0.z*smoothstep(0.,.35,a0.w); vec2 p=a0.xy+cam*a0.z*.03+s.xy*size/(1.-s.z*.28); a=(1.-gone)*smoothstep(1.,.93,age)*(wet>.5?smoothstep(9.,7.5,a2.w):1.)*clamp((floor_-a0.y)/90.,0.,1.);
  if(mirror>.5){ float l=floatAt(a1.w); p.y=2.*l-p.y; float up=l-a0.y; p.x+=sin(p.y*.05+t*1.7)*(2.+up*.02); a*=(1.-wet)*.42*smoothstep(l*.9,0.,up)*smoothstep(water,water+18.,p.y); n.y=-n.y; }
  at=p; col=a3.rgb; soft=smoothstep(30.,62.,a0.z); seed=a3.w; gl_Position=a<=0.?vec4(2.,2.,2.,1.):vec4(p.x/V.x*2.-1.,1.-p.y/V.y*2.,0.,1.); }`, `#version 300 es
precision highp float; in vec2 q, at; in vec3 n, col; flat in float a, soft, seed; out vec4 o; uniform vec4 lamp; uniform vec3 key, sky, sun; uniform float round_;
void main(){ float y=q.y*.5+.5, w=round_>.5?sqrt(max(0.,1.-pow(abs(q.y-.12)/1.1,2.3)))*mix(.35,1.,smoothstep(-1.,-.1,q.y)):(.40+.60*smoothstep(-1.,.35,q.y))*sqrt(max(0.,1.-pow(max(0.,q.y-.25)/.75,2.6))), tip=1.-.045*(1.-abs(cos(q.x*4.7+seed*6.)))-(round_>.5?.10*exp(-q.x*q.x*60.):0.);
  float ex=(w-abs(q.x)), ey=min(tip-q.y,q.y+1.), e=min(ex*.9,ey), f=max(fwidth(e),.002)+soft*.10, m=smoothstep(0.,f,e+f*.25*(1.-soft)); if(m<=.003) discard;
  vec3 N=normalize(n); if(N.z<0.) N=-N; vec3 L=normalize(sun); float d=dot(N,L), hit=max(0.,d), thru=pow(max(0.,-d),.7); vec3 base=pow(mix(mix(col,vec3(1.,.985,.95),.72),col,smoothstep(.05,.62,y)),vec3(2.2)); // paler where it was held
  float vein=.93+.07*cos(q.x/max(w,.05)*17.+seed*5.)*smoothstep(1.,.5,y); vec2 g=(lamp.xy-at)/lamp.z; float l=exp(-dot(g,g))*lamp.w, crease=1.-.22*exp(-q.x*q.x*90.)*smoothstep(.9,.1,y);
  vec3 c=base*(sky*(.55+.25*N.z-.18*N.y)+key*hit*1.05+l*vec3(.7,.55,.36))+pow(base,vec3(1.45))*key*thru*1.35; c*=vein*crease; c+=key*pow(max(0.,dot(N,normalize(L+vec3(0,0,1)))),26.)*.10; c=c/(c+.72)*1.60; o=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1.)*m*a; }`]
// the rings a petal leaves when it touches the water: born from the petal itself, nobody has to send word
const RING = ['p_ring', HEAD + `out vec2 q; flat out float k; void main(){ q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; k=a2.w; float on=step(0.,k)*step(k,2.6)*step(a0.w,a1.z), s=a0.z*(1.2+k*2.4)*mix(.7,1.3,a1.w); vec2 p=a0.xy+q*s*vec2(1.,.30); gl_Position=on<.5?vec4(2.,2.,2.,1.):vec4(p.x/V.x*2.-1.,1.-p.y/V.y*2.,0.,1.); }`, `#version 300 es
precision highp float; in vec2 q; flat in float k; out vec4 o; uniform vec3 sky; void main(){ float d=length(q), z=k*.38; float r=0.; for(int i=0;i<3;i++){ float R=.92-float(i)*.24, w=.045+.02*float(i); r+=exp(-pow((d-R)/w,2.))*(1.-float(i)*.28); } float up=.55-.45*q.y/max(d,.01), a=r*exp(-k*1.5)*smoothstep(0.,.12,k)*.55*step(d,1.); o=vec4(mix(sky*.35,vec3(1.),up)*a,a)*mix(.6,1.,up); }`]
export const PETALS = [MOVE, LOOK], WET = [RING]
export class Petals {
  // slim: how narrow, round: blossom not daisy, sun: where the light comes from (page directions, z towards you), water and floor in page pixels
  constructor({ slim = .30, round = 0, key = [1.25, 1.12, .92], sky = [.62, .70, .82], sun = [-.42, -.66, -.62], fall = 46, side = 14, small = 0 } = {}) { Object.assign(this, { slim, round, key, sky, sun, fall, side, n: small ? 140 : 300, next: 0, queue: [], waves: [], air: new Air(), alive: 0 }) }
  // n petals from around a point. They take the next free slots; a slot that is still flying says no
  shed(x, y, r, n, col, size, { vx = 0, vy = 10, burst = 30 } = {}) { if (this.queue.length > 24) return; this.queue.push([[this.next, n, x, y], [r, vx, vy, burst], [...col, size]]); this.next = (this.next + n) % this.n; this.alive = 26 }
  wave(x, y, k = 1) { this.waves.push([x, y, 0, k]); if (this.waves.length > BS) this.waves.shift() }
  build(G) { const g = G.g; this.on = G.va; const d = new Float32Array(this.n * 16); for (let i = 0; i < this.n; i++) { d[i * 16 + 3] = 1e4; d[i * 16 + 6] = 1 } this.set = [0, 1].map(() => { const b = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, b); g.bufferData(g.ARRAY_BUFFER, d, g.DYNAMIC_COPY); const va = [0, 1].map((each) => { const v = g.createVertexArray(); g.bindVertexArray(v); g.bindBuffer(g.ARRAY_BUFFER, b); for (let i = 0; i < 4; i++) { g.enableVertexAttribArray(i); g.vertexAttribPointer(i, 4, g.FLOAT, false, 64, i * 16); g.vertexAttribDivisor(i, each) } return v }); return { b, va } }); g.bindVertexArray(null); g.bindBuffer(g.ARRAY_BUFFER, null) }
  move(G, dt, w, h, { t, wind = 0, water = 0 }) {
    for (const q of this.waves) q[2] += dt; this.waves = this.waves.filter((q) => q[2] < 1.8); this.alive = Math.max(0, this.alive - dt); if (!this.alive || this.broken) return
    try { if (this.on !== G.va) this.build(G); const g = G.g, now = this.queue.splice(0, ES), [a, b] = this.set, p = G.prog(...MOVE); this.air.give(G)
      g.enable(g.RASTERIZER_DISCARD); g.bindBufferBase(g.TRANSFORM_FEEDBACK_BUFFER, 0, b.b); G.draw(p, { V: [w, h], t, dt: Math.min(dt, .05), N: this.n, wind, water, fall: this.fall, side: this.side, puff: Math.max(1, this.air.max) * (this.air.max ? 1 : 0), E: rows(now.map((q) => q[0]), ES), D: rows(now.map((q) => q[1]), ES), C: rows(now.map((q) => q[2]), ES), B: rows(this.waves, BS) }, { F: 'air' }, { n: this.n, va: a.va[0], feed: true }); g.bindBufferBase(g.TRANSFORM_FEEDBACK_BUFFER, 0, null); g.disable(g.RASTERIZER_DISCARD); this.set = [b, a] } catch (e) { this.broken = true; G.g.disable(G.g.RASTERIZER_DISCARD); console.warn('Petals: off.', e) }
  }
  draw(G, w, h, { t, cam = [0, 0], lamp = [0, 0, 1, 0], water = 0, floor = 1e5 }) {
    if (!this.alive || this.broken || !this.set) return; const va = this.set[0].va[1], u = { V: [w, h], t, cam, water, slim: this.slim, round_: this.round, lamp, key: this.key, sky: this.sky, sun: this.sun, floor_: floor }, o = { n: 144, copies: this.n, how: 'over', va }
    if (water) { G.draw(G.prog(...LOOK), { ...u, mirror: 1 }, {}, o); G.draw(G.prog(...RING), u, {}, { ...o, n: 4, strip: true }) } G.draw(G.prog(...LOOK), { ...u, mirror: 0 }, {}, o)
  }
}
