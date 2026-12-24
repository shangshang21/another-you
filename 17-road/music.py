# 《没说去哪儿》配乐：一把吉他，中间一句口琴。一百零八拍，民谣的拇指低音弹法（拇指一根一根走低音，食指中指无名指在上面带旋律）。曲子原创。
#   吉他 Emily guitar，Karoryfer Samples（D. Smolken），CC0     口琴 VCSL（Hohner Special 20，手拢着抖的那套），CC0
# 发动机、起动机、风、轮胎过接缝、鸟、虫子是算出来的。要用 ~/work/ears/v/bin/python 跑。
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); sys.path.insert(0,os.path.join(H,'..','lib'))
from snd import *; from play import Band,level,finish,ride
D=28.; T0=2.75; B=60/108; CAPO=2; M=Mix(D,1804); R=M.rng; h=np.random.default_rng(18); SC=[]
def tb(bar,b=0.):                      # 第几小节第几拍 → 秒；最后一句慢慢停下来
    x=bar*4+b; s=38.; t=T0+min(x,s)*B
    if x>s: y=x-s; t+=y*B*(1+.045*y)
    return t
G='karoryfer.emilyguitar/emily_clean.sfz'; BD=Band(D,2)
for k in('thumb','finger','mel'): BD.inst(k,G,96)
HV='VCSL/Aerophones/Free Aerophones/Harmonica-Hohner-Special20-F - HandVib.sfz'; BD.inst('harp',HV,32)
# ── 吉他：六根弦，一根弦同一时间只有一个音，下一个音来了上一个才断。这样才像一把琴，不像键盘。
OPEN={6:40,5:45,4:50,3:55,2:59,1:64}; EV=[]
def pk(bar,b,st,fr,v,part,ring=3.2,slide=0,lag=0.): EV.append(dict(t=tb(bar,b),n=OPEN[st]+fr+CAPO,st=st,v=v,part=part,ring=ring,slide=slide,lag=lag))
SW=.05                                  # 后半拍往后靠一点点，马蹄那种晃
def off(b): return b+SW if abs(b%1-.5)<.01 else b
SH=dict(C={6:3,5:3,4:2,3:0,2:1,1:0},GB={6:3,5:2,4:0,3:0,2:3,1:3},FA={6:1,5:0,4:3,3:2,2:1,1:1},CG={6:3,5:3,4:2,3:0,2:1,1:0},G={6:3,5:2,4:0,3:0,2:0,1:3},Am={6:0,5:0,4:2,3:2,2:1,1:0},F={6:1,5:3,4:3,3:2,2:1,1:0},Fm7={6:1,5:0,4:3,3:2,2:1,1:0})
def thumb(bar,pat,k=1.):               # 拇指：一三拍稳稳的低音，二四拍轻一点，手掌搭着弦，声音是闷的
    for b,(c,st) in enumerate(pat):
        if c is None: continue
        pk(bar,b,st,SH[c][st],(.60 if b%2==0 else .47)*k,'thumb',B*(1.05 if b%2==0 else .72),lag=-.004)
        if b%2==1: pk(bar,b,3,SH[c][3],.27*k,'finger',B*.7,lag=.004)      # 二四拍顺手带到旁边那根弦
def fing(bar,c,ns,k=1.):               # 手指填的里声部：轻
    for b,st in ns: pk(bar,off(b),st,SH[c][st],.34*k,'finger',B*2.2)
def mel(bar,ns):
    for b,st,fr,d,v,*s in ns: pk(bar,off(b),st,fr,v,'melody',d*B*1.06,slide=s[0] if s else 0,lag=.020)
