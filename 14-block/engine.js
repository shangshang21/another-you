// 渲染：一帧画很多遍，每一遍把太阳、天光、镜头、时间各挪一点点，再平均起来。
// 软影子、角落里的暗、景深、运动模糊、抗锯齿，全是这么平均出来的，没有一样是后贴的。
import * as T from '../lib/three.module.min.js';
export { T };

const ROUND = roundedCube(0.04);
export function roundedCube(b) {
  // 单位方块，十二条棱各切一刀：每条棱都会亮一道，这是“摸得着”的来源
  const h = 0.5, i = h - b, P = [], N = [];
  const quad = (a, b2, c, d, n) => { for (const v of [a, b2, c, a, c, d]) { P.push(...v); N.push(...n); } };
  const ax = [[0, 1, 2], [1, 2, 0], [2, 0, 1]];
  for (const [u, v, w] of ax) for (const s of [1, -1]) {
    const p = (a, c) => { const q = [0, 0, 0]; q[u] = a; q[v] = c; q[w] = s * h; return q; }, n = [0, 0, 0]; n[w] = s;
    const q = [p(-i, -i), p(i, -i), p(i, i), p(-i, i)]; s > 0 ? quad(...q, n) : quad(...q.reverse(), n);
  }
  for (const [u, v, w] of ax) for (const s of [1, -1]) for (const r of [1, -1]) {
    const p = (a, on) => { const q = [0, 0, 0]; q[u] = a; q[v] = s * (on ? h : i); q[w] = r * (on ? i : h); return q; }, k = Math.SQRT1_2, n = [0, 0, 0]; n[v] = s * k * 0.5; n[w] = r * k * 0.5;
    const q = [p(-i, true), p(i, true), p(i, false), p(-i, false)]; (s * r > 0) ? quad(...q, n) : quad(...q.reverse(), n);
  }
  for (const s of [1, -1]) for (const r of [1, -1]) for (const t of [1, -1]) {
    const a = [s * h, r * i, t * i], c = [s * i, r * h, t * i], d = [s * i, r * i, t * h], k = 0.5 / Math.sqrt(3), n = [s * k, r * k, t * k];
    for (const v of (s * r * t > 0 ? [a, c, d] : [a, d, c])) { P.push(...v); N.push(...n); }
  }
  // 朝向统一检查一遍：绕反了的三角形翻过来，不然看到的是背面那条棱，墙上会漏出一格一格的光
  for (let t = 0; t < P.length; t += 9) { const [a, b, c, d, f, g2, j, k, l] = P.slice(t, t + 9), u = [d - a, f - b, g2 - c], v = [j - a, k - b, l - c], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; if (n[0] * N[t] + n[1] * N[t + 1] + n[2] * N[t + 2] < 0) { const s = P.slice(t + 3, t + 6); for (let q = 0; q < 3; q++) { P[t + 3 + q] = P[t + 6 + q]; P[t + 6 + q] = s[q]; } } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); return g;
}

