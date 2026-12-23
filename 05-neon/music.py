# 《骑手》：120 拍，E 小调合成器；跳起来那两秒抽空；开箱后转 G 大调，合成器一层层退掉，剩钢琴。原创
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); from snd import *
D=38; M=Mix(D,2099); R=M.rng; B=.5; T=dict(ticket=4,ride=8,face=12,climb=14,jump=18,roof=20.5,open=25,sit=31)
def saw(f,n,ph=0): p=(np.cumsum(np.broadcast_to(f,(n,)))/SR+ph)%1; return 2*p-1
def syn(t,m,d,v=.3,c0=600,c1=3000,q=6,det=.08,pan=0,wet=.2,rel=.08):
    n=int((d+rel*4)*SR); x=np.arange(n)/SR; s=np.stack([saw(hz(m-det),n,R.random())+saw(hz(m+det*k),n,R.random()) for k in(.3,1)],1); lo,hi=lp(s,c0,2),lp(s,min(c1,16000),2); e=np.exp(-x*q)[:,None]; M.put(t,(lo*(1-e)+hi*e)*(np.clip(x/.004,0,1)*np.where(x>d,np.exp(-(x-d)/rel),1))[:,None],v*.3,pan,wet)
def pad(t,ms,d,v0,v1,c=1500):
    n=int((d+1.2)*SR); x=np.arange(n)/SR; s=np.zeros((n,2))
    for m in ms:
        for k in(-.1,-.04,.05,.11): p=R.uniform(-.8,.8); s+=saw(hz(m+k),n,R.random())[:,None]*np.array([1-p*.7,1+p*.7])
    M.put(t,lp(s,c,2)*(np.clip(x/.5,0,1)*np.where(x>d,np.exp(-(x-d)/.4),1)*np.interp(x,[0,d],[v0,v1]))[:,None],.03,0,.5)