# 0 发动机着了：拇指先自己走
thumb(0,[('C',5),('C',4),('C',6),('C',4)],.95); fing(0,'C',[(1.5,3),(2.5,2)],.95)
mel(0,[(3.5,2,3,.5,.56)])
# 1–4 旋律：mi— sol ti— la | sol—— mi re— mi | fa— la do'— ti | sol— la sol mi— re do
thumb(1,[('C',5),('C',4),('C',6),('C',4)]); fing(1,'C',[(.5,3),(2.5,3)])
mel(1,[(0,1,0,1,.66),(1,1,3,.5,.60),(1.5,1,7,1.5,.78,2),(3,1,5,.5,.64),(3.5,1,3,2.4,.74)])
thumb(2,[('C',5),('C',4),('GB',5),('GB',4)]); fing(2,'C',[(.5,3),(1.5,2)]); fing(2,'GB',[(3,2)],.7)
mel(2,[(2,1,0,.5,.62),(2.5,2,3,1.,.66),(3.5,1,0,.5,.60)])
thumb(3,[('FA',5),('FA',4),('F',5),('F',4)]); fing(3,'FA',[(.5,3),(2.5,3)])
mel(3,[(0,1,1,1,.68),(1,1,5,.5,.64),(1.5,1,8,1.5,.86,3),(3,1,7,.5,.70),(3.5,1,3,1.4,.76)])
thumb(4,[('CG',6),('CG',4),('G',6),('G',4)]); fing(4,'CG',[(.5,3)]); fing(4,'G',[(2.5,3)])
mel(4,[(1,1,5,.5,.64),(1.5,1,3,.5,.66),(2,1,0,1.,.66),(3,2,3,.5,.60,2),(3.5,2,1,1.6,.62)])
# 5–8 太阳落山：吉他退到后面走分解和弦，把旋律让给口琴；口琴换气的地方接一句
thumb(5,[('Am',5),('Am',4),('Am',6),('Am',4)],.92); fing(5,'Am',[(.5,3),(1.5,2),(2.5,3),(3,1),(3.5,2)],.74)
thumb(6,[('F',5),('F',4),('FA',5),('F',4)],.92); fing(6,'F',[(.5,3),(1.5,2),(2.5,3),(3.5,2)],.74)
for b,st,fr,v in((2,1,0,.50),(2.5,1,3,.52),(3,1,5,.56)): pk(6,off(b),st,fr,v,'finger',B*1.2,lag=.016)
thumb(7,[('C',5),('C',4),('C',6),('C',4)],.95); fing(7,'C',[(.5,3),(1.5,2),(2.5,3),(3,1),(3.5,2)],.80)
thumb(8,[('G',6),('G',4),('G',5),(None,0)],.86)
for b,st,v in((.5,3,.34),(1.5,2,.32),(2.25,3,.28),(2.6,2,.30),(3.0,1,.36)): pk(8,b,st,SH['G'][st],v,'finger',B*5)    # 停手，让它自己响完
# 9 旋律再来一次，只剩一只手，轻，低音两拍才一下
for b,st in((0,5),(2,6)): pk(9,b,st,3,.46,'thumb',B*2.1)
pk(9,off(.5),3,0,.28,'finger',B*3); pk(9,off(2.5),3,0,.26,'finger',B*3)
mel(9,[(0,1,0,1,.54),(1,1,3,.5,.50),(1.5,1,7,1.5,.62,2),(3,1,5,.5,.50),(3.5,1,3,1.5,.56)])
pk(10,0,5,0,.44,'thumb',B*2.2); pk(10,.06,4,3,.30,'finger',B*2.2); pk(10,.12,3,2,.30,'finger',B*2.2); mel(10,[(1,2,3,.95,.48)])
for i,(st,fr) in enumerate(((5,3),(4,2),(3,0),(2,1))): pk(10,2+i*.07,st,fr,.44-.02*i,'thumb' if st==5 else 'finger',9)
mel(10,[(2.30,1,0,9,.52)]); pk(10,3.35,1,12,.30,'finger',9)
# 落成音符
EV.sort(key=lambda e:e['t'])
for i,e in enumerate(EV):
    nx=next((f['t'] for f in EV[i+1:] if f['st']==e['st'] and f['t']>e['t']+.02),1e9); d=min(e['ring'],nx-e['t']-.012); t=e['t']+e['lag']+h.normal(0,.0045); v=float(np.clip(e['v']+h.normal(0,.02),.12,.98))
    SC.append([round(e['t'],3),e['n'],round(float(min(d,4)),3),'melody' if e['part']=='melody' else 'bass' if e['part']=='thumb' else 'chord'])
    ins='mel' if e['part']=='melody' else e['part']; e.update(d=d,T=t)
    if ins=='mel':                      # 滑音是一格一格的品，不是橡皮筋；长音手指轻轻揉
        BD.bend('mel',t-.004,-100*e['slide'],1200)
        for k in range(e['slide']): BD.bend('mel',t+.045+k*.034,-100*(e['slide']-1-k),1200)
        if d>.6:
            for k in range(int((min(d,2.2)-.32)/.02)): x=k*.02; BD.bend('mel',t+.32+x,9*np.sin(2*np.pi*5.1*x)*min(1,x/.25),1200)
    BD.on(ins,t,e['n'],d,v)
