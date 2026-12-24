# 《断了一根签子》：120 拍，D 宫。板胡一样的弓弦唱主旋律，月琴一样的拨弦托着，竹板、梆子、小锣、大锣、堂鼓点在动作上。原创旋律，时间跟 src/6a-early.js 的 T 对着
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); from snd import *
D=48; M=Mix(D,960); R=M.rng; B=.5
def tt(d): return np.arange(int(d*SR))/SR
def bow(t,m,d,v=.3,pan=-.1,gl=0,vib=1.,trem=0,wet=.35,frm=None):   # 弓弦：锯齿过琴筒，起音带一点沙，gl 从几个半音外滑进来
    x=tt(d+.18); base=np.interp(x,[0,.07],[gl,0]) if frm is None else np.interp(x,*frm); f=hz(m+base+.3*vib*np.sin(2*np.pi*5.8*x)*np.clip((x-.12)/.2,0,1)); ph=2*np.pi*np.cumsum(f)/SR
    s=sum(np.sin(h*ph)/h**.85 for h in range(1,19) if hz(m)*h<15000); s=bp(s,700,1500,1)*1.1+bp(s,2300,3900,1)*.75+bp(s,250,700,1)*.35; n=bp(R.normal(0,1,len(x)),1800,6000,1)
    e=np.clip(x/.035,0,1)*np.where(x>d,np.exp(-(x-d)/.05),1)*(1-.25*np.clip(x/max(d,.2),0,1)); e*=(1-.5*trem+.5*trem*np.sin(2*np.pi*13*x)); M.put(t,(s*.5+n*(.05+.16*np.exp(-x/.03)))*e,v,pan,wet)
def yq(t,m,v=.3,pan=.25,d=1.1,bend=0,wet=.25): M.put(t,pluck(R,m,d,.72,bend),v,pan,wet)
def ban(t,v=.4,pan=.3,f=1900):                                     # 竹板：两片，前后差几毫秒
    for k,(dt,a) in enumerate(((0,1),(.011,.6))): x=tt(.09); M.put(t+dt,(np.sin(2*np.pi*f*x)*.7+np.sin(2*np.pi*f*1.53*x)*.5+bp(R.normal(0,1,len(x)),1500,7000,1)*.9)*np.exp(-x/.011),v*a,pan,.18)
def bang(t,v=.4,f=1050,pan=-.3): x=tt(.2); M.put(t,(np.sin(2*np.pi*f*x)+.45*np.sin(2*np.pi*f*2.42*x))*np.exp(-x/.035)+bp(R.normal(0,1,len(x)),900,4000,1)*np.exp(-x/.005)*.5,v,pan,.25)
def luo(t,v=.3,d=.7,f=620,up=1):                                   # 小锣往上翘，大锣往下沉
    x=tt(d*2.2); g=f*(1+(.16 if up else -.12)*(1-np.exp(-x/.09))); s=sum(a*np.sin(2*np.pi*np.cumsum(g*r)/SR+k) for k,(r,a) in enumerate(((1,1),(1.52,.6),(2.17,.55),(2.9,.4),(3.71,.3),(4.6,.2)))); M.put(t,(s*np.exp(-x/(d*.4))+bp(R.normal(0,1,len(x)),2000,9000,1)*np.exp(-x/.05)*.5)*np.clip(x/.002,0,1),v*.5,.15,.4)
def bo(t,v=.25,d=.5): x=tt(d*2); M.put(t,bp(R.normal(0,1,len(x)),3500,12000,1)*np.exp(-x/(d*.35)),v,.2,.3)
def gu(t,v=.6,f=78,d=.8): M.put(t,drum(R,f,d,.6),v,0,.2)
def tak(t,v=.35,f=2300,pan=0): x=tt(.05); M.put(t,np.sin(2*np.pi*f*x)*np.exp(-x/.006)+bp(R.normal(0,1,len(x)),2500,9000,1)*np.exp(-x/.004)*.7,v,pan,.2)
def whoosh(t,d,a,b,v=.25,pan=0): x=tt(d); n=R.normal(0,1,len(x)); y=np.zeros(len(x)); K=14; w=len(x)//K+1
def whoosh(t,d,a,b,v=.25,pan=0):
    x=tt(d); n=R.normal(0,1,len(x)); lo=bp(n,max(60,a*.6),a*1.7,1); hi=bp(n,max(60,b*.6),b*1.7,1); k=x/d; M.put(t,(lo*(1-k)+hi*k)*np.sin(np.pi*k)**1.3,v,pan,.25)
