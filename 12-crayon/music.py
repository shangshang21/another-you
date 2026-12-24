# 《你不上班》换真乐器：一群小孩围着玩。一个吹高音竖笛（小学课上那种），一个扫三弦琴，一个敲马林巴，剩下的拍手、拍腿、跺脚。
# 旋律是原来那条，C 大调，120 拍，扫弦的后半拍故意懒一点。二十六种狗叫一声没动：点名册那句，旋律还是狗唱的，马林巴在底下轻轻扶着。
# 跑过别的纸，同一条旋律换那张纸的乐器：水墨是低音竖笛和筝，格子是木琴，霓虹是萨克斯，灯塔是口琴。都是真的，没有合成器。
#   竖笛、三弦扫弦琴、马林巴、木琴、筝、口琴、三角铁、雪橇铃、铃鼓、沙锤、拍手、大鼓 VCSL，CC0；拍腿跺脚 body_percussion，CC0；萨克斯 MTG Solo Sax，CC BY
import os,sys,json; H=os.path.dirname(os.path.abspath(__file__)); L=os.path.expanduser('~/.earshot/samples/'); os.environ['EARSHOT_HOME']=L
sys.path[:0]=[os.path.join(H,'..','lib'),os.path.join(H,'..','lib')]
from snd import *; from earshot import Band,level,ride; from earshot.band import room,master,write
D=48; B=.5; M=Mix(D+1,1); K=Mix(D+1,1); R=M.rng; b=Band(D,2,seed=27); VC=L+'VCSL/'; ST=VC+'Idiophones/Struck Idiophones/'
bd=VC+'Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_v'; s='<global>\nloop_mode=one_shot\n'
for lo,hi,v in((0,45,2),(46,80,3),(81,108,5),(109,127,7)):
    for a in(1,2): s+=f'<region> sample={bd}{v}_rr{a}_Sum.wav lokey=36 hikey=84 pitch_keycenter=60 lovel={lo} hivel={hi} seq_length=2 seq_position={a}\n'
open(H+'/out/drum.sfz','w').write(s)
for k,i in dict(di='recorder-soprano',d2='recorder-soprano',xian='strumstick',ma='marimba',clap='hand-claps',body='body',drum=H+'/out/drum.sfz',tri='triangle',sleigh='sleigh-bells',tamb='tambourine',shk='shaker',wood='woodblock',xiao='recorder-bass',zh='dan-tranh',xy='xylophone',sax='sax-alto',har='harmonica',ring='triangle',two='hand-claps').items(): b.add(k,i)
def x_(d): n=int(d*SR); return n,np.arange(n)/SR
# ══ 乐器
DI,D2=[],[]
def rec(t,m,d,v=.6): DI.append((t+.015,m,d,v))
def rec2(t,m,d,v=.5): D2.append((t+.034,m,d,v))                                             # 第二个小孩，慢半步，音也没他准
def pl(t,m,v=.5,d=1.2,part='xian'): b.note('xian',t,m,d,v,.007,part=part)
def ma(t,m,v=.5,part='marimba'): b.note('ma',t,m,.6,v,.006,part=part)
CH={'C':(48,60,64,67),'F':(53,60,65,69),'G':(55,59,62,67),'G7':(55,62,65,71),'Am':(57,60,64,69),'E':(52,59,64,68)}
def strum(t,c,v=.5,up=0,d=.8,sp=.014): [pl(t+i*sp*R.uniform(.7,1.4),m,v*(.8 if up else 1)*(1.08 if i==0 and not up else 1),d) for i,m in enumerate(CH[c][:0:-1] if up else CH[c])]
def clap(t,v=.7): b.note('clap',t,60,.3,v,.008)
def knee(t,v=.6): b.note('body',t,int(R.choice([42,43,44,45])),.3,v,.008)                    # 拍腿
def snap(t,v=.6): b.note('body',t,51,.3,v,.004)
def stomp(t,v=.7,k=66): b.note('body',t,int(R.choice([38,39])),.4,v,.005); b.note('drum',t,k,.5,v,.004)
def tok(t,v=.5,k=62): b.note('wood',t,k,.2,v,.003)
def pat(t,v=.4,k=None): b.note('body',t,k or int(R.choice([43,47,48])),.2,v,.004)             # 爪子落地
# ══ 蜡笔、门、滑音哨、嚼：算出来的，压在后面
def scr(t,d,rate=9,v=.2,lo=1500,hi=7500,pan=0,acc=0,low=0):
    n,x=x_(d); p=np.cumsum(rate*(1+acc*x/d))/SR; e=(.18+.82*np.abs(np.sin(np.pi*p))**.8)*np.interp(x,[0,.02,d-.03,d],[0,1,1,0]); g=R.normal(0,1,n)*(1+1.4*(R.random(n)>.985)); y=bp(g,lo,hi,1)*e
    if low: y+=bp(R.normal(0,1,n),180,700,1)*e*low
    M.put(t,y,v,pan,.08)
