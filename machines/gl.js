// From saitec/merins-corner, written there in TypeScript. 
export class Program {
  constructor(gl, vs, fs, units) {
    this.gl = gl;
    const p = this.prog = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost())
        throw new Error(gl.getShaderInfoLog(s) ?? "shader");
      gl.attachShader(p, s);
    }
    gl.bindAttribLocation(p, 0, "aPos");
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost())
      throw new Error(gl.getProgramInfoLog(p) ?? "link");
    const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) {
      const u = gl.getActiveUniform(p, i);
      this.info.set(u.name, { loc: gl.getUniformLocation(p, u.name), type: u.type });
    }
    gl.useProgram(p);
    for (const k in units) this.set({ [k]: units[k] });
  }
  gl;
  prog;
  info = /* @__PURE__ */ new Map();
  set(u) {
    const { gl } = this;
    for (const k in u) {
      const e = this.info.get(k);
      if (!e) continue;
      const v = u[k];
      if (e.type === gl.FLOAT) gl.uniform1f(e.loc, v);
      else if (e.type === gl.SAMPLER_2D) gl.uniform1i(e.loc, v);
      else if (e.type === gl.FLOAT_VEC2) gl.uniform2fv(e.loc, v);
      else if (e.type === gl.FLOAT_VEC3) gl.uniform3fv(e.loc, v);
      else if (e.type === gl.FLOAT_VEC4) gl.uniform4fv(e.loc, v);
      else if (e.type === gl.FLOAT_MAT3) gl.uniformMatrix3fv(e.loc, false, v);
    }
  }
  draw(u) {
    this.gl.useProgram(this.prog);
    this.set(u);
    this.gl.drawArrays(this.gl.TRIANGLE_STRIP, 0, 4);
  }
}
export const loadTexture = async (gl, url) => {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url}: ${res.status}`);
  const bmp = await createImageBitmap(await res.blob(), {
    premultiplyAlpha: "none",
    colorSpaceConversion: "none"
  });
  return () => {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texStorage2D(gl.TEXTURE_2D, Math.floor(Math.log2(Math.max(bmp.width, bmp.height))) + 1, gl.RGBA8, bmp.width, bmp.height);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, bmp);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    bmp.close();
    return t;
  };
};
