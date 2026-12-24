const $ = (s) => document.querySelector(s), root = document.documentElement, now = () => performance.now() / 1000, clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const calmQ = matchMedia('(prefers-reduced-motion:reduce)');
const films = await fetch('../films.json').then((r) => r.json());
const NONE = { id: 'none', no: '----', who: '没有信号' };

/* ---------- 洗牌袋：九部放完再重洗；隔几袋混进一个没有信号的台 ---------- */
let bag = [], last = null, bags = 0;
function draw() {
  if (!bag.length) {
    bag = [...films];
    for (let i = bag.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [bag[i], bag[j]] = [bag[j], bag[i]]; }
    if (bag[0] === last) bag.push(bag.shift());
    if (Math.random() < (bags ? .4 : .5)) bag.splice(3 + Math.floor(Math.random() * (bag.length - 3)), 0, NONE);
    bags++;
  }
  return (last = bag.shift());
}

/* ---------- 两卷片子轮流用：一卷在放，一卷先备好下一台 ---------- */
const reel = () => { const v = document.createElement('video'); Object.assign(v, { muted: true, loop: true, playsInline: true, preload: 'auto', tabIndex: -1 }); v.setAttribute('playsinline', ''); v.setAttribute('muted', ''); $('#reels').append(v); return { v, f: null }; };
let live = reel(), spare = reel();
const at = (v) => { const t = Date.now() / 1000 + (v._o || 0), D = v.duration; return ((t % D) + D) % D; }; // 每个宇宙都不等人：播到哪儿只看现在几点
// 只有网慢的时候例外。往片子中间跳，等于让慢网络再从头取一次，雪花会没完没了。那就从手边有的地方接着放，把这一台的钟拨到这里
const hold = (v) => { if (v.duration) v._o = v.currentTime - Date.now() / 1000; };
const gap = (v) => { const d = at(v) - v.currentTime, D = v.duration; return d - Math.round(d / D) * D; };
let lag = .12; // 跳一次大概要花多久：量出来，下次就提前这么多，落地时正好对上钟点
const seek = (v, ahead = lag) => { if (v.duration) { v._t = now(); v.currentTime = (at(v) + ahead) % v.duration; } };
function load(r, f) { r.f = f; r.bad = 0; r.v.muted = true; r.v.playbackRate = 1; r.v._o = 0; r.v._slow = false; r.v._l = now(); r.v.src = `v/${f.id}.mp4`; r.v.load(); }
for (const r of [live, spare]) {
  r.v.addEventListener('loadedmetadata', () => { if (now() - r.v._l > 1.2) { r.v._slow = true; hold(r.v); } else seek(r.v); });
  r.v.addEventListener('seeked', () => { if (r === live && r.v._t) lag = clamp(lag * .4 + (now() - r.v._t) * .6, .05, 2); });
  r.v.addEventListener('error', () => { if (r.f && r.v.getAttribute('src')) { r.bad = 1; setTimeout(() => { if (r.bad) { const f = r.f; load(r, f); if (r === live && state !== 'none') play(); } }, 1500); } });
}
function play() {
  const v = live.v; v.muted = !ctx || !vol;
  v.play().catch((e) => {
    if (e.name !== 'NotAllowedError' || v !== live.v || ch === NONE) return;
    if (!v.muted) { v.muted = true; v.play().catch(() => {}); return; }
    // 有的手机（比如省电模式）连静音也不许自动放：先让小方块顶一会儿，等人来拧
    if (up !== NONE) bag.unshift(up); up = ch; [live, spare] = [spare, live]; last = up; ch = NONE; blocked = true; root.dataset.ch = 'none'; $('#say').textContent = '拧一下旋钮，电视就有画面了';
  });
}