def sw(t,d=.3,v=.2,a=500,c=5000,pan=0,up=0): n,x=x_(d); u=x/d; M.put(t,bp(R.normal(0,1,n),a,c,1)*(np.sin(np.pi*u)**1.5 if not up else u**2*np.clip((1-u)*12,0,1)),v,pan,.2)
_s=Band(9,1); _s.add('r','recorder-soprano'); _s.note('r',.1,84,8,.7,0); W0=_s.render('r').mean(1)[int(.3*SR):]; W0/=np.sqrt((W0[:SR]**2).mean())*1.6
def wh(t,d,pts,v=.13,pan=0): n,x=x_(d); f=np.interp(x/d,np.linspace(0,1,len(pts)),pts); M.put(t,np.interp(np.cumsum(f/1046.5),np.arange(len(W0)),W0)*np.interp(x,[0,.02,d-.04,d],[0,1,1,0]),v,pan,.3)      # 滑音哨：把真竖笛的长音当橡皮筋拽
def pop(t,f=420,v=.4,pan=0): n,x=x_(.13); M.put(t,np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.clip(x/.05,0,1)))/SR)*np.exp(-x/.028)*np.clip(x/.0015,0,1),v,pan,.25)
def creak(t,d,a,c,v=.16,pan=0): n,x=x_(d); f=a*(c/a)**(x/d)*(1+.05*np.sin(2*np.pi*9*x)); M.put(t,bp(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),500,2400,1)*np.sin(np.pi*x/d)**.6*(.6+.4*np.sin(2*np.pi*31*x)),v*.7,pan,.2)
def squeak(t,v=.3,up=1): n,x=x_(.16); f=1250+650*up*np.sin(np.pi*x/.16); M.put(t,(np.sin(2*np.pi*np.cumsum(f)/SR)+.4*np.sin(4*np.pi*np.cumsum(f)/SR))*np.sin(np.pi*x/.16)**.7+bp(R.normal(0,1,n),1500,5000,1)*np.sin(np.pi*x/.16)*.3,v,0,.25)
def crunch(t,v=.2): [M.put(t+R.uniform(0,.04),bp(R.normal(0,1,1400),800,4600,1)*np.exp(-np.arange(1400)/300),v,R.uniform(-.7,.7),.1) for _ in range(6)]
# ══ 狗叫：原样。声带锯齿波过两个会动的口形，"呜—汪"
def bark(t,m,d=.17,v=.34,pan=0,q=1.,ro=.1,bend=1.,f1=(480,980,560),f2=(1000,1750,1150),trem=0,hold=0):
    n,x=x_(d+.05); u=np.clip(x/d,0,1); c=np.interp(u,[0,.22,.55 if not hold else .8,1],[-3.5*bend,.4*bend,0,-4.5*bend]); f=hz(m+c+R.normal(0,.05)); ph=2*np.pi*np.cumsum(f)/SR
    A=np.interp(u,[0,.35,1],np.array(f1)*q); C=np.interp(u,[0,.35,1],np.array(f2)*q); s=0
    for h in range(1,23):
        F=f*h; s=s+np.sin(h*ph+h*.3)/h**.55*(1/(1+((F-A)/(A*.22))**2)+.65/(1+((F-C)/(C*.16))**2)+.12/(1+((F-3000*q)/600)**2)+.3*(h==1)+.1*(h==2))*(F<15000)
    s+=bp(R.normal(0,1,n),500,3500,1)*ro*2; e=np.clip(x/.012,0,1)*np.interp(u,[0,.3,.7,1],[.75,1,.8,0])*np.where(x>d,np.exp(-(x-d)/.012),1)
    if trem: e=e*(.55+.45*np.sin(2*np.pi*trem*x))
    K.put(t,lp(np.tanh(s*1.3)*e,3200,1)*1.25,v,pan,.16)
