# 《还差一版》：三味线、箫、太鼓、拍子木。停住的时候只剩茶水和鱼漂。一拍半秒，民谣五声音阶，旋律原创。
# 找不到能随便用的真三味线和尺八录音，用的是近亲：弦音用越南筝，和日本筝是一家；拨子打在皮上的那一下用班卓琴，它也是蒙皮的拨弦琴；箫的位置用低音竖笛，滑音和颤音自己弯。
#   班卓 ganjo（itsclipping），CC0     筝、竖笛、大鼓、响棒 VCSL（Versilian Studios），CC0
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); from snd import *; sys.path.insert(0,os.path.join(H,'..','lib')); from play import Band,finish; import json,re
D=48; M=Mix(D,1831); R=M.rng
def x_(d): n=int(d*SR); return n,np.arange(n)/SR
SH,FL,TK,KI=[],[],[],[]
def sham(t,m,v=.42,d=1.1,pan=0,bend=0,tap=1.): SH.append((t,m,d,v,pan,bend))
def ki(t,v=.4,f=1450,pan=0): KI.append((t,f,v))   # 拍子木：两根硬木头对敲
def tok(t,f=620,v=.25,pan=0): n,x=x_(.12); M.put(t,(np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.6*x))*np.exp(-x/.022)+R.normal(0,.25,n)*np.exp(-x/.003),v,pan,.2)
def taiko(t,v=.8,f=56,d=1.6): TK.append((t,f,d,v))
def rim(t,v=.3): tok(t,340,v,.2)
def fl(t,m,d,v=.32,sl=-1.5,pan=.1): FL.append((t,m,d,v,sl)) if m<88 else M.put(t,flute(R,m,d,1.1,sl),v,pan,.7)
def sw(t,d=.3,v=.2,a=600,b=5000,pan=0,up=0): n,x=x_(d); u=x/d; M.put(t,bp(R.normal(0,1,n),a,b,1)*(np.sin(np.pi*u)**1.5 if not up else u**2.2*np.clip((1-u)*12,0,1)),v,pan,.2)
def gl(t,d,a,c,v=.15,pan=0): n,x=x_(d); u=x/d; M.put(t,np.sin(2*np.pi*np.cumsum(a*(c/a)**(u**1.2))/SR)*np.sin(np.pi*u)**.6,v,pan,.3)
def drip(t,f=900,v=.35,pan=0): n,x=x_(.22); M.put(t,np.sin(2*np.pi*np.cumsum(f*(1+1.1*np.clip(x/.07,0,1)))/SR)*np.exp(-x/.045)*np.clip(x/.002,0,1),v,pan,.9)
def plop(t,v=.6): n,x=x_(.5); M.put(t,np.sin(2*np.pi*np.cumsum(170+520*np.clip(x/.16,0,1)**2)/SR)*np.exp(-x/.11),v,0,.6); drip(t+.17,620,.25)
def simmer(t0,t1,v=.05,rate=17):                # 茶水：小泡泡一个接一个
    n,x=x_(t1-t0); e=np.interp(x,[0,.2,t1-t0-.2,t1-t0],[0,1,1,0]); M.put(t0,bp(R.normal(0,1,n),350,1400,1)*e,v*.35,.1,.2)
    t=t0
    while t<t1-.05: t+=R.exponential(1/rate); f=R.uniform(420,1100); q,y=x_(.05); M.put(t,np.sin(2*np.pi*np.cumsum(f*(1+.8*y/.05))/SR)*np.sin(np.pi*y/.05),v*R.uniform(.5,1.8),R.uniform(-.3,.5),.3)
def voice(t,ms,d,v=.2,fall=0,shake=0,f1=750,f2=1250):   # 一船人的"啊"
    for i,m in enumerate(ms):
        n,x=x_(d+.12); f=hz(m+R.normal(0,.12)-fall*(x/d)**2+(.25+shake)*np.sin(2*np.pi*(5+.4*i)*x+i)); ph=2*np.pi*np.cumsum(f)/SR; s=sum(np.sin(h*ph)/h for h in range(1,26)); y=bp(s,f1*.8,f1*1.25,1)+.7*bp(s,f2*.88,f2*1.15,1)+.12*bp(s,2400,3200,1); M.put(t+R.uniform(0,.03),y*np.clip(x/.03,0,1)*np.where(x>d,np.exp(-(x-d)/.04),1),v,(i/(max(1,len(ms)-1))-.5)*1.1,.35)
