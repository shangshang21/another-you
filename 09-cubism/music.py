# 《你有七张脸》配乐。三拍子，D 小调，最后翻成大调。六张脸六件乐器，第七个声音是大提琴；大提琴进来以前，整部片子里没有一根弓子碰过弦。旋律是原来那条，原创。
#   犯困＝大管  装严肃＝羽管键琴  憋不住笑＝单簧管  想吃饭＝小提琴拨奏  发呆＝酒杯琴  昨天＝小号（弱音器，隔着一张老唱片）  第七张＝大提琴
#   照相馆和它的皮腔＝口琴（跟手风琴一样是簧片，一呼一吸）＋立式钢琴＋低音提琴拨奏；夜里换成竖琴
#   口琴、羽管键琴、酒杯琴、立式钢琴、竖琴、大鼓、定音鼓、木鱼、响棒、三角铁、对镲 VCSL（Versilian Studios），CC0
#   大管、单簧管、小提琴拨奏、弱音小号、低音提琴拨奏 VSCO 2 CE（Versilian Studios），CC0     大提琴 Karoryfer × Bigcat cello，CC0
# 三音（升 F）一直不给，直到大提琴那句的最后一个音。用 ~/work/ears/v/bin/python 跑。
import sys,os,re,json,glob; os.environ['EARSHOT_HOME']=os.path.expanduser('~/.earshot/samples'); H=os.path.dirname(os.path.abspath(__file__))
for p in(os.path.join(H,'..','lib'),os.path.join(H,'..','lib'),os.path.join(H,'..','lib')): sys.path.insert(0,p)
from snd import *; from play import finish; from earshot import Band,level,ride; from earshot.band import aweight; from functools import lru_cache
B=10/24; BAR=3*B; D=47.5; M=Mix(D,1907); R=M.rng; h=np.random.default_rng(97); BD=Band(D,1.5,seed=97); os.makedirs(H+'/out',exist_ok=True)
SM=os.path.expanduser('~/.earshot/samples/'); VC=SM+'VCSL/'; ID=VC+'Idiophones/Struck Idiophones/'; MB=VC+'Membranophones/Struck Membranophones/'; db_=lambda d:10**(d/20)
def tight(src,rel,name):
    s=open(SM+src,newline='').read().replace('\r\n','\n').replace('\\','/'); q=re.search(r'default_path=([^\n]*)',s); a=os.path.dirname(SM+src)+'/'+(q[1] if q else ''); s=re.sub(r'default_path=[^\n]*','default_path='+a,s); s=re.sub(r'ampeg_release=[\d.]+',f'ampeg_release={rel}',s)
    if 'Clarinet' in src: s=re.sub(r'(_A#4_v\d_rr\d_sum\.wav\s+)lokey=80(\s+)hikey=83',r'\1lokey=120\2hikey=120',s); s=re.sub(r'(_D5_v\d_rr\d_sum\.wav\s+)lokey=84',r'\1lokey=80',s); s=re.sub(r'(stac_D4_v\d_rr\d_sum\.wav)',r'\1\ntune=26',s)      # 单簧管那组坏录音，见 02-hose
    f=f'{H}/out/{name}.sfz'; open(f,'w').write(s); return f
for k,f,r in(('bn','BassoonVib',.15),('bns','BassoonStac',.08),('cl','ClarinetSus',.12),('cls','ClarinetStac',.08),('tm','TrumpetHarmonMuteSus',.06),('cb','ContrabassPizz',.5)): BD.add(k,tight('VSCO-2-CE/'+f+'.sfz',r,'_'+k),64)
BD.add('hp','harpsichord'); BD.add('pz','violin-pizz'); BD.add('gl','wine-glasses',32); BD.add('hm','harmonica',64); BD.add('hc','harmonica',64); BD.add('pn','upright-piano'); BD.add('pa','upright-piano'); BD.add('ha','concert-harp'); BD.add('vc','cello',32,cc=[(111,0),(112,52),(115,0),(116,0),(100,20),(104,7),(119,30),(118,20)])
def onset(k,m,v,_c={}):                  # 每个键多久才出声，量一量，提前那么多
    q=(k,m,round(v,1))
    if q not in _c: b=Band(.8,.1); b.ev['x']=[]; b.src['x']=BD.src[k]; b.note('x',.1,m,.7,q[2],human=0); x=np.abs(b.render('x').mean(1)); w=int(.01*SR); e=np.sqrt(np.convolve(x*x,np.ones(w)/w,'same')); _c[q]=float(np.clip(np.argmax(e>.45*np.median(e[int(.35*SR):int(.6*SR)]))/SR-.1,.0,.16))
    return _c[q]
