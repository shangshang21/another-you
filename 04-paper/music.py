# 《守塔人》：八音盒、软弦、一头鲸。降 E 大调，三拍，一小节 2.4 秒。原创
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); from snd import *
D=40; M=Mix(D,7702); R=M.rng; T=dict(sea=4.4,rail=12.4,eye=17.6,whale=21.6,spout=26.0,sleep=30.6)
def box(t,m,v=.5,pan=0,wet=.5):
    x=np.arange(int(3*SR))/SR; f=hz(m); s=sum(a*np.exp(-x/d)*np.sin(2*np.pi*f*r*x) for r,a,d in((1,1,1.1),(2,.18,.7),(3.93,.3,.35),(6.9,.1,.15)) if f*r<16000); s[:120]*=np.linspace(0,1,120); M.put(t,s,v*.3,pan,wet)
def pad(t,ms,d,v0,v1,br=1800):
    L=d+1.8; n=int(L*SR); x=np.arange(n)/SR; o=np.zeros((n,2))
    for m in ms:
        for j in range(6):
            p=R.uniform(-.8,.8); ph=np.cumsum(hz(m+R.normal(0,.045)+.06*np.sin(2*np.pi*R.uniform(4,5.5)*x+R.random()*6)))/SR+R.random(); s=sum(np.sin(2*np.pi*ph*h)/h**1.5 for h in range(1,8)); o+=s[:,None]*np.array([1-p*.6,1+p*.6])
    e=np.clip(x/min(1.4,d*.45),0,1)**1.5*np.where(x>d,np.exp(-(x-d)/.55),1)*np.interp(x,[0,d],[v0,v1]); M.put(t,bp(o,90,br,1)*e[:,None],.022,0,.5)
def song(t,pts,d,v=.5,pan=0):               # 鲸：慢慢滑的一声，带一点喉音
    n=int(d*SR); x=np.arange(n)/SR; m=np.interp(x/d,*zip(*pts)); k=int(.12*SR); m=np.convolve(np.pad(m,(k,k),'edge'),np.ones(2*k+1)/(2*k+1),'valid')[:n]; m=m+.12*np.sin(2*np.pi*5.2*x); ph=np.cumsum(hz(m))/SR; s=np.sin(2*np.pi*ph)+.45*np.sin(4*np.pi*ph)+.2*np.sin(6*np.pi*ph)+.12*np.sin(2*np.pi*ph*1.5); M.put(t,s*np.sin(np.pi*x/d)**.7*(1+.12*np.sin(2*np.pi*13*x)),v*.32,pan,1.3)
def paper(t,d=.5,v=.2,pan=0): n=int(d*SR); x=np.arange(n)/SR; e=np.sin(np.pi*x/d)**1.5*np.repeat(R.uniform(.3,1,n//400+1),400)[:n]; M.put(t,bp(R.normal(0,1,n),1200,8000,1)*e,v,pan,.15)
# 片头：一层一层纸翻开
for i in range(6): paper(.1+i*.22,.45,.16,(-1)**i*.5)
for i,m in enumerate((75,79,82,87)): box(1.0+i*.28,m,.4,-.3+i*.2)
paper(3.5,1.0,.22); pad(.3,[51,58,63],3.6,.5,.8)
# 海上的灯：八音盒三拍子
B=.8; t0=4.8; CH=[[39,58,63,67],[44,60,63,68],[46,58,62,65],[36,55,60,63]]; ME=['79:1 82:1 87:1','84:2 80:1','82:1 77:1 74:1','75:3']
def waltz(t0,bars,v=1.,low=1):
    for i in range(bars):
        c=CH[i%4]; t=t0+i*3*B; u=t; pad(t,[c[0]+(12 if low else 0)]+c[1:],3*B,.55*v,.6*v)
        for tok in ME[i%4].split(): m,d=tok.split(':'); box(u,int(m),.5*v,.15); box(u,int(m)-12,.16*v,-.1); u+=float(d)*B
        for k,m in ((1,c[2]),(2,c[3])): box(t+k*B,m+12 if m<64 else m,.17*v,-.35)
waltz(t0,3)
# 栏杆边：旋律少了一个音，又少一个（星星一颗颗灭）；底下有东西过来
for i,m in enumerate((79,82,87,84,80,82,77,74)): 
    if i in(5,7): continue
    box(12.8+i*.62,m,.42*(1-i*.07),.2-(i%3)*.2)
pad(14.0,[27,39],7.4,.2,1.5,500); n=int(7.5*SR); x=np.arange(n)/SR; M.put(13.9,lp(R.normal(0,1,(n,2)),110,2)*(np.sin(np.pi*np.clip(x/7.5,0,1))**1.3)[:,None],1.1,0,.2)
song(17.0,[(0,39),(.4,43),(1,38)],2.4,.45,-.3)
# 眼睛睁开
paper(T['eye']+.45,.9,.3); 
for i,m in enumerate((63,70,75,79,82,87,91)): box(T['eye']+.6+i*.09,m,.34,-.5+i*.16,.9)
pad(T['eye']+.6,[51,58,63,67,70],3.4,.5,1.1,2600); box(T['eye']+2.4,99,.14); 
# 整头鲸：大一点的和声，鲸在唱
for i,(c,v) in enumerate(zip([[39,51,58,63,67],[44,51,60,63,68],[41,53,60,63,68],[46,53,58,62,65]],(1.5,1.55,1.5,1.7))): pad(21.6+i*2.25,c,2.25,v,v*1.05,3000)
song(21.9,[(0,51),(.25,63),(.7,62),(1,58)],3.4,.42,-.35); song(25.9,[(0,55),(.2,67),(.55,70),(1,63)],4.0,.42,.3)
for i,(t,m) in enumerate([(23.2,82),(23.9,87),(24.6,86),(25.3,82)]): box(t,m,.5)
n=int(1.6*SR); x=np.arange(n)/SR; M.put(25.75,bp(R.normal(0,1,n),500,5000,1)*np.exp(-((x-.4)/.3)**2),.5,-.3,.5)
for i in range(26): box(T['spout']+.1+i*.075,[75,79,82,87,91,94,99][(i*3)%7],.26*(1-i*.02),R.uniform(-.8,.8),.8)
# 睡着：回到八音盒，轻
B=.86; waltz(31.0,3,.85); song(33.4,[(0,46),(.5,51),(1,46)],3.4,.3,.2)
box(32.8,99,.24,.3); box(32.95,94,.18,.3)
pad(38.0,[51,58,63,67],1.2,.6,.4); box(38.75,87,.36); box(38.95,91,.26)
M.out(H+'/out/music.wav',room=2.1,tone=4200,fade=.8,drive=1.0,gain=.95,comp=.35)
