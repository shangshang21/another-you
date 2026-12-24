const F = await (await fetch('films.json')).json(), $ = (s, r = document) => r.querySelector(s), wall = $('#wall'), box = $('#box'), v = $('#v');
const font = { '01-ink': 'F01', '02-hose': 'F02', '03-pixel': 'F03', '04-paper': 'F04', '05-neon': 'F05', '06-red': 'F06', '07-bauhaus': 'F06', '08-wave': 'F04', '09-cubism': 'F06', '10-nouveau': 'F05', '11-shadow': 'F04', '12-crayon': 'F02', '13-clay': 'F02', '14-block': 'F06', '15-glasses': 'F04' }, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const mmss = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
F.forEach((f, i) => {
  const b = document.createElement('button'); b.className = 'w'; b.style.setProperty('--f', font[f.id]);
  b.innerHTML = `<span class="pic"><img src="preview/${f.id}.jpg" alt="" loading="${i < 3 ? 'eager' : 'lazy'}"><video muted loop playsinline preload="none" src="preview/${f.id}.mp4"></video></span><span class="t"><b style="font-family:${font[f.id]};${font[f.id] === 'F06' ? 'font-weight:800' : ''}">${f.who}</b><i>${f.no}</i></span><span class="s">${f.style}　${mmss(f.sec)}</span>`;
  b.setAttribute('aria-label', `第 ${f.no} 号宇宙，${f.who}，${f.style}，播放`); b.onclick = () => open(i); b.onpointerenter = b.onfocus = () => sit(i); wall.append(b);
});
// 小方块：看哪扇窗，它就跳到哪扇窗上坐着
const me = document.createElement('div'); me.id = 'me'; me.innerHTML = '<svg viewBox="0 0 12 11"><path fill="#f08a3c" d="M0 0h12v8h-1v3H9V8H7.500v3h-1.300V8H4.800v3H3V8H1v3H0z"/><g class="e" fill="#1c1a18"><path d="M2.800 2.500h1.400v2.600H2.800zM7.800 2.500h1.400v2.600H7.800z"/></g></svg>'; document.body.append(me);
let at = 0; const sit = (i, quiet) => { if (i === at && !quiet) return; at = i; const r = wall.children[i].getBoundingClientRect(), s = me.offsetWidth; me.style.left = r.right + scrollX - s * 1.5 + 'px'; me.style.top = r.top + scrollY - s * 11 / 12 + 1 + 'px'; if (!quiet) { me.classList.remove('hop'); me.offsetWidth; me.classList.add('hop'); } };
const still = () => { me.style.transition = 'none'; sit(at, true); me.offsetWidth; me.style.transition = ''; }; addEventListener('resize', still); document.fonts.ready.then(still); addEventListener('load', still); still();
// 只放看得见的预览
if (!calm) { const io = new IntersectionObserver((es) => es.forEach(({ target: x, isIntersecting: on }) => { if (on && !box.open) x.play().then(() => x.classList.add('on')).catch(() => {}); else x.pause(); }), { threshold: .35 }); document.querySelectorAll('.w video').forEach((x) => io.observe(x)); }
let cur = 0;
function show(i) { cur = (i + F.length) % F.length; const f = F[cur]; v.poster = `preview/${f.id}.jpg`; v.src = `video/${f.id}.mp4`; $('.no', box).textContent = `第 ${f.no} 号宇宙`; const h = $('h2', box); h.textContent = f.who; h.style.fontFamily = font[f.id]; h.style.fontWeight = font[f.id] === 'F06' ? 900 : 400; $('.style', box).textContent = `${f.style}，${mmss(f.sec)}，每秒 ${f.fps.replace('，', ' 格，')}${f.fps.includes('，') ? '' : ' 格'}`; for (const k of ['story', 'idea', 'how']) $('.' + k, box).textContent = f[k]; box.scrollTop = 0; v.play().catch(() => {}); }
function open(i) { document.querySelectorAll('.w video').forEach((x) => x.pause()); sit(i); if (!box.open) box.showModal(); show(i); history.replaceState(null, '', '#' + F[cur].id); }
box.addEventListener('close', () => { v.pause(); v.removeAttribute('src'); v.load(); history.replaceState(null, '', location.pathname); if (!calm) document.querySelectorAll('.w video.on').forEach((x) => { const r = x.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight) x.play().catch(() => {}); }); wall.children[cur].focus({ preventScroll: true }); wall.children[cur].scrollIntoView({ block: 'nearest' }); });
box.querySelectorAll('[data-go]').forEach((b) => (b.onclick = () => { const d = +b.dataset.go; if (d) { show(cur + d); sit(cur); history.replaceState(null, '', '#' + F[cur].id); } else box.close(); }));
const h = F.findIndex((f) => '#' + f.id === location.hash); if (h >= 0) open(h);
