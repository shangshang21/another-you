# 《雨还没停》配乐：电钢琴、低音提琴、鼓刷，七十五拍，F 大调，八小节能一直转。曲子原创。
#   电钢琴 jRhodes3d，Jeff Learman，CC BY 4.0；低音提琴 Sneakybass、鼓刷 Swirly Drums，Karoryfer Samples，CC0
# 乐队在店里。镜头在街上，音乐隔着玻璃；门一开，雨关在外面，音乐到跟前；最后再换回来。门铃 A–F，旋律从这两个音长出来。
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); sys.path.insert(0,os.path.join(H,'..','lib'))
from snd import *; from play import Band,level,finish,ride
D=27.4; B=.8; M=Mix(D,1717); R=M.rng; h=np.random.default_rng(11); SC=[]
BD=Band(D,2)
for k in('ep','mel'): BD.inst(k,'jlearman.jRhodes3d/jRhodes3d-st.sfz',200)
BD.inst('bass','karoryfer.sneakybass/Programs/02-sneakybass_pluck.sfz',64); BD.inst('drum','karoryfer.swirly-drums/Programs/Full_kit.sfz',128)
def ch(b,ns,d,v=.40,roll=.016,part='chord'):
    for j,n in enumerate(ns): t=b*B+.012+j*roll; SC.append([round(t,3),n,round(d*B,3),part]); BD.on('ep',t+h.normal(0,.005),n,d*B,v*(.86+.18*j/max(1,len(ns)-1))+h.normal(0,.014))
def bass(b,n,d,v=.66): SC.append([round(b*B,3),n,round(d*B,3),'bass']); BD.on('bass',b*B+.006+h.normal(0,.004),n+12,d*B*.8,v+h.normal(0,.025))
def hit(b,n,v,d=.3,lag=.008): BD.on('drum',b*B+lag+h.normal(0,.005),n,d*B,max(.05,v+h.normal(0,.025)))
S=2/3                                                     # 摇摆的后半拍
V=dict(Gm9=[53,58,62,69],C13=[52,58,62,69],F9=[52,57,60,67],Dm9=[53,57,60,64],Bb9=[50,57,60,65],A7=[49,55,58,65],G13=[53,59,64,69],Csus=[53,58,62,67],Am9=[55,59,60,64],D7=[54,60,63,70],Bbm=[53,55,61,68],F69=[50,55,57,60,67])
# 和弦：一小节两个，第二下常常落在拍子后面，留出缝
for b,c,d,v in [(0,'Gm9',1.7,.42),(2,'C13',1.5,.38),
  (4,'F9',1.8,.42),(6+S,'Dm9',1.2,.36),
  (8,'Bb9',1.8,.42),(10,'A7',.6,.40),(10+1+S,'A7',.3,.30),
  (12,'Dm9',1.8,.40),(14,'G13',1.4,.38),
  (16,'Gm9',1.5,.42),(17+S,'Gm9',.3,.28),(18+S,'Csus',1.2,.36),
  (20,'Am9',1.7,.44),(22,'D7',1.4,.42),
  (24,'Gm9',1.8,.38),(26,'Bbm',1.7,.36),
  (28,'F9',1.9,.38),(30+S,'Csus',1.1,.30)]: ch(b,V[c],d,v)
ch(32,V['F69'],2.4,.36,.055)
# 旋律：门铃那两个音起头
X=[(1+S,74,.30,.50),(2,77,.30,.52),(2+S,76,.95,.54),                                         # 街上：隔着玻璃漏出来半句
   (5,81,.62,.64),(5+S,77,1.0,.62),(7,79,.62,.58),(7+S,81,.33,.60),                       # 店里：学门铃
   (8,84,1.55,.70),(9+S,81,.33,.58),(10,77,.95,.62),(11,76,.85,.54),
   (12+S,77,.33,.56),(13,74,.95,.58),(14,76,.62,.58),(14+S,77,.33,.58),(15,81,.95,.64),
   (16,82,.95,.66),(17,81,.62,.58),(17+S,79,1.5,.56),
   (20+S,84,.33,.66),(21,81,.95,.64),(22,82,.62,.66),(22+S,84,.33,.68),(23,87,.95,.76),
   (24,86,1.55,.70),(25+S,82,.33,.54),(26,79,.62,.54),(26+S,77,.9,.50),                    # 折纸，盖上
   (29,81,.62,.60),(29+S,77,1.7,.58),
   (33,81,.6,.52),(33+S,77,1.2,.50)]
A=[]
for b,n,d,v in X: t=b*B+.026+h.normal(0,.006); A.append((t,n,d*B,v)); SC.append([round(t,3),n,round(d*B,3),'melody']); BD.on('mel',t,n,d*B,v)
# 空的地方轻轻接一句，下面垫一点
for b,ns,v in((18+S,[72,74,77],.44),(31+S/2,[72,69],.40)):
    for i,n in enumerate(ns): ch(b+i/3,[n],.8,v+.03*i,part='fill')
