# 《同一副眼镜》：G 大调，120 拍/分。第一段一刀一个音，每个音用那个宇宙自己的乐器；第二段画面照换，八音盒的音色不变。旋律原创，全部现算
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); from snd import *
D=60; M=Mix(D,2026); R=M.rng
def x_(d): n=int(d*SR); return n,np.arange(n)/SR
def box(t,m,v=.3,pan=.2,d=1.6):                    # 八音盒
    n,x=x_(d); f=hz(m); M.put(t+R.normal(0,.003),(np.sin(2*np.pi*f*x)*np.exp(-x/.5)+.42*np.sin(2*np.pi*f*3.01*x)*np.exp(-x/.16)+.2*np.sin(2*np.pi*f*5.8*x)*np.exp(-x/.05))*np.clip(x/.0015,0,1)+bp(R.normal(0,1,n),3000,9000,1)*np.exp(-x/.004)*.3,v,pan,.45)
def harp(t,m,v=.35,pan=-.1,d=1.8,bend=0,br=.42): M.put(t+R.normal(0,.003),pluck(R,m,d,br,bend),v,pan,.4)
def cla(t,m,d,v=.22,gl=0,pan=.15,vib=1):           # 单簧管：奇次谐波，气声
    n,x=x_(d+.08); f=hz(m+gl*np.exp(-x/.05)+.14*vib*np.sin(2*np.pi*5.2*x)*np.clip((x-.18)/.2,0,1)); ph=2*np.pi*np.cumsum(f)/SR; s=np.sin(ph)+.55*np.sin(3*ph)*.8+.3*np.sin(5*ph)+.12*np.sin(7*ph)+.1*np.sin(2*ph)+.05*np.sin(4*ph); s=lp(s,2600)+bp(R.normal(0,1,n),900,3500,1)*.03
    M.put(t,s*np.clip(x/.02,0,1)*np.where(x>d,np.exp(-(x-d)/.02),1),v*.55,pan,.35)
