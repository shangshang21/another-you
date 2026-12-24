# 《借一晚》配乐：慵懒爵士三重奏。曲子原创；蛋糕那一段借了一句《生日快乐》。三样乐器都是真人录音的采样：
#   钢琴 Salamander Grand Piano V3，Alexander Holm，CC BY 3.0（一台 Yamaha C5，十六种轻重）
#   低音提琴 Sneakybass，鼓刷 Swirly Drums，都是 Karoryfer Samples，CC0
# 方块、海、闹钟、鸟是算出来的。采样由 lib/play.py 弹，用法见那里。
import sys, subprocess, numpy as np
from pathlib import Path
D=Path(__file__).parent; sys.path.insert(0,str(D.parent/'lib'))
from snd import *
BPM=92; B=60/BPM; DUR=76*B; m=Mix(DUR,16); r=m.rng
E={}; _p=m.put
def put(t,x,v=1.,pan=0.,wet=.3): k=sys._getframe(1).f_code.co_name; E[k]=E.get(k,0)+float((np.asarray(x)**2).sum())*v*v; _p(t,x,v,pan,wet)
m.put=put
from play import Band
BD=Band(DUR,3); BD.inst('piano','SalamanderGrandPiano/Salamander Grand Piano V3.sfz',400); BD.inst('bass','karoryfer.sneakybass/Programs/02-sneakybass_pluck.sfz',64); BD.inst('drum','karoryfer.swirly-drums/Programs/Full_kit.sfz',128)
h=np.random.default_rng(7); SC=[]      # SC 是谱子：写下去的每个音，可以拿去和转录出来的音对照
BALLAD=lambda b: b<12 or 40<=b<56 or b>=60
def key(b,n,d,v,part,lag=0.):          # 真人的手：每个音早一点晚一点，轻一点重一点
    SC.append([round(b*B,3),int(n),round(d*B,3),part]); BD.on('piano',b*B+lag+h.normal(0,.006),n,d*B*.97,v+h.normal(0,.018))
def chord(b,ns,d,v=.42,roll=.014,lag=.010):   # 左手：轻，最上面那个音稍微亮一点；手指不是同时落下的
    for j,n in enumerate(ns): key(b,n,d,v*.86*(.88+.16*j/max(1,len(ns)-1)),'chord',lag+j*roll)
def sing(b,n,d,v,lag=None):            # 右手旋律：往后拖一点点，音越高、句子越往上，手越沉
    key(b,n,d*1.02,.36+v*.66+(n-76)*.004,'melody',(.030 if not BALLAD(b) else .018) if lag is None else lag)
def bass(b,n,d=1.,v=.8):      # 这套采样按低音提琴的记谱法标音，比实际高八度，所以加十二
    SC.append([round(b*B,3),int(n),round(d*B,3),'bass']); BD.on('bass',b*B-.004+h.normal(0,.004),n+12,d*B*.94,v*.80+h.normal(0,.03))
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
# 火车、蛋糕、早晨三段高八度弹，亮；开头和雪夜留在中间，轻。长一点的音前面带个倚音，亮的地方下面垫一个低八度
for b,n,d,v in M:
    up=16<=b<48 or 56<=b<69; n+=12*up; sing(b,n,d,v)
    if d>=.75 and b>4 and not 48<=b<56 and h.random()<.7: key(b-.11,n-1,.10,.40,'fill',.030)
    if up and d>=.8: key(b,n-12,d,.36+v*.12,'fill',.036)
# 旋律歇着的时候，右手随手接两句
for b0,ns,st,v in ((3.66,[64,67,72],1/3,.34),(10.,[79,77,74],1/3,.36),(20.66,[84,81],1/3,.38),(26.66,[82,79,77,74],1/3,.40),(32.9,[79],1,.30),(42.,[57,62,65,69],1/3,.28),(45.66,[65,70],1/3,.26),(48.5,[60,64,67],1/3,.22),(62.9,[69,67,64],1/3,.32),(64.33,[65,69,74],1/3,.32)):
    for i,n in enumerate(ns): key(b0+i*st,n,.9 if BALLAD(b0) else .4,v+.03*i,'fill',.016)
chord(70.5,C['F69'][1],5,.42,.027); key(70.5,41,5,.44,'chord'); key(70.5,29,5,.38,'chord'); key(72.66,84,2.5,.30,'fill'); key(73.33,81,2.5,.27,'fill'); key(74.,89,1.8,.22,'fill')
# 拆搭的时候：一路三连音跑上去
def run(b0,ns,v0=.34,v1=.56):
    for i,n in enumerate(ns): key(b0+i/3,n,.40,.30+v0*.35+(v1-v0)*.9*i/len(ns),'fill')