const COMMON = /* glsl */`
precision highp float; precision highp int;
uniform mat4 mSun, mSky, mLamp; uniform highp sampler2D tSun, tSky, tLamp;
uniform vec3 sunDir, sunCol, skyDir, skyCol, bounce, lampPos, lampDir, lampCol, eye, fogCol; uniform float fogNear, fogFar, lampCos, lampFall;
float edge = 0.0; uniform vec4 glowP[10]; uniform vec3 glowC[10];
float lit(sampler2D m, mat4 M, vec3 p, vec3 n, float bias) {
  vec4 q = M * vec4(p + n * bias, 1.0); vec3 c = q.xyz / q.w * 0.5 + 0.5;
  if (q.w <= 0.0 || c.x < 0.0 || c.y < 0.0 || c.x > 1.0 || c.y > 1.0 || c.z > 1.0) return 1.0;
  return step(c.z - 0.0006, texture2D(m, c.xy).r);
}
vec3 shade(vec3 alb, vec3 emi, vec3 p, vec3 n, float gloss) {
  vec3 v = normalize(eye - p), o = vec3(0.0);
  float s = max(dot(n, sunDir), 0.0); if (s > 0.0) s *= lit(tSun, mSun, p, n, 0.05);
  float k = max(dot(n, skyDir), 0.0); if (k > 0.0) k *= lit(tSky, mSky, p, n, 0.05);
  vec3 dl = lampPos - p; float d2 = dot(dl, dl); dl /= sqrt(d2); float l = max(dot(n, dl), 0.0) * smoothstep(lampCos, lampCos + (lampFall > 0.0 ? 0.25 : (1.0 - lampCos) * 0.5), dot(-dl, lampDir)) / (1.0 + d2 * lampFall); if (l > 0.0) l *= lit(tLamp, mLamp, p, n, 0.05) * (1.0 - 0.85 * edge);
  o += alb * (sunCol * s + skyCol * k * 2.0 + lampCol * l + bounce * (0.55 - 0.45 * n.y));
  for (int i = 0; i < 10; i++) { vec3 g = glowP[i].xyz - p; float r = dot(g, g); o += alb * glowC[i] * max(dot(n, g / sqrt(r + 1e-4)) * 0.75 + 0.25, 0.0) * glowP[i].w / (1.0 + r * 0.35); }
  vec3 h = normalize(sunDir + v); o += sunCol * s * pow(max(dot(n, h), 0.0), 60.0) * gloss * 1.6;
  float f = pow(1.0 - max(dot(n, v), 0.0), 5.0); o += skyCol * k * f * gloss * 2.0;
  o += emi;
  return mix(o, fogCol, smoothstep(fogNear, fogFar, length(eye - p)));
}`;

const INST_V = /* glsl */`
precision highp float; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; attribute vec3 position, normal; attribute mat4 instanceMatrix; attribute vec4 aCol; attribute float aGlow;
varying vec3 vP, vN; varying vec4 vC; varying float vG, vE;
void main() { vE = length(normal) < 0.8 ? 1.0 : 0.0; mat4 M = modelMatrix * instanceMatrix; vec4 w = M * vec4(position, 1.0); vP = w.xyz; vN = normalize(mat3(M) * normal); vC = aCol; vG = aGlow; gl_Position = projectionMatrix * viewMatrix * w; }`;

export class Blocks {
  constructor(R, n) {
    this.n = n; const g = ROUND.clone(); this.col = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.glow = new T.InstancedBufferAttribute(new Float32Array(n), 1);
    g.setAttribute('aCol', this.col); g.setAttribute('aGlow', this.glow); this.mesh = new T.InstancedMesh(g, R.mat, n); this.mesh.frustumCulled = false; this.mesh.customDepthMaterial = null; this.m = this.mesh.instanceMatrix.array;
    this.mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
  }
  // 位置、大小、四元数
  set(i, x, y, z, s, q, sy = s, sz = s) {
    const m = this.m, o = i * 16;
    if (!q) { m[o] = s; m[o + 5] = sy; m[o + 10] = sz; m[o + 1] = m[o + 2] = m[o + 4] = m[o + 6] = m[o + 8] = m[o + 9] = 0; }
    else {
      const [a, b, c, w] = q, xx = a * a, yy = b * b, zz = c * c, xy = a * b, xz = a * c, yz = b * c, wx = w * a, wy = w * b, wz = w * c;
      m[o] = (1 - 2 * (yy + zz)) * s; m[o + 1] = 2 * (xy + wz) * s; m[o + 2] = 2 * (xz - wy) * s; m[o + 4] = 2 * (xy - wz) * sy; m[o + 5] = (1 - 2 * (xx + zz)) * sy; m[o + 6] = 2 * (yz + wx) * sy; m[o + 8] = 2 * (xz + wy) * sz; m[o + 9] = 2 * (yz - wx) * sz; m[o + 10] = (1 - 2 * (xx + yy)) * sz;
    }
    m[o + 3] = m[o + 7] = m[o + 11] = 0; m[o + 12] = x; m[o + 13] = y; m[o + 14] = z; m[o + 15] = 1;
  }
  color(i, r, g, b, gl = 0, gloss = 0.25) { const c = this.col.array, o = i * 4; c[o] = r; c[o + 1] = g; c[o + 2] = b; c[o + 3] = gloss; this.glow.array[i] = gl; }
  push() { this.mesh.instanceMatrix.needsUpdate = true; this.col.needsUpdate = true; this.glow.needsUpdate = true; }
}

