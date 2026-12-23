# 《夜班员》：144 拍，F 大调，左手一下一下跨着弹，右手和小号抢；呼噜也算一件乐器。原创旋律
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); from snd import *
B=60/144; D=40; M=Mix(D,1930); R=M.rng; A=os.path.join(H,'..','samples','piano')
NM={'C':0,'Cs':1,'D':2,'Ds':3,'E':4,'F':5,'Fs':6,'G':7,'Gs':8,'A':9,'As':10,'B':11}; PN={}
for f in os.listdir(A):
    if f.endswith('.mp3') and os.path.getsize(A+'/'+f)>2000:
        a=np.frombuffer(subprocess.run([FF,'-v','error','-i',A+'/'+f,'-f','f32le','-ac','2','-ar',str(SR),'-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2).astype(float); e=np.abs(a).max(1); a=a[max(0,np.argmax(e>e.max()*.012)-60):]; PN[12*(int(f[-5])+1)+NM[f[:-5]]]=a/np.abs(a).max()
def pno(b,m,d=.8,v=.5,pan=0):
    k=min(PN,key=lambda q:abs(q-m)); s=PN[k][:int(3*SR)]
    r=2**((m-k)/12+R.normal(0,.05)/12); q=np.arange(int(len(s)/r)-1)*r; s=np.stack([np.interp(q,np.arange(len(s)),s[:,c]) for c in(0,1)],1); t=np.arange(len(s))/SR; L=d*B
    M.put(b*B+R.normal(0,.004),s*np.where(t>L,np.exp(-(t-L)/.07),1)[:,None],v,pan,.22)
def horn(b,m,d,v=.4,gl=0,wah=1):           # 塞着弱音器的小号
    L=d*B; n=int((L+.08)*SR); t=np.arange(n)/SR; f=hz(m+gl*np.exp(-t/.05)+.18*np.sin(2*np.pi*6*t)*np.clip((t-.12)/.15,0,1)); ph=2*np.pi*np.cumsum(f)/SR; s=sum(np.sin(h*ph)/h**.75 for h in range(1,16)); w=1200+1500*wah*np.clip(np.sin(np.pi*np.clip(t/L,0,1)),0,1)
    lo=bp(s,500,1500,1); hi=bp(s,1400,3600,1); k=(w-1200)/1500; s=(lo*(1-k*.6)+hi*(.5+k)); M.put(b*B,s*np.clip(t/.018,0,1)*np.where(t>L,np.exp(-(t-L)/.02),1),v*.16,.25,.25)
def tuba(b,m,d=.55,v=.5): n=int(d*B*SR*1.6); t=np.arange(n)/SR; f=hz(m); s=np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)+.25*np.sin(6*np.pi*f*t); M.put(b*B,s*np.clip(t/.012,0,1)*np.exp(-np.clip(t-d*B*.6,0,9)/.04),v*.3,-.25,.15)
def wood(b,f=900,v=.3,pan=0): n=int(.09*SR); t=np.arange(n)/SR; M.put(b*B,(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.7*t))*np.exp(-t/.018),v,pan,.2)
def brush(b,v=.2): n=int(.16*SR); t=np.arange(n)/SR; M.put(b*B,bp(R.normal(0,1,n),2500,9000,1)*np.exp(-t/.04),v,.1,.1)
def kick(b,v=.4): M.put(b*B,drum(R,58,.35,.5),v,0,.08)
def cym(b,v=.3,d=1.2): n=int(d*SR); t=np.arange(n)/SR; M.put(b*B,bp(R.normal(0,1,n),4500,14000,1)*np.exp(-t/(d*.25)),v,0,.2)
def snore(b,v=.5):                         # 两拍吸气，两拍呼气带一点哨音
    n=int(2*B*SR); t=np.arange(n)/SR; e=np.sin(np.pi*t/(2*B))**1.5; rat=.5+.5*np.sign(np.sin(2*np.pi*(27+4*t)*t)); s=lp(R.normal(0,1,n),700,2)*rat*e; M.put(b*B,s,v*.9,0,.15)
    f=np.interp(t,[0,.3,2*B],[700,980,620]); M.put((b+2)*B,np.sin(2*np.pi*np.cumsum(f)/SR)*e*.12+bp(R.normal(0,1,n),500,2200,1)*e*.18,v,0,.25)
def slide(b,d,a,c,v=.15): n=int(d*B*SR); t=np.linspace(0,1,n); f=a*(c/a)**(t**1.2); M.put(b*B,np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t)**.5,v,0,.25)
CH={'F':(41,48,[57,60,65]),'F7':(41,48,[57,60,63]),'Bb':(46,41,[58,62,65]),'Bo':(47,41,[59,62,65]),'C7':(36,43,[58,60,64]),'D7':(38,45,[60,62,66]),'G7':(43,38,[59,62,65]),'Fc':(48,41,[57,60,65])}
def stride(bar,ch,v=.5):
    p=[ch,ch] if isinstance(ch,str) else ch
    for i in range(4): c=CH[p[i//2]]; b=bar*4+i; (pno(b,c[0 if p[0]!=p[1] or i==0 else 1],.7,v,-.2),pno(b,c[0 if p[0]!=p[1] or i==0 else 1]-12 if c[0]>40 else c[0],.7,v*.6,-.2)) if i%2==0 else [pno(b,m,.35,v*.5,-.1) for m in c[2]]
def mel(bar,txt,f,**k):
    b=bar*4
    for tok in txt.split():
        m,d=tok.split(':'); d=float(d); sw=.12 if abs(b%1-.5)<.01 else 0
        if m!='r': f(b+sw,int(m),d*.9,**k)
        b+=d
# 片头：锣一声，八音盒似的钢琴引子
cym(0,.35,2.5); mel(0,'72:.5 74:.5 75:.5 76:.5 77:1 r:1  81:.5 77:.5 74:.5 72:.5 69:1 r:1  67:.5 69:.5 70:.5 71:.5 72:1 60:1',pno,v=.42); [pno(b,m,.8,.3) for b,m in((2,41),(4,46),(6,41),(8,43),(10,36))]
# 3–4 机器哐当哐当，催眠；头一点一点
for i in range(16): b=12+i; wood(b,520 if i%2 else 380,.13,-.4); (brush(b+.5,.05)); 
for i in range(8): pno(12+i*2,[53,48][i%2],1.6,.26); pno(13+i*2,[57,58][i%2],.6,.16); pno(13+i*2,60,.6,.16)
mel(3,'69:2 67:1 65:1 62:2 60:2 57:3 r:1',pno,v=.3); slide(18.2,1.4,900,260,.12); M.put(18.6*B,drum(R,70,.4,.8),.5,0,.2)
# 5–6 呼噜当节拍器，眼睛一双一双睁开
for b in (20,24): snore(b,.6)
for b,m in ((22,84),(23,88),(24.5,81),(25.5,79)): wood(b,1300+80*(m-79),.22,(m-82)*.1); pno(b,m,.4,.3)
for b,m in ((24,41),(25,44),(26,47),(26.5,48),(27,50),(27.5,52)): tuba(b,m,.5,.5)
brush(26,.15); brush(26.5,.15); brush(27,.2); brush(27.25,.2); brush(27.5,.25); brush(27.75,.3)
# 7–10 下班舞会；11–14 俯拍万花筒，全体齐奏
PR=['F','D7','G7','C7',('F','F7'),('Bb','Bo'),('Fc','D7'),('G7','C7')]
ME=['72:.5 r:.5 72:.5 74:.5 77:1 74:.5 72:.5','78:.5 r:.5 78:.5 81:.5 86:1 81:1','83:.5 81:.5 79:.5 77:.5 74:.5 r:.5 71:.5 74:.5','76:1 79:.5 82:.5 84:1 r:1',
    '84:.5 81:.5 77:.5 81:.5 84:.5 r:.5 87:1','86:.5 82:.5 77:.5 82:.5 86:.5 r:.5 83:1','84:.5 81:.5 77:.5 72:.5 78:.5 81:.5 84:.5 86:.5','83:.5 79:.5 77:.5 74:.5 76:.5 79:.5 82:.5 84:.5']
for i in range(8):
    b=(7+i)*4; big=i>=4; stride(7+i,PR[i],.62 if not big else .7); mel(7+i,ME[i],pno,v=.55,pan=.15); mel(7+i,ME[i],lambda b,m,d,**k:pno(b,m-12,d,.32,.1)); mel(7+i,ME[i],lambda b,m,d,**k:horn(b,m-12,d,.42 if big else .34,-1 if d>=.9 else 0)) if i%2==0 or big else None
    for k in range(4): kick(b+k,.36 if k%2==0 else .2); brush(b+k,.12 if k%2==0 else .3); brush(b+k+.62,.12); (wood(b+k+.62,1500,.12,.5) if big else None)
    c=CH[PR[i] if isinstance(PR[i],str) else PR[i][0]]; tuba(b,c[0],.6,.6); tuba(b+2,(CH[PR[i][1]][0] if not isinstance(PR[i],str) else c[1]),.6,.55); snore(b,.24)
    if big: cym(b,.32,1.2); [pno(b+k*.5,[89,93,96,93][k%4],.3,.2,.4) for k in range(8)]
cym(44,.5,2)
# 15 汽笛：什么都停；16 逃回原位
n=int(3.4*B*SR); t=np.arange(n)/SR; w=sum(np.sign(np.sin(2*np.pi*f*(1-.12*np.exp(-t/.08))*t))*.3+np.sin(2*np.pi*f*t) for f in(392,466,587,740)); w=bp(w,350,3000,1)+bp(R.normal(0,1,n),1500,8000,1)*.7; M.put(60*B,w*np.clip(t/.03,0,1)*np.interp(t,[0,2.6*B,3.4*B],[1,1,0]),.14,0,.5)
for i in range(16): b=64+i*.25; pno(b,[65,68,71,74,77,80,83,86,89,86,83,80,77,74,71,68][i],.22,.5,-.6+i*.08); wood(b,700+60*(i%5),.2,.6-i*.08); brush(b,.16)
M.put(67.7*B,drum(R,60,.5,1.4),.7,0,.25); cym(67.7,.3,.5)
# 17–19 他醒了：左看，右看，汗一滴
slide(68,.8,300,900,.12); [pno(70.9,m,.3,.3) for m in(53,59)]; [pno(72.8,m,.3,.3) for m in(56,62)]
for i in range(9): wood(69+i,1900 if i%2 else 1600,.07)
slide(74.2,1.2,1500,700,.06); wood(76.4,2300,.2,.4); wood(76.9,2300,.2,.4); [pno(78+i*.5,m,.4,.3) for i,m in enumerate((72,69,65))]
# 20–23 其实没睡着：同一条旋律，慢半拍，轻
mel(20,'72:1 74:1 77:2 74:1 72:1 69:2',pno,v=.36); [pno(80+i*2,m,1.8,.26) for i,m in enumerate((53,50,55,48))]; [pno(81+i*2,m,.8,.15) for i in range(4) for m in ([57,60],[60,66],[59,65],[58,64])[i]]
snore(85.8,.3); pno(88.8,96,.5,.3,.3); pno(89.1,101,.8,.3,.3)
for i,(p,m) in enumerate(zip([('F','F7'),('Bb','Bo')],ME[4:6])): stride(22+i,p,.34) if i<1 else None
mel(22,'84:.5 81:.5 77:.5 81:.5 84:1 r:1',pno,v=.38,pan=.2); [tuba(90+i,m,.5,.3) for i,m in enumerate((41,43,45,46))]; [brush(88+i+.5,.1) for i in range(6)]
[pno(93.0,m,3,.36) for m in(41,53,57,60,65)]; pno(93.5,77,2,.34); wood(94.5,1000,.2)
# 老唱片：窄一点，带沙沙声
m=bp(M.dry,110,6800,1); M.dry=m; cr=R.normal(0,1,(M.N,2))*(R.random((M.N,1))>.99985); M.dry+=bp(cr,800,6000,1)*.9+bp(R.normal(0,1,(M.N,2)),1500,7000,1)*.0035
M.out(H+'/out/music.wav',room=.7,tone=3500,fade=.4,drive=1.3)
