# 《一根头发》：D 大调圆舞曲，一拍 0.4 秒。春＝八音盒，夏＝单簧管，秋＝竖琴往下掉，冬＝大提琴长音；打卡钟当节拍。旋律原创
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); from snd import *
B=.4; D=48; M=Mix(D,1896); R=M.rng
def x_(d): n=int(d*SR); return n,np.arange(n)/SR
# 大提琴的真采样（本机已有的）
A=os.path.join(H,'..','samples','cello'); NM={'C':0,'D':2,'E':4,'Fs':6,'G':7,'A':9,'B':11}; CL={}
for f in os.listdir(A):
    if f.endswith('.mp3') and os.path.getsize(A+'/'+f)>2000:
        a=np.frombuffer(subprocess.run([FF,'-v','error','-i',A+'/'+f,'-f','f32le','-ac','2','-ar',str(SR),'-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2).astype(float); e=np.abs(a).max(1); a=a[max(0,np.argmax(e>e.max()*.05)-60):]; CL[12*(int(f[-5])+1)+NM[f[:-5]]]=a/np.abs(a).max()
def cello(t,m,d,v=.4,pan=-.2,at=.05):
    k=min(CL,key=lambda q:abs(q-m)); s=CL[k]; r=2**((m-k)/12); L=min(int((d+.25)*SR),int(len(s)/r)-2); q=np.arange(L)*r; s=np.stack([np.interp(q,np.arange(len(s)),s[:,c]) for c in(0,1)],1); y=np.arange(L)/SR
    M.put(t,s*(np.clip(y/at,0,1)*np.where(y>d,np.exp(-(y-d)/.09),1))[:,None],v,pan,.4)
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
CH={'D':(38,[62,66,69]),'A':(37,[61,64,69]),'Bm':(35,[62,66,71]),'Fs':(42,[61,66,69]),'G':(43,[62,67,71]),'Df':(42,[62,66,69]),'Em':(40,[59,64,67]),'A7':(45,[61,64,67])}
PR=['D','A','Bm','Fs','G','Df','Em','A7']
TH=[[(78,2),(81,1)],[(76,2),(73,1)],[(74,1),(76,1),(78,1)],[(73,2),(69,1)],[(71,1),(74,1),(79,1)],[(78,2),(74,1)],[(76,1),(78,1),(79,1)],[(76,2),(73,1)]]
def theme(t0,i,f,oct=0,**k):
    t=t0
    for m,l in TH[i]: f(t,m+oct,l,**k); t+=l*B
bx=lambda t,m,l,v=.3,pan=.2: box(t,m,v,pan)
cb=lambda t,m,l,v=.22,pan=.1: cla(t,m,l*B*.93,v,-.6 if l>1 else 0,pan)
ce=lambda t,m,l,v=.4,pan=-.25: cello(t,m,l*B*.98,v,pan)
def oom(t0,c,v=.3,low=1):                          # 圆舞曲的蹦嚓嚓：竖琴低音、两下和弦
    b,h=CH[c]; harp(t0,b,v*1.25,-.3,1.6,br=.3); (harp(t0,b+12,v*.5,-.3) if low else None)
    for k in(1,2): [harp(t0+k*B+.008*j,m,v*.5,-.05+.1*j,.7) for j,m in enumerate(h)]
def tone(c): return CH[c][1]
# 四季的动机，随和弦走
def spring(t0,c,v=.24): h=tone(c); [box(t0+i*B/2,m,v,.35) for i,m in enumerate([h[0]+12,h[1]+12,h[2]+12,h[0]+24,h[2]+12,h[1]+24])]
def summer(t0,c,v=.14): h=tone(c); p=[h[2],h[2]+(1 if c not in('G','Em') else 2),h[2],h[1]]*3; [cla(t0+i*B/4,m,B/4*.72,v*(1.15 if i%4==0 else .85),0,.3,0) for i,m in enumerate(p)]
def autumn(t0,c,v=.26): h=tone(c); p=[h[2]+12,h[1]+12,h[0]+12,h[2],h[1],h[0],h[2]-12,h[1]-12,h[0]-12]; [harp(t0+i*B/3,m,v,-.35+.05*i,1.4,br=.55) for i,m in enumerate(p)]
def winter(t0,c,v=.42): b=CH[c][0]; cello(t0,b+12 if b<40 else b,B*2.95,v,-.3,.09); cello(t0,b+(24 if b<40 else 12)-5 if 0 else tone(c)[0]-12,B*2.95,v*.6,-.1,.09)
def bar(n): return n*3*B
# ---- 片头：线跑过去，字，抹布
for i in range(4): theme(bar(i),i,bx,v=.32); b,h=CH[PR[i]]; harp(bar(i),b+12,.25,-.3); [harp(bar(i)+(k+1)*B,h[k+1-(k>0)],.15,-.1) for k in(0,1)]
for i in range(18): t=.04+i*.1; harp(t,[62,64,66,69,71,74,76,78,81][i//2]+(0 if i%2 else 12),.07,.4-.045*i,.5,br=.8)
for t0,a,d in ((3.0,900,.32),(3.36,1050,.32),(3.72,860,.3),(4.02,980,.2),(4.2,1120,.28)): squeak(t0,d,a,a*1.6,.1); sw(t0,d,.1,500,3000)
[pop(.9+i*.2,.06,500+40*i) for i in range(3)]
# ---- 大厅：四扇窗按拍亮
for i in(4,5): oom(bar(i),PR[i],.3)
theme(bar(4),4,cb,v=.2); theme(bar(5),5,cb,v=.2)
for i in range(6): tick(4.8+i*B,.17,i%3==0)
box(5.2,86,.3); cla(5.6,78,.14,.26,0,.2); harp(6.0,74,.4); cello(6.4,50,.36,.4); box(6.8,86,.3); sw(6.55,.62,.22,300,6000,0,1)
# ---- 春：钟催，她滑进来，咔，头发过一会儿才到
for i in range(6): tick(7.2+i*.2,.12+.03*i,i%2==0); 
[wood(7.2+i*.4,210,.12,-.4) for i in range(2)]; gl(8.0,.38,1500,420,.12,-.3); sw(8.0,.42,.3,600,6000,-.2); squeak(8.2,.2,1500,900,.1)
punch(8.4,.7); cym(8.42,.05,1); [box(8.45+i*.06,[74,78,81,86,90,93][i],.2,.3) for i in range(6)]; spring(8.8,'A',.3); harp(8.4,38,.35); harp(8.4,50,.25); harp(9.2,57,.2)
sw(8.66,.5,.42,250,3500,-.6); [harp(8.75+i*.045,57+[0,2,4,7,9,12,14,16,19][i%9],.16,-.5+.05*i,.6) for i in range(9)]; [pop(8.98+i*.07,.1,500+90*i) for i in range(5)]
# ---- 夏：话痨
oom(9.6,'Bm',.24); oom(10.8,'Fs',.24); lick=[71,74,73,71,78,76,74,73,74,71,69,71,74,78,80,78,76,74,73,74,71]
for i,m in enumerate(lick): cla(9.8+i*.1,m,.075,.3+.05*(i%4==0),-.4 if i%5==0 else 0,.1+.02*i,0)
for i in range(6): drip(9.66+i*B,760+70*i,.26); tick(9.6+i*B,.06)
gl(11.42,.16,400,1100,.12); wood(11.56,980,.3); bell(11.58,2637,.12,.7); cla(11.6,83,.3,.2,-3)
# ---- 秋：一拍掉一样
oom(12.0,'G',.24); oom(13.2,'Df',.24); autumn(12.0,'G',.34); autumn(13.2,'Df',.34); theme(12.0,4,ce,oct=-12,v=.3); theme(13.2,5,ce,oct=-12,v=.3)
for i in range(6): tick(12+i*B,.08)
for i,(f,v) in enumerate(((1400,.1),(300,.2),(1150,.3),(480,.25),(850,.32))): t=12.36+i*B; wood(t,f,v,-.2); gl(t-.3,.28,900-90*i,380-30*i,.045,-.1)
bell(13.17,1568,.12,.6); gl(13.72,.28,1200,300,.08); thud(14.0,.35,110,.25); wood(14.0,240,.3)
# ---- 冬：两个长音，咣
cello(14.4,40,1.1,.6,-.2,.06); cello(14.4,52,1.1,.35,0,.06); [thud(14.45+i*.3,.4,60,.4) for i in range(2)]; [tick(14.4+i*B,.1) for i in range(3)]; sw(15.0,.55,.12,200,1500,-.4,1); squeak(15.05,.42,210,330,.05,-.4)
slam(15.6,.95); sw(15.7,.26,.2,800,6000,.2); thud(15.96,.55,72,.5); sw(15.94,.3,.35,400,3000,.4); cello(16.2,45,.55,.45,-.2,.08); cello(16.2,57,.55,.25,0,.08); drip(16.42,1500,.06)
# ---- 下班，门，夹住
cello(16.8,45,.55,.42); cello(17.35,43,.5,.4); harp(16.8,57,.2); harp(17.2,64,.2); harp(17.6,61,.2); [thud(16.9+i*.3,.3,60,.35) for i in range(3)]; sw(16.85,.3,.14,1500,7000); [tick(16.8+i*B,.1) for i in range(3)]
sw(18.24,.22,.3,300,3000,0,1); slam(18.46,1.15); harp(18.62,81,.6,.2,1.2,2.5,.9); harp(18.625,69,.35,.2,1.2,1.5,.9); n,x=x_(.6); M.put(18.64,np.sin(2*np.pi*(660+30*np.sin(2*np.pi*22*x))*x)*np.exp(-x/.13),.09,.3,.4); [wood(18.72+i*.2,1300,.07*.7**i,.5) for i in range(3)]
# ---- 只剩钟；颜色一格一格掉
[tick(19.2+i*B,.24,i%2==0) for i in range(6)]; box(19.6,78,.12); cla(19.75,69,.32,.12,.8)
for i in range(16): t=20.25+i*.068; box(t,[93,90,88,86,85,81,78,76,74,73,69,66,64,62,61,57][i],.17,R.uniform(-.6,.6),.7)
[wood(20.24+i*.13,420,.08,R.uniform(-.4,.4)) for i in range(10)]
# ---- 顶班：一拍一贴
def slp(t,v=.5): sw(t-.13,.13,.16,600,4000,0,1); thud(t,v,130,.22); n,x=x_(.09); M.put(t,bp(R.normal(0,1,n),900,5000,1)*np.exp(-x/.012),v*1.1,0,.2)
def pz(t,m,v=.4): harp(t,m,v,-.2,.5,br=.25)
for t,m in ((21.6,38),(22.0,50),(22.4,45),(24.0,43),(24.4,50),(24.8,47),(25.2,45),(25.6,52),(26.0,49)): pz(t,m,.5); pz(t+.2,m+12,.25)
for t in(21.6,22.0,22.4,24.0,24.4): slp(t)
for t,m in ((21.6,74),(21.8,76),(22.0,78),(22.4,76),(22.6,73),(24.0,79),(24.2,78),(24.4,74),(25.2,76),(25.4,78),(25.6,79),(26.0,73),(26.2,76)): cla(t,m,.13,.2,0,.2,0)
bell(22.0,1800,.12,.5); drip(22.4,1400,.1); cla(22.8,74,.12,.14); gl(22.95,.47,260,900,.16); squeak(22.95,.47,300,520,.05); pop(23.42,.6,300); gl(23.45,.35,700,1700,.07,.4); [wood(23.56+i*.12,1500+200*(i%2),.12) for i in range(5)]
sw(24.0,.2,.25,200,1500); [sw(24.42+i*.05,.06,.12,2500,8000) for i in range(3)]; slp(24.8,.65); pop(24.82,.3,600); squeak(25.0,.17,1300,700,.14)
for i,t in enumerate((25.2,25.6,26.0)): slp(t,.35); sw(t+.1,.14,.3,300 if i<1 else 1500,7000,0,1); pop(t+.14,.5,[180,320,520][i]); (bell(t+.15,2400,.14,.4) if i==2 else thud(t+.14,.3,150,.15))
# ---- 摆姿势（走调），不算
for t,m,l in ((26.4,74,.18),(26.6,79,.18),(26.8,82,.34),(27.2,80,.16),(27.37,85,.2)): cla(t,m,l,.26,-1.2,.1,2)
oom(26.4,'D',.2); [bell(26.4+i*.4,2900+300*i,.05,.4) for i in range(3)]
[tick(27.6+i*.2,.12) for i in range(1)]; punch(27.82,.6,0); [wood(27.86+i*.034,500+30*(i%3),.13) for i in range(11)]; pop(28.26,.25,300)
for t in(28.3,28.5): n,x=x_(.17); M.put(t,bp(np.sign(np.sin(2*np.pi*116*x))+np.sign(np.sin(2*np.pi*123*x)),100,1500,1)*np.interp(x,[0,.01,.15,.17],[0,1,1,0]),.24,0,.12)
# ---- 掉光
Y={'cac':(235,.95),'can':(1465,.8),'pil':(760,.92),'cab':(330,1.05),'fan':(1420,.85),'bot':(330,1.05),'dus':(1120,1),'umb':(1200,1)}
for i,nm in enumerate(('cac','can','pil','cab','fan','bot','dus','umb')):
    y,s=Y[nm]; t=28.85+i*.125+np.sqrt(max(0,1560-60*s-y)/2600); wood(28.85+i*.125,700,.06); v=.34
    {'cac':lambda:wood(t,420,v),'can':lambda:(bell(t,900,.16,.4),wood(t,1100,v)),'pil':lambda:sw(t-.05,.16,.3,150,1200),'cab':lambda:thud(t,.45,95,.3),'fan':lambda:[wood(t+k*.02,1500,.1) for k in range(5)],'bot':lambda:bell(t,1650,.16,.6),'dus':lambda:sw(t,.12,.2,1000,5000),'umb':lambda:(sw(t,.2,.2,300,3000),wood(t+.08,500,.2))}[nm]()
sw(29.75,.4,.14,300,2500); thud(30.15,.25,85,.3)
[tick(29.6+i*.8,.09,i%2==0) for i in range(3)]; bell(29.95,2637,.12,3.2); bell(30.02,3520,.06,3); box(30.35,78,.2,.1,2.4); box(30.75,81,.17,.1,2.4)
# ---- 顺着线走，拽
for i in range(9): harp(31.22+i*.08,[62,64,66,67,69,71,73,74,76][i],.2,.4-.08*i,.5,br=.7); wood(31.22+i*.08,1500,.04)
cello(31.2,45,1.15,.2,-.2,.2); gl(32.0,.34,300,470,.05,-.1); harp(32.02,81,.5,-.1,1,.0,.95); [harp(32.1+i*.075,81+i%2,.16,-.1,.4,0,.95) for i in range(4)]
# ---- 钥匙
[tick(32.4+i*B,.08) for i in range(1)]; sw(32.4,.38,.1,800,4000); wood(32.8,1900,.3,-.2); wood(32.84,1200,.25,-.2); bell(32.8,3100,.07,.3)
wood(33.06,700,.2); wood(33.14,820,.24); thud(33.24,.6,100,.3); wood(33.24,360,.6); sw(33.34,.24,.1,200,1500,0,1); squeak(33.36,.22,260,420,.05)
# ---- 三个互相看：静，叮
bell(33.76,2093,.17,1.1); harp(34.22,86,.5,-.1,.9,3,.95); gl(34.22,.3,500,1500,.09); [wood(34.3+i*.09,1100-120*i,.07) for i in range(3)]; sw(34.45,.35,.25,300,7000,0,1); cym(34.3,.14,.5,1)
# ---- 全开：八小节，四个动机一层层叠上去
G0=34.8; [harp(G0-.28+i*.02,38+[0,2,4,5,7,9,11][i%7]+12*(i//7),.12+.006*i,-.6+i*.05,1.4) for i in range(26)]
for i in range(8):
    t=G0+i*1.2; c=PR[i]; oom(t,c,.42 if i<6 else .3); thud(t,.5 if i<6 else .22,62,.5); [wood(t+k*B,1700,.05,.4) for k in(1,2)]; tick(t,.12); tick(t+B,.08); tick(t+2*B,.08)
    k=1 if i<6 else .55; theme(t,i,cb,v=.34*k); theme(t,i,bx,oct=12,v=.2*k); theme(t,i,ce,oct=-12,v=.36*k,pan=-.15)
    spring(t,c,.2*k); (summer(t,c,.12*k) if i in(2,3,4,5) else None); (autumn(t,c,.26*k) if i in(1,2,3,4,5) else None); (winter(t,c,.5*k) if i<7 else None)
cym(G0,.4,3); cym(37.8,.22,.6,1); cym(38.4,.4,3); sw(34.8,1.1,.4,250,5000); sw(36.0,2.3,.13,500,6000)
for i in range(16): pop(35.3+i*.055,.12,380+50*(i%6))
for i in range(22): t=38.5+i*.075; box(t,[74,78,81,86,90,93,98][i%7],.08,R.uniform(-.8,.8),.6)
[bell(39.3+i*.2,[1175,1480,1760][i],.12,1) for i in range(3)]
punch(42.2,.65); [(pop(42.32+d*.85,.22,420+60*i)) for i,d in enumerate((0,.12,.2,.3,.36,.42,.5))]; box(42.6,93,.2)
sw(43.25,.3,.1,800,4000); wood(43.6,700,.12); gl(43.65,.4,350,900,.07); [pop(43.78+i*.08,.26,460+80*i) for i in range(4)]; [box(43.8+i*.07,[81,86,90,93][i],.16) for i in range(4)]
# ---- 只剩八音盒；它坐下来，钟停了
[tick(45+i*B,.13,i%3==0) for i in range(4)]
for t,m,v in ((44.4,74,.2),(45.0,78,.24),(45.8,81,.22),(46.2,76,.2)): box(t,m,v,.1,2.2)
harp(45.0,50,.2,-.2,2.2); harp(45.4,57,.12); harp(45.8,62,.12); cello(45.0,50,1.4,.18,-.2,.2)
for i in range(6): wood(45.56+i*.125,1350+150*(i%2),.075,.5-.05*i)
gl(46.3,.22,420,800,.07,.2); thud(46.54,.3,120,.2); pop(46.55,.12,300)
box(46.95,78,.2,.1,2); box(47.2,76,.17,.1,2); box(47.45,74,.24,.1,2); harp(47.45,38,.24,-.2,1.6); harp(47.47,50,.18,-.2,1.6); harp(47.5,57,.14); harp(47.53,66,.12); cello(47.4,50,.5,.16,-.2,.1)
G=([0,33.55,33.62,34.7,34.8,48],[1,1,.75,.75,1,1])
M.out(H+'/out/music.wav',room=1.3,tone=5200,fade=.35,drive=1.45,gate=G,gain=.86,comp=.3)