def baa(t,v=.5,d=.42): bark(t,64,d,v,0,1.05,.06,.35,(620,760,640),(1500,1850,1600),11,1)
#      音高差、长、口形大小、沙哑（每条狗一副嗓子）
VO=[(0,.15,1.1,.1),(0,.13,1.,.05),(0,.15,1.25,.02),(0,.3,1,0),(0,.32,.8,.1),(-12,.2,.75,.12),(0,.14,.95,.05),(0,.13,1.1,.1),(0,.12,1.2,.05),(0,.15,1.,.2),(0,.2,.6,.02),(12,.09,1.5,.02),(-5,.18,.85,.2),(12,.08,1.6,.05),(-24,.24,.6,.25),(12,.07,1.7,0),(-7,.22,.8,.05),(0,.17,.9,.3),(0,.13,.8,.1),(0,.14,1.2,.02),(0,.11,1.3,.05),(-5,.16,1.,.35),(0,.12,1.1,.05),(0,.14,1.15,.1),(0,.13,1.,.05),(12,.12,1.4,.02)]
def dog(i,t,m=67,v=.3,pan=0):
    if i==3: return baa(t,v*1.3,.3)
    k,d,q,ro=VO[i]; bark(t,m+k,d,v,pan,q,ro)
# ══ 主旋律（音，拍）
A1=[(76,1),(79,1),(79,.5),(81,.5),(79,1),(76,1),(72,1),(74,2)]
def play(t,notes,f=None,k=B,leg=.86,**kw):
    for m,l in notes: (f or rec)(t,m,l*k*leg,**kw); t+=l*k
def comp(t0,chs,v=.46,clp=0.,kn=0.):                                                         # 一个和弦两拍：下——下上，后半拍懒一点
    for i,c in enumerate(chs):
        t=t0+i*2*B; strum(t,c,v); strum(t+B,c,v*.72,0,.4); strum(t+1.6*B,c,v*.60,1,.4)
        ma(t,CH[c][0],.52); ma(t+B,{48:55,53:48,55:50,57:52,52:47}[CH[c][0]],.40)
        if kn: knee(t,kn); knee(t+1.6*B,kn*.6)
        if clp: clap(t+B,clp)
# ── 1 闹钟
scr(.02,.34,3,.26); scr(.28,.2,9,.18); scr(.62,.24,12,.22); pl(.0,60,.5); pl(.5,67,.46)
b.note('ring',.95,68,.74,1.,0); [b.note('sleigh',.95+i*.09,60,.08,.7,.002) for i in range(8)]                         # 铃：三角铁轮着敲
scr(1.7,.75,13,.42,900,6000,0,.5,.6); tok(2.43,.5); tok(2.53,.45,60); stomp(2.64,.5,72)
b.note('sleigh',2.92,62,.35,.6); dog(0,3.22,67,.5)
# ── 2 画太阳：笛子跟着圈往上爬
scr(3.52,1.58,4.4,.17,1200,6500,.1,.35,.25)
for i,m in enumerate((72,74,76,74,76,79,76,79,81,79,83)): rec(3.55+i*.142,m,.122,.60+.015*i)
strum(5.12,'C',.62,0,1.8,.022); rec(5.12,84,.30,.68); clap(5.12,.5); scr(5.12,.33,15,.16); dog(0,5.2,72,.24,.4); wh(5.45,.45,[700,1150,650,1000,800],.10); tok(5.86,.4); tok(5.93,.45,60)
# ── 3 开门。拍两下手。静
pop(6.0,300,.3); creak(6.26,.2,240,520,.13); pop(6.46,520,.25); [b.note('two',t+o,k,.3,1.,0) for t in(6.49,6.74) for o,k in((0,61),(.004,60))]; tok(7.0,.3); tok(7.17,.3)
n,x=x_(.42); M.put(7.1,lp(R.normal(0,1,n),120,2)*(x/.42)**1.5*3.5,.6,0,.1); [pat(7.14+i*.035,.12+.03*i) for i in range(10)]
# ── 4 四面八方：笛子喊半句，空半拍留给狗
for t,c,q in((7.5,'C',(72,76,79)),(8.5,'F',(77,81,84)),(9.5,'G',(79,83,86))):
    comp(t,[c],.48,.55,.45); [rec(t+i*.25,m,.20 if i<2 else .34,.58) for i,m in enumerate(q)]
