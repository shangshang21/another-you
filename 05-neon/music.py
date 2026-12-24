# 《骑手》配乐：雨夜的电钢琴和中音萨克斯，一百二十拍摇摆。曲子原创。四样乐器都是真人录音的采样，用 play.py 弹：
#   电钢琴 jRhodes3d，Jeff Learman，CC BY 4.0      萨克斯 MTG Solo Saxophones（MTG / kinwie），CC BY 4.0
#   低音提琴 Sneakybass、鼓刷 Swirly Drums，Karoryfer Samples，CC0
# 接单时电钢琴先起个头；上路萨克斯进来；跳起来那两秒所有人停手，只留一个长音；开箱后从 E 小调亮到 G 大调。
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); sys.path.insert(0,os.path.join(H,'..','lib'))
from snd import *; from play import Band,level,finish,ride
D=38; M=Mix(D,2099); R=M.rng; B=.5; h=np.random.default_rng(5); SC=[]
BD=Band(D,2); BD.inst('ep','jlearman.jRhodes3d/jRhodes3d-st.sfz',200); BD.inst('sax','MTG.SoloSax/MTG Solo Saxophones/MTG Alto Sax.sfz',64,cc=((80,50),(3,66)))
BD.inst('bass','karoryfer.sneakybass/Programs/02-sneakybass_pluck.sfz',64); BD.inst('drum','karoryfer.swirly-drums/Programs/Full_kit.sfz',128)
def ep(t,ns,d,v,roll=.012,part='chord'):
    for j,n in enumerate(ns): SC.append([round(t+j*roll,3),n,round(d,3),part]); BD.on('ep',t+j*roll+h.normal(0,.005),n,d,v*(.88+.16*j/max(1,len(ns)-1))+h.normal(0,.015))
def bass(t,n,d,v=.68): SC.append([round(t,3),n,d,'bass']); BD.on('bass',t+h.normal(0,.004),n+12,d*.94,v+h.normal(0,.03))
def hit(t,n,v,d=.2): BD.on('drum',t+h.normal(0,.004),n,d,max(.05,v+h.normal(0,.03)))
STIR,FAST,TAP,RIDE,FOOT,KICK,CRASH,TOM=60,64,38,51,44,36,49,41
V=dict(Em=[55,59,62,66],A13=[55,61,66],C=[52,55,59,62],Am=[55,59,60,64],B7=[57,63,67],G=[54,57,59,62],C11=[52,54,59,62],D13=[52,55,60,64,71],Bm=[50,54,57,62])
# 0–4 灯牌通电：电钢琴一个和弦，慢慢化开
ep(.5,[40,52]+V['Em'],3.3,.40,.05); ep(2.42,[71],1.4,.46); ep(2.75,[74],1.1,.42); ep(3.42,[66],.6,.38)
# 4–8 接单：左手起头，贝斯跟上
for t0,c in((4,'Em'),(6,'A13')):
    for b,d,v in((0,.55,.46),(1.66,.22,.36),(2.66,.45,.42)): ep(t0+b*B,V[c],d,v)
for t,n,d in((4,40,.8),(4.83,40,.15),(5,47,.45),(5.5,43,.45),(6,45,.8),(6.83,45,.15),(7,40,.45),(7.5,39,.45)): bass(t,n,d,.6)
for b in range(8):
    hit(4+b*B,STIR,.36,.45)
    if b>=4: hit(4+b*B,RIDE,.30)
    if b%2: hit(4+b*B,FOOT,.38)
[hit(7.5+k*B/3,TAP,.26+.08*k) for k in range(3)]
# 8–18 上路：五小节
for i,c in enumerate(('Em','A13','C','Am','B7')):
    t0=8+2*i
    for b,d,v in (((0,.3,.52),(1.66,.3,.44),(3.33,.2,.40)),((.66,.4,.46),(2,.25,.44),(2.66,.4,.42)))[i%2]: ep(t0+b*B,V[c],d,v)
W=[40,38,37,35, 33,37,40,38, 36,40,43,42, 45,43,40,36, 35,39,42,45]
for i,n in enumerate(W):
    bass(8+i*B,n,.46,.74)
    if h.random()<.2: bass(8+i*B+.33,n,.12,.42)
for b in range(20):
    t=8+b*B; q=1+.18*(b>=12); hit(t,RIDE,.46*q); hit(t,FAST if b>=12 else STIR,.36,.45)
    if b%2: hit(t+.33,RIDE,.32*q); hit(t,FOOT,.5,.1); hit(t,TAP,.44*q)
    if b%4==0: hit(t,KICK,.44)
    if h.random()<.35: hit(t+.33,TAP,.20)
    if b in(6,14): hit(t+.33,KICK,.36)
