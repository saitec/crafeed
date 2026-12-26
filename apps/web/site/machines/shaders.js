// From saitec/merins-corner, written there in TypeScript. Crafeed adds the lamp (uLit), words that turn white at night (uInk) and light that splits a little (bend).
export const PHOTO = "vec2(1536.0, 1024.0)";
const POSE = (
  /* glsl */
  `
uniform vec4 uPose;  // centre.xy, scale, rotation
uniform vec4 uTilt;  // rotX, rotY, offset.xy
uniform vec2 uStretch;
uniform vec4 uView;  // photo px -> clip: scale.xy, translate.xy
vec4 place(vec2 p) {
  vec2 d = (p - uPose.xy) * uStretch;
  float c = cos(uPose.w), s = sin(uPose.w);
  d = vec2(c * d.x - s * d.y, s * d.x + c * d.y) * uPose.z;
  float w = 1.0 - (d.x * sin(uTilt.y) + d.y * sin(uTilt.x)) / 1100.0;
  d *= vec2(cos(uTilt.y), cos(uTilt.x));
  vec2 q = uPose.xy + uTilt.zw + d / w;
  return vec4((q * uView.xy + uView.zw) * w, 0.0, w);
}`
);
export const QUAD_VS = (
  /* glsl */
  `#version 300 es
precision highp float;
in vec2 aPos;
uniform vec4 uRect;
out vec2 vP;
${POSE}
void main() {
  vP = mix(uRect.xy, uRect.zw, aPos);
  gl_Position = place(vP);
}`
);
const DARK = (
  /* glsl */
  `
uniform float uDark, uLit, uInk;
vec3 night(vec3 c) {
  // deep colours (a navy, a dark green) are lifted so they still read on a dark page; greys stay
  // words are black by day and white by night, with the same highlights
  if (uInk > 0.5) { float k = dot(c, vec3(0.33)); return mix(c, vec3(0.90, 0.89, 0.93) - 0.16 * (1.0 - smoothstep(0.0, 0.5, k)) + 0.1 * k, uDark); }
  float hi = max(c.r, max(c.g, c.b)), sat = hi > 0.02 ? (hi - min(c.r, min(c.g, c.b))) / hi : 0.0;
  float up = uDark * smoothstep(0.35, 0.8, sat) * smoothstep(0.86, 0.55, hi) * smoothstep(0.0, 0.25, c.b - c.r);
  c = mix(c, c * 1.32 + vec3(0.09, 0.13, 0.10), up);
  float l = dot(c, vec3(0.3, 0.6, 0.1));
  c = mix(c, pow(clamp(l + (c - l) * 1.12, 0.0, 1.0), vec3(1.35)) * 0.96, uDark);
  // a lamp sits under every piece of plastic: it comes up under your pointer and flares when you press. Metal and white parts stay as they are.
  float gel = smoothstep(0.22, 0.6, sat), lum = dot(c, vec3(0.3, 0.6, 0.1));
  c = mix(c, c * mix(1.0, 0.86, uDark), gel);
  c += gel * uLit * (c * mix(0.10, 0.55, uDark) + c * c * mix(0.08, 0.5, uDark) + lum * mix(0.0, 0.06, uDark));
  return c;
}`
);
const PAPER = "(vec3(250.0, 249.0, 251.0) / 255.0)";
export const SHADOW_FS = (
  /* glsl */
  `#version 300 es
precision highp float;
in vec2 vP;
uniform sampler2D uShadow, uMask;
uniform vec4 uCell;      // cell rect in photo px
uniform vec4 uCast;      // offset.xy, scale, strength
uniform float uCastTurn;
uniform vec2 uCastStretch;
uniform vec4 uLive;      // tint.rgb, strength
uniform vec2 uLiveSpin;  // rotation, scale of the silhouette
uniform vec4 uPose;
uniform vec4 uMap;       // photo px -> shadow picture: scale.xy, offset.xy
out vec4 o;
${DARK}
const vec2 S = ${PHOTO};
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main() {
  vec2 q0 = (vP - uPose.xy - uCast.xy) / uCast.z;
  float ct = cos(uCastTurn), st = sin(uCastTurn);
  vec2 p = vec2(ct * q0.x + st * q0.y, ct * q0.y - st * q0.x) / uCastStretch + uPose.xy;
  vec4 f = smoothstep(0.0, 54.0, vec4(p - uCell.xy, uCell.zw - p));
  vec2 at = p * uMap.xy + uMap.zw;
  float w = f.x * f.y * f.z * f.w * uCast.w;
  vec2 bend = normalize(vec2(16.0, 20.0)) * uMap.xy * (3.2 + 3.0 * uLit);
  vec3 r = pow(vec3(texture(uShadow, at + bend).r, texture(uShadow, at).g, texture(uShadow, at - bend).b) * 1.06, vec3(w));
  // in the dark, only the light the plastic lets through is left: a coloured glow
  // (pictures that share a sheet: stay clear of the neighbours when reading the blurred copy)
  vec2 pn = uCell.x < -1.0 ? clamp(p, uCell.xy + 56.0, uCell.zw - 56.0) : p;
  vec3 n = pow(textureLod(uShadow, pn * uMap.xy + uMap.zw, 4.0).rgb * 1.06, vec3(w));
  if (uLive.a > 0.001) {
    vec2 d = vP - uPose.xy - vec2(16.0, 20.0);
    float c = cos(-uLiveSpin.x), s = sin(-uLiveSpin.x);
    d = vec2(c * d.x - s * d.y, s * d.x + c * d.y) / uLiveSpin.y;
    float a = 0.0;
    for (int i = 0; i < 24; i++) {
      float k = (float(i) + 0.5) / 24.0, t = float(i) * 2.39996;
      vec2 q = d + uPose.xy + vec2(cos(t), sin(t)) * sqrt(k) * 34.0;
      vec2 b = step(uCell.xy, q) * step(q, uCell.zw);
      a += textureLod(uMask, q / S, 4.0).r * b.x * b.y;
    }
    r *= mix(vec3(1.0), uLive.rgb, a / 24.0 * uLive.a);
  }
  float m = min(1.0, min(r.r, min(r.g, r.b)));
  float a = clamp(1.0 - m + (hash(gl_FragCoord.xy + 7.0) - 0.5) / 255.0, 0.0, 1.0);
  o = vec4(clamp(${PAPER} * (r - m), 0.0, a), a);
  if (uDark > 0.0) {
    r = min(r, vec3(1.0)); n = min(n, vec3(1.0));
    vec3 g = ((r - m) * 1.15 + (n - min(n.r, min(n.g, n.b))) * 0.95) * (0.62 + 1.05 * uLit);
    if (uLit > 0.01) { vec3 far = pow(textureLod(uShadow, pn * uMap.xy + uMap.zw, 5.0).rgb * 1.04, vec3(w)); far = min(far, vec3(1.0)); g += (far - min(far.r, min(far.g, far.b))) * 0.7 * uLit; }
    float b = clamp(max(g.r, max(g.g, g.b)) + (hash(gl_FragCoord.xy + 3.0) - 0.5) / 255.0, 0.0, 1.0);
    o = mix(o, vec4(min(g, vec3(b)), b), uDark);
  }
}`
);
export const SPRITE_FS = (
  /* glsl */
  `#version 300 es
precision highp float;
in vec2 vP;
uniform sampler2D uTex, uMask;
uniform mat3 uInv, uInvB;  // destination -> source
uniform vec2 uBlend;       // y range over which uInv becomes uInvB
uniform float uMix;        // > 0: cross-fade to a second copy placed by uInvB
uniform vec4 uChannel;
uniform vec4 uSrc, uClip;
uniform float uAlpha;
uniform vec4 uSoft;        // soft shadow: rgb, strength (0 = draw the part itself)
uniform vec4 uSheen;       // position, strength, centre.xy
uniform vec4 uMap;         // photo px -> sheet: scale.xy, offset.xy
out vec4 o;
${DARK}
vec2 at(vec2 p) { return p * uMap.xy + uMap.zw; }
float inside(vec2 p, vec4 r) {
  vec2 e = min(p - r.xy, r.zw - p);
  return clamp(min(e.x, e.y) * 2.0 + 0.5, 0.0, 1.0);
}
void main() {
  vec2 p = (uInv * vec3(vP, 1.0)).xy;
  if (uBlend.y > uBlend.x)
    p = mix(p, (uInvB * vec3(vP, 1.0)).xy, smoothstep(uBlend.x, uBlend.y, vP.y));
  vec2 uv = at(p);
  if (uSoft.a > 0.0) {
    float a = 0.0;
    for (int i = 0; i < 12; i++) {
      float k = (float(i) + 0.5) / 12.0, t = float(i) * 2.39996;
      vec2 q = p + vec2(cos(t), sin(t)) * sqrt(k) * 7.0;
      a += dot(textureLod(uMask, at(q), 2.0), uChannel) * inside(q, uSrc);
    }
    a *= uSoft.a * uAlpha / 12.0;
    o = vec4(uSoft.rgb * a, a);
    return;
  }
  vec3 c = texture(uTex, uv).rgb;
  float a = dot(texture(uMask, uv), uChannel) * inside(p, uSrc) * inside(vP, uClip) * uAlpha;
  if (uMix > 0.0) {
    // one shape, two lightings: mixing (not stacking) leaves no edge behind
    vec2 q = (uInvB * vec3(vP, 1.0)).xy;
    float b = dot(texture(uMask, at(q)), uChannel) * inside(q, uSrc) * uAlpha;
    float m = mix(a, b, uMix);
    c = mix(c * a, texture(uTex, at(q)).rgb * b, uMix) / max(m, 1e-4);
    a = m;
  }
  if (uSheen.y > 0.0) {
    float d = dot(vP - uSheen.zw, vec2(0.86, 0.5)) - uSheen.x;
    float l = dot(c, vec3(0.3, 0.6, 0.1));
    vec3 e = vec3(d + 5.0, d, d - 5.0);
    c += exp(-e * e / 1400.0) * uSheen.y * (0.10 + 0.35 * l * l);
  }
  c = min(night(c), 1.0);
  o = vec4(c * a, a);
}`
);
export const SAND_FS = (
  /* glsl */
  `#version 300 es
precision highp float;
in vec2 vP;
uniform sampler2D uGlass, uBody;
uniform vec2 uGravity;     // unit vector, glass space
uniform vec4 uHi, uLo;     // level, slope, rim height, half width
uniform vec2 uScroll;      // grain travel: funnel, avalanche
uniform vec3 uStream;      // from, to, time
uniform float uAlpha;
out vec4 o;
${DARK}
const vec2 S = ${PHOTO};
const vec2 C = vec2(1259.5, 743.0);

vec3 hash3(vec2 p) {
  uvec3 v = uvec3(uint(int(p.x)), uint(int(p.y)), 7u) * 1664525u + 1013904223u;
  v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  v ^= v >> 16u;
  v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  return vec3(v >> 8u) / 16777216.0;
}
// x: lit bead shading, y: per-grain brightness
vec2 grains(vec2 p) {
  p = mat2(0.819, 0.574, -0.574, 0.819) * p / 2.05;
  vec2 i = floor(p), f = p - i, best = vec2(0.0), at = vec2(9.0);
  float md = 9.0;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    vec2 g = vec2(x, y);
    vec3 h = hash3(i + g);
    vec2 r = g + h.xy - f;
    float d = dot(r, r);
    if (d < md) { md = d; at = r; best.y = h.z; }
  }
  at = mat2(0.819, -0.574, 0.574, 0.819) * at;
  best.x = clamp(1.0 - md * 1.7, 0.0, 1.0) * 0.8 + dot(at, vec2(0.34, 0.5));
  return best;
}
vec3 bead(vec3 base, vec2 g, float contrast) {
  // calm the grain down when it gets close to a screen pixel
  contrast *= clamp(1.2 - 0.45 * fwidth(vP.x), 0.35, 1.0);
  float k = (g.x - 0.50) * 0.50 + (g.y - 0.5) * 0.34;
  return base * (1.0 + k * contrast) + smoothstep(0.62, 1.05, g.x) * step(0.45, g.y) * 0.22 * contrast;
}
void main() {
  vec2 d = vP - C, t = vec2(uGravity.y, -uGravity.x);
  float x = dot(d, t), y = dot(d, uGravity);
  bool hi = vP.y < C.y;
  vec4 b = hi ? uHi : uLo;
  float pile = hi ? 0.0 : 1.0;
  float root = sqrt(max(0.0, 1.0 - (x * x) / (b.w * b.w)));
  float ragged = (hash3(floor(vec2(x, y) / 1.7)).x - 0.5) * 1.8;
  float h = y - b.y * (sqrt(x * x + 16.0) - 4.0) - b.x;
  float depth = h + b.z * root + ragged;
  float a = smoothstep(-0.4, 0.4, depth);

  vec2 q = vec2(x, y - (1.0 - pile) * uScroll.x);
  float skin = pile * (1.0 - step(5.0, depth));
  q -= skin * sign(x) * vec2(1.0, b.y) * uScroll.y;
  vec2 g = grains(q + (hi ? 0.0 : 400.0));

  float side = clamp(x / 90.0, -1.0, 1.0);
  vec3 funnel = mix(vec3(0.485, 0.42, 0.38), vec3(0.66, 0.575, 0.525), smoothstep(-0.25, -0.75, side) + 0.6 * smoothstep(0.35, 0.8, side));
  float rim = 1.0 - smoothstep(-1.0, 2.5, h - b.z * root + ragged);
  vec3 cone = mix(vec3(0.90, 0.865, 0.835), vec3(0.765, 0.70, 0.66), smoothstep(6.0, 66.0, y - b.x));
  cone *= 1.0 - 0.10 * side;
  vec3 col = mix(bead(funnel, g, 1.25), bead(vec3(0.89, 0.845, 0.82), g, 0.35), rim);
  col = mix(col, bead(cone, g, 0.85), pile);

  // falling stream
  float s = y - 2.0;
  if (s > uStream.x && s < uStream.y) {
    const float G = 520.0, V0 = 42.0, RATE = 300.0;
    float tau = (sqrt(V0 * V0 + 2.0 * G * max(s, 0.0)) - V0) / G;
    float row = floor((tau - uStream.z) * RATE);
    for (float k = -7.0; k <= 7.0; k++) {
      float id = row + k, tt = (id + 0.5) / RATE + uStream.z;
      if (tt < 0.0) continue;
      vec3 r = hash3(vec2(mod(id, 4096.0), 17.0));
      float gy = V0 * tt + 0.5 * G * tt * tt;
      vec2 e = vec2(x + 0.8 - (r.x - 0.5) * (8.6 - 1.6 * smoothstep(6.0, 40.0, gy) + gy * 0.02), s - gy);
      float rr = 1.2 + r.y * 0.6, m = smoothstep(rr + 0.25, rr - 0.25, length(e));
      vec3 c = vec3(0.90, 0.855, 0.82) * (0.74 + 0.4 * r.z) * mix(0.62, 1.0, smoothstep(6.0, 30.0, gy)) + dot(e, vec2(-0.09, -0.12));
      col = mix(col, c, m * (1.0 - a) + 0.0);
      a = max(a, m);
    }
  }
  float glass = texture(uGlass, vP / S).g;
  vec3 plate = texture(uBody, vP / S).rgb;
  // reflections live on the glass, in front of the sand
  float glint = smoothstep(0.90, 0.99, plate.g);
  col = mix(col, vec3(1.0), glint * 0.35);
  float collar = smoothstep(725.0, 727.0, vP.y) * (1.0 - smoothstep(741.0, 743.0, vP.y));
  a *= glass * uAlpha * mix(1.0, 0.42, collar);
  o = vec4(night(clamp(col, 0.0, 1.0)) * a, a);
}`
);