LINE={}
def wind_(k,t,m,d,v,part='melody',b0=0,b1=0,vib=14,span=200):   # 吹的：b0 从哪儿滑上来（音分），b1 收尾往哪儿掉
    a=onset(k,m,v); BD.note(k,t-a,m,d+a,v,human=0,part=part); LINE.setdefault(k,[]).append((t,m,d,v))
    for i in range(int((d+a)/.012)): x=i*.012-a; BD.bend(k,t+x,b0*np.exp(-max(0,x)/.045)+b1*np.clip(x/d,0,1)**1.6+vib*np.clip((x-.22)/.3,0,1)*np.sin(2*np.pi*5.2*x),span)
    BD.bend(k,t+d+.12,0,span)
def nt(k,t,m,d,v,part='chord',hu=.005): BD.note(k,t,m,d,float(np.clip(v,.06,1)),human=hu,part=part)
def bns(t,m,v=.8,part='face'): nt('bns',t-.03,m,.18,v,part)
def cls(t,m,v=.8,part='face',d=.14): nt('cls',t-.02,m,d,v,part)
def hps(t,m,d=.35,v=.8,part='face'): nt('hp',t-.012,m,d,v,part)
def pz(t,m,v=.75,d=.8,part='face'): nt('pz',t-.008,m,d,v,part)
def gl(t,m,d,v=.7,part='face',b0=0): wind_('gl',t,m,d,v,part,b0,0,10)
def tm(t,m,d,v=.8,part='face',b1=0): wind_('tm',t,m,d,v,part,-60,b1,22)
def bn(t,m,d,v=.8,part='face',b0=-60,b1=0): wind_('bn',t,m,d,v,part,b0,b1,16)
def cl(t,m,d,v=.75,part='face',b0=-50,b1=0): (wind_('cl',t,m,d,v,part,b0,b1,12) if d>.26 else cls(t,m,v,part,d))
def hm(t,m,d,v=.7,part='melody',b0=-45,b1=0): wind_('hm',t,m,d,v,part,b0,b1,10)
# —— 打击和纸 ——
@lru_cache(None)
def raw(f): x=np.frombuffer(subprocess.run([FF,'-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2).astype(float); e=np.abs(x).max(1); return x[max(0,int(np.argmax(e>.08*e.max()))-40):]
@lru_cache(None)
def one(f,semi=0.,d=1.5):
    x=raw(f); r=2**(semi/12); q=np.arange(int(min(len(x)/r-1,d*SR)))*r; x=np.stack([np.interp(q,np.arange(len(x)),x[:,c]) for c in(0,1)],1); x*=np.interp(np.arange(len(x)),[0,len(x)*.7,len(x)],[1,1,0])[:,None]; a=aweight(x.mean(1)); w=min(len(a),int(.05*SR)); return x/np.sqrt(np.convolve(a*a,np.ones(w)/w,'valid').max())*.027
def hit(t,f,db,pan=0,semi=0.,d=1.2,wet=.25): M.put(t,one(f,semi,d),db_(db),pan,wet)
CLA=ID+'Claves/Claves2_Hit_v3_rr1_Mid.wav'; WK=[ID+'Woodblock/'+x for x in('wood_click_f_rr1.wav','wood_click_f_rr2.wav','wood_click2_mp.wav','wood_click3_vl2.wav')]; BDR=MB+'Bass Drum 2/bassdrum_hit_f.wav'; CAJ=ID+'../Struck Idiophones/Cajon/Cajon_hit1_f_rr1.wav'; TIM=MB+'Timpani 1/Hit/Timpani1_Hit_v3_rr4_Sum.wav'; TRI=sorted(glob.glob(ID+'Triangles/Triangle1_Hit*_v2_*.wav')+glob.glob(ID+'Triangles/Triangle1_Hit_*.wav'))[0]; CR=ID+'Clash Cymbals 1/cymbal_crash1_ff2.wav'
def wood(t,db=-8,semi=0,pan=0,i=0): hit(t,WK[i%4],db,pan,semi,.4)
def knock(t,db=-4,semi=0,pan=0): hit(t,CAJ,db,pan,semi,.4,.2)
def boom(t,db=-3,semi=0): hit(t,BDR,db,0,semi,.8,.25)
def nz(x,db): return x/np.sqrt((aweight(x if x.ndim==1 else x.mean(1))**2).mean())*.027*db_(db)
def pap(t,db=-12,pan=0,d=.09,f=2600): n=int(d*SR); x=np.linspace(0,1,n); g=(R.random(n)<.02)*R.uniform(.3,1,n); M.put(t,nz(bp(R.normal(0,1,n)*.25+g*R.normal(0,3,n),f*.5,min(f*2.4,15000),1)*np.sin(np.pi*x**.6)**2,db),1,pan,.15)
def shut(t,db=-4,pan=0):                 # 快门：两片铜叶子，咔、嚓
    for o,s,k in((0,5,0),(.045,1,-2)): hit(t+o,CLA,db+k-4,pan,s,.05,.12); n=int(.05*SR); x=np.arange(n)/SR; M.put(t+o,nz(bp(R.normal(0,1,n),2200-600*(o>0),7000,1)*np.exp(-x/.007),db+k-3),1,pan,.12)
def puff(t,db=-6): n=int(.7*SR); x=np.arange(n)/SR; M.put(t,nz(bp(R.normal(0,1,n),300,5200,1)*np.exp(-x/.13)*np.clip(x/.004,0,1),db-4),1,0,.4); boom(t,db-2,2)      # 镁粉
def wind(t,d,a,b,db=-16): n=int(d*SR); x=np.linspace(0,1,n); s=R.normal(0,1,n); lo=bp(s,a*.7,a*1.6,1); hi=bp(s,b*.7,b*1.6,1); M.put(t,nz((lo*(1-x)+hi*x)*np.sin(np.pi*x)**1.2,db),1,0,.3)
def solo(k,m,d,curve,db,t,pan=0,v=.8):   # 单录一个音，照曲线拉
    q=Band(d+1.5,.2); q.add('x',k); q.note('x',.02,m,d+1.4,v,human=0); x=q.render('x').mean(1); e=np.abs(x); x=x[np.argmax(e>.2*e.max()):]; n=int(d*SR); r=2**(np.interp(np.linspace(0,1,n),*curve)/12); y=np.interp(np.cumsum(r),np.arange(len(x)),x,right=0)*np.interp(np.arange(n)/SR,[0,.01,d-.05,d],[0,1,1,0]); M.put(t,nz(y,db),1,pan,.3)
CH={'Dm':(38,45,[53,57,62]),'A7':(45,40,[55,57,61]),'Gm':(43,38,[55,58,62]),'F':(41,36,[53,57,60]),'C7':(36,43,[52,58,60]),'E7':(40,47,[56,59,62]),'D':(38,45,[54,57,62]),'G':(43,38,[55,59,62]),'A':(45,40,[52,57,61])}
def oom(b,ch,v=.5,three=1):              # 嘣—恰—恰：低音提琴拨一下，钢琴轻轻两下
    t=b*BAR; c=CH[ch]; nt('cb',t-.01,c[0],.9,v*1.35,'bass'); [nt('pa',t+k*B+j*.006,m,.17,v*(.62 if k==1 else .52),'pah') for k in((1,2) if three else (1,)) for j,m in enumerate(c[2])]
def mel(b,txt,f,v,**k):
    t=b*BAR
    for tok in txt.split():
        m,d=tok.split(':'); d=float(d)
        if m!='r': f(t+.012,int(m),d*B*.93,v*(1.08 if d>=1 else 1),**k)
        t+=d*B
def puffs(t,ms,d,v,part='bellows'):      # 皮腔吸一口、呼一口
    for j,m in enumerate(ms): nt('hc',t-.05+j*.008,m,d,v,part)

# ── 0–3 片头：照相馆吸一口气；纸片落下来；六张脸各报一声到
puffs(.13,(50,57,62),1.0,.42)
for i in range(20): q=.15+(lambda z:z-np.floor(z))(np.sin(i*2.3*127.1+311.7)*43758.5453)*1.05; pap(q+.2,-13,R.uniform(-.6,.6),.08,2200+900*R.random())
for i,t in enumerate([BAR,BAR+B,BAR+2*B,2*BAR,2*BAR+B,2*BAR+2*B]): shut(t,-9,(-1)**i*.4); pap(t,-14)
gl(BAR,81,.40,.75); cl(BAR+B,77,.22,.8); pz(BAR+2*B,65,.7); pz(BAR+2*B+.1,69,.7); tm(2*BAR+.1,70,.24,.8); bn(2*BAR+B,45,.42,.8,b1=-120); hps(2*BAR+2*B,61,.4); hps(2*BAR+2*B+.01,49,.4)
nt('cb',BAR,38,.9,.6,'bass'); nt('cb',2*BAR,45,.9,.6,'bass'); wood(1.51,-10,0,.4); wood(1.8,-15,4,.4,1)
for i in range(8): pap(3.55+i*.045,-13,-.6+i*.17,.07)
# ── 3–5 街上：主旋律，口琴一个人走
oom(3,'Dm',.52); oom(4,'A7',.52); mel(3,'69:1 74:.5 73:.5 74:.5 77:.5',hm,.72); mel(4,'76:1 73:.5 69:.5 64:.8',hm,.70)
for i in range(6): wood(3*BAR+i*B,-17 if i%2 else -15,-6 if i%2 else -8,-.5+i*.15,i)
wind(5.55,.7,300,1600,-14)
# ── 5–6.5 规矩：一板一眼
for t,ms in((6.25,(50,62,65,38)),(6.59,(49,61,64,37))): [hps(t,m,.26,.9) for m in ms]; [nt('pn',t,m,.24,.62,'pah') for m in ms]; hit(t,TIM,-6,0,0 if t<6.5 else -1,.5)
for t in(6.25+2*B,6.25+3*B): knock(t,-1,-2); boom(t,-7,4); pap(t,-10)
[hps(7.5,m,.2,.9) for m in(45,57,61,67)]; cls(7.72,81,.55); cls(7.9,82,.55); wind(7.95,.5,1600,300,-15)
# ── 6.5–9 一屁股坐下；钻黑布；皮腔吸气、呼气
solo(H+'/out/_bn.sfz',62,.42,([0,1],[0,-14]),-5,8.33,.3); boom(8.75,0); puffs(8.75,(50,53,57),.26,.85); knock(8.75,-3,-4,.3); pap(9.58,-9,-.5,.25,900); wood(9.7,-14,-3,-.5)
nt('cb',7*BAR,43,.9,.5,'bass'); nt('cb',8*BAR,45,.9,.6,'bass')
for i in range(6): t=8*BAR-B+i*B; puffs(t,((55,58,62) if i%2==0 else (57,61,64)),B*.86,.40+.05*i); wind(t,B,500 if i%2 else 800,800 if i%2 else 500,-19)
for t in(10,10+B,10+2*B): pap(t,-12,.4,.12)
for i in range(7): wood(11.0+i*.034,-14,5-1.3*i,0,i)
# ── 9–15 六张废片：每张脸自己唱两拍，第三拍咔嚓；左手让开
for b,ch in zip(range(9,15),('Dm','Gm','F','C7','E7','A7')): oom(b,ch,.40,0)
F=[(9+i)*BAR+2*B for i in range(5)]+[14*BAR+B]
for i,t in enumerate(F):
    shut(t,-1); puff(t,-8)
    if i<5: boom(t+.23,-7,2); knock(t+.23,-3,-3); pap(t+B,-9,(-1)**i*.5,.16,1400)
t=9*BAR; bn(t,50,.72,.9,b0=-30,b1=-190); bns(t+.76,57,.35)                                   # 犯困：叹着叹着滑下去
t=10*BAR; [(hps(t+k*B/2,m,.17,.9),hps(t+k*B/2,m-12,.17,.9),hit(t+k*B/2,TIM,-13+k,0,-k,.35)) for k,m in enumerate((55,54,53,51))]; hps(F[1]+.01,75,.1,.9)      # 装严肃：一板一板压下来，最后手一滑
t=11*BAR; cl(t,65,.30,.6,b1=60); [cls(t+.4+k*.1185,m,.92-.03*k) for k,m in enumerate((81,84,79,82,77,81,76))]      # 憋着……哈哈哈哈
t=12*BAR; [pz(t+k*B/2,m,.85) for k,m in enumerate((60,64,67))]; solo('violin-pizz',67,.36,([0,.25,1],[0,0,9]),-6,t+.47,-.1,.9); wood(F[3]-.05,-2,-2); [wood(F[3]+.12+k*.09,-10-2*k,-2-2*k,0,k) for k in range(3)]     # 脖子伸长，够着，咬
t=13*BAR; gl(t,80,.82,.8,b0=-150); gl(t+.86,83,.34,.6)                                       # 发呆：快门都响过了，它还在飘
t=14*BAR+.6; [nt('tm',t+k*.075-.02,m,.075,.9,'face') for k,m in enumerate((62,64,65,67,69,70,72))]; knock(t+.26,-4,0,.4); tm(t+.6,76,.10,.7); boom(t+.25,-10,4)     # 昨天的：永远晚一拍
# ── 15–17 六张相片拍在桌上；第七格：都停了，只剩手指
for i in range(6): t=15*BAR+.14+i*.075; knock(t,-7,1+i*.5,(i%3-1)*.6); pap(t,-12); hps(t,(50,53,57,58,62,65)[i],.16,.6)
puffs(15*BAR+.7,(50,56,59),.95,.34); pap(19.72,-14,0,.28,3500)
for t in(20,20+B): knock(t,-2,-1,-.2); wood(t+.01,-9,-7,-.2)
gl(20.47,74,.38,.45); wind(20.8,.5,250,1400,-12)
# ── 17–20 六张脸吵起来：越来越快，谁也不让谁
VO=[lambda t,m:bns(t,m-12,.95),lambda t,m:hps(t,m-12,.13,.95),lambda t,m:cls(t,m+12,.9,d=.1),lambda t,m:pz(t,m,.95,.2),lambda t,m:nt('gl',t-.10,m+(12 if m>=62 else 24),.18,.95,'face'),lambda t,m:nt('tm',t-.02,m,.09,.95,'face')]
LN=[62,65,69,68,65,62,61,64,67,70,69,67,65,69,74,73,70,67,64,61]; t=21.25; k=0
while t<25.05:
    p=(t-21.25)/3.75; a=lambda q:min(LN[q%20]+int(p*5),75); VO[(k*5+k//6)%6](t,a(k)); (VO[(k*5+3)%6](t,a(k+7)) if p>.35 else None); (boom(t,-9+5*p,3) if k%2==0 else wood(t,-11+3*p,3*p,(-1)**k*.5,k)); (pap(t,-14,R.uniform(-.7,.7)) if k%2 else None); k+=1; t+=B/2*(1-.52*p)
for j in range(3): puffs(22.5+j*B,tuple(m+j for m in(50,56,62)),.16,.7)
[(nt('pn',22.5+B,m,.5,.85,'pah'),hps(22.5+B,m,.3,.9) if m>36 else None) for m in(37,43,49,55)]; boom(22.5+B,0); hit(22.5+B,TIM,-2,0,-1,.6); cl(22.5+B,80,.16,.8); cl(22.5+B+.2,79,.16,.8)
for j in range(10): shut(23.75+j*.125,-7+.5*j,(-1)**j*.6)
for j in range(6): puff(23.75+j/4.8,-14)
# ── 20 炸：最响，然后一刀剪断
puff(25.09,3); boom(25.09,5,-2); hit(25.09,CR,1,0,-2,1.2,.4); hit(25.09,TIM,2,0,0,1.); [nt('pn',25.09,m,.9,.95,'pah',0) for m in(26,33,38,44,50,56,61,63,68)]; [hps(25.09,m,.6,1) for m in(38,44,50,56,61,68)]; puffs(25.13,(50,56,61,68),.75,.9); cl(25.09,87,.6,.95); tm(25.09,75,.6,.95); bn(25.09,44,.7,.95)
for i in range(26): t=25.12+i*.034+.03*R.random(); (hit(t,TRI,-9-.4*i,R.uniform(-.8,.8),R.uniform(-9,5),.25,.4) if i%3==0 else wood(t,-7-.35*i,R.uniform(-4,12),R.uniform(-.8,.8),i)); (pap(t,-10,R.uniform(-.8,.8)) if i%2 else None)
# ── 21–22.5 静。只有它的脚步
for i in range(6): wood(26.35+i*B/2,-13 if i%2 else -11.5,3 if i%2 else 0,-.5+i*.1,2)
pap(27.72,-15,.1,.1,1200); wood(27.98,-19,7,-.1,2)
# ── 22.5–24.5 六片镜片，六件乐器，头一次说同一个音：D
t0=22.5*BAR; f=[lambda t:bn(t,62,.42,.8,b0=-20),lambda t:hps(t,62,.6,.8),lambda t:cl(t,62,.42,.75,b0=-20),lambda t:pz(t,62,.85,1.2),lambda t:gl(t,74,.42,.75),lambda t:tm(t+.05,62,.42,.8)]
for i in range(6): f[i](t0+i*B*.8); wood(t0+i*B*.8,-16,4,(-1)**(i+1)*.4,2)
wood(t0+2.1,-19,9,0,2); [pap(t0+2.2+i*.03,-15,(-1)**i*.5,.12) for i in range(6)]
# ── 24.5–27 绕过去：几个声音各跑各的调，一点一点挨近，到跟前屏住。只有 D 和 A，三音空着
t0=24.5*BAR
def drift(k,t,m,c,v,span=200):
    a=onset(k,m,v) if k!='hc' else .05; d=33.5-t; nt(k,t-a,m,d+a,v,'gather',0)
    for i in range(int(d/.02)): u=i*.02/d; BD.bend(k,t+i*.02,c*(1-u)**1.7*np.cos(u*7)+6*np.sin(2*np.pi*4.6*u*d),span)
    BD.bend(k,33.7,0,span)
drift('bn',t0,50,-170,.55); drift('cl',t0+.55,62,150,.55); drift('gl',t0+1.1,74,-160,.6); drift('hc',t0+1.6,57,120,.5); drift('tm',t0+2.0,69,-150,.5)
for i in range(14): p=i/14; pap(t0+2.75*p**.7,-19+6*p,R.uniform(-.8,.8),.1,1500+2500*p)
wind(t0+.8,2.0,250,2600,-13)
# ── 27 咔。六件乐器合成一口气，轻轻的；然后都让开，第七个声音进来
c=27*BAR; shut(c,1); boom(c,-9,0)
bn(c+.02,50,.42,.5,b0=0); cl(c+.02,69,.40,.45,b0=0); gl(c+.02,74,.55,.5); [nt('ha',c+.03+j*.03,m,2.5,.42,'harp') for j,m in enumerate((38,50,57,62))]
VCL=[]
def arco(t,m,d,v,part='melody',g0=.0,swell=(.0,.35,.55,1.),slide=0):  # 大提琴：弓子先挨上弦，再慢慢吃进去
    nt('vc',t-.03,m,d+.045,.60+.3*v,part,0); VCL.append((t,m,d,v,swell))
    for i in range(int((d+.05)/.015)): x=i*.015; BD.bend('vc',t-.03+x,-slide*np.exp(-x/.07),1200); (BD.cc('vc',t-.03+x,111,int(88*np.clip((x-.30)/.55,0,1)*np.interp(x/d,[0,.8,1],[1,1,.4]))) if i%3==0 else None)
u=c+B+.03
for m,d,v,sw,sl in((57,2,.36,(.06,1.,.62,.85),0),(62,1.5,.84,(.65,1.,.45,.85),170),(61,.5,.74,(.8,1.,.5,.9),0),(62,1,.80,(.7,1.,.5,.85),0),(66,2.8,.94,(.55,1.,.50,.35),120)): arco(u,m,d*B,v,swell=sw,slide=sl); u+=d*B
for t,ms,v in((28*BAR,(43,55),.34),(28*BAR+2*B,(59,),.26),(29*BAR+.02,(38,50,57),.36),(29*BAR+2*B,(62,),.24)): [nt('ha',t+j*.035,m,2.2,v,'harp') for j,m in enumerate(ms)]
wood(c+1.97,-14,2,.5,2); [wood(c+2.57+k*.25,-16,5+2*k,.5,2) for k in range(2)]                # 小橙块探头，蹦两下
[cls(30*BAR+q,m,.8) for q,m in((0,69),(.12,74),(.24,78))]; wind(30*BAR+.34,.12,900,500,-14); shut(30.5*BAR-.1,0); puff(30.5*BAR-.1,-6)          # 就是这张！
# ── 30.5–33 数一数，盖章
t=30.5*BAR; pap(t+.1,-8,0,.2,1500); knock(t+.3,-6,1); pz(t+.40,57,.8); pz(t+.77,61,.85); pap(t+.36,-13,-.2,.24,2600); pap(t+.78,-13,.3,.2,3000)
s=t+3*B; boom(s,4,-1); knock(s,1,-6); hit(s,TIM,-2,0,-2,.7); nt('pn',s,33,.8,.8,'pah'); nt('pn',s,45,.8,.7,'pah'); shut(s,-8)
bn(s+.55,57,.15,.75); bn(s+.75,56,.15,.72); bn(s+.95,55,.42,.75,b1=-150); pap(t+2.15,-13,0,.2,1100); pap(t+2.6,-8,0,.35,900)
# ── 33–38 夜里：还是那条旋律，大调，慢慢的。画面上换到哪张脸，就由哪件乐器接着唱；大提琴在底下托着
b0=33*BAR
for k,(ch,hc_) in enumerate((('D',54),('G',55),('A',52))):
    t=(33+k)*BAR; cc=CH[ch]; nt('ha',t,cc[0],2.,.46,'harp'); [nt('ha',t+q*B+j*.012,m,.9,.24,'harp') for q in(1,2) for j,m in enumerate(cc[2])]; arco(t,hc_,BAR*.97,.45,part='pad',swell=(.5,1.,.5,.7))
X=lambda q:b0+q*B+.015
hps(X(0),66,.45,.75,'melody'); hps(X(1),69,.22,.72,'melody'); hps(X(1.5),68,.22,.72,'melody')      # 装严肃的
cl(X(2),69,.27,.60,'melody',b0=-15); cl(X(2.5),74,.27,.68,'melody',b0=-15); cl(X(3),71,.42,.66,'melody',b0=-15)                                                              # 憋不住笑的
tm(X(5),71,.20,.75,'melody'); tm(X(5.5),69,.24,.70,'melody')                                     # 昨天的
gl(X(6),85,.40,.72,'melody'); gl(X(7),81,.24,.66,'melody'); gl(X(7.5),78,.24,.64,'melody'); gl(X(8),76,.72,.66,'melody')     # 发呆的，抬头看星
t=36*BAR; [nt('ha',t+k*.075,m,2.6,.40-.02*k,'harp') for k,m in enumerate((38,50,57,66))]; bn(t+.42,50,1.05,.55,'face',b0=-20,b1=-190)          # 犯困的赢了，靠过去
arco(t,57,1.0,.30,swell=(.5,1.,.5,.8)); arco(t+1.04,62,1.45,.80,swell=(.4,1.,.4,.05),slide=150)
for i in range(7): wood(33*BAR+5.5+i*.07,-19,6-1.2*i,0,i)
shut(33*BAR+6.03,-9)

# ── 混音
L={k:BD.render(k) for k in BD.src}; N=M.N; T=np.arange(N)/SR; L={k:np.pad(x,((0,max(0,N-len(x))),(0,0)))[:N] for k,x in L.items()}
def ln(k,sp=14): return ride(L[k],sorted(LINE[k]),sp,0) if k in LINE else L[k]
tr=bp(ln('tm')+0,480,2700,2); env=np.sqrt(sosfilt(butter(1,14,fs=SR,output='sos'),(tr**2).mean(1)).clip(0)); crk=bp(R.normal(0,1,(N,1))*(R.random((N,1))>.9991),900,5000,1); tr=tr*(1+.05*np.sin(2*np.pi*1.3*T))[:,None]+crk*env[:,None]*7      # 老唱片：窄，噼啪，转得不太稳
g=np.zeros(N)
for t,m,d,v,sw in VCL: g=np.maximum(g,np.interp(T,[t-.05,t,t+d*.42,t+d*.95,t+d+.35],[0,sw[0],sw[1],sw[2]*.9+.1*sw[3],0]))
VCX=ride(L['vc'],[(a,b,c_,d) for a,b,c_,d,_ in VCL],16,0)*g[:,None]; VCX=lp(VCX,1000,1)*1.25+.25*VCX; VCX=VCX-.6*bp(VCX,770,1000,1)                 # 贴着弓子录的，三倍音比本音还响，收一收才像在屋子那头
night=lambda a:np.interp(T,[41.0,41.2],[0,a])
ST=[]; WD=lambda k,ks:L[k]+L[ks]
for nm,x,db,p,wet in(('大管',ln('bn',12)+L['bns'],0,-.3,.24),('羽管键琴',L['hp'],-1.,-.15,.22),('单簧管',ln('cl',12)+L['cls'],0,.25,.26),('拨奏',L['pz'],0,.1,.26),('酒杯琴',lp(L['gl'],5000),-1.5,.3,.55),('小号',tr,0,-.35,.18),('口琴',lp(ln('hm'),4200),0,.12,.25),('皮腔',lp(L['hc'],2400),-5,-.12,.28),('钢琴',L['pn'],-9,-.2,.2),('恰恰',L['pa'],-8,-.2,.2),('低提拨',L['cb'],-16,0,.15),('竖琴',L['ha'],-10.5,-.25,.45)):
    y=level(x,db)*db_(np.interp(T,[0,17*BAR,17.2*BAR,20*BAR,20.9*BAR,21*BAR,27*BAR,27.02*BAR,33*BAR,38*BAR],[0,0,-1,1.5,3,-1,0,-6,.5,-.5]))[:,None]; M.put(0,y,1,p,wet); ST.append((nm,y))
y=level(VCX,-3)*db_(np.interp(T,[40.8,41.2,44.8,45.],[0,-7,-6,-1]))[:,None]; M.put(0,y,1,0,.5); ST.append(('大提琴',y))
if 'v' in sys.argv:
    ST.append(('全部',M.dry))
    for nm,y in ST: a=aweight(y.mean(1)); print(nm.ljust(4,'　'),' '.join('%3d'%max(-99,20*np.log10(np.sqrt((a[i*SR:(i+1)*SR]**2).mean())/.027+1e-5)) for i in range(int(D))))
    print('起音',{k:round(v,3) for k,v in onset.__defaults__[0].items()})
M.wet*=np.interp(T,[24.9,25.5,26.2,26.3,31.6,33.0,33.6,33.7],[1,.25,0,1,1,0,0,1])[:,None]       # 两处一刀剪断的地方，回声也得断；绕到跟前越来越干，像真的走近了
gt=([0,26.18,26.23,26.27,26.3,33.44,33.5,33.735,33.745,48.5],[1,1,0,0,1,1,.0,.0,1,1])
for a in('dry','wet'): setattr(M,a,sosfilt(butter(2,45,btype='high',fs=SR,output='sos'),getattr(M,a),axis=0))
json.dump(sorted(BD.score),open(H+'/out/score.json','w')); M.out(H+'/out/music.wav',room=1.15,tone=4600,fade=.35,drive=.22,comp=.05,gate=gt); finish(H+'/out/music.wav',FF)
