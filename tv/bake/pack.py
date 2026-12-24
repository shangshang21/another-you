"""把 bake 出来的浮点数据降噪、编码成网页用的贴图。
用法：python3 pack.py <raw 所在目录> <输出目录>
每张 webp 上下两半：上半 = 屏幕上、中、下三段光（各占一个颜色通道）；下半 = 夜光下的本来颜色。
降噪用 Blender 自带的 Open Image Denoise 动态库；没有的话就跳过。"""
import ctypes as C, glob, os, re, sys
import numpy as np
from PIL import Image
src, dst = sys.argv[1:3]
LIB = '/Applications/Blender.app/Contents/Resources/lib/libOpenImageDenoise.dylib'
o = C.CDLL(LIB) if os.path.exists(LIB) else None
if o:
    P, S = C.c_void_p, C.c_size_t
    for n, r, a in [('oidnNewDevice', P, [C.c_int]), ('oidnCommitDevice', None, [P]), ('oidnNewFilter', P, [P, C.c_char_p]), ('oidnNewBuffer', P, [P, S]), ('oidnWriteBuffer', None, [P, S, S, P]), ('oidnReadBuffer', None, [P, S, S, P]),
                    ('oidnSetFilterImage', None, [P, C.c_char_p, P, C.c_int, S, S, S, S, S]), ('oidnSetFilterBool', None, [P, C.c_char_p, C.c_bool]), ('oidnCommitFilter', None, [P]), ('oidnExecuteFilter', None, [P]), ('oidnGetDeviceError', C.c_int, [P, C.POINTER(C.c_char_p)])]:
        f = getattr(o, n); f.restype = r; f.argtypes = a
    dev = o.oidnNewDevice(1); o.oidnCommitDevice(dev)

def denoise(img, alb=None, nrm=None):
    if not o: return img
    h, w = img.shape[:2]; f = o.oidnNewFilter(dev, b'RT'); out = np.empty((h, w, 3), np.float32); bufs = {}
    def put(name, a):
        a = np.ascontiguousarray(a, np.float32); b = o.oidnNewBuffer(dev, a.nbytes); o.oidnWriteBuffer(b, 0, a.nbytes, a.ctypes.data); o.oidnSetFilterImage(f, name, b, 3, w, h, 0, 0, 0); bufs[name] = b
    put(b'color', img)
    if alb is not None: put(b'albedo', alb); put(b'normal', nrm)
    put(b'output', out); o.oidnSetFilterBool(f, b'hdr', True)
    if alb is not None: o.oidnSetFilterBool(f, b'cleanAux', True)
    o.oidnCommitFilter(f); o.oidnExecuteFilter(f); o.oidnReadBuffer(bufs[b'output'], 0, out.nbytes, out.ctypes.data)
    e = C.c_char_p(); 
    if o.oidnGetDeviceError(dev, C.byref(e)): raise RuntimeError(e.value)
    return out

for p in sorted(glob.glob(src + '/*.raw')):
    n, w, h = re.match(r'(.+)-(\d+)x(\d+)\.raw', os.path.basename(p)).groups(); w, h = int(w), int(h)
    d = np.fromfile(p, np.float32).reshape(h, w, 12)[::-1]
    alb = np.clip(denoise(d[..., 6:9]), 0, 1); nrm = denoise(d[..., 9:12] * .5 + .5) * 2 - 1
    z, a = denoise(d[..., :3], alb, nrm), denoise(d[..., 3:6], alb, nrm)
    print(n, w, h, '光 99.5%', np.percentile(z, 99.5), '光 99.95%', np.percentile(z, 99.95), '夜 99.5%', np.percentile(a, 99.5))
    enc = lambda v, s: np.clip(v / s, 0, 1) ** (1 / 2.6) * 255
    rng = np.random.default_rng(1)
    im = np.concatenate([enc(z, .45), enc(a, 1.0)]) + rng.uniform(-.5, .5, (h * 2, w, 3))
    f = f'{dst}/{n}.webp'; Image.fromarray(np.clip(im + .5, 0, 255).astype(np.uint8)).save(f, quality=90, method=6, sharp_yuv=True); print(f, os.path.getsize(f) // 1024, 'KB')