def board(c,d,v=.7):                              # 一块版拍下来，磨一下，掀起来
    t=c+(.42-.5)*d; sw(t-.17,.17,.16,400,3000,up=1); taiko(t,v,70,.9); ki(t,.3,900); tok(t,260,.5); sw(t+.08*d+.05,.26,.13,1500,8000)
def peel(c,d): sw(c-d*.4,d*.9,.2,1800,9000); sw(c-.05,.22,.12,3000,11000,.4)
# 片头：拍子木越敲越密，三块版
for t,v in ((.06,.4),(.26,.3)): ki(t,v)
board(.55,.5,.75); board(1.55,.44,.7); board(2.4,.44,.85)
for i in range(8): tok(1.17+i*.07,1500+60*(i%3),.05,-.4)
for i in range(9): tok(2.62+i*.07,1300+60*(i%3),.05,-.4)
for t,m in ((2.75,50),(3.0,57),(3.25,62),(3.5,65),(3.75,69)): sham(t,m,.34)
board(4.0,.4,.6)
# 上摇：箫
for t,m,d,s in ((4.15,69,.55,-2),(4.75,74,.45,-2),(5.25,72,.22,0),(5.5,69,.75,0),(6.2,67,.3,-1)): fl(t,m,d,.34,s)
simmer(4.2,6.5,.03,7); sham(4.25,38,.3,2); sham(5.5,45,.25,2)
peel(6.5,.44)
# 过日子：主旋律（能哼的那条）
def tune(t0,notes,v=.42,b=.25,oct=0,drone=1):
    t=t0
    for m,l in notes:
        if m: sham(t,m+oct,v,1.0,0,(-1 if l>=2 else 0)); 
        t+=l*b
    return t
