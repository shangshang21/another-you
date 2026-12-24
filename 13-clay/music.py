# 《黏土人》：120 拍。快门当军鼓，捏黏土当大鼓，拨弦一条小调；半夜走音，睡着了全停，自己动起来才开花。原创旋律
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); from snd import *
D=49; M=Mix(D,24); R=M.rng; X=lambda d:np.arange(int(d*SR))/SR
def shut(t,v=.5,pan=0):                                    # 快门：啪—嗒，两下
    for dt,f,g in((0,2300,1),(.055,1500,.7)): x=X(.07); M.put(t+dt,(bp(R.normal(0,1,len(x)),f*.6,f*3.2,1)*np.exp(-x/.008)+np.sin(2*np.pi*f*.33*x)*np.exp(-x/.012)*.5)*g,v,pan,.12)
def squish(t,v=.5,k=1.,pan=0):                             # 噗叽：湿湿的一团，音高往下掉再弹一下
    x=X(.20); e=np.clip(x/.008,0,1)*np.exp(-x/.045); f=(420*np.exp(-x/.05)+130)*k; w=lp(R.normal(0,1,len(x)),1300*k,2)*(.6+.4*np.sign(np.sin(2*np.pi*(38+90*x)*x))); M.put(t,(w*1.6+np.sin(2*np.pi*np.cumsum(f)/SR)*.9)*e,v,pan,.10); y=X(.05); M.put(t+.075,np.sin(2*np.pi*np.cumsum(300*k+5200*y)/SR)*np.sin(np.pi*y/.05)*.5,v*.55,pan,.1)
def tok(t,f=900,v=.2,pan=0,d=.02): x=X(.12); M.put(t,(np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.71*x))*np.exp(-x/d),v,pan,.2)
def pop(t,v=.3,k=1.,pan=0): x=X(.09); M.put(t,np.sin(2*np.pi*np.cumsum((260+1500*np.clip(x/.03,0,1)**2)*k)/SR)*np.exp(-x/.02),v,pan,.15)
def thud(t,v=1.,f=44): M.put(t,drum(R,f,1.2,1.2),v,0,.35); x=X(.3); M.put(t,lp(R.normal(0,1,len(x)),420,2)*np.exp(-x/.06),v*.9,0,.2)
def bell(t,m,v=.12,pan=0,d=1.4): x=X(d); f=hz(m); M.put(t,(np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*f*3.01*x)*np.exp(-x/.12)+.12*np.sin(2*np.pi*f*6.2*x)*np.exp(-x/.04))*np.exp(-x/(d*.28)),v,pan,.55)
def pl(t,m,v=.4,d=1.8,b=.42,pan=0,bend=0): M.put(t+R.normal(0,.003),pluck(R,m,d,b,bend),v,pan,.30)
def bass(t,m,v=.42,d=.7): x=X(d); f=hz(m); M.put(t,pluck(R,m,d,.15)*.8+np.sin(2*np.pi*f*x)[:int(d*SR)]*np.exp(-x/.18)*.7,v,-.05,.12)
def swish(t,d,v=.12,a=900,b=5200,pan=0): x=X(d); u=x/d; n=R.normal(0,1,len(x)); y=bp(n,a,b,1)*np.sin(np.pi*u**.7)**1.6; M.put(t,y,v,pan,.25)
def pad(t,ms,d,v=.05): 
    x=X(d+.6); e=np.clip(x/.35,0,1)*np.clip((d+.6-x)/.6,0,1)
    for i,m in enumerate(ms): f=hz(m)*(1+.0015*np.sin(2*np.pi*5*x+i)); ph=2*np.pi*np.cumsum(f)/SR; M.put(t,lp(sum(np.sin(h*ph+i)/h for h in range(1,9)),1700,2)*e,v,(i-1.5)*.35,.5)
TUNE='76:1 72:.5 69:.5 71:1 72:1 74:1 71:.5 67:.5 69:2 72:1 76:.5 81:.5 79:1 76:1 74:.5 76:.5 74:.5 71:.5 72:2'
def tune(t0,f,B=.5,a=0,b=99,tr=0,warp=None):
    u=0
    for k in TUNE.split():
        m,d=k.split(':'); d=float(d)
        if a<=u<b: f(t0+(u-a)*B,int(m)+tr,d*B)
        u+=d
