// The moon over the footer: a real ball. Its craters come from a picture of which way the ground faces, so the light crawls over them.
import { FULL } from './film.js'
const FS = `#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D M; uniform vec3 sun; uniform float px;
void main(){ vec2 p=vec2(v.x,1.-v.y)*2.-1.; float r=length(p), a=smoothstep(1.,1.-px,r); if(a<=0.){ o=vec4(0); return; } vec2 u=p*.975*.5+.5; u.y=clamp(u.y,.004,.996); vec3 b=pow(textureLod(M,vec2(u.x,u.y/3.),0.).rgb,vec3(2.2)), n=textureLod(M,vec2(u.x,(u.y+1.)/3.),0.).xyz*2.-1.; vec3 s=vec3(p,sqrt(max(0.,1.-r*r))); n=normalize(vec3(n.x,-n.y,n.z)*.55+s);
  vec3 L=normalize(sun); float d=smoothstep(-.06,.95,dot(n,L)*.72+dot(s,L)*.28); vec3 c=b*(d*1.45*vec3(1.,.95,.86)+vec3(.030,.045,.105)); c+=vec3(.05,.08,.18)*pow(r,5.); c=c/(c+.55)*1.42; o=vec4(pow(c,vec3(1./2.2)),1.)*a; }`
export function moon({ make, calm }) {
  return make('#scene-moon', { textures: ['mat/moon'], progs: [['moon', FULL, FS]], paint(G, s) { if (!G.has(['mat/moon'])) return false; const p = s.ptr, x = p.on ? p.x / s.w * 1.6 - .8 : calm ? -.62 : -.55 + Math.sin(s.t * .3) * .5, y = p.on ? p.y / s.h * 1.4 - .7 : -.42 + s.cam.y * .8; s.mx = (s.mx ?? x) + (x - (s.mx ?? x)) * .05; s.my = (s.my ?? y) + (y - (s.my ?? y)) * .05; G.draw(G.prog('moon', FULL, FS), { sun: [s.mx, s.my, .62], px: 3 / (s.w * s.dpr) }, { M: 'mat/moon' }) } })
}
