# 《歇会儿》配乐。前半是机器：同一个录音、同一个轻重，一下都不差（故意的）；后半是人：有快有慢，有轻有重。D 小调砸到散架，D 大调歇着。旋律是原来那条，原创。
#   大鼓、绳鼓、牛铃、吊镲、定音鼓、响棒、木鱼、刮瓜、木琴、箱鼓、陶笛、三弦扫弦琴 VCSL（Versilian Studios），CC0
#   大号、长号、大管、圆号、小号 VSCO 2 CE（Versilian Studios），CC0     吉他 Emily guitar（Karoryfer Samples），CC0
# 铁砧没有现成录音：牛铃压低，叠一下吊镲的镲帽。口哨用陶笛吹，滑着走。三弦琴当巴拉莱卡使，1922 年的公园里该是它。鸟、蒸汽、一点风是算出来的。
# 用 ~/work/ears/v/bin/python 跑。
import sys,os,re,json; os.environ['EARSHOT_HOME']=os.path.expanduser('~/.earshot/samples'); H=os.path.dirname(os.path.abspath(__file__))
for p in(os.path.join(H,'..','lib'),os.path.join(H,'..','lib'),os.path.join(H,'..','lib')): sys.path.insert(0,p)
from snd import *; from play import finish; from earshot import Band,level,ride; from earshot.band import aweight
from functools import lru_cache
D=39; M=Mix(D,1922); R=M.rng; h=np.random.default_rng(22); BD=Band(D,1.5,seed=22); os.makedirs(H+'/out',exist_ok=True)
SM=os.path.expanduser('~/.earshot/samples/'); VC=SM+'VCSL/'; ID=VC+'Idiophones/Struck Idiophones/'; MB=VC+'Membranophones/Struck Membranophones/'
CUTS=[4,5.5,7,8,9.5,10.5,12,13.25]
def tight(src,rel,name):                 # VSCO 抬键的尾巴有 0.6 秒，机器不拖尾巴
    s=open(SM+src,newline='').read().replace('\r\n','\n').replace('\\','/'); q=re.search(r'default_path=([^\n]*)',s); a=os.path.dirname(SM+src)+'/'+(q[1] if q else ''); s=re.sub(r'default_path=[^\n]*','default_path='+a,s); s=re.sub(r'ampeg_release=[\d.]+',f'ampeg_release={rel}',s); f=f'{H}/out/{name}.sfz'; open(f,'w').write(s); return f