/* ---------- 换台 ---------- */
let ch = null, up = null, state = 'snow', since = now(), minSnow = .34, seen = 0, stall = 0, tries = 0, wob = 0, noneAt = 0, named = false;
let rescue = 0, blocked = false;
const snowing = () => state !== 'on';
function tune(f, len = .34) {
  ch = f; up = draw(); blocked = false; since = now(); minSnow = len; seen = 0; stall = 0; tries = 0; named = false; state = 'snow'; osd = null;
  root.dataset.ch = f.id; root.dataset.state = 'snow';
  live.v.pause();
  if (f === NONE) { mix(); return; }
  if (spare.f === f) [live, spare] = [spare, live]; else load(live, f);
  spare.v.pause(); if (live.v._slow) hold(live.v); else if (live.v.readyState > 0 && Math.abs(gap(live.v)) > .2) seek(live.v);
  play(); mix();
}
function settle() {
  state = ch === NONE ? 'none' : 'on'; root.dataset.state = state; if (state === 'none') noneAt = now(); wob = calmQ.matches ? 0 : 1; mix();
  if (!named) { named = true; const full = $('#full'); full.classList.toggle('gone', ch === NONE); if (ch !== NONE) full.href = '../#' + ch.id;
    label(blocked ? ['拧一下旋钮'] : ch === NONE ? ['没有信号'] : [`第 ${ch.no} 号宇宙`, ch.who], blocked ? 1e6 : 2.6);
    if (!blocked) $('#say').textContent = ch === NONE ? '没有信号' : `第 ${ch.no} 号宇宙，${ch.who}`; }
  if (up !== NONE && spare.f !== up) load(spare, up);
  else if (up === NONE && bag[0] && spare.f !== bag[0]) load(spare, bag[0]);
}
function watch(t) { // 每一帧看一眼片子走得对不对
  const v = live.v;
  if (state === 'snow') {
    if (t - since < minSnow) return;
    if (ch === NONE) return settle();
    const ok = v.readyState >= 3 && !v.seeking && !v.paused && v.duration;
    if (!ok) { seen = 0; if (t - Math.max(since, v._t || 0, rescue) > 4 && !document.hidden) { rescue = t; if (v.readyState && !v.seeking) { v._slow = true; hold(v); } else if (v.networkState !== 2 || t - since > 9) load(live, ch); play(); } return; } // 卡太久：重跳一次，还不行就重新取
    if (v._slow && !seen) hold(v);
    if (Math.abs(gap(v)) > 1 && tries < 2) { tries++; seek(v); return; }
    if (!seen) { seen = v.currentTime + 1e-6; return; }
    if (v.currentTime !== seen) settle();
  } else if (state === 'on') {
    if (v.readyState < 3 && !v.seeking) { stall ||= t; if (t - stall > .35) { state = 'snow'; root.dataset.state = 'snow'; since = t; minSnow = .2; seen = 0; mix(); } } else stall = 0;
    if (v._slow && Math.abs(gap(v)) > .12) hold(v);
    const g = gap(v), a = Math.abs(g);
    if (a > 1.2 && !v.seeking && t - (v._t || 0) > 6) seek(v); else { const r = a > .12 ? 1 + Math.sign(g) * .04 : a < .04 ? 1 : v.playbackRate; if (r !== v.playbackRate) v.playbackRate = r; }
  }
}
setInterval(() => { // 备着的那卷停在原地，时间走远了就挪一挪，保证换过去时手边有画面
  const v = spare.v; if (document.hidden || !spare.f || !v.duration || v.seeking || state === 'snow') return;
  if (v._slow) return;
  const want = at(v); let end = -1; for (let i = 0; i < v.buffered.length; i++) if (v.buffered.start(i) <= want && v.buffered.end(i) > want) end = v.buffered.end(i);
  if (end < Math.min(want + 2.5, v.duration - .1) || Math.abs(gap(v)) > 12) seek(v, 1);
}, 1000);
document.addEventListener('visibilitychange', () => {
  if (document.hidden) { live.v.pause(); ctx?.suspend(); return; }
  ctx?.resume(); if (state === 'none') return;
  state = 'snow'; root.dataset.state = 'snow'; since = now(); minSnow = .15; seen = tries = 0; if (live.v._slow) hold(live.v); else seek(live.v); play(); mix();
});
addEventListener('pageshow', (e) => { if (e.persisted) { state = ch === NONE ? 'none' : 'snow'; since = now(); tries = 0; if (ch !== NONE) { if (live.v._slow) hold(live.v); else seek(live.v); play(); } } });