hit(8,CRASH,.40,1.5); [hit(17+k*B/3,TAP,.26+.07*k) for k in range(6)]; hit(17.67,TOM,.5); hit(17.83,TOM,.6)
X=lambda b0,L,lag=.024:[(b0+b*B+lag,n,d*B,v) for b,n,d,v in L]          # 比拍子拖一点点
A=X(8,[(-.34,71,.34,.62),(0,74,1.5,.78),(1.66,73,.3,.6),(2,71,.62,.66),(2.66,69,.3,.58),(3,71,.95,.7),(4,66,1.9,.68),(6.66,64,.3,.55),(7,66,.62,.62),(7.66,69,.34,.66),
 (8,71,1.5,.78),(9.66,74,.34,.68),(10,76,1.2,.82),(11.33,74,.5,.66),(12,72,.62,.7),(12.66,71,.3,.62),(13,72,.62,.7),(13.66,74,.3,.7),(14,76,.95,.82),(15,74,.6,.72),(15.66,72,.3,.66),
 (16,71,.62,.72),(16.66,72,.3,.7),(17,74,.62,.78),(17.66,75,.3,.76),(18,76,.62,.84),(18.66,75,.3,.76),(19,74,.3,.74),(19.33,75,.3,.8),(19.66,76,.32,.86)])
# 18–20.5 腾空：大家都停手，就它一个人还挂在半空
A+=[(18.0,78,2.15,.86)]
ep(18.0,V['Em'],.12,.5); hit(18,CRASH,.34,2); hit(18,KICK,.5)
# 20.5–25 屋顶：雨和电钢琴
hit(20.5,KICK,.55); hit(20.5,TOM,.4)
ep(20.9,[45]+V['Am'],1.9,.36,.045); ep(22.9,[38]+V['D13'],1.9,.34,.045); bass(20.9,33,1.8,.5); bass(22.9,38,1.6,.46)
for t,n,d,v in((21.75,71,.6,.48),(22.25,67,.5,.44),(23.75,76,.45,.50),(24.15,74,.6,.46)): ep(t,[n],d,v,part='fill')
# 25 开箱：和弦一路往上铺，太阳跟着上来，萨克斯轻轻接住
for i,n in enumerate((43,50,54,59,62,66,69,74,78,81)): ep(25+i*.055,[n],1.95,.42+.012*i,0)
hit(25,CRASH,.36,3); bass(25,31,1.9,.6)
A+=[(25.95,71,.36,.55),(26.33,74,.34,.6),(26.69,78,.34,.64),(27.05,79,1.35,.74),(28.42,78,.30,.62),(28.74,76,.30,.6),(29.06,74,.86,.64),(29.94,72,.30,.55),(30.26,71,.62,.58)]
ep(27,[48]+V['C11'],1.9,.42,.03); ep(29,[45]+V['Am'],.95,.38,.02); ep(30,[50]+V['D13'],.95,.38,.02)
for t,n,d in((27,36,1.8),(29,33,.9),(30,38,.9)): bass(t,n,d,.56)
for b in range(8): hit(27+b*B,STIR,.30,.45); (hit(27+b*B,RIDE,.24) if b>=2 else 0); (hit(27+b*B,FOOT,.3) if b%2 else 0)
# 31 天亮：慢悠悠晃着走
for t,c,lo in((31,'G',43),(33,'C11',36),(35,'Bm',47),(36,'D13',38)):
    ep(t,V[c],.7,.40,.02); (ep(t+1.33,V[c],.5,.32) if t<35 else ep(t+.5,V[c],.35,.32))
for t,n,d in((31,43,.8),(32,38,.45),(32.5,35,.45),(33,36,.8),(34,43,.45),(34.5,40,.45),(35,35,.9),(36,38,.9),(37,31,.95)): bass(t,n,d,.56)
for b in range(12):
    t=31+b*B; hit(t,STIR,.32,.45); hit(t,RIDE,.30)
    if b%2: hit(t+.33,RIDE,.20); hit(t,FOOT,.36,.1); (hit(t,TAP,.2) if b%4==3 else 0)
