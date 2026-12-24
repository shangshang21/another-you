"""弹真琴录音的小乐手。band = Band(秒长)；band.on(声部, 秒, 音高, 秒长, 轻重 0..1)；band.pedal(声部, 秒, 踩/松)；最后 band.render() 得到每个声部的立体声。
声部对应一个 .sfz 音源文件，用 sfizz（BSD-2）播放：每个键按轻重换不同的录音，抬键的声音、踏板下的共鸣也是录的。"""
import numpy as np, os
from pysfizz import _sfizz
from pysfizz.synth import suppress_stderr
SR = 44100; BLK = 64; LIB = os.environ.get('SFZ', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sfz', ''))  # 三套音源放这儿，去哪儿下见 THIRD_PARTY.md
class Band:
    def __init__(s, dur, tail=4.): s.dur = dur + tail; s.ev = {}; s.sfz = {}
    def inst(s, name, sfz, voices=256, cc=()): s.sfz[name] = (sfz if sfz[0] == '/' else LIB + sfz, voices, cc); s.ev[name] = []
    def on(s, name, t, n, d, v): t = max(0., t); s.ev[name] += [(t, 1, int(n), int(np.clip(round(v * 127), 1, 127))), (t + d, 0, int(n), 0)]
    def cc(s, name, t, c, v): s.ev[name].append((max(0., t), 2, c, int(v)))
    def pedal(s, name, t, down): s.cc(name, t, 64, 127 if down else 0)
    def render(s, name):
        f, voices, cc = s.sfz[name]; y = _sfizz.Synth(SR, BLK); y.enable_freewheeling()
        with suppress_stderr(): ok = y.load_sfz_file(f)
        assert ok, f; y.set_num_voices(voices); [y.cc(0, a, b) for a, b in cc]
        E = sorted(s.ev[name], key=lambda e: (e[0], e[1])); k = 0; out = []
        for b in range(int(s.dur * SR / BLK)):
            while k < len(E) and E[k][0] * SR < (b + 1) * BLK:
                t, w, a, v = E[k]; dl = min(BLK - 1, max(0, int(t * SR) - b * BLK)); k += 1
                y.note_on(dl, a, v) if w == 1 else y.note_off(dl, a, 0) if w == 0 else y.cc(dl, a, v)
            l, r = y.render_block(); out.append(np.stack([np.array(l), np.array(r)], 1))
        return np.concatenate(out).astype(float)
