# 《一根头发》配乐：D 大调圆舞曲，一拍 0.4 秒，旋律用原来那条（原创）。四季是四个人，就请四个人来坐：
#   春＝长笛，跑着来，总晚一步；夏＝大管，胖，话多，一句接一句；秋＝竖琴，一路往下掉；冬＝大提琴，两个长音，不解释。
#   他自己顶班的时候：全是拨弦，再加一支吹不准的竖笛学春天。头发松开那一下，四个人才头一回一起响，小提琴群把旋律接过去。
#   竖琴、钟琴、竖笛、木鱼、响棒、箱鼓、三角铁等 VCSL，CC0；长笛、大管、弦乐、拨弦 VSCO 2 CE，CC0（都是 Versilian Studios）；大提琴独奏 bigcat cello / Karoryfer，CC0
# 用 ~/work/ears/v/bin/python 跑。
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); os.environ['EARSHOT_HOME']=os.path.expanduser('~/.earshot/samples'); sys.path.insert(0,os.path.join(H,'..','lib'))
from snd import *; from earshot import Band,level,ride; from earshot.band import aweight,room,master,write,lufs
B=.4; D=48; M=Mix(D,1896); R=M.rng; SC=[]; V=os.environ['EARSHOT_HOME']+'/VSCO-2-CE/'; os.makedirs(H+'/out',exist_ok=True)
bar=lambda n:n*3*B
def x_(d): n=int(d*SR); return n,np.arange(n)/SR
# ── 敲的、点的：单个音量好响度再放
_c={}
def one(inst,p,vel,d=1.2,ref=.027,bend=0):
    if (inst,p,vel,d) not in _c:
        q=Band(d,1.8); q.add('x',inst); q.bend('x',0,-13 if inst=='glockenspiel' else bend); q.note('x',.03,p,d,vel,0); y=next(y for y in(q.render('x') for _ in range(9)) if np.abs(y).max()>1e-4); w=aweight(y.mean(1)); i=int(.02*SR); y=y*ref/np.sqrt((w[i:i+int(.22*SR)]**2).mean()); y[-3000:]*=np.linspace(1,0,3000)[:,None]; _c[inst,p,vel,d]=y
    return _c[inst,p,vel,d]
def hit(inst,t,p,v,db=0,pan=0,wet=.3,part=None,d=1.2):
    M.put(t-.03,one(inst,p,round(float(np.clip(.35+.6*v,.3,.95)),1),d),10**((db+20*np.log10(max(v,.02)/.5))/20),pan,wet)
    if part: SC.append([round(t,3),p,.3,part])
def gk(t,p,v=.3,pan=.3): hit('glockenspiel',t,p,v,-7,pan,.7,'glock')      # 钟琴尖，放远，只点几下
def tick(t,v=.3,hi=1): hit('woodblock',t,62 if hi else 60,v,-6,.3,.25)
def wood(t,v=.4,k=60,pan=0): hit('claves',t,k,v,-5,pan,.25)
def knock(t,v=.5,k=60,pan=0): hit('cajon',t,k,v,-3,pan,.2)
def boom(t,v=.5,db=-5): hit('bass-drum',t,60,v,db,0,.3)
def tri(t,v=.3,pan=.2,d=1.6): hit('triangle',t,60,v,-6,pan,.5,None,d)
# ── 会唱的：先记谱，最后一起弹
L={}
OS_={}
def onset(inst,p):
    if (inst,p) not in OS_: y=np.abs(one(inst,p,.6,.8).mean(1)); e=np.sqrt(np.convolve(y*y,np.ones(441)/441,'same')); OS_[inst,p]=float(np.clip(np.argmax(e>.4*np.median(e[int(.4*SR):int(.75*SR)]))/SR-.03,0,.20))
    return OS_[inst,p]