for k,f in(('tu','TubaStac'),('tus','TubaSus'),('tb','TromboneStac'),('tbs','TromboneSus'),('bn','BassoonStac'),('hn','FHornSus'),('tp','TrumpetSus'),('tps','TrumpetStac')): BD.add(k,tight('VSCO-2-CE/'+f+'.sfz',.06,'_'+k),64)
BD.add('xy','xylophone',64); BD.add('gt','guitar'); BD.add('ss','strumstick'); BD.add('oc',VC+'Aerophones/Edge-blown Aerophones/Ocarina, Typical - Sus.sfz',16)
ADV=dict(tu=.03,tus=.075,tb=.03,tbs=.05,bn=.03,hn=.05,tp=.03,tps=.02,xy=0)
def nt(k,t,m,d,v,part): BD.note(k,t-ADV.get(k,0),m,d+ADV.get(k,0)*.6,v,human=0,part=part)
# —— 打击：直接拿录音摆，按人耳定音量，0 分贝就是旋律那么响 ——
@lru_cache(None)
def raw(f): x=np.frombuffer(subprocess.run([FF,'-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2).astype(float); e=np.abs(x).max(1); return x[max(0,int(np.argmax(e>.08*e.max()))-40):]
@lru_cache(None)
def one(f,semi=0.,d=1.5,hp=0):
    x=raw(f); r=2**(semi/12); q=np.arange(int(min(len(x)/r-1,d*SR)))*r; x=np.stack([np.interp(q,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
    if hp: x=x-lp(x,hp,1)
    x*=np.interp(np.arange(len(x)),[0,len(x)*.75,len(x)],[1,1,0])[:,None]; a=aweight(x.mean(1)); w=int(.05*SR); return x/np.sqrt(np.convolve(a*a,np.ones(w)/w,'valid').max())*.027
PERC=np.zeros((M.N,2)); PW=np.zeros((M.N,2)); HITS=[]
def hit(t,f,db,pan=0,semi=0.,d=1.5,wet=.2,hp=0): HITS.append(round(t,3)); M.put(t,one(f,semi,d,hp),10**(db/20),pan,wet)
BDF,BDP=MB+'Bass Drum 2/bassdrum_hit_ff.wav',MB+'Bass Drum 2/bassdrum_hit_mp1.wav'
SNF=MB+'Snare Drum, Rope Tension/Low/RopeSnare_low_sn_Main_vl3_rr1.wav'; SNP=MB+'Snare Drum, Rope Tension/Low/RopeSnare_low_sn_Main_vl1_rr1.wav'
import glob
G=lambda d,k:sorted(x for x in glob.glob(d+'/*.wav') if k in x)
COW,COWM=G(ID+'Cowbells','Cowbell1_Hit_v4')[0],G(ID+'Cowbells','Cowbell1_Muted_v3')[0]; BELL=G(ID+'Suspended Cymbal 1','hit_bell')[0]; CYM=G(ID+'Suspended Cymbal 1','hit_fff1')[0]; CRES=G(ID+'Suspended Cymbal 1','cresc_2s')[0]
CLA=G(ID+'Claves','')[-1]; WDS=G(ID+'Woodblock',''); WD=[w for w in WDS if '_f' in w or 'mf' in w] or WDS; GU=G(ID+'Guiro','Slow')[0]; GUF=G(ID+'Guiro','Fast')[0]; CAJ=G(VC+'Idiophones/Struck Idiophones/Cajon','')
def boom(t,db=-2,semi=0): hit(t,BDF,db,0,semi,.55 if t<17 else 1.4,.12)
def anvil(t,db=0,semi=-7.,pan=0,d=1.1): hit(t,COW,db,pan,semi,d,.35); hit(t,BELL,db-5,pan,semi+3,d,.4,300)
def sn(t,db=-6,pan=.1): hit(t,SNF,db,pan,0,.5,.18)
def tick(t,db=-12,semi=0,pan=-.3): hit(t,CLA,db,pan,semi,.2,.15)
def wood(t,db=-8,semi=0,pan=0,i=0): hit(t,WD[i%len(WD)],db,pan,semi,.4,.25)
def steam(t,d=.35,db=-12,pan=0): n=int(d*SR); x=np.linspace(0,1,n); y=bp(R.normal(0,1,(n,2)),1800,8000,1)*((1-x)**1.7*np.clip(x*30,0,1))[:,None]; M.put(t,y/np.sqrt((aweight(y.mean(1))**2).mean())*.027*10**(db/20),1,pan,.25)
def solo(k,m,d,curve,v=.8):              # 单独录一个音，照曲线拉低拉高
    q=Band(d+2.5,.2); q.add('x',k); q.note('x',.02,m,d+2.4,v,human=0); x=q.render('x').mean(1); e=np.abs(x); x=x[np.argmax(e>.25*e.max()):]; n=int(d*SR); r=2**(np.interp(np.linspace(0,1,n),*curve)/12); y=np.interp(np.cumsum(r),np.arange(len(x)),x,right=0); y=y*np.interp(np.arange(n)/SR,[0,.012,d-.06,d],[0,1,1,0]); a=np.sort(aweight(y)**2); return y/np.sqrt(a[len(a)//2:].mean())*.027
db_=lambda d:10**(d/20)

# ── 0–4 片头：一条杠一锤子
for t,m in((.15,38),(.5,38),(.8,45),(1.5,41),(2.0,38)): boom(t,-1); anvil(t,-3,-7); nt('tus',t,m if m>38 else 38,.24,.9,'low'); nt('tbs',t,m+12,.24,.85,'brass'); nt('bn',t,m,.2,.9,'brass')
for i in range(16): tick(i*.25,-13 if i%4 else -9,0 if i%4 else -3)
for i in range(8): hit(3+i*.125,SNF,-17+1.7*i,.1,0,.5,.18)
# ── 4–14 工厂：一刀一个构图，一刀多一样东西
OS=[38,38,41,38,44,43,41,36]             # 机器哼的那句：D D F D 降A G F C，一直是它
def ost(t0,t1,k,oc=0,v=.85,part='low',d=.13,off=0.):
    i=round((t0-4)/.25)
    while 4+i*.25<t1-.01:
        m=OS[(i//2)%8]+oc; nt(k,4+i*.25+off,m-12 if (i%4==0 and k=='tu' and m>43) else m,d,v,part); i+=1
def beat(t0,t1,step,f): [f(t0+i*step,i) for i in range(int(round((t1-t0)/step)))]
ost(4,8,'tu'); ost(4,8,'bn',12,.85,'brass'); beat(4,8,.5,lambda t,i:boom(t,-3)); beat(4,8,.25,lambda t,i:tick(t+.125,-13,0))
beat(5.5,8,.5,lambda t,i:(anvil(t,1,-7,-.35),sn(t+.25,-9)))                              # 锤子
ost(7,8,'tb',12,.85,'brass',.1,.125); beat(7,8,.125,lambda t,i:sn(t,-9 if i%2 else -13))
# 拉杆：推过去，拉回来。别的先让开
ost(8,9.5,'tu',v=.7); ost(8,9.5,'bn',12,.6,'brass'); beat(8,9.5,.5,lambda t,i:boom(t,-4)); beat(8,9.5,1.,lambda t,i:hit(t,GU,-8,-.3,-3,.5,.2)); beat(8.5,9.5,1.,lambda t,i:hit(t,GUF,-9,.3,-3,.4,.2))
for t,c in((8.,([0,.5,1],[0,-5,0])),(9.,([0,1],[0,-5]))): d=.96 if t<9 else .48; M.put(t,solo(H+'/out/_tbs.sfz',57,d,c),db_(-4),.2,.3)
# 眼睛里是齿轮：木琴咬着走
XP=[74,77,80,77,74,80,77,72]; beat(9.5,10.5,.125,lambda t,i:nt('xy',t,XP[i%8],.1,.75,'gear')); beat(9.5,10.5,.25,lambda t,i:(tick(t+.125,-11,2),hit(t,GUF,-13,-.4,4,.12,.1))); ost(9.5,10.5,'tu',v=.8); ost(9.5,10.5,'bn',12,.8,'brass'); beat(9.5,10.5,.5,lambda t,i:boom(t,-3))
# 不、许、停、！——四个字之外什么都没有
for i in range(4):
    t=10.5+i*.16; boom(t,0); sn(t,-5); anvil(t,-2,-7+i*1.5,-.6+i*.4,.9)
    for k,m in(('tb',50+i),('tps',62+i),('bn',50+i),('tu',38+i)): nt(k,t,m,.11,.95,'brass')
ost(11.5,14,'tu'); ost(11.5,12,'bn',12,.85,'brass'); beat(11.5,14,.5,lambda t,i:boom(t,-2)); beat(11.5,12,.25,lambda t,i:tick(t+.125,-12))
# 一排一排的他
beat(12,13.25,.5,lambda t,i:anvil(t,-2,-7,-.4)); beat(12,13.25,.25,lambda t,i:(sn(t,-7 if i%2 else -11),tick(t+.125,-12))); ost(12,14,'bn',12,.85,'brass'); ost(12,14,'tb',12,.8,'brass',.1,.125)
for t,m in((12,62),(12.25,62),(12.5,65),(13.,68)):
    nt('tp',t,m,.2 if t<12.5 else .42 if t<13 else .24,.85,'brass'); nt('hn',t,m-12,.2 if t<12.5 else .42 if t<13 else .24,.9,'brass')
# 再快一点：黑红黑红，一闪一个音
beat(13.25,14,.125,lambda t,i:(nt('tps',t,68 if i%2 else 62,.09,.95,'brass'),sn(t,-9+.6*i)))
for i,t in enumerate(CUTS):
    boom(t,1,-1); steam(t,.35,-13,(-1)**i*.6)
    if i!=5: [nt(k,t,m,.40,.92,'brass') for k,m in zip(('tbs','hn','tp'),[(50,57,62),(50,56,62),(53,57,65),(51,57,63),(50,56,65),(55,58,64),(53,59,65),(56,62,68)][i])]
# ── 14–17 机器全开，越转越快
t=14.; dt=.25; j=0
while t<17-.03:
    u=(t-14)/3; s=int((t-14)*3); boom(t,-3+3*u); anvil(t,-7+5*u,-7+4*u,.4*(-1)**j,.6); tick(t+dt/2,-10); sn(t+dt/2,-9+4*u)
    nt('tu',t,38+s,dt*.55,.9,'low'); nt('tb',t+dt/2,50+s,max(.05,dt*.35),.9,'brass'); (nt('tps',t,62+s,max(.05,dt*.35),.65+.3*u,'brass') if t>15.4 else None); (nt('xy',t+dt/2,86+s,.05,.55+.3*u,'gear') if t>14.9 else None)
    t+=dt; dt=max(.09,dt*.945); j+=1
M.put(15.0,one(CRES,0,2.0),db_(-3),0,.2); n=int(3*SR); x=np.arange(n)/SR; z=lp(np.sign(np.sin(2*np.pi*np.cumsum(55+80*(x/3)**2)/SR)),500,2)*(x/3)**1.5; M.put(14,z*.05,1,0,.2)      # 吊镲推上来，底下电机哼着
cut=17.0; w=np.ones(M.N); T=np.arange(M.N)/SR; w[T>cut]=np.exp(-(T[T>cut]-cut)/.015); M.dry*=w[:,None]; M.wet*=w[:,None]      # 一卡，全断
# ── 17 卡
anvil(17,5,-12,0,1.5); boom(17,4,-3); hit(17,MB+'Timpani 1/Hit/Timpani1_Hit_v4_rr1_Sum.wav',-2,0,-4,1.2,.4); M.put(17.03,solo(H+'/out/_tbs.sfz',50,1.05,([0,.15,1],[0,-1,-13]))*(1+.35*np.sin(2*np.pi*np.cumsum(np.linspace(26,7,int(1.05*SR)))/SR)),db_(-3),.1,.5); steam(17.3,.95,-14)
for i in range(3): wood(17.55+i*.17,-11-2*i,-3-2*i,.2,i)
# ── 掉一地：每一件都算准了它落地的那一刻（跟画面里同一个公式）
FALLS=[(18.462,'tri',-.13),(18.638,'zi',.22),(18.731,'bar',0),(18.77,'zi',.04),(18.821,'zi',-.76),(19.021,'bar',0),(19.129,'bar',-.76),(19.195,'zi',.81),(19.241,'tri',.3),(19.324,'zi',-.2),(19.377,'gear',.13),(19.407,'zi',.43),(19.452,'bar',-.33),(19.47,'zi',-.39),(19.488,'bar',.56),(19.66,'gear',-.56),(19.718,'bar',.19),(19.759,'gear',.59),(19.794,'ring',-.22),(19.825,'tri',-.67),(19.898,'bar',.81),(19.925,'bar',.3),(20.038,'bar',-.22),(20.047,'disc',.67)]
for i,(t,k,p) in enumerate(FALLS):
    q=h.uniform(-3,3); p*=.7; v=h.uniform(-3,1)
    if k=='gear': anvil(t,-3+v,-9+q,p,1.); boom(t,-9); anvil(t+.34,-15,-8+q,p,.4)
    elif k=='bar': hit(t,COWM if i%2 else COW,-5+v,p,-5+q*1.6,.7,.35); (hit(t+.34,COWM,-16,p,-3+q,.3,.3) if i%2 else None)
    elif k=='ring': hit(t,BELL,-3,p,5,1.1,.4); hit(t+.34,BELL,-13,p,5.2,.8,.4); hit(t+.52,BELL,-20,p,5.4,.6,.4)
    elif k=='disc': hit(t,BDP,-3,p,2,1.,.3); hit(t+.34,BDP,-14,p,3,.6,.3)
    else: wood(t,-6+v,-6+q*2,p,i); (wood(t+.34,-17,-5+q*2,p,i+1) if i%2 else None)
for i,t in enumerate((20.563,20.848,21.134,21.36)): hit(t,CAJ[i%len(CAJ)],-15-1.5*i,-.5+.12*i,-2,.3,.25)      # 他走过来
# ── 21.5 什么也没有。然后一只鸟
def bird(t,db,pan,kind=0,k=1.):
    def ch(t,d,f0,f1,v=1.,trem=0): n=int(d*SR); y=np.arange(n)/SR; u=y/d; f=(f0+(f1-f0)*u**.7)*k; s=np.sin(2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*38*y)))/SR)*np.sin(np.pi*u**.6)**1.4*(1-trem*.5+trem*.5*np.sin(2*np.pi*46*y)); M.put(t,s,.027*db_(db)*v*1.9,pan,.45)
    if kind==0: [ch(t+j*.31+.02*j*j,.085,4450-40*j,4050) or ch(t+j*.31+.02*j*j+.12,.15,3150,3420-30*j,.9-.15*j) for j in range(3)]            # 嘀嘟 嘀嘟 嘀嘟
    elif kind==1: ch(t,.09,3000,4600); ch(t+.12,.22,4700,3600,1,.8); ch(t+.42,.07,3800,4400,.7)
    else: ch(t,.32,3900,2900,.9,0); ch(t+.45,.32,3900,2800,.7,0)
for a in((21.95,-9,.55,0,1),(23.55,-14,-.5,1,1.1),(24.45,-13,.5,0,1),(27.05,-17,-.6,1,1),(29.0,-15,.6,0,1),(31.75,-19,-.6,2,1),(33.45,-17,.6,1,1.1),(36.6,-17,.5,0,1),(38.05,-14,-.4,1,1)): bird(*a)
wd=bp(R.normal(0,1,(M.N,2)),250,900,1); wd/=np.sqrt((wd**2).mean()); M.dry+=wd*(np.interp(T,[20.8,22,30,31,38,39],[0,1,1,.6,1,1])*(1+.4*np.sin(2*np.pi*T/4.7)))[:,None]*.0016
# ── 25–30 散了一地的东西自己拼成公园：每落定一块，一小声木头；隔两块一声弦，音往上走
SC=[50,57,62,66,69,74,78,81]
def ss(t,m,d,v,part='strum'): BD.note('ss',t,m,d,float(np.clip(v,.1,1)),human=.006,part=part)
for i in range(24):
    t=25.95+i*.125; wood(t+h.normal(0,.006),-15+h.uniform(-3,1.5),-4+.35*i,h.uniform(-.6,.6),i)
    if i%3==0: ss(t+.02,SC[i//3],1.8,.46+.02*(i//3))
hit(29.62,CAJ[0],-14,0,-3,.3,.25)                                                          # 坐下
# ── 30 公园：巴拉莱卡一样的三拍子，口哨
B=.5; TW=[0,0]
def tb(b): return 30.2+b*B+.018*np.sin(b*2*np.pi/6)+(.03*(b-12) if b>12 else 0)            # 人的拍子：一口气往前走一点，再回来一点；最后慢下来
def boomcha(b,c,v=1.,cha=(1,2)):
    BD.note('gt',tb(b),c[0],1.25,.62*v,human=.006,part='bass')
    for k in cha:
        ms=c[1:] if k==1 else c[1:][::-1]; [ss(tb(b+k)+j*(.020 if k==1 else .013),m,.62 if k==1 else .5,(.44 if k==1 else .34)*v+h.normal(0,.03)) for j,m in enumerate(ms)]
DM,GM,A7=[38,57,62,66],[43,59,62,67],[45,57,61,67]
boomcha(-3,DM,.72); boomcha(0,DM); boomcha(3,GM); boomcha(6,A7,.95); boomcha(9,DM,.9); boomcha(12,GM,.85,(1,)); 
W_=[]; b=0.
for m,d in((78,1),(81,.5),(78,.5),(74,1),(79,1.5),(83,.5),(79,1),(76,1),(81,.5),(79,.5),(76,1),(78,2),(74,1),(79,1),(78,.5),(76,.5),(74,1.2)): W_.append((tb(b)+.02,m,(tb(b+d)-tb(b))*(.80 if d==2 or b in(2.,5.,8.) else .97),.62+.10*(m>=79)-.10*(b>11))); b+=d
pm=None; pe=-9
for i,(t,m,d,v) in enumerate(W_):       # 口哨：音和音之间是滑过去的，长音自己会晃，气不那么匀
    BD.note('oc',t-.012,m,d+.03,v,human=0,part='melody'); g=np.clip((pm-m)*100*.75,-190,190) if pm and t-pe<.08 else -120
    for k in range(int(d/.01)): x=k*.01; BD.bend('oc',t-.012+x,g*np.exp(-x/.030)+(26*np.clip((x-.18)/.25,0,1)+4)*np.sin(2*np.pi*(5.3+.5*np.sin(x*3))*x))
    pm=m; pe=t+d
for i,m in enumerate((38,50)): BD.note('gt',37.93+i*.03,m,2.,.55,human=.003,part='bass')
for i,m in enumerate((57,62,66,74)): ss(37.99+i*.035,m,2.,.42+.02*i)

# ── 混音
L={k:BD.render(k) for k in BD.src}; N=M.N; pad=lambda x:np.pad(x,((0,max(0,N-len(x))),(0,0)))[:N]; L={k:pad(x) for k,x in L.items()}
G1=np.interp(T,[0,3.9,4,7,8,9.5,10.5,12,13.25,14,17],[-2,-2,-3,-2,-3,-2,0,-.5,.5,0,1.5]); G1=db_(G1)[:,None]*(T<17.02)[:,None]
def eq(x,g=.5): return x+g*bp(x,900,3500,1)
OCY=ride(L['oc'],[(a,b,c,d) for a,b,c,d in W_],14,0); air=bp(R.normal(0,1,(N,2)),1200,5000,1); env=np.sqrt(sosfilt(butter(1,18,fs=SR,output='sos'),(OCY**2).mean(1)).clip(0)); OCY=lp(OCY,3200)+air*env[:,None]*.10
ST=[]
for nm,x,db,p,wet in(('大号',L['tu']+L['tus'],-6,-.1,.22),('长号',eq(L['tb']+L['tbs']),-3,.2,.28),('大管',L['bn'],-4,-.25,.2),('圆号',L['hn'],-6,-.3,.4),('小号',L['tp']+L['tps'],-4,.25,.3),('木琴',L['xy'],0,.3,.2)): y=level(x,db)*G1; M.put(0,y,1,p,wet); ST.append((nm,y))
for nm,x,db,p,wet in(('口哨',OCY,-3,.12,.5),('吉他',L['gt']-.4*lp(L['gt'],90,1),-13,-.1,.2),('三弦',L['ss'],-9.5,-.2,.28)): y=level(x,db); M.put(0,y,1,p,wet); ST.append((nm,y))
if 'v' in sys.argv:
    ST.append(('全部',M.dry))
    for nm,y in ST: a=aweight(y.mean(1)); print(nm.ljust(3,'　'),' '.join('%4d'%max(-99,20*np.log10(np.sqrt((a[i*SR:(i+1)*SR]**2).mean())/.027+1e-5)) for i in range(D)))
json.dump(sorted(BD.score),open(H+'/out/score.json','w'))
for a in('dry','wet'): setattr(M,a,sosfilt(butter(2,48,btype='high',fs=SR,output='sos'),getattr(M,a),axis=0))
M.out(H+'/out/music.wav',room=1.3,tone=4600,fade=.6,drive=.22,comp=.03); finish(H+'/out/music.wav',FF)
