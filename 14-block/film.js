// 《借一晚》：同一批方块，从头用到尾。
import { T, Renderer, Blocks, hex } from './engine.js';
export const BPM = 92, BEAT = 60 / BPM, BAR = BEAT * 4, DUR = BAR * 19, FPS = 30;
const S = 0.5, cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const bar = (b, q = 0) => b * BAR + q * BEAT, out3 = (x) => 1 - (1 - x) ** 3, io = (x) => (x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2);
const land = (x) => (x >= 1 ? 1 : 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2);          // 冲过一点点再落稳
let seed = 7; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const h3 = (x, y, z) => { let n = (x * 374761393 + y * 668265263 + z * 1440662683) | 0; n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; };
const pick = (a, x, y, z) => a[Math.floor(h3(x, y, z) * a.length)];

/* ---------- 四个地方，都用一格一格的方块搭 ---------- */
class Place {
  constructor() { this.m = new Map(); }
  put(x, y, z, c, g = 0, gl = 0.25) { this.m.set(x + ',' + y + ',' + z, { x, y, z, c, g, gl }); }
  cut(x, y, z) { this.m.delete(x + ',' + y + ',' + z); }
  box(x0, x1, y0, y1, z0, z1, f, g = 0, gl) { for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) for (let z = z0; z <= z1; z++) { const c = typeof f === 'function' ? f(x, y, z) : f; if (c) this.put(x, y, z, c, g, gl); } }
  shell(x0, x1, y0, y1, z0, z1, f, g = 0) { this.box(x0, x1, y0, y1, z0, z1, (x, y, z) => (x === x0 || x === x1 || y === y0 || y === y1 || z === z0 || z === z1) ? (typeof f === 'function' ? f(x, y, z) : f) : null, g); }
  list() { // 藏在里面、一面都露不出来的，留着也看不见：不要
    const k = (x, y, z) => this.m.has(x + ',' + y + ',' + z); return [...this.m.values()].filter((b) => !(k(b.x + 1, b.y, b.z) && k(b.x - 1, b.y, b.z) && k(b.x, b.y + 1, b.z) && k(b.x, b.y - 1, b.z) && k(b.x, b.y, b.z + 1) && k(b.x, b.y, b.z - 1)));
  }
}
const HOLE = [11, 16, -15];                                     // 小橙块原来住在墙上这儿，占三格见方
function factory() {
  const p = new Place(), BR = ['#8c4a3a', '#96513f', '#7f4234', '#a05a45', '#8a4638'], CO = ['#74777d', '#7b7e84', '#6d7076', '#80838a'], ST = '#3d4a57';
  p.box(-23, 23, 0, 3, -15, 13, (x, y, z) => (y === 3 && z >= 11 ? ((x + z) % 4 + 4) % 4 < 2 ? '#e2b23a' : '#2c2e33' : pick(CO, x, y, z)));
  const win = (a, y) => y >= 11 && y <= 21 && [[-19, -13], [-9, -3], [3, 9], [13, 19]].some(([l, r]) => a >= l && a <= r);
  p.box(-23, 23, 4, 27, -15, -15, (x, y, z) => (win(x, y) ? null : y < 6 ? '#565b63' : (y === 10 || y === 22) && [[-20, -12], [-10, -2], [2, 10], [12, 20]].some(([l, r]) => x >= l && x <= r) ? '#c9b89a' : pick(BR, x, y >> 1, z + (y & 1))));
  for (const [l, r] of [[-19, -13], [-9, -3], [3, 9], [13, 19]]) for (let x = l; x <= r; x++) for (let y = 11; y <= 21; y++) { const f = (x - l) % 3 === 0 || (y - 11) % 5 === 0; p.put(x, y, -15, f ? ST : '#6fa3c8', f ? 0 : 0.0, f ? 0.2 : 1.2); }
  for (let a = -1; a <= 1; a++) for (let c = -1; c <= 1; c++) p.cut(HOLE[0] + a, HOLE[1] + c, HOLE[2]);
  p.box(-23, 23, 4, 27, -16, -16, (x, y) => (Math.abs(x - HOLE[0]) < 2 && Math.abs(y - HOLE[1]) < 2 ? null : '#2c343e'));
  for (const s of [-1, 1]) for (let z = -14; z <= 13; z++) { const top = Math.round(27 - Math.max(0, z + 6) * 1.25); for (let y = 4; y <= Math.max(4, top); y++) p.put(s * 23, y, z, y < 6 ? '#565b63' : y === top ? '#c9b89a' : pick(BR, z, y >> 1, s + (y & 1))); }
  for (let x = -24; x <= 24; x++) for (let z = -16; z <= -7; z++) { const y = 28 + Math.floor((((x + 24) % 16) / 16) * 7); p.put(x, y, z, z === -7 ? '#5b6672' : pick(['#48535f', '#515c69', '#434d58'], x, y, z)); if (z === -7) for (let k = 28; k < y; k++) p.put(x, k, z, (x + 24) % 16 > 3 && k > 28 && (x % 3) ? '#7fb0cf' : '#5b6672', 0, 1); if ((x + 24) % 16 === 15) for (let k = 28; k < y; k++) p.put(x, k, z, '#8aa3b5', 0, 1); }
  p.shell(14, 19, 28, 47, -15, -10, (x, y) => (y > 43 ? '#d9d4c8' : y > 39 ? '#b8453a' : pick(BR, x, y, 1)));
  // 屋里：传送带、纸箱、管子、油桶、架子
  p.box(9, 21, 4, 5, 0, 6, '#3a4048'); p.box(8, 22, 6, 6, 0, 6, (x) => (x % 2 ? '#24272c' : '#2d3137')); for (const x of [9, 14, 20]) p.box(x, x, 6, 7, 7, 7, '#e2b23a');
  p.shell(10, 13, 7, 10, 1, 4, (x, y, z) => (x === 11 || x === 12 ? '#d8b483' : '#c2966a')); p.shell(16, 20, 7, 11, 1, 5, (x) => (x === 18 ? '#d8b483' : '#b98b5f')); p.shell(16, 18, 12, 14, 1, 3, '#c79f72');
  p.box(-22, 22, 24, 25, -13, -12, '#3f8f8a'); p.box(-21, -20, 4, 24, -13, -12, '#3f8f8a'); p.box(-1, 0, 4, 24, -13, -12, '#4a9d97'); for (const y of [9, 17]) { p.box(-22, -19, y, y, -14, -11, '#d9853b'); p.box(-2, 1, y, y, -14, -11, '#d9853b'); }
  p.box(-21, -11, 4, 17, 3, 6, (x, y) => (x === -21 || x === -11 || y % 5 === 3 ? '#4d5966' : null)); for (const [x, y, w, h, c] of [[-19, 4, 3, 3, '#c79f72'], [-15, 4, 2, 2, '#6b8f5e'], [-19, 9, 2, 2, '#b8453a'], [-16, 9, 3, 3, '#d8b483'], [-18, 14, 4, 2, '#c2966a'], [-13, 14, 1, 3, '#4f7fb0']]) p.shell(x, x + w, y, y + h, 3, 6, c);
  for (const [x, z, c] of [[-19, -6, '#4f7fb0'], [-14, -8, '#c2483b'], [19, -7, '#4f7fb0']]) for (let y = 4; y <= 9; y++) for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) if (Math.abs(a) + Math.abs(b) < 4) p.put(x + a, y, z + b, y === 6 || y === 9 ? '#2f343a' : c, 0, 0.8);
  p.box(-6, -6, 26, 27, -2, -2, '#333'); return p;
}
function train() {
  const p = new Place(), R = ['#b9392f', '#c24236', '#b03329'], CR = ['#f1e3c4', '#eddcb9', '#f5e9ce'];
  for (const cx of [-31, 0, 31]) {
    const a = cx - 14, b = cx + 14;
    p.box(a, b, 1, 3, -8, 8, (x, y, z) => (y === 3 ? pick(['#a9764a', '#b38052', '#9f6d43'], x, 0, z) : y === 2 ? '#d9a441' : pick(R, x, y, z)));
    p.box(a, b, 4, 9, -8, -8, (x, y) => (y === 9 ? '#d9a441' : pick(R, x, y, 2))); for (const x of [a, b]) p.box(x, x, 4, 9, -8, 8, (q, y, z) => (Math.abs(z) < 3 ? null : y === 9 ? '#d9a441' : pick(R, z, y, 3)));
    for (const x of [a, a + 9, b - 9, b]) p.box(x, x, 10, 23, -8, -8, pick(CR, x, 1, 1)); for (const x of [a, b]) p.box(x, x, 10, 23, 8, 8, '#f1e3c4'); p.box(a, b, 22, 23, -8, -8, (x, y) => pick(CR, x, y, 1));
    for (let z = -10; z <= 10; z++) { const y = 24 + Math.round(3.2 * Math.cos((z / 10) * 1.45)); p.box(a - 1, b + 1, y, y, z, z, (x) => (x === a - 1 || x === b + 1 || Math.abs(z) === 10 ? '#d9a441' : pick(['#3f7f7a', '#458882', '#397570'], x, y, z))); }
    p.box(cx - 2, cx + 2, 28, 28, -3, 3, '#316662');
    if (cx) { p.box(a + 3, a + 8, 4, 6, -6, -3, '#3f7f7a'); p.box(b - 8, b - 3, 4, 6, -6, -3, '#3f7f7a'); p.box(a + 3, a + 8, 7, 10, -7, -7, '#458882'); p.box(b - 8, b - 3, 7, 10, -7, -7, '#458882'); }
    for (const x of [a + 3, a + 7, b - 7, b - 3]) for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) if (Math.abs(i) + Math.abs(j) < 4) p.put(x + i, 0 + (j + 2 > 0 ? 0 : 0), 9, '#3b3f46');
    p.box(b + 1, b + 2, 1, 2, -1, 1, '#3b3f46');
  }
  return p;
}
function isles() { const p = new Place();
  for (const [x, z, r, h] of [[-46, -70, 13, 15], [38, -84, 18, 22], [74, -60, 8, 8]]) for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) { const d = Math.hypot(a, b) / r, y = Math.round(h * (1 - d ** 1.6) + h3(a, 1, b) * 1.4); if (d < 1 && y >= 0) for (let k = Math.max(0, y - 2); k <= y; k++) p.put(x + a, k, z + b, k < 2 ? '#e8cf9a' : pick(['#4f8a5c', '#5a9866', '#457c52'], a, k, b)); }
  p.box(-49, -48, 15, 25, -70, -69, '#f4efe4'); p.box(-50, -47, 26, 27, -71, -68, '#c24236'); p.box(-49, -48, 28, 29, -70, -69, '#ffd98a', 6);
  for (let a = -11; a <= 11; a++) for (let b = -11; b <= 11; b++) if (Math.hypot(a, b) < 11.2) p.put(14 + a, 47 + b, -120, pick(['#ffb877', '#ffad68', '#ffc288'], a, b, 1), 1.5);
  for (const [x, y, z, w] of [[-12, 34, -100, 14], [38, 52, -108, 17], [-26, 60, -104, 13], [62, 36, -100, 14], [16, 68, -112, 12]]) for (let a = -w; a <= w; a++) for (let b = 0; b <= 7; b++) for (let c = -2; c <= 2; c++) { const f = Math.hypot(a / w, c / 3.2), t = 7 * (1 - f * f) * (0.45 + 0.55 * h3((a + 40) >> 2, x, 3)); if (f < 1 && b <= t) p.put(x + a, y + b, z + c, b < 2 ? '#f2b9a6' : '#fff0e4', 0.12, 0.2); }
  return p; }