INST=dict(flute='flute',flst=V+'FluteStac.sfz',bsn='bassoon',bsst=V+'BassoonStac.sfz',cello='cello',cello2='cello',vn='violins',va='violas',vc='cellos',cb='contrabass',rec='recorder-soprano')
def ln(name,t,p,d,v=.6,gl=0,part=None): L.setdefault(name,[]).append((t,p,d,v,gl)); SC.append([round(t,3),p,round(d,3),part or name])
bd=Band(D,2,seed=96); PZ={}
for k,f in(('harp','concert-harp'),('pcb',V+'ContrabassPizz.sfz'),('pvc',V+'CelloEnsPizz.sfz'),('pva',V+'ViolaEnsPizz.sfz'),('pvn','violin-pizz')): bd.add(k,f)
def pk(k,t,p,v=.5,d=.5,part=None): bd.note(k,t,p,d,v,.005); SC.append([round(t,3),p,round(d,3),part or k])
harp=lambda t,p,v=.4,d=1.6,part=None:pk('harp',t,p,v,d,part)
CH={'D':(38,[62,66,69]),'A':(45,[61,64,69]),'Bm':(47,[62,66,71]),'Fs':(42,[61,66,69]),'G':(43,[62,67,71]),'Df':(42,[62,66,69]),'Em':(40,[59,64,67]),'A7':(45,[61,64,67])}
PR=['D','A','Bm','Fs','G','Df','Em','A7']
TH=[[(78,2),(81,1)],[(76,2),(73,1)],[(74,1),(76,1),(78,1)],[(73,2),(69,1)],[(71,1),(74,1),(79,1)],[(78,2),(74,1)],[(76,1),(78,1),(79,1)],[(76,2),(73,1)]]
def theme(t0,i,f,oct=0):
    t=t0
    for m,l in TH[i]: f(t,m+oct,l*B); t+=l*B
def oom(t0,c,v=1.):                                              # 蹦嚓嚓：低音提琴拨一下，中提琴拨两下，第二下比第三下早一点点，维也纳人的毛病
    b,h=CH[c]; pk('pcb',t0,b,.62*v,.5)
    for k,e in((1,-.022),(2,0)): [pk('pva',t0+k*B+e,m,(.42 if k==1 else .36)*v,.25) for m in h[:2]]
# ── 算出来的小动静，都压得很低
F=.055
def sw(t,d=.3,v=.2,a=600,b=5000,pan=0,up=0): n,x=x_(d); u=x/d; M.put(t,bp(R.normal(0,1,n),a,b,1)*(np.sin(np.pi*u)**1.5 if not up else u**2.2*np.clip((1-u)*12,0,1)),v*F*1.6,pan,.25)
def pop(t,v=.35,f=420): n,x=x_(.12); M.put(t,np.sin(2*np.pi*np.cumsum(f*(1+2.2*np.clip(x/.05,0,1)))/SR)*np.exp(-x/.03),v*F*2,R.uniform(-.4,.4),.35)
def drip(t,f=900,v=.3): n,x=x_(.2); M.put(t,np.sin(2*np.pi*np.cumsum(f*(1+1.1*np.clip(x/.06,0,1)))/SR)*np.exp(-x/.04)*np.clip(x/.002,0,1),v*F*1.6,.35,.6)
def squeak(t,d,a,c,v=.12,pan=0): n,x=x_(d); u=x/d; f=a*(c/a)**np.sin(np.pi*u); s=np.sin(2*np.pi*np.cumsum(f*(1+.02*np.sign(np.sin(2*np.pi*61*x))))/SR); M.put(t,(s+.4*np.sin(2*np.pi*np.cumsum(f*2.02)/SR))*np.sin(np.pi*u)**.5*(.6+.4*np.sin(2*np.pi*37*x)),v*F*1.5,pan,.25)
def slam(t,v=1.): boom(t,v,1); knock(t,v,60); knock(t+.012,v*.8,62); n,x=x_(.7); M.put(t,bp(R.normal(0,1,n),120,2600,1)*np.exp(-x/.05),v*.10,-.1,.7)
def punch(t,v=.6,ding=1): wood(t-.05,.3); knock(t,v,60); wood(t,v,61); (tri(t+.07,.40,.15) if ding else None)
def slp(t,v=.5): sw(t-.13,.13,.16,600,4000,0,1); hit('hand-claps',t,60,v*.8,-5,0,.2); knock(t,v*.6)
# ━━ 片头：起雾的玻璃。竖琴把调子先说一遍，钟琴在很远的地方点一下
for i in range(4):
    theme(bar(i),i,lambda t,m,d:harp(t,m,.62 if d>.5 else .54,1.4,'melody')); b,h=CH[PR[i]]; harp(bar(i),b if b>40 else b+12,.36,1.1); harp(bar(i)+B,h[0],.22,.8); harp(bar(i)+2*B,h[1],.20,.8)