def tick(t,v=.14,hi=1): n,x=x_(.07); f=2300 if hi else 1650; M.put(t,(np.sin(2*np.pi*f*x)+.6*np.sin(2*np.pi*f*1.71*x))*np.exp(-x/.009)+R.normal(0,.5,n)*np.exp(-x/.0025),v,.3,.25)
def thud(t,v=.6,f=70,d=.5): M.put(t,drum(R,f,d,.8),v,0,.2)
def wood(t,f=620,v=.3,pan=0): n,x=x_(.13); M.put(t,(np.sin(2*np.pi*f*x)+.45*np.sin(2*np.pi*f*2.6*x))*np.exp(-x/.024)+R.normal(0,.3,n)*np.exp(-x/.003),v,pan,.22)
def bell(t,f=1960,v=.25,d=1.4,pan=.2): n,x=x_(d); M.put(t,(np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*2.76*x)*np.exp(-x/.2)+.3*np.sin(2*np.pi*f*5.4*x)*np.exp(-x/.07))*np.exp(-x/(d*.3)),v,pan,.5)
def punch(t,v=.6,ding=1): wood(t-.05,900,.25); thud(t,v,120,.3); wood(t,300,v*.9); n,x=x_(.12); M.put(t,bp(R.normal(0,1,n),1800,8000,1)*np.exp(-x/.018),v*.8,.1,.2); (bell(t+.07,2093,.3) if ding else None)
def sw(t,d=.3,v=.2,a=600,b=5000,pan=0,up=0): n,x=x_(d); u=x/d; M.put(t,bp(R.normal(0,1,n),a,b,1)*(np.sin(np.pi*u)**1.5 if not up else u**2.2*np.clip((1-u)*12,0,1)),v,pan,.25)
def gl(t,d,a,c,v=.15,pan=0): n,x=x_(d); u=x/d; M.put(t,np.sin(2*np.pi*np.cumsum(a*(c/a)**(u**1.2))/SR)*np.sin(np.pi*u)**.6,v,pan,.3)
def pop(t,v=.35,f=420): n,x=x_(.12); M.put(t,np.sin(2*np.pi*np.cumsum(f*(1+2.2*np.clip(x/.05,0,1)))/SR)*np.exp(-x/.03),v,R.uniform(-.4,.4),.35)
def drip(t,f=900,v=.3): n,x=x_(.2); M.put(t,np.sin(2*np.pi*np.cumsum(f*(1+1.1*np.clip(x/.06,0,1)))/SR)*np.exp(-x/.04)*np.clip(x/.002,0,1),v,.35,.6)
def squeak(t,d,a,c,v=.12,pan=0): n,x=x_(d); u=x/d; f=a*(c/a)**np.sin(np.pi*u); s=np.sin(2*np.pi*np.cumsum(f*(1+.02*np.sign(np.sin(2*np.pi*61*x))))/SR); M.put(t,(s+.4*np.sin(2*np.pi*np.cumsum(f*2.02)/SR))*np.sin(np.pi*u)**.5*(.6+.4*np.sin(2*np.pi*37*x)),v,pan,.25)
def slam(t,v=1.): thud(t,v,46,1.6); thud(t+.01,v*.8,88,.6); n,x=x_(.9); M.put(t,sum(np.sin(2*np.pi*f*x)*np.exp(-x/q) for f,q in((187,.35),(311,.28),(523,.2),(866,.12),(1370,.08)))*.4+bp(R.normal(0,1,n),200,6000,1)*np.exp(-x/.04)*1.2,v*.7,-.2,.6)
def cym(t,v=.25,d=2.5,up=0): n,x=x_(d); e=np.exp(-x/(d*.28)) if not up else (x/d)**2.5; M.put(t,bp(R.normal(0,1,n),4500,14000,1)*e,v,0,.35)
TAU=2*np.pi
def env(x,d,a=.005,r=.05): return np.clip(x/a,0,1)*np.where(x>d,np.exp(-(x-d)/r),1)
def sq(t,m,d,v=.12,du=.25): n,x=x_(d+.05); ph=(hz(m)*x)%1; M.put(t,(np.where(ph<du,1,-1)-(2*du-1))*env(x,d,.001,.01)*np.exp(-x*1.6),v,.1,.12)
def brass(t,m,d,v=.4,pan=0): n,x=x_(d+.12); f=hz(m)*(1-.02*np.exp(-x/.03)); ph=TAU*np.cumsum(f)/SR; b=np.clip(x/.04,0,1)*np.exp(-x*.8); M.put(t,sum(np.sin(h*ph)/h*np.minimum(1,b*1.6)**(h*.35) for h in range(1,14))*env(x,d,.012,.03),v*.3,pan,.35)
def mar(t,m,v=.4,pan=0,wet=.35): n,x=x_(1.4); f=hz(m); k=.38*(260/f)**.5; M.put(t,(np.sin(TAU*f*x)*np.exp(-x/k)+.22*np.sin(TAU*3.98*f*x)*np.exp(-x/(k*.2))+lp(R.normal(0,1,n),1200)*np.exp(-x/.006)*.5)*np.clip(x/.001,0,1),v,pan,wet)
def acc(t,m,d,v=.12): n,x=x_(d+.1); M.put(t,sum(np.sin(TAU*hz(m)*c*h*x)/h**1.1 for c in(.996,1.004) for h in(1,2,3,4,5,6))*env(x,d,.03,.05),v,.15,.3)
def saws(t,m,d,v=.1): n,x=x_(d+.2); s=sum(((hz(m)*(1+k*.006)*x)%1-.5) for k in(-1,0,1)); k=np.exp(-x/.12); M.put(t,(lp(s,900,2)*(1-k)+lp(s,5200,1)*k)*env(x,d,.004,.08),v*1.6,0,.4)
def ink(t,m,v=.5): M.put(t,pluck(R,m-12,2.2,.45,.6),v,-.1,.5); M.put(t,pluck(R,m,1.6,.55),v*.5,.1,.5)
def sham(t,m,v=.4): M.put(t,pluck(R,m-12,.9,.95,-.3),v,.1,.25); wood(t,480,.22)
def toy(t,m,v=.3): n,x=x_(.7); f=hz(m); M.put(t,(np.sin(TAU*f*x)*np.exp(-x/.2)+.6*np.sin(TAU*f*2.98*x)*np.exp(-x/.07)+.25*np.sin(TAU*f*6.2*x)*np.exp(-x/.02)),v,.15,.25)
def pad(t,ms,d,v=.05,a=.6): n,x=x_(d+.9); s=sum(np.sin(TAU*hz(m)*(1+c)*x)+.35*np.sin(TAU*2*hz(m)*(1-c)*x)+.12*np.sin(TAU*3*hz(m)*x) for m in ms for c in(-.0018,.0021)); M.put(t,s*np.clip(x/a,0,1)*np.where(x>d,np.exp(-(x-d)/.35),1),v,0,.6)
def bass(t,m,d,v=.34): n,x=x_(d+.08); f=hz(m); M.put(t,np.tanh(1.5*(np.sin(TAU*f*x)+.35*np.sin(TAU*2*f*x)*np.exp(-x/.15)))*env(x,d,.004,.04),v,0,.05)
def hat(t,v=.07): n,x=x_(.05); M.put(t,bp(R.normal(0,1,n),7000,15000,1)*np.exp(-x/.012),v,.25,.1)
def clap(t,v=.22): n,x=x_(.2); M.put(t,bp(R.normal(0,1,n),900,4200,1)*(np.exp(-x/.05)+.7*np.exp(-np.abs(x-.012)/.004)),v,0,.3)
def paper(t,v=.2): n,x=x_(.09); M.put(t,bp(R.normal(0,1,n),1400,7000,1)*np.exp(-x/.016),v,R.uniform(-.3,.3),.15); thud(t,v*.7,150,.12)
V={'ink':lambda t,m,d,v:ink(t,m,.55*v),'hose':lambda t,m,d,v:(mar(t,m+12,.4*v),brass(t,m,min(d*.6,.3),.3*v,.2)),'pixel':lambda t,m,d,v:(sq(t,m,min(d*.8,.5),.15*v),sq(t+.06,m+12,.08,.08*v)),'paper':lambda t,m,d,v:box(t,m+12,.4*v),
 'neon':lambda t,m,d,v:saws(t,m,d*.8,.17*v),'red':lambda t,m,d,v:(brass(t,m-12,min(d*.7,.3),.6*v),wood(t,240,.4*v)),'bau':lambda t,m,d,v:(mar(t,m,.55*v),pop(t,.12*v,500)),'wave':lambda t,m,d,v:sham(t,m,.6*v),
 'cub':lambda t,m,d,v:acc(t,m,d*.8,.075*v),'nou':lambda t,m,d,v:cla(t,m,max(.12,d*.8),.4*v),'cray':lambda t,m,d,v:toy(t,m+12,.36*v)}