const lin = (c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
const memo = new Map();
export const hex = (h) => { let v = memo.get(h); if (!v) { const n = parseInt(h.slice(1), 16); v = [lin(n >> 16), lin((n >> 8) & 255), lin(n & 255)]; memo.set(h, v); } return v; };

// 低差异序列：同样的遍数，比随机数匀得多
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };

export class Renderer {
  constructor(canvas, w, h, sm = 2048) {
    this.w = w; this.h = h;
    const r = this.r = new T.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true }); r.setPixelRatio(1); r.setSize(w, h, false); r.autoClear = false; r.outputColorSpace = T.LinearSRGBColorSpace;
    this.scene = new T.Scene(); this.extra = new T.Scene(); this.cam = new T.PerspectiveCamera(30, w / h, 1, 400);
    const u = this.u = { mSun: { value: new T.Matrix4() }, mSky: { value: new T.Matrix4() }, mLamp: { value: new T.Matrix4() }, tSun: { value: null }, tSky: { value: null }, tLamp: { value: null } };
    for (const k of ['sunDir', 'sunCol', 'skyDir', 'skyCol', 'bounce', 'lampPos', 'lampDir', 'lampCol', 'eye', 'fogCol']) u[k] = { value: new T.Vector3() };
    u.fogNear = { value: 60 }; u.fogFar = { value: 160 }; u.lampCos = { value: 0.2 }; u.lampFall = { value: 0.05 }; u.glowP = { value: [...Array(10)].map(() => new T.Vector4()) }; u.glowC = { value: [...Array(10)].map(() => new T.Vector3()) };
    u.time = { value: 0 }; u.res = { value: new T.Vector2(w, h) }; u.tMirror = { value: null }; u.jit = { value: new T.Vector2() }; u.sea = { value: 0 }; u.skyTop = { value: new T.Vector3() }; u.skyLow = { value: new T.Vector3() }; u.stars = { value: 0 }; u.wet = { value: 0 }; u.gcol = { value: new T.Vector3() }; u.flip = { value: 0 };
    this.mat = new T.RawShaderMaterial({ uniforms: u, vertexShader: INST_V, fragmentShader: COMMON + `
      varying vec3 vP, vN; varying vec4 vC; varying float vG, vE; uniform float flip;
      void main() { if (flip > 0.5 && vP.y < 0.0) discard; vec3 n = normalize(vN); edge = vE; gl_FragColor = vec4(shade(vC.rgb, vC.rgb * vG, vP, n, vC.a), 1.0); }` });
    this.depth = new T.RawShaderMaterial({ vertexShader: INST_V.replace('vec4(position, 1.0)', 'vec4(position * 1.07, 1.0)'), fragmentShader: 'precision mediump float; varying vec3 vP, vN; varying vec4 vC; varying float vG; void main() { gl_FragColor = vec4(1.0); }', side: T.DoubleSide });
    // 地台：一整块平面，能是桌面、海、雪地
    this.floorMat = new T.RawShaderMaterial({ uniforms: u, vertexShader: `precision highp float; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; attribute vec3 position; varying vec3 vP; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: COMMON + `
      varying vec3 vP; uniform sampler2D tMirror; uniform vec2 res, jit; uniform float time, sea, wet; uniform vec3 gcol;
      float hs(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      float ns(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hs(i), hs(i + vec2(1, 0)), f.x), mix(hs(i + vec2(0, 1)), hs(i + vec2(1, 1)), f.x), f.y); }
      float wave(vec2 p) { return ns(p * 0.35 + vec2(time * 0.35, time * 0.12)) * 1.4 + ns(p * 0.9 - vec2(time * 0.5, -time * 0.2)) * 0.6 + ns(p * 2.3 + vec2(-time * 0.7, time * 0.6)) * 0.25; }
      void main() {
        vec3 n = vec3(0.0, 1.0, 0.0); vec2 e = vec2(0.12, 0.0);
        vec3 w = normalize(vec3(wave(vP.xz - e) - wave(vP.xz + e), 2.2, wave(vP.xz - e.yx) - wave(vP.xz + e.yx)));
        vec3 nn = normalize(mix(n, w, sea));
        vec3 v = normalize(eye - vP); float f = 0.03 + 0.97 * pow(1.0 - max(dot(nn, v), 0.0), 5.0);
        vec2 uv = gl_FragCoord.xy / res; uv += nn.xz * vec2(0.22, 0.5) * sea + jit * (0.004 + 0.022 * (1.0 - sea));
        vec3 m = texture2D(tMirror, clamp(uv, 0.001, 0.999)).rgb;
        vec3 base = shade(gcol, vec3(0.0), vP, nn, 0.1 + sea);
        float refl = mix(wet * (0.10 + f * 0.9), clamp(f * 1.15 + 0.10, 0.0, 1.0), sea);
        vec3 o = mix(base, m, refl);
        gl_FragColor = vec4(mix(o, fogCol, smoothstep(fogNear, fogFar, length(eye - vP))), 1.0);
      }` });
    const fg = new T.PlaneGeometry(900, 900); fg.rotateX(-Math.PI / 2); this.floor = new T.Mesh(fg, this.floorMat); this.floor.frustumCulled = false; this.scene.add(this.floor);
    this.skyMat = new T.RawShaderMaterial({ uniforms: u, depthWrite: false, depthTest: false, vertexShader: 'attribute vec3 position; varying vec2 v; void main() { v = position.xy; gl_Position = vec4(position.xy, 1.0, 1.0); }',
      fragmentShader: `precision highp float; varying vec2 v; uniform vec3 skyTop, skyLow, eye; uniform float stars, time; uniform mat4 inv;
      float hs(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      void main() { vec4 q = inv * vec4(v, 1.0, 1.0); vec3 d = normalize(q.xyz / q.w - eye); float h = clamp(abs(d.y) * 1.25 + 0.02, 0.0, 1.0); vec3 c = mix(skyLow, skyTop, pow(h, 0.62));
        if (stars > 0.0) { vec2 g = vec2(atan(d.x, d.z) * 60.0, abs(d.y) * 70.0), i = floor(g), f = fract(g) - 0.5; float r = hs(i); if (r > 0.955 && max(abs(f.x), abs(f.y)) < 0.10 + 0.10 * hs(i + 7.0)) c += stars * vec3(1.0, 0.93, 0.8) * (0.5 + 0.9 * hs(i + 3.0)) * (0.7 + 0.3 * sin(time * 2.0 + r * 900.0)) * smoothstep(0.03, 0.2, abs(d.y)); }
        gl_FragColor = vec4(c, 1.0); }` });
    u.inv = { value: new T.Matrix4() };
    this.sky = new T.Mesh(new T.PlaneGeometry(2, 2), this.skyMat); this.sky.frustumCulled = false; this.skyScene = new T.Scene(); this.skyScene.add(this.sky);
    const sh = (n) => { const t = new T.WebGLRenderTarget(n, n, { minFilter: T.NearestFilter, magFilter: T.NearestFilter }); t.depthTexture = new T.DepthTexture(n, n, T.UnsignedIntType); return t; };
    this.sSun = sh(sm); this.sSky = sh(1536); this.sLamp = sh(1024); u.tSun.value = this.sSun.depthTexture; u.tSky.value = this.sSky.depthTexture; u.tLamp.value = this.sLamp.depthTexture;
    this.oc = new T.OrthographicCamera(-1, 1, 1, -1, 1, 300); this.pc = new T.PerspectiveCamera(130, 1, 0.4, 60);
    const F = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter };
    this.one = new T.WebGLRenderTarget(w, h, F); this.mir = new T.WebGLRenderTarget(w >> 1, h >> 1, F); u.tMirror.value = this.mir.texture;
    this.acc = new T.WebGLRenderTarget(w, h, { ...F, type: T.FloatType, depthBuffer: false });
    this.quad = new T.Mesh(new T.PlaneGeometry(2, 2), null); this.quad.frustumCulled = false; this.qs = new T.Scene(); this.qs.add(this.quad); this.qc = new T.Camera();
    const QV = 'attribute vec3 position; varying vec2 uv; void main() { uv = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }', raw = (fs, un, x = {}) => new T.RawShaderMaterial({ vertexShader: QV, fragmentShader: 'precision highp float; varying vec2 uv;' + fs, uniforms: un, depthTest: false, depthWrite: false, ...x });
    this.add = raw('uniform sampler2D t; uniform float k; void main() { gl_FragColor = vec4(min(texture2D(t, uv).rgb, vec3(24.0)) * k, 1.0); }', { t: { value: this.one.texture }, k: { value: 1 } }, { blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor });
    this.pyr = []; let pw = w >> 1, ph = h >> 1; for (let i = 0; i < 6; i++) { this.pyr.push([new T.WebGLRenderTarget(pw, ph, { ...F, depthBuffer: false }), new T.WebGLRenderTarget(pw, ph, { ...F, depthBuffer: false })]); pw >>= 1; ph >>= 1; }
    this.blur = raw('uniform sampler2D t; uniform vec2 d; uniform float cut; void main() { vec3 s = vec3(0.0); float w = 0.0; for (int i = -5; i <= 5; i++) { float k = exp(-float(i * i) / 9.0); vec3 c = texture2D(t, uv + d * float(i)).rgb; if (cut > 0.0) { float l = max(c.r, max(c.g, c.b)); c *= smoothstep(cut, cut * 2.2, l); } s += c * k; w += k; } gl_FragColor = vec4(s / w, 1.0); }', { t: { value: null }, d: { value: new T.Vector2() }, cut: { value: 0 } });
    const pu = this.pu = { t: { value: this.acc.texture }, ex: { value: 1 }, bl: { value: 0.5 }, sd: { value: 0 }, fade: { value: 0 }, tintA: { value: new T.Vector3(1, 1, 1) } }; this.pyr.forEach((p, i) => { pu['b' + i] = { value: p[0].texture }; });
    this.post = raw(`uniform sampler2D t,b0,b1,b2,b3,b4,b5; uniform float ex, bl, sd, fade; uniform vec3 tintA;
      float hs(vec2 p) { p = fract(p * vec2(123.34, 456.21) + sd); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      vec3 aces(vec3 x) { mat3 a = mat3(0.59719, 0.076, 0.0284, 0.35458, 0.90834, 0.13383, 0.04823, 0.01566, 0.83777), b = mat3(1.60475, -0.10208, -0.00327, -0.53108, 1.10813, -0.07276, -0.07367, -0.00605, 1.07602); x = a * x; x = (x * (x + 0.0245786) - 0.000090537) / (x * (0.983729 * x + 0.4329510) + 0.238081); return clamp(b * x, 0.0, 1.0); }
      void main() { vec3 c = texture2D(t, uv).rgb; c += bl * (texture2D(b0, uv).rgb * 0.5 + texture2D(b1, uv).rgb * 0.45 + texture2D(b2, uv).rgb * 0.4 + texture2D(b3, uv).rgb * 0.35 + texture2D(b4, uv).rgb * 0.3 + texture2D(b5, uv).rgb * 0.3);
        vec2 q = uv - 0.5; c *= 1.0 - 0.42 * smoothstep(0.25, 0.85, length(q * vec2(0.9, 1.0))); c = aces(c * ex * tintA * 1.35);
        c = pow(c, vec3(1.0 / 2.2)); c = mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, 1.10); c += (hs(gl_FragCoord.xy) - 0.5) * 0.018; gl_FragColor = vec4(c * (1.0 - fade), 1.0); }`, pu);
  }
  pass(mat, target) { this.quad.material = mat; this.r.setRenderTarget(target); this.r.render(this.qs, this.qc); }
  ortho(dir, c, rad) { const o = this.oc; o.left = o.bottom = -rad; o.right = o.top = rad; o.near = 1; o.far = 240; o.position.copy(dir).multiplyScalar(110).add(c); o.up.set(0, 1, 0.001); o.lookAt(c); o.updateProjectionMatrix(); o.updateMatrixWorld(); return new T.Matrix4().multiplyMatrices(o.projectionMatrix, o.matrixWorldInverse); }
  shadow(t, cam) { const r = this.r; this.scene.overrideMaterial = this.depth; this.floor.visible = false; r.setRenderTarget(t); r.clear(); r.render(this.scene, cam); this.scene.overrideMaterial = null; this.floor.visible = true; }
  // pose(t) 把世界摆到 t 时刻，返回 look：{eye, at, fov, focus, lens, sun, sunCol, sunSize, sky, ...}
  frame(t, pose, n = 24, shutter = 0.5 / 30) {
    const r = this.r, u = this.u, w = this.w, h = this.h; r.setRenderTarget(this.acc); r.setClearColor(0, 1); r.clear(); const seed = Math.floor(t * 30) * 7 % 64; let L;
    for (let s = 0; s < n; s++) {
      const i = s + 1, a = halton(i, 2), b = halton(i, 3), c = halton(i, 5), d = halton(i, 7), e = halton(i, 11), g = halton(i, 13), k = halton(i, 17);
      L = pose(t + shutter * ((s + 0.5) / n - 0.5)); this.scene.updateMatrixWorld();
      const cen = new T.Vector3(...(L.center || [0, 6, 0])), rad = L.radius || 30;
      const sd = new T.Vector3(...L.sun).normalize(), t1 = new T.Vector3(0, 1, 0.01).cross(sd).normalize(), t2 = new T.Vector3().crossVectors(sd, t1), sr = Math.sqrt(a) * (L.sunSize ?? 0.06), sa = b * 6.2832; sd.addScaledVector(t1, Math.cos(sa) * sr).addScaledVector(t2, Math.sin(sa) * sr).normalize();
      const z = (s + 0.5) / n, ph = c * 6.2832 + d * 0.0, rr = Math.sqrt(1 - z * z * 0.96), sk = new T.Vector3(Math.cos(ph) * rr, 0.06 + z * 0.94, Math.sin(ph) * rr).normalize();
      u.mSun.value.copy(this.ortho(sd, cen, rad)); this.shadow(this.sSun, this.oc); u.mSky.value.copy(this.ortho(sk, cen, rad)); this.shadow(this.sSky, this.oc);
      u.sunDir.value.copy(sd); u.skyDir.value.copy(sk); u.sunCol.value.set(...L.sunCol); const up = Math.pow(sk.y, 0.6); u.skyCol.value.set(...L.low.map((q, j) => (q * (1 - up) + L.top[j] * up) * (L.fill ?? 1)));
      u.bounce.value.set(...L.bounce); u.fogCol.value.set(...L.low); u.fogNear.value = L.fog[0]; u.fogFar.value = L.fog[1]; u.skyTop.value.set(...L.top); u.skyLow.value.set(...L.low); u.stars.value = L.stars || 0; u.time.value = t; u.sea.value = L.sea || 0; u.wet.value = L.wet || 0; u.gcol.value.set(...L.ground);
      const lp = this.pc; lp.position.set(L.lamp[0] + (e - 0.5) * 0.5, L.lamp[1], L.lamp[2] + (g - 0.5) * 0.5); lp.up.set(0, 0, 1); if (L.lampAt) { lp.up.set(0, 1, 0); lp.lookAt(...L.lampAt); } else lp.lookAt(lp.position.x, lp.position.y - 1, lp.position.z); lp.fov = L.lampFov || 130; u.lampCos.value = L.lampFov ? Math.cos(L.lampFov / 2 * 0.0174533 * 0.8) : 0.2; u.lampFall.value = L.lampFov ? 0.0 : 0.05; lp.updateMatrixWorld(); lp.updateProjectionMatrix();
      if (L.lampCol[0] > 0.001) { u.mLamp.value.multiplyMatrices(lp.projectionMatrix, lp.matrixWorldInverse); this.shadow(this.sLamp, lp); } u.lampPos.value.copy(lp.position); lp.getWorldDirection(u.lampDir.value); u.lampCol.value.set(...L.lampCol);
      for (let j = 0; j < 10; j++) { const G = L.glows?.[j]; u.glowP.value[j].set(...(G ? [G[0], G[1], G[2], G[3]] : [0, -99, 0, 0])); u.glowC.value[j].set(...(G ? G[4] : [0, 0, 0])); }
      // 镜头：在光圈里挪一点，始终盯着对焦的地方；再挪不到一个像素，边缘就顺了
      const cam = this.cam, E = new T.Vector3(...L.eye), A = new T.Vector3(...L.at), fw = A.clone().sub(E).normalize(), rt = new T.Vector3().crossVectors(fw, new T.Vector3(0, 1, 0)).normalize(), uu = new T.Vector3().crossVectors(rt, fw), F = new T.Vector3(...(L.focus || L.at)), fd = F.clone().sub(E).dot(fw), lr = Math.sqrt((s + 0.5) / n) * (L.lens ?? 0.25), la = s * 2.39996;
      const ox = Math.cos(la) * lr, oy = Math.sin(la) * lr; cam.fov = L.fov; cam.aspect = w / h; cam.near = 1; cam.far = 500; cam.updateProjectionMatrix(); const P = cam.projectionMatrix.elements;
      P[8] += -ox / fd * P[0] + (e - 0.5) * 2 / w; P[9] += -oy / fd * P[5] + (g - 0.5) * 2 / h; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      cam.position.copy(E).addScaledVector(rt, ox).addScaledVector(uu, oy); cam.up.set(L.roll || 0, 1, 0); cam.lookAt(cam.position.clone().add(fw)); cam.updateMatrixWorld();
      u.eye.value.copy(cam.position); u.jit.value.set((k - 0.5) * 2, (c - 0.5) * 2);
      if (u.sea.value > 0 || u.wet.value > 0) this.mirror(cam);
      u.inv.value.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse); r.setRenderTarget(this.one); r.clear(); r.render(this.skyScene, this.qc); r.render(this.scene, cam); if (L.beam > 0) { this.extra.updateMatrixWorld(); r.render(this.extra, cam); }
      this.add.uniforms.k.value = 1 / n; this.pass(this.add, this.acc);
    }
    let src = this.acc.texture, cut = L.cut ?? 1.1; for (const [A, B] of this.pyr) { this.blur.uniforms.t.value = src; this.blur.uniforms.cut.value = cut; this.blur.uniforms.d.value.set(1 / A.width, 0); this.pass(this.blur, B); this.blur.uniforms.t.value = B.texture; this.blur.uniforms.cut.value = 0; this.blur.uniforms.d.value.set(0, 1 / A.height); this.pass(this.blur, A); src = A.texture; cut = 0; }
    this.pu.ex.value = L.exposure ?? 1; this.pu.bl.value = L.bloom ?? 0.5; this.pu.sd.value = (seed * 0.137) % 1; this.pu.fade.value = L.fade || 0; this.pu.tintA.value.set(...(L.tint || [1, 1, 1])); this.pass(this.post, null);
  }
  mirror(cam) { // 水面：把镜头翻到水下，再画一遍
    const r = this.r, u = this.u, S = new T.Matrix4().makeScale(1, -1, 1), v = cam.matrixWorldInverse.clone(), m = cam.matrixWorld.clone(), e = u.eye.value.clone();
    cam.matrixWorldInverse.multiply(S); cam.matrixWorld.copy(cam.matrixWorldInverse).invert(); const au = cam.matrixAutoUpdate, aw = cam.matrixWorldAutoUpdate; cam.matrixAutoUpdate = false; cam.matrixWorldAutoUpdate = false;
    u.eye.value.y *= -1; u.flip.value = 1; u.inv.value.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse); this.floor.visible = false; this.mat.side = T.DoubleSide; r.setRenderTarget(this.mir); r.clear(); r.render(this.skyScene, this.qc);
    const inv = cam.matrixWorldInverse.clone(); cam.matrixWorldInverse.copy(inv); r.render(this.scene, cam); this.floor.visible = true; u.flip.value = 0; this.mat.side = T.FrontSide;
    cam.matrixWorldInverse.copy(v); cam.matrixWorld.copy(m); cam.matrixAutoUpdate = au; cam.matrixWorldAutoUpdate = aw; u.eye.value.copy(e);
  }
}
