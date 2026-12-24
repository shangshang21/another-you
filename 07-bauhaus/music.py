# 《圆》配乐：方的＝木琴、马林巴、木鱼当节拍器，一格一个音，站得笔直；圆的＝单簧管从这个音滑到那个音，中间不停，底下一把低音提琴。
# 开头那条进行曲（do do sol sol mi mi do）全是正拍。四格各让一个角以后，还是这条调子，单簧管吹，后半拍往后一靠，变成摇摆：什么都没多，只是角圆了。
#   木琴、马林巴、颤音琴、木鱼、响棒、大鼓 VCSL（Versilian Studios），CC0；单簧管 VSCO 2 CE，CC0；低音提琴 Sneakybass、鼓刷 Swirly Drums（Karoryfer），CC0
# C 大调，一拍半秒，原创。用 ~/work/ears/v/bin/python 跑。
import sys,os,json,re; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); os.environ['EARSHOT_HOME']=os.path.expanduser('~/.earshot/samples'); sys.path.insert(0,os.path.join(H,'..','lib'))
from snd import *; from earshot import Band,level,ride; from earshot.band import aweight,room,master,write,lufs
from scipy.ndimage import gaussian_filter1d
D=48; M=Mix(D,1919); R=M.rng; B=.5; S=2/3; SC=[]; os.makedirs(H+'/out',exist_ok=True)
T=lambda d:np.arange(int(d*SR))/SR
def wide(name,src):                        # 弯音放宽到上下一个八度
    s=open(os.path.join(os.environ['EARSHOT_HOME'],'VSCO-2-CE',src),encoding='utf-8',errors='ignore').read().replace('\\','/'); s=s.replace('default_path=','default_path='+os.path.join(os.environ['EARSHOT_HOME'],'VSCO-2-CE')+'/').replace('<global>','<global>\nbend_up=1200\nbend_down=-1200',1); f=f'{H}/out/{name}.sfz'; open(f,'w').write(s); return f
CLW=wide('clarinet-wide','ClarinetSus.sfz')
_c={}
def one(inst,p,vel,d=1.2,ref=.027):        # 单独弹一个音，量响度，推到一样重
    if (inst,p,vel,d) not in _c:
        q=Band(d,1.6); q.add('x',inst); q.bend('x',0,-13 if inst=='xylophone' else 0); q.note('x',.03,p,d,vel,0); y=next(y for y in(q.render('x') for _ in range(9)) if np.abs(y).max()>1e-4); w=aweight(y.mean(1)); i=int(.02*SR); y=y*ref/np.sqrt((w[i:i+int(.22*SR)]**2).mean()); y[-3000:]*=np.linspace(1,0,3000)[:,None]; _c[inst,p,vel,d]=y
    return _c[inst,p,vel,d]
def hit(inst,t,p,v,db=0,pan=0,wet=.2,part=None,d=1.2):
    M.put(t-.03+R.normal(0,.002),one(inst,p,round(float(np.clip(.35+.6*v,.3,.95)),1),d),10**((db+20*np.log10(max(v,.02)/.5))/20),pan,wet)
    if part: SC.append([round(t,3),p,.3,part])
def xy(t,m,v=.4,pan=0,wet=.22,part='xylo'):
    if m>=67: hit('xylophone',t,m,v,4.5,pan*.7,wet,part)
    else: hit('marimba',t,m,v,1,pan*.7,wet,part)
