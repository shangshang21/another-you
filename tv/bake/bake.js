// 用法（在本地服务里打开）：bake/?wide=1&part=room&spp=400
// 结果存成浮点原始数据（上中下三段光、夜光、底色、法线），再由 pack.py 降噪、压成贴图。
const q = new URLSearchParams(location.search), WIDE = +q.get('wide') || 0, part = q.get('part') || 'room', SPP = +q.get('spp') || 64, k = +q.get('scale') || 1;
export const VIEW = WIDE ? { room: [-3.9, -.75, 7.8, 3.75, 300], tv: [-1.0, -.06, 2.0, 2.24, 660] } : { room: [-1.7, -1.25, 3.4, 4.95, 300], tv: [-.74, -.06, 1.48, 2.76, 660] };
const [x, y, w, h, ppu] = VIEW[part], W = Math.round(w * ppu * k), H = Math.round(h * ppu * k);
const c = document.getElementById('c'); c.width = W; c.height = H; c.style.width = W / devicePixelRatio + 'px';
const gl = c.getContext('webgl2', { preserveDrawingBuffer: true }); gl.getExtension('EXT_color_buffer_float');gl.getExtension('EXT_float_blend');
const txt = (u) => fetch(u, { cache: 'no-store' }).then((r) => r.text());
const [scene, frag] = await Promise.all([txt('scene.glsl'), txt('trace.frag')]);
const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
const head = `#version 300 es\n#define WIDE ${WIDE}\nprecision highp float;precision highp int;precision highp sampler2D;\n`;
const prog = (f) => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, '#version 300 es\nin vec2 a;void main(){gl_Position=vec4(a,0,1);}')); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, f)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); return p; };
const P = prog(head + scene + frag), V = prog(head + 'uniform sampler2D A,B;uniform float n;out vec4 o;void main(){ivec2 c=ivec2(gl_FragCoord.xy);vec3 z=texelFetch(A,c,0).rgb/n,a=texelFetch(B,c,0).rgb/n;vec3 t=a/max(dot(a,vec3(.3,.59,.11)),1e-4);vec3 L=(z.r*vec3(1.1,.8,.5)+z.g*vec3(.9,.9,.9)+z.b*vec3(.5,.8,1.2))*t+a*.02;L=1.-exp(-L*1.6);o=vec4(pow(L,vec3(1./2.2)),1);}');
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);

