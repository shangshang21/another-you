# 《你有七张脸》：三拍子，手风琴打底。六张脸六个音色：犯困=低音手风琴，严肃=走调钢琴，憋笑=单簧管，想吃=拨弦，发呆=锯琴，昨天=老唱片。第七个声音是大提琴。旋律原创
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); from snd import *
B=10/24; BAR=3*B; D=47.5; M=Mix(D,1907); R=M.rng; A=os.path.join(H,'..','samples','')
NM={'C':0,'Cs':1,'D':2,'Ds':3,'E':4,'F':5,'Fs':6,'G':7,'Gs':8,'A':9,'As':10,'B':11}
def load(d):
    P={}
    for f in os.listdir(A+d):
        if f.endswith('.mp3') and os.path.getsize(A+d+'/'+f)>2000:
            a=np.frombuffer(subprocess.run([FF,'-v','error','-i',A+d+'/'+f,'-f','f32le','-ac','2','-ar',str(SR),'-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2).astype(float); e=np.abs(a).max(1); a=a[max(0,np.argmax(e>e.max()*.012)-60):]; P[12*(int(f[-5])+1)+NM[f[:-5]]]=a/np.abs(a).max()
    return P
PN=load('piano'); CE=load('cello')
def smp(P,m,L,cents=0,mx=4):
    k=min(P,key=lambda q:abs(q-m)); s=P[k][:int(mx*SR)]; r=2**((m-k)/12+cents/1200); q=np.arange(int(len(s)/r)-1)*r; s=np.stack([np.interp(q,np.arange(len(s)),s[:,c]) for c in(0,1)],1); t=np.arange(len(s))/SR; return s*np.where(t>L,np.exp(-(t-L)/.1),1)[:,None]
def pno(t,m,d=.5,v=.4,pan=0,bad=1): M.put(t,smp(PN,m,d),v*.7,pan,.25); M.put(t+.004,smp(PN,m,d,bad*(26+9*np.sin(m*2.3))),v*.55,pan,.25)   # 两根弦没调齐
def cel(t,m,d,v=.5,pan=0): s=smp(CE,m,d,mx=6); n=len(s); M.put(t,s*np.clip(np.arange(n)/SR/.05,0,1)[:,None],v,pan,.45)
def acc(t,m,d,v=.3,pan=0,b=0,sw=0):            # 手风琴：两片簧，差一点点，所以会颤
    n=int((d+.09)*SR); x=np.arange(n)/SR; e=np.clip(x/.03,0,1)*np.where(x>d,np.exp(-(x-d)/.03),1)*(1+sw*np.sin(np.pi*np.clip(x/d,0,1))); s=0
    for det in(-7,0,8):
        f=hz(m+det/100+b*np.clip(x/d,0,1)**2); ph=2*np.pi*np.cumsum(f)/SR; s=s+sum(np.sin(h*ph+h*det)*a for h,a in((1,.7),(2,.6),(3,.62),(4,.35),(5,.3),(6,.16),(7,.15),(8,.07),(9,.06)) if hz(m)*h<9000)
    M.put(t,s*e*(1+.05*np.sin(2*np.pi*5.5*x)),v*.13,pan,.28)
def cla(t,m,d,v=.3,pan=0,sl=0):                # 单簧管：只有单数泛音
    n=int((d+.08)*SR); x=np.arange(n)/SR; f=hz(m+sl*np.exp(-x/.05)+.12*np.sin(2*np.pi*5.3*x)*np.clip((x-.2)/.2,0,1)); ph=2*np.pi*np.cumsum(f)/SR; s=sum(np.sin(h*ph)*a for h,a in((1,1),(3,.5),(5,.26),(7,.13),(9,.07),(2,.04),(4,.05)))+bp(R.normal(0,1,n),1500,5000,1)*.02
    M.put(t,s*np.clip(x/.018,0,1)*np.where(x>d,np.exp(-(x-d)/.025),1),v*.42,pan,.35)
def saw(t,m,d,v=.3,pan=0,sl=0): n=int((d+.4)*SR); x=np.arange(n)/SR; f=hz(m+sl*np.exp(-x/.12)+.3*np.sin(2*np.pi*5.6*x)*np.clip(x/.2,0,1)); M.put(t,(np.sin(2*np.pi*np.cumsum(f)/SR)+.08*np.sin(4*np.pi*np.cumsum(f)/SR))*np.clip(x/.09,0,1)*np.where(x>d,np.exp(-(x-d)/.14),1),v*.5,pan,.8)
def old(t,m,d,v=.4,pan=0):                     # 老唱片里的小号
    n=int((d+.08)*SR); x=np.arange(n)/SR; f=hz(m+.35*np.sin(2*np.pi*3.1*x)); ph=2*np.pi*np.cumsum(f)/SR; s=bp(sum(np.sin(h*ph)/h**.8 for h in range(1,12)),600,2300,2); cr=bp(R.normal(0,1,n)*(R.random(n)>.9985),900,5000,1); M.put(t,(s*.5+cr*3)*np.clip(x/.02,0,1)*np.where(x>d,np.exp(-(x-d)/.03),1),v,pan,.2)
def piz(t,m,v=.4,pan=0,d=1.): M.put(t,pluck(R,m,d,.4),v,pan,.25)
def shut(t,v=.5,pan=0):                        # 快门：咔、嚓
    for o,f,k in((0,3200,1),(.045,2100,.8)):
        n=int(.06*SR); x=np.arange(n)/SR; M.put(t+o,(bp(R.normal(0,1,n),f*.6,f*2,1)*np.exp(-x/.006)*2+np.sin(2*np.pi*f*.31*x)*np.exp(-x/.012)*.6)*k,v,pan,.15)
def puff(t,v=.5): n=int(.7*SR); x=np.arange(n)/SR; M.put(t,bp(R.normal(0,1,n),300,6000,1)*np.exp(-x/.13)*np.clip(x/.004,0,1),v*.5,0,.4); M.put(t,drum(R,70,.4,.6),v*.55,0,.2)
def pap(t,v=.2,pan=0,d=.09,f=2600): n=int(d*SR); x=np.linspace(0,1,n); M.put(t,bp(R.normal(0,1,n),f*.5,min(f*2.4,15000),1)*np.sin(np.pi*x**.6)**2,v,pan,.15)
def wood(t,f=700,v=.25,pan=0): n=int(.1*SR); x=np.arange(n)/SR; M.put(t,(np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.6*x))*np.exp(-x/.02)+R.normal(0,.3,n)*np.exp(-x/.003),v,pan,.2)
def boom(t,v=.6,f=56,d=.7): M.put(t,drum(R,f,d,.6),v,0,.2)
def wind(t,d,a,b,v=.2): n=int(d*SR); x=np.linspace(0,1,n); s=R.normal(0,1,n); lo=bp(s,a*.7,a*1.6,1); hi=bp(s,b*.7,b*1.6,1); M.put(t,(lo*(1-x)+hi*x)*np.sin(np.pi*x)**1.2,v,0,.3)
CH={'Dm':(38,45,[53,57,62]),'A7':(45,40,[55,57,61]),'Gm':(43,38,[55,58,62]),'Bb':(46,41,[53,58,62]),'C7':(36,43,[52,58,60]),'F':(41,36,[53,57,60]),'E7':(40,47,[56,59,62]),'D':(38,45,[54,57,62]),'G':(43,38,[55,59,62]),'A':(45,40,[52,57,61]),'Bm':(47,42,[54,59,62]),'Em':(40,47,[55,59,64])}
def oom(b,ch,v=.4,ac=1): t=b*BAR; c=CH[ch]; piz(t,c[0],v*1.05,-.15,1.2); pno(t,c[0]-0,.35,v*.35,-.2); [ [pno(t+k*B,m,.16,v*.26,-.15) for m in c[2]] for k in(1,2)]; [ [acc(t+k*B,m,.14,v*.42,.2) for m in c[2]] for k in(1,2)] if ac else None
def mel(b,txt,f,oc=0,**k):
    t=b*BAR
    for tok in txt.split():
        m,d=tok.split(':'); d=float(d)
        if m!='r': f(t,int(m)+oc,d*B*.93,**k)
        t+=d*B
# 0–3 片头：吸一口气，纸片一张张落，六个音色各报一声到
wind(0,.55,500,900,.12); [acc(.08,m,1.0,.16,0,sw=.8) for m in(50,57,62)]
for i in range(20): q=.15+(lambda z:z-np.floor(z))(np.sin(i*2.3*127.1+311.7)*43758.5453)*1.05; pap(q+.2,.16,R.uniform(-.6,.6),.08,2200+900*R.random())
for i,t in enumerate([BAR,BAR+B,BAR+2*B,2*BAR,2*BAR+B,2*BAR+2*B]): shut(t,.3,(-1)**i*.4); pap(t,.2)
saw(BAR,81,.34,.34,.3); cla(BAR+B,77,.3,.34,.2); piz(BAR+2*B,65,.45,-.2); piz(BAR+2*B+.1,69,.3,-.2); old(2*BAR+.1,70,.25,.35,.3); acc(2*BAR+B,45,.4,.42,-.2,-1); pno(2*BAR+2*B,49,.4,.5,-.1); pno(2*BAR+2*B,61,.4,.35)
[piz(k*BAR,m,.4) for k,m in((1,38),(2,45))]; wood(1.51,900,.25,.4); wood(1.8,1200,.12,.4)
for i in range(8): pap(3.55+i*.045,.18,-.6+i*.17,.07)
# 3–5 街上：主旋律，单簧管
oom(3,'Dm',.46); oom(4,'A7',.46); mel(3,'69:1 74:.5 73:.5 74:.5 77:.5',cla,v=.42,pan=.15); mel(4,'76:1 73:.5 69:.5 64:.5 r:.5',cla,v=.42,pan=.15)
for i in range(6): wood(3*BAR+i*B,430 if i%2 else 360,.12,-.5+i*.15)
wind(5.55,.7,300,1600,.22)
# 5–6.5 规矩：三锤子
for t,ms in ((6.25,(38,50,62,65)),(6.25+.34,(37,49,61,64))): [pno(t,m,.5,.42) for m in ms]; boom(t,.45); [acc(t,m,.18,.3) for m in ms[1:]]
for t in (6.25+2*B,6.25+3*B): wood(t,320,.5); boom(t,.4,90,.2); pap(t,.25)
[pno(7.5,m,.25,.4) for m in(45,57,61,67)]; cla(7.72,81,.12,.25); cla(7.9,82,.12,.25); wind(7.95,.5,1600,300,.2)
# 6.5–9 坐下、钻黑布、皮腔吸气呼气
slide_t=8.33; n=int(.42*SR); x=np.linspace(0,1,n); M.put(slide_t,np.sin(2*np.pi*np.cumsum(1100*(.3**x))/SR)*np.sin(np.pi*x)**.5,.13,.3,.2)
boom(8.75,.7,64); [acc(8.75,m,.28,.4,.2,-3) for m in(50,53,57)]; wood(8.75,240,.4,.3); pap(9.58,.35,-.5,.25,900); wood(9.7,600,.15,-.5)
oom(7,'Gm',.26,0); oom(8,'A7',.4,0)
for i in range(6): t=8*BAR-B+i*B; [acc(t,m,B*.9,.24+.03*i,-.2,sw=.9) for m in ((55,58,62) if i%2==0 else (57,61,64))]; wind(t,B,500 if i%2 else 800,800 if i%2 else 500,.05)
for t in (10,10+B,10+2*B): pap(t,.22,.4,.12); 
for i in range(7): wood(11.0+i*.034,1500-90*i,.1)
# 9–15 六张废片：左手不停，每张脸自己唱两拍，第三拍咔嚓
for b,ch in zip(range(9,15),('Dm','Gm','F','C7','E7','A7')): oom(b,ch,.44,0)
F=[(9+i)*BAR+2*B for i in range(5)]+[14*BAR+B]
for i,t in enumerate(F): shut(t,.75); puff(t,.42); ((boom(t+.23,.5,80,.25),wood(t+.23,300,.45),pap(t+B,.3,(-1)**i*.5,.16,1400)) if i<5 else None)
t=9*BAR; acc(t,50,.75,.55,-.1,-3,sw=.4); acc(t,57,.75,.35,-.1,-3); cla(t+.5,86,.07,.2)                         # 犯困：往下叹，惊醒，又睡
t=10*BAR; [ (pno(t+k*2*B/4,m,.2,.5+.06*k,-.1),pno(t+k*2*B/4,m-12,.2,.5,-.1),boom(t+k*2*B/4,.25,80,.2)) for k,m in enumerate((55,54,53,51))]; cla(F[1],87,.12,.4,.2,-2)
t=11*BAR; cla(t,65,.3,.2,.2,-1); [cla(t+.4+k*.1185,m,.07,.5,.2) for k,m in enumerate((81,84,79,82,77,81,76))]        # 哈哈哈
t=12*BAR; [piz(t+k*B/2,m,.6,-.15) for k,m in enumerate((60,64,67))]; n=int(.4*SR); x=np.linspace(0,1,n); M.put(t+.45,np.sin(2*np.pi*np.cumsum(300+500*x)/SR)*np.sin(np.pi*x),.12,-.1,.2); wood(F[3]-.05,900,.4); [wood(F[3]+.12+k*.09,700-90*k,.16) for k in range(3)]
t=13*BAR; saw(t,80,.8,.42,.2,-3); saw(t+.86,83,.3,.25,.2)                                                       # 发呆：拍完了还在飘
n=int(.9*SR); x=np.arange(n)/SR; M.put(t,bp(np.sign(np.sin(2*np.pi*190*x+5*np.sin(2*np.pi*3*x))),300,2500,1)*(.4+.6*np.sin(2*np.pi*1.3*x)**2),.025,.5,.3)
t=14*BAR+.6; [old(t+k*.075,m,.06,.55,.3) for k,m in enumerate((62,64,65,67,69,70,72))]; wood(t+.26,300,.4,.4); old(t+.6,76,.05,.4,.3); boom(t+.25,.35,90,.25)
# 15–17 六张相片拍在桌上；第七格：都停了，只剩手指
for i in range(6): t=15*BAR+.14+i*.075; wood(t,520+50*i,.34,(i%3-1)*.6); pap(t,.24); pno(t,(50,53,57,58,62,65)[i],.2,.3)
[acc(15*BAR+.7,m,1.0,.13) for m in(50,56,59)]; pap(19.72,.12,0,.28,3500)
for t in (20,20+B): wood(t,420,.55,-.2); wood(t+.01,210,.3,-.2)
piz(20.05,45,.25); saw(20.45,74,.4,.12); wind(20.8,.5,250,1400,.3); 
# 17–20 吵架：越来越快，谁也不让谁
t=21.25; k=0; N=lambda u:2.4*u+2.9*u*u
VO=[lambda t,m:acc(t,m-12,.12,.42,-.4),lambda t,m:pno(t,m-12,.14,.45,-.2),lambda t,m:cla(t,m+12,.09,.36,.3),lambda t,m:piz(t,m,.4,.1,.5),lambda t,m:saw(t,m+19,.1,.28,.5),lambda t,m:old(t,m,.09,.4,-.5)]
LINE=[62,65,69,68,65,62,61,64,67,70,69,67,65,69,74,73,70,67,64,61]
while t<25.05:
    p=(t-21.25)/3.75; VO[(k*5+k//6)%6](t,LINE[k%20]+int(p*5)); (VO[(k*5+3)%6](t,LINE[(k+7)%20]+int(p*5)) if p>.35 else None); (boom(t,.3+.25*p,70,.25) if k%2==0 else wood(t,700+300*p,.12,(-1)**k*.5)); (pap(t,.14,R.uniform(-.7,.7)) if k%2 else None); k+=1; t+=B/2*(1-.52*p)
[ [acc(22.5+j*B,m+j,.16,.3,.1) for m in(50,56,62)] for j in range(3)]; [pno(22.5+B,m,.4,.5) for m in(37,43,49,55)]; boom(22.5+B,.7); [cla(22.5+B+q,m,.2,.35,0,-2) for q,m in((0,82),(.2,81))]
for j in range(10): shut(23.75+j*.125,.36+.03*j,(-1)**j*.6)
for j in range(6): puff(23.75+j/4.8,.26)
# 20 炸：最响，然后一刀剪断
puff(25.09,1.1); boom(25.09,1.1,44,1.1); [pno(25.09,m,.9,.55) for m in(26,33,38,44,50,56,61,63,68)]; [acc(25.09,m,.75,.36) for m in(44,50,56,61,68)]
for i in range(26): t=25.12+i*.034+.03*R.random(); wood(t,500+2400*R.random(),.2*(1-i/34),R.uniform(-.8,.8)); (pap(t,.2,R.uniform(-.8,.8)) if i%2 else None)
wood(25.44,260,.4)
# 21–22.5 静。只有它的脚步
for i in range(6): wood(26.25+.1+i*B/2,1150 if i%2 else 980,.2,-.5+i*.1)
wind(26.4,1.4,1800,2200,.012); pap(27.72,.12,.3,.1,1200); wood(27.98,1500,.06,-.1)
# 22.5–24.5 六片镜片：六个音色，头一次是同一个音
t0=22.5*BAR; f=[lambda t:acc(t,62,.5,.42,-.3),lambda t:(pno(t,62,.8,.55,.3)),lambda t:cla(t,62,.45,.42,-.2),lambda t:piz(t,62,.65,.2,1.4),lambda t:saw(t,74,.45,.32,.3),lambda t:old(t+.05,62,.4,.45,.3)]
for i in range(6): f[i](t0+i*B*.8); wood(t0+i*B*.8,1300,.12,(-1)**(i+1)*.4)
wood(t0+2.1,2000,.08); [pap(t0+2.2+i*.03,.14,(-1)**i*.5,.12) for i in range(6)]
# 24.5–27 绕过去：一个长音往上爬，六个声音一个一个挨近；到跟前屏住
t0=24.5*BAR; n=int(2.85*SR); x=np.arange(n)/SR; u=x/2.85
for m,a,p in ((50,.5,0),(57,.4,-.4),(62,.4,.4),(69,.25,.2)):
    q=hz(m+(1-u)**2*np.sin(m*3.1)*2.4+.1*np.sin(2*np.pi*5*x)); ph=2*np.pi*np.cumsum(q)/SR; M.put(t0,sum(np.sin(h*ph)/h**1.3 for h in range(1,8))*np.sin(np.pi*np.clip(u,0,1)*.5)**1.5*np.interp(u,[0,.97,1],[1,1,0]),a*.16,p,.5)
for i,(m,g) in enumerate(((62,acc),(65,cla),(69,cla),(70,acc))): g(t0+.5+i*.52,m+(.4 if i%2 else -.4),.42,.16,(-1)**i*.4)
for i in range(14): p=i/14; pap(t0+2.75*p**.7,.05+.07*p,R.uniform(-.8,.8),.1,1500+2500*p)
wind(t0+.8,2.0,250,2600,.12)
# 27 咔。六个音色一个和弦，第七个声音进来
c=27*BAR; shut(c,1.1); boom(c,.75,49,1.4); acc(c+.01,50,2.6,.34,-.3,sw=.3); [pno(c+.01,m,3.2,.5,.1,.35) for m in(38,50,57,62,66)]; cla(c+.01,69,2.2,.26,.3); piz(c+.01,54,.5,-.2,2.5); saw(c+.03,86,2.0,.2,.35); old(c+.05,66,1.3,.18,-.3)
mel(27,'r:1 57:2 62:1.5 61:.5 62:1 66:3',cel,v=.8)
for k,(b,ch) in enumerate(((28,'G'),(29,'D'))): cc=CH[ch]; [piz(b*BAR+q*B,m,.26,-.2,1.4) for q,m in enumerate((cc[0]+12,cc[2][1],cc[2][2]))]; [acc(b*BAR,m,2.4*B,.12) for m in cc[2]]
wood(c+1.97,900,.16,.5); [wood(c+1.95+.62+k*.25,1200+200*k,.14,.5) for k in range(2)]; saw(c+2.6,78,.8,.12,.2); [piz(30*BAR+q*B/2,m,.3,.1,1) for q,m in enumerate((69,))]
wood(30*BAR,700,.2,.3); [cla(30*BAR+q,m,.1,.34,.2) for q,m in ((0,69),(.12,74),(.24,78))]; wind(30*BAR+.34,.12,900,500,.3); shut(30.5*BAR-.1,.9); puff(30.5*BAR-.1,.5)
# 30.5–33 相片，数一数，盖章
t=30.5*BAR; pap(t+.1,.35,0,.2,1500); wood(t+.3,380,.35); piz(t+.4,57,.5,-.3); piz(t+.77,61,.5,.3); pap(t+.36,.28,-.2,.24,2600); pap(t+.78,.24,.3,.2,3000); wood(t+.5,1000,.2,-.3); wood(t+.9,1200,.2,.3)
s=t+3*B; boom(s,1.0,48,.6); wood(s,190,.7); pno(s,33,.8,.5); pno(s,45,.8,.4); shut(s,.3)
cla(s+.55,69,.16,.34); cla(s+.75,68,.16,.34); cla(s+.95,67,.4,.34,0,-1); pap(t+2.15,.2,0,.2,1100); pap(t+2.6,.35,0,.35,900)
# 33–38 夜里：同一条旋律，换成大调，慢慢的
E=[('D','66:1 69:.5 68:.5 69:.5 74:.5'),('G','71:1.5 r:.5 71:.5 69:.5'),('A','73:1 69:.5 66:.5 64:1')]
for k,(ch,tx) in enumerate(E):
    b=33+k; cc=CH[ch]; piz(b*BAR,cc[0],.5,-.2,1.8); [[pno(b*BAR+q*B,m,.4,.17,-.1,.4) for m in cc[2]] for q in(1,2)]; [acc(b*BAR+q*B,m,.2,.1,.2) for q in(1,2) for m in cc[2]]; mel(b,tx,cla,v=.3,pan=.15); cel(b*BAR,cc[2][0],BAR*.95,.34,-.2)
old(33*BAR+1.65,74,.12,.2,.3); saw(33*BAR+2.5,86,.9,.17,.3); saw(33*BAR+3.3,81,.6,.12,.3)
t=36*BAR; piz(t,38,.5,-.1,2.5); [pno(t+k*.06,m,2.6,.24,0,.3) for k,m in enumerate((50,57,62,66))]; cel(t,57,1.0,.36); cel(t+1.04,62,1.5,.4); acc(t+.45,50,1.5,.16,-.2,-2,sw=.6); acc(t+.45,57,1.5,.1,-.2,-2)
for i in range(7): wood(33*BAR+5.5+i*.07,1400-80*i,.07)
shut(33*BAR+6.03,.4)
gt=([0,26.18,26.23,26.27,26.3,33.44,33.5,33.735,33.745,48.5],[1,1,0,0,1,1,.0,.0,1,1])
M.out(H+'/out/music.wav',room=1.1,tone=4600,fade=.35,drive=2.6,gain=.95,comp=.42,gate=gt)