gk(0,90,.30); gk(2.4,86,.24)
for t0,a,d in((3.0,900,.32),(3.36,1050,.32),(3.72,860,.3),(4.02,980,.2),(4.2,1120,.28)): squeak(t0,d,a,a*1.6,.11); sw(t0,d,.12,500,3000)
# ━━ 大厅：一条旋律四个人传，一人一拍，亮到谁谁出声
for i in(4,5): oom(bar(i),PR[i],.8)
for i in range(6): tick(4.8+i*B,.34 if i%3==0 else .24,i%3==0)
harp(4.8,71,.50,1.2,'melody'); ln('flute',5.2,74,.38,.62,0,'melody'); ln('bsn',5.6,67,.38,.66,0,'melody'); harp(6.0,78,.56,1.6,'melody'); harp(6.0,66,.36,1.6); ln('cello',6.4,54,.40,.60); ln('flute',6.8,74,.36,.60,0,'melody'); sw(6.55,.62,.2,300,6000,0,1)
# ━━ 春：钟催；她一路小跑，咔；人到了，头发过一会儿才到
for i in range(6): tick(7.2+i*.2,.26+.07*i,i%2==0)
for i,p in enumerate((69,71,73,74,76,78,79,81)): ln('flst',7.98+i*.052,p,.05,.45+.04*i)
punch(8.4,.7); ln('flute',8.4,86,.34,.70,-1,'melody'); harp(8.4,50,.42); harp(8.42,62,.30)
sw(8.66,.5,.36,250,3500,-.6); [harp(8.72+i*.042,p,.26+.02*i,.9) for i,p in enumerate((57,61,64,67,69,73,76,79,81,85))]
for t,p,d,v in((8.98,81,.16,.56),(9.18,85,.14,.58),(9.34,88,.24,.60)): ln('flute',t,p,d,v,0,'melody')
# ━━ 夏：大管唠叨，插不进嘴
oom(9.6,'Bm',.62); oom(10.8,'Fs',.62)
for i,m in enumerate([71,74,73,71,78,76,74,73,74,71,69,71,74,78,80,78,76]): ln('bsst',9.8+i*.1,m-12,.09,.56+.14*(i%4==0),0,'melody')
ln('bsn',11.56,71,.34,.76,-3,'melody'); [drip(9.66+i*B,760+70*i,.22) for i in range(0,6,2)]; wood(11.56,.4)
# ━━ 秋：一拍掉一样，竖琴一路往下
for t0,c in((12.0,'G'),(13.2,'Df')):
    h=CH[c][1]; pk('pcb',t0,CH[c][0],.5,.5)
    for i,m in enumerate([h[2]+12,h[1]+12,h[0]+12,h[2],h[1],h[0],h[2]-12,h[1]-12]): harp(t0+i*B/3,m,.60-.025*i,1.3,'melody' if i<4 else 'harp')