function berry(p, x, y, z, r, up = true) { for (let a = -r; a <= r; a++) for (let c = -r; c <= r; c++) for (let b = 0; b <= r * 2; b++) { const w = r * (1.05 - 0.75 * (b / (r * 2)) ** 1.8); if (Math.hypot(a, c) <= w) p.put(x + a, y + b, z + c, h3(a, b, c + 9) < 0.10 ? '#ffd9a0' : pick(['#d9283a', '#e23344', '#cf2033'], a, b, c), 0, 1.1); } if (up) for (const [a, c] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) p.put(x + a, y + r * 2 + 1, z + c, '#5aa04a'); }
function cake() {
  const p = new Place(), W = ['#fff6ea', '#fffaf2', '#fdf0e0'], SP = ['#efc27a', '#e8b76c', '#f3ca86'];
  const tier = (cx, cz, r, y0, y1, k) => { for (let a = -r; a <= r; a++) for (let c = -r; c <= r; c++) { const d = Math.hypot(a, c); if (d > r + 0.3) continue; const edge = d > r - 1.2, drip = 1 + Math.floor(h3(Math.round(Math.atan2(c, a) * r / 1.6), 4, k) * 4.4); for (let y = y0; y <= y1; y++) if (edge || y === y1) { const v = y1 - y, f = (y - y0) / (y1 - y0 + 1); p.put(cx + a, y, cz + c, v < drip + (y1 - y0 > 6 ? 1 : 0) ? pick(W, a, y, c) : f > 0.42 && f < 0.62 ? '#e4566a' : pick(SP, a, y, c), 0, 0.5); } } };
  for (let a = -29; a <= 29; a++) for (let c = -21; c <= 21; c++) { const d = Math.hypot(a / 29, c / 21); if (d <= 1) p.put(a, 0, c - 1, d > 0.93 ? '#e0a84a' : '#f7f4f0', 0, 1.4); }
  for (let a = -23; a <= 23; a++) for (let c = -15; c <= 15; c++) { const d = Math.hypot(a / 23, c / 15); if (d > 1.01) continue; const e = d > 0.93; for (let y = 1; y <= 3; y++) if (e || y === 3) p.put(a, y, c, y === 3 ? pick(W, a, y, c) : y === 2 && h3(Math.round(Math.atan2(c, a) * 9), 1, 1) < 0.45 ? '#fff6ea' : y === 2 ? '#e4566a' : pick(SP, a, y, c), 0, 0.5); }
  tier(0, -9, 13, 4, 12, 2); tier(0, -10, 8, 13, 20, 3);
  for (let i = 0; i < 11; i++) { const a = Math.PI * (1.04 + i * 0.092) , r = 11; berry(p, Math.round(Math.cos(a) * r), 13, Math.round(-9 + Math.sin(a) * r), 1, false); }
  for (const x of [-10, -5, 5, 10]) berry(p, x, 13, Math.round(-9 + Math.sqrt(121 - x * x)), 2);
  for (const [x, z] of [[-19, 3], [-15, 9], [15, 9], [19, 3], [-20, -4], [20, -4]]) berry(p, x, 4, z, 2 + (Math.abs(x) === 15 ? 1 : 0));
  // 两支蜡烛，一支一个“2”
  const two = ['11110', '00011', '00011', '01110', '11000', '11000', '11111']; for (const o of [-6, 1]) two.forEach((r, j) => [...r].forEach((q, i) => { if (q === '1') for (const z of [-10, -11]) p.put(o + i, 27 - j, z, (i + j) % 3 ? '#c4233c' : '#fff2f4', 0, 0.8); })); for (const o of [-4, 3]) { p.put(o, 28, -10, '#444'); p.box(o - 1, o + 1, 29, 30, -11, -10, '#ffb13d', 9); p.box(o, o, 31, 32, -10, -10, '#ffe39a', 12); }
  // 叉子
  p.box(27, 28, 1, 1, -2, 17, '#cfd3da', 0, 2); p.box(25, 30, 1, 1, -4, -3, '#cfd3da', 0, 2); for (const x of [25, 27, 28, 30]) p.box(x, x, 1, 1, -10, -5, '#cfd3da', 0, 2);
  return p;
}
function home() {
  const p = new Place(), SN = ['#eef3fb', '#f6f9ff', '#e6edf8'], WD = ['#9a6a45', '#a5734c', '#8e6040'];
  for (let a = -27; a <= 27; a++) for (let c = -20; c <= 17; c++) { const d = Math.hypot(a / 27, (c + 1) / 18.5) + (h3(a >> 2, 2, c >> 2) - 0.5) * 0.10; if (d > 1) continue; const y = d > 0.95 ? 1 : d > 0.89 ? 2 : 3; for (let k = 0; k <= y; k++) if (k === y || d > 0.86) p.put(a, k, c, k === y ? pick(SN, a, k, c) : pick(['#7d5a44', '#86624b'], a, k, c), 0, 0.5); }
  const X0 = -21, X1 = 1, Z0 = -17, Z1 = -7; p.shell(X0, X1, 4, 15, Z0, Z1, (x, y, z) => (y === 4 ? '#7b7f88' : (x === X0 || x === X1) && (z === Z0 || z === Z1) ? '#6d4a31' : pick(WD, 0, y, x >> 3)));
  for (let k = 0; k <= 8; k++) { const y = 16 + k, z = 7 - k; for (let x = X0 - 1; x <= X1 + 1; x++) for (const c of [Z0 + 5 - z, Z1 - 5 + z]) { p.put(x, y, c, '#8d3f36'); p.put(x, y + 1, c, pick(SN, x, y, c), 0, 0.5); } if (k < 7) for (const x of [X0, X1]) p.box(x, x, y, y, Z0 + 6 - z, Z1 - 6 + z, pick(WD, x, y, 1)); }
  const lit = (x0, x1, y0, y1) => { p.box(x0 - 1, x1 + 1, y0 - 1, y1 + 1, Z1, Z1, '#f1e6d0'); p.box(x0, x1, y0, y1, Z1, Z1, (x, y) => (x === (x0 + x1) >> 1 || y === y0 + 2 ? '#7a5234' : '#ffc36b'), 0); for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) if (!(x === (x0 + x1) >> 1 || y === y0 + 2)) p.put(x, y, Z1, '#ffb85c', 3.2); p.box(x0 - 1, x1 + 1, y0 - 2, y0 - 2, Z1 + 1, Z1 + 1, '#f6f9ff'); };
  lit(-19, -15, 8, 12); lit(-5, -1, 8, 12); p.box(-12, -8, 4, 12, Z1, Z1, (x, y) => (x === -12 || x === -8 || y === 12 ? '#f1e6d0' : '#3f7f7a')); p.put(-9, 8, Z1 + 1, '#e2b23a', 1); for (const [a, b] of [[-11, 10], [-10, 11], [-9, 10], [-10, 9]]) p.put(a, b, Z1 + 1, '#3f8a4c'); p.put(-10, 9, Z1 + 1, '#d9283a');
  p.shell(-18, -15, 18, 28, -14, -11, (x, y) => (y === 28 ? '#f6f9ff' : pick(['#7b7f88', '#868a93', '#70747d'], x, y, 0)));
  for (const [tx, tz, n, big] of [[14, -9, 7, 1], [23, -3, 4, 0], [7, -16, 5, 0]]) { p.box(tx, tx + 0, 4, 6, tz, tz, '#6d4a31'); for (let k = 0; k < n; k++) for (let q = 0; q < 3; q++) { const r = (n - k) * 0.95 - q * 0.9 + 0.7, y = 6 + k * 3 + q; for (let a = -8; a <= 8; a++) for (let c = -8; c <= 8; c++) { const d = Math.hypot(a, c); if (d <= r && (d > r - 1.7 || q === 2)) p.put(tx + a, y, tz + c, q === 2 && d > r - 1.1 && h3(a, y, c) < 0.75 ? pick(SN, a, y, c) : pick(['#2f6b4a', '#357552', '#2a6143'], a, y, c), 0, 0.3); if (big && q === 0 && d <= r && d > r - 0.9 && h3(a, y, c + 3) < 0.30) p.put(tx + a, y, tz + c, pick(['#ffcf5a', '#ff7d5a', '#7fd0ff', '#ffcf5a'], a, y, c), 4); } } if (big) { p.box(tx - 1, tx + 1, 6 + n * 3 + 1, 6 + n * 3 + 1, tz, tz, '#ffd45a', 6); p.box(tx, tx, 6 + n * 3, 6 + n * 3 + 2, tz, tz, '#ffe08a', 6); } }
  for (let x = -25; x <= 25; x += 5) if (x > 9) { p.box(x, x, 4, 7, 12 - Math.abs(x) % 2, 12 - Math.abs(x) % 2, '#8e6040'); p.put(x, 8, 12 - Math.abs(x) % 2, '#f6f9ff'); } p.box(10, 25, 6, 6, 12, 12, '#a5734c');
  p.box(18, 18, 4, 15, 5, 5, '#3b3f46'); p.box(17, 19, 16, 16, 4, 6, '#3b3f46'); p.box(17, 19, 17, 19, 4, 6, '#ffc36b', 6); p.box(17, 19, 20, 20, 4, 6, '#3b3f46'); p.box(17, 19, 21, 21, 4, 6, '#f6f9ff');
  p.shell(9, 12, 4, 6, -3, -1, (x) => (x === 10 ? '#ffe9b0' : '#c2483b')); p.shell(10, 11, 7, 8, -3, -2, '#4f7fb0'); return p;
}

