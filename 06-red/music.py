# 《歇会儿》：铁砧、大鼓、低铜管，一刀切一个构图；卡住以后全空；鸟叫；口哨和拨弦的三拍子小调。原创
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); from snd import *
D=39; M=Mix(D,1922); R=M.rng; CUTS=[4,5.5,7,8,9.5,10.5,12,13.25]; T=dict(mach=14,clunk=17,fall=18.2,look=21.5,build=25,park=30)
def anvil(t,f=1,v=.3,pan=0): n=int(1.1*SR); x=np.arange(n)/SR; M.put(t,sum(a*np.sin(2*np.pi*q*f*x)*np.exp(-x/d) for q,a,d in((980,.6,.16),(1610,.5,.22),(2735,.4,.14),(3920,.3,.1),(5480,.2,.06)))+R.normal(0,.5,n)*np.exp(-x/.004),v,pan,.35)
def boom(t,v=.8,f=52): M.put(t,drum(R,f,.9,.8),v,0,.3)
def sn(t,v=.3): n=int(.18*SR); x=np.arange(n)/SR; M.put(t,bp(R.normal(0,1,n),1500,7000,1)*np.exp(-x/.045)+np.sin(2*np.pi*210*x)*np.exp(-x/.03)*.5,v,.1,.15)
def brass(t,m,d,v=.4,pan=0): n=int((d+.1)*SR); x=np.arange(n)/SR; f=hz(m)*(1-.02*np.exp(-x/.03)); ph=2*np.pi*np.cumsum(f)/SR; b=np.clip(x/.05,0,1)*np.exp(-x*.6); s=sum(np.sin(h*ph)/h*np.minimum(1,b*1.6)**(h*.35) for h in range(1,14)); M.put(t,s*np.clip(x/.012,0,1)*np.where(x>d,np.exp(-(x-d)/.03),1),v*.3,pan,.35)
def steam(t,d=.35,v=.25,pan=0): n=int(d*SR); x=np.linspace(0,1,n); M.put(t,bp(R.normal(0,1,n),2500,11000,1)*(1-x)**1.5*np.clip(x*30,0,1),v,pan,.2)
def wood(t,f=700,v=.25,pan=0): n=int(.1*SR); x=np.arange(n)/SR; M.put(t,(np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.6*x))*np.exp(-x/.02)+R.normal(0,.3,n)*np.exp(-x/.003),v,pan,.2)
# 片头：一条杠一锤子
for t,m in ((.15,38),(.5,38),(.8,45),(1.5,41),(2.0,38)): boom(t,.7); anvil(t,.7,.22); brass(t,m,.22,.5); brass(t,m+12,.22,.35)
[wood(.0+i*.25,1100 if i%4==0 else 800,.12,.4) for i in range(16)]; [sn(3+i*.125,.08+.03*i) for i in range(8)]
# 工厂：越来越密
for i in range(40):
    t=4+i*.25
    if t<14: (boom(t,.62) if i%2==0 else None); anvil(t,1 if i%4==2 else 1.26,.16 if i%2 else .1,(-1)**i*.5); wood(t+.125,900+200*(i%3),.13,-.3); (sn(t,.26) if i%4==2 else None)