theme(12.0,4,lambda t,m,d:ln('va',t,m-12,d*.98,.55)); theme(13.2,5,lambda t,m,d:ln('va',t,m-12,d*.98,.55))
for i in range(0,6): tick(12+i*B,.16,0)
for i,(k,p) in enumerate((('claves',61),('slit-drum',60),('cowbell',63),('woodblock',61),('cajon',61))): hit(k,12.36+i*B,p,.42,-7,-.2,.25)
tri(13.17,.22); knock(14.0,.42)
# ━━ 冬：一个长音，咣。又一个长音
ln('cello',14.4,52,1.12,.98,0,'melody'); ln('cello2',14.4,40,1.12,.66); [tick(14.4+i*B,.20,0) for i in range(3)]; [boom(14.45+i*.3,.34) for i in range(2)]; squeak(15.05,.42,210,330,.05,-.4)
slam(15.6,.95); sw(15.94,.3,.35,400,3000,.4); boom(15.96,.42); ln('cello',16.2,57,.56,.80,0,'melody'); ln('cello2',16.2,45,.56,.56)
# ━━ 冬天下班；门合上；一根弦绷直了
ln('cello',16.8,57,.55,.56); ln('cello',17.38,55,.55,.52); ln('cello2',16.8,45,.55,.5); ln('cello2',17.38,43,.55,.46); [boom(16.9+i*.3,.28) for i in range(3)]; sw(16.85,.3,.14,1500,7000); [tick(16.8+i*B,.22,i==0) for i in range(3)]
sw(18.24,.22,.3,300,3000,0,1); slam(18.46,1.0); pk('pvn',18.62,81,.85,.4); pk('pvn',18.70,81,.45,.3); pk('pvn',18.78,81,.28,.3); [wood(18.80+i*.2,.10*.7**i,61,.5) for i in range(2)]
# ━━ 只剩钟
[tick(19.2+i*B,.42,i%2==0) for i in range(6)]
for i,p in enumerate((86,81,78,74,69,66,62,57)): harp(20.24+i*.136,p,.34-.022*i,.7)
# ━━ 顶班：一拍一贴，全是拨弦，笨手笨脚
for t,m in((21.6,38),(22.0,50),(22.4,45),(22.8,45),(24.0,43),(24.4,50),(24.8,47),(25.2,45),(25.6,52),(26.0,45)): pk('pvc',t,m if m>=43 else 50,.58,.4); pk('pcb',t,m if m<48 else m-12,.5,.4)
for t,m in((21.6,74),(21.8,76),(22.0,78),(22.4,76),(22.6,73),(24.0,79),(24.2,78),(24.4,74),(25.2,76),(25.4,78),(25.6,79),(26.0,73),(26.2,76)): pk('pvn',t,m,.66,.3,'melody')
for t in(21.6,22.0,22.4,24.0,24.4): slp(t,.5)
tri(22.0,.18); squeak(22.95,.47,300,520,.07); hit('slit-drum',23.42,60,.5,-6); [wood(23.56+i*.12,.16,60+i%2) for i in range(4)]
slp(24.8,.6); squeak(25.0,.17,1300,700,.13)
for i,t in enumerate((25.2,25.6,26.0)): slp(t,.35); sw(t+.1,.14,.3,300 if i<1 else 1500,7000,0,1); hit(('slit-drum','woodblock','cowbell')[i],t+.14,(60,62,63)[i],.42,-6)
# ━━ 学春天：竖笛，不准。打卡钟：不算
oom(26.4,'D',.7)
for t,m,l,g in((26.4,74,.18,-.5),(26.6,79,.18,.45),(26.8,82,.36,-.7),(27.2,80,.16,.4),(27.38,85,.30,-1.1)): ln('rec',t,m,l,.62,g,'melody')
tick(27.6,.3); punch(27.82,.6,0); [wood(27.88+i*.045,.15,60+i%2) for i in range(8)]
for t in(28.3,28.5): ln('bsst',t,38,.15,.8); ln('bsn',t,39,.15,.6)
# ━━ 掉光：每样有每样的声
Y={'cac':(235,.95),'can':(1465,.8),'pil':(760,.92),'cab':(330,1.05),'fan':(1420,.85),'bot':(330,1.05),'dus':(1120,1),'umb':(1200,1)}
for i,nm in enumerate(('cac','can','pil','cab','fan','bot','dus','umb')):
    y,s=Y[nm]; t=28.85+i*.125+np.sqrt(max(0,1560-60*s-y)/2600)
    {'cac':lambda:hit('woodblock',t,60,.5,-6),'can':lambda:hit('cowbell',t,60,.5,-6),'pil':lambda:sw(t-.05,.16,.3,150,1200),'cab':lambda:hit('slit-drum',t,61,.6,-5),'fan':lambda:[wood(t+k*.025,.2) for k in range(4)],'bot':lambda:tri(t,.28,0,.5),'dus':lambda:sw(t,.12,.2,1000,5000),'umb':lambda:(sw(t,.2,.2,300,3000),wood(t+.08,.3,61))}[nm]()