# ==== 换真乐器 ====
# 上面那些算出来的声音只留着当“音量的样子”：每件乐器先照原来的写法悄悄算一遍，量出该有多响，再把真琴推到一样响。
# 点阵和霓虹两个宇宙本来就是机器声，不换。乐器来自 VCSL、VSCO 2 CE（Versilian Studios，CC0）、Karoryfer（CC0）、dan tranh（VCSL，CC0）。
sys.path[:0]=[os.path.join(H,'..','lib'),os.path.join(H,'..','lib')]; os.environ['EARSHOT_HOME']=os.path.expanduser('~/.earshot/samples')
from earshot.band import Band,level,loud,dark
BD=Band(D,2.5,13); GH={}; EVN={}
SET=dict(box=('glockenspiel',0,.45,.30,.20),box2=('vibraphone',-12,.40,.38,.20),harp=('folk-harp',0,.62,.38,-.10),cla=('clarinet',0,.62,.35,.15),mar=('marimba',0,.66,.30,0),brass=('trombone',0,.70,.30,.05),
    ink=('dan-tranh',0,.70,.45,-.1),sham=('strumstick',0,.72,.25,.1),acc=('harmonica',0,.60,.30,.15),toy=('xylophone',0,.55,.25,.15),bell=('hand-chimes',-12,.45,.5,.2),pad=('violas',0,.45,.55,.1),pad2=('cellos',0,.45,.5,-.1),bass=('upright-bass',0,.66,.05,0))
def ghost(name,f,*a,**k):              # 照旧算一遍，但不进成片，只留着量响度
    global M
    keep=M; M=GH.setdefault(name,Mix(D,7)); f(*a,**k); M=keep
def real(name,t,m,d,v,ref):
    ins,oct,base,_,_=SET[name]
    if name not in EVN: BD.add(name,ins); EVN[name]=[]
    m=int(m)+oct
    if name=='box' and m<79: return
    for q in(m,m-12,m+12,m-24,m+24):
        r=BD.src[name][3].get('range') or [0,127]
        if r[0]<=q<=r[1] and q not in BD.src[name][3].get('silent_keys',()): break
    EVN[name].append(t); BD.note(name,t,q,d,float(np.clip(base*(.55+.45*v/ref),.12,.95)),human=.003)