def mar(t,m,v=.4,pan=0,wet=.25,part='marimba'): hit('marimba',t,m,v,-1,pan*.7,wet,part)
def vib(t,m,v=.3,pan=0,part='vibes',d=2.): hit('vibraphone',t,m,v,1,pan*.7,.45,part,d)
def tick(t,v=.3,hi=0,pan=.25): hit('woodblock',t,62 if hi else 60,v,-3,pan,.12)
def clack(t,v=.5,k=60,pan=0): hit('claves',t,k,v,-2,pan,.2)
def boom(t,v=.5): hit('bass-drum',t,60,v,-6,0,.15)
def cur(ms,d,sm=.05): x=np.arange(0,d,.008); m=np.interp(x/d,np.linspace(0,1,len(ms)),ms); return x,gaussian_filter1d(m,max(1,sm/.008),mode='nearest')
def roll(t,d,ms,v=.3,pan=(0,0),trem=0,shape=None,part='glide',up=12):      # 圆滚过去：单簧管一口气，手指一个个慢慢抬
    ms=[m+up for m in ms]; x,m=cur(ms,d); c=int(round((max(ms)+min(ms))/2)); q=Band(d+.4,.3); q.add('x',CLW); q.note('x',0,c,d+.45,.62,0); q.bend('x',0,100*(m[0]-c),1200); [q.bend('x',.3+a,100*(b+.12*np.sin(2*np.pi*5.3*a)*min(1,a/.4)-c),1200) for a,b in zip(x,m)]
    for _ in range(9):                     # 短音偶尔会在录音还没读进来时就弹完，出来是空的：空了就重弹
        y=q.render('x')[int(.3*SR):int((.3+d)*SR)]
        if np.abs(y).max()>1e-4: break
    z=np.arange(len(y))/SR; u=np.clip(z/d,0,1); y=y/np.sqrt((aweight(y.mean(1))**2).mean())*.027
    e=np.clip(z/min(.035,d*.2),0,1)*np.clip((d-z)/min(.07,d*.3),0,1)*(np.interp(u,*shape) if shape else 1)*(1-trem*.5+trem*.5*np.cos(2*np.pi*z*(3.2/d**.3))); p=np.interp(u,[0,1],pan)*.7
    M.put(t,y*(e[:,None]*np.stack([1-np.maximum(0,p),1+np.minimum(0,p)],1)),10**((1+20*np.log10(v/.3))/20),0,.22)
    if not np.isfinite(y).all(): raise ValueError((t,d,ms,c))
    if part: n=max(1,len(ms)-1); [SC.append([round(t+i*d/n,3),ms[i],round(d/n,3),part]) for i in range(n)]
def air(t,d,a,b,v=.2,up=1): y=T(d); x=y/d; n=R.normal(0,1,len(y)); M.put(t,(bp(n,a,a*2.2,1)*(1-x)+bp(n,b,b*2.2,1)*x)*(x**1.3 if up else (1-x)**1.6*np.clip(y/.01,0,1)),v*.07,0,.2)
def pop(t,v=.6): y=T(.16); M.put(t,np.sin(2*np.pi*np.cumsum(300+900*(1-np.exp(-y/.02)))/SR)*np.exp(-y/.03),v*.16,0,.35); hit('slit-drum',t,61,.6,-2)
bd=Band(D,2,seed=19); bd.add('bass','upright-bass'); bd.add('kit','brush-kit'); bd.add('cl','clarinet'); BN=[]
def bass(t,m,v=.6,d=1.,bend=0):
    bd.note('bass',t,m,d,min(.95,.35+v*.7),.003); BN.append((t,m,d,v)); SC.append([round(t,3),m,round(d,3),'bass'])
    if bend: [bd.bend('bass',t+.02+k*.01,-100*bend*(1-min(1,k/9))) for k in range(10)]
def kit(t,p,v,d=.3): bd.note('kit',t,p,d,v,.004)
# ── 节拍器：从片头响到他停住。该静的地方不响
for i in range(1,89):
    t=i*B
    if 33<=t<34 or 17.45<t<18 or t>=44.4 or 8.5<t<10.5 or t in(21,21.5): continue
    tick(t,.42 if t<4.5 or 25.5<=t<30.5 or t>=41.5 else .20 if t<34 else .24,i%4==0)
# ── 1 片头：一格一个音，句号是低音
for t,m,p in((.5,72,-.3),(1,67,.3),(1.5,76,-.3),(2,72,.3),(2.5,79,-.2)): xy(t,m,.55,p,part='melody'); mar(t,m-12,.16,p)
bass(3,36,.85,1.4,2); roll(3.22,.24,[43,55],.20); clack(3.66,.45,60); roll(4.02,.48,[43,48,36],.34,(.3,-.7),.4)
# ── 2 城：四四方方的进行曲；他从底下滚过去
TH=[72,72,67,67,76,76,72,None]; T2=[74,74,69,69]
for i,m in enumerate(TH):
    t=4.5+i*.25
    if m: xy(t,m,.50 if i%2==0 else .42,(-1)**i*.3,part='melody')