strum(10.5,'G7',.50); ma(10.5,55,.5); stomp(10.5,.4)
for i,t0 in enumerate((0,.12,.25,.37,.5,.62,.74)): pop(7.5+t0,340+60*i,.32,(-1)**i*.4)
for i,(d,t0) in enumerate(((14,.38),(17,.52),(13,.63),(9,.77),(22,.9))): dog(d,7.5+t0,[72,67,72,64,76][i],.26,(-1)**i*.5); pat(7.5+t0,.4)
for i,t0 in enumerate((0,.28,.54)): wh(8.5+t0,.4,[1300-140*i,420],.055,-.4+i*.3); sw(8.5+t0,.4,.06,900,4000)
dog(1,8.56,64,.24,-.5); dog(7,8.8,69,.2); dog(19,9.0,72,.2,.3); dog(23,9.25,76,.2,.4)
for i,(d,t0) in enumerate(((11,0),(3,.09),(15,.18),(24,.27),(21,.34),(26,.42),(18,.47),(8,.52))): pop(9.5+t0,500+50*i,.18,(-1)**i*.5); (dog(d,9.53+t0,[67,71,74,77,62,0,79,83][i],.22,(-1)**i*.5) if d<26 else squeak(9.5+t0,.08))
wh(10.22,.28,[500,1600],.09); sw(10.25,.3,.18,600,6000); [scr(10.5+i*.045,.06,16,.12,900,5000,(-1)**i*.7) for i in range(14)]
dog(23,10.72,69,.26,-.4); dog(20,10.86,74,.24,.5); dog(6,11.0,67,.24,.3); dog(2,11.12,79,.2,-.4); bark(11.2,55,.3,.28,0,.8,.1,1,hold=1)
# ── 5 狗山
for i in range(22): t=11.5+.44*(i/22)**.8; dog(i,t,[60,64,67,72,76,79][i%6],.16,R.uniform(-.8,.8)); (pat(t+.02,.4) if i%2 else None)
stomp(11.95,1.,58); [ma(11.95+i*.03,m,.55-.04*i) for i,m in enumerate((67,60,55,48))]; sw(11.95,.35,.25,200,2500); pop(12.23,620,.25); pop(12.5,360,.32); wh(12.5,.16,[500,1000],.08); squeak(12.87,.16); pl(12.87,79,.4)
# ── 6 点名：主旋律第一次完整地唱
comp(13,['C','G','F','C','G7'],.46,.55,.42); play(13,A1+[(76,1),(79,1)],v=.64)
creak(13.5,.16,300,190,.14); bark(13.62,57,.13,.2,.2,1.,.05); baa(14.42,.62,.4); dog(24,14.86,76,.16,-.5); wh(15.36,.25,[600,1500,700],.09); pat(15.6,.7); tok(15.82,.4)
bark(16.03,58,.82,.3,0,.85,.08,.5,(420,620,900),(850,1000,1700),0,1); [pat(16.1+i*.18,.25) for i in range(4)]
b.note('tri',17.0,69,.2,.6); [pat(17.05+i*.068,.3) for i in range(8)]; sw(17.58,.12,.15,1500,7000); dog(1,17.72,64,.38)
# ── 7 点名册：二十六声狗叫唱一句，缺最后一个音
stomp(18,.8); strum(18,'C',.55); [dog(i,18+j*.02,[60,64,67,72,76,60,67][j],.13,-.6+j*.2) for j,i in enumerate((0,6,3,2,5,4,1))]
MEL=[72,76,79,76, 77,81,84,81, 79,83,86,83, 84,88,84,79, 81,77,74]; IDS=[7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25]
for j,(i,m) in enumerate(zip(IDS,MEL)): t=18.125+j*.125; mm=m-12 if VO[i][0]<=0 else m-24; k,d,q,ro=VO[i]; bark(t,mm+max(k,-12)*(k%12==0),min(d,.15),.42,-.6+(j%5)*.3,q,ro,.6); ma(t,m,.78)
for i,c in enumerate(('C','F','G','C','F')): t=18+i*.5; (strum(t,c,.42,0,.4) if i else None); ma(t,CH[c][0],.5); clap(t+.25,.45); (knee(t,.45) if i else None)
pop(20.48,520,.28,.4); tok(21.16,.42); tok(21.27,.36,60); scr(21.42,.2,9,.22,1500,7000,.3); rec(21.45,84,.40,.62); ma(21.45,84,.5); ma(21.45,72,.45); b.note('tri',21.45,65,1.2,.5); squeak(21.5,.06)
# ── 8 吃饭：嚼就是鼓点
for i in range(3): t=22+i*.5; sw(t,.22,.10,1500,7000); crunch(t+.27,.3); crunch(t+.4,.13); knee(t,.55); knee(t+.27,.35)
strum(22,'F',.46); strum(23,'G7',.46); ma(22,53,.5); ma(22.5,48,.4); ma(23,55,.5)
play(22,[(81,.5),(79,.5),(81,.5),(84,.5),(83,.5)],v=.56); wh(23.26,.22,[300,900],.09)
# ── 9 丢球
[b.note('shk',23.5+i*.0625,66+i%2,.06,.25+.07*i,.002) for i in range(8)]; wh(23.55,.42,[420,520,700],.07)
sw(23.98,.4,.35,500,8000,.3); clap(24.0,.6); wh(24.0,.44,[620,900,1200,1700,1250,900,1500,1900],.15,.4)
for i in range(30): t=24.12+.78*(i/30)**.9; pat(t,.35+.3*np.sin(np.pi*i/30))
[ma(24.12+i*.125,m,.42) for i,m in enumerate((60,64,67,64,72,67))]
for i in range(9): dog([5,9,7,20,23,13,8,14,10][i],24.12+i*.07,[60,67,72,76,64,72,69,72,67][i],.2,-.3+i*.12)
bark(24.97,72,.14,.26,0,1.25,.02,-.8)                                                          # 朝后的那条：嗯？
for i,m in enumerate((72,71,69,67,66,65,64,62)): pl(25.12+i*.105,m,.50-.02*i,.14,'melody'); pat(25.14+i*.105,.18)
# ── 10 少了一条
strum(26,'C',.48); stomp(26,.55,68); [(dog(i,26.03+j*.125,[60,64,67][j]+7,.24,-.4+j*.25),ma(26.03+j*.125,[72,76,79][j],.42)) for j,i in enumerate((8,20,22))]
[ma(26.95+.02*i,m,.5) for i,m in enumerate((57,60,63))]; b.note('drum',26.95,60,.6,.35); tok(27.25,.26)
# ── 11 满村找：同一条旋律，小调
for t,c in((27.5,'Am'),(28.0,'E'),(28.5,'Am'),(29.0,'E')): strum(t,c,.42,0,.3); ma(t,CH[c][0],.45); (snap(t+.25,.6) if t<29 else None)
play(27.5,[(72,.5),(76,.5),(75,.5),(76,.5),(77,.5),(76,.5)],v=.56)
for i,o in enumerate((0,.17,.34)): bark(27.62+o,60,.2,.2*.55**i,.3*(-1)**i,.7,.02,.4,(300,380,300),(700,800,700))
pop(28.05,260,.4); creak(28.03,.15,200,420,.1); dog(11,28.22,72,.24,.1); dog(21,28.32,67,.2,.3); creak(28.8,.48,150,520,.16)
pop(29.28,210,1.0); pop(29.29,420,.5); stomp(29.28,.5,76); wh(29.34,.25,[1500,380],.12); stomp(29.6,.8,58); scr(29.38,.88,6.5,.40,500,4200,0,.1,.9)
for i,m in enumerate((69,67,64,62,60,57,55,52)): ma(29.75+i*.095,m,.50-.03*i)
# ── 12 纸边：几乎没有声音
stomp(31.2,.62,76); pat(31.29,.4); wh(31.62,.26,[500,900,600],.05,-.2); stomp(31.9,.55,78); stomp(32.4,.72,72)
# ── 13 哇：所有人一起
sw(32.42,.5,.30,300,9000,0,1); [ma(32.62+i*.045,m,.40+.03*i) for i,m in enumerate((60,64,67,72,76,79,84))]
W3=[(76,1),(79,1),(79,.5),(81,.5),(84,1.9)]; play(33,W3,v=.78); play(33,[(72,1),(76,1),(76,.5),(77,.5),(79,1.9)],rec2,v=.6); play(33,W3,lambda t,m,d:ma(t,m,.55))
for i,c in enumerate(('C','F')): t=33+i; comp(t,[c],.60,.75,.6); strum(t+.28,c,.40,1,.3); stomp(t,.8); stomp(t+.5,.45,70); [b.note('tamb',t+q,60 if q%.5 else 62,.2,v_,.004) for q,v_ in((0,.4),(.25,.6),(.5,.4),(.75,.6))]
strum(35,'G7',.58); strum(35.28,'G7',.44,1); stomp(35,.7); ma(35,55,.55); clap(35.25,.7)
[dog([5,9,7,20,23,13,8,11][i],33.25+i*.25,[60,67,72,64,67,72,71,74][i],.13,(-1)**i*.6) for i in range(8)]; scr(33.0,1.5,5,.07,1500,7000,.5)
# ── 14 四张纸：脚步和拍腿不停，旋律每一秒换一件乐器
for i in range(16): knee(35.5+i*.25,.50 if i%2==0 else .36); (clap(35.75+i*.25,.50) if i%2==0 else None)
[pat(35.5+i*.125,.22) for i in range(32)]
P4=[[76,79,81,79],[76,79,84,81],[79,81,84,86],[88,86,84,79]]; FOUR={'xiao':[],'xy':[],'sax':[],'har':[]}
for i,(k,o) in enumerate((('xiao',-12),('xy',0),('sax',-12),('har',-12))): FOUR[k]=[(35.5+i+j*.25,m+o,.22 if j<3 else .27,.62) for j,m in enumerate(P4[i])]
[b.note('zh',35.5+j*.25,m-24,1.2,.55,.004,'four') for j,m in enumerate(P4[0])]; b.note('drum',35.5,54,.6,.6)
for t,m in((36.5,48),(36.75,60),(37.0,53),(37.25,60)): ma(t,m,.45)
for t,m in((37.5,43),(37.75,55),(38.0,46),(38.25,58)): ma(t,m,.52)
for t,m in((38.5,53),(38.75,60),(39.0,55),(39.25,62)): ma(t,m,.42)
# ── 15 找到了
sw(39.46,.3,.10,300,1500); rec(39.62,74,.32,.36); squeak(40.0,.32); squeak(40.14,.26); bark(40.32,76,.12,.22,-.1,1.25,.02,.6)
strum(40.55,'C',.62,0,1.6); stomp(40.55,.8); rec(40.55,84,.38,.70); ma(40.55,48,.6); ma(40.55,72,.5); clap(40.55,.6)
for i in range(16): dog([5,15,6,3,12,0,9,22,1,18,23,11,7,8,20,13][i],40.55+.05*i+R.uniform(0,.02),[60,72,64,0,67,72,64,76,67,69,72,72,64,79,76,72][i],.19,R.uniform(-.8,.8)); (pat(40.56+.05*i,.35) if i%2 else None)
squeak(40.95,.12); [rec(41.0+i*.125,m,.115,.66) for i,m in enumerate((79,81,83,84))]
# ── 16 晚饭：慢下来，一根弦一根弦地拨
for t,ns in((41.5,(48,64,67)),(42.0,(53,65,69)),(42.5,(55,62,65)),(43.0,(48,60,64))): [pl(t+j*.165,m,.46-.03*j,1.4) for j,m in enumerate(ns)]
play(41.5,[(76,.5),(79,.5),(81,.5),(79,.5),(77,.5),(74,.5),(72,.9)],v=.46); [crunch(41.62+i*.24,.10) for i in range(4)]; b.note('tri',41.55,69,1.,.30)
sw(42.6,.34,.2,900,3500,.1); [pat(42.62+i*.09,.26) for i in range(3)]; tok(42.95,.55); pl(42.97,79,.42)      # 小橙块把自己的碗推过去
# ── 17 星星：主旋律慢一倍
t=43.75
for m,d in((76,.5),(79,.5),(79,.25),(81,.25),(79,.75),(76,.42),(74,.42),(72,1.3)): rec(t,m,d*.94,.50); t+=d
for i,ns in enumerate(((48,60,64,67),(57,60,64,69),(53,60,65,69),(55,62,65,67))): [pl(43.75+i*.75+j*.17,m,.42-.03*j,2.) for j,m in enumerate(ns)]
b.note('tri',43.62,65,2,.34); [tok(44.45+i*.104,.16) for i in range(8)]; [pat(45.25+i*.17,.20-.015*i) for i in range(7)]; pat(46.58,.4); sw(46.55,.25,.04,300,1500)
[pl(46.86+i*.06,m,.42,2.4) for i,m in enumerate((48,60,64,67,72))]; bark(47.32,81,.09,.13,.15,1.35,.02,.5)
# ══ 渲染
n=int(b.dur*SR)//64*64; x=np.arange(n)/SR; I=lambda *p:np.interp(x,*np.array(p,float).reshape(-1,2).T)[:,None]; dry=np.zeros((n,2)); wet=np.zeros((n,2))
def put(y,w,pan=0): y=y[:n]*np.array([1-max(0,pan),1+min(0,pan)]); dry[:len(y)]+=y; wet[:len(y)]+=y*w
def blow(name,N,part='melody',scoop=35,vib=9,cents=0):                                         # 小孩吹笛子：一口气一个音，几乎不揉，起音有点歪
    end=-9
    for i,(t,m,d,v) in enumerate(N):
        b.note(name,t,m,d,.7,0,part=part); fresh=t-end>.1; end=t+d; c=scoop*(1 if fresh else .4)*R.uniform(.5,1.3)
        for k in range(int((d+.02)/.012)): q=k*.012; b.bend(name,t+q,cents-c*np.exp(-q/.03)+vib*np.clip((q-.3)/.3,0,1)*np.sin(2*np.pi*4.6*q))
    y=ride(b.render(name),[(t,m,d,v) for t,m,d,v in N],14); g=np.zeros(n)
    for t,m,d,v in N: g=np.maximum(g,np.interp(x,[t-.005,t+.02,t+d*.6,t+d,t+d+.09],[0,1,.95,.75,0]))
    return y*g[:,None]