_box,_harp,_cla,_mar,_brass,_ink,_sham,_acc,_toy,_bell,_pad,_bass=box,harp,cla,mar,brass,ink,sham,acc,toy,bell,pad,bass
def box(t,m,v=.3,pan=.2,d=1.6): ghost('box',_box,t,m,v,pan,d); real('box',t,m,d,v,.35); real('box2',t,m,d,v,.35)
def harp(t,m,v=.35,pan=-.1,d=1.8,bend=0,br=.42): ghost('harp',_harp,t,m,v,pan,d,bend,br); real('harp',t,m,d,v,.28)
def cla(t,m,d,v=.22,gl=0,pan=.15,vib=1): ghost('cla',_cla,t,m,d,v,gl,pan,vib); real('cla',t-.03,m,d+.05,v,.35)
def mar(t,m,v=.4,pan=0,wet=.35): ghost('mar',_mar,t,m,v,pan,wet); real('mar',t,m,.8,v,.45)
def brass(t,m,d,v=.4,pan=0): ghost('brass',_brass,t,m,d,v,pan); real('brass',t-.02,m,d+.05,v,.45)
def ink(t,m,v=.5): ghost('ink',_ink,t,m,v); real('ink',t,m-12,2.,v,.5); real('ink',t+.012,m,1.6,v*.8,.5)
def sham(t,m,v=.4): ghost('sham',_sham,t,m,v); real('sham',t,m,.8,v,.5)
def acc(t,m,d,v=.12): ghost('acc',_acc,t,m,d,v); real('acc',t-.04,m,d+.06,v,.07)
def toy(t,m,v=.3): ghost('toy',_toy,t,m,v); real('toy',t,m,.5,v,.33)
def bell(t,f=1960,v=.25,d=1.4,pan=.2):
    m=69+12*np.log2(f/440)
    if abs(m-round(m))<.02 and d>1.: ghost('bell',_bell,t,f,v,d,pan); real('bell',t,round(m),d,v,.18)      # 有音高的才换，门铃和小磕碰照旧
    else: _bell(t,f,v,d,pan)
def pad(t,ms,d,v=.05,a=.6):
    ghost('pad',_pad,t,ms,d,v,a)
    for m in ms: real('pad2' if m<55 else 'pad',t-.05,m,d+.25,v,.03)
def bass(t,m,d,v=.34): ghost('bass',_bass,t,m,d,v); real('bass',t,m,d,v,.34)
KIT=[]; _thud,_clap,_hat=thud,clap,hat
def thud(t,v=.6,f=70,d=.5): KIT.append((t,36,.62,.3)) if f==58 else _thud(t,v,f,d)
def hat(t,v=.07): KIT.append((t,42,.34,.1))
# ---- 0–4 画眼镜 ----
def pen(t,d,v=.09): n,x=x_(d); M.put(t,bp(R.normal(0,1,n),1800,6500,1)*np.clip(x/.03,0,1)*np.clip((d-x)/.05,0,1)*(.6+.4*np.sin(TAU*(5+3*x)*x)),v,-.05,.2)
pen(.4,.55); pen(.97,.1); pen(1.1,.55); bell(1.9,2350,.12,1.2); bell(2.02,3136,.09,1.4); pad(.5,[43,50,59],3.0,.028,1.2)
for i,m in enumerate([67,71,74]): box(2.5+i*.25,m,.14)
sw(3.5,.5,.2,500,6000,0,1); gl(3.55,.4,300,900,.06)
# ---- 4–16 一刀一个音 ----
K=[]; t=4
def add(ids,d,ms):
    global t
    for i,m in zip(ids.split(),ms): K.append((t,i,d,m)); t+=d