/* ---------- 声音：换台的咔、雪花的沙沙，都是现合成的 ---------- */
let ctx = null, vol = 0, touched = false, master, hiss, noise;
const LV = [0, .3, .95], NAME = ['静音', '小', '大'];
function wake() {
  if (ctx) { if (ctx.state !== 'running') ctx.resume(); return; }
  const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
  ctx = new AC(); master = ctx.createGain(); master.gain.value = LV[vol]; master.connect(ctx.destination);
  noise = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  for (const r of [live, spare]) { r.g = ctx.createGain(); r.g.gain.value = 0; ctx.createMediaElementSource(r.v).connect(r.g).connect(master); }
  const s = ctx.createBufferSource(), hp = ctx.createBiquadFilter(), lp = ctx.createBiquadFilter(); s.buffer = noise; s.loop = true; hp.type = 'highpass'; hp.frequency.value = 900; lp.type = 'lowpass'; lp.frequency.value = 6800; hiss = ctx.createGain(); hiss.gain.value = 0; s.connect(hp).connect(lp).connect(hiss).connect(master); s.start(); ctx.resume();
}
function mix() {
  for (const r of [live, spare]) if (!r.f) continue; else if (r === live) r.v.muted = !ctx || !vol;
  if (!ctx) return; const t = ctx.currentTime, to = (g, v, k) => { g.gain.cancelScheduledValues(t); g.gain.setTargetAtTime(v, t, k); };
  to(master, LV[vol], .02); to(spare.g, 0, .008); to(live.g, state === 'on' ? 1 : 0, state === 'on' ? .05 : .008); to(hiss, state === 'snow' ? .085 : state === 'none' ? .030 : 0, state === 'snow' ? .006 : .05);
}
function clack(soft) { // 咔：先一下脆的，再一下闷的
  if (!ctx) return; const t = ctx.currentTime + .002, hit = (f, q, a, len, at) => { const s = ctx.createBufferSource(), b = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = noise; b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q; g.gain.setValueAtTime(a, t + at); g.gain.exponentialRampToValueAtTime(.0001, t + at + len); s.connect(b).connect(g).connect(master); s.start(t + at, Math.random()); s.stop(t + at + len); };
  const k = soft ? .45 : 1; hit(3100, 1.2, .9 * k, .022, 0); hit(1500, 2.5, .8 * k, .035, .012);
  const o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.setValueAtTime(210, t); o.frequency.exponentialRampToValueAtTime(70, t + .07); g.gain.setValueAtTime(.55 * k, t); g.gain.exponentialRampToValueAtTime(.0001, t + .09); o.connect(g).connect(master); o.start(t); o.stop(t + .1);
}

/* ---------- 手：旋钮、屏幕、键盘 ---------- */
let angCh = 0, angChTo = 0, velCh = 0; const VA = [-125, -10, 115].map((d) => d * Math.PI / 180); let angVol = VA[0];
const hot = [0, 0], hotTo = [0, 0];
function turn(dir = 1) { wake(); if (!touched) { touched = true; vol = 2; volName(); } angChTo += dir * Math.PI / 6; clack(); tune(up); hush(); }
const volName = () => $('#vol').setAttribute('aria-label', `音量，现在${NAME[vol]}`);
function volume(to = (vol + 1) % 3) { wake(); touched = true; vol = to; volName(); if (live.v.paused && state !== 'none') play(); mix(); clack(true); label(vol ? ['音量', '▮'.repeat(vol === 1 ? 3 : 8) + '▯'.repeat(vol === 1 ? 5 : 0)] : ['静音'], 1.5); }
const tap = (el, fn) => el.addEventListener('click', (e) => { fn(); if (e.detail) el.blur(); });
tap($('#ch'), () => turn()); tap($('#vol'), () => volume()); $('#glass').addEventListener('click', () => turn());
[$('#ch'), $('#vol')].forEach((b, i) => { b.onpointerenter = (e) => { if (e.pointerType === 'mouse') hotTo[i] = 1; }; b.onpointerleave = () => (hotTo[i] = 0); });
addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey) return; const on = e.target.closest?.('button,a'), k = e.key;
  if (e.target.id === 'vol' && /^Arrow(Up|Right|Down|Left)$/.test(k)) { e.preventDefault(); const t = clamp(vol + (/Up|Right/.test(k) ? 1 : -1), 0, 2); if (t !== vol) volume(t); return; }
  if (k === ' ' && !on || /^Arrow/.test(k)) { e.preventDefault(); if (!e.repeat) turn(/Left|Down/.test(k) ? -1 : 1); }
});
const hint = $('#hint'); let hintT;
function hush() { clearTimeout(hintT); hintT = setTimeout(() => hint.classList.add('off'), 1200); }