def ha(t,f0,v=.1,pan=0,n=4,sp=.13):                                 # 小孩笑：一声一声的元音，越笑越低
    for i in range(n):
        x=tt(.11); f=f0*(1-.045*i)*(1+.08*np.exp(-x/.02)); ph=2*np.pi*np.cumsum(f)/SR; s=sum(np.sin(h*ph)/h for h in range(1,14)); s=bp(s,900,1350,1)*1.2+bp(s,2300,3300,1)*.6+s*.12; n0=bp(R.normal(0,1,len(x)),1500,5000,1)*np.exp(-x/.02)*.5; M.put(t+i*sp,(s+n0)*np.sin(np.pi*np.clip(x/.11,0,1))**.7,v*(1-.12*i),pan,.35)
def crowd(t,d,v=.1,den=9):
    for i in range(int(d*den)): ha(t+R.uniform(0,d),R.uniform(330,640),v*R.uniform(.5,1),R.uniform(-.8,.8),int(R.integers(2,6)),R.uniform(.11,.16))
def snore(t,v=.4): x=tt(.7); e=np.sin(np.pi*x/.7)**1.4; M.put(t,lp(R.normal(0,1,len(x)),600,2)*(.5+.5*np.sign(np.sin(2*np.pi*(26+5*x)*x)))*e,v,.3,.3); y=tt(.55); M.put(t+.72,np.sin(2*np.pi*np.cumsum(np.interp(y,[0,.55],[760,480]))/SR)*np.sin(np.pi*y/.55)*.1+bp(R.normal(0,1,len(y)),500,2000,1)*np.sin(np.pi*y/.55)*.15,v,.3,.3)
def bell(t,m,v=.2,pan=.3,d=2.4): x=tt(d); f=hz(m); M.put(t,(np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*f*2.76*x)*np.exp(-x/.2)+.2*np.sin(2*np.pi*f*5.4*x)*np.exp(-x/.07))*np.exp(-x/(d*.28)),v,pan,.55)
def me2(t,v=.26,a=90,b=93): yq(t,a,v,.35,.7); yq(t+.13,b,v,.35,.8)   # 小橙块的两个音
# 主旋律：四小句，每句四拍。能哼
T1='78:1 76:.5 78:.5 81:1 78:1'; T2='76:.5 78:.5 76:.5 74:.5 71:2'; T3='74:1 71:.5 74:.5 76:1 81:1'; T4='78:.5 76:.5 74:.5 71:.5 74:2'
def mel(t,txt,fn,b=B,tr=0,**k):
    for tok in txt.split():
        m,d=tok.split(':'); d=float(d)*b
        if m!='r': fn(t,int(m)+tr,d*.94,**k)
        t+=d
    return t
sing=lambda v=.34,**k:(lambda t,m,d:bow(t,m,d,v,gl=-1.2 if d>=.4 else -.5,**k))
def bass(t,seq,b=B,v=.3):
    for i,m in enumerate(seq): yq(t+i*b,m,v,-.25,1.2)
def chop(t,ms,v=.14):
    for m in ms: yq(t,m,v,.35,.35)
# 1 擦火，亮
tak(.12,.4,3200); whoosh(.12,.3,3000,1200,.35); whoosh(.4,.7,200,900,.2); bow(.42,62,1.05,.2,frm=([0,.6,1.05],[-7,0,0])); luo(.62,.2,.5); bang(1.5,.2)
for i,m in enumerate((69,74,76,78)): yq(.95+i*.125,m,.18+.02*i)
# 2 一件一件铆上
for i,(t,f) in enumerate(((1.62,1500),(1.75,1700),(1.87,1300),(2.0,1150),(2.12,1800),(2.25,2000),(2.5,900))): tak(t,.45,f,(-1)**i*.3); bang(t,.28,f*.55); yq(t,62+[0,2,4,7,9,12,14][i],.24)
gu(2.76,.55,110,.5); luo(2.76,.3,.5); me2(2.62,.2); whoosh(2.76,.15,400,2000,.2)
for i in range(4): ban(2.88+i*.0625,.25)
luo(3.12,.3,.6); chop(3.12,(74,78,81),.2); ban(3.25,.3); ban(3.375,.3)
# 3 头一晚：旋律在前，动作一拍一下
def show(t,k=1.,tr=0,v=1.):
    b=B*k; mel(t,T1,sing(.34*v),b,tr); mel(t+4*b,'76:.5 78:.5 76:.5 74:.5 71:.5 74:.5',sing(.34*v),b,tr); bass(t,[50,57,54,57,55,59,50],b,.3*v)
    for i in range(7): ban(t+i*b,.2*v); ban(t+(i+.5)*b,.32*v,.35); chop(t+(i+.5)*b,(66+tr,69+tr),.12*v)