for i,m in enumerate((36,31,36,31)): bass(4.5+i*B,m,.5,.32); [mar(4.75+i*B,q,.18,.2) for q in(60,64)]
roll(4.62,1.75,[43,48,46,50,48,55],.17,(-.8,.8),.45)
# ── 3 舞，然后一起滑下来
for i,m in enumerate(T2): t=6.5+i*.25; xy(t,m,.50,(-1)**i*.35,part='melody')
for i in range(2): boom(6.5+i*B,.4); bass(6.5+i*B,[38,33][i],.5,.32); [mar(6.75+i*B,q,.18) for q in(62,65)]
roll(7.4,.46,[53,46,38],.36,(-.7,-.2),.3); bass(7.82,33,.7,.9,2); boom(7.82,.42); [xy(7.88+i*.09,[69,67,62][i]+0,.24-.04*i,-.2) for i in range(3)]; xy(8.12,88,.14,-.3); xy(8.2,86,.12,-.3)
# ── 4 数角：四下，三下，零下
for i in range(4): xy(8.56+i*.09,84,.44,-.4+.2*i)
[mar(8.5,m,.30) for m in(60,64,67)]
for i in range(3): xy(9.06+i*.09,81,.44,-.3+.3*i)
[mar(9.0,m,.30) for m in(57,60,65)]
bass(9.56,36,.7,.8,2); roll(10.04,.36,[48,50,67],.20,shape=([0,1],[.5,1])); clack(10.44,.5,60)
# ── 5 挤：踩一下高一截，嘭
bass(10.52,31,.55,.5)
for i,t in enumerate((11.0,11.5,12.0)): boom(t,.55); bass(t,[36,38,41][i],.6,.35); [xy(t,m+i*2,.30,(j-1)*.4) for j,m in enumerate((67,68,73))]
roll(11.55,.64,[58,60,64,71],.20,(0,0),.5,([0,.8,1],[.3,1,1.2]),up=8); pop(12.22,.9); roll(12.25,.25,[50,74],.30)
# ── 6 滑：来，回，来
for t,m in((12.5,36),(13.25,33),(14.0,31)): bass(t,m,.7,.55,2)
roll(12.52,.62,[43,48,55],.32,(-.6,.6),.35); roll(13.27,.62,[41,45,53],.32,(.6,-.6),.35); roll(14.02,.5,[38,46,60],.34,(-.6,.8),.35)
for t,m,p in((12.74,79,-.2),(12.94,84,.3),(13.41,81,.5),(13.6,77,.1),(14.24,79,.2),(14.36,86,.6)): xy(t,m,.36,p)
# ── 7 鼓：吸气，呼气，再吸
roll(14.52,.4,[38,48],.24,(-.7,0),.4); bass(14.95,41,.65,.8); [mar(14.95,m,.24) for m in(60,65,69)]
air(15.05,.24,500,1400,.3); air(15.29,.26,1400,400,.24,0); [xy(15.2+.05*i,[81,84][i],.3,(i-.5)) for i in(0,1)]; [xy(15.5+.05*i,[77,72][i],.2,(i-.5)) for i in(0,1)]
air(15.7,.5,400,2600,.4); roll(15.68,.53,[53,55,59,66],.26,(0,0),.5,([0,1],[.35,1.2])); boom(16.2,.5); roll(16.22,.27,[62,41],.22)
# ── 8 小橙块：叮；叮，严丝合缝；停一拍
for i in range(3): xy(16.55+i*.13,88+(i%2)*3,.10,-.5+.12*i)
vib(16.92,79,.40,-.4); vib(17.42,84,.48); clack(17.44,.45,60); bass(17.44,36,.42,.5)
roll(17.72,.70,[41,48,46,55],.30,(-.8,.8),.4); [xy(18.3+i*.1,[74,71,69][i],.20) for i in range(3)]; vib(18.5,81,.32,.5); [xy(18.62+i*.09,91+(i%2)*3,.10,.3+.12*i) for i in range(3)]
# ── 9 跷跷板：一拍歪一截，他往上，楼往下
[mar(19,m,.24) for m in(60,64,67)]; roll(19.0,1.7,[43,45,48,53,60],.20,(-.5,.5),.3,([0,1],[.6,1.1]))
for i,t in enumerate((19,19.5,20,20.25,20.5,20.75)): bass(t,[48,45,43,41,39,38][i],.55+.05*i,.22); (boom(t,.28+.05*i) if i else None)
[xy(20.52+k*.06,84-3*k,.13+.02*k,.3+.1*k) for k in range(7)]; roll(20.74,.25,[62,38],.28,(.3,.8))
# ── 10 出。去。天黑
for t,m in((21,38),(21.25,37)): boom(t,.85); [mar(t,q,.52) for q in(m+12,m+18,m+24)]; bass(t,m-7,.75,.2)
bass(21.52,36,.75,.5,2); boom(21.52,.4); roll(21.6,.4,[48,33+5],.32,(.2,.8),.4); air(21.68,.34,3000,250,.35,1)
# ── 11 夜楼梯：一级一音
for i,m in enumerate((72,71,67,65,64,60)): t=22+i*.25; mar(t,m,.55,-.5+.2*i,.45,'melody'); (bass(t,m-31,.34,.4) if i%2==0 else None); roll(t+.03,.13,[m-19,m-23],.10,part=None)
# ── 12 一个小白点滚过整座城：单簧管一个人
roll(23.5,2.05,[45,52,50,57,55,60],.36,(-.8,.8),.12,([0,.15,.7,1],[.5,1,1,.3])); bass(23.5,33,.42,.95); bass(24.5,38,.38,.95)
for t,m,p in((23.8,81,-.7),(24.12,86,-.3),(24.4,79,0),(24.75,88,.3),(25.05,84,.6),(25.3,76,.8)): vib(t,m,.16,p)
# ── 13 只剩节拍器。一颗星
bass(25.5,33,.36,1.6); vib(26.72,88,.30,.4,d=3.); vib(27.22,83,.15,.4,d=3.)
[vib(28.02+i*.12,[76,83,88][i],.16+.04*i,(i-1)*.5) for i in range(3)]
# ── 14 眼睛一双一双睁开；一格让一个角，一个角一个音，缺的那个最后才来
for t,m,p in((28.75,67,-.5),(29.25,72,.5),(29.5,64,-.5),(30,55,.5)): xy(t,m,.22,p,.35); xy(t+.2,m,.12,p,.35)
for t,m,p in((30.5,60,-.4),(31,64,.4),(31.5,67,-.4)): mar(t,m,.60,p,.35,'melody'); xy(t,m+12,.34,p,.35); bass(t,m-24,.40,.45)
clack(32.06,.22,61,.4); clack(32.22,.22,61,.4)
[mar(32.5,m,.46,.2,.4,'melody' if m==72 else 'marimba') for m in(60,64,67,72)]; xy(32.5,84,.42,.2,.4); bass(32.5,36,.7,.6)
clack(33.16,.75,60); boom(33.16,.6)
# ── 15–17 想通了：同一条调子，后半拍往后靠。单簧管一把从底下抹上来
q0=34.; at=lambda b:q0+b*B
SW=[(0,72,.60,.74),(S,72,.28,.58),(1,67,.60,.66),(1+S,67,.28,.54),(2,76,.60,.78),(2+S,76,.28,.60),(3,72,.95,.68),
    (4,74,.60,.72),(4+S,74,.28,.58),(5,69,.60,.66),(5+S,69,.28,.54),(6,77,.60,.78),(6+S,81,.28,.68),(7,79,.92,.74),
    (8,84,1.58,.84),(9+S,83,.28,.62),(10,81,.60,.74),(10+S,79,.28,.60),(11,76,.90,.70),
    (12,77,.60,.70),(12+S,81,.28,.64),(13,79,.60,.72),(13+S,74,.28,.58),(14,72,.62,.70)]
