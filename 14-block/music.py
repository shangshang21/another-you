# 《借一晚》配乐：慵懒爵士三重奏。钢琴是真琴的采样（Salamander Grand Piano, Alexander Holm, CC BY 3.0），
# 低音提琴、刷子、方块落下的声音都是算出来的。曲子原创；蛋糕那一段借了一句《生日快乐》。
import sys, subprocess, numpy as np
from pathlib import Path
D=Path(__file__).parent; sys.path.insert(0,str(D.parent/'lib'))
from snd import *
BPM=92; B=60/BPM; DUR=76*B; m=Mix(DUR,16); r=m.rng
E={}; _p=m.put
def put(t,x,v=1.,pan=0.,wet=.3): k=sys._getframe(1).f_code.co_name; E[k]=E.get(k,0)+float((np.asarray(x)**2).sum())*v*v; _p(t,x,v,pan,wet)
m.put=put
KEY={'C':0,'Ds':3,'Fs':6,'A':9}; S={}
for f in (D.parent/'samples'/'piano').glob('*.mp3'):
    n=f.stem; k=n.rstrip('0123456789'); mi=KEY[k]+12*(int(n[len(k):])+1)
    x=np.frombuffer(subprocess.run([FF,'-v','error','-i',str(f),'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
    a=np.abs(x).max(1); i=np.argmax(a>a.max()*.02); S[mi]=x[max(0,i-60):]
SC=[]      # 谱子：写下去的每个音，可以拿去和转录出来的音对照
def piano(b,n,d,v=.6,pan=None,wet=.22,strict=False,gain=1.,part='fill'):
    SC.append([round(b*B,3),int(n),round(d*B,3),part])
    k=min(S,key=lambda q:abs(q-n)); s=S[k]; rt=2**((n-k)/12); L=int(min(len(s)/rt-2,(d*B+.9)*SR)); q=np.arange(L)*rt; i=q.astype(int); fr=(q-i)[:,None]; y=s[i]*(1-fr)+s[i+1]*fr
    y=y*np.where(np.arange(L)<d*B*SR,1,np.exp(-(np.arange(L)-d*B*SR)/SR/.16))[:,None]
    y=lp(y,2600+12000*v**1.3)*v**1.1*1.35*gain; t=b*B+(0 if strict else .012+r.normal(0,.005)); m.put(t,y*[1-.25*(n-60)/40,1+.25*(n-60)/40],1.,wet=wet)
def chord(b,ns,d,v=.42,roll=.012):
    for j,n in enumerate(ns): piano(b+j*roll/B,n,d,v*(.9+.12*(j==len(ns)-1)),wet=.2,gain=.62,part='chord')
def bass(b,n,d=1.,v=.8):
    SC.append([round(b*B,3),int(n),round(d*B,3),'bass'])
    x=pluck(r,n,1.6,bright=.16); t=np.arange(len(x))/SR; x=lp(x,900)+.55*np.sin(2*np.pi*hz(n)*t)*np.exp(-t/.5); x*=np.where(t<d*B,1,np.exp(-(t-d*B)/.05)); k=lp(m.noise(.02),1800)*np.exp(-np.arange(int(.02*SR))/SR/.004)*.10; x[:len(k)]+=k; m.put(b*B+.004,x,v*.17,wet=.05)      # 贝斯要退在后面：它一响，人耳就只听见它，钢琴像只剩一个低音键
def brush(b,v=.5,long=False):
    n=int((.34 if long else .10)*SR); t=np.arange(n)/SR; x=bp(r.normal(0,1,n),2600,9500)*(np.clip(t/.05,0,1)*np.exp(-t/.12) if long else np.exp(-t/.028)); m.put(b*B,x,v*.10,pan=.2,wet=.12)
def ride(b,v=.5):
    t=np.arange(int(.7*SR))/SR; x=sum(np.sin(2*np.pi*f*t+p)*np.exp(-t/.22) for f,p in((3170,1),(4310,2),(5870,3),(7390,1.4)))*.3+bp(r.normal(0,1,len(t)),6000,12000)*np.exp(-t/.05); m.put(b*B,x,v*.035,pan=-.25,wet=.2)
def wood(t,f,v=1.,pan=0.,wet=.18):
    n=int(.09*SR); q=np.arange(n)/SR; x=np.sin(2*np.pi*f*q)*np.exp(-q/.014)+.5*np.sin(2*np.pi*f*2.71*q)*np.exp(-q/.006)+.25*r.normal(0,1,n)*np.exp(-q/.0022); m.put(t,x,v,pan,wet)
C=dict(F=(41,[57,60,64,67]),Dm=(38,[53,57,60,64]),Gm=(43,[53,58,62,69]),C13=(36,[52,57,58,62]),Am=(45,[55,60,64,67]),D7=(38,[54,60,63,69]),Bb13=(34,[56,62,67]),F13=(41,[51,57,62,67]),Bb=(34,[50,57,60,65]),Bbm=(34,[49,55,60,65]),Eb9=(39,[55,61,65]),Db=(37,[53,59,63,67]),F69=(41,[55,57,60,62,67]))
# 和弦：第几拍、哪个、多长、多重
for b,c,d,v in [(0,'F',3.6,.34),(4,'Dm',3.6,.32),(8,'Gm',1.5,.40),(10.66,'C13',1.2,.36),(12,'Am',.5,.42),(12.66,'Am',.6,.34),(14,'D7',.5,.44),(15.66,'D7',.3,.4),(16,'Gm',1.4,.42),(18.66,'Gm',.5,.36),(20,'C13',1.4,.42),(22.66,'C13',.5,.38),
  (24,'F',.5,.42),(24.66,'F',.5,.34),(26,'Bb13',.5,.44),(27.66,'C13',.3,.42),(28.66,'F',.4,.34),(30.66,'F',.4,.34),(32,'C13',.6,.4),(33.66,'C13',.4,.34),(35,'C13',.4,.34),(36,'F13',.5,.42),(36.66,'F13',.5,.34),(38,'F13',.5,.44),(39.66,'F13',.3,.42),
  (40,'Bb',3.4,.40),(44,'Bbm',2.4,.36),(46.66,'Eb9',1.2,.30),(48,'Am',3.5,.20),(50,'D7',2.0,.16),(56,'Gm',.5,.42),(56.66,'Gm',.5,.34),(58,'C13',.5,.44),(59.66,'C13',.3,.42),(60,'F',3.7,.38),(64,'Bb',1.8,.32),(66,'Bbm',.9,.30),(67,'F',.25,.46)]: chord(b,C[c][1],d,v)
chord(52,C['Db'][1],.5,.5,0);chord(53,C['Db'][1],.5,.5,0);chord(54,C['Db'][1],.8,.55,0)
# 旋律
M=[(1.66,72,.9,.44),(2.66,69,1.6,.40),(5,72,.6,.42),(5.66,74,.9,.46),(6.66,69,1.4,.40),(8,67,.6,.5),(8.66,70,.35,.5),(9,72,1.5,.55),(11,74,.6,.5),(11.66,69,.4,.45),
 (17,74,.8,.62),(18,72,.8,.58),(19,70,.8,.58),(20,69,.8,.62),(21,67,.8,.56),(22,69,.6,.5),(22.66,72,.35,.5),(23,76,.9,.56),
 (28,72,.55,.56),(28.66,72,.3,.5),(29,74,.9,.6),(30,72,.9,.56),(31,77,.9,.62),(32,76,1.7,.58),(34,72,.55,.54),(34.66,72,.3,.5),(35,74,.7,.58),(35.66,79,.4,.6),
 (41,77,1.5,.56),(42.66,76,.35,.48),(43,74,.9,.5),(44,72,.9,.48),(45,73,1.5,.5),(46.66,70,.35,.42),(47,67,1.,.42),(49.5,69,2.5,.30),(50,72,2.,.30),(50.5,76,1.5,.32),(51,81,1.,.34),
 (57,74,.8,.62),(58,72,.6,.58),(58.66,74,.35,.5),(59,76,.6,.56),(61.5,81,.6,.46),(62,79,.6,.44),(62.5,76,.6,.42),(63,72,1.4,.44),(65.66,69,.35,.38),(66,70,.6,.42),(66.66,73,.35,.42),(67,77,.25,.6),(69.5,72,5,.46),(70.16,74,4.5,.48),(70.5,79,4.5,.50)]
# 火车、蛋糕、早晨三段高八度弹，亮；开头和雪夜留在中间，轻。长一点的音前面带个倚音
for b,n,d,v in M:
    up=16<=b<48 or 56<=b<69; n+=12*up; piano(b,n,d,v,gain=1.45 if up else 1.75,part='melody')
    if d>=.75 and b>4 and not 48<=b<56: piano(b-.13,n-1,.10,v*.6,gain=1.2)
    if up and d>=.8: piano(b+.01,n-12,d,v*.55,gain=1.)
chord(70.5,C['F69'][1],5,.40,.05); piano(70.5,41,5,.5); piano(70.5,29,5,.4); piano(72.66,84,2.5,.26); piano(73.33,81,2.5,.22)
# 拆搭的时候：一路三连音跑上去
def run(b0,ns,v0=.34,v1=.56):
    for i,n in enumerate(ns): piano(b0+i/3,n,.45,v0+(v1-v0)*i/len(ns),strict=True,gain=1.25)
run(13,[62,65,69,72,74,77,81,79]); run(25,[60,64,67,69,72,76,79,77]); run(37,[84,81,79,77,75,74,72,69]); run(37+8/3,[67]); run(56,[58,62,65]); run(59.33,[77,81])
# 低音
W=[(0,41,3.4),(4,38,3.4),(8,43,1.8),(10,36,1.8),(40,34,3.4),(44,34,1.8),(46,39,1.8),(48,33,3.5),(60,41,3.5),(64,34,1.8),(66,34,.8),(67,41,.3)]
for b,n,d in W: bass(b,n,d,.7)
for i,n in enumerate([33,40,38,42, 43,46,50,46,36,40,43,40, 41,45,34,38, 41,45,48,45,36,40,43,40, 41,43,45,41]): bass(12+i,n,.86,.78)
[bass(56+i,n,.86,.8) for i,n in enumerate([43,46,36,40])]

# 刷子：有律动的地方才进来，雪夜那几小节全撤掉
for b in range(8,72):
    q=1. if 12<=b<40 or 56<=b<60 else (.55 if 8<=b<12 or 40<=b<48 or 60<=b<67 else 0)
    if q:
        ride(b,q); 
        if b%2: ride(b+.66,q*.7); brush(b,q,True)
        else: brush(b+.66,q*.5)
# 方块：拆的时候松开，搭的时候落下。和画面用同一套三连音
for T0,back in((12,0),(24,0),(36,0),(56,1)):
    for i in range(230):
        o=r.random(); st=round(o*6.4)/3*.92; land=st+1.70+r.random()*.25; p=r.uniform(-.7,.7)
        wood((T0+st)*B+r.uniform(0,.05),r.uniform(500,900),.010,p); wood((T0+land)*B+r.uniform(-.012,.03),r.choice([523,587,698,784,880,1047,1175]),.022+.02*r.random(),p)
    n=int(4*B*SR); t=np.linspace(0,1,n); x=bp(m.noise(4*B)[:n],250,1900)*np.sin(np.pi*t)**1.5; m.put(T0*B,x[:,None]*np.c_[.5+.5*np.sin(t*14),.5-.5*np.sin(t*14)],.075,wet=.25)
# 小橙块跳：落地一声木头，起跳轻轻一声“啵”
for b in(7,8,10,11,13,14,15,16,18,26,28,29,38,40,46,56,57,58,59,61.5,63,64.2,67):
    wood(b*B,660 if b!=67 else 520,.13,.1); n=int(.09*SR); t=np.arange(n)/SR; m.put((b-.72)*B,np.sin(2*np.pi*np.cumsum(420+2600*t)/SR)*np.exp(-t/.03),.045,.1)
# 字落下来
for b in(0,.66,1,8,8.66,9,28,28.66,30,30.66,31,41,41.66,42.66,57,58,61.5,62,62.5,63,69.5,70.16,70.5):
    for k in range(4): wood(b*B+k*.009+r.uniform(0,.006),r.uniform(260,420),.055,r.uniform(-.3,.3))
# 海、车轮、雪夜、闹钟、早晨的鸟
n=int(11*B*SR); t=np.arange(n)/SR; sea=lp(r.normal(0,1,(n,2)),700)*(.6+.4*np.sin(2*np.pi*t/3.1))[:,None]*np.interp(t,[0,1,n/SR-1.2,n/SR],[0,1,1,0])[:,None]; m.put(15*B,sea,.075,wet=.1)
for i in range(16,25):
    for o in(0,.16): m.put((i+o)*B,lp(m.noise(.12),420)*np.exp(-np.arange(int(.12*SR))/SR/.03),.10,-.2)
for b in(16.2,): 
    n=int(1.0*SR); t=np.arange(n)/SR; e=np.interp(t,[0,.05,.75,1],[0,1,.8,0]); m.put(b*B,sum(np.sin(2*np.pi*f*t+.4*np.sin(2*np.pi*5.5*t)) for f in(523,659,784))*e+bp(r.normal(0,1,n),900,3000)*e*.3,.022,-.4,.8)
for b in(52,53,54):
    n=int(.62*SR); t=np.arange(n)/SR; m.put(b*B,(np.sin(2*np.pi*2093*t)+.6*np.sin(2*np.pi*2637*t)+.3*np.sin(2*np.pi*4186*t))*(.5+.5*np.sign(np.sin(2*np.pi*22*t)))*np.exp(-t/.35),.045,.1,.3)
for t0 in(60.8,61.2,63.6,65.1,65.4,68.3,68.7,71.0):
    for k in range(r.integers(2,5)):
        n=int(.07*SR); t=np.arange(n)/SR; f=r.uniform(3000,4300); m.put(t0*B+k*.11,np.sin(2*np.pi*(f*t+r.uniform(-5000,9000)*t*t))*np.sin(np.pi*t/.07),.016,r.uniform(-.7,.7),.6)
(D/'out').mkdir(exist_ok=True); import json; (D/'out/score.json').write_text(json.dumps(SC)); m.out(str(D/'out/music.wav'),room=1.3,tone=5200,fade=1.3,drive=.75,comp=.25)

print({k:round(10*np.log10(v)) for k,v in E.items()})