CH=[(45,[57,60,64]),(43,[55,59,62]),(41,[57,60,65]),(43,[55,59,65])]
# 1 捏：一拍一下，每贴一片头发拨一根弦
for t,k in((.42,1),(.75,1.25),(1.0,.8)): squish(t,.62,k)
for i in range(12): t=1.333+i/12; (squish(t,.24,1.5+.1*(i%3),(-1)**i*.35) if i%2==0 else None); pl(t,[57,60,64,69,72,76,69,72,76,81,76,84][i],.20,.9,.55,(-1)**i*.3)
for i in range(8): tok(.5+i*.0833,1500+90*i,.10,-.4+i*.1)
for i in range(7): tok(2.+i*.0833,1700+90*i,.10,-.4+i*.1)
tok(2.5,2600,.22); tok(2.75,3100,.26); pl(2.75,88,.2,1.); squish(3.0,.4,1.5); squish(3.25,.45,1.1); pop(3.42,.3); pop(3.75,.34,1.3); [pl(3.5+i*.125,m,.24,1.2,.5) for i,m in enumerate((69,72,76,81))]
# 2 挪：快门当军鼓
for i in range(4): t=4+i*.5; squish(t+.08,.42,1+.1*i,.25); shut(t+.333,.55,-.1); bass(t,[45,40,45,43][i],.5); pl(t+.25,[64,60,64,59][i],.18)
for i in range(2): t=6+i*.5; squish(t+.08,.36,1.2,.2); shut(t+.333,.62); bass(t,[45,40][i],.5); pl(t+.25,64,.18)
for i in range(3): t=7+i/3; squish(t+.05,.34,1.3,.2); shut(t+.1667,.62); bass(t,[45,47,48][i],.45)
for i in range(6): tok(7+i/6,700+60*i,.10,.3)
# 3–4 旋律第一遍：拨弦，一拍一脚
def comp(t0,bars,v=.17,det=0,dr=1):
    for i in range(bars):
        lo,c=CH[i%4]; t=t0+i*2
        for k in range(4): bass(t+k*.5,lo-(12 if 0 else 0)+(7 if k%2 and lo<45 else -5 if k%2 else 0)+det,.38); [pl(t+k*.5+.25,m+det,v*.8,.5,.35,.3) for m in c]
        if dr: [tok(t+k*.5+.25,2400,.05,.4) for k in range(4)]
tune(8,lambda t,m,d:(pl(t,m,.46,1.6,.5,-.1),bell(t,m+12,.035,.3)),a=0,b=8); comp(8,2)
for i in range(16): (shut(8+i*.125+.06,.10,.4) if i%2 else tok(8+i*.125,420+60*(i%4==0),.09,-.3))
squish(10.42,.35,1.4,.2)
tune(12-1.25,lambda t,m,d:pl(t,m,.36,1.2,.5,-.1) if t<12.4 else None,a=8,b=12)
for i in range(3): t=10.75+i*.4375; squish(t+.25,.36,1.3); squish(t+.4375,.42,.95+.2*i); pop(t+.44,.18,[.8,.6,1.4][i])
# 5 半夜：走音、拖拍；座钟滴答
for i in range(9): tok(12.5+i*.5,[2100,1700][i%2],.09,-.5,.012)
def drunk(t,m,d): k=(t-12.6)/5; pl(t+R.uniform(0,.05)*k*2,m+(-.35*k if R.random()<.6 else -1*(k>.35)),.36,1.8,.38-.1*k,-.1,-.5*k)
tune(12.6,drunk,B=.62,a=0,b=7.6); [bass(12.6+i*1.24,[45,43,41,40][i]-.2*i,.34,1.1) for i in range(4)]
squish(12.75,.4,1.); pop(12.92,.36,.8); squish(13.33,.5,.8); pop(13.5,.2,.5)
squish(14.17,.4,1.2); squish(14.5,.5,.9); pop(14.67,.32,1.6); pop(15.17,.16,.5)
for i in range(6): t=16.167+i*.3333; (tok(t,190,.34,.1,.045),squish(t+.03,.20,.7)); 
# 6 倒
[pl(17.6+i*.45+i*i*.05,m,.30-.05*i,2.2,.25,0,-1.2) for i,m in enumerate((69,67,64))]; swish(18.35,.25,.10,300,1800); tok(18.5,160,.4,.2,.05)
swish(18.72,.28,.26,200,1500); thud(19.0,1.5,40); thud(19.04,.8,62); [tok(19.12+i*.05,500+R.uniform(-150,500),.20,R.uniform(-.7,.7)) for i in range(9)]; [tok(19.35+i*.06,1500-90*i,.08,.5) for i in range(5)]
x=X(25-19.2); M.put(19.2,(np.sin(2*np.pi*100*x)+.5*np.sin(2*np.pi*200*x)+.35*np.sin(2*np.pi*300*x)+.2*np.sin(2*np.pi*500*x))*(1+.12*np.sin(2*np.pi*1.7*x))*np.clip(x/.6,0,1)*np.clip((5.8-x)/.8,0,1),.030,-.45,.15)   # 灯嗡嗡
for i in range(3):                                         # 大块头的呼吸
    t=19.5+i*1.75; y=X(1.5); M.put(t,lp(R.normal(0,1,len(y)),520,2)*np.sin(np.pi*y/1.5)**2,.17,.5,.35)