OS=[38,38,41,38,44,43,41,36]
for i in range(40): brass(4+i*.25,OS[(i//2)%8]-(12 if i%4==0 else 0),.13,.34,-.2)
for i,t in enumerate(CUTS): boom(t,.9,44); steam(t,.4,.3,(-1)**i*.6); [brass(t,m,.42,.42,.15) for m in [(50,57,62),(50,56,62),(53,57,65),(51,57,63),(50,56,65),(55,58,64),(53,59,65),(56,62,68)][i]]
for i in range(4): anvil(10.5+i*.16,1.5+i*.12,.3,-.6+i*.4); 
for t in (5.5,6.0,6.5): anvil(t,.6,.42,-.4)
# 机器全开：加速
t=14.; dt=.25
while t<17-.03: boom(t,.75); anvil(t,1.1,.2,.5); wood(t+dt/2,1200,.2,-.5); brass(t,38+int((t-14)*3),dt*.6,.4); brass(t+dt/2,50+int((t-14)*3),dt*.4,.26); sn(t+dt/2,.2); t+=dt; dt=max(.09,dt*.945)
n=int(3*SR); x=np.arange(n)/SR; M.put(14,bp(np.sign(np.sin(2*np.pi*np.cumsum(60+90*(x/3)**2)/SR)),200,3000,1)*(x/3)**1.5,.16,0,.2)
# 卡
anvil(17,.45,.7); boom(17,1.2,40); k=int(1.0*SR); y=np.arange(k)/SR; M.put(17.02,bp(np.sign(np.sin(2*np.pi*np.cumsum(500*np.exp(-y*3)+70)/SR)),300,5000,1)*np.exp(-y*4)*(1+.6*np.sin(2*np.pi*31*y)),.22,.2,.6); steam(17.3,.9,.16)
[wood(17.55+i*.17,400-i*30,.12) for i in range(3)]
# 掉一地
for i in range(23): f0=18.2+(lambda q:q-np.floor(q))(np.sin((i+3)*127.1+311.7)*43758.5453)*1.1; tt=f0+.55+.1*R.random(); q=.5+R.random(); (anvil(tt,.6*q,.22,R.uniform(-.7,.7)) if i%3 else boom(tt,.5,70)); wood(tt+.34,500*q,.16,R.uniform(-.7,.7)); wood(tt+.5,560*q,.07)
[wood(20.6+i*.135,240,.16,-.6+i*.08) for i in range(6)]
# 安静。鸟
def bird(t,v=.12,pan=0,k=1): n=int(.11*SR); y=np.arange(n)/SR; [M.put(t+j*.14,np.sin(2*np.pi*np.cumsum(3300*k+900*np.sin(2*np.pi*9*y+j)+4000*y)/SR)*np.sin(np.pi*y/.11),v,pan,.9) for j in range(3)]
for t,p,k in ((21.9,.6,1),(22.7,-.5,1.2),(23.6,.7,1),(24.3,-.2,.9),(27,.6,1.1),(29.2,-.7,1),(31.7,.6,1.2),(33.4,-.5,1),(35.4,.7,1.1),(37.3,-.3,1)): bird(t,.1,p,k)
# 拼起来：一块一声，木头和拨弦，音往上走
SC=[50,54,57,62,66,69,74,78,81]
for i in range(24): t=25+(i*7%24)*.125+.95; wood(t,520+40*(i%7),.2,R.uniform(-.6,.6)); M.put(t,pluck(R,SC[i%9],1.6,.5),.26,R.uniform(-.5,.5),.3)
# 公园：D 大调，口哨
B=.5; C=[[38,57,62,66],[43,59,62,67],[45,57,61,64],[38,57,62,66],[43,59,62,67],[45,57,61,67]]
for b in range(5):
    t=30.2+b*3*B; c=C[b]; M.put(t,pluck(R,c[0],2,.35),.5,-.2,.25); [M.put(t+k*B,pluck(R,m,1.1,.45),.2,.3,.25) for k in(1,2) for m in c[1:]]
def wh(t,m,d,sl=0): n=int((d+.1)*SR); y=np.arange(n)/SR; f=hz(m+sl*np.exp(-y/.05)+.18*np.sin(2*np.pi*5.5*y)*np.clip((y-.15)/.2,0,1)); M.put(t,(np.sin(2*np.pi*np.cumsum(f)/SR)+bp(R.normal(0,1,n),1000,5000,1)*.05)*np.clip(y/.03,0,1)*np.where(y>d,np.exp(-(y-d)/.03),1),.2,.1,.5)
u=30.2
for m,d in ((78,1),(81,.5),(78,.5),(74,1),(79,1.5),(83,.5),(79,1),(76,1),(81,.5),(79,.5),(76,1),(78,2),(74,1),(79,1),(78,.5),(76,.5),(74,1)): wh(u,m,d*B*.93,-1 if d>=1 else 0); u+=d*B
[M.put(37.8+i*.05,pluck(R,m,1.2,.4),.3,(i-2)*.2,.4) for i,m in enumerate((38,50,57,62,66,74))]
M.out(H+'/out/music.wav',room=1.2,tone=5000,fade=.5,drive=1.2,gain=.9,comp=.3)