def hits(t,k=1.,v=1.):
    g=lambda u:t+u*k
    luo(g(.5),.34*v); gu(g(.5),.6*v); bow(g(.55),43,.36*k,.4*v,frm=([0,.12,.36],[0,3,-3]),trem=1); whoosh(g(1),.5*k,500,1800,.3*v); gu(g(1.52),.6*v); bang(g(1.62),.4*v,1300); bang(g(1.78),.4*v,1000)
    for i,u in enumerate((2.25,2.5,2.75)): gu(g(u),.75*v,86-6*i,.4); bang(g(u),.4*v,820+60*i); bo(g(u),.12*v,.2)
    luo(g(3.0),.45*v,1.1,300,0); gu(g(3.1),.8*v,60,.9); luo(g(3.22),.3*v,.6)
show(3.5); hits(3.5); crowd(6.55,.4,.035)
# 4 签子
for i,t in enumerate((7.12,7.5,7.8)): x=tt(.16); f=np.interp(x,[0,.16],[[520,760],[760,500],[540,800]][i]); M.put(t,np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*(.5+.5*np.sin(2*np.pi*46*x))*np.sin(np.pi*x/.16),.05,.2,.2); bang(t,.3,700+i*120)
tak(7.42,.3,2700); me2(7.7,.16)
for i in range(4): bang(8+i*.25,.42,[900,1150,900,1350][i]); yq(8+i*.25,[62,69,66,74][i],.28); ban(8+i*.25+.125,.25)
# 5 一晚比一晚快
for t0,k,tr in ((9.,1/2.85,0),(10.,1/2.9,2)):
    b=.25; mel(t0,'78:1 76:.5 78:.5 81:1 78:1',sing(.32),b,tr); 
    for i in range(8): ban(t0+i*.125,.24); (chop(t0+i*.125,(66+tr,69+tr),.12) if i%2 else yq(t0+i*.125,50+tr,.26,-.2))