/* ---------- 小号方块：人、狗、桌子、小橙块 ---------- */
class Part {
  constructor(R, parent, u, px = 0, py = 0, pz = 0) { this.o = new T.Object3D(); this.o.position.set(px, py, pz); parent.add(this.o); this.R = R; this.u = u; this.v = []; }
  box(x0, x1, y0, y1, z0, z1, c, g = 0, gl = 0.25) { for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) for (let z = z0; z <= z1; z++) { const q = typeof c === 'function' ? c(x, y, z) : c; if (q) { const k = this.v.findIndex((e) => e[0] === x && e[1] === y && e[2] === z); if (k >= 0) this.v.splice(k, 1); this.v.push([x, y, z, q, g, gl]); } } return this; }
  cut(x0, x1, y0, y1, z0, z1) { this.v = this.v.filter((e) => !(e[0] >= x0 && e[0] <= x1 && e[1] >= y0 && e[1] <= y1 && e[2] >= z0 && e[2] <= z1)); return this; }
  done() { const has = new Set(this.v.map((e) => e[0] + ',' + e[1] + ',' + e[2])), k = (x, y, z) => has.has(x + ',' + y + ',' + z), v = this.v.filter(([x, y, z]) => !(k(x + 1, y, z) && k(x - 1, y, z) && k(x, y + 1, z) && k(x, y - 1, z) && k(x, y, z + 1) && k(x, y, z - 1))); const b = this.b = new Blocks(this.R, v.length), u = this.u; v.forEach(([x, y, z, c, g, gl], i) => { b.set(i, x * u, y * u, z * u, u * 1.035); b.color(i, ...hex(c), g, gl); }); b.push(); this.o.add(b.mesh); return this; }
}
const DY = 2;                                                   // 地台高两格，桌椅和人都站在上面
function props(R, root) {
  const q = 0.22, P = {}, SK = '#f3c9a5', SK2 = '#e9b78f', HR = ['#54402f', '#5c4735', '#4a3829', '#665040'], JK = ['#34506f', '#3a587a', '#2f4966'], hair = (x, y, z) => pick(HR, x, y, z), jk = (x, y, z) => pick(JK, x, y, z);
  P.desk = new Part(R, root, 0.25, 0, DY, 2.3); P.desk.box(-14, 14, 9, 9, -5, 5, (x, y, z) => pick(['#b9824f', '#c08a56', '#b17a48'], x >> 2, y, z)).box(-14, 14, 8, 8, -5, 5, '#8d5f38'); P.desk.box(-13, -6, 0, 7, -4, 4, (x, y, z) => (z === 4 && (y === 4 || y === 0) ? '#7a5230' : '#a26f43')); P.desk.box(12, 13, 0, 7, -4, 4, '#8d5f38'); P.desk.box(-10, -9, 6, 6, 5, 5, '#e2b23a', 0, 2).box(-10, -9, 2, 2, 5, 5, '#e2b23a', 0, 2);
  P.desk.box(8, 11, 10, 10, 0, 3, '#fdf6e6').box(8, 11, 10, 10, -3, -1, '#dfe8f2').box(9, 9, 11, 11, 1, 2, '#c2483b').done();
  P.mug = new Part(R, root, 0.16, 3.0, DY + 2.62, 3.1); P.mug.box(-2, 2, 0, 4, -2, 2, (x, y, z) => (Math.abs(x) === 2 && Math.abs(z) === 2 ? null : y === 4 && Math.abs(x) < 2 && Math.abs(z) < 2 ? '#5b3a26' : y === 2 ? '#d97757' : '#f7f0e2')).box(3, 3, 1, 3, 0, 0, '#f7f0e2').done();
  P.stool = new Part(R, root, 0.25, 0, DY, 0); P.stool.box(-4, 4, 5, 5, -4, 3, '#59636f').box(-4, 4, 6, 14, -5, -5, '#66717e').box(-1, 1, 0, 4, -1, 1, '#3b434c').box(-4, 4, 0, 0, -1, 1, '#3b434c').done();
  // 台灯
  P.lamp = new Part(R, root, 0.2, -2.7, DY + 2.55, 1.7); P.lamp.box(-2, 2, 0, 0, -2, 2, '#2f5d57').box(0, 0, 1, 9, 0, 0, '#3f7f7a').box(1, 3, 10, 10, 0, 0, '#3f7f7a').done(); P.shade = new Part(R, P.lamp.o, 0.2, 0.7, 1.9, 0); P.shade.box(-3, 3, 0, 2, -3, 3, (x, y, z) => (Math.max(Math.abs(x), Math.abs(z)) === 3 - y ? '#4a9d97' : null)).box(-1, 1, 3, 3, -1, 1, '#3f7f7a').box(-1, 1, 0, 0, -1, 1, '#ffe6b0', 5).done();
  // 他
  const me = P.me = new T.Object3D(); root.add(me); me.position.set(0, DY + 1.55, 0.1);
  P.body = new Part(R, me, q, 0, 0, 0); P.body.box(-4, 4, 0, 8, -2, 2, (x, y, z) => (Math.abs(x) === 4 && Math.abs(z) === 2 ? null : y === 3 ? '#e9e2c0' : z === 2 && x === 0 ? '#d8dde2' : y === 8 && Math.abs(x) < 2 ? '#f4f0e8' : jk(x, y, z))).box(2, 3, 5, 6, 2, 2, '#d97757').done();
  P.legs = new Part(R, me, q, 0, 0, 0); for (const s of [-1, 1]) P.legs.box(s > 0 ? 1 : -4, s > 0 ? 4 : -1, -2, 0, -1, 6, '#3a3f4a').box(s > 0 ? 1 : -4, s > 0 ? 4 : -1, -6, -3, 4, 6, '#3a3f4a').box(s > 0 ? 1 : -4, s > 0 ? 4 : -1, -7, -7, 4, 8, '#f1efe8'); P.legs.done();
  const hd = P.head = new Part(R, P.body.o, q, 0, 8.6 * q, 0); // 脖子在原点。微分碎盖、大方框眼镜
  hd.box(-5, 5, 0, 11, -4, 4, (x, y, z) => ((Math.abs(x) === 5 && (Math.abs(z) === 4 || y === 0)) || (y === 0 && Math.abs(z) === 4) ? null : (x === 5 || x === -5) && z === 0 && y > 1 && y < 5 ? SK2 : SK));
  hd.box(-6, 6, 9, 13, -5, 5, (x, y, z) => { const e = Math.max(Math.abs(x) / 6, Math.abs(z) / 5); if (y === 13) return e < 0.72 ? hair(x, y, z) : null; if (Math.abs(x) === 6 && Math.abs(z) === 5) return null; return hair(x, y, z); });
  hd.box(-6, 6, 4, 8, -5, 1, (x, y, z) => (z <= -4 || (Math.abs(x) === 6 && z < 1 - (7 - y)) || (Math.abs(x) === 5 && z < -1) ? (y < 5 && h3(x, y, z) < 0.35 ? null : hair(x, y, z)) : null)); hd.box(-5, 5, 1, 3, -5, -4, (x, y) => (y === 1 && Math.abs(x) > 3 ? null : hair(x, y, 1)));
  const fr = { '-6': 6, '-5': 7, '-4': 8, '-3': 8, '-2': 7, '-1': 9, 0: 8, 1: 9, 2: 8, 3: 7, 4: 8, 5: 7, 6: 6 }; for (const x in fr) hd.box(+x, +x, fr[x], 10, 5, 5, hair); for (const [x, z] of [[-3, 1], [2, -2], [4, 2], [-1, -3], [0, 3]]) hd.box(x, x + 1, 14, 14, z, z, hair);
  for (const s of [-1, 1]) for (let a = 0; a < 5; a++) for (let b = 0; b < 5; b++) if (a === 0 || a === 4 || b === 0 || b === 4) hd.box(s * (1 + a), s * (1 + a), 2 + b, 2 + b, 5, 5, '#23262e', 0, 1.5); hd.box(0, 0, 5, 5, 5, 5, '#23262e'); for (const s of [-1, 1]) hd.box(s * 5, s * 5, 4, 4, 1, 4, '#17181c');
  hd.box(-5, -4, 2, 2, 4, 4, '#f0a995').box(4, 5, 2, 2, 4, 4, '#f0a995').done();
  P.eyeO = new Part(R, hd.o, q, 0, 0, 0.02); for (const s of [-1, 1]) P.eyeO.box(s > 0 ? 2 : -3, s > 0 ? 3 : -2, 3, 4, 4, 4, (x, y) => (y === 4 && x === (s > 0 ? 3 : -2) ? '#ffffff' : '#241c1c'), 0, 1); P.eyeO.done();
  P.eyeC = new Part(R, hd.o, q, 0, 0, 0.02); for (const s of [-1, 1]) P.eyeC.box(s > 0 ? 2 : -4, s > 0 ? 4 : -2, 4, 4, 4, 4, '#3a2422'); P.eyeC.done(); P.mouth = new Part(R, hd.o, q, 0, 0, 0.02); P.mouth.box(0, 0, 1, 1, 4, 4, '#b5705a').done();
  P.smile = new Part(R, hd.o, q, 0, 0, 0.03); P.smile.box(-1, 1, 0, 0, 3, 3, '#b0604c').box(-2, -2, 1, 1, 4, 4, '#b0604c').box(2, 2, 1, 1, 4, 4, '#b0604c').done();
  P.arms = [-1, 1].map((s) => { const a = new Part(R, P.body.o, q, s * 5.4 * q, 7 * q, 0); a.box(-1, 1, -5, 1, -1, 1, (x, y, z) => (y === 1 && Math.abs(x) === 1 ? null : jk(x, y, z))).done(); const f = new Part(R, a.o, q, 0, -5 * q, 0); f.box(-1, 1, -5, 0, -1, 1, (x, y, z) => (y === -4 ? '#e9e2c0' : y < -4 ? SK : jk(x, y, z))).box(-1, 1, -6, -6, -1, 1, SK).done(); return { a: a.o, f: f.o }; });
  P.hat = new Part(R, hd.o, q, 0.4, 13.6 * q, 0); P.hat.box(-3, 3, 0, 6, -3, 3, (x, y, z) => { const r = 3 - y * 0.5; return Math.max(Math.abs(x), Math.abs(z)) <= r && Math.max(Math.abs(x), Math.abs(z)) > r - 1.2 ? (y % 2 ? '#ffd45a' : '#e4566a') : null; }).box(0, 0, 6, 7, 0, 0, '#fff').done();
  // 小橙块：四条腿，两点小闪光
  const cb = P.cube = new T.Object3D(); root.add(cb); const u = 0.2; P.cb = new Part(R, cb, u, 0, 0, 0); P.cb.box(-5, 5, 2, 8, -3, 3, (x, y, z) => ([Math.abs(x) === 5, Math.abs(z) === 3, y === 2 || y === 8].filter(Boolean).length === 3 ? null : pick(['#d97757', '#de7e5e', '#d47150'], x, y, z)), 0.10, 0.5).box(-6, -6, 4, 5, -1, 1, '#d97757', 0.1).box(6, 6, 4, 5, -1, 1, '#d97757', 0.1).done();
  P.cl = [-4, -2, 2, 4].map((x) => { const l = new Part(R, cb, u, x * u, 2 * u, 0); l.box(0, 0, -2, -1, -1, 1, '#c9684a', 0.05).done(); return l.o; });
  P.ce = new Part(R, P.cb.o, u, 0, 5 * u, 0.05); for (const s of [-1, 1]) P.ce.box(s > 0 ? 2 : -3, s > 0 ? 3 : -2, -1, 1, 3, 3, (x, y) => (y === 1 && x === (s > 0 ? 3 : -2) ? '#ffffff' : '#1b1412'), 0, 1.5); P.ce.done(); P.ck = new Part(R, P.ce.o, u, 0, 0, 0.012); for (const s of [-1, 1]) P.ck.box(s > 0 ? 3 : -2, s > 0 ? 3 : -2, 1, 1, 3, 3, '#ffffff', 1.3); P.ck.done(); P.cs = new Part(R, P.cb.o, u, 0, 5 * u, 0.05); for (const s of [-1, 1]) P.cs.box(s > 0 ? 2 : -3, s > 0 ? 3 : -2, 0, 0, 3, 3, '#3a1d14'); P.cs.done();
  P.chat = new Part(R, P.cb.o, 0.17, 0, 9 * u, 0); P.chat.box(-3, 3, 0, 5, -3, 3, (x, y, z) => { const r = 3 - y * 0.55; return Math.max(Math.abs(x), Math.abs(z)) <= r && Math.max(Math.abs(x), Math.abs(z)) > r - 1.2 ? (y % 2 ? '#7fd0ff' : '#ffd45a') : null; }).box(0, 0, 5, 6, 0, 0, '#fff').done();
  // 狗：蜷着睡
  const dg = P.dog = new T.Object3D(); root.add(dg); P.d = new Part(R, dg, 0.2); const OR = ['#e08a3e', '#e79548', '#d98036']; P.d.box(-7, 6, 0, 5, -4, 4, (x, y, z) => { const e = Math.hypot(x / 7.3, (y - 1) / 5, z / 4.6); return e <= 1 ? (y < 1 || (x > 3 && y < 3) ? '#fff1d8' : pick(OR, x, y, z)) : null; }).box(5, 10, 0, 5, 0, 5, (x, y, z) => ((x === 10 || x === 5) && (y === 5 || z === 5) ? null : z === 5 && (x === 7 || x === 8) ? '#fff1d8' : y < 2 ? '#fff1d8' : pick(OR, x, y, z))).box(7, 8, 1, 1, 6, 6, '#2b2321').box(4, 4, 1, 5, 2, 4, '#b5652a').box(11, 11, 1, 5, 2, 4, '#b5652a').box(6, 6, 3, 3, 5, 5, '#2b2321').box(9, 9, 3, 3, 5, 5, '#2b2321').box(-9, -6, 1, 2, 2, 5, '#fff1d8').done();
  return P;
}

