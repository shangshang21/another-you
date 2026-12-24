"""弹真琴录音的小乐手。band = Band(秒长)；band.on(声部, 秒, 音高, 秒长, 轻重 0..1)；band.pedal(声部, 秒, 踩/松)；最后 band.render() 得到每个声部的立体声。
声部对应一个 .sfz 音源文件，用 sfizz（BSD-2）播放：每个键按轻重换不同的录音，抬键的声音、踏板下的共鸣也是录的。"""
import numpy as np, os
from pysfizz import _sfizz
from pysfizz.synth import suppress_stderr
SR = 44100; BLK = 64; LIB = os.path.expanduser('~/.earshot/samples/')  # 录音放这儿，earshot get 下来的也在这儿
class Band:
    def __init__(s, dur, tail=4.): s.dur = dur + tail; s.ev = {}; s.sfz = {}
    def inst(s, name, sfz, voices=256, cc=()): s.sfz[name] = (sfz if sfz[0] == '/' else LIB + sfz, voices, cc); s.ev[name] = []
    def on(s, name, t, n, d, v): t = max(0., t); s.ev[name] += [(t, 1, int(n), int(np.clip(round(v * 127), 1, 127))), (t + d, 0, int(n), 0)]
    def cc(s, name, t, c, v): s.ev[name].append((max(0., t), 2, c, int(v)))
    def pedal(s, name, t, down): s.cc(name, t, 64, 127 if down else 0)
    def bend(s, name, t, cents, rng=200): s.ev[name].append((max(0., t), 3, int(np.clip(cents / rng * 8191, -8191, 8191)), 0))
    def sing(s, name, notes, h, scoop=60, vib=(1, 70), exp=11, slur=.04, leg=None):
        """吹的、拉的旋律。notes = [(秒, 音高, 秒长, 轻重)]。挨着的音连着吹；一句的头一个音从下面滑上来；长音先稳住再起颤音、再收下去。"""
        end = -9
        for i, (t, n, d, v) in enumerate(notes):
            t += h.normal(0, .007); new = t - end > .09; nx = notes[i + 1][0] if i + 1 < len(notes) else 1e9; tied = nx - (t + d) < .09; end = t + d
            if leg: s.cc(name, t - .02 if new else t - .06, leg, 0 if new else 127)
            s.on(name, t, n, d + (slur if tied else 0), v)
            c = scoop * (1. if new else .35 if d > .45 else 0) * h.uniform(.7, 1.2)
            for k in range(9): s.bend(name, t + k * .012, -c * (1 - k / 8) ** 1.6)
            L = max(3, int(d / .03))                                   # 气息：句头稍微推一下，长音中段最满，句尾收
            for k in range(L):
                x = k / (L - 1); tt = t + x * d; a = .80 + .20 * np.sin(np.pi * min(1, x * 1.15) ** .7) if d > .35 else .92
                if not tied: a *= 1 - .45 * max(0, (x - .55) / .45) ** 1.5
                s.cc(name, tt, exp, 127 * a)
                if vib: s.cc(name, tt, vib[0], vib[1] * np.clip((x * d - .28) / .5, 0, 1) if d > .5 else 0)
    def render(s, name):
        f, voices, cc = s.sfz[name]; y = _sfizz.Synth(SR, BLK); y.enable_freewheeling()
        with suppress_stderr(): ok = y.load_sfz_file(f)
        assert ok, f; y.set_num_voices(voices); [y.cc(0, a, b) for a, b in cc]
        E = sorted(s.ev[name], key=lambda e: (e[0], e[1])); k = 0; out = []
        for b in range(int(s.dur * SR / BLK)):
            while k < len(E) and E[k][0] * SR < (b + 1) * BLK:
                t, w, a, v = E[k]; dl = min(BLK - 1, max(0, int(t * SR) - b * BLK)); k += 1
                y.note_on(dl, a, v) if w == 1 else y.note_off(dl, a, 0) if w == 0 else y.pitch_wheel(dl, a) if w == 3 else y.cc(dl, a, v)
            l, r = y.render_block(); out.append(np.stack([np.array(l), np.array(r)], 1))
        return np.concatenate(out).astype(float)

def loud(x):   # 按耳朵的灵敏度算响度：低音要打折，不然会以为贝斯很小声
    X = np.fft.rfft(x.mean(1)); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; A = 1.2589 * 12194**2 * f**4 / ((f*f + 20.6**2) * np.sqrt((f*f + 107.7**2) * (f*f + 737.9**2)) * (f*f + 12194**2))
    y = np.fft.irfft(X * A, len(x)); n = SR // 4; e = np.array([np.sqrt((y[i:i + n]**2).mean()) for i in range(0, len(y) - n, n)]); return e[e > e.max() * .05].mean()   # 只量在响的时候
def level(x, db, ref=.027): return x * (ref * 10**(db / 20) / loud(x))
def finish(wav, ff='ffmpeg', lufs=-16.5):   # 整体抬到手机上正常听的响度，冒尖的地方轻轻按住
    import re, subprocess, pathlib; w = pathlib.Path(wav); I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run([ff, '-hide_banner', '-i', str(w), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
    t = w.with_name('_m2.wav'); subprocess.run([ff, '-v', 'error', '-y', '-i', str(w), '-af', f'volume={lufs - I:.2f}dB,alimiter=limit=.88:attack=6:release=120:level=0', '-ar', str(SR), '-c:a', 'pcm_s16le', str(t)], check=True); t.replace(w); print('响度', I, '抬', round(lufs - I, 1))
def ride(x, notes, span=18):
    """推子：采样里每个键录得有轻有重（相邻两个键能差 6 分贝），逐个音量一遍，推回谱子上写的轻重。只用在一次只响一个音的旋律上。"""
    from scipy.ndimage import gaussian_filter1d; y = x.mean(1); X = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR) + 1e-6; X *= 1.2589 * 12194**2 * f**4 / ((f*f + 20.6**2) * np.sqrt((f*f + 107.7**2) * (f*f + 737.9**2)) * (f*f + 12194**2)); y = np.fft.irfft(X, len(y))
    g = np.full(len(x) // 100 + 1, np.nan); G = []
    for t, n, d, v in notes:
        a, b = int((t + .03) * SR), int((t + max(.09, d * .8)) * SR); r = 20 * np.log10(np.sqrt((y[a:b]**2).mean()) + 1e-9); G.append(r)
    m = np.median([r - span * v for r, (_, _, _, v) in zip(G, notes)])
    for r, (t, n, d, v) in zip(G, notes): g[int(t * SR / 100):int((t + d) * SR / 100)] = np.clip(m + span * v - r, -12, 12)
    i = np.arange(len(g)); ok = ~np.isnan(g); g = gaussian_filter1d(np.interp(i, i[ok], g[ok]), SR / 100 * .012); return x * 10 ** (np.interp(np.arange(len(x)) / 100, i, g) / 20)[:, None]