run(13,[62,65,69,72,74,77,81,79]); run(25,[60,64,67,69,72,76,79,77]); run(37,[84,81,79,77,75,74,72,69]); run(37+8/3,[67]); run(56,[58,62,65]); run(59.33,[77,81])
# 低音
W=[(0,41,3.4),(4,38,3.4),(8,43,1.8),(10,36,1.8),(40,34,3.4),(44,34,1.8),(46,39,1.8),(48,33,3.5),(60,41,3.5),(64,34,1.8),(66,34,.8),(67,41,.3)]
for b,n,d in W: bass(b,n,d,.7)
for i,n in enumerate([33,40,38,42, 43,46,50,46,36,40,43,40, 41,45,34,38, 41,45,48,45,36,40,43,40, 41,43,45,41]): bass(12+i,n,.86,.78)
[bass(56+i,n,.86,.8) for i,n in enumerate([43,46,36,40])]

# 踏板：慢的地方每换一个和弦换一次，声音连成一片；有律动的地方只踩和弦那一下
for b in (0,4,8,10.66,40,44,46.66,48,50,60,64,66): BD.pedal('piano',b*B-.01,0); BD.pedal('piano',b*B+.11,1)
for b in (12,52,67.2): BD.pedal('piano',b*B-.02,0)
for b in (14,16,20,24,26,32,36,38,56,58): BD.pedal('piano',b*B+.05,1); BD.pedal('piano',(b+.62)*B,0)
BD.pedal('piano',70.45*B,1)
# 鼓刷：有律动的地方才进来，雪夜那几小节全撤掉
def hit(b,n,v,d=.5,lag=0.): BD.on('drum',b*B+lag+h.normal(0,.005),n,d*B,max(.05,v+h.normal(0,.03)))
STIR,TAP,RIDE,FOOT,KICK=60,38,51,44,36
for b in range(8,72):
    q=1. if 12<=b<40 or 56<=b<60 else (.62 if 8<=b<12 or 40<=b<48 or 60<=b<67 else 0)
    if not q: continue
    hit(b,STIR,.42*q,.95)                                   # 刷子在鼓面上一圈一圈地搅
    hit(b,RIDE,(.40 if b%2 else .34)*q)
    if b%2: hit(b+.66,RIDE,.26*q); hit(b,FOOT,.42*q,.3)     # 二四拍踩镲
    if q==1:
        if b%4==0: hit(b,KICK,.22)
        if b%2 and h.random()<.55: hit(b+.66,TAP,.24,.3)
        if b%8==7: [hit(b+k/3,TAP,.24+.05*k,.3) for k in range(3)]
# 三个人录完，摆到台上：钢琴在中间，贝斯退半步，鼓刷最远
def loud(x): X=np.fft.rfft(x.mean(1)); f=np.fft.rfftfreq(len(x),1/SR)+1e-6; A=1.2589*12194**2*f**4/((f*f+20.6**2)*np.sqrt((f*f+107.7**2)*(f*f+737.9**2))*(f*f+12194**2)); return np.sqrt((np.fft.irfft(X*A,len(x))**2).mean())
P,Q,W_=(BD.render(k) for k in('piano','bass','drum')); g=.027/loud(P)
m.put(0,P*g,1.,wet=.17); m.put(0,Q*(.027*10**(-13/20)/loud(Q)),1.,wet=.05); m.put(0,W_*(.027*10**(-15/20)/loud(W_)),1.,wet=.12)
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
    for k in range(4): wood(b*B+k*.009+r.uniform(0,.006),r.uniform(260,420),.027,r.uniform(-.3,.3))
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
(D/'out').mkdir(exist_ok=True); import json; (D/'out/score.json').write_text(json.dumps(SC)); m.out(str(D/'out/music.wav'),room=1.5,tone=6500,fade=1.3,drive=.22,comp=.10)      # 压缩和失真都开到很小：以前开太大，等于拿砂纸蹭真琴
# 最后只把整体音量抬到手机上正常听的响度，偶尔冒尖的地方轻轻按住
import re; w=D/'out/music.wav'; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run([FF,'-hide_banner','-i',str(w),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
t=D/'out/m2.wav'; subprocess.run([FF,'-v','error','-y','-i',str(w),'-af',f'volume={-16.5-I:.2f}dB,alimiter=limit=.88:attack=6:release=120:level=0','-ar',str(SR),'-c:a','pcm_s16le',str(t)],check=True); t.replace(w); print('响度',I,'抬',round(-16.5-I,1))

print({k:round(10*np.log10(v)) for k,v in E.items()})