put(level(blow('di',DI),1.),.24,.06); put(level(blow('d2',D2,'second',60,14,-9),-6),.24,-.3)
FL=dict(xiao=(60,20,2.,.55),xy=(0,0,2.,.2),sax=(90,30,4.,.45),har=(40,12,3.,.6))
for k,(sc,vb,db,w) in FL.items(): put(level(blow(k,FOUR[k],'melody',sc,vb),db),w)
hp=lambda y,f:sosfilt(butter(2,f,btype='high',fs=SR,output='sos'),y,axis=0)
put(level(hp(b.render('xian'),70),-5),.18,-.18); put(level(b.render('ma'),-6.5),.18,.2); put(level(b.render('zh'),-6),.35,-.1)
put(level(b.render('clap'),-8),.24,.12); put(level(hp(b.render('body'),70),-11),.12,-.1); put(level(b.render('drum'),-11),.12)
put(level(b.render('ring'),-2.),.12); put(level(hp(b.render('two'),70),3.),.30); put(level(b.render('tri'),-13),.3,.2); put(level(b.render('sleigh'),-9),.2); put(level(b.render('tamb'),-15),.2,.35); put(level(b.render('shk'),-14),.1,.3); put(level(b.render('wood'),-13),.2,-.2)
print('狗、杂音原来多响',[round(float(20*np.log10(np.abs(q.dry).max())),1) for q in(K,M)])
for q,g in((K,.50),(M,.34)): put(q.dry*g,0); wet[:len(q.wet[:n])]+=q.wet[:n]*g
gate=I(0,1,6.98,1,7.0,1,47.5,1,47.99,0,60,0); m=master(((dry+room(wet,.8,5200))*gate)[:D*SR],-16.5)
os.makedirs(H+'/out',exist_ok=True); write(H+'/out/music.wav',m); json.dump(sorted([q for q in b.score if q[3] in('melody','xian','marimba')]),open(H+'/out/score.json','w'))
print('每半秒',[round(float(20*np.log10(np.sqrt((m[i*SR//2:(i+1)*SR//2]**2).mean())+1e-6))) for i in range(D*2)])
A=lambda y:20*np.log10(np.sqrt((lp(bp(y,300,4000,1),4000,1)**2).mean())+1e-9)
print('点名册：狗',round(A(K.dry[18*SR:int(20.5*SR)]*.5),1),'全部',round(A(dry[18*SR:int(20.5*SR)]),1))