roll(33.52,.50,[50,51,54,60],.36,(-.2,.1),0,([0,1],[.45,1.15]),part=None)
def onset(p):                               # 单簧管起音慢，每个音慢的还不一样：先量，再提前吹
    y=np.abs(one('clarinet',p,.6,.8).mean(1)); e=np.sqrt(np.convolve(y*y,np.ones(441)/441,'same')); return float(np.clip(np.argmax(e>.4*np.median(e[int(.4*SR):int(.75*SR)]))/SR-.03,0,.14))
OS={p:onset(p) for p in{n[1] for n in SW}}; print('单簧管起音',{k:round(v,2) for k,v in OS.items()})
A=[(at(b)+.022,p,d*B,v) for b,p,d,v in SW]
for t,p,d,v in A:
    s=t-OS[p]*.8; long=d>.4; bd.note('cl',s,p,d+OS[p]*.8,v,.004,'melody'); L=d+OS[p]
    for k in range(int(L/.01)): x=k*.01; bd.bend('cl',s+x,-(70 if d>.25 else 15)*max(0,1-x/(.09+OS[p]*.5))**1.5+(26*np.sin(2*np.pi*5.6*x)*np.clip((x-.28)/.2,0,1) if long else 0))
    SC.append([round(t,3),p,round(d,3),'melody'])