for bar in(2,3,4,5,6,7): BD.on('finger',tb(bar)-.05,91+bar%3,.05,.10)                    # 换和弦，左手碰一下弦
# ── 口琴：太阳贴着山的时候进来，两口气，吹完就走
HP=[(5,.5,72,.5,.60),(5,1,74,.5,.62),(5,1.5,76,2.45,.78),(6,0,74,.5,.66),(6,.5,72,.5,.60),(6,1,69,1.75,.68),
    (6,3.5,74,.5,.62),(7,0,76,1.,.76),(7,1,79,1.5,.92),(7,2.5,76,.5,.70),(7,3,74,.5,.66),(7,3.5,72,.5,.60),(8,0,74,2.6,.74)]
A=[(tb(b,off(x))+.018,n+CAPO,d*B,v) for b,x,n,d,v in HP]; SC+=[[round(t,3),n,round(d,3),'melody'] for t,n,d,v in A]
def onset(n):                           # 簧片起得慢：先量每个音多久才出声，提前这么多吹
    b=Band(.9,.1); b.inst('x',HV,8); b.on('x',.1,n,.7,.7); x=np.abs(b.render('x').mean(1)); w=int(.01*SR); e=np.sqrt(np.convolve(x*x,np.ones(w)/w,'same')); return np.argmax(e>.35*np.median(e[int(.4*SR):int(.7*SR)]))/SR-.1
OS={n:float(np.clip(onset(n),0,.2)) for n in{a[1] for a in A}}; print('口琴起音',{k:round(v,3) for k,v in OS.items()})
BD.sing('harp',[(t-OS[n],n,d+OS[n]*.6,v) for t,n,d,v in A],h,scoop=70,vib=None,slur=.05)
TH,FI,ME,HA=(BD.render(k) for k in('thumb','finger','mel','harp')); q=np.arange(len(TH))/SR
gm=[(e['T'],e['n'],e['d'],e['v']) for e in EV if e['part']=='melody']; ME=ride(ME,[(t,n,min(d,1.2),v) for t,n,d,v in gm],14); HA=ride(HA,A,14)
# 小音箱：低的收一点，弹拨那一下提亮；拇指那边闷着
def amp(x,hi,cut=10500): x=sosfilt(butter(1,75,btype='high',fs=SR,output='sos'),x,axis=0); return lp(x+hi*bp(x,1600,4200,1)+hi*.9*bp(x,4000,9500,1),cut)      # 平绕弦本来就闷，指尖碰弦那一点亮要补回来
g=.027/float(np.sqrt(((TH+FI+ME)**2).mean())); TH=amp(TH,.5,3000); FI=amp(FI,1.5); ME=amp(ME,1.4)
lead=level(ME,0); M.put(0,lead,1,.05,.16); M.put(0,level(TH,-6.5),1,-.08,.07); M.put(0,level(FI,-7.5),1,.10,.20)
for x,v in((lead,.16),(level(FI,-7.5),.12)): M.put(.118,lp(x,2600),v,-.25,.35)                        # 小房间里弹回来一下
swell=np.interp(q,[tb(5),tb(7),tb(8),tb(8,2.6)],[.82,1.,1.,.55])[:,None]; HA=lp(lp(HA,1300),2600)+.10*HA;   # 口琴的高次泛音比基音还响，直接放会刺耳：压暗，像隔着一片田
M.put(0,level(HA*swell,-.4),1,-.12,.55)
# ── 车和路
MUS=M.dry.copy()
Z=.10
def fx(t,x,v=1.,pan=0,wet=.2): M.put(t,x,v*Z,pan,wet)
def crank(t,d,v):                      # 起动机：一声一声越转越没劲
    n=int(d*SR); y=np.arange(n)/SR; r=7.6-1.6*y/d; ph=2*np.pi*np.cumsum(r)/SR; f=np.cumsum(118+26*np.sin(ph)-22*y/d)/SR; e=(.45+.55*np.maximum(0,np.sin(ph))**.7)*np.interp(y,[0,.03,d-.05,d],[0,1,1,0])
    x=lp(np.sign(np.sin(2*np.pi*f))*.5+np.sin(2*np.pi*f*3.02)*.3,1500)+bp(R.normal(0,1,n),500,2600)*.35; fx(t,x*e,v,.05,.15)