// 面板上印的字、刻度、胶布。印刷的字是横着的：这台电视本来就是躺着放的。
const TV = WIDE ? { c: [0, 1.054], h: [.9, 1.024], k: [[.565, 1.52, .17], [.565, .985, .13]] } : { c: [0, 1.3015], h: [.635, 1.2715], k: [[.36, .30, .155], [-.01, .30, .12]] };
await Promise.all([document.fonts.load('40px K', '换台音量'), document.fonts.load('40px H', '频道音量另一个你')]);
const S = 900, D = document.createElement('canvas'); D.width = TV.h[0] * 2 * S; D.height = TV.h[1] * 2 * S; const g = D.getContext('2d');
const X = (v) => (v - TV.c[0] + TV.h[0]) * S, Y = (v) => D.height - (v - TV.c[1] + TV.h[1]) * S;
const rot = WIDE ? -Math.PI / 2 : Math.PI / 2, ink = 'rgba(205,210,205,.86)';
const side = (s, px, py, size, font = 'H', sp = .1) => { g.save(); g.translate(X(px), Y(py)); g.rotate(rot); g.font = `${font === 'H' ? '700 ' : ''}${size * S}px ${font}`; g.letterSpacing = size * S * sp + 'px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = ink; g.fillText(s, 0, 0); g.restore(); };
const ticks = ([a, b, r], angs, big) => { g.strokeStyle = ink; g.lineCap = 'round'; for (const t of angs) { const A = (90 - t) * Math.PI / 180, r0 = r * 1.17, r1 = r * (1.17 + big); g.lineWidth = .0062 * S; g.beginPath(); g.moveTo(X(a + Math.cos(A) * r0), Y(b + Math.sin(A) * r0)); g.lineTo(X(a + Math.cos(A) * r1), Y(b + Math.sin(A) * r1)); g.stroke(); } };
ticks(TV.k[0], [...Array(12)].map((_, i) => i * 30).filter((t) => t !== 90 && (WIDE || t)), .07); // 三点钟方向印着字，留空
{ const [a, b, r] = TV.k[1]; // 音量：一道越来越粗的弧
  for (let i = 0; i < 60; i++) { const t0 = -125 + i * 250 / 60, A = (90 - t0) * Math.PI / 180, B = (90 - t0 - 250 / 60 - .4) * Math.PI / 180; g.strokeStyle = ink; g.lineCap = 'butt'; g.lineWidth = (.003 + .020 * i / 60) * S; g.beginPath(); g.arc(X(a), Y(b), r * 1.235 * S, -A, -B); g.stroke(); } }
const tape = (s, px, py, tw, th, an) => { g.save(); g.translate(X(px), Y(py)); g.rotate(an); const w2 = tw * S / 2, h2 = th * S / 2; g.beginPath(); g.moveTo(-w2, -h2); for (let i = 0; i <= 8; i++) g.lineTo(w2 + (i % 2 ? 5 : -2), -h2 + i * h2 / 4); for (let i = 8; i >= 0; i--) g.lineTo(-w2 + (i % 2 ? 4 : -3), -h2 + i * h2 / 4); g.fillStyle = '#d9d6c8'; g.fill(); g.clip(); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${i % 2 ? '120,116,100' : '255,255,250'},.10)`; g.fillRect((Math.random() * 2 - 1) * w2, (Math.random() * 2 - 1) * h2, 1.5, 9); } g.fillStyle = '#22262c'; g.font = `${th * S * .80}px K`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.letterSpacing = th * S * .08 + 'px'; g.fillText(s, th * S * .04, th * S * .03); g.restore(); };
if (WIDE) { tape('换台', .56, 1.795, .245, .098, -.035); tape('音量', .572, 1.235, .225, .09, .028); side('频道', .80, 1.52, .040); side('音量', .80, .985, .040); side('另一个你', .815, .44, .042, 'H', .5); }
else { tape('换台', .365, .535, .235, .092, -.03); tape('音量', -.008, .530, .215, .086, .025); side('频道', .567, .30, .036); side('另一个你', -.558, .30, .034, 'H', .5); }
const tex = (i, w, h) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); return t; };
tex(0); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, D); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, 0);
const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
for (let i = 0; i < 4; i++) { const t = tex(1 + i); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, W, H, 0, gl.RGBA, gl.FLOAT, null); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0); }
gl.drawBuffers([0, 1, 2, 3].map((i) => gl.COLOR_ATTACHMENT0 + i)); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
gl.useProgram(P); const u = (n) => gl.getUniformLocation(P, n); gl.uniform1i(u('uDecal'), 0); gl.uniform4f(u('uView'), x, y, w, h); gl.uniform2f(u('uRes'), W, H); const SP = 2; gl.uniform1i(u('uSpp'), SP);
// 分块画，累加
const T = 256; gl.enable(gl.SCISSOR_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); const px = new Float32Array(4); window.prog = 0;
let passes = Math.ceil(SPP / SP);
for (let n = 0; n < passes; n++) { gl.uniform1f(u('uN'), n + 1);
  for (let ty = 0; ty < H; ty += T) { for (let tx = 0; tx < W; tx += T) { gl.scissor(tx, ty, T, T); gl.drawArrays(gl.TRIANGLES, 0, 3); } gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.FLOAT, px); }
  window.prog = (n + 1) / passes; await new Promise((r) => setTimeout(r)); }
gl.disable(gl.BLEND); gl.disable(gl.SCISSOR_TEST);
const out = new Float32Array(W * H * 12), buf = new Float32Array(W * H * 4);
for (let i = 0; i < 4; i++) { gl.readBuffer(gl.COLOR_ATTACHMENT0 + i); gl.readPixels(0, 0, W, H, gl.RGBA, gl.FLOAT, buf); for (let j = 0; j < W * H; j++) for (let m = 0; m < 3; m++) out[j * 12 + i * 3 + m] = buf[j * 4 + m] / passes; }
if (q.get('save')) await fetch(`/__save/${WIDE ? 'w' : 't'}-${part}-${W}x${H}.raw`, { method: 'POST', body: out });
gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.useProgram(V); gl.uniform1i(gl.getUniformLocation(V, 'A'), 1); gl.uniform1i(gl.getUniformLocation(V, 'B'), 2); gl.uniform1f(gl.getUniformLocation(V, 'n'), passes); gl.drawArrays(gl.TRIANGLES, 0, 3);
window.done = `${W}x${H}`;