A+=[(31.52,71,.42,.58),(32.02,74,.80,.66),(32.86,71,.16,.5),(33.02,76,1.10,.68),(34.18,74,.30,.58),(34.52,71,.42,.56),(35.02,69,.42,.56),(35.52,71,.30,.56),(35.86,69,.16,.5),(36.02,67,.80,.6)]
for i,n in enumerate((43,54,59,62,69,74)): ep(37+i*.05,[n],1,.40,0)
hit(37,RIDE,.3,1)
A.sort(); SC+=[[round(t,3),n,round(d,3),'melody'] for t,n,d,v in A]; BD.sing('sax',A,h,scoop=70,vib=(1,52),leg=64)
# 踏板：有律动的时候不踩，屋顶和开箱踩
for a,b in((.45,3.95),(20.85,22.84),(22.88,24.9),(24.99,26.94),(26.99,28.95),(36.98,38)): BD.pedal('ep',a,1); BD.pedal('ep',b,0)
P,S,Q,K=(BD.render(k) for k in('ep','sax','bass','drum')); x=np.arange(len(P))/SR; S=ride(S,A); Q=ride(Q,[(t,n,d,.6) for t,n,d,p in SC if p=='bass']); Q=Q-.72*lp(Q,95,1); Q=sosfilt(butter(2,42,btype='high',fs=SR,output='sos'),Q,axis=0)
P*=np.c_[1+.22*np.sin(2*np.pi*4.6*x),1-.22*np.sin(2*np.pi*4.6*x)]          # 老电钢琴自带的那种左右晃
M.put(0,level(S,0),1,.06,.34); M.put(0,level(P,-5),1,wet=.16); M.put(0,level(Q,-12),1,wet=.04); M.put(0,level(K,-13),1,wet=.10)
# 环境：雨、灯牌、提示音、旁边掠过的车、心跳、落地、鸟
Z=.16
def fx(t,x,v=1.,pan=0,wet=.3): M.put(t,x,v*Z,pan,wet)
def noise(t,d,a,b,v,pan=0): n=int(d*SR); x=np.linspace(0,1,n); s=R.normal(0,1,n); lo,hi=bp(s,a*.6,a*1.6,1),bp(s,b*.6,min(b*1.6,16000),1); fx(t,(lo*(1-x)+hi*x)*np.sin(np.pi*x)**.6,v,pan,.2)
x=np.arange(M.N)/SR; M.dry+=bp(R.normal(0,1,(M.N,2)),900,7500,1)*(np.interp(x,[0,.5,4,8,18,18.1,20.5,20.7,25.4,27.4],[0,1,1,.55,.55,.2,.2,1,1,0])*.0075)[:,None]
for t in (.35,.42,.5,.58,1.15,1.22,1.33,1.45,2.4): k=int(.05*SR); y=np.arange(k)/SR; fx(t,bp(np.sign(np.sin(2*np.pi*100*y)),200,5000,1)*np.exp(-y/.02)*R.uniform(.3,1),.16,R.uniform(-.4,.4),.3)
n=int(3.4*SR); y=np.arange(n)/SR; fx(.6,bp(np.sign(np.sin(2*np.pi*100*y)),300,2500,1)*np.interp(y,[0,.1,2.9,3.4],[0,.5,.5,0]),.022)
for i,m in enumerate((76,83,88)): k=int(.5*SR); y=np.arange(k)/SR; fx(4.05+i*.09,(np.sin(2*np.pi*hz(m)*y)+.3*np.sin(4*np.pi*hz(m)*y))*np.exp(-y/.09)*np.clip(y/.003,0,1),.16,0,.5)
for t,p in ((8.9,-.9),(10.7,-.9),(11.5,.9),(13.2,-.6),(14.8,.9),(15.9,-.9),(17.0,.9)): k=int(.8*SR); y=np.arange(k)/SR; fx(t,bp(R.normal(0,1,k),300,2200,1)*np.exp(-((y-.38)/.14)**2),.30,p,.3)
noise(7.1,.95,300,4000,.16); noise(16.4,1.6,300,5000,.20)
for t,v in((18.45,.7),(18.62,.45),(19.4,.7),(19.57,.45)): fx(t,drum(R,46,.7,.05),v*1.3,0,.1)
fx(20.5,drum(R,60,.6,.9),1.6,0,.3); noise(20.5,.3,2000,400,.2); noise(24.0,1.05,300,6000,.13)
for i in range(9): u=R.uniform(31.3,37); k=int(.09*SR); y=np.arange(k)/SR; [fx(u+j*.13,np.sin(2*np.pi*(3600+R.uniform(-500,900)+2600*y*np.sin(60*y))*y)*np.sin(np.pi*y/.09),.07,R.uniform(-.8,.8),.5) for j in range(R.integers(1,4))]
json.dump(SC,open(H+'/out/score.json','w')); M.out(H+'/out/music.wav',room=1.7,tone=5500,fade=.7,drive=.22,comp=.08); finish(H+'/out/music.wav',FF)
