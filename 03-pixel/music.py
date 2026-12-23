# 《小兵》：四个声道的小机器：两路方波、一路三角波、一路噪声。战斗的调子，走出去以后变成同一条旋律的慢版。原创
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); from snd import *
F0=4.2; HT=[2.5,1.6,1.0,.7,.5,.4,.33]; FS=[F0]
for h in HT: FS.append(FS[-1]+h)
Z=FS[7]; T=dict(ten=Z,stop=Z+2.4,go=Z+4.0,wall=Z+6.1,out=Z+7.7,cliff=Z+15.6,sun=Z+17.0,hero=Z+21.6,star=Z+24.8,save=Z+27.6,end=Z+30); M=Mix(T['end'],8); R=M.rng
def sq(t,m,d,v=.3,du=.5,vib=0,arp=None,dec=0,pan=0,wet=.12,sl=0):
    n=int(d*SR); x=np.arange(n)/SR; mm=np.full(n,float(m))
    if arp: mm=m+np.array(arp)[((x*30).astype(int))%len(arp)]
    mm=mm+vib*np.sin(2*np.pi*6*x)*np.clip((x-.12)/.1,0,1)+sl*x/d; ph=np.cumsum(hz(mm))/SR; s=np.where(ph%1<du,1.,-1.)-(2*du-1); e=np.floor(15*(np.exp(-x*dec) if dec else np.ones(n)))/15; s*=e*np.clip((d-x)/.004,0,1); M.put(t,lp(s,9000),v*.3,pan,wet)
