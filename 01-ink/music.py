# 《剑客》换真乐器：一支低音竖笛当箫，一张筝，大鼓、手鼓、响棒、木鱼。竹林里就这几样，每一样都等着别人先说。
# 曲子原创。开头是羽调（D F G A C），坐下来以后同一句换成宫调（D E F# A B）——人没变，雨停了。
# 出刀以后是真的没有声音：32.75 秒到 34.4 秒，波形就是零。
#   全部 VCSL（Versilian Studios），CC0；筝用校过音的映射。
import os,sys,json; H=os.path.dirname(os.path.abspath(__file__)); L=os.path.expanduser('~/.earshot/samples/'); os.environ['EARSHOT_HOME']=L
sys.path[:0]=[os.path.join(H,'..','lib'),os.path.join(H,'..','lib')]
import numpy as np
from snd import bp,lp,hz
from earshot import Band,level,ride
from earshot.band import room,master,write,SR
D=52; b=Band(D,2,seed=417); R=np.random.default_rng(417); VC=L+'VCSL/'; ST=VC+'Idiophones/Struck Idiophones/'
# ── 两份小映射：大鼓只录了一个键，拉高拉低当一组鼓；筝往下移九个半音，箱子大一圈，像琴
bd=VC+'Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_v'; s='<global>\nloop_mode=one_shot\n'
for lo,hi,v in((0,45,2),(46,80,3),(81,108,5),(109,127,7)):
    for a in(1,2): s+=f'<region> sample={bd}{v}_rr{a}_Sum.wav lokey=36 hikey=84 pitch_keycenter=60 lovel={lo} hivel={hi} seq_length=2 seq_position={a}\n'
open(H+'/out/drum.sfz','w').write(s)
s=open(L+'_tuned/dan-tranh.sfz').read().replace('sample=../','sample='+L).replace('ampeg_release=0.300000','ampeg_release=0.9\ntranspose=-9'); open(H+'/out/qin.sfz','w').write(s)
open(H+'/out/ling.sfz','w').write(f'<region> sample={ST}Finger Cymbals/Fing_Cymb.wav lokey=80 hikey=112 pitch_keycenter=103 tune=20 loop_mode=one_shot\n')   # 指镲原来是 G，调到 A
b.add('sao','recorder-bass'); b.add('zh','dan-tranh'); b.add('zm','dan-tranh'); b.add('qin',H+'/out/qin.sfz'); b.add('drum',H+'/out/drum.sfz'); b.add('hand','frame-drum'); b.add('ki','claves'); b.add('wood','woodblock'); b.add('fc',H+'/out/ling.sfz'); b.add('cy','cymbal'); b.add('cl','crash-cymbals'); b.add('clap','hand-claps'); b.add('trem',VC+'Chordophones/Zithers/Dan Tranh - Tremolo.sfz')
def drum(t,v,k=60): b.note('drum',t,k,.6,v,.003)
def hand(t,v,k=61): b.note('hand',t,k,.8,v,.004)
def ki(t,v,k=60): b.note('ki',t,k,.3,v,.002)
def wood(t,v,k=60): b.note('wood',t,k,.3,v,.002)
def qin(t,p,v=.5,d=3.5): b.note('qin',t,p+9,d,v,.004); b.score[-1][1]=p; b.score[-1][3]='low'
def zh(t,p,v=.45,d=2.4): b.note('zh',t,p,d,v,.005,part='string')
ZM=[]
def zm(t,p,v=.55,d=1.4,press=0,after=.10,hold=.5): t+=.018; ZM.append((t,p,d,v)); b.note('zm',t,p,d,v,.004,part='melody'); press and slide('zm',t+after,press,.12,hold)
def slide(n,t,c,up=.12,hold=.5):                                # 左手按弦：推上去，或者松下来
    for k in range(13): b.bend(n,t+up*k/12,c*k/12)
    b.bend(n,t+up+hold,0)