hits(9-.45/2.85,1/2.85,.8)
for t,v in((10.,.6),(10.2,.6),(10.45,.7),(10.58,.7),(10.7,.8)): gu(t,v,84,.35); bang(t,.35,900)
luo(10.82,.4,.8,300,0)
# 6 吼着吼着成了哈欠
bow(11.02,45,.3,.42,frm=([0,.1,.3],[0,4,2]),trem=1); bow(11.32,57,.75,.34,frm=([0,.3,.75],[-6,3,-12]),vib=1.6); [tak(t,.2,1500) for t in(11.87,11.95)]; whoosh(12.0,.16,900,400,.25); gu(12.14,.7,66,.6); whoosh(12.12,.18,500,2200,.3); tak(12.24,.3,3000); me2(12.3,.14)
# 7–8 今晚；断
luo(12.5,.26,.7); yq(12.5,50,.3,-.2)
for i in range(16): v=.1+.02*i; gu(12.75+i*.0625,v,90,.2); 
bow(12.75,69,.98,.26,frm=([0,.98],[-7,5]),trem=1)
for i in range(5): tak(13.52+i*.045,.16+.05*i,2600+i*200)
tak(13.75,.95,1900); bang(13.75,.8,620); bo(13.75,.3,.12); M.put(13.75,drum(R,130,.3,1.5),.7,0,.1)
# 9 静。只有铆钉
whoosh(14.03,.4,900,300,.14)
for i,t in enumerate((14.62,15.1,15.57,16.06)): tak(t,.24*(.85**i),1700-120*i,-.25)
gu(14.84,.34,120,.25); bang(14.84,.26,760); tak(14.98,.2,900)
bang(15.2,.24,1250); bang(15.58,.24,980); yq(15.8,57,.16,.3); yq(16.1,56,.16,.3)
for i in range(4): yq(16.02+i*.13,64-i*2,.15,.45,.4)
for i in range(7): tak(15.55+i*.13,.05,1000+i*60,R.uniform(-.7,.7))
# 10 凑过来，尾巴
bow(17.02,38,.75,.38,trem=1); bow(17.02,45,.75,.24,trem=1); [gu(17.05+i*.125,.2,70,.2) for i in range(4)]; bo(17.55,.12,.4); tak(18.03,.3,1100)
for i in range(9): yq(17.95+i*.045,57+i*2,.14+.008*i,.1,.35)
me2(18.34,.16,86,90)
# 11 咚，咚，咚
for a,b in((18.52,18.9),(19.14,19.44),(19.64,19.94)): bow(a,66,b-a,.2,frm=([0,b-a],[-7,5]),vib=0)
for i,t in enumerate((19,19.5,20)): x=tt(.5); M.put(t,(np.sin(2*np.pi*np.cumsum(310*(1+.35*np.exp(-x/.02)))/SR)+.4*np.sin(2*np.pi*640*x)*np.exp(-x/.03))*np.exp(-x/.075),.75,0,.3); gu(t,.55,92,.35); crowd(t+.08,.22,.05+.025*i,12)
[ban(20.125+i*.0625,.12+.04*i) for i in range(6)]
# 12 翻、倒、谢幕
for i,t in enumerate((20.55,20.74,20.93)): bang(t,.45,1400-180*i); whoosh(t,.16,1200,500,.2); yq(t,81-i*3,.24)
whoosh(21.15,.2,900,250,.3); luo(21.36,.55,1.2,280,0); gu(21.36,.95,58,1.); bo(21.36,.3,.4)
chop(21.88,(74,78,81),.32); luo(21.88,.42,.7); bo(21.88,.25,.5); mel(21.88,'78:.25 81:.25 78:.25 76:.25 74:1.2',sing(.36)); [ban(21.88+i*.125,.24) for i in range(9)]; gu(22,.5); gu(22.25,.5); gu(22.5,.6)
crowd(21.45,.35,.05); crowd(21.9,.95,.085,15); crowd(22.75,.7,.045,8)
# 13 散场
mel(22.75,'71:1 69:.5 66:.5 64:2',sing(.17)); [yq(t,m,.18,-.2) for t,m in((22.75,55),(23.25,54),(23.75,52),(24.25,50))]; [tak(22.7+R.uniform(0,1.3),.07,R.uniform(500,900),R.uniform(-.9,.9)) for _ in range(26)]
snore(23.5,.5); snore(24.1,.6); whoosh(24.55,.35,500,150,.25); gu(24.92,.5,52,.6)
# 14 签子放下，等着散架
for t in(25.12,25.56): tak(t,.42,1500); whoosh(t,.3,900,250,.16); bang(t+.34,.24,560)
[tak(25.62+i*.055,.16+.03*i,1300-90*i) for i in range(7)]; gu(25.98,.5,105,.3); tak(26.0,.4,800); [tak(26.1+i*.12,.1*(.8**i),1500) for i in range(4)]
yq(26.66,69,.17,.1)
# 15 它在底下
me2(27.15,.28); [tak(27.3+i*.07,.05,2400+R.uniform(-200,200),.2) for i in range(14)]; me2(27.62,.2,86,90); bow(28.1,62,.36,.2,frm=([0,.36],[-5,7]),vib=0)
# 16 头两步慢，后来就走起来了
for i,m in enumerate((62,66,69,74)): yq(28.55+i*.12,m,.22)
[tak(28.8+i*.13,.1,1700) for i in range(4)]
yq(29.5,78,.4,0,1.6); gu(29.5,.42,100,.3); bang(29.5,.26); yq(30,76,.4,0,1.2); gu(30,.42,100,.3); bang(30,.26); yq(30.25,78,.3,0)
mel(30.5,'81:1 78:1',sing(.27)); mel(31.5,T2,sing(.32)); bass(30.5,[50,57,55,59,54],B,.28); [ban(30.5+i*.25,.13+.012*i,.3) for i in range(10)]; [bang(30.3+i*.29,.12,1000+100*(i%2)) for i in range(5)]
me2(31.93,.2); yq(32.0,57,.2)
bow(32.35,69,.98,.24,frm=([0,.98],[-5,7]),trem=.6); [yq(32.4+i*.0625,62+[0,4,7,12,16,19,24][i%7]+(i//7)*0,.1+.014*i,(-1)**i*.4,.5) for i in range(15)]; whoosh(32.6,.75,300,2600,.3)
tak(33.33,.6,2600); bo(33.33,.16,.08)
# 18 布后面：全开
whoosh(33.5,.6,300,1500,.3); luo(33.62,.34,1.5,240,0); gu(33.62,.8,52,1.3)
for i in range(6): t=34+i*.2; yq(t,[62,66,69,74,78,81][i],.24,(-1)**i*.5,1.4); tak(t,.12,1500+i*150,(-1)**i*.6)
sg=lambda t,m,d:(bow(t,m,d,.36,gl=-1.3 if d>=.4 else -.5),bow(t,m-12,d,.16,.3),M.put(t,flute(R,m,d,.8),.2,.3,.5))
mel(34,T1,sg); mel(36,T2.replace('71:2','71:1 74:.5 76:.5'),sg)
for b,(r,c) in enumerate(((50,(62,66,69)),(54,(66,69,74)),(55,(67,71,74)),(57,(64,69,73)))):
    t=34+b; gu(t,.55,62,.7); gu(t+.5,.3,80,.4); yq(t,r,.4,-.2,1.6); yq(t+.5,r+7,.3,-.2); bo(t,.12,.6); [bow(t,m-12,.95,.075,.4*(-1)**k,vib=.6) for k,m in enumerate(c)]
    for k in range(8): yq(t+k*.125,(c+(c[0]+12,))[[0,1,2,3,2,1,2,3][k]],.15,.4 if k%2 else -.4,.6); (ban(t+k*.125,.16,.3) if k%2==0 else None)
# 19 影子
whoosh(38.05,.5,120,500,.4); luo(38.5,.6,1.6,170,0); gu(38.5,1.,44,1.4); bow(38.5,38,.5,.3,trem=1); me2(38.2,.16)
bow(38.76,81,.14,.24,frm=([0,.14],[-6,4])); [bang(38.8+i*.07,.24+.01*i,R.choice([900,1200,1500,1800]),R.uniform(-.4,.6)) for i in range(11)]; whoosh(39.52,.1,800,300,.2); gu(39.62,.7,66,.6); tak(39.63,.3,800)
me2(39.8,.26); me2(40.02,.2,93,90); [ha(39.85,300,.05,-.4,3)]
# 20 星
[M.put(t,flute(R,m,d,1),.24,.1,.6) for t,m,d in((40.55,81,.5),(41.05,83,.5),(41.55,86,1.35))]; bell(41.05,86,.12); bell(42.0,93,.24); bell(42.25,98,.13,-.3); bow(41.55,62,1.3,.07); yq(41.55,50,.22,-.2,2)
# 21 灯要灭；拨一下
bow(43.05,74,1.0,.17,frm=([0,1.],[0,-3]),trem=1,vib=.4); bow(43.05,62,1.1,.1,trem=1); [tak(43.3+i*.17,.04,3000) for i in range(6)]
tak(43.72,.16,1300,.4); me2(43.62,.14); whoosh(43.82,.2,700,1500,.16); tak(44.02,.34,1400,-.3)
[tak(44.47+i*.03,.12,2900) for i in range(3)]; whoosh(44.55,.45,500,2400,.4); [yq(44.56+i*.035,m,.24,(-1)**i*.3,1.6) for i,m in enumerate((62,69,74,78,81,86))]; bell(44.6,93,.18); luo(44.56,.14,.5)
# 22 两个影子
mel(45,'78:1 76:.5 74:.5 71:1 74:3',sing(.27)); mel(45,'78:1 76:.5 74:.5 71:1 74:3',lambda t,m,d:M.put(t,flute(R,m,d,.8),.12,.3,.5)); [yq(t,m,.26,-.2,2.2) for t,m in((45,50),(45.5,57),(46,55),(46.5,54),(47,50),(47.25,57),(47.5,62))]; [yq(t,m,.13,.35,1.6) for t,m in((45.25,66),(45.75,69),(46.25,67),(46.75,69),(47.75,69))]
bang(46.98,.1,700); bang(47.22,.1,700); me2(47.45,.24)
M.out(H+'/out/music.wav',room=.75,tone=4200,fade=.5,drive=1.05,gate=([0,13.72,13.75,33.3,33.36,33.42,33.49,33.5,D],[1,1,1,1,1,.12,.12,1,1]),comp=.3)