tok(20.17,3300,.34,.0,.03); [tok(20.62+[0,.13,.21,.26][i],3600-120*i,.20-.04*i,.2,.02) for i in range(4)]; swish(20.3,.45,.07,1500,7000); M.put(20.76,lp(R.normal(0,1,int(.25*SR)),600,2)*np.exp(-X(.25)/.06),.5,0,.3); pop(20.8,.14,.5)
# 7 愣：几乎没声音
pop(22.0,.20,.9,-.3); pop(22.5,.20,1.1,.3); tok(22.75,1900,.10); tok(22.92,1500,.10)
swish(23.05,.12,.08); x=X(.22); M.put(23.17,np.sin(2*np.pi*np.cumsum(240+900*(x/.22)**2)/SR)*np.sin(np.pi*x/.22)*.5+lp(R.normal(0,1,len(x)),1500,2)*(x/.22),.36,0,.15); squish(23.5,.6,1.)
pop(24.0,.36,.7); [tok(24.17+i*.055,620+90*i,.20,.2) for i in range(5)]; squish(24.5,.6,.8); swish(24.67,.4,.09,1200,6000); [pl(24.6+i*.125,m,.2,1.2,.5) for i,m in enumerate((64,69))]
# 8 按快门
tok(25.42,700,.32,.3); tok(25.46,520,.22,.3); pop(25.8,.2,1.2,.3); tok(26.17,900,.30,.3); x=X(.12); M.put(26.2,np.sin(2*np.pi*(1500+300*np.sin(2*np.pi*22*x))*x)*np.sin(np.pi*x/.12),.10,.3,.1)      # 吱，没按动
pop(26.42,.30,1.4,.3); swish(26.45,.4,.10,900,4000,.3)
CL=[26.917,27.583,28.083,28.5,28.875]
for i,t in enumerate(CL): shut(t,1.0,.2); squish(t,.3,1.2,.3); tok(t+.17,440,.26,-.3); bass(t+.17,[45,43,41,43,40][i],.5); pl(t+.17,[69,71,72,74,76][i],.42,1.4,.5); (pop(t-.33,.2,1.4,.3) if i else None)
# 9 顺：六个小碎步，一滑，全开
for i in range(6): tok(29+i*.125,430+40*i,.26); squish(29+i*.125,.12,1.6); pl(29+i*.125,[64,67,69,71,72,74][i],.26,.6,.5)
swish(29.75,.7,.22,1200,8000); 
for i in range(3):
    t=30+i*2; lo,c=CH[i]
    for k in range(4): bass(t+k*.5,lo+(-5 if k%2 and lo>=45 else 7 if k%2 else 0),.52); M.put(t+k*.5,drum(R,60,.3,.3),.26 if k%2==0 else .10,0,.05); [pl(t+k*.5+.25,m+12,.15,.6,.45,.35) for m in c]; swish(t+k*.5,.42,.075,2500,9000,(-1)**k*.4); [tok(t+k*.5+j*.125,3000,.03,.5) for j in range(4)]
    pad(t,[m+12 for m in c],1.9,.040)