/* ---------- 屏幕上的点阵字，和雪花里的小方块 ---------- */
const O = document.createElement('canvas'), og = O.getContext('2d', { willReadFrequently: true }); O.width = 120; O.height = 213;
let osd = null, osdDirty = true, osdKey = '';
const label = (lines, len) => { osd = { lines, end: now() + len }; };
const GREEN = '#6dff7a', EYES = '#1c1a18';
function block(x, y, s, look, step, blink) { // 小方块：12×11 格，四条腿
  og.fillStyle = '#f08a3c'; og.fillRect(x, y, 12 * s, 8 * s); [[.5, 1.5], [3.5, 1.5], [7, 1.5], [10, 1.5]].forEach(([a, w], i) => { const up = step && (i % 2 === (Math.floor(step) % 2)) ? 1 : 0; og.fillRect(Math.round(x + a * s), y + 8 * s, Math.round(w * s), (3 - up) * s); });
  og.fillStyle = EYES; const h = blink ? s * .7 : 2.6 * s; for (const e of [2.8, 7.8]) og.fillRect(Math.round(x + (e + look) * s), Math.round(y + 2.5 * s + (2.6 * s - h) / 2), Math.round(1.4 * s), Math.round(h));
}
function paint(t) {
  let key = '', b = null;
  if (state === 'none') { const calm = calmQ.matches, P = 12.5, n = Math.floor((t - noneAt) / P), u = (t - noneAt) % P, dir = n % 2 ? -1 : 1, s = 2, W = 12 * s, mid = Math.round((120 - W) / 2), far = mid + W + 4;
    if (calm) b = [mid, 136, 0, 0, 0]; else { let x, look = 1.1 * dir, step = Math.floor(u * 6) + 2, bl = 0; // 走到中间，停下来看你一眼，眨眨眼，再走
    if (u < 4) x = mid - dir * far * (1 - u / 4); else if (u < 7.4) { x = mid; step = 0; look = u < 4.5 ? 1.1 * dir : 0; bl = (u > 5.4 && u < 5.52) || (u > 6.3 && u < 6.42) || (u > 6.56 && u < 6.68); } else x = mid + dir * far * Math.min(1, (u - 7.4) / 4); b = [Math.round(x), 136 - (step && step % 2 ? 1 : 0), look, step, bl]; }
    key = b.join(); }
  if (osd && t > osd.end) osd = null; key += osd ? osd.lines.join('/') : ''; if (key === osdKey) return; osdKey = key; osdDirty = true;
  og.clearRect(0, 0, 120, 213); if (b) block(b[0], b[1], 2, b[2], b[3], b[4]);
  if (osd) { og.fillStyle = GREEN; og.font = '12px Osd'; og.textBaseline = 'top'; osd.lines.forEach((s, i) => { if (/[▮▯]/.test(s)) [...s].forEach((c, j) => (c === '▮' ? og.fillRect(9 + j * 6, 11 + i * 15, 4, 9) : og.fillRect(9 + j * 6, 15 + i * 15, 4, 1))); else og.fillText(s, 9, 9 + i * 15); });
    const d = og.getImageData(0, 0, 120, 60); for (let i = 3; i < d.data.length; i += 4) if (d.data[i] && d.data[i - 2] > d.data[i - 3]) d.data[i] = d.data[i] > 110 ? 255 : 0; og.putImageData(d, 0, 0); }
}