/* ---------- 字：也是方块，一个一个落下来 ---------- */
const GH = 22;
function glyph(txt) { const c = new OffscreenCanvas(GH + 4, GH + 6), g = c.getContext('2d', { willReadFrequently: true }); g.font = `${GH}px hv`; g.textBaseline = 'alphabetic'; g.fillStyle = '#fff'; g.fillText(txt, 1, GH - 1); const d = g.getImageData(0, 0, c.width, c.height).data, out = []; for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) if (d[(y * c.width + x) * 4 + 3] > 120) out.push([x, y]); return out; }
// txt、从第几拍开始、第几拍走、中心、格子大小、颜色、每个字落在第几拍
const N8 = (l) => l;
const WORDS = [
  { t: '23:00', a: 0.0, b: 11.0, at: [0, 19.4, -4], s: 0.26, c: ['#ffcf7a', '#ffc766'], glow: 1.3, on: [0.0, 0.0, 0.66, 1.0, 1.0], adv: [14, 14, 7, 14, 14] },
  { t: '借一下', a: 8.0, b: 12.9, at: [0, 24.2, -2], s: 0.235, c: ['#d97757', '#e08565'], glow: 0.75, on: [8, 8.66, 9] },
  { t: '今天不上班', a: 16.0, b: 25.5, cars: true, s: 0.225, c: ['#fff6e4', '#ffefd2'], glow: 0.30, on: [17, 18, 19, 20, 21] },
  { t: '这桌', a: 28, b: 37.0, at: [0, 23.0, -5], s: 0.235, c: ['#d8344c', '#e0455c'], glow: 0.10, on: [28, 28.66] },
  { t: '两个人', a: 29, b: 37.2, at: [0, 17.4, -5.5], s: 0.235, c: ['#d8344c', '#e0455c'], glow: 0.10, on: [30, 30.66, 31] },
  { t: '到家了', a: 40, b: 49.0, at: [0, 19.5, -5], s: 0.25, c: ['#ffd98a', '#ffcf73'], glow: 1.1, on: [41, 41.66, 42.66] },
  { t: '再睡会儿', a: 48, b: 52.2, at: [0, 19.0, -5], s: 0.165, c: ['#eaf1ff', '#dfe9ff'], glow: 0.7, on: [49.5, 50, 50.5, 51], soft: true },
  { t: '借一晚', a: 68.5, b: 99, at: [0, 1.95, 4.3], s: 0.080, c: ['#fff3dc', '#ffeccb'], glow: 0.55, on: [69.5, 70.16, 70.5] },
  { t: '七点了', a: 52, b: 55.6, at: [0, 19.2, 0], s: 0.23, c: ['#ff4a36', '#ff5a42'], glow: 1.2, on: [52, 53, 54], hit: true },
  { t: '还你', a: 56, b: 61.0, at: [0, 20.8, -2], s: 0.30, c: ['#d97757', '#e08565'], glow: 0.75, on: [57, 58] },
  { t: '少了一块', a: 60, b: 64.6, at: [-0.9, 19.4, -3], s: 0.165, c: ['#c2502f', '#cc5a38'], glow: 0.12, on: [61.5, 62, 62.5, 63], miss: true },
];