A1=[(69,1),(69,1),(72,1),(74,1),(72,1),(69,1),(67,2)]; A2=[(65,1),(67,1),(69,1),(65,1),(62,2),(0,2)]; A3=[(69,1),(69,1),(72,1),(74,1),(77,1),(74,1),(72,2)]; A4=[(74,1),(72,1),(69,1),(67,1),(69,2),(62,2)]
tune(6.5,A1); tune(8.5,A2[:6],.42); 
for i in range(4): sham(6.5+i*1.,[38,45][i%2],.28,1.4,-.25); rim(7.25+i*1.,.10)
for i in range(8): sw(6.5+i*.25,.22,.1,300,2200,-.2 if i%2 else .1)
sw(8.25,.5,.42,200,2500)
gl(8.55,.42,500,900,.07); tok(9.0,780,.5,.4); [tok(9.0+.24*i+.12,620,.14*.6**i,.4) for i in range(1,5)]; tok(9.55,980,.4); sw(9.25,.3,.12); taiko(9.0,.3,80,.5)
gl(9.8,.3,300,700,.06); sham(10,50,.3,1.6); sham(10,57,.25,1.6)
# 壶：细响，盖子叮
simmer(10.05,12.45,.075,16); 
for t,f,v in ((10.97,2100,.13),(11.72,1700,.18)): n,x=x_(.9); M.put(t,(np.sin(2*np.pi*f*x)+.6*np.sin(2*np.pi*f*1.47*x)+.3*np.sin(2*np.pi*f*2.3*x))*np.exp(-x/.18),v,.1,.5)
sham(10.45,69,.2); sham(10.95,72,.22); sham(11.75,65,.22); sw(11.9,.42,.13,300,1800); sham(12.1,62,.24,1.4,0,-2)
board(12.5,.4,.5); sw(12.62,.35,.1); tok(13.05,520,.42); taiko(13.05,.25,90,.4); tok(13.6,1100,.2); sham(13.05,57,.28); sham(13.3,62,.28); sham(13.6,65,.28); sham(13.85,69,.28); sham(14.1,67,.26)
for i,t in enumerate((14.5,14.58,14.67)): tok(t,300-30*i,.4); taiko(t,.3,75,.5); sw(t,.1,.12,1500,8000)
# 掸灰、换姿势
tune(14.75,A3); tune(16.75-.0,[(74,1)]); 
for i in range(3): sham(14.75+i*1.,[38,45][i%2],.27,1.4,-.25)
for i in range(6): [sw(14.5+i*.4+.14+j*.06,.07,.12,2500,9000,-.6+i*.24) for j in range(4)]; tok(14.5+i*.4+.1,430,.16,-.6+i*.24)
sw(16.85,.35,.3,1500,8000)
for i in range(4): ki(17+i*.5,.42,1450 if i<3 else 1250); taiko(17+i*.5,.32,75,.6)
sham(17,62,.4,.5); sham(17,63,.4,.5); voice(17.5,[57,62,66,69],.42,.17,0,.1); [tok(18+i*.0833,700+90*i,.3,-.5+i*.2) for i in range(6)]; sham(18.5,62,.4,.5); sham(18.5,63,.4,.5); sham(18.5,50,.4,.6)
# 顺着线往下：什么都停，只剩茶水
peel(19.0,.5); simmer(19.2,24.0,.05,9); gl(19.2,1.5,880,160,.035); drip(20.9,520,.2)
for t,f,v in ((21.55,820,.42),(21.72,980,.16),(22.5,760,.45),(22.75,860,.3),(22.98,760,.2)): drip(t,f,v)
tok(22.0,1500,.14); tok(23.0,1500,.2); taiko(22.0,.18,48,.7); taiko(22.42,.12,44,.6); taiko(23.0,.3,48,.7); taiko(23.22,.2,44,.6); plop(23.42,.6)
# 拉
t=24.; i=0
while t<25.3: taiko(t,.22+.4*(t-24)/1.3,62,.5); sham(t+.0,50+int((t-24)*7),.26+.14*(t-24),.35,.15,0,1.2); t+=max(.07,.16-.07*(t-24)); i+=1
sham(24,38,.5,1.5); gl(24.05,1.25,130,240,.1); [tok(24+.23*i,250,.2,.3) for i in range(6)]
taiko(25.3,.8,60,1); sham(25.3,62,.5,1,0,3); sham(25.32,69,.5); sw(25.35,.6,.3,300,4000,up=1); gl(25.4,.55,250,1500,.1); ki(25.3,.35)
taiko(26.0,1.1,48,2); sw(26.0,.95,.5,300,9000); n,x=x_(1.0); M.put(26.0,bp(R.normal(0,1,n),200,7000,1)*np.exp(-x/.22),.6,0,.4)
tok(26.5,1300,.45); gl(26.55,.45,1300,700,.09)
tok(27.16,900,.45); tok(27.27,900,.15); [M.put(27.35+i*.04,bp(R.normal(0,1,900),2000,9000,1)*np.hanning(900),.2,(i%2-.5),.2) for i in range(12)]; [drip(27.4+i*.07,900+130*(i%4),.09,(i%3-1)*.5) for i in range(7)]
sham(28.1,69,.25,1.2); sham(28.35,74,.28,1.4); tok(28.4,1500,.1)
# 正好
sw(29.12,.35,.12); tok(29.12,640,.2); [tok(29.72+i*.1,1150 if i%2 else 950,.2,-.6+i*.12) for i in range(5)]; gl(30.2,.28,400,1500,.12); sw(30.35,.14,.14,500,5000,up=1)
ki(30.5,.75,1300); ki(30.5,.6,820); taiko(30.5,1.15,58,1.4); tok(30.5,280,.8); [sham(30.5,m,.4,1.2) for m in(50,57,62,66)]
tok(30.98,1500,.1); drip(31.8,1050,.55)
# 落
n,x=x_(6.5); u=x/6.5; M.put(32.0,(lp(R.normal(0,1,n),130,2)*3+bp(R.normal(0,1,n),200,2600,1)*.45*u)*np.clip(x/1.1,0,1)**1.6*(.55+.45*u),.55,0,.3)
t=32.1
while t<33.2: taiko(t,.2+.6*(t-32),52,.7); t+=max(.09,.26-.15*(t-32))
gl(32.1,1.1,70,150,.2)
taiko(33.2,1.1,50,1.5); ki(33.2,.5); voice(33.2,[64,66,69,71,73,76],.98,.34,-2,.5); fl(33.2,93,.95,.16,-6); sw(33.25,.95,.25,800,7000)
S1=[62,74,69,74,72,74,69,67,69,81,74,81,79,77,74,72]
for i in range(16): t=34.2+i*.1125; sham(t,S1[i],.46,.4,.1,0,1.3); (sham(t,38,.4,.4,-.2) if i%4==0 else None); (taiko(t,.75,58,.6) if i%4==0 else taiko(t,.35,80,.3) if i%4 in(2,3) else None)
[tok(34.2+i*.225,1700,.1,.4) for i in range(8)]; fl(34.2,86,.42,.2); fl(34.65,84,.2,.2); fl(34.9,81,.85,.2)
S2=[74,81,74,79,77,81,77,82]
for i in range(26): t=36+i*.0625; sham(t,S2[i%8]+(i//8)*2,.4,.3,(-1)**i*.35,0,1.3)
for i in range(7): taiko(36+i*.25,.95,[52,66][i%2],.8); ki(36+i*.25,.3,1450+120*i)
voice(36.1,[69,74,76],.7,.12,-4,.6); voice(36.9,[71,76,78],.65,.13,-5,.6)
t=37.6
while t<38.2: taiko(t,.8,60,.4); t+=.06
sw(37.6,.75,.6,200,8000,up=1); taiko(38.32,1.4,42,1.6); taiko(38.34,1.1,70,1); n,x=x_(.4); M.put(38.32,bp(R.normal(0,1,n),150,9000,1)*np.exp(-x/.1),1.,0,.2)
# 白纸
sw(38.85,.55,.09,2500,9000); drip(39.25,1000,.5); tok(39.06,1100,.18,-.4)
for t in (39.62,39.7,39.79): tok(t,280,.25)
# 嚼
for t in (40.02,40.27): [tok(t+R.uniform(0,.16),1500+200*i,.07,-.6+i*.25) for i in range(6)]
def crunch(t,v): [M.put(t+R.uniform(0,.035),bp(R.normal(0,1,1500),700,4200,1)*np.exp(-np.arange(1500)/330),v,R.uniform(-.7,.7),.12) for _ in range(6)]
crunch(40.62,.3); tok(40.62,420,.3)
for i,m in enumerate((69,69,72,74)): crunch(40.75+i*.25,.12 if i%2 else .2); sham(40.75+i*.25,m,.24,.6); (rim(40.75+i*.25,.1))
for i,m in enumerate((72,69)): crunch(41.75+i*.125,.1); sham(41.75+i*.125,m,.22,.6)
# 天黑：同一条旋律，慢一倍，箫
peel(42.0,.5); n,x=x_(6); M.put(42,bp(R.normal(0,1,n),250,900,1)*(.5+.5*np.sin(2*np.pi*x/3.1-1.5))*np.clip(x/.6,0,1),.045,0,.4)
for t,m,d,k in ((42.25,69,.62,-2),(42.95,72,.30,0),(43.27,74,1.02,-1),(44.38,72,.26,0),(44.66,69,.28,0),(44.96,67,1.15,-1)): fl(t,m,d,.36,k)
for t,m in ((42.2,50),(43.27,46),(44.96,48)): sham(t,m,.26,2.4,-.2)
for i,m in enumerate((86,93)): n,x=x_(2); M.put(43.27+i*.07,(np.sin(2*np.pi*hz(m)*x)+.3*np.sin(2*np.pi*hz(m)*2.76*x))*np.exp(-x/.45),.1,.3,.9)
# 水开了
simmer(44.8,47.9,.09,26); 
for i in range(18): t=44.95+i*.051; tok(t,1900+300*(i%3),.1*(1-i/26),0)
n,x=x_(1.3); M.put(44.95,bp(R.normal(0,1,n),2500,8000,1)*np.sin(np.pi*x/1.3),.06,.1,.3)
n,x=x_(.95); M.put(45.92,(bp(R.normal(0,1,n),900,4500,1)*.5+np.sin(2*np.pi*np.cumsum(420+500*(x/.95)+90*np.sin(2*np.pi*23*x))/SR)*.12)*np.clip(x/.05,0,1)*np.clip((.95-x)/.06,0,1),.16,-.4,.35)
for t,m in ((46.25,69),(46.5,72),(46.75,74),(47.02,69)): sham(t,m,.30,1.4,.1)
for i,m in enumerate((38,50,57,62,66,69)): sham(47.3+i*.035,m,.26,.9,(i-2.5)*.15,0,.3)
ki(47.3,.22,1450)
G=([0,30.72,30.8,31.76,31.79,38.5,38.62,38.8,48],[1,1,.12,.12,1,1,.0,1,1])

# ———— 四样真乐器，一起弹 ————
L=os.path.expanduser('~/.earshot/samples/'); VC=L+'VCSL/'; h=np.random.default_rng(3); NN={n:i for i,n in enumerate(('C','C#','D','D#','E','F','F#','G','G#','A','A#','B'))}
src={}
for f in sorted(os.listdir(L+'ganjo/Common')):
    q=re.match(r'Banjo_Common - ([A-G]#?)(\d)(?:_\d+)?\.wav$',f)
    if q: src.setdefault(NN[q[1]]+12*int(q[2]),[]).append(f)
K=sorted(src); UP=5; sf='<global>\nampeg_release=.18 ampeg_decay=.9 ampeg_sustain=35 amp_veltrack=85\n'
for k in range(36,92):
    c=min(K,key=lambda c:abs(c+UP-k)); rr=src[c][:4]
    for a,f in enumerate(rr): sf+=f'<region> sample={L}ganjo/Common/{f} lokey={k} hikey={k} pitch_keycenter={c} seq_length={len(rr)} seq_position={a+1}\n'
open(H+'/out/shami.sfz','w').write(sf)
bd=VC+'Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_v'; sf='<global>\nloop_mode=one_shot ampeg_release=.4\n'
for lo,hi,v in ((0,45,2),(46,80,3),(81,108,5),(109,127,7)):
    for a in(1,2): sf+=f'<region> sample={bd}{v}_rr{a}_Sum.wav lokey=36 hikey=84 pitch_keycenter=60 lovel={lo} hivel={hi} seq_length=2 seq_position={a}\n'
open(H+'/out/taiko.sfz','w').write(sf)
BD=Band(D,3); BD.inst('zh',L+'_fix/dan-tranh-tuned.sfz',200); BD.inst('sham',H+'/out/shami.sfz',128); BD.inst('fl',VC+'Aerophones/Edge-blown Aerophones/Baroque Bass Recorder - Sustain.sfz',32); BD.inst('hi',VC+'Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder - Sustain.sfz',32); BD.inst('taiko',H+'/out/taiko.sfz',128); BD.inst('ki',VC+'Idiophones/Struck Idiophones/Claves.sfz',64)
SC=[]
for t,m,d,v,p,b in SH:
    e=h.normal(0,.004); BD.on('sham',t+e,m,.3,min(1,.30+v*1.25)); q=m if m>=47 else m+12; BD.on('zh',t+e+.004,min(q,84),max(d,.45),min(1,.34+v*1.2))
    if q!=m: BD.on('zh',t+e+.02,q+7,max(d,.45),.40)
    if b: [BD.bend('zh',t+.03+k*.01,100*b*min(1,k*.01/.2)) for k in range(26)]; BD.bend('zh',t+.55,0)
    SC.append([round(t,3),m,round(d,3),'melody' if m>=60 else 'low'])
def blow(name,L_):
    for t,m,d,v,sl in L_:
        BD.on(name,t,m,d,.62); SC.append([round(t,3),m,round(d,3),'melody'])
        for k in range(int((d+.2)/.01)):                      # 起音从下面顶上来，长音过一会儿才开始晃，越晃越开
            x=k*.01; BD.bend(name,t+x,100*sl*.6*np.exp(-x/.06)+38*np.clip((x-.3)/.5,0,1)*np.sin(2*np.pi*4.8*x))
blow('fl',[n for n in FL if n[1]<=79]); blow('hi',[n for n in FL if n[1]>79])
for t,f,d,v in TK: BD.on('taiko',t+h.normal(0,.003),int(round(np.clip(60+9*np.log2(f/60),40,80))),.5,np.clip(.16+v*.74,.1,1))
for i,(t,f,v) in enumerate(KI): BD.on('ki',t,60+i%2,.3,np.clip(.35+v*.8,.1,1))
def fit(name,L_,peak):                                     # 每样乐器的音量，按原来写的轻重对回去
    x=BD.render(name); a=[v*peak/np.abs(x[int(t*SR):int((t+min(d,.5))*SR)]).max() for t,d,v in L_]; g=float(np.median(a)); print(name,len(L_),round(20*np.log10(g),1)); return x*g
S=fit('sham',[(t,d,v) for t,m,d,v,p,b in SH],.85); S=S-.35*lp(S,120,1)
Z=fit('zh',[(t,d,v) for t,m,d,v,p,b in SH],1.9); Z=np.tanh(Z*1.1)/1.1; M.put(0,Z,1,wet=.24); M.put(0,S,.50,wet=.12); M.put(0,fit('taiko',[(t,.4,v) for t,f,d,v in TK],1.),1,wet=.30); M.put(0,fit('ki',[(t,.2,v) for t,f,v in KI],1.3),1,wet=.5)
for nm,Ls in(('fl',[n for n in FL if n[1]<=79]),('hi',[n for n in FL if n[1]>79])):
    x=fit(nm,[(t,d,v) for t,m,d,v,sl in Ls],.75); g=np.zeros(len(x)); y=np.arange(len(x))/SR
    for t,m,d,v,sl in Ls: g=np.maximum(g,np.interp(y,[t-.01,t+.05,t+d*.45,t+d,t+d+.22],[0,.85,1,.62,0]))   # 气息：推起来，再松下去
    M.put(0,x*g[:,None],1,.08,.55)
json.dump(sorted(SC),open(H+'/out/score.json','w')); M.out(H+'/out/music.wav',room=1.2,tone=5200,fade=.35,drive=.45,gate=G,comp=.22); finish(H+'/out/music.wav',FF)