/* ---------- 屋里的光：把画面缩到 18×32，取上中下三段的平均颜色 ---------- */
const SW = 18, SHH = 32, sc = document.createElement('canvas'), sg = sc.getContext('2d', { willReadFrequently: true }); sc.width = SW; sc.height = SHH;
const softTo = new Float32Array(SW * SHH * 3), softNow = new Float32Array(SW * SHH * 3), softPx = new Uint8Array(SW * SHH * 4).fill(255), zone = new Float32Array(9);
const LIN = Float32Array.from({ length: 256 }, (_, i) => (i / 255) ** 2.2); let lookAt = 0;
function sample(t) {
  if (t < lookAt) return; const snow = snowing(); lookAt = t + (snow ? .06 : .1);
  if (!snow) { if (live.v.readyState >= 2) sg.drawImage(live.v, 0, 0, SW, SHH); else return; }
  else { const f = calmQ.matches ? 0 : 1; for (let y = 0; y < SHH; y += 8) { const g = Math.round(104 + f * (Math.random() - .5) * 46); sg.fillStyle = `rgb(${g * .95},${g},${g * 1.05})`; sg.fillRect(0, y, SW, 8); } if (state === 'none') sg.drawImage(O, 0, 0, SW, SHH); }
  const d = sg.getImageData(0, 0, SW, SHH).data; for (let i = 0, j = 0; i < d.length; i += 4) { softTo[j++] = LIN[d[i]]; softTo[j++] = LIN[d[i + 1]]; softTo[j++] = LIN[d[i + 2]]; }
}
function glow(dt) {
  const k = 1 - Math.exp(-dt / (snowing() ? .045 : .11)); const sum = new Float32Array(9), wt = [0, 0, 0];
  for (let y = 0, j = 0; y < SHH; y++) { const v = 1 - (y + .5) / SHH; let a = clamp((v - .5) * 2, 0, 1), b = clamp((.5 - v) * 2, 0, 1); a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); const w = [a, 1 - a - b, b]; for (let x = 0; x < SW; x++) for (let c = 0; c < 3; c++, j++) { softNow[j] += (softTo[j] - softNow[j]) * k; for (let z = 0; z < 3; z++) sum[z * 3 + c] += softNow[j] * w[z]; } for (let z = 0; z < 3; z++) wt[z] += w[z] * SW; }
  for (let z = 0; z < 3; z++) { const c = [0, 1, 2].map((i) => sum[z * 3 + i] / wt[z]), l = c[0] * .3 + c[1] * .59 + c[2] * .11, g = GAIN / (.11 + l); for (let i = 0; i < 3; i++) zone[z * 3 + i] = Math.max(0, l + (c[i] - l) * 1.45) * g * power; }
  for (let i = 0, j = 0; i < softPx.length; i += 4) for (let c = 0; c < 3; c++) softPx[i + c] = Math.min(1, softNow[j++]) * 255;
}
const GAIN = 3.5; let power = 0;