let BM, IS, R, B, N, sets, root, P, W, wb, snow, SN = 420, beam;
const swing = (b) => { const i = Math.floor(b), f = b - i; return i + (f < 0.5 ? f * 1.32 : 0.66 + (f - 0.5) * 0.68); };
export async function init(canvas, w, h) {
  const f = new FontFace('hv', `url(${new URL('../fonts/Heavy.ttf', import.meta.url).href})`); await f.load(); document.fonts.add(f);
  R = new Renderer(canvas, w, h); root = new T.Object3D(); R.scene.add(root);
  const raw = [factory(), train(), cake(), home()].map((p) => p.list()); N = Math.max(...raw.map((l) => l.length)); window.COUNTS = raw.map((l) => l.length).concat(N);
  // 每一处都用同样多的方块：多出来的藏进地台肚子里
  const pad = (l, k) => { const o = [...l]; let i = 0; while (o.length < N) { const x = (i * 7) % 33 - 16, y = 1 + (i % 2), z = (Math.floor(i / 33) * 5) % 17 - 8; o.push({ x: x + 0.01 * k, y, z, c: '#6d7076', g: 0, gl: 0, hid: 1 }); i++; } return o; };
  // 从一处飞到下一处，谁去哪儿：按左右、高低大致对应，飞起来是一股一股的，不是乱窜
  const order = (l) => l.map((b) => ({ ...b, k: Math.round((b.x + 60) / 7) * 1000 + b.y * 9 + h3(b.x, b.y, b.z) * 60 })).sort((a, b) => a.k - b.k);
  sets = raw.map((l, k) => order(pad(l, k))); sets.push(sets[0].map((b) => ({ ...b })));
  B = new Blocks(R, N); root.add(B.mesh); for (const s of sets) for (const b of s) { b.rgb = hex(b.c); b.X = b.x * S; b.Y = (b.y + 0.5) * S; b.Z = b.z * S; b.r = Math.hypot(b.X, b.Z); b.a = Math.atan2(b.Z, b.X); b.j = h3(b.x, b.y + 7, b.z); }
  const il = isles().list(); IS = new Blocks(R, il.length); il.forEach((b, i) => { IS.set(i, b.x * S, (b.y + 0.5) * S, b.z * S, S); IS.color(i, ...hex(b.c), b.g, b.gl); }); IS.push(); root.add(IS.mesh);
  P = props(R, root);
  { const a = new T.Vector3(HOLE[0] * S, (HOLE[1] + 0.5) * S, HOLE[2] * S), e = new T.Vector3(-0.1, DT + 1.0, 1.3), m = new T.RawShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { k: { value: 0 }, t: { value: 0 } }, vertexShader: 'precision highp float; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; attribute vec3 position; attribute vec2 uv; varying vec2 v; varying vec3 p; void main() { v = uv; vec4 w = modelMatrix * vec4(position, 1.0); p = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: 'precision highp float; varying vec2 v; varying vec3 p; uniform float k, t; float hs(vec3 q) { q = fract(q * 0.3183 + 0.1); q *= 17.0; return fract(q.x * q.y * q.z * (q.x + q.y + q.z)); } float ns(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(hs(i), hs(i + vec3(1,0,0)), f.x), mix(hs(i + vec3(0,1,0)), hs(i + vec3(1,1,0)), f.x), f.y), mix(mix(hs(i + vec3(0,0,1)), hs(i + vec3(1,0,1)), f.x), mix(hs(i + vec3(0,1,1)), hs(i + vec3(1,1,1)), f.x), f.y), f.z); } void main() { float e = 1.0 - abs(v.x * 2.0 - 1.0); gl_FragColor = vec4(vec3(1.0, 0.70, 0.40) * k * smoothstep(0.0, 0.5, e) * (0.45 + 0.9 * ns(p * 1.3 + vec3(0.0, -t * 0.25, t * 0.1))) * (1.0 - 0.45 * v.y) * smoothstep(1.0, 0.72, v.y), 1.0); }' });
    BM = new T.Group(); BM.m = m; const d = e.clone().sub(a), len = d.length(); for (let i = 0; i < 6; i++) { const g = new T.PlaneGeometry(1, 1, 1, 1), ps = g.attributes.position; for (let j = 0; j < 4; j++) { const y = ps.getY(j) + 0.5, w = mix(0.62, 1.5, y) * 2; ps.setXYZ(j, ps.getX(j) * w, y * len, 0); } const o = new T.Mesh(g, m); o.rotation.y = i * Math.PI / 6; o.frustumCulled = false; BM.add(o); } BM.position.copy(a); BM.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize()); R.extra.add(BM); }
  for (const w of WORDS) { let x = 0; w.px = []; [...w.t].forEach((ch, i) => { const g = glyph(ch), ad = w.adv ? w.adv[i] : GH + 1; g.forEach(([a, b]) => w.px.push([x + a, b, i, h3(a, b, i), h3(a + 5, b, i + 9)])); x += ad; }); const xs = w.px.map((p) => p[0]), ys = w.px.map((p) => p[1]); w.cx = (Math.min(...xs) + Math.max(...xs)) / 2; w.cy = Math.max(...ys); w.cars && (w.cy = Math.max(...ys)); }
  wb = new Blocks(R, WORDS.reduce((a, w) => a + w.px.length, 0) + 5 * 90); root.add(wb.mesh); snow = new Blocks(R, SN); root.add(snow.mesh); return { DUR, FPS, N, COUNTS: window.COUNTS };
}