SAO=[]
def sao(*q): SAO.extend(q)
# ── 0–4 一滴墨。鼓，空，箫头一句
drum(.5,.85,50); qin(.56,38,.55,4.5)
sao((1.30,69,.52,.52),(1.85,72,.24,.5),(2.12,74,1.15,.62)); ki(3.2,.42); ki(3.6,.34); [ki(3.78+i*.055,.16+.05*i) for i in range(4)]
# ── 4–8.5 斗笠转，走路。脚步是拍子，手鼓只跟着重的那只脚
for i in range(9): (hand(4+i*.5,.46 if i%4==0 else .34,61 if i%4==0 else 65) if i%2==0 else None)
qin(4,38,.5); sao((4.52,72,.42,.52),(5.0,69,.40,.5),(5.5,67,1.05,.56))
qin(6.5,43,.42); [zm(t,p,v,1.6,pr) for t,p,v,pr in((6.55,69,.5,0),(7.05,67,.44,0),(7.32,65,.46,0),(7.60,62,.54,0))]; zh(7.62,50,.36)
# ── 一脚踩进水里
drum(8.92,1.,46); hand(8.92,.8)
# ── 十七个人，一人一鼓，越来越密
LAND=[0,.5,1,1.25,1.5,1.75,1.875,2,2.125,2.25,2.25,2.375,2.5,2.5,2.625,2.625,2.75]; KEY=[55,58,53,60,56,62,54,59,64,52,61,57,63,55,60,53,50]
for i,q in enumerate(LAND): drum(9.5+q,.40+.028*i,KEY[i]); (hand(9.5+q+.01,.35+.02*i,62 if i%2 else 65) if i>5 else None)
qin(9.5,38,.5); qin(10.5,39,.46); [zh(t,p,.42+.05*i,.5) for i,(t,p) in enumerate(((11.0,50),(11.5,51),(11.75,53),(12.0,56)))]
for i,t in enumerate((12.5,13.0,13.5)): drum(t,.92,48+2*i); b.note('cl',t+.02,61+i%2,.7,.55+.12*i,.002)       # 刀、人、手：三下
# ── 14 全场等他。眼镜湿的
wood(14.12,.42); wood(14.62,.36,62); zm(15.05,62,.42,.5,-150,.03)
for t,p in((15.52,57),(16.1,56)): zh(t,p,.38,1.2)                                                                # 看不清：两个音贴得很近
[zm(16.47+i*.055,p,.36+.03*i,.9) for i,p in enumerate((62,65,67,69,74))]                                          # 擦开了
# ── 17.5 围上来，撞一下，眼镜往下滑
for i in range(4): drum(17.5+i*.25,.42+.1*i,58)
qin(17.5,38,.48); qin(18.0,41,.48)
drum(18.6,1.,48); hand(18.62,.8); b.note('cl',18.62,61,.6,.7)
zm(19.02,69,.46,.32,-200,.04,.12); b.bend('zm',19.33,0); [zm(19.36+i*.075,p,.5-.03*i,.35) for i,p in enumerate((74,72,69,67,65,62))]; wood(19.86,.5,61)
# ── 20 上面打成一片，底下一个人在摸眼镜。上面：鼓和刀；底下：筝踮着脚
for t in(20.0,21.0,22.0): drum(t,.72,54)
for t in(20.5,20.75,21.5,21.75,22.5): drum(t,.42,63)
for t in(20.38,20.88,21.38,21.88,22.38,22.75,22.88): hand(t,.42,65)
for t,v,k in((20.2,.6,61),(20.7,.5,62),(21.2,.45,61),(22.2,.42,62)): b.note('cl',t,k,.5,v)
for t,p,v in((21.0,62,.5),(21.25,65,.46),(21.5,67,.5),(22.0,69,.52),(22.25,67,.46),(22.5,65,.46),(22.75,62,.5)): zm(t,p,v,.45)
for t,p in((20.0,38),(20.5,38),(21.0,38),(22.0,43),(22.5,41)): qin(t,p,.46,.7)
# ── 23 手伸过来。打架的声音退到外面去，只剩小动静
hand(23.12,.6,62); zm(23.5,74,.42,.5,180,.05); hand(23.6,.40,65); hand(23.78,.40,65); [zh(23.93+i*.06,p,.42,1.6) for i,p in enumerate((69,74,81))]
drum(24.6,1.,45); wood(24.6,.9); wood(24.63,.6,62)                                                               # 一抬头，磕上了
# ── 26 戴上了，看清了。然后雨点一颗一颗又来
[zh(26.05+i*.075,p,.42+.03*i,2.) for i,p in enumerate((57,62,66,69,74))]; b.note('fc',26.45,105,1.2,.5); sao((26.45,78,.42,.46))
for i,q in enumerate((.92,1.06,1.16,1.24,1.32,1.40)): wood(26+q,.34+.05*i,60)
zm(27.62,62,.46,.8,-130,.06); qin(28.05,37,.55,1.2); drum(28.06,.5,50)
# ── 29 一圈刀。弦抖着，板子越敲越急，忽然没了
drum(29.0,.8,46); b.note('trem',29.02,50,.95,.6); [ki(29+(1-(1-i/14)**1.7)*.95,.22+.03*i,60) for i in range(14)]
drum(30.0,.46,46); drum(30.5,.36,46); ki(30.85,.62,61)                                                           # 心跳两下，刀出鞘一寸
# ── 31.5 一
drum(31.80,.9,41); b.note('cy',31.78,72,.5,.8,.0)
# 33–37 他砍的是雨。什么都没有。
# ── 37 擦眼镜。换成大调的头三个音
for t,p,v in((37.55,50,.36),(38.05,57,.36)): zh(t,p,v,2.6)
[zm(38.80+i*.07,p,.40+.03*i,1.8) for i,p in enumerate((62,66,69,74))]; b.note('fc',39.12,105,1.5,.45)
# ── 39.5 啊，衣服。十七个人一起拍脑门，然后跑
for i in range(5): b.note('clap',40.2+i*.028,61,.2,.75-.06*i,.003); 
wood(40.2,.7); [zh(40.2+i*.015,p,.5,.5) for i,p in enumerate((69,74,78))]
RUN=[74,0,76,78,81,0,78,76, 74,71,74,76,74,71,69,0, 74,0,76,78,81]                                                # 同一句，跑起来的样子
for i in range(21):
    t=40.7+i*.125; f=np.interp(i,[0,2,14,20],[.85,1,.95,.62])
    if i%4==0: drum(t,.62*f,60)
    if i%4 in(2,3): hand(t,.52*f,65 if i%4==3 else 64)
    if RUN[i]: zm(t,RUN[i],.60*f+.06*(i%4==0),.5)
    if i%4==0: zh(t,[50,57,55,57,50,57][i//4],.44*f,.6)
# ── 43.5 坐下来
for t,p,v in((43.6,38,.46),(45.75,43,.42),(47.7,45,.42),(49.55,38,.46)): qin(t,p,v,4)
for t,p,v in((44.05,57,.34),(44.45,62,.32),(46.2,59,.32),(46.6,62,.32),(48.3,57,.28),(50.0,57,.32),(50.35,62,.30),(50.72,66,.32)): zh(t,p,v,3)
sao((44.30,69,.52,.54),(44.85,71,.25,.52),(45.12,74,1.10,.62),(46.52,71,.42,.56),(46.98,69,.34,.52),(47.36,66,.95,.56),(48.62,69,.40,.52),(49.06,66,.28,.5),(49.38,64,.30,.5),(49.72,62,1.55,.56))
b.note('fc',48.05,105,2,.42); hand(45.58,.40,63); wood(50.75,.5,62)
# ── 渲染。箫：起音从下面顶上来，长音稳一会儿再晃，越晃越开；气息自己推
b.sing('sao',SAO,scoop=130,vibrato=34,lag=.02); n=int(b.dur*SR)//64*64; x=np.arange(n)/SR; I=lambda *p:np.interp(x,*np.array(p,float).reshape(-1,2).T)[:,None]
S=ride(b.render('sao'),SAO,12); g=np.zeros(n)
for t,p,d,v in SAO: t+=.02; g=np.maximum(g,np.interp(x,[t-.02,t+.07,t+d*.5,t+d,t+d+.2],[0,.8,1,.6,0]))
S*=g[:,None]; S+=bp(R.normal(0,1,(n,2)),1100,3600,1)*np.sqrt(sum(np.interp(x,[t,t+.05,t+.16,t+d,t+d+.1],[0,1,.35,.2,0]) for t,p,d,v in SAO))[:,None]*.0035*np.abs(S).max()/.1   # 气声，紧挨着箫
dry=np.zeros((n,2)); wet=np.zeros((n,2))
def put(y,w,pan=0): y=y*np.array([1-max(0,pan),1+min(0,pan)]); dry[:]+=y; wet[:]+=y*w
put(level(S,1.5),.50,.06); zq=ride(b.render('zm'),ZM,14); zq+=.7*bp(zq,260,1000,1); put(level(zq,.8),.26,-.06); put(level(b.render('zh'),-5),.28,-.14); q=b.render('qin'); q+=1.6*bp(q,60,260,1); put(level(q,-6),.26,-.1)
put(level(b.render('drum'),-6.),.30); put(level(b.render('hand'),-9),.24,.1); put(level(b.render('ki'),-8),.45,.2); put(level(b.render('wood'),-7),.32,.05)
put(level(b.render('fc'),-9),.6,.12); put(level(b.render('cl'),-9),.34); put(level(b.render('cy'),-7),.4); put(level(b.render('clap'),-7),.2); put(level(b.render('trem'),-8),.3,-.1)
# ── 雨、水、风、布：用噪声算的，压在下面
Z=.11
def fx(t,y,v,pan=0,w=.2): i=int(t*SR); y=(y if y.ndim==2 else y[:,None])*np.array([1-max(0,pan),1+min(0,pan)])*v*Z; k=min(len(y),n-i); dry[i:i+k]+=y[:k]; wet[i:i+k]+=y[:k]*w
def T(d): k=int(d*SR); return k,np.arange(k)/SR
def splash(t,v,pan=0): k,y=T(.4); fx(t,bp(R.normal(0,1,k),500,5000,1)*np.exp(-y/.06)*np.clip(y/.006,0,1),v,pan,.25)
def whoosh(t,v,pan=0,d=.32): k=int(d*SR); y=np.linspace(0,1,k); fx(t,bp(R.normal(0,1,k),600,5000,1)*np.exp(-((y-.55)/.2)**2),v,pan,.15)
def drip(t,f,v,pan=0,w=1.5): k,y=T(.22); fx(t,np.sin(2*np.pi*f*(y+1.5*y*y))*np.exp(-y/.032)*np.clip(y/.0015,0,1),v,pan,w)
z=R.normal(0,1,(n,2)); rain=(bp(z,900,7500,1)+.8*bp(z,250,900,1))*I(0,0,3.9,0,4.3,.7,9.5,.85,12.4,.95,15.48,.95,15.53,.35,16.45,.35,16.6,.55,17.48,.55,17.53,.9,22.95,.9,23.05,.6,24.45,.6,24.55,.9,26.4,.55,27,.8,29,.95,30,.75,30.9,.35,31.4,0,46.6,0,48.4,.42,52,.34); dry+=rain*Z*.24
splash(.5,.7)
for i in range(9): splash(4+i*.5,.22+.10*(i%2==0),(-1)**i*.3)
splash(8.92,1.6); splash(8.99,.9,.4); [splash(9.5+q,.42,R.uniform(-.8,.8)) for q in LAND]
k,y=T(.42); fx(16.40,bp(R.normal(0,1,k),900,3200,1)*np.sin(np.pi*y/.42)**1.5*(1+.5*np.sin(2*np.pi*38*y)),.55,0,.1)                 # 抹一把镜片
for t,p in((20.1,-.5),(20.6,.5),(21.1,-.6),(22.1,.6)): whoosh(t,.7,p)
splash(18.62,.7); splash(19.88,.5); splash(23.12,.8,-.3); splash(24.66,.6)
[drip(26+q,1500-90*i,.45,R.uniform(-.4,.4),.3) for i,q in enumerate((.92,1.06,1.16,1.24,1.32,1.40))]; drip(14.36,1250,.5,-.2,.5); drip(14.88,1020,.5,.2,.5)
whoosh(31.60,2.2,-.2,.42); k,y=T(.6); fx(31.80,bp(R.normal(0,1,k),300,4500,1)*np.exp(-y/.10),1.9,.2,.2)                               # 一刀
for t,f,v,p in((34.42,1250,.9,-.3),(35.5,990,.75,.3),(36.4,1420,.6,-.1)): drip(t,f,v,p)
for i in range(6): k,y=T(.17); fx(37.3+i*.24,bp(R.normal(0,1,k),1500,4600,1)*np.sin(np.pi*y/.17),.42,(-1)**i*.2,.15)                    # 布擦镜片
for i in range(17): splash(40.72+i*.155,.30*np.interp(i,[0,12,16],[1,.8,.35]),R.uniform(-.8,.8))
whoosh(45.2,.5,.2,.5)
# ── 房间；出刀后一切断掉，连回声也断
gate=I(0,1,32.35,1,32.75,0,34.38,0,34.40,1,51.3,1,51.98,0,60,0); m=(dry+room(wet*I(0,1,32.1,1,32.4,0,34.38,0,34.4,1,60,1),2.0,4600))*gate
m=master(m[:D*SR],-17.); m[int(32.75*SR):int(34.38*SR)]=0; os.makedirs(H+'/out',exist_ok=True); write(H+'/out/music.wav',m); json.dump(sorted([s for s in b.score if s[3] in('melody','low','string')]),open(H+'/out/score.json','w'))
print('每半秒',[round(float(20*np.log10(np.sqrt((m[i*SR//2:(i+1)*SR//2]**2).mean())+1e-6))) for i in range(D*2)])
