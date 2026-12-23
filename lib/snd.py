# 各部短片共用的声音小工具：拨弦、箫、鼓、噪声、混响、收尾写 wav
import numpy as np, subprocess, os
from scipy.signal import fftconvolve, butter, sosfilt, lfilter
SR=44100; FF=os.environ.get('FFMPEG','ffmpeg')
class Mix:
    def __init__(s,dur,seed=1): s.dur=dur; s.N=int((dur+1)*SR); s.rng=np.random.default_rng(seed); s.dry=np.zeros((s.N,2)); s.wet=np.zeros((s.N,2))
    def put(s,t,x,v=1.,pan=0.,wet=.3):
        i=int(t*SR); x=np.asarray(x,float); x=x[:,None]*np.ones(2) if x.ndim==1 else x
        if i<0: x=x[-i:]; i=0
        n=min(len(x),s.N-i)
        if n<=0: return
        y=x[:n]*v*np.array([1-max(0,pan),1+min(0,pan)]); s.dry[i:i+n]+=y; s.wet[i:i+n]+=y*wet
    def noise(s,d): return s.rng.normal(0,1,int(d*SR))
    def out(s,path,room=1.4,tone=4000,fade=.4,drive=1.2,gate=None,gain=1.,comp=0.):
        L=int(room*2.6*SR); y=np.arange(L)/SR; ir=s.rng.normal(0,1,(L,2))*np.exp(-y/(room*.42))[:,None]*np.clip(y/.01,0,1)[:,None]
        ir=sosfilt(butter(1,[150,tone],btype='band',fs=SR,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0)); m=s.dry.copy()
        for c in(0,1): m[:,c]+=fftconvolve(s.wet[:,c],ir[:,c])[:s.N]
        x=np.arange(s.N)/SR
        if gate is not None: m*=np.interp(x,*gate)[:,None]
        m=sosfilt(butter(1,35,btype='high',fs=SR,output='sos'),m,axis=0); m/=np.abs(m).max()
        if comp: e=np.sqrt(sosfilt(butter(1,2.5,fs=SR,output='sos'),(m**2).mean(1)).clip(1e-9)); m*=((np.maximum(e,.02)/.1)**-comp)[:,None]; m/=np.abs(m).max()
        m=np.tanh(m*drive*1.6)/np.tanh(drive*1.6)*.9*gain
        m*=np.interp(x,[0,.01,s.dur-fade,s.dur-.02,s.dur+1],[0,1,1,0,0])[:,None]
        subprocess.run([FF,'-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-t',str(s.dur),'-c:a','pcm_s16le',path],input=m.astype(np.float32).tobytes(),check=True)
        print('每秒响度',[round(float(20*np.log10(np.sqrt((m[i*SR:(i+1)*SR]**2).mean())+1e-6))) for i in range(int(s.dur))])
def hz(m): return 440*2**((m-69)/12)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],btype='band',fs=SR,output='sos'),x,axis=0)
def lp(x,a,o=1): return sosfilt(butter(o,a,fs=SR,output='sos'),x,axis=0)
def pluck(rng,m,d=3.,bright=.5,bend=0.):     # 拨弦：一小段噪声在弦上来回跑；bend 半音数的下滑
    f=hz(m); p=SR/f; n=int(p); a=p-n; L=int(d*SR); ex=rng.uniform(-1,1,n); k=.25+.7*(1-bright)
    for _ in range(int(2+6*(1-bright))): ex=.5*(ex+np.roll(ex,1))
    ex-=ex.mean(); ex-=.55*np.roll(ex,int(n*.18)); x=np.zeros(L); x[:n]=ex/np.abs(ex).max(); g=.5**(1/(f*max(.35,1.9*(220/f)**.45)))
    den=np.zeros(n+3); den[0]=1; w=k*.5; den[n]-=g*(1-w)*(1-a); den[n+1]-=g*((1-w)*a+w*(1-a)); den[n+2]-=g*w*a
    y=lfilter([1.],den,x)
    if bend: t=np.arange(L)/SR; r=2**(bend*(1-np.exp(-t/.09))/12); q=np.cumsum(r); y=np.interp(q,np.arange(L),y,right=0)
    return y/np.abs(y).max()*np.minimum(1,np.arange(L)/40)*np.interp(np.arange(L),[0,L*.7,L],[1,1,0])
def flute(rng,m,d,vib=1.,slide=0.):          # 箫：正弦加气声
    n=int((d+.25)*SR); t=np.arange(n)/SR; f=hz(m+slide*np.exp(-t/.07)+.22*vib*np.sin(2*np.pi*5*t)*np.clip((t-.35)/.5,0,1)); ph=2*np.pi*np.cumsum(f)/SR
    e=np.clip(t/.14,0,1)**1.4*np.where(t>d,np.exp(-(t-d)/.08),1); a=bp(rng.normal(0,1,n),hz(m)*.9,min(hz(m)*2.6,15000))
    return (np.sin(ph)+.22*np.sin(2*ph)+.07*np.sin(3*ph)+a*.16)*e*.6
def drum(rng,f=62,d=1.4,hit=.5): n=int(d*SR); t=np.arange(n)/SR; ph=2*np.pi*np.cumsum(f*(1+.9*np.exp(-t/.03)))/SR; return np.sin(ph)*np.exp(-t/(d*.24))+lp(rng.normal(0,1,n),900)*np.exp(-t/.02)*hit
