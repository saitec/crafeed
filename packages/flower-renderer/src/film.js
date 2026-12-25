// Your Muppet Web engine, pointed at a set outdoors: the same moving lens, moving lamp and sampled sky, averaged.
// The one thing added: every sample also draws each layer on its own (with real holes round it), so the page can lean one flower without the rest.
import * as THREE from '../lib/three.module.min.js'
import { Engine, uSeed, uKey, uSky } from './engine.js'
export function material() {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: .5, metalness: 0 })
  m.onBeforeCompile = (s) => {
    s.uniforms.uKey = uKey; s.uniforms.uSky = uSky
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec3 uKey, uSky; attribute vec2 aM; attribute vec4 aQ; varying vec2 vM; varying vec4 vQ;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvM=aM; vQ=aQ;')
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec2 vM; varying vec4 vQ;
float h1(float p){ return fract(sin(p*127.1)*43758.5453); } float n1(float x){ float i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(h1(i),h1(i+1.),f); }
float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
// fine lines running the length of the petal, fading out at the tip
float vein(vec4 q){ float a=.5+.5*cos(q.y*44.+n1(q.x*3.+q.w)*1.6), b=n2(vec2(q.y*26.+q.w*3.,q.x*1.1)); return mix(.55,a*.55+b*.45,smoothstep(1.,.55,q.x)); }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
 if(vQ.z>.5&&vQ.z<1.5){ float k=vein(vQ); diffuseColor.rgb*=mix(.93,1.03,k); } if(vQ.z>1.5){ float b=n2(vec2(vQ.y*9.,vQ.x*60.+vQ.w)); diffuseColor.rgb*=mix(.45,1.35,b); }`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=vM.y;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
 if(vQ.z>.5){ float hh=vQ.z<1.5?vein(vQ)*.0045:n2(vec2(vQ.y*9.,vQ.x*60.+vQ.w))*.03; vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition); vec3 r1=cross(dy,normal),r2=cross(normal,dx); float dt=dot(dx,r1); vec3 gg=sign(dt)*(dFdx(hh)*r1+dFdy(hh)*r2); vec3 nn=abs(dt)*normal-gg; if(dot(nn,nn)>1e-20) normal=normalize(nn); }`)
      .replace('#include <lights_physical_pars_fragment>', `#include <lights_physical_pars_fragment>
void RE_Direct_Leaf(const in IncidentLight dl,const in vec3 gp,const in vec3 gn,const in vec3 gv,const in vec3 gc,const in PhysicalMaterial m,inout ReflectedLight rl){
  float nl=dot(gn,dl.direction), T=vM.x, f=clamp((nl+.25*T)/(1.+.25*T),0.,1.), b=clamp(-nl,0.,1.); vec3 E=dl.color*RECIPROCAL_PI, d=m.diffuseColor;
  rl.directDiffuse+=E*(d*f+T*.95*pow(b,.7)*pow(max(d,0.),vec3(1.5))); rl.directSpecular+=saturate(nl)*dl.color*BRDF_GGX_Leaf(dl.direction,gv,gn,m)*.55; }
#undef RE_Direct
#define RE_Direct RE_Direct_Leaf
`).replace('BRDF_GGX_Leaf(dl.direction,gv,gn,m)', 'BRDF_GGX(dl.direction,gv,gn,m)')
  }; return m
}
const F = THREE.FloatType, HF = THREE.HalfFloatType
export class Film extends Engine {
  // layers: [{name, group, box:[x0,y0,x1,y1] in 0..1 of the frame, top left first}]
  begin(layers, W, H) { this.W = W; this.H = H; this.L = layers; let mw = 1, mh = 1
    for (const l of layers) { const [a, b, c, d] = l.box; l.x = Math.floor(a * W); l.y = Math.floor(b * H); l.w = Math.ceil((c - a) * W); l.h = Math.ceil((d - b) * H); mw = Math.max(mw, l.w); mh = Math.max(mh, l.h); const f = () => new THREE.WebGLRenderTarget(l.w, l.h, { type: F, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); l.A = f(); l.B = f(); l.one = new THREE.WebGLRenderTarget(l.w, l.h, { type: HF, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }) }
    this.add = new THREE.ShaderMaterial({ vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: 'varying vec2 vUv; uniform sampler2D a,b; uniform float k,lim; void main(){ vec4 s=texture2D(b,vUv); s.rgb=min(max(s.rgb,0.),vec3(lim)); if(any(isnan(s))) s=vec4(0.); gl_FragColor=mix(texture2D(a,vUv),s,k); }', uniforms: { a: { value: null }, b: { value: null }, k: { value: 1 }, lim: { value: 6 } }, depthTest: false, depthWrite: false })
    this.r.setClearColor(0, 0); this.n = 0; this.hold0() }
  hold0() { const c = this.camera; c.aspect = this.W / this.H; c.updateProjectionMatrix(); this.hold() }
  sample(i, N) {
    const real = this.r.render.bind(this.r), cam = this.camera, self = this; const all = this.L.map((l) => l.group)
    // let the kit set up lens, lamp and sky exactly as it does; take over at the moment it would draw the picture
    this.w = this.W; this.h = this.H; let done = false
    this.r.render = (sc, c) => { if (sc !== self.scene || done) return done ? undefined : real(sc, c); done = true
      const P = cam.projectionMatrix.clone(), base = P.elements.slice(), e = cam.projectionMatrix.elements; cam.layers.enableAll(); self.r.shadowMap.autoUpdate = true; self.r.setRenderTarget(self.tiny ??= new THREE.WebGLRenderTarget(1, 1)); real(sc, cam); self.r.shadowMap.autoUpdate = false
      for (const l of self.L) { const sx = self.W / l.w, sy = self.H / l.h, cx = (l.x + l.w / 2) / self.W * 2 - 1, cy = 1 - (l.y + l.h / 2) / self.H * 2; for (let k = 0; k < 4; k++) { e[k * 4] = sx * (base[k * 4] - cx * base[k * 4 + 3]); e[k * 4 + 1] = sy * (base[k * 4 + 1] - cy * base[k * 4 + 3]) } cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
        cam.layers.set(l.id); self.r.setRenderTarget(l.one); self.r.clear(); real(sc, cam) }
      cam.layers.set(0) }
    const blit = this.blit; this.blit = () => {}; super.sample(i, N); this.blit = blit; this.r.render = real; this.r.shadowMap.autoUpdate = true
    for (const l of this.L) { const u = this.add.uniforms; u.a.value = l.A.texture; u.b.value = l.one.texture; u.k.value = 1 / (i + 1); u.lim.value = this.clamp; this.quad.material = this.add; this.r.setRenderTarget(l.B); real(this.qs, this.qc); [l.A, l.B] = [l.B, l.A] }
  }
  take(l) { const b = new Float32Array(l.w * l.h * 4); this.r.readRenderTargetPixels(l.A, 0, 0, l.w, l.h, b); return b }
}