const TURN = [[12, 16], [24, 28], [36, 40], [56, 60]];         // 哪几小节在拆、在搭（拍）
function blocks(b) {
  let k = 0, u0 = null; for (let i = 0; i < 4; i++) if (b >= TURN[i][0]) { k = i; u0 = b - TURN[i][0]; } const A = sets[u0 === null ? 0 : k], Z = sets[u0 === null ? 0 : k + 1];
  for (let i = 0; i < N; i++) {
    const p = A[i], q = Z[i];
    if (u0 === null || p === q) {
      B.set(i, p.X, p.Y, p.Z, p.hid ? S * 0.9 : S);
      B.color(i, ...p.rgb, p.g, p.gl); continue;
    }
    if (p.hid && q.hid) { B.set(i, q.X, q.Y, q.Z, S * 0.9); continue; }
    // 从上往下一层一层松开，卡在三连音上走，落的时候就有节奏；绕着他转成一个桶，桶心一直看得见他
    const back = k === 3, ord = cl(1 - p.Y / 17) * 0.70 + p.j * 0.30, st = Math.round(ord * 6.4) / 3 * 0.92, du = 1.70 + q.j * 0.25, e = cl((u0 - st) / du);
    if (e <= 0) { const k2 = p.hid ? S * 0.9 : S; B.set(i, p.X, p.Y, p.Z, k2); B.color(i, ...p.rgb, p.g, p.gl); continue; }
    if (e >= 1) { B.set(i, q.X, q.Y, q.Z, q.gone ? 0 : q.hid ? S * 0.9 : S); B.color(i, ...q.rgb, q.g, q.gl); continue; }
    const v = e * e * (3 - 2 * e), lift = Math.sin(Math.PI * v), da = ((q.a - p.a + Math.PI * 3) % (Math.PI * 2)) - Math.PI, dir = back ? -1 : 1, arc = da + (da * dir < -0.4 ? dir * Math.PI * 2 : 0), a2 = p.a + arc * v;
    const r0 = mix(p.r, q.r, v) * (1 - lift * 0.85) + (9.5 + p.j * 4.5) * lift * 0.85, ring = 9.5 + p.j * 4.5, r = mix(mix(p.r, q.r, v), ring, lift * 0.85), y = mix(p.Y, q.Y, v) + lift * (2.5 + q.j * 5) + lift * 7 * sm(2, 8, Math.sin(a2) * r0) * (1 - sm(4, 11, Math.abs(Math.cos(a2) * r0))), near = sm(0.80, 1, e), X = Math.cos(a2) * r, Zz = Math.sin(a2) * r, ax = p.j * 6.28;
    const sp = p.hid || q.hid ? cl(p.hid ? e * 3 : (1 - e) * 3) : 1;
    B.set(i, mix(X, q.X, near), mix(y, q.Y, near), mix(Zz, q.Z, near), S * sp * (1 - 0.10 * lift) * (q.gone ? 1 - near : 1), axis(Math.cos(ax), 0.5, Math.sin(ax), io(e) * Math.PI * 2)); const c = sm(0.30, 0.75, e); B.color(i, mix(p.rgb[0], q.rgb[0], c), mix(p.rgb[1], q.rgb[1], c), mix(p.rgb[2], q.rgb[2], c), mix(p.g, q.g, sm(0.8, 1, e)), mix(p.gl, q.gl, c));
  }
  B.push();
}
function axis(x, y, z, a) { const l = Math.hypot(x, y, z), s = Math.sin(a / 2) / l; return [x * s, y * s, z * s, Math.cos(a / 2)]; }
let CAZ = 0;
function words(b) { CAZ = cam(b)[0];
  let n = 0; for (const w of WORDS) {
    const on = b >= w.a - 0.2 && b < w.b + 1.6; const s = w.s, X0 = (w.at?.[0] || 0) + (w.at?.[2] || 0) * Math.tan(CAZ);
    for (const [px, py, i, r1, r2] of w.px) {
      if (!on) { wb.set(n++, 0, -50, 0, 0); continue; }
      const t0 = w.on[i], per = w.soft ? 1.0 : 0.62, e = (b - t0 + 0.42 - (py / 24) * 0.10 - r1 * 0.14) / per, go = (b - w.b - r2 * 0.5) / 0.9; let x = (px - w.cx) * s + X0, y = (w.cy - py) * s, z = w.at?.[2] || 0, sc = s * 0.97;
      if (w.cars) { const car = carX(b, i); x = (px - (i * (GH + 1) + GH / 2 + 1)) * s + car; y = (w.cy - py) * s + 1.55; z = CZ; }
      else y += w.at[1] - (w.cy - 11) * 0;
      if (e <= 0 && !w.cars) { wb.set(n++, 0, -50, 0, 0); continue; }
      let q = null, dy = 0; if (e < 1 && !w.cars) { dy = w.soft ? (1 - out3(e)) * 3 : (1 - land(e)) * (w.s < 0.1 ? 3 : 9); q = axis(r1 - 0.5, 0.3, r2 - 0.5, (1 - out3(cl(e))) * 4); sc *= cl(e * 4); }
      if (w.hit) { const k = Math.max(0, 1 - (b % 1) * 1.6); x += Math.sin(b * 60) * 0.10 * k; }
      if (go > 0 && !w.cars) { const g = go * go; x += (r1 - 0.5) * 26 * g; y += g * (6 + 16 * r2) - g * go * 6; z += (r2 - 0.3) * 18 * g; sc *= cl(1 - go); q = axis(r1, r2, 0.3, go * 6); }
      if (0) sc *= 1 - sm(63.6, 64.2, b);
      wb.set(n, x, y + dy, z, Math.max(0, sc), q, undefined, Math.max(0, sc) * 3); const c = hex(w.c[Math.floor(r2 * w.c.length)]); wb.color(n, ...c, w.glow, 0.4); n++;
    }
  }
  // 平板车：一节驮一个字，从左开到右
  for (let i = 0; i < 5; i++) { const x0 = carX(b, i), on = b > 16 && b < 25.5; for (let k = 0; k < 90; k++) { if (!on) { wb.set(n++, 0, -50, 0, 0); continue; } const a = k % 13 - 6, c = Math.floor(k / 13) % 3 - 1, l = Math.floor(k / 39); if (k < 78) { wb.set(n, x0 + a * 0.46, 0.55 + l * 0.46, CZ + c * 0.9, 0.46, null, 0.46, 0.9); wb.color(n, ...hex(l ? '#d9a441' : '#b9392f'), 0, 0.4); } else { const q = k - 78, wx = [-2.2, -1.2, 1.2, 2.2][q % 4]; wb.set(n, x0 + wx, 0.15, CZ + (q < 4 ? 1.35 : q < 8 ? -1.35 : 0), 0.72, axis(0, 0, 1, b * 2)); wb.color(n, ...hex('#33373e'), 0, 0.6); } n++; } }
  wb.push();
}
const CZ = 17;
const carX = (b, i) => { const mid = CZ * Math.tan(cam(b)[0]); const v = 6.4, u = b - (17 + i); return mid - u * v * (1 - 0.72 * Math.exp(-(u * u) / 0.16)); };