def kick(t,v=.8): n=int(.35*SR); x=np.arange(n)/SR; M.put(t,np.sin(2*np.pi*np.cumsum(46+150*np.exp(-x/.022))/SR)*np.exp(-x/.12)+R.normal(0,.2,n)*np.exp(-x/.003),v,0,.03)
def snare(t,v=.5): n=int(.4*SR); x=np.arange(n)/SR; M.put(t,bp(R.normal(0,1,n),900,8000,1)*np.where(x<.16,1,np.exp(-(x-.16)/.03))*np.exp(-x/.14)*.8+np.sin(2*np.pi*190*x)*np.exp(-x/.05)*.6,v,0,.5)
def hat(t,v=.1,d=.03): n=int(d*6*SR); x=np.arange(n)/SR; M.put(t,bp(R.normal(0,1,n),7000,15000,1)*np.exp(-x/d),v,.2,.05)
def noise(t,d,a,b,v,pan=0): n=int(d*SR); x=np.linspace(0,1,n); s=R.normal(0,1,n); lo,hi=bp(s,a*.6,a*1.6,1),bp(s,b*.6,min(b*1.6,16000),1); M.put(t,lo*(1-x)+hi*x,v,pan,.2)
A=os.path.join(H,'..','samples','piano'); NM={'C':0,'Cs':1,'D':2,'Ds':3,'E':4,'F':5,'Fs':6,'G':7,'Gs':8,'A':9,'As':10,'B':11}; PN={}
for f in os.listdir(A):
    if f.endswith('.mp3') and os.path.getsize(A+'/'+f)>2000: a=np.frombuffer(subprocess.run([FF,'-v','error','-i',A+'/'+f,'-f','f32le','-ac','2','-ar',str(SR),'-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2).astype(float); e=np.abs(a).max(1); a=a[max(0,np.argmax(e>e.max()*.012)-60):]; PN[12*(int(f[-5])+1)+NM[f[:-5]]]=a/np.abs(a).max()
def pno(t,m,d=2,v=.5,pan=0): k=min(PN,key=lambda q:abs(q-m)); s=PN[k][:int(5*SR)]; q=np.arange(int(len(s)/2**((m-k)/12))-1)*2**((m-k)/12); s=np.stack([np.interp(q,np.arange(len(s)),s[:,c]) for c in(0,1)],1); y=np.arange(len(s))/SR; M.put(t,s*np.where(y>d,np.exp(-(y-d)/.3),1)[:,None],v,pan,.4)
# 雨一直下到日出
x=np.arange(M.N)/SR; M.dry+=bp(R.normal(0,1,(M.N,2)),1200,9000,1)*(np.interp(x,[0,.5,18,18.1,20.5,20.7,25.4,27.4],[0,.03,.03,.008,.008,.03,.03,0]))[:,None]
# 灯牌通电
for t in (.35,.42,.5,.58,1.15,1.22,1.33,1.45,2.4): k=int(.05*SR); M.put(t,np.sign(np.sin(2*np.pi*100*np.arange(k)/SR))*R.uniform(.3,1),.12,R.uniform(-.4,.4),.3)
n=int(3.4*SR); y=np.arange(n)/SR; M.put(.6,bp(np.sign(np.sin(2*np.pi*100*y)),300,2500,1)*.5,.03); pad(.5,[40,52,59,64],3.4,.3,1,700)
# 接单：手机提示音，字一个个出来
for i,m in enumerate((76,83,88)): syn(4.05+i*.09,m,.08,.3,900,8000,12,wet=.4)
for i in range(40): hat(4.3+i*.07,.06,.008)
P=[[40,59,64,67],[36,60,64,67],[43,59,62,67],[38,57,62,66]]
def arp(t0,bars,v,c1,full=1):
    for b in range(bars):
        c=P[(b)%4]; t=t0+b*2
        for i in range(16): syn(t+i*.125,[c[1],c[2],c[3],c[2]+12,c[3],c[1]+12,c[3],c[2]][i%8]+12,.08,v,500,c1*(1+.5*np.sin(b+i*.3)),14,pan=(-1)**i*.45,wet=.25)
        for i in range(16):
            if i%4: syn(t+i*.125,c[0],.09,v*2.1,130,700,9,.05)
arp(4,2,.12,1600)
# 上路
noise(7.0,1.0,300,6000,.25)
def drive(t0,bars,mel):
    for b in range(bars):
        t=t0+b*2; c=P[b%4]; pad(t,[c[0]+12]+c[1:],2,.8,.9,2200)
        for i in range(4): kick(t+i*B,.85); hat(t+i*B+.25,.18,.05); (snare(t+i*B,.42) if i%2 else None)
        for i in range(16): hat(t+i*.125,.05)
        for tok in mel[b%len(mel)].split(): pass
        u=t
        for tok in mel[b%len(mel)].split(): m,d=tok.split(':'); d=float(d)*B; (syn(u,int(m),d*.9,.34,1200,6000,3,.1,.1,.4) if m!='r' else None); u+=d
arp(8,5,.17,3800); drive(8,2,['83:1 79:.5 76:1 79:.5 83:1','84:1 83:.5 79:1.5 74:1']); drive(12,1,['r:1 88:.5 86:.5 83:1 79:1']); drive(14,2,['83:.5 84:.5 86:.5 88:.5 91:1 88:1','90:1 88:1 86:.5 88:.5 90:.5 93:.5'])
for t,p in ((8.9,-.9),(9.8,.9),(10.7,-.9),(11.5,.9),(13.2,-.6),(14.8,.9),(15.9,-.9),(17.0,.9)): k=int(.7*SR); y=np.arange(k)/SR; M.put(t,bp(R.normal(0,1,k),400,3000,1)*np.exp(-((y-.35)/.12)**2),.4,p,.3)
noise(16.0,2.0,400,9000,.3); [snare(17+i*.125,.12+.04*i) for i in range(8)]
# 腾空：只剩心跳和一个长音
M.put(18,drum(R,42,2.2,.8),1.,0,.8); pad(18,[52,64,71,78],2.3,1.0,.5,1400); pno(18.2,83,2,.42,.2); pno(19.0,90,2,.38,-.2); pno(19.7,88,1.5,.34,.2); [M.put(t,drum(R,46,.8,.1),.5) for t in (18.9,19.8)]
M.put(20.5,drum(R,60,.6,1.4),.8,0,.4); noise(20.5,.3,3000,400,.3)
# 屋顶
pad(20.7,[40,55,59,66],4.2,.35,.35,600); [pno(t,m,2,.32) for t,m in ((21.4,71),(22.4,67),(23.4,64),(24.0,66))]; noise(24.0,.98,300,8000,.1)
# 开箱：一束光，和弦一层层升上去
M.put(25,drum(R,45,2.5,.4),.7,0,.9); n=int(1.2*SR); [syn(25+i*.06,[55,59,62,67,71,74,79,83,86,91][i],.5,.16,900,9000,2,pan=(-1)**i*.5,wet=.8) for i in range(10)]
for i,(c,v) in enumerate(((([43,55,62,67,71]),1.5),([48,55,64,67,74],1.6),([50,57,62,66,69],1.5))): pad(25+i*2,c,2.05,v*.8,v,2600-i*500)
for t,m in ((25.6,74),(26.1,79),(26.6,83),(27.1,86),(28.1,83),(28.6,79),(29.1,81),(29.6,78),(30.1,74)): pno(t,m,2.2,.46,.15)
# 天亮以后
for i,c in enumerate(([43,59,62,67],[48,60,64,67],[43,59,62,67])): t=31+i*2; pad(t,c,2.05,.45,.4,900); [pno(t+k*B,[c[0],c[1],c[2],c[3]][k],1.4,.3,-.2) for k in range(4)]
for t,m in ((31.5,83),(32.5,86),(33,84),(34,79),(35,81),(35.5,83)): pno(t,m,2,.44,.15)
[pno(37.0+i*.05,m,1,.3) for i,m in enumerate((43,55,62,67,71,79))]
for i in range(9): u=R.uniform(31.3,37); k=int(.09*SR); y=np.arange(k)/SR; [M.put(u+j*.13,np.sin(2*np.pi*(3600+R.uniform(-500,900)+2600*y*np.sin(60*y))*y)*np.sin(np.pi*y/.09),.045,R.uniform(-.8,.8),.5) for j in range(R.integers(1,4))]
M.out(H+'/out/music.wav',room=1.3,tone=6000,fade=.6,drive=1.1,gain=.92,comp=.2)