for b,n in((8,72),(16,74),(23,75),(24,74)): ch(b+.02,[n],.9,.42,part='fill')
# 低音：站在一拍和三拍上，偶尔提前半步溜过去
for b,n,d,v in [(0,31,1.7,.6),(2,36,1.6,.6),(4,29,1.6,.70),(5+S,33,.3,.5),(6,38,1.5,.64),(7+S,36,.3,.48),(8,34,1.6,.68),(10,33,1.5,.64),(11+S,37,.3,.48),
  (12,38,1.6,.68),(13+S,38,.3,.44),(14,31,1.5,.64),(15+S,30,.3,.46),(16,31,1.6,.68),(18,36,1.5,.64),(19,31,.6,.5),(19+S,32,.3,.5),(20,33,1.6,.70),(21+S,33,.3,.46),(22,38,1.0,.66),(23,36,.6,.55),(23+S,33,.3,.5),
  (24,31,1.7,.62),(26,34,1.5,.58),(28,29,1.7,.58),(29+S,29,.3,.4),(30,36,1.4,.54),(32,29,2.2,.54)]: bass(b,n,d,v)
# 鼓刷：一直在搅，二四拍点一下；盖上小屋顶那一拍停手
STIR,TAP,RIDE,FOOT,KICK=60,38,51,44,36
for b in range(0,32):
    if b in(27,): continue
    q=.75 if b<4 or b>=28 else .85 if b>=24 else 1.
    hit(b,STIR,.42*q,.95)
    if b%2: hit(b,TAP,.40*q,.2,.016); hit(b,FOOT,.40*q,.1)
    else: hit(b,KICK,.30*q)
    if 8<=b<24: hit(b,RIDE,.30); (hit(b+S,RIDE,.20) if b%2 else 0)
    if b%4==2 and 4<=b<24: hit(b+S,KICK,.22)
    if b%8==7 and b<24: [hit(b+S+k/6,TAP,.18+.06*k,.12) for k in range(2)]
hit(32,RIDE,.26,2)
for b,e in((0,1.9),(2,3.9),(24,25.9),(26,27.95),(28,30.4),(32,34.2)): BD.pedal('ep',b*B+.05,1); BD.pedal('ep',e*B,0)
for b,e in((8,9.6),(24,25.6),(26+S,28),(29+S,32),(33,34.2)): BD.pedal('mel',b*B+.08,1); BD.pedal('mel',e*B,0)
P,Q,K,Me=(BD.render(k) for k in('ep','bass','drum','mel')); x=np.arange(len(P))/SR
Me=ride(Me,A); Q=ride(Q,[(t,n,d,.6) for t,n,d,p in SC if p=='bass']); Q=Q-.78*lp(Q,95,1); Q=sosfilt(butter(2,42,btype='high',fs=SR,output='sos'),Q,axis=0)
tr=lambda a,p:np.c_[1+a*np.sin(2*np.pi*3.1*x+p),1-a*np.sin(2*np.pi*3.1*x+p)]
P*=tr(.24,0); Me*=tr(.12,1.5)
def room(x,w): M.put(0,x*np.array([1,1]),1,wet=w)
band=[(level(Me,1.5),.22),(level(P,-7.5),.16),(level(Q,-18),.04),(level(K,-13.5),.12)]
# 隔着玻璃：高的听不见了，也小一点。clear=1 是人在店里
def ramp(*p): a=np.array(p,float).reshape(-1,2); return np.interp(np.arange(len(P))/SR,a[:,0],a[:,1])[:,None]
clear=ramp(0,0,3.12,0,3.42,1,22.3,1,23.0,.42,27.4,.30)
for i,(y,w) in enumerate(band): y=y*clear+lp(y,1300,1 if i==0 else 2)*(1-clear)*(1.45 if i==0 else .95); M.put(0,y,1,wet=w)
# ---- 店里店外 ----
Z=.16
def fx(t,x,v=1.,pan=0,wet=.2): M.put(t,x,v*Z,pan,wet)
n=M.N; t=np.arange(n)/SR; I=lambda *p:np.interp(t,*np.array(p,float).reshape(-1,2).T)[:,None]
w=R.normal(0,1,(n,2)); full=bp(w,500,6500,1)*(1+.25*lp(R.normal(0,1,(n,1)),.8)*60).clip(.6,1.5); shut=lp(w,420,2)
M.dry+=full*I(0,0,.25,1,3.1,1,3.62,.0,22.35,0,22.55,.72,24.5,.95,27.4,1)*.034+shut*I(0,0,3.1,0,3.6,1,9.5,1,9.7,1.5,19.1,1.5,19.3,1,22.3,1,22.6,0,28,0)*.014
def drip(t0,f,v,pan,d=.05): k=int(d*SR); y=np.arange(k)/SR; fx(t0,np.sin(2*np.pi*(f*y+f*3*y*y))*np.exp(-y/(d*.2)),v,pan,.25)
for a,b,m_,v in((0,3.1,46,.10),(9.6,19.2,70,.05),(22.4,27.2,64,.09)):          # 雨点：棚子上的、玻璃上的
    for i in range(m_): drip(R.uniform(a,b),R.uniform(700,2600),v*R.uniform(.3,1),R.uniform(-.9,.9),R.uniform(.02,.05))