/* ---------- 画 ---------- */
const VIEW = { w: { room: [-3.9, -.75, 7.8, 3.75], tv: [-1, -.06, 2, 2.24], box: [1.8, 2.078], cx: -.1, k: [[.565, 1.52, .17], [.565, .985, .13]], sc: [-.265, 1.054], cam: [0, 1.75, 7] }, t: { room: [-1.7, -1.25, 3.4, 4.95], tv: [-.74, -.06, 1.48, 2.76], box: [1.27, 2.573], cx: 0, k: [[.36, .30, .155], [-.01, .30, .12]], sc: [0, 1.549], cam: [0, 1.95, 7] } };
const cv = $('#room'), gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' });
let G = null, lay = null;
const img = (u) => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = u; });
const text = (u) => fetch(u).then((r) => { if (!r.ok) throw new Error(u); return r.text(); }), once = {}; const get = (k, f) => (once[k] ||= f(k));
async function build(m) {
  const wide = m === 'w', [scene, frag, ri, ti] = await Promise.all([get('bake/scene.glsl', text), get('room.frag', text), get(m + '-room.webp', img), get(m + '-tv.webp', img)]);
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
  const p = gl.createProgram(), vs = sh(gl.VERTEX_SHADER, '#version 300 es\nin vec2 a;void main(){gl_Position=vec4(a,0,1);}'), fs = sh(gl.FRAGMENT_SHADER, `#version 300 es\n#define WIDE ${+wide}\nprecision highp float;precision highp sampler2D;\n${scene}\n${frag}`);
  gl.attachShader(p, vs); gl.attachShader(p, fs); gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(fs) || gl.getProgramInfoLog(p));
  const loc = {}, u = (n) => (loc[n] ??= gl.getUniformLocation(p, n));
  const tex = (i, near, src) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); const P = (a, b) => gl.texParameteri(gl.TEXTURE_2D, a, b); P(gl.TEXTURE_MIN_FILTER, src ? gl.LINEAR_MIPMAP_LINEAR : near ? gl.NEAREST : gl.LINEAR); P(gl.TEXTURE_MAG_FILTER, near ? gl.NEAREST : gl.LINEAR); P(gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); P(gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); if (src) { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); gl.generateMipmap(gl.TEXTURE_2D); } else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); return t; };
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  if (G) G.tex.forEach((t) => gl.deleteTexture(t));
  gl.useProgram(p); const T = [tex(0, 0, ri), tex(1, 0, ti), tex(2), tex(3), tex(4)]; ['uRoom', 'uTv', 'uVid', 'uSoft', 'uOsd'].forEach((n, i) => gl.uniform1i(u(n), i));
  gl.uniform4fv(u('uRoomV'), VIEW[m].room); gl.uniform4fv(u('uTvV'), VIEW[m].tv); osdDirty = true; has = false; vidAt = -1; G = { m, u, tex: T };
}
function place() {
  const W = cv.clientWidth, H = cv.clientHeight; if (!W || !H) return; const m = W / H > .86 ? 'w' : 't', V = VIEW[m], wide = m === 'w';
  const ppu = Math.min(W * (wide ? .80 : .83) / V.box[0], H * (wide ? .765 : .80) / V.box[1]), free = H - V.box[1] * ppu, low = free * (wide ? .62 : .58);
  let k = Math.min(devicePixelRatio || 1, 2.5); k = Math.min(k, Math.sqrt(4.2e6 / (W * H))); cv.width = Math.round(W * k); cv.height = Math.round(H * k);
  const org = [V.cx - W / 2 / ppu, -low / ppu], X = (x) => (x - org[0]) * ppu, Y = (y) => H - (y - org[1]) * ppu; lay = { m, ppu: ppu * k, org };
  const put = (el, x, y, w, h) => Object.assign(el.style, { left: x - w / 2 + 'px', top: y - h / 2 + 'px', width: w + 'px', height: h + 'px' }), far = (z, i, v) => V.cam[i] + (v - V.cam[i]) * V.cam[2] / (V.cam[2] - z);
  V.k.forEach(([x, y, r], i) => { const s = Math.max(44, r * 2.05 * ppu); put([$('#ch'), $('#vol')][i], X(far(.08, 0, x)), Y(far(.08, 1, y)), s, s); });
  put($('#glass'), X(V.sc[0]), Y(V.sc[1]), ppu * .99, ppu * 1.75);
  const nav = $('nav').style, fs = wide ? clamp(H * .021, 14, 19) : W < 375 ? 14 : 15; nav.fontSize = hint.style.fontSize = fs + 'px';
  if (wide) { nav.left = 'auto'; nav.right = 'max(24px,env(safe-area-inset-right))'; nav.transform = ''; nav.top = 'auto'; nav.bottom = Math.max(2, low * .5 - fs * 1.5) + 'px'; hint.style.left = 'max(24px,env(safe-area-inset-left))'; hint.style.top = Math.max(30, Y(1.93)) + 'px'; }
  else { nav.right = 'auto'; nav.left = '50%'; nav.transform = 'translateX(-50%)'; nav.top = 'auto'; nav.bottom = Math.max(4, low * .5 - fs * 1.7) + 'px'; hint.style.left = '18px'; hint.style.top = (free - low) * .5 + 'px'; }
  root.dataset.lay = m;
}
let has = false, vidAt = -1, vidOf = null, tPrev = now(), busy = false, cssAt = 0;
function frame() {
  requestAnimationFrame(frame); const t = now(), dt = Math.min(.1, t - tPrev); tPrev = t; watch(t); paint(t); sample(t); power += (1 - power) * (1 - Math.exp(-dt / .5)); glow(dt);
  // 旋钮：带一点弹簧，转过头再回来
  if (calmQ.matches) angCh = angChTo; else for (let i = 0; i < 4; i++) { velCh += ((angChTo - angCh) * 1500 - velCh * 48) * dt / 4; angCh += velCh * dt / 4; }
  angVol += (VA[vol] - angVol) * (1 - Math.exp(-dt / .05)); for (const i of [0, 1]) hot[i] += (hotTo[i] - hot[i]) * (1 - Math.exp(-dt / .08)); wob *= Math.exp(-dt / .09); if (wob < .004) wob = 0;
  if (t > cssAt) { cssAt = t + .12; const c = [0, 1, 2].map((i) => (zone[i] + zone[3 + i] + zone[6 + i]) / 3), l = Math.max(...c, .001); root.style.setProperty('--lit', c.map((v) => Math.round(120 + 78 * v / l + 12 * Math.min(1, l / 3))).join()); }
  if (!gl) return;
  if (!lay) return; if (!G || G.m !== lay.m) { if (!busy) { busy = true; build(lay.m).then(() => (busy = false), (e) => { busy = !gl.isContextLost(); console.error(e); if (busy) flat(); }); } return; }
  const { u } = G, v = live.v; gl.viewport(0, 0, cv.width, cv.height);
  if (state === 'on' && v.readyState >= 2 && !v.seeking && (v.currentTime !== vidAt || vidOf !== v)) { gl.activeTexture(gl.TEXTURE2); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, v); vidAt = v.currentTime; vidOf = v; has = true; }
  gl.activeTexture(gl.TEXTURE3); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, SW, SHH, 0, gl.RGBA, gl.UNSIGNED_BYTE, softPx);
  if (osdDirty) { gl.activeTexture(gl.TEXTURE4); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, O); osdDirty = false; }
  gl.uniform2f(u('uPx'), cv.width, cv.height); gl.uniform2fv(u('uOrg'), lay.org); gl.uniform1f(u('uPpu'), lay.ppu); gl.uniform1f(u('uT'), calmQ.matches ? 7 : t % 1000); gl.uniform1f(u('uSnow'), snowing() ? 1 : clamp(wob * 1.6 - .35, 0, .8)); gl.uniform1f(u('uWob'), wob); gl.uniform1f(u('uHas'), has ? 1 : 0); gl.uniform1f(u('uCh'), angCh); gl.uniform1f(u('uVol'), angVol); gl.uniform1f(u('uOn'), power); gl.uniform3fv(u('uZ[0]'), zone); gl.uniform2fv(u('uHot'), hot);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
}
function flat() { root.classList.add('flat'); setInterval(() => { for (const r of [live, spare]) r.v.classList.toggle('on', r === live && state === 'on'); }, 60); }
cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); G = null; busy = true; }); cv.addEventListener('webglcontextrestored', () => { busy = false; });
new ResizeObserver(place).observe(cv); place(); if (!gl) flat();
await document.fonts.load('12px Osd', '第0宇宙').catch(() => {});
const want = location.hash.slice(1), first = want === 'none' ? NONE : films.find((f) => f.id === want) || draw(); last = first; bag = bag.filter((f) => f !== first);
tune(first, .9); frame();
let met = false; try { met = !!localStorage.getItem('tv-met'); localStorage.setItem('tv-met', '1'); } catch {} // 那句话只在第一次来的时候说
if (!met) setTimeout(() => { hint.hidden = false; hintT = setTimeout(() => hint.classList.add('off'), 6500); }, 900);