tune(30,lambda t,m,d:(pl(t,m,.58,2.,.55,-.1),pl(t+.012,m+12,.26,1.4,.6,.15),bell(t,m+12,.09,.3)),a=0,b=12)
for i,(a,m) in enumerate(((.5,81),(1.5,79),(2.5,79),(3.5,76),(4.25,84),(5.0,83),(5.5,84))): t=30+a; [pl(t+j*.0625,m-[0,3,5][j%3]-0,.12,.6,.6,.45) for j in range(2)]
for t in (30.98,32.98,34.98): pop(t,.20,1.2); tok(t+.32,700,.14)
pad(36,[60,64,67,72],.9,.05); [pl(36+i*.045,m,.36,2.4,.5,(i-3)*.12) for i,m in enumerate((48,55,60,64,67,72,79,84))]; bell(36.3,96,.07); swish(35.6,1.2,.10,800,5000); tok(37.0,240,.22,-.1,.05); tok(37.08,330,.16,.2,.04)
# 10 星：一根弦
for t,m in((37.4,76),(37.9,72),(38.15,69),(38.4,71),(38.65,72)): pl(t,m,.30,2.6,.36)
bell(38.9,93,.07,.1,2.4); bell(39.02,100,.04,.2,2.4); pl(39.0,74,.28,2.4,.36); pl(39.4,69,.30,2.6,.36); pl(39.4,45,.24,2.6,.3)
# 11 被子、自拍
for i in range(4): swish(40+i*.26,.24,.10,500,3500,-.3+i*.15); tok(40.05+i*.24,380,.08,-.3)
M.put(41.05,lp(R.normal(0,1,int(.3*SR)),500,2)*np.exp(-X(.3)/.08),.42,.2,.3); [tok(41.32+i*.22,260,.10,.1,.03) for i in range(2)]
for t,m in((40.2,72),(40.7,76),(40.95,81),(41.2,79),(41.7,76)): pl(t,m,.28,2.,.4)
def beep(t,v=.16): x=X(.075); M.put(t,(np.sin(2*np.pi*1975*x)+.3*np.sin(2*np.pi*3950*x))*np.minimum(1,np.minimum(x/.004,(.075-x)/.004)),v,.1,.15)
for t in(42.2,42.62,42.95,43.18,43.34,43.46,43.55,43.63): beep(t)
[tok(42.25+i*.11,520+80*(i%2),.17,.35-.03*i) for i in range(8)]; pop(43.17,.3,1.3); squish(43.45,.4,1.3,.2); shut(43.75,1.3); [pl(43.75+i*.02,m,.30,2.4,.5) for i,m in enumerate((48,60,64,67,72))]
# 12 早上
def bird(t,v=.07,pan=0,k=1): n=int(.11*SR); y=np.arange(n)/SR; [M.put(t+j*.14,np.sin(2*np.pi*np.cumsum(3300*k+900*np.sin(2*np.pi*9*y+j)+4000*y)/SR)*np.sin(np.pi*y/.11),v,pan,.9) for j in range(3)]
for t,p,k in((44.1,.6,1),(44.9,-.5,1.2),(46.6,.7,1),(47.9,-.4,1.1)): bird(t,.05,p,k)
swish(44.5,.12,.07,400,2500); swish(44.75,.12,.07,400,2500); swish(44.98,.4,.12,300,2800); pop(45.0,.12,.6)
tune(45.0,lambda t,m,d:(pl(t,m,.36,2.2,.42,-.1),bell(t,m+12,.03,.3)),B=.5,a=0,b=4); [pl(t,m,.26,2.2,.3) for t,m in((45,45),(46,52))]
for t,m in((47.0,74),(47.25,71),(47.5,67)): pl(t,m,.34,2.,.42)
squish(47.67,.22,1.5,.3); squish(47.92,.22,1.6,.3); pl(47.0,43,.26,2.,.3); [pl(48.0+i*.05,m,.34,3.,.42,(i-2)*.15) for i,m in enumerate((48,55,64,67,72))]; pop(48.41,.12,1.2,-.1); pop(48.58,.12,1.5,.2); bell(48.6,96,.045,.2)
os.makedirs(H+'/out',exist_ok=True); M.out(H+'/out/music.wav',room=1.0,tone=5200,fade=.45,drive=2.1,comp=.34)