def tri(t,m,d,v=.5,sl=0): n=int(d*SR); x=np.arange(n)/SR; ph=np.cumsum(hz(m+sl*x/d))/SR%1; s=np.round((4*np.abs(ph-.5)-1)*7.5)/7.5; M.put(t,s*np.clip((d-x)/.006,0,1),v*.42,0,.05)
def nz(t,d,v=.3,rate=1,dec=12,pan=0): n=int(d*SR); k=int(np.ceil(rate)); s=np.repeat(R.choice([-1.,1.],n//k+1),k)[:n]; M.put(t,s*np.exp(-np.arange(n)/SR*dec),v*.3,pan,.08)
# 片头：打字机一样的字，光标
for i in range(10): sq(.3+i/9,84,.03,.16,.25)
for i in range(12): sq(1.5+i/9,79 if i%2 else 81,.03,.2,.25)
for i,m in enumerate((69,72,76,81)): sq(2.9+i*.07,m,.09,.3,.25)
# 战斗：A 小调，每挨一剑快一点
A=[57,64,69,72,76,72,69,64]; G=[55,62,67,71,74,71,67,62]; F_=[53,60,65,69,72,69,65,60]; E_=[52,59,64,68,71,68,64,59]
MEL=[81,0,84,83,81,0,76,0,79,0,83,81,79,0,74,0,77,0,81,79,77,76,74,72,71,0,76,0,80,0,83,0]
t=F0; k=0
while t<Z-.02:
    i=min(6,int(np.searchsorted(FS,t+1e-6)-1)); st=[.125,.125,.11,.1,.09,.08,.07][i]; ch=[A,G,F_,E_][(k//8)%4]
    sq(t,ch[k%8]+12*0,st*.9,.17,.25,pan=-.3); m=MEL[k%32]
    if m: sq(t,m,st*1.7,.27,.5,vib=.25,pan=.2)
    if k%4==0: tri(t,ch[0]-12,st*2.6,.55)
    if k%4==2: tri(t,ch[0],st*1.5,.4)
    nz(t,.05,.14 if k%2 else .2,1,60); (nz(t,.12,.4,3,26) if k%8==4 else None); t+=st; k+=1
for i,h in enumerate(HT): q=FS[i]+h*.56; nz(q,.09,.6,1,20); nz(q+.05,.22,.5,6,12); sq(q+.05,70,.22,.4,.5,sl=-30,dec=5); (sq(FS[i]+h-.04,88,.05,.15,.25) if i<6 else None)
# 第一万次：音乐断掉。掉下来，风，脚步
sq(Z+.02,90,.45,.25,.25,sl=-34); nz(Z+.5,.16,.5,8,16); sq(Z+.62,76,.08,.25); sq(Z+.72,81,.12,.25)
for i in range(6): nz(Z+1.0+i*.167,.04,.25,5,50)
nz(T['stop']-.02,.12,.55,5,24); tri(T['stop'],38,.18,.7,-6)            # 枪杵在地上
sq(T['stop']+.32,83,.07,.2,.25); sq(T['stop']+.42,88,.12,.2,.25)      # ？
for i in range(12): nz(T['go']+i*.17,.03,.16,6,60,-.1-i*.05)
sq(T['go']+.62,69,.3,.2,.25,sl=14); sq(T['go']+1.25,74,.1,.16,.25); sq(T['go']+1.4,71,.2,.16,.25)
for q in (0,.45,.9): nz(T['wall']+q+.06,.12,.6,10,20,-.6); tri(T['wall']+q+.06,40,.12,.7,-8)
nz(T['wall']+.98,.6,.55,4,7,-.6); [sq(T['wall']+1.0+i*.035,95-i*3,.05,.18,.25,pan=-.5) for i in range(14)]
# 没人做过的地图：同一条旋律，大调，一边走一边多一样声音
B=.3; t0=T['out']+.55; C=[[48,64,67,72],[53,65,69,72],[55,62,67,71],[48,64,67,72],[57,64,69,72],[53,65,69,72],[55,62,65,71]]
ML={0:'76 0 79 77',1:'76 0 72 0',2:'74 0 77 76',3:'74 0 67 0',4:'76 0 79 77',5:'81 0 79 0',6:'83 0 79 81'}
for b in range(6):
    c=C[b]; tt=t0+b*4*B; tri(tt,c[0],B*1.6,.5); tri(tt+2*B,c[0]+7 if b!=1 else 48,B*1.4,.4)
    for i,m in enumerate(ML[b].split()): (sq(tt+i*B,int(m),B*(1.7 if ML[b].split()[(i+1)%4]=='0' else .9),.27,.5,vib=.2,pan=.15) if m!='0' else None)
    if b>0: [sq(tt+i*B/2,c[1+i%3],B*.4,.12,.25,dec=6,pan=-.35) for i in range(8)]
    if b>1: [nz(tt+i*B,.04,.14 if i%2==0 else .26,1 if i%2==0 else 3,50) for i in range(4)]
for i in range(24): u=T['out']+.6+i*.29; sq(u,[96,98,100,103][i%4],.035,.1,.25,pan=-.4)   # 现画的小声音
# 它起跳，颜色漫开
sq(T['sun']-.7,72,.6,.25,.25,sl=19); nz(T['sun'],.25,.4,8,14)
for i in range(30): sq(T['sun']+i*.045,[60,64,67,72,76,79,84][i%7]+12*(i//10),.09,.2,.25,pan=np.sin(i)*.6,wet=.5)
# 日落：长音，不赶
S=T['sun']+1.5; b=.42
for k,(c,m) in enumerate([([48,55,64,67],'76:3 74:1'),([53,57,65,69],'72:2 69:2'),([50,57,65,69],'77:3 76:1'),([55,59,65,67],'74:4'),([52,59,64,67],'79:2 76:2'),([53,57,65,69],'81:3 79:1')]):
    tt=S+k*4*b; tri(tt,c[0],b*3.8,.45); [sq(tt+i*b/2,c[1+[0,1,2,1][i%4]]+12*(i%8>3),b*.45,.1,.25,dec=5,pan=(-1)**i*.4,wet=.4) for i in range(8)]; u=tt
    for tok in m.split(): a,d=tok.split(':'); sq(u,int(a),float(d)*b*.95,.24,.5,vib=.3,pan=.1,wet=.35); u+=float(d)*b
for i in range(8): nz(T['hero']+i*.19,.03,.16,6,60,.6-i*.05)
M.put(S,bp(R.normal(0,1,(int((T['end']-S)*SR),2)),250,1400,1)*(.5+.5*np.sin(np.arange(int((T['end']-S)*SR))/SR*1.3))[:,None]*.022,1,0,.1)  # 海
for i,m in enumerate((91,96,100)): sq(T['star']+i*.08,m,.3,.16,.25,dec=8,wet=.6)
for i,(m,d) in enumerate(((72,.1),(76,.1),(79,.1),(84,.7))): sq(T['save']+i*.11,m,d,.3,.5,wet=.3); sq(T['save']+i*.11,m-5 if i<3 else 76,d,.16,.25)
tri(T['save']+.33,48,1.6,.5); sq(T['save']+.9,67,.9,.14,.25,dec=1.5); sq(T['save']+.9,72,.9,.14,.25,dec=1.5)
M.out(H+'/out/music.wav',room=.9,tone=5000,fade=.5,drive=1.0,gain=.62)