knock(30.15,.25); [tick(29.6+i*.8,.18,i%2==0) for i in range(3)]
hit('finger-cymbals',29.95,60,.26,-9,.2,.7,None,3.); harp(30.35,78,.30,2.4,'melody'); harp(30.75,81,.26,2.4,'melody')                   # 一颗星：旋律的头两个音，再没往下走
# ━━ 小橙块顺着线走，拽：大提琴一根弦慢慢往上拧
[harp(31.22+i*.08,p,.26,.4) for i,p in enumerate((62,64,66,67,69,71,73,74,76))]
q=Band(1.3,.4); q.add('x','cello'); q.note('x',0,57,1.4,.45,0); [q.bend('x',.15+k*.01,700*(k/100)**1.7,1200) for k in range(101)]; y=q.render('x')[int(.12*SR):int(1.24*SR)]; u=np.linspace(0,1,len(y)); M.put(31.26,level(y,0)*((.12+.88*u**1.6)*np.clip(u/.05,0,1)*np.clip((1-u)/.012,0,1))[:,None],.62,-.1,.25); SC.append([31.3,57,1.1,'tighten'])
pk('pvn',32.38,81,.4,.3)
# ━━ 钥匙
wood(32.8,.35,61,-.2); wood(32.84,.25,60,-.2); hit('woodblock',33.06,61,.35,-5); hit('woodblock',33.14,62,.42,-5); knock(33.24,.75); wood(33.24,.5); squeak(33.36,.22,260,420,.05)
# ━━ 三个互相看。叮
tri(33.76,.42,.15,1.6); pk('pvn',34.22,86,.55,.3); squeak(34.24,.24,500,1300,.05); [hit('woodblock',34.3+i*.09,62-i,.12,-8) for i in range(3)]
[harp(34.42+i*.0165,p,.28+.022*i,1.6) for i,p in enumerate((38,40,42,45,47,50,52,54,57,59,62,64,66,69,71,74,76,78,81,83,86,88,90))]; sw(34.45,.35,.22,300,7000,0,1)
# ━━ 全开：小提琴群接过旋律。飞过春窗长笛进，飞过夏窗大管进，飞过秋窗竖琴往下掉，落到大全景，冬天的大提琴托住
G0=34.8
for i in range(8):
    t=G0+bar(i); c=PR[i]; b,h=CH[c]; k=1. if i<6 else .72; oom(t,c,1.15*k); (boom(t,.42) if i<6 else None); [tick(t+q*B,.20 if q==0 else .13,q==0) for q in range(3)]
    if i<6: theme(t,i,lambda t,m,d:ln('vn',t,m,d*1.0,.72,-.4 if d>.5 else 0,'melody')); theme(t,i,lambda t,m,d:ln('va',t,m-12,d,.6))
    else: theme(t,i,lambda t,m,d:ln('flute',t,m,d*.95,.62,0,'melody'))
    if i<6: ln('vc',t,b+12 if b<43 else b,3*B*.99,.6); ln('cb',t,b if b<46 else b-12,3*B*.99,.5)
for i in(1,2,3,4,5):                                              # 春：八分音符的小花边
    h=CH[PR[i]][1]; t=G0+bar(i); [ln('flute',t+j*B/2,p,B/2*.9,.50+.08*(j%2==0)) for j,p in enumerate([h[0]+24,h[1]+12,h[2]+12,h[0]+24,h[1]+24,h[2]+12])]
for i in(2,3,4,5):                                                # 夏：还在说
    h=CH[PR[i]][1]; t=G0+bar(i); [ln('bsst',t+j*B/2,p-12,.12,.50+.1*(j%2)) for j,p in enumerate([h[0],h[2],h[1],h[2],h[2]+2,h[2]])]
for i in(2,3,4,5):                                                # 秋
    h=CH[PR[i]][1]; t=G0+bar(i); [harp(t+B+j*B/3,m,.50-.03*j,1.2) for j,m in enumerate([h[2]+24,h[1]+24,h[0]+24,h[2]+12,h[1]+12,h[0]+12])]