crank(.25,.62,.62); fx(.90,lp(R.normal(0,1,int(.3*SR)),500)*np.exp(-np.arange(int(.3*SR))/SR/.07),1.6,0,.2)
crank(1.15,.72,.62); fx(1.90,drum(R,62,.4,.6),.55,0,.2)
for t in(2.06,2.22): n=int(.09*SR); y=np.arange(n)/SR; fx(t,(np.sin(2*np.pi*310*y)*np.exp(-y/.02)+.6*np.sin(2*np.pi*760*y)*np.exp(-y/.012)),.9,.1,.25)      # 拍拍车门
crank(2.38,.37,.66)
n=int(.5*SR); y=np.arange(n)/SR; fx(T0,lp(R.normal(0,1,n),700)*np.exp(-y/.10)*1.6+drum(R,58,.5,.4)[:n],1.5,0,.25)
def putt(t,v,f=70): n=int(.11*SR); y=np.arange(n)/SR; fx(t,(np.sin(2*np.pi*f*y*(1+.5*np.exp(-y/.012)))*np.exp(-y/.024)+lp(R.normal(0,1,n),420)*np.exp(-y/.016)*1.1),v,R.uniform(-.1,.1),.06)
for k in range(int(39*4)):             # 发动机跟着拍子突突，一拍四下
    b=k/4; t=T0+b*B+h.normal(0,.003); v=np.interp(b,[0,1,4,8,20,24,32,36,38],[.95,.85,.55,.30,.26,.16,.12,.30,.24])*(1.15 if k%4==0 else .8 if k%2 else .95); putt(t,v,66+5*(k%4==0)+min(7.4,b*.8))
N=M.N; x=np.arange(N)/SR
# 发动机的低鸣正好是主音，车和吉他同一个调
hum=lp(np.sign(np.sin(2*np.pi*np.cumsum(np.interp(x,[T0,4,6,28],[55,68,73.4,73.4]))/SR)),240)*np.interp(x,[T0,T0+.15,5,9,14,18,22,23,28],[0,.10,.10,.06,.05,.03,.012,.05,.05]); M.dry+=(hum*Z)[:,None]
# 风：窗外是大的；他把窗摇上来，一格一格小下去
s=R.normal(0,1,(N,2)); gust=1+.35*np.sin(2*np.pi*x/3.7+1)+.2*np.sin(2*np.pi*x/1.31)
W1=np.interp(x,[0,T0+1.4,5.2,9.38,9.46,11.6,11.68,13.8,13.9,18.3,22.7,22.8,24.6,24.95,25.0,25.35,25.4,25.8,28],[.05,.08,.42,.42,1.0,1.0,.45,.45,.22,.14,.05,.62,.62,.62,.40,.40,.20,.03,.02])
M.dry+=(bp(s,220,1100,1)*.7+bp(s,1100,3800,1)*.25)*(W1*gust*Z*.42)[:,None]
def sweep(t,d,a,b,v,p0=0,p1=0): n=int(d*SR); y=np.linspace(0,1,n); z=R.normal(0,1,n); u=(bp(z,a,a*2.2,1)*(1-y)+bp(z,b,b*2.2,1)*y)*np.exp(-((y-.45)/.2)**2); pn=p0+(p1-p0)*y; fx(t,np.stack([u*np.sqrt(.5-pn/2),u*np.sqrt(.5+pn/2)],1),v,0,.2)
for k in range(2,17):                  # 两拍过一根电线杆：轻轻刷一下，替鼓刷
    b=k*2
    if b<20: sweep(T0+b*B-.16,.34,2600,1500,.34,.7,-.7)
