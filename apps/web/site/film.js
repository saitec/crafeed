// What the handmade sets share. Each is a model built and path traced once, with its kinds of light kept in separate pictures.
// The page mixes those lights live, bends what the wind would bend, and finishes it like film.
export const VIEW = `#version 300 es
precision highp float; uniform vec2 V, S, O; uniform vec4 pic;` // V: the window, S: the whole picture, O: where the window sits on it, all in page pixels
// what the picture panel can change: the big soft light, the small lamps, grain, dark corners
export const dials = (G) => ({ pic: [G.peek === 2 ? 0 : 1, G.peek === 1 ? 0 : 1, G.set.grain ? 1 : 0, G.set.edges ?? 1] })
// Real depth. Z says how near every bit of the set is (1 nearest); cam is how far the near things slide when the camera moves. A ray walks in from the
// front until it meets something, in steps of a pixel and a half, so a flower really does pass in front of the hill behind it.
// Z is two pictures, one above the other: how near things are, and below it exactly where the open sky is.
// The near shapes in Z reach a few pixels past their real edges, so when one slides away what stretches into the gap is only sky.
export const DEPTH = `
uniform sampler2D Z; uniform vec3 cam; float half2(float y,float l){ return clamp(y,.004,.996)*.5+l; } float nearAt(vec2 p){ return textureLod(Z,vec2(p.x/S.x,half2(p.y/S.y,0.)),0.).r; } float skyAt(vec2 p, float l){ return textureLod(Z,vec2(p.x/S.x,half2(p.y/S.y,.5)),l).r; }
vec2 look(vec2 p, vec2 c, float piv){ if(dot(c,c)<.04) return p; float n=clamp(ceil(length(c)/1.6),3.,16.), a=1., b=1.; for(float i=1.;i<=n;i++){ b=1.-i/n; if(nearAt(p-c*(b-piv))>=b) break; a=b; } for(int j=0;j<4;j++){ float h=(a+b)*.5; if(nearAt(p-c*(h-piv))>=h) b=h; else a=h; } return p-c*(b-piv); }`
export const TONE = `
vec3 dec(vec3 e){ vec3 p=pow(e,vec3(2.2)); return .6*p/max(1.-p,.02); }
vec3 agx(vec3 c){ c=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104)*max(c,1e-6); c=clamp((log2(c)+12.47393)/16.5,0.,1.);
  vec3 x2=c*c, x4=x2*x2; c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232; float l=dot(c,vec3(.2126,.7152,.0722)); c=pow(max(c,0.),vec3(1.32)); l=pow(l,1.32); c=l+(c-l)*1.22; return mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116)*c; }`
export const NOISE = `
float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n2(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }`
export const FULL = `#version 300 es
out vec2 v; void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); v=p*.5+.5; gl_Position=vec4(p,0,1); }`