for i,s in enumerate(np.arange(.93,3.1,.31)):                                      # 踩水
    k=int(.16*SR); y=np.arange(k)/SR; fx(s,bp(R.normal(0,1,k),350,3800,1)*np.exp(-y/.035)*np.clip(y/.004,0,1),.20+.03*i,.5-.09*i,.2)
for s,p,v in((1.5,-.8,.16),(24.6,.8,.14)): k=int(1.7*SR); y=np.arange(k)/SR; fx(s-.85,bp(R.normal(0,1,k),350,3000,1)*np.exp(-((y-.85)/.32)**2),v,p,.3)   # 过车
k=int(.55*SR); y=np.arange(k)/SR; fx(2.30,bp(R.normal(0,1,k),200,1600,1)*np.sin(np.pi*y/.55)**2,.30,0,.2); fx(3.46,drum(R,88,.25,1.2),.85,0,.15)          # 门开、门合
for t0,m_ in((3.2,93),(3.2+S*B,89)):                                               # 门铃 A–F
    k=int(1.5*SR); y=np.arange(k)/SR; f=hz(m_); fx(t0,(np.sin(2*np.pi*f*y)+.35*np.sin(2*np.pi*f*2.76*y)*np.exp(-y/.08)+.18*np.sin(4*np.pi*f*y))*np.exp(-y/.42)*np.clip(y/.002,0,1),.62,.15,.5)
hum=sum(a*np.sin(2*np.pi*f*t+q) for f,a,q in((100,1,0),(150,.35,1),(200,.5,2),(300,.22,.5),(400,.12,0)))[:,None]*(1+.06*np.sin(2*np.pi*.7*t))[:,None]
M.dry+=(hum*.0016+bp(R.normal(0,1,(n,2)),160,700,1)*.0018)*I(0,0,3.2,0,3.7,1,9.5,1,9.8,.7,12.7,.7,12.9,.4,19.1,.4,19.3,.7,22.3,.7,22.5,0,28,0)
for i in range(30): s=R.uniform(6.4,9.5); f=R.uniform(170,420); k=int(.07*SR); y=np.arange(k)/SR; fx(s,np.sin(2*np.pi*(f*y+f*4*y*y))*np.sin(np.pi*y/.07),.13*R.uniform(.4,1),R.uniform(-.5,.5),.15)   # 汤在滚
def tick(t0,f,v,pan=0,tau=.012): k=int(.12*SR); y=np.arange(k)/SR; fx(t0,(np.sin(2*np.pi*f*y)+.5*np.sin(2*np.pi*f*2.7*y))*np.exp(-y/tau),v,pan,.2)
for s in(7.32,7.40,8.72): tick(s,2300,.12,.2,.02)                                 # 夹子
def pap(t0,d,v): k=int(d*SR); y=np.linspace(0,1,k); g=(R.random(k)<.02)*R.uniform(.3,1,k); fx(t0,bp(R.normal(0,1,k)*.15+g*R.normal(0,3,k),1800,9000,1)*np.sin(np.pi*y)**.7,v,.1,.1)
pap(19.47,.48,.22); pap(20.04,.32,.24); pap(20.44,.22,.16); tick(21.62,620,.30,0,.02)      # 折、折、立起来、盖上
for s,f in((8.0,700),(21.84,760)): k=int(.08*SR); y=np.arange(k)/SR; fx(s,np.sin(2*np.pi*np.cumsum(f+2600*y)/SR)*np.exp(-y/.025),.10,0,.2)   # 它眨眼
for a,d,v in((14.28,.62,.055),(16.92,.55,.07)): k=int(d*SR); y=np.linspace(0,1,k); fx(a,bp(R.normal(0,1,k),500,2600,1)*np.sin(np.pi*y**.6)**1.5,v,-.1,.1)   # 吹一口，哈一口
os.makedirs(H+'/out',exist_ok=True); json.dump(SC,open(H+'/out/score.json','w')); M.out(H+'/out/music.wav',room=1.1,tone=5500,fade=.5,drive=.22,comp=.06); finish(H+'/out/music.wav',FF)