for b in range(4,32):                  # 轮胎压过路面的接缝，踩在二四拍上
    if b%2: v=np.interp(b,[4,12,20,28,32],[.5,.55,.42,.32,.12])*1.3; [fx(T0+b*B+o,drum(R,92,.13,1.2)*.8,v*a,.05,.05) for o,a in((0,1),(.105,.7))]
# 鸟：吓飞、跟着叫、落在车顶
def chirp(t,f,v,pan=0,up=1): n=int(.075*SR); y=np.arange(n)/SR; fx(t,np.sin(2*np.pi*(f+up*3200*y)*y+2.5*np.sin(2*np.pi*34*y))*np.sin(np.pi*y/.075)**.8,v,pan,.4)
def flap(t,v,pan=0): n=int(.07*SR); y=np.arange(n)/SR; fx(t,bp(R.normal(0,1,n),500,2600,1)*np.sin(np.pi*y/.07)**2,v,pan,.15)
for i in range(4): chirp(2.86+i*.085,3500-90*i,.20,.4)
for i in range(9): flap(2.84+i*.09,.6-.05*i,.4+.05*i)
for i in range(13): flap(10.0+i*.13,.42,.5-.02*i)
chirp(10.62,3300,.20,.4); chirp(10.74,3600,.20,.4); chirp(11.18,3300,.17,.3)
for i in range(9): flap(11.70+i*.085,.40,-.2)
for t in(12.75,12.83): n=int(.06*SR); y=np.arange(n)/SR; fx(t,np.sin(2*np.pi*1250*y)*np.exp(-y/.010)+.5*np.sin(2*np.pi*2900*y)*np.exp(-y/.006),.42,0,.3)
chirp(13.28,3100,.16,0,-.4)
# 开灯、虫子、摇窗
for t,v in((17.75,.5),(17.79,.3)): n=int(.03*SR); y=np.arange(n)/SR; fx(t,np.sin(2*np.pi*1900*y)*np.exp(-y/.004),v,0,.2)
n=int(6.6*SR); y=np.arange(n)/SR
for f,r_,p in((4350,15.5,-.6),(4720,13.2,.6)): fx(20.0,np.sin(2*np.pi*f*y)*np.maximum(0,np.sin(2*np.pi*r_*y))**2*(np.sin(2*np.pi*y/1.37+p)>-.1)*np.interp(y,[0,1.2,2.6,2.8,6,6.6],[0,1,1,.30,.12,0]),.045,p,.3)
for i,t in enumerate((24.65,25.05,25.45)):   # 摇把三圈，吱呀
    n=int(.34*SR); y=np.arange(n)/SR; f=np.cumsum(620+130*np.sin(np.pi*y/.34)+40*i)/SR; e=np.sin(np.pi*y/.34)**1.5
    fx(t,(np.sin(2*np.pi*f)+.4*np.sin(4*np.pi*f))*e*(.6+.4*np.sin(2*np.pi*31*y))*.20+bp(R.normal(0,1,n),300,1400,1)*e*.6,.42,.35,.15)
n=int(.12*SR); y=np.arange(n)/SR; fx(25.82,lp(R.normal(0,1,n),500)*np.exp(-y/.02)+np.sin(2*np.pi*120*y)*np.exp(-y/.03),1.0,.3,.1)
_db=lambda y:[round(float(20*np.log10(np.sqrt((bp(y[i*SR:(i+1)*SR],300,6000,1)**2).mean())+1e-7))) for i in range(28)]
print('音乐',_db(MUS)); print('环境',_db(M.dry-MUS))
json.dump(sorted(SC),open(H+'/out/score.json','w')); M.out(H+'/out/music.wav',room=1.25,tone=5200,fade=.9,drive=.22,comp=.08); finish(H+'/out/music.wav',FF)
print('最后一拍',round(tb(10,2),2))