function hop(b, pts) { // pts：[拍, x, y, z, 转身]；每一跳半拍起、正拍落
  let a = pts[0], c = null; for (let i = 0; i < pts.length; i++) if (b >= pts[i][0]) { a = pts[i]; c = pts[i + 1]; }
  if (!c || b < c[0] - 0.72) { const s = b - a[0], q = s < 0.35 && a !== pts[0] ? Math.sin(s / 0.35 * Math.PI) * 0.26 : 0, pr = c ? sm(c[0] - 1.0, c[0] - 0.74, b) * 0.22 : 0; return { p: [a[1], a[2], a[3]], ry: a[4], sq: q + pr, air: 0 }; }
  const e = (b - (c[0] - 0.72)) / 0.72, d = Math.hypot(c[1] - a[1], c[2] - a[2], c[3] - a[3]); return { p: [mix(a[1], c[1], e), mix(a[2], c[2], e) + Math.sin(e * Math.PI) * (1.2 + d * 0.22), mix(a[3], c[3], e)], ry: mix(a[4], c[4], io(e)), sq: -0.16 * Math.sin(e * Math.PI), air: 1 };
}
const DT = DY + 2.55;                                            // 桌面高度
const HW = [HOLE[0] * S, (HOLE[1] + 0.5) * S - 0.72, HOLE[2] * S - 0.12], HT = [0.0, DY + 1.55 + 8.6 * 0.22 + 13.7 * 0.22, 0.2];
const HOP = [[-9, ...HW, 0], [7, 8.5, 7.5, 1.0, -0.5], [8, 1.75, DT, 2.5, 0.1], [10, 1.75, DT, 2.5, 3.0], [11, 1.75, DT, 2.5, 0.1], [12, 1.75, DT, 2.5, 0.1], [13, 1.75, DT, 2.5, 1.6], [14, 1.75, DT, 2.5, 3.2], [15, 1.75, DT, 2.5, 4.8], [16, 1.75, DT, 2.5, 6.4], [18, -5.0, DY, 2.4, 6.6], [24, -5.0, DY, 2.4, 6.6], [26, 1.75, DT, 2.5, 7.9], [28, 4.6, DY, 5.0, 9.2], [29, 3.2, DY, 6.4, 9.1], [36, 3.2, DY, 6.4, 9.1], [38, 1.75, DT, 2.5, 11.0], [40, 1.75, DT, 2.5, 12.7], [46, 1.72, DT, 1.9, 12.75], [53, 1.75, DT, 2.2, 12.57], [54, 1.75, DT, 2.2, 12.57], [56, 1.75, DT, 2.5, 14.1], [57, 1.75, DT, 2.5, 15.7], [58, 1.75, DT, 2.5, 17.3], [59, 1.75, DT, 2.5, 18.85], [61.5, 1.75, DT, 2.5, 21.6], [63, 1.75, DT, 2.5, 18.85], [64.2, 1.75, DT, 2.5, 17.5], [67, ...HT, 18.85]];

const L3 = (a, b, k) => a.map((v, i) => mix(v, b[i], k)), SKY = {
  night: { sun: [-0.5, 1.0, 0.55], sunCol: [0.16, 0.24, 0.46], sunSize: 0.05, top: [0.010, 0.022, 0.075], low: [0.055, 0.085, 0.20], fill: 1.7, bounce: [0.014, 0.018, 0.032], ground: hex('#2c3550'), lampCol: [10.5, 6.9, 3.4], sea: 0, wet: 0.55, stars: 1, exposure: 1.35, fog: [70, 190] },
  sea: { sun: [-0.72, 0.36, -0.42], sunCol: [3.4, 1.65, 0.85], sunSize: 0.09, top: [0.17, 0.25, 0.60], low: [1.15, 0.58, 0.42], fill: 1.1, bounce: [0.15, 0.10, 0.10], ground: [0.010, 0.055, 0.085], lampCol: [1.6, 1.0, 0.5], sea: 1, wet: 0, stars: 0, exposure: 0.95, fog: [90, 330] },
  cake: { sun: [0.62, 0.95, 0.75], sunCol: [2.5, 2.05, 1.7], sunSize: 0.13, top: [0.98, 0.50, 0.53], low: [1.02, 0.66, 0.58], fill: 0.85, bounce: [0.22, 0.13, 0.12], ground: hex('#f0a9a4'), lampCol: [0.6, 0.4, 0.2], sea: 0, wet: 0.20, stars: 0, exposure: 0.70, fog: [80, 230] },
  snow: { sun: [0.55, 0.9, 0.5], sunCol: [0.26, 0.36, 0.66], sunSize: 0.05, top: [0.018, 0.040, 0.125], low: [0.12, 0.17, 0.36], fill: 1.5, bounce: [0.03, 0.035, 0.06], ground: hex('#8ea2cc'), lampCol: [3.4, 2.2, 1.1], sea: 0, wet: 0.10, stars: 1, exposure: 1.3, fog: [60, 170] },
  dawn: { sun: [0.50, 0.62, -0.92], sunCol: [5.4, 3.5, 2.0], sunSize: 0.035, top: [0.20, 0.38, 0.72], low: [1.05, 0.72, 0.52], fill: 0.85, bounce: [0.10, 0.08, 0.075], ground: hex('#a08d86'), lampCol: [0.7, 0.45, 0.22], sea: 0, wet: 0.30, stars: 0, exposure: 0.95, fog: [80, 240] },
};
function sky(b) { const K = [[0, 'night'], [12.6, 'night'], [15.6, 'sea'], [24.6, 'sea'], [27.4, 'cake'], [36.6, 'cake'], [39.4, 'snow'], [56.4, 'snow'], [60.0, 'dawn'], [99, 'dawn']]; let i = 0; while (i < K.length - 2 && b >= K[i + 1][0]) i++; const a = SKY[K[i][1]], c = SKY[K[i + 1][1]], k = sm(K[i][0], K[i + 1][0], b), o = {}; for (const n in a) o[n] = Array.isArray(a[n]) ? L3(a[n], c[n], k) : mix(a[n], c[n], k); return o; }
// 镜头：拍、水平角、俯角、远近、看哪儿高、视角
const CAM = [[0, 0.42, 0.20, 74, 11.0], [8, 0.26, 0.17, 70, 13.6], [12, 0.10, 0.17, 72, 13.0], [16, -0.30, 0.15, 71, 9.8], [24, -0.06, 0.13, 68, 9.8], [28, 0.34, 0.24, 72, 13.5], [36, 0.12, 0.20, 66, 13.0], [40, -0.36, 0.20, 72, 11.5], [48, -0.16, 0.16, 60, 11.5], [52, -0.10, 0.15, 58, 11.5], [56, 0.02, 0.17, 72, 13.0], [60, 0.26, 0.17, 70, 11.5], [64.4, 0.18, 0.14, 62, 10.8], [68.4, 0.10, 0.10, 30, 6.2], [76, 0.04, 0.10, 26.5, 5.9]];
function cam(b) { let i = 0; while (i < CAM.length - 2 && b >= CAM[i + 1][0]) i++; const a = CAM[i], c = CAM[i + 1], A = CAM[Math.max(0, i - 1)], C = CAM[Math.min(CAM.length - 1, i + 2)], h = c[0] - a[0], u = cl((b - a[0]) / h), u2 = u * u, u3 = u2 * u; return [1, 2, 3, 4].map((j) => { const m0 = (c[j] - A[j]) / Math.max(0.1, c[0] - A[0]) * h * 0.8, m1 = (C[j] - a[j]) / Math.max(0.1, C[0] - a[0]) * h * 0.8; return (2 * u3 - 3 * u2 + 1) * a[j] + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * c[j] + (u3 - u2) * m1; }); }