for i,(p,q) in enumerate(((57,54),(59,None),(54,57))): t=G0+bar(3+i); ln('cello',t,p,(1.15 if q is None else .78),.72); (ln('cello',t+.8,q,.38,.66) if q else None)     # 冬：对着唱一条低的
ln('cello',G0+bar(6),52,1.15,.6); ln('cello',G0+bar(7),57,1.1,.55)
hit('cymbal',38.4-.62,64,.5,-34,0,.4,None,2.)
[gk(38.5+i*.3,[86,90,93,98][i],.26,(-1)**i*.5) for i in range(4)]
punch(42.2,.62); [pop(42.32+d*.85,.2,420+60*i) for i,d in enumerate((0,.12,.2,.3,.42))]
wood(43.6,.2); [pop(43.78+i*.08,.24,460+80*i) for i in range(4)]; [harp(43.8+i*.07,p,.34,1.2) for i,p in enumerate((81,86,90,93))]
# ━━ 只剩两个人。竖琴把头一句再说一遍，慢下来；它坐下来，钟就不走了
harp(44.4,74,.40,1.,'melody'); [tick(45+i*B,.26-.04*i,i%3==0) for i in range(4)]
harp(45.0,50,.32,2.); harp(45.4,57,.20,1.6); harp(45.8,62,.20,1.6); harp(45.0,78,.52,1.8,'melody'); harp(45.8,81,.46,1.6,'melody'); harp(46.25,76,.40,1.4,'melody'); ln('cello2',45.0,50,1.5,.42)
[hit('woodblock',45.56+i*.125,61+i%2,.12,-8,.5-.05*i) for i in range(6)]; knock(46.54,.22)
harp(46.95,78,.42,1.4,'melody'); harp(47.2,76,.38,1.4,'melody'); harp(47.46,74,.46,1.8,'melody'); harp(47.46,38,.36,1.8); harp(47.49,50,.30,1.8); harp(47.52,57,.26,1.8); harp(47.55,66,.24,1.8); gk(47.60,86,.20)
# ── 弹
S={k:bd.render(k) for k in PZ or('harp','pcb','pvc','pva','pvn')}
def sing(name):
    N_=sorted(L[name]); inst=INST[name]; q=Band(D,2,seed=5); q.add('x',inst); sus=not name.endswith('st'); N2=[]
    for i,(t,p,d,v,g) in enumerate(N_):
        o=onset(inst,p)*(.85 if sus else .8); prev=N_[i-1][0]+.06 if i and N_[i-1][0]>t-.6 else 0; s=max(t-o,prev); q.note('x',s,p,d+(t-s)+(.03 if sus and i+1<len(N_) and N_[i+1][0]-t-d<.06 else 0),v,.004)
        for k in range(16): q.bend('x',s+k*.012,100*g*(1 if name=='rec' else max(0,1-k/(9 if g>-2 else 14))))
        q.bend('x',t+d+.05,0); N2.append((t,p,max(d,.1),v))
    y=ride(q.render('x'),N2,16,0)
    return y
for k in L: S[k]=sing(k)
MIX=dict(harp=(-1.5,-.15,.35),pcb=(-13,.1,.15),pvc=(-6,.15,.2),pva=(-10,-.2,.2),pvn=(-.5,-.1,.25),flute=(-1,.2,.4),flst=(-3,.2,.3),bsn=(0,.15,.25),bsst=(-1.5,.15,.2),cello=(1.5,-.2,.35),cello2=(-6,-.2,.3),vn=(3.5,-.25,.45),va=(-6,.1,.4),vc=(-9,.2,.35),cb=(-15,.15,.2),rec=(-1.5,.05,.25))
x=np.arange(len(S['harp']))/SR
E={'flute':[0,1,35.9,1,36.0,.50,41.9,.50,42.0,1.05,48,1.05],'harp':[0,1,37,1,37.2,.75,42,.75,42.5,1,48,1],'cello':[0,1,38.3,1,38.4,.8,48,.8],'bsst':[0,1,37,1,37.1,.55,48,.55]}
for k,(db,pan,wet) in MIX.items():
    if k in S: y=level(S[k],db); y=y*np.interp(x,E[k][::2],E[k][1::2])[:,None] if k in E else y; M.put(0,y,1,pan,wet)
X=M.dry+.55*room(M.wet,1.5,5200); X*=np.interp(np.arange(len(X))/SR,[34.3,34.8],[.82,1])[:,None]; X=master(X[:int(D*SR)]); t=np.arange(len(X))/SR; X*=np.interp(t,[0,.005,D-.35,D-.02],[0,1,1,0])[:,None]
write(H+'/out/music.wav',X); json.dump(sorted(SC),open(H+'/out/score.json','w')); print('响度',round(lufs(X),1)); print('每秒',[round(float(20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6))) for i in range(D)])
