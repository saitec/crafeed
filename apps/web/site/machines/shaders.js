// From saitec/merins-corner, written there in TypeScript. Crafeed adds the lamp (uLit) and light that splits a little (bend).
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
uniform float uDark, uLit;
vec3 night(vec3 c) {
  // deep colours (a navy, a dark green) are lifted so they still read on a dark page; greys stay
  float hi = max(c.r, max(c.g, c.b)), sat = hi > 0.02 ? (hi - min(c.r, min(c.g, c.b))) / hi : 0.0;
  float up = uDark * smoothstep(0.35, 0.8, sat) * smoothstep(0.86, 0.55, hi) * smoothstep(0.0, 0.25, c.b - c.r);
  c = mix(c, c * 1.32 + vec3(0.09, 0.13, 0.10), up);
  float l = dot(c, vec3(0.3, 0.6, 0.1));
  c = mix(c, pow(clamp(l + (c - l) * 1.12, 0.0, 1.0), vec3(1.35)) * 0.96, uDark);
  // a lamp sits under every piece of plastic: it comes up under your pointer and flares when you press. Metal and white parts stay as they are.
  float gel = smoothstep(0.22, 0.6, sat), lum = dot(c, vec3(0.3, 0.6, 0.1));
  c = mix(c, c * mix(1.0, 0.86 + 0.34 * smoothstep(0.08, 0.35, c.g - c.b) * smoothstep(0.0, 0.2, c.r - c.g), uDark), gel);   // gold and orange would go brown, so they keep their light
  c = mix(c, c * 1.28 + 0.02 * smoothstep(0.1, 0.5, c), uDark * gel * smoothstep(0.12, 0.4, max(c.r - max(c.g, c.b) * 2.0, c.b - max(c.r * 1.5, c.g * 1.2))));   // red and blue sink on a dark page, so they get a little more
  c += uDark * (1.0 - gel) * 0.075 * smoothstep(0.3, 0.04, max(c.r, max(c.g, c.b)));   // black rubber would vanish into the night
  c += gel * uLit * (c * mix(0.10, 0.24, uDark) + c * c * mix(0.08, 0.18, uDark) + lum * mix(0.0, 0.05, uDark)) * (1.0 - 0.45 * uDark * smoothstep(0.45, 0.95, max(c.r, max(c.g, c.b))));
  return c;
}`
);
const PAPER = "(vec3(250.0, 249.0, 251.0) / 255.0)";
export const SHADOW_FS = (
  /* glsl */
  `#version 300 es
precision highp float;
in vec2 vP;
uniform sampler2D uShadow;
uniform vec4 uCell;      // cell rect in photo px
uniform vec4 uCast;      // offset.xy, scale, strength
uniform float uCastTurn;
uniform vec2 uCastStretch;
uniform vec4 uPose;
uniform vec4 uMap;       // photo px -> shadow picture: scale.xy, offset.xy
out vec4 o;
${DARK}
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main() {
  vec2 q0 = (vP - uPose.xy - uCast.xy) / uCast.z;
  float ct = cos(uCastTurn), st = sin(uCastTurn);
  vec2 p = vec2(ct * q0.x + st * q0.y, ct * q0.y - st * q0.x) / uCastStretch + uPose.xy;
  vec4 f = smoothstep(0.0, 54.0, vec4(p - uCell.xy, uCell.zw - p));
  vec2 at = p * uMap.xy + uMap.zw;
  float w = f.x * f.y * f.z * f.w * uCast.w;
  vec2 bend = normalize(vec2(16.0, 20.0)) * uMap.xy * (3.2 + 3.0 * uLit) * (1.0 - uDark);   // by night there is no grey shadow to split
  vec3 r = pow(vec3(texture(uShadow, at + bend).r, texture(uShadow, at).g, texture(uShadow, at - bend).b) * 1.06, vec3(w));
  vec3 mid = pow(texture(uShadow, at).rgb * 1.06, vec3(w)); r = clamp(r, mid - 0.09, mid + 0.09);   // beside something very dark the split would leave a neon edge
  // in the dark, only the light the plastic lets through is left: a coloured glow
  // (pictures share a sheet, and the blurred copies mix neighbours: the light fades out before it gets near one)
  vec4 e = vec4(p - uCell.xy, uCell.zw - p), e4 = smoothstep(34.0, 92.0, e), e5 = smoothstep(58.0, 150.0, e);
  vec3 n = pow(textureLod(uShadow, at, 4.0).rgb * 1.06, vec3(w * e4.x * e4.y * e4.z * e4.w));
  float m = min(1.0, min(r.r, min(r.g, r.b)));
  float a = clamp(1.0 - m + (hash(gl_FragCoord.xy + 7.0) - 0.5) / 255.0, 0.0, 1.0);
  o = vec4(clamp(${PAPER} * (r - m), 0.0, a), a);
  if (uDark > 0.0) {
    r = min(r, vec3(1.0)); n = min(n, vec3(1.0));
    vec3 g = ((r - m) * 1.15 + (n - min(n.r, min(n.g, n.b))) * 0.95) * (0.62 + 0.36 * uLit);
    g *= 1.0 + 0.7 * smoothstep(0.02, 0.2, max(g.r - max(g.g, g.b) * 2.0, g.b - max(g.r * 1.5, g.g * 1.2)));   // so does the light they throw
    if (uLit > 0.01) { vec3 far = min(pow(textureLod(uShadow, at, 5.0).rgb * 1.04, vec3(w * e5.x * e5.y * e5.z * e5.w)), vec3(1.0)); g += (far - min(far.r, min(far.g, far.b))) * 0.26 * uLit; }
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
uniform float uInk;        // black print turns pale in the dark: 1 all of it, .8 a customer's logo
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
    a *= uSoft.a * uAlpha * inside(vP, uClip) / 12.0;
    o = vec4(uSoft.rgb * a, a);
    return;
  }
  vec3 c = texture(uTex, uv).rgb;
  float a = dot(texture(uMask, uv), uChannel) * inside(p, uSrc) * inside(vP, uClip) * uAlpha;
  if (uMix > 0.0) {
    // one shape, two lightings: mixing (not stacking) leaves no edge behind
    vec2 q = (uInvB * vec3(vP, 1.0)).xy;
    float b = dot(texture(uMask, at(q)), uChannel) * inside(q, uSrc) * inside(vP, uClip) * uAlpha;
    float m = mix(a, b, uMix);
    c = mix(c * a, texture(uTex, at(q)).rgb * b, uMix) / max(m, 1e-4);
    a = m;
  }
  { float hi = max(c.r, max(c.g, c.b)), lo = min(c.r, min(c.g, c.b)), grey = 1.0 - smoothstep(0.14, 0.34, hi - lo); c = mix(c, vec3(0.93, 0.93, 0.96) - 0.62 * vec3(hi) * vec3(1.0), uDark * uInk * grey * smoothstep(0.75, 0.30, hi)); }
  c = min(night(c), 1.0);
  { float hi = max(c.r, max(c.g, c.b)); c = min(c * (1.0 + 1.25 * (1.0 - hi) * uDark * step(0.6, uInk) * step(uInk, 0.95)), 1.0); }   // a customer's name has to read at night, so its deep colours get more light
  o = vec4(c * a, a);
}`
);