export function pose(t) {
  const b = t / BEAT; blocks(b); words(b);
  // 他：0–6 拍一点一点打瞌睡，趴下；64 拍以后醒
  const nod = b < 6 ? [1.5, 3.0, 4.4].reduce((a, c, i) => a + (0.20 + i * 0.13) * Math.exp(-(((b - c) / (b < c ? 0.55 : 0.16)) ** 2)), 0) : 0, lie = io(cl((b - 5.0) / 1.2)) * (1 - io(cl((b - 64.4) / 1.7))), br = Math.sin(t * 1.9) * 0.5 + 0.5, up = Math.exp(-(((b - 67.15) / 0.16) ** 2)) * -1.6 + sm(67.6, 68.6, b) * 0.6, aw = 1 - lie;
  P.me.position.y = DY + 1.55; P.body.o.rotation.set(0.05 * aw + nod * 0.35 + lie * (0.62 + br * 0.02), 0, 0); P.head.o.rotation.set(nod * 0.9 * aw - lie * 0.66 - up * 0.10 + aw * 0.05 * Math.sin(t * 1.4), lie * 0.10, lie * 1.20); P.head.o.position.set(lie * 0.45, 8.6 * 0.22 + lie * 0.42, lie * 0.05);
  const rs = sm(67.7, 68.8, b); P.arms.forEach(({ a, f }, i) => { const s = i ? 1 : -1; a.rotation.set(mix(-0.75, -1.35, lie), 0, mix(-s * 0.10, s * -0.20, lie)); f.rotation.set(mix(-0.85, -0.42, lie), 0, mix(s * -0.45, s * -1.15, lie)); if (i) { a.rotation.x = mix(a.rotation.x, -2.75, rs); a.rotation.z = mix(a.rotation.z, 0.30, rs); f.rotation.x = mix(f.rotation.x, -0.35, rs); f.rotation.z = mix(f.rotation.z, -0.25, rs); } });
  const blink = (b > 65.2 && b < 65.38) || (b > 65.75 && b < 65.9) || (b > 69.4 && b < 69.55), open = (b < 1.2 || (b > 1.9 && b < 2.6) || b > 64.9) && !blink && !(b > 71.6); P.eyeO.o.visible = open; P.eyeC.o.visible = !open; P.smile.o.visible = b > 68.2; P.mouth.o.visible = !P.smile.o.visible;
  // 小橙块
  let c; const headTop = 13.2 * 0.22; if (b < 67) c = hop(b, HOP); else c = { p: [0, 0, 0], ry: 0, sq: 0, air: 0 };
  const cu = P.cube; if (b >= 67 && cu.parent !== P.head.o) P.head.o.add(cu); else if (b < 67 && cu.parent !== root) root.add(cu);
  if (b >= 67) { const g = Math.exp(-(b - 67) * 5) * Math.cos((b - 67) * 16) * 0.3 + Math.sin(b * Math.PI) ** 2 * 0.05; cu.position.set(0, 13.7 * 0.22, 0); cu.rotation.set(0, 0, 0); cu.scale.set(1 + g * 0.6, 1 - g, 1 + g * 0.6); cu.scale.multiplyScalar(0.78); }
  else { cu.position.set(...c.p); const lean = sm(45.5, 47.5, b) * (1 - sm(52, 52.4, b)); cu.rotation.set(0, c.ry, lean * 0.22); const g = (b < 6 ? 0 : Math.max(0, 0.05 * Math.sin((b % 1) * Math.PI))) + c.sq; cu.scale.set(1 + g * 0.5, 1 - g, 1 + g * 0.5); cu.scale.multiplyScalar(mix(0.72, 0.8, sm(6.2, 7, b))); }
  P.cl.forEach((l, i) => { l.rotation.x = c.air ? Math.sin(b * 14 + i * 2) * 0.7 : 0; l.visible = b > 6.1; }); const slp = (b < 4.6) || (b > 47.2 && b < 52), cbk = (b % 5.3) < 0.14; P.ce.o.visible = !slp && !cbk; P.cs.o.visible = slp || cbk;
  const hat = land(cl((b - 28.4) / 0.6)) * (1 - sm(36.2, 36.8, b)); P.hat.o.scale.setScalar(Math.max(0.0001, hat)); P.chat.o.scale.setScalar(Math.max(0.0001, hat)); const dog = land(cl((b - 40.2) / 0.7)) * (1 - sm(56, 56.7, b)); P.dog.scale.setScalar(Math.max(0.0001, dog * 1.3)); P.dog.position.set(-5.4, DY, 5.2); P.dog.rotation.y = -0.12; P.d.o.scale.set(1, 1 + 0.035 * Math.sin(t * 2.2), 1);
  const ik = sm(14.4, 16, b) * (1 - sm(24.6, 26, b)); IS.mesh.visible = ik > 0; IS.mesh.position.set((b - 20) * -0.5, (ik - 1) * 60, 0);
  let [zaz, zel, zdi, zty] = cam(b); if (window.CLOSE) { [zaz, zel, zdi, zty] = window.CLOSE; }
  const L = sky(b), [az, el, di, ty] = [zaz, zel, zdi, zty], sway = Math.sin(t * 0.7) * 0.006, A = [mix(0, 0.1, sm(64, 68, b)), ty, 0]; L.at = A; L.eye = [A[0] + Math.sin(az + sway) * Math.cos(el) * di, ty + Math.sin(el) * di, Math.cos(az + sway) * Math.cos(el) * di]; L.fov = 27; L.focus = [0, 5, 2]; L.lens = mix(0.42, 0.28, sm(62, 67, b)); L.center = [0, 11, 0]; L.radius = b > 15 && b < 26 ? 42 : 27;
  // 雪；海上是飞沫，蛋糕那儿是彩色糖粒
  const sn = sm(39, 41, b) * (1 - sm(56, 58, b)), sg = sm(27.5, 28.5, b) * (1 - sm(35.5, 37.5, b)), k = Math.max(sn, sg); for (let i = 0; i < SN; i++) { if (k <= 0) { snow.set(i, 0, -40, 0, 0); continue; } const r1 = h3(i, 1, 1), r2 = h3(i, 2, 2), r3 = h3(i, 3, 3), v = sg > sn ? 5.5 : 1.7 + r3 * 1.2, y = 34 - ((r2 * 36 + t * v) % 36), x = (r1 - 0.5) * 46 + Math.sin(t * 0.8 + i) * 0.8, z = (r3 - 0.5) * 44; if (y < 0.2) { snow.set(i, 0, -40, 0, 0); continue; } snow.set(i, x, y, z, k * (sg > sn ? 0.20 : 0.13 + r1 * 0.13), axis(r1, r2, r3, t * 2 + i), sg > sn ? 0.5 * k : undefined); if (sg > sn) snow.color(i, ...hex(['#ffd45a', '#7fd0ff', '#ff8fa3', '#b6e07a', '#fff'][i % 5]), 0.1, 1); else snow.color(i, 0.9, 0.95, 1, 0.35, 0.5); } snow.push();
  L.lamp = [-1.98, DT + 1.95, 1.7]; const fl = b < 12 ? 1 : 1; L.lampCol = L.lampCol.map((v) => v * fl);
  const G = []; const dk = sm(58, 60, b); if (dk) G.push([1.5, 8, 8, mix(1.1, 2.0, sm(65, 67, b)) * dk, [0.9, 0.66, 0.50]], [-6, 9, 4, 0.5 * dk, [0.8, 0.62, 0.5]], [7, 9, 4, 0.5 * dk, [0.8, 0.62, 0.5]]); const nk = 1 - sm(12, 14, b); if (nk > 0.01) G.push([0, 20.5, 1.5, 0.55 * nk * sm(0, 1.2, b), [1, 0.62, 0.25]]); const ck = sm(27.6, 28.4, b) * (1 - sm(36, 37, b)); if (ck > 0.01) { const f = 1 + 0.12 * Math.sin(t * 17) * Math.sin(t * 7.3); G.push([-2, 15.5, -4, 1.1 * ck * f, [1, 0.55, 0.2]], [1.5, 15.5, -4, 1.1 * ck * f, [1, 0.55, 0.2]]); }
  const hk = sm(39.4, 40.6, b) * (1 - sm(56, 57.4, b)); if (hk > 0.01) G.push([-8.5, 5, -2.2, 2.0 * hk, [1, 0.58, 0.22]], [-1.5, 5, -2.2, 1.6 * hk, [1, 0.58, 0.22]], [9, 9, 2.5, 2.6 * hk, [1, 0.62, 0.28]], [7, 7.5, -1.5, 1.2 * hk, [1, 0.7, 0.3]]);
  const oc = [cu.position.x, (b < 67 ? cu.position.y : 8) + 0.9, cu.position.z + 0.6]; if (b < 67) G.push([...oc, 0.16, [1, 0.45, 0.25]]); const al = b > 52 && b < 56 ? Math.max(0, 1 - ((b % 1) * 1.7)) : 0; if (al) G.push([0, 21, 5, al * 1.5, [1, 0.16, 0.08]]); L.glows = G;
  const bk = sm(60.6, 62, b); L.beam = bk; BM.m.uniforms.k.value = 0.34 * bk; BM.m.uniforms.t.value = t; if (b > 59.5) { L.lamp = [HOLE[0] * S + 0.1, (HOLE[1] + 0.5) * S + 0.1, HOLE[2] * S + 0.7]; L.lampAt = [-0.1, DT + 0.9, 1.3]; L.lampFov = 21; L.lampCol = [11 * bk, 7.2 * bk, 3.9 * bk]; }
  L.bloom = mix(0.42, 0.30, sm(26, 28, b) * (1 - sm(36, 38, b))); L.cut = 1.25; L.fade = 1 - sm(0, 0.9, t) + sm(DUR - 1.1, DUR - 0.08, t); return L;
}
export function frame(t, n) { R.frame(t, pose, n); }