# 低音走路
WK=[36,40,43,45, 38,41,43,47, 48,47,45,49, 50,41,43,31]
for i,m in enumerate(WK[:14]): bass(at(i)+.004,m,.68 if i%2==0 else .60,.44)
bass(at(1+S),43,.3,.12); bass(at(5+S),43,.3,.12); bass(at(9+S),46,.3,.12)
# 方的也跟着晃：马林巴点在反拍上，木琴在单簧管换气的地方插一句
for b,c in((S,(64,69)),(2+S,(64,67)),(4+S,(65,72)),(6+S,(65,71)),(8+S,(67,72)),(10+S,(67,73)),(12+S,(65,72))): [mar(at(b),m,.34,-.35) for m in c]
for b,m,v in((3+1/3,79,.26),(3+S,84,.34),(7+1/3,86,.28),(7+S,83,.34),(11+1/3,85,.28),(11+S,88,.36)): xy(at(b),m,v,.4)
for i,b in enumerate((8,8+1/3,8+S,9,9+1/3,9+S)): xy(at(b),(76,79,84,88,91,96)[i],.14+.02*i,-.4+.16*i)                 # 方的越转越快，转成了圆
for b in range(14):
    kit(at(b),51,.42 if b%2==0 else .50,.5); kit(at(b)+.004,60,.40,.45)
    if b%2: kit(at(b+S),51,.32,.3); kit(at(b),44,.50,.1); kit(at(b),38,.36,.2)
    else: kit(at(b),36,.42)
for t in(36,36.5,37): boom(t,.34); clack(t,.26,60,-.3)
# 他掉下来
[mar(41,m,.36) for m in(60,64)]; bass(41,36,.65,.4); xy(41,84,.34); roll(41.24,.26,[60,41],.26); kit(41.0,51,.4,1.5); boom(41.5,.36); bass(41.5,36,.5,.7,2)
# ── 18 圆房间：节拍器跟着他晃，停不下来
for i in range(6): t=41.54+i*B; roll(t,.44,[43,46,43] if i%2==0 else [43,40,43],.15 if i<4 else .12,(0,0),0,([0,.5,1],[.4,1,.3]))
for t,m in((42,60),(42.5,64),(43,67),(43.5,64)): mar(t,m,.26,.1,.45)
[xy(43.4+i*.13,91+(i%2)*3,.12,.7-.05*i,.3) for i in range(7)]
clack(44.5,.62,60,.1); mar(44.5,55,.40,.1,.4)                                                                       # 垫住了
vib(44.9,79,.26,-.2); vib(45.03,84,.28,.3)
# ── 19 句号
[xy(45.77+i*.0625,[72,74,76,79,81][i],.26,-.4+.15*i,.35) for i in range(5)]
bass(46.5,36,.62,1.4,2); [mar(46.5,m,.32,0,.4) for m in(55,64)]; xy(47,79,.34,.4,.4,'melody'); xy(47.12,84,.38,.4,.4,'melody')
# ── 混
for t in(33.9,): bd.pedal('kit',t,t+.1)
bd.score=[]; Q=bd.render('bass'); K=bd.render('kit'); C=bd.render('cl')
C=ride(C,A,16,0); BN.sort(); Q=ride(Q,[(t,p,max(d,.2),v) for t,p,d,v in BN],16,0); Q=Q-.72*lp(Q,95,1)
M.put(0,level(C,2.5),1,.06,.24); M.put(0,level(Q,-15.5),1,-.06,.08); M.put(0,level(K,-13),1,.05,.15)
X=M.dry+.5*room(M.wet,1.0,5200); X*=np.interp(np.arange(len(X))/SR,[33.2,33.6,41.3,41.6],[.80,1,1,.80])[:,None]; X=master(X[:int(D*SR)]); t=np.arange(len(X))/SR; X*=np.interp(t,[0,.005,D-.35,D-.02],[0,1,1,0])[:,None]
write(H+'/out/music.wav',X); json.dump(sorted(SC),open(H+'/out/score.json','w')); print('响度',round(lufs(X),1)); print('每秒',[round(float(20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6))) for i in range(D)])