add('ink hose pixel paper',1,[67,71,74,76]); add('neon red bau wave cub nou cray ink',.5,[74,71,72,69,71,67,69,74]); add('hose pixel paper neon red bau wave cub nou cray ink wave',.25,[67,71,74,79,78,74,76,72,74,71,72,69]); add('cub nou cray wave bau hose cray red',.125,[67,69,71,72,74,76,78,79])
for a,i,d,m in K: V[i](a,m,d,1. if d>.2 else .7); paper(a,.26 if d>.2 else .15)
def groove(a,b,roots,full=1):
    for k in range(int((b-a)*4)):
        q=a+k*.25; r=roots[int((q-a)//2)%len(roots)]
        if k%4==0: thud(q,.5,58,.32)
        if k%4==2 : (clap(q) if full else tick(q,.1))
        if k%2: hat(q,.055)
        if k%4 in(0,3) or (k%8==6): bass(q,r,.2 if k%4 else .32)
groove(4,8,[43,40],0); groove(8,15,[43,38,40,36]); pad(8,[55,59,62],1.9,.02); pad(10,[54,57,62],1.9,.02); pad(12,[52,55,59],1.9,.022); pad(14,[48,55,64],1.4,.024)
for k in range(8): clap(15+k*.125,.08+.02*k)
sw(15,1,.3,800,9000,0,1)
# ---- 16–20 掉了，安静 ----
slam(16,.55); n,x=x_(3.9); M.put(16.1,bp(R.normal(0,1,n),900,6500,1)*np.clip(x/.4,0,1)*np.clip((3.9-x)/.5,0,1),.028,0,.3)
gl(16.5,.36,900,260,.13); wood(16.92,1500,.3,.1); wood(17.04,1250,.2,.15); wood(17.13,1400,.12,.2)
for a,f in((17.3,700),(17.62,900),(17.75,620)): drip(a,f,.14)
for a in(18.25,18.5): thud(a,.16,160,.12); squeak(18.62,.16,700,1150,.12); box(18.95,79,.3); box(19.2,74,.24); box(19.45,76,.3)
# ---- 20–28 它不会 ----
TU=[(20,79),(20.5,83),(20.75,86),(21,88),(21.5,86),(21.75,83),(22,81),(22.5,79),(22.75,81),(23,83),(23.5,79),(24,86),(24.5,88),(24.75,86),(25,91),(25.25,90),(25.5,88),(25.75,86),(26,83),(26.25,84),(26.5,86),(26.75,83),(27,81),(27.5,83)]
for a,m in TU: box(a,m,.44,.1,1.8); harp(a,m-12,.2,-.15,1.2)
groove(20,27.9,[43,40,36,38]); pad(20,[55,59,62],1.9,.024); pad(22,[52,55,59],1.9,.024); pad(24,[48,55,64],1.9,.024); pad(26,[50,57,66],1.8,.024)
for a in [20,21,21.5,22,22.5,23,23.5,24,24.5,25,25.25,25.5,25.75,26,26.25,26.5,26.75,27]: paper(a,.17)
# ---- 28–34.5 同一颗星 ----
pad(28,[43,55,59,62,69],3.1,.03,.5); pad(31.3,[45,52,60,64,71],3.4,.03,.6)
for i,m in enumerate([86,91,83,90,86,95,93,91,98]): bell(28+i*.5,hz(m),.13,1.8,(-.3,.3)[i%2]); harp(28+i*.5,m-24,.2)
bell(32.5,hz(95),.2,2.6); harp(32.5,43,.3); box(33.3,83,.16); box(33.6,86,.16); box(33.9,91,.16)
# ---- 34.5–45.2 楼 ----
sw(34.7,1.6,.1,200,1400); pad(34.9,[43,50,59,66],3.,.03,.8); pad(37.9,[48,55,64,71],2.,.03,.5)
o=0
for i,w in enumerate(['hose','paper','neon','red','ink','bau','wave','','pixel','cub','nou','cray']):
    a=34.5+1.4+(i%3)*.1+(i//3)*.16+.02
    if w: V[w](a,[67,71,74,67,74,79,76,0,79,83,86,91][i],.35,.55); tick(a,.06)
for i,(a,m) in enumerate([(37.1,79),(37.6,83),(38.1,86),(38.6,88),(39.1,86),(39.35,83)]): box(a,m,.26,.1,2); harp(a,m-24,.16)
pad(40,[45,52,60],1.4,.02,.3); drip(40.3,420,.1); drip(40.9,390,.08)
gl(41.6,1.4,2600,700,.1); sw(41.6,1.4,.12,1500,7000,0,1)
for i in range(9): bell(41.65+i*.15,2900-i*190,.05,.5,R.uniform(-.4,.4))
thud(43,.45,75,.6); 
for i,m in enumerate([55,62,67,71,74,79,83]): harp(43+i*.035,m,.28,-.2+i*.07,2.4)
bell(43.05,hz(91),.22,2.4); pop(43.2,.2,420); thud(43.65,.12,170,.1)
pad(43,[43,50,59,62,67],2.0,.045,.2); sw(43.7,1.5,.3,300,5000,0,1); cym(43.7,.16,1.55,1)
# ---- 45.2–60 醒 ----
n,x=x_(9.); M.put(45.2,lp(R.normal(0,1,n),240,2)*np.clip(x/1.,0,1)*np.clip((9-x)/.3,0,1),.10,0,.2)
box(45.65,74,.12); box(46.05,79,.14)
def bird(t,f,v,pan): 
    for k in range(3): n,x=x_(.09); M.put(t+k*.13,np.sin(TAU*np.cumsum(f*(1+.18*np.sin(np.pi*x/.09)-.06*k))/SR)*np.sin(np.pi*x/.09),v,pan,.6)
for a,f in((48.4,2700),(50.3,3100),(52.2,2800)): bird(a,f*.8,.018,-.5)
thud(49.65,.16,140,.15); bell(49.66,1500,.10,.5,-.3); thud(49.9,.16,130,.12); bell(49.9,1500,.08,.4,-.3)
thud(50.65,.2,110,.15); squeak(50.66,.14,520,760,.09); thud(51.0,.22,100,.15); squeak(51.01,.18,500,900,.1); pop(51.35,.12,300)
sw(51.35,.4,.12,400,1800,.2); wood(51.72,700,.14,.3); wood(51.95,900,.1,.3); sw(52.0,.4,.12,300,1500)
sw(52.6,.5,.2,300,2500,0,1); wood(53.12,1500,.16); bell(53.2,2350,.1,1.)
sw(53.5,.6,.24,500,8000,0,1)
for i,m in enumerate([43,55,62,67,71,74]): harp(54.1+i*.03,m,.26,-.2+i*.08,2.4)
pad(54.1,[55,59,62,67],3.1,.04,.12); bell(54.1,hz(91),.14,2.4); n,x=x_(3.5); M.put(54.1,bp(R.normal(0,1,n),2000,9000,1)*np.clip((3.5-x)/1.,0,1)*np.exp(-x*1.4),.03,0,.4)
for a,f,p in((54.5,2900,-.5),(55.05,3500,.5),(56.3,3000,-.4),(57.0,3400,.45)): bird(a,f,.05,p)
pop(55.3,.3,420); thud(55.75,.14,160,.1); box(55.6,86,.42,.05,2.2); harp(55.6,67,.3); harp(55.6,43,.26); box(56.1,83,.22); box(56.6,91,.26)
sw(57.6,.5,.08,300,1500); pad(57.7,[43,55,59,66],1.7,.03,.4); bell(58.5,2350,.13,1.4); bell(58.62,3136,.1,1.4)
for a,m in((58.1,79),(58.35,83),(58.6,86),(59.0,91)): box(a,m,.24,.1,1.6)
# ==== 真乐器进来 ====
BD.add('kit','brush-kit'); [BD.note('kit',t,n,d,v,human=.004) for t,n,v,d in KIT]
for k in EVN:
    g=GH['box' if k=='box2' else 'pad' if k=='pad2' else k]; x=BD.render(k)[:M.N]; want=loud(g.dry)
    x=x/loud(x)*want*{'box':.42,'box2':.80,'pad':1.0,'pad2':.8,'bass':.8,'harp':1.15,'brass':1.1,'acc':1.3,'ink':1.7,'mar':1.5,'sham':1.7,'toy':1.5,'cla':1.4}.get(k,1.)
    x={'brass':lambda y:dark(y,3200),'acc':lambda y:dark(y,3000),'toy':lambda y:dark(y,5500),'box':lambda y:dark(y,6500)}.get(k,lambda y:y)(x); M.put(0,x,1,SET[k][4],SET[k][3]); print(k,SET[k][0],len(EVN[k]),'个音')
x=BD.render('kit')[:M.N]; M.put(0,x/loud(x)*.05,1,0,.12)
M.out(H+'/out/music.wav',room=1.2,tone=5600,fade=.5,drive=.5,gain=.8,comp=.12)
from play import finish; finish(H+'/out/music.wav',FF)
import json; json.dump(sorted([[round(t,3),n,round(min(d,2),3),'melody' if p=='box2' or p in('ink','mar','brass','sham','acc','cla','toy') else 'bass' if p=='bass' else 'chord'] for t,n,d,p in BD.score if p not in('kit','box')]),open(H+'/out/score.json','w'))
