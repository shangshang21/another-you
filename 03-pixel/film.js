/* 第 0008 号宇宙：小兵。216×384，十六种颜色，每秒 12 格。 */
const Film = (() => {
const W = 216, HH = 384, PAL = ['#0b0a14', '#1f1b3a', '#3a2f6b', '#6a3f8f', '#a84a8c', '#e0607a', '#f08a3c', '#ffd37a', '#fff4d6', '#23504a', '#4a9058', '#9fd26a', '#3f6fb0', '#7fc8e0', '#6d6478', '#c2b8b8'];
const RGB = PAL.map((h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16))), BY = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map((v) => (v + .5) / 16);
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const H = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const buf = new Uint8Array(W * HH); let sc, sg, im, tc, tg; const TC = new Map();
const px = (x, y, c) => { x = Math.round(x); y = Math.round(y); if (x >= 0 && y >= 0 && x < W && y < HH) buf[y * W + x] = c; };
const rect = (x, y, w, h, c) => { x = Math.round(x); y = Math.round(y); for (let j = Math.max(0, y); j < Math.min(HH, y + h); j++) for (let i = Math.max(0, x); i < Math.min(W, x + w); i++) buf[j * W + i] = c; };
const dith = (x, y, w, h, a, b, v) => { x = Math.round(x); y = Math.round(y); for (let j = Math.max(0, y); j < Math.min(HH, y + h); j++) for (let i = Math.max(0, x); i < Math.min(W, x + w); i++) { const k = typeof v === 'function' ? v(i, j) : v, c = k > BY[(j & 3) * 4 + (i & 3)] ? b : a; if (c >= 0) buf[j * W + i] = c; } };
const frame = (x, y, w, h, c) => { rect(x, y, w, 1, c); rect(x, y + h - 1, w, 1, c); rect(x, y, 1, h, c); rect(x + w - 1, y, 1, h, c); };
const disc = (x, y, r, c) => { for (let j = -r; j <= r; j++) { const w = Math.floor(Math.sqrt(r * r + r * .8 - j * j)); rect(x - w, y + j, w * 2 + 1, 1, c); } };
function spr(rows, x, y, m, fl = 0) { x = Math.round(x); y = Math.round(y); for (let j = 0; j < rows.length; j++) { const r = rows[j], n = r.length; for (let i = 0; i < n; i++) { const c = m[r[fl ? n - 1 - i : i]]; if (c !== undefined) px(x + i, y + j, c); } } }
function glyphs(s, k = 1) { const q = s + k; if (TC.has(q)) return TC.get(q); tg.clearRect(0, 0, 400, 60); tg.font = `${12 * k}px P`; tg.textBaseline = 'top'; tg.fillStyle = '#fff'; tg.fillText(s, 0, 2); const w = Math.ceil(tg.measureText(s).width), d = tg.getImageData(0, 0, Math.max(1, w), 16 * k).data, o = []; for (let i = 0; i < d.length / 4; i++) if (d[i * 4 + 3] > 127) o.push([i % w, (i / w) | 0]); const r = { w, o }; TC.set(q, r); return r; }
function txt(s, x, y, c, { k = 1, al = 0, sh = -1 } = {}) { const g = glyphs(s, k), X = Math.round(x - g.w * al); if (sh >= 0) for (const [i, j] of g.o) px(X + i + 1, y + j + 1, sh); for (const [i, j] of g.o) px(X + i, y + j, c); return g.w; }

/* ---------- 人 ---------- */
const HD = ['......hhh..hhhh.......', '....hhhhhhhhhhhhh.....', '...hhhhhhhhhhhhhhhh...', '..hhhHHhhhhhhhhhhhhh..', '.hhhHhhhhhhhhhhhhhhhh.', '.hhhhhhhhhhhhhhhhhhhh.', 'hhhhhhhhhhhhhhhhhhhhhh', 'hhhhshhshhhshhshhshhhh', '.hhsshssshsssshsshshh.', '.hkkkkkkkksskkkkkkkkh.', '.skggggggksskggggggks.', '.skggggggkkkkggggggks.', '.skggggggksskggggggks.', '.skggggggksskggggggks.', '.skkkkkkkksskkkkkkkks.', '..ssssssssssssssssss..', '...ssssssssssssssss...', '.....ssssssssssss.....'];
const MP = { h: 0, H: 2, s: 8, k: 0, g: 13, m: 0 };
// 小兵：脚底在 y。walk 走路相位，lx/ly 眼神，sit 坐着
function he(x, y, { walk = -1, lx = 0, ly = 0, bl = 0, mo = 0, sit = 0, spear = 0, fl = 0, only = -1, hop = 0 } = {}) {
  x = Math.round(x) - 11; y = Math.round(y - hop); const b = walk >= 0 ? (Math.floor(walk) % 2 ? 1 : 0) : 0, m = only >= 0 ? Object.fromEntries(Object.keys(MP).map((k) => [k, only])) : MP, C = (c) => (only >= 0 ? only : c), t = y - (sit ? 24 : 30) - b;
  if (spear) { rect(x + 22, t - 4, 2, 34 + b, C(14)); spr(['..k..', '.www.', 'wwwww', '.www.', '..w..'], x + 20, t - 9, { k: C(8), w: C(15) }); }
  // 身子
  rect(x + 5, t + 17, 12, 8, C(12)); rect(x + 4, t + 18, 14, 4, C(12)); rect(x + 5, t + 22, 12, 1, C(7)); rect(x + 10, t + 18, 2, 4, C(7)); rect(x + 14, t + 18, 3, 7, C(2)); rect(x + 14, t + 22, 3, 1, C(7));
  if (sit) { rect(x + 0, t + 22, 8, 3, C(12)); rect(x - 2, t + 22, 3, 5, C(0)); rect(x + 3, t + 23, 6, 3, C(2)); rect(x + 1, t + 23, 3, 5, C(0)); } else { const f = walk >= 0 ? [[0, 0], [3, 2], [0, 0], [-3, 2]][Math.floor(walk) % 4] : [0, 0]; rect(x + 6 + f[0], t + 25, 4, 3 + b - (f[0] < 0 ? 1 : 0), C(2)); rect(x + 12 - f[0], t + 25, 4, 3 + b - (f[0] > 0 ? 1 : 0), C(2)); rect(x + 5 + f[0], t + 28 + b - (f[0] < 0 ? 2 : 0), 5, 2, C(0)); rect(x + 11 - f[0], t + 28 + b - (f[0] > 0 ? 2 : 0), 5, 2, C(0)); }
  const ar = walk >= 0 ? [0, 1, 0, -1][Math.floor(walk) % 4] : 0; rect(x + 2 + ar, t + 19, 3, 4, C(12)); rect(x + 2 + ar, t + 23, 3, 2, C(8)); rect(x + 17 - ar, t + 19, 3, 4, C(2)); rect(x + 17 - ar, t + 23, 3, 2, C(8));
  spr(HD, x, t, m, fl); if (only < 0) { for (const e of [5, 15]) { rect(x + e + lx, t + 11 + ly + (bl ? 1 : 0), 2, bl ? 1 : 3, 0); } for (const e of [3, 13]) { px(x + e, t + 10, 8); px(x + e + 1, t + 10, 8); px(x + e, t + 11, 8); } if (mo === 1) rect(x + 10, t + 16, 2, 2, 5); else if (mo === 2) { px(x + 8, t + 15, 0); rect(x + 9, t + 16, 4, 1, 0); px(x + 13, t + 15, 0); } else rect(x + 9, t + 16, 4, 1, 4); } }
function hero(x, y, { walk = -1, sl = -1, sit = 0, hop = 0, face = 1 } = {}) { x = Math.round(x) - 10; y = Math.round(y - hop); const b = walk >= 0 ? Math.floor(walk) % 2 : 0, t = y - (sit ? 25 : 31) - b, X = (a, w) => (face > 0 ? x + a : x + 20 - a - w), R = (a, b2, w, h, c) => rect(X(a, w), t + b2, w, h, c);
  for (let i = 0; i < 12; i++) R(-3 - (walk >= 0 ? (i > 5 ? 3 + (b ? 1 : 0) : 1) : 0) + (i < 3 ? 2 : 0), 17 + i - (sit ? Math.max(0, i - 7) : 0), 8, 1, i % 4 === 3 ? 3 : 4);
  R(5, 17, 11, 9, 15); R(5, 17, 3, 9, 14); R(5, 23, 11, 1, 7); if (sit) { R(12, 22, 8, 3, 14); R(18, 22, 3, 5, 0); } else { const f = walk >= 0 ? [0, 3, 0, -3][Math.floor(walk) % 4] : 0; R(6 + f, 26, 4, 5 + b, 14); R(11 - f, 26, 4, 5 + b, 15); R(6 + f, 30 + b, 5, 1, 0); R(11 - f, 30 + b, 5, 1, 0); }
  R(2, 4, 17, 13, 15); R(3, 3, 15, 1, 15); R(5, 2, 11, 1, 15); R(2, 4, 4, 13, 14); R(3, 16, 15, 1, 14); R(8, 8, 11, 3, 0); R(12, 5, 2, 11, 0); R(11, 9, 1, 1, 8); R(16, 9, 1, 1, 8); R(5, 4, 3, 2, 8); R(6, -2, 7, 4, 5); R(3, -3, 7, 3, 5); R(1, -1, 4, 5, 5); R(0, 2, 2, 4, 4);
  if (sl < 0) { if (!sit) { R(17, 18, 3, 4, 15); R(19, 8, 2, 12, 8); R(17, 19, 6, 1, 7); } } else { R(16, 18, 8, 3, 15); R(24, 17, 1, 5, 7); R(25, 18, 17, 2, 8); if (sl < .5) for (let a = -1.3; a < .5; a += .035) for (let r = 20; r < 32; r++) if (r > 20 + (.5 - a) * 4) px(X(14, 1) + Math.cos(a) * r * face, t + 19 + Math.sin(a) * r, r > 29 ? 8 : 13); } }
function me(x, y, { hop = 0, bl = 0, st = 0, lx = 0, k = 1 } = {}) { x = Math.round(x); y = Math.round(y - hop); rect(x - 6 * k, y - 10 * k, 12 * k, 8 * k, 6); for (const u of [-6, -3, 1, 4]) rect(x + u * k, y - 2 * k, 2 * k, (st && (u + 6) % 2 === 0 ? 1 : 2) * k, 6); for (const u of [-3, 2]) rect(x + (u + lx) * k, y - (bl ? 6 : 7) * k, k, (bl ? 1 : 3) * k, 0); }

/* ---------- 第三关 ---------- */
const GY = 300;
function brick(x, y, st = 0) { rect(x, y, 16, 16, 14); rect(x, y, 16, 1, 15); rect(x, y + 7, 16, 1, 1); rect(x, y + 15, 16, 1, 1); rect(x + 7, y, 1, 7, 1); rect(x + 15, y + 8, 1, 7, 1); if (st) { rect(x + 2, y + 2, 2, 1, 15); rect(x + 10, y + 10, 2, 1, 15); } }
function torch(x, y, f) { rect(x - 1, y, 3, 9, 14); rect(x - 2, y - 1, 5, 2, 15); const q = f % 3; rect(x - 2, y - 6, 5, 5, 5); rect(x - 1, y - 8 - q % 2, 3, 6, 7); rect(x + (q ? 0 : -1), y - 10 - q, 1, 3, 7); rect(x, y - 4, 1, 3, 8); }
function level(cx, f) { // cx：镜头左边的世界坐标，关卡占 0..216
  const o = -cx; const S = (x) => Math.round(x + o); const L = Math.max(0, S(0)), R = Math.min(W, S(216)); if (R <= L) return;
  dith(L, 0, R - L, 150, 1, 2, (i, j) => (j - 10) / 170); dith(L, 150, R - L, 150, 2, 3, (i, j) => (j - 150) / 190);
  for (let i = 0; i < 34; i++) { const x = H(i) * 216, y = H(i + 50) * 170; if (S(x) >= L && (f + i * 3) % 24 > 3) px(S(x), y, i % 5 ? 14 : 8); }
  disc(S(166), 84, 21, 15); disc(S(160), 80, 17, 8); for (const [a, b, r] of [[172, 88, 4], [160, 95, 3], [178, 76, 2]]) disc(S(a), b, r, 14);
  // 远处的城
  for (const [x, w, h] of [[-6, 40, 176], [26, 26, 120], [52, 34, 206], [86, 58, 104], [144, 30, 150], [172, 50, 118]]) { const X = S(x), a = Math.max(X, L), b = Math.min(X + w, R); if (b <= a) continue; rect(a, GY - h, b - a, h, 1); for (let i = 0; i < w; i += 8) { const q = S(x + i); if (q >= L) rect(q, GY - h - 5, Math.min(5, R - q), 5, 1); } for (let i = 0; i < 5; i++) { const q = S(x + 7 + H(i + x) * (w - 16)); if (q >= L) { rect(q, GY - h + 18 + i * 21, 3, 6, H(i * 3 + x) > .45 ? 7 : 2); } } }
  for (const x of [66, 152]) { const X = S(x); if (X < L) continue; rect(X, 176, 20, 46, 4); rect(X, 176, 20, 2, 7); rect(X + 2, 180, 16, 36, 3); disc(X + 10, 196, 4, 7); for (let i = 0; i < 5; i++) rect(X + i * 4, 222, 4, 3 + (i % 2) * 5, 4); }
  for (let i = 0; i < 14; i++) for (let j = 0; j < 6; j++) if (S(i * 16) + 16 > L) brick(S(i * 16), GY + j * 16, H(i + j * 7) > .7);
  for (const [x, y] of [[8, 236], [24, 236], [104, 228], [120, 228], [136, 228]]) brick(S(x), y, 1); rect(S(124), 214, 8, 11, 7); rect(S(126), 216, 2, 7, 8); torch(S(46), 262, f); torch(S(196), 262, f + 1);
}
function hud(n, o = 0) { rect(0, 0, W, 21, 0); rect(0, 21, W, 1, 15); txt('第三关', 8, 4, 15); for (let i = 0; i < 3; i++) spr(['.r.r.', 'rrrrr', 'rrrrr', '.rrr.', '..r..'], 54 + i * 8, 8, { r: 5 }); txt(n, 208, 4, 7, { al: 1 }); }
let BOX = null; const box = (s, k = 1) => { BOX = [s, k]; };
function zoom(cx, cy) { const x0 = Math.round(cl(cx - 54, 0, 108)), y0 = Math.round(cl(cy - 96, 0, 192)), o = buf.slice(); for (let y = 0; y < HH; y++) for (let x = 0; x < W; x++) buf[y * W + x] = o[(y0 + (y >> 1)) * W + x0 + (x >> 1)]; }
function drawBox(s, k = 1) { const L = s.split('\n'), h = 14 + L.length * 16; const y = 376 - h; rect(8, y, 200, h, 0); frame(10, y + 2, 196, h - 4, 15); let n = Math.floor(k); L.forEach((l, i) => { const q = l.slice(0, Math.max(0, n)); n -= l.length; txt(q, 20, y + 8 + i * 16, 8); }); }

/* ---------- 没做过的地图 ---------- */
const PROPS = [[-60, 't'], [-118, 'h'], [-196, 't'], [-236, 'f'], [-286, 't'], [-330, 'w'], [-392, 't'], [-430, 'f']], EDGE = -560;
function grass(x, y) { rect(x, y, 16, 16, 9); rect(x, y, 16, 4, 10); rect(x, y, 16, 1, 11); for (let i = 0; i < 5; i++) rect(x + i * 3 + 1, y + 4, 1, 1 + (i * 7 % 3), 10); px(x + 5, y + 10, 10); px(x + 11, y + 13, 1); }
const wire = (x, y, w, h, c = 2) => { for (let i = 0; i < w; i += 2) { px(x + i, y, c); px(x + i, y + h - 1, c); } for (let j = 0; j < h; j += 2) { px(x, y + j, c); px(x + w - 1, y + j, c); } };
function prop(k, x, y, on, pop) { const s = on ? 1 : 0; if (!on) { const [w, h] = { t: [38, 62], h: [54, 50], f: [30, 14], w: [34, 30] }[k]; wire(x - w / 2, y - h, w, h, 2); for (let i = 0; i < Math.min(w, h); i += 3) { px(x - w / 2 + i * w / Math.min(w, h), y - h + i * h / Math.min(w, h), 2); } return; } y -= pop;
  if (k === 't') { rect(x - 3, y - 26, 6, 26, 3); rect(x + 1, y - 26, 2, 26, 2); for (const [a, b, r, c] of [[0, -42, 17, 9], [-8, -34, 12, 9], [9, -34, 12, 9], [-3, -46, 13, 10], [-9, -37, 8, 10], [5, -37, 7, 10], [-6, -51, 5, 11]]) disc(x + a, y + b, r, c); }
  if (k === 'h') { rect(x - 22, y - 28, 44, 28, 8); rect(x + 12, y - 28, 10, 28, 15); for (let i = 0; i < 20; i++) rect(x - 28 + i, y - 30 - i, 56 - i * 2, 1, i % 4 === 3 ? 4 : 5); rect(x - 6, y - 18, 11, 18, 3); px(x + 2, y - 9, 7); rect(x - 18, y - 21, 9, 9, 7); rect(x - 14, y - 21, 1, 9, 3); rect(x - 18, y - 17, 9, 1, 3); rect(x + 10, y - 52, 7, 14, 14); }
  if (k === 'f') for (let i = 0; i < 5; i++) { const a = x - 13 + i * 6, h = 7 + (i * 5 % 4); rect(a, y - h, 1, h, 10); rect(a - 1, y - h - 2, 3, 3, [5, 7, 8, 5, 13][i]); px(a, y - h - 1, 7); }
  if (k === 'w') { rect(x - 14, y - 14, 28, 14, 14); rect(x - 14, y - 14, 28, 2, 15); rect(x - 11, y - 28, 2, 14, 3); rect(x + 9, y - 28, 2, 14, 3); for (let i = 0; i < 7; i++) rect(x - 17 + i, y - 29 - i, 34 - i * 2, 1, i % 2 ? 4 : 5); rect(x - 1, y - 24, 2, 7, 15); } }
function outside(cx, f, pen, t) { // pen：小橙块画到哪儿（世界坐标，越来越小）
  const S = (x) => Math.round(x - cx), R = Math.min(W, S(0)); if (R <= 0) return; rect(0, 0, R, HH, 0);
  for (let x = Math.floor(cx / 16) * 16; x < 0; x += 16) for (let y = 0; y < HH; y += 16) { const X = S(x); if (X < R) { px(X, y, 2); px(X + 8, y, 1); px(X, y + 8, 1); } if ((x / 16 + y / 16) % 7 === 0 && y < GY - 32) wire(X, y, 16, 16, 1); }
  // 作者忘在这儿的东西
  for (const [x, y, s] of [[-96, 70, '云，待画'], [-250, 120, '鸟，待画'], [-392, 64, '天，待画']]) { const w = glyphs(s).w; wire(S(x) - 8, y - 6, w + 16, 28, 2); txt(s, S(x), y, 14); }
  for (let i = 0; i < 16; i++) { const X = S(-190 + i * 7); rect(X, 176, 6, 6, i === 6 ? 0 : i); if (i === 6) wire(X, 176, 6, 6, 14); }
  for (let x = Math.floor(cx / 16) * 16; x < 0; x += 16) { if (x < EDGE) continue; const X = S(x), on = pen < x + 8, age = (x - pen) / 16; if (on) { const p = age < 1 ? 3 : 0; for (let j = 0; j < 6; j++) if (j === 0) { rect(X, GY, 16, 16, 9); grass(X, GY - p); } else { rect(X, GY + j * 16, 16, 16, j > 3 ? 1 : 9); if (H(x + j) > .5) rect(X + 4, GY + j * 16 + 5, 3, 2, j > 3 ? 2 : 1); } } else for (let j = 0; j < 6; j++) wire(X, GY + j * 16, 16, 16, 2); }
  for (const [x, k] of PROPS) { const d = x - pen; prop(k, S(x), GY, d > 0, d > 0 && d < 24 ? Math.sin(d / 24 * Math.PI) * 7 : 0); }
}
function sunset(t, r, sun) { // r：颜色从小橙块脚下往外漫开的半径
  const SK = [1, 2, 3, 4, 5, 7], ho = 246, sx = 84, sy = Math.round(sun), cx = 60, cy = GY - 6; for (let y = 0; y < HH; y++) for (let x = 0; x < W; x++) { const b = BY[(y & 3) * 4 + (x & 3)], d = Math.hypot(x - cx, y - cy); if (d + b * 30 > r) continue; let c;
    if (y < ho) { const v = Math.pow(y / ho, 1.15) * 5, i = Math.min(4, Math.floor(v)); c = v - i > b ? SK[i + 1] : SK[i]; const q = Math.hypot(x - sx, y - sy); if (q < 31) c = q < 25 - b * 4 ? 8 : 7; else if (q < 48 && (48 - q) / 34 > b) c = 7; }
    else { const v = (y - ho) / 90, m = Math.sin(y * 2.3 + t * 2.2) * 4, w = 9 + (y - ho) * .34, on = Math.abs(x - sx + m) < w * (.4 + .6 * H(y * 3 + Math.floor(t * 4))), st = (y - ho) % 5 < 2; c = v > b ? 2 : 3; if (!st && H(((x / 9) | 0) + y * 17 + Math.floor(t * 2)) > .8) c = 4; if (on && (y - ho) % 3 !== 2) c = y - ho < 26 ? 8 : 7; if (y === ho) c = 5; }
    buf[y * W + x] = c; }
  if (r > 300) { for (const [x, y, w, s] of [[24, 108, 64, 1.6], [126, 144, 74, 2.2], [40, 186, 46, 3]]) { const X = Math.round(((x + t * s) % 270) - 30); for (const [a, b, l] of [[0, 0, w], [8, -3, w * .6], [16, -6, w * .3], [6, 3, w * .7]]) rect(X + a, y + b, Math.round(l), 3, b < 0 ? 5 : 4); } } }
function star(x, y, t, k) { if (k <= 0) return; const l = Math.round((5 + (Math.floor(t * 3) % 2)) * k); rect(x, y - l, 1, l * 2 + 1, 8); rect(x - l, y, l * 2 + 1, 1, 8); rect(x - 1, y - 1, 3, 3, 8); }

/* ---------- 时间 ---------- */
const HITS = [2.5, 1.6, 1.0, .7, .5, .4, .33], F0 = 4.2, FS = HITS.reduce((a, b) => (a.push(a[a.length - 1] + b), a), [F0]);
const T = { fight: F0, ten: FS[7], stop: FS[7] + 2.4, go: FS[7] + 4.0, wall: FS[7] + 6.1, out: FS[7] + 7.7, cliff: FS[7] + 15.6, sun: FS[7] + 17.0, hero: FS[7] + 21.6, star: FS[7] + 24.8, save: FS[7] + 27.6, end: FS[7] + 30 };
function fight(t, f) { let i = 0; while (i < 6 && t >= FS[i + 1]) i++; const d = HITS[i], u = (t - FS[i]) / d, sh = u > .62 && u < .72 ? (f % 2 ? 2 : -2) : 0; level(sh, f); const run = cl(u / .52), hx = mix(-20, 96, run), hitn = u > .56; if (!hitn) he(136, GY, { spear: 1, lx: -1, bl: f % 31 === 0 }); else { const q = (u - .56) / .44; if (Math.floor(q * 9) % 2 === 0) he(136 + 26 * q, GY - 40 * Math.sin(Math.PI * Math.min(1, q * 1.2)) + 30 * q * q, { spear: 1, only: q < .25 ? 8 : -1, mo: 1, bl: 1 }); if (q < .5) { const n = Math.round(4 + q * 26); for (let k = 0; k < 8; k++) { const a = k / 8 * 6.283; rect(126 + Math.cos(a) * n, 278 + Math.sin(a) * n, 3, 3, k % 2 ? 7 : 8); } } } hero(hx + (hitn ? 8 : 0), GY, { walk: run < 1 ? t * (d < 1 ? 20 : 12) : -1, sl: hitn && u < .85 ? (u - .56) / .3 : -1 }); hud('第 ' + (9993 + i + (hitn ? 0 : 0)) + ' 次'); if (t < F0 + 5.4) box('同一个人，同一剑。', (t - F0 - .5) * 9); }
function ten(t, f) { const u = t - T.ten, y = u < .5 ? GY - 200 * (1 - (u / .5) ** 2) : GY; let cam = 0, hx = 136; const wk = t * 9;
  if (t >= T.go) hx = mix(136, 13, cl((t - T.go) / 2.1)); const bump = t > T.wall ? (t - T.wall) : 0; if (bump) { const p = [0, .45, .9]; hx = 13; for (const q of p) { const e = bump - q; if (e > 0 && e < .3) hx = 13 + Math.sin(e / .3 * Math.PI) * 7; if (e > 0 && e < .15) cam = -3; } }
  level(cam, f); if (cam) rect(0, 0, 3, HH, 0);
  if (t > T.stop) { rect(158, 262, 2, 38, 14); spr(['..k..', '.www.', 'wwwww', '.www.', '..w..'], 156, 257, { k: 8, w: 15 }); }
  const run = cl((u - 1.0) / 1.0), hr = mix(-20, 88, run), pas = t > T.go && hx < 118 && hx > 60, hop = pas ? Math.sin((118 - hx) / 58 * Math.PI) * 42 : 0;
  hero(hr, GY, { walk: run < 1 ? t * 12 : -1, face: t > T.go + 1.1 ? -1 : 1 }); if (t > T.stop + .3 && t < T.go + .9) { rect(hr - 6, 246, 14, 15, 8); txt('？', hr - 5, 246, 0); } if (t > T.go + 1.2 && t < T.wall + .4) { rect(hr - 6, 246, 14, 15, 8); txt('…', hr - 5, 246, 0); }
  he(hx, y, { spear: t < T.stop, walk: t > T.go && t < T.wall ? wk : -1, lx: t > T.go ? -1 : u > .9 && t < T.stop ? -1 : 0, ly: t > T.stop - .5 && t < T.stop + .5 ? 1 : 0, bl: Math.floor(t * 12) % 29 === 0, hop, mo: u > .6 && u < .9 ? 1 : 0 }); if (bump > .9 && bump < 1.3) for (let k = 0; k < 6; k++) rect(3 + (bump - .9) * 60 * H(k), 250 + k * 9 - (bump - .9) * 40 * H(k + 4), 3, 3, 15);
  hud('第 10000 次'); if (u > .6 && t < T.go - .1) box('第一万次，他把枪放下了。', (u - .6) * 12); }
function out(t, f) { const u = t - T.out, wk = Math.pow(cl(u / 7.6), .92), hx = mix(13, EDGE + 74, wk), cam = u < .5 ? mix(0, hx - 126, ss(0, .5, u) * .55) : mix((13 - 126) * .55, hx - 126, ss(.3, 1.6, u)), C = Math.max(EDGE - 44, Math.min(0, cam)), pen = Math.max(EDGE, hx - 16 - 62 * ss(.5, 1.5, u)), S = (x) => x - C, sn = t - T.sun, moving = wk < 1;
  outside(C, f, u < .5 ? 4 : pen, t); level(C, f);
  if (sn > 0) { const r = Math.pow(sn / 1.5, 1.6) * 420; const keep = buf.slice(); sunset(t, r, mix(176, 238, ss(1.5, 11, sn))); // 前景盖回去
    for (let y = GY - 70; y < HH; y++) for (let x = 0; x < W; x++) { const wx = x + C; if (wx >= EDGE && y >= GY) buf[y * W + x] = keep[y * W + x]; } for (const [x, k] of PROPS) if (S(x) < W + 30) prop(k, S(x), GY, true, 0); for (let i = 0; i < 6; i++) { rect(S(EDGE) - 2 + (i % 2) * 2, GY + 8 + i * 14, 5, 8, 9); } }
  star(150, 58, t, ss(0, .4, t - T.star));
  const sit = t > T.cliff + .1 && u > 7.7, up = t > T.star + .5, mb = Math.floor(t * 12) % 37 < 1; const hopM = moving ? Math.abs(Math.sin(t * 9)) * 9 : sn > -.7 && sn < 0 ? Math.sin((sn + .7) / .7 * Math.PI) * 34 : 0; const mx = sit && sn > .6 ? mix(S(EDGE) + 10, S(EDGE) + 14, 1) : S(pen) + 8;
  if (t > T.hero) { const q = cl((t - T.hero) / 1.5), x = mix(236, S(EDGE) + 82, q); hero(x, GY + (q >= 1 ? 0 : 0), { walk: q < 1 ? t * 12 : -1, sit: q >= 1, face: -1 }); if (q >= 1 && t < T.hero + 3) { rect(x + 3, GY - 46, 14, 15, 8); txt('…', x + 4, GY - 46, 0); } }
  he(sit ? S(EDGE) + 42 : S(hx), GY + (sit ? 1 : 0), { walk: moving && u > .3 ? t * 10 : -1, lx: -1, ly: up ? -1 : 0, bl: Math.floor(t * 12) % 41 === 0, sit, mo: sn > .8 ? 2 : 0, }); if (u > .5) me(mx, GY, { hop: hopM, bl: mb, st: moving && Math.floor(t * 12) % 2, lx: moving ? -1 : up ? 0 : 0 }); if (sn > -.7 && sn < 0) { }
  if (moving && u > .5) for (let i = 0; i < 5; i++) { const a = H(i + f) * 6.28, d = 4 + H(i * 3 + f) * 12; px(mx + Math.cos(a) * d, GY - 4 + Math.sin(a) * d * .6, [7, 8, 11, 13, 5][i]); }
  const h = ss(0, .6, u); if (h < 1) { const o = Math.round(24 * h); for (let y = 0; y < 22 - o; y++) for (let x = 0; x < W; x++) buf[y * W + x] = 0; if (o < 6) hud('第 10000 次'); }
  if (u > 1.0 && u < 3.8) box('左边，没有人做过地图。', (u - 1.0) * 11); if (u > 4.1 && u < 7.4) box('有个小东西跑在前面，\n现画。', (u - 4.1) * 11); if (sn > 2.0 && sn < 4.4) box('一共只有十六种颜色。', (sn - 2.0) * 10); if (t > T.hero + 1.9 && t < T.star + 1.6) box('够用了。', (t - T.hero - 1.9) * 7);
  if (t > T.save) { const s = '已存档', y = 122; rect(70, y - 6, 76, 28, 0); frame(72, y - 4, 72, 24, 8); if (Math.floor(t * 12) % 12 < 9 || t > T.save + 1.2) { txt(s, 108, y, 8, { al: .5 }); } } }
function title(t, f) { rect(0, 0, W, HH, 0); for (let i = 0; i < 60; i++) { const y = (H(i) * HH + t * (6 + 20 * H(i + 7))) % HH; px(H(i + 3) * W, y, [1, 2, 14][i % 3]); } const n = Math.floor((t - .3) * 9), a = '第 0008 号宇宙', b = '你是第三关的', c = '一个小兵。'; txt(a.slice(0, cl(n, 0, 20)), 108 - glyphs(a).w / 2, 132, 15); const m = Math.floor((t - 1.5) * 9); if (m > 0) txt(b.slice(0, m), 108 - glyphs(b, 2).w / 2, 162, 8, { k: 2 }); if (m > 6) txt(c.slice(0, m - 6), 108 - glyphs(c, 2).w / 2, 192, 8, { k: 2 }); if (t > 2.9) { if (f % 6 < 4) txt('▶', 72, 244, 7); he(108, 270, { spear: 1, bl: f % 20 < 2 }); } }

return { DUR: T.end, FPS: 12, FONTS: { P: '../fonts/FusionPixel12.woff2' }, T, FS,
  init() { [sc, sg] = [document.createElement('canvas')].map((c) => (c.width = W, c.height = HH, [c, c.getContext('2d')]))[0]; tc = document.createElement('canvas'); tc.width = 400; tc.height = 60; tg = tc.getContext('2d', { willReadFrequently: true }); im = sg.createImageData(W, HH); },
  draw(g, w, h, t) { const f = Math.round(t * 12); t = f / 12 + 1e-4; buf.fill(0); BOX = null; if (t < T.fight) title(t, f); else if (t < T.ten) fight(t, f); else if (t < T.out) ten(t, f); else out(t, f); if (t > T.stop - .5 && t < T.go + .2) zoom(122, 262); if (t > T.hero + 1.7 && t < T.star) zoom(90, 254); if (t > FS[0] + 1.25 && t < FS[1]) zoom(118, 262); if (BOX) drawBox(...BOX); if (t > T.end - .5) { const k = (t - T.end + .5) / .4; dith(0, 0, W, HH, -1, 0, k); } if (t > T.fight - .3 && t < T.fight) dith(0, 0, W, HH, -1, 0, (t - T.fight + .3) / .28);
    for (let i = 0; i < buf.length; i++) { const c = RGB[buf[i]], j = i * 4; im.data[j] = c[0]; im.data[j + 1] = c[1]; im.data[j + 2] = c[2]; im.data[j + 3] = 255; } sg.putImageData(im, 0, 0); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.imageSmoothingEnabled = false; g.drawImage(sc, 0, 0, w, h); g.fillStyle = 'rgba(0,0,0,.09)'; for (let y = 4; y < h; y += 5) g.fillRect(0, y, w, 1); } };
})();
