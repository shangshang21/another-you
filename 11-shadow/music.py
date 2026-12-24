# 《断了一根签子》换真乐器。皮影班子就几个人：一把二胡，一把月琴（里拉琴用指甲弹，低八度再当一把阮），一个人管所有的木头和铜，一面堂鼓。
# 旋律是原来那条，D 宫五声，120 拍，正好落在二胡的音域里。时间跟 src/6a-early.js 的 T 对着。
# 老虎的吼、哈欠、吓一跳，都是二胡滑出来的——戏台上本来就这么干。没有合成乐器；布、灯、呼噜、台下的笑是算出来的，压在后面。
#   二胡 aliexpress-erhu，CC0；里拉琴 Cithara Barbarica（Karoryfer），CC0；锣、镲、木鱼、响棒、木裂鼓、鞭板、刮瓜、大鼓 VCSL，CC0
import os,sys,json; H=os.path.dirname(os.path.abspath(__file__)); L=os.path.expanduser('~/.earshot/samples/'); os.environ['EARSHOT_HOME']=L
sys.path[:0]=[os.path.join(H,'..','lib'),os.path.join(H,'..','lib')]
import numpy as np
from snd import bp,lp,hz
from earshot import Band,level,ride
from earshot.band import room,master,write,SR
D=48; B=.5; b=Band(D,2,seed=960); R=np.random.default_rng(960); VC=L+'VCSL/'; ST=VC+'Idiophones/Struck Idiophones/'
# ── 小映射：堂鼓＝大鼓拉高；小锣、大锣＝同一面锣拉高十五个、五个半音；星星＝指镲调到 D
bd=VC+'Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_v'; s='<global>\nloop_mode=one_shot\n'
for lo,hi,v in((0,45,2),(46,80,3),(81,108,5),(109,127,7)):
    for a in(1,2): s+=f'<region> sample={bd}{v}_rr{a}_Sum.wav lokey=36 hikey=84 pitch_keycenter=60 lovel={lo} hivel={hi} seq_length=2 seq_position={a}\n'
open(H+'/out/drum.sfz','w').write(s)
open(H+'/out/luo.sfz','w').write(f'<global>\nloop_mode=one_shot ampeg_sustain=0 amp_veltrack=90\n<region> sample={ST}Gong 2/hit_light1.mp3 key=60 pitch_keycenter=45 ampeg_decay=1.3\n<region> sample={ST}Gong 2/hit_full1.mp3 key=62 pitch_keycenter=57 ampeg_decay=3.2\n<region> sample={ST}Gong 2/hit_full2_loudest_ST.mp3 key=64 pitch_keycenter=62 ampeg_decay=4.5\n')
open(H+'/out/star.sfz','w').write(f'<region> sample={ST}Finger Cymbals/Fing_Cymb.wav lokey=80 hikey=112 pitch_keycenter=103 tune=20 loop_mode=one_shot\n')
b.add('es',L+'aliexpress-erhu/Programs/03-erhu_short.sfz',cc=[(21,0),(1,110)]); b.add('er',L+'aliexpress-erhu/Programs/04-erhu_marcato.sfz',cc=[(21,0),(1,110)]); YQ=L+'cithara-barbarica/Programs/03-cithara_barbarica_nail.sfz'
b.add('yq',YQ); b.add('ym',YQ); b.add('ruan',YQ); b.add('yx',L+'cithara-barbarica/Programs/05-cithara_barbarica_nail_muted.sfz')
b.add('wood','woodblock'); b.add('ban','claves'); b.add('slit','slit-drum'); b.add('drum',H+'/out/drum.sfz'); b.add('luo',H+'/out/luo.sfz'); b.add('da',H+'/out/luo.sfz'); b.add('bo','crash-cymbals'); b.add('star',H+'/out/star.sfz'); b.add('slap',ST+'Slapstick.sfz'); b.add('guiro','guiro')
def raw(n,t,k,p,d,v,part,hu=.004): b.note(n,t,k,d,v,hu); b.score[-1][1]=p; b.score[-1][3]=part
def yq(t,p,v=.5,d=1.3): raw('yq',t,p-12,p,d,v,'yueqin')
YM=[]
def ym(t,p,v=.6,d=1.2): t+=.015; YM.append((t,p,d,v)); raw('ym',t,p-12,p,d,v,'melody')
def ruan(t,p,v=.5,d=1.5): raw('ruan',t,p+2,p,d,v,'ruan')                                  # 低八度，后面再把音高放下来
def yx(t,p,v=.5): raw('yx',t,p-12,p,.3,v,'mute')
def wood(t,v,k=60): b.note('wood',t,k,.2,v,.003)
def ban(t,v): b.note('ban',t,61,.2,v,.003)
def gu(t,v,k=70): b.note('drum',t,k,.5,v,.003)
def luo(t,v): b.note('luo',t,60,1.2,v,.002); [b.bend('luo',t+.01*i,150*(1-np.exp(-i/9))) for i in range(45)]; b.bend('luo',t-.01,0)      # 小锣往上翘
def daluo(t,v,k=62): b.note('da',t,k,3,v,.002); [b.bend('da',t+.015*i,-170*(1-np.exp(-i/14))) for i in range(60)]; b.bend('da',t-.01,0)      # 大锣往下沉
def bo(t,v,k=61): b.note('bo',t,k,.8,v,.002)
def star(t,p,v): b.note('star',t,p,2,v)
def me2(t,v=.5,a=78,c=81): yx(t,a,v); yx(t+.13,c,v)                                       # 小橙块：闷着弦的两下
ER=[]                                                                                      # 二胡：(秒, 音, 秒长, 轻重)
def er(t,txt,v,k=B,leg=.96):
    for w in txt.split():
        p,d=w.split(':'); d=float(d)*k; (ER.append((t,int(p),d*leg,v*(1.06 if d>=.45 else .96))) if p!='r' else 0); t+=d
    return t
T1='78:1 76:.5 78:.5 81:1 78:1'; T2='76:.5 78:.5 76:.5 74:.5 71:2'
# ── 1 擦火，灯亮
luo(.62,.30); yq(1.0,69,.42); yq(1.25,74,.46); wood(1.5,.35)
# ── 2 一件一件铆上，嗒嗒嗒嗒
for i,t in enumerate((1.62,1.75,1.87,2.0,2.12,2.25,2.5)): wood(t,.55,62 if i%2 else 60); yq(t,(66,69,71,74,76,78,81)[i],.42+.02*i,.6)
me2(2.62-.13,.5); gu(2.76,.72,74); luo(2.76,.42); [ban(2.88+i*.0625,.26+.05*i) for i in range(4)]; [yq(3.12+.012*i,p,.6,.7) for i,p in enumerate((66,74,81))]; bo(3.12,.5)
# ── 3 每晚一出，打虎
def show(t,v=1.):
    for i,(lo,hi) in enumerate(((50,(66,69)),(57,(66,69)),(54,(69,74)),(57,(66,69)),(55,(67,71)),(57,(64,69)),(50,()))):
        ruan(t+i*B,lo,.50*v) if i%2==0 or i==5 else None; [yq(t+(i+.5)*B+.008*j,p,.34*v,.3) for j,p in enumerate(hi)]
    for i in(0,2,4,6): ban(t+i*B,.36*v)
def hits(t,k=1.,v=1.):
    g=lambda u:t+u*k; luo(g(.5),.5*v); gu(g(.5),.6*v); gu(g(1.52),.62*v); wood(g(1.62),.5*v); wood(g(1.78),.42*v,62)
    for i,u in enumerate((2.25,2.5,2.75)): gu(g(u),(.70+.08*i)*v,74-2*i); wood(g(u),.55*v,62)
    bo(g(2.75),.45*v); daluo(g(3.0),.62*v); gu(g(3.1),.85*v,64); luo(g(3.22),.45*v)
er(er(3.5,T1,.62),'76:.5 78:.5 76:.5 74:.5 71:.5 74:.7',.62); show(3.5); hits(3.5)
# ── 4 签子。木头吱一声，竹节一走一响
b.note('guiro',7.12,62,.35,.7); b.note('guiro',7.5,62,.3,.6); b.note('guiro',7.8,60,.3,.55); wood(7.42,.35); me2(7.66,.4)
for i in range(4): wood(8+i*.25,.62 if i%2==0 else .5,60 if i%2==0 else 62); yq(8+i*.25,(66,74,69,78)[i],.5,.5)
# ── 5 一晚比一晚快
er(9.0,'78:1 76:.5 78:.5 81:1 78:1',.6,.25); er(er(10.0,'78:1 76:.5 78:.5 81:1 78:1',.64,.19),'76:.5 78:.5',.64,.13)
for i in range(4): ruan(9+i*.25,(50,57,54,57)[i],.44,.3); yq(9.125+i*.25,69,.34,.2)
for i in range(4): ruan(10+i*.19,(50,57,54,57)[i],.46,.25); yq(10.095+i*.19,69,.36,.2)
hits(9-.45/2.85,1/2.85,.72); [(gu(t,v,74),wood(t,.42,62)) for t,v in((10.,.55),(10.2,.55),(10.45,.62),(10.58,.62),(10.7,.7))]; daluo(10.84,.5)
# ── 6 吼（下面用二胡滑）→ 哈欠 → 拳头没到，先躺下了
[wood(t,.3) for t in(11.87,11.95)]; gu(12.14,.62,66); wood(12.24,.38,62); me2(12.30,.36)
# ── 7–8 今晚。推，推，推——断
luo(12.5,.34); [gu(12.75+i*.0833,.24+.035*i,74) for i in range(9)]; [wood(13.52+i*.045,.24+.07*i,61 if i%2 else 60) for i in range(4)]
b.note('slap',13.75,60,.4,1.,0); wood(13.75,.9,62); gu(13.75,.8,78)
# ── 9 静。只有铆钉
for i,t in enumerate((14.62,15.1,15.57,16.06)): wood(t,.66*(.88**i),62)
gu(14.84,.40,80); wood(15.2,.38); wood(15.58,.36); yq(15.82,69,.50,.7); yq(16.12,68,.50,.9); [yx(16.55+i*.12,p,.62-.04*i) for i,p in enumerate((76,74,71))]
# ── 10 凑过来，张大嘴……尾巴从后面绕上来
[gu(17.05+i*.25,.26-.03*i,66) for i in range(3)]; [yx(17.95+i*.05,p,.30+.03*i) for i,p in enumerate((64,66,69,71,74,76,78))]; wood(18.05,.34); me2(18.36,.38,76,78)
# ── 11 咚。咚。咚。
for i,t in enumerate((19,19.5,20)): b.note('slit',t,60,.5,.95,0); b.note('slit',t+.004,61,.4,.8,0); gu(t,.55,76)
[wood(20.25+i*.0625,.24+.08*i) for i in range(4)]
# ── 12 翻、翻、翻、倒。谢幕
for i,t in enumerate((20.55,20.74,20.93)): wood(t,.55,60 if i%2 else 62); yq(t,(81,76,71)[i],.5,.3)
daluo(21.36,.85,64); gu(21.36,1.,60); bo(21.36,.7,62)
[yq(21.88+.01*i,p,.62,.8) for i,p in enumerate((66,74,78,81))]; luo(21.88,.6); bo(21.88,.55); er(21.88,'78:.5 81:.5 78:.5 76:.5 74:.95',.68); gu(22.0,.6); gu(22.25,.6); gu(22.5,.75,66); [ruan(t,p,.5,.6) for t,p in((21.88,50),(22.38,50))]
# ── 13 散场。拿签子的人睡着了
er(23.38,'71:1 69:.5 66:.5 64:1',.42); ruan(23.38,55,.36,1.6); ruan(24.38,52,.34,1.2); gu(24.92,.6,56)
# ── 14 签子一根根放下。他闭上眼，等着散架
wood(25.12,.5); wood(25.46,.3,62); wood(25.56,.5); [wood(25.62+i*.055,.28+.05*i,60 if i%2 else 62) for i in range(6)]; gu(25.98,.5,78); wood(26.0,.55,62); [wood(26.12+i*.13,.22*(.8**i)) for i in range(3)]
yq(26.66,69,.46,1.2)
# ── 15 它在底下顶着
me2(27.15,.55); me2(27.62,.42,76,78)
# ── 16 自己走。头两步月琴一个人，后来二胡进来
[yq(28.55+i*.12,p,.42,.8) for i,p in enumerate((66,69,74,76))]
ym(29.5,78,.66); ym(30.0,76,.60,.5); ym(30.25,78,.62,.5); gu(29.5,.36,76); wood(29.5,.4,62); gu(30,.36,76); wood(30,.36)
er(er(30.5,'81:1 78:1',.56),'76:.5 78:.5 76:.5 74:.5 71:1.4',.62)
[ruan(30.5+i*.5,p,.46) for i,p in enumerate((50,57,55,59))]; [(wood(30.5+i*.25,.34 if i%2==0 else .24,60 if i%2==0 else 62)) for i in range(7)]; [yq(30.75+i*.5,p,.32,.3) for i,p in enumerate((69,69,71,71))]; me2(31.95,.36)
# ── 17 布到头了
for i in range(13): yq(32.42+i*.07,(66,69,74,78)[i%4]+(3 if i>8 else 0)*(i%4==3),.26+.035*i,.4)
b.note('ban',33.33,60,.2,.95,0)
# ── 18 有了前后。几个人把力气都使出来
daluo(33.62,.7,64); gu(33.62,.85,54)
for i,p in enumerate((66,69,74,78,81)): yq(33.72+i*.055,p,.44,1.2)
er(er(34.0,T1,.74),'76:.5 78:.5 76:.5 74:.5 71:1 74:.5 76:.45',.76)
for k,(r,c) in enumerate(((50,(66,69,74)),(54,(66,69,74)),(55,(67,71,74)),(57,(64,69,73)))):
    t=34+k; ruan(t,r,.62,1.6); ruan(t+.5,(57,57,59,52)[k],.48,.9); gu(t,.55,62); gu(t+.5,.30,74); (bo(t,.34) if k in(0,2) else None)
    for j in range(8): yq(t+j*.125,(c+(c[1],))[(0,1,2,1,3,1,2,1)[j]],.42 if j%4==0 else .32,.4)
    ban(t+.5,.30)
# ── 19 离灯近，影子就大
me2(38.2,.4); daluo(38.5,.95,64); gu(38.5,1.,50); [wood(38.82+i*.075,.42+.02*i,60 if R.random()<.5 else 62) for i in range(9)]; gu(39.62,.6,66); wood(39.63,.45,62); me2(39.82,.5); me2(40.06,.36,81,78)
# ── 20 布上有个洞
ym(40.55,78,.5,1.); ym(41.05,76,.46,1.); ym(41.55,81,.54,2.); yq(41.57,69,.36,2.); ruan(41.55,50,.40,2.4); star(41.62,98,.55); star(42.15,105,.40)
# ── 21 灯要灭。断的那根，拿来拨灯
wood(43.72,.26); me2(43.60,.34,76,74); wood(44.02,.42,62); wood(44.5,.40)
[yq(44.56+i*.04,p,.44+.02*i,1.6) for i,p in enumerate((66,69,74,76,78,81))]; star(44.62,98,.6); luo(44.58,.22)
# ── 22 灯亮着，影子都在
er(45.0,'78:1 76:.5 74:.5 71:1 74:2.9',.50)
for t,p,v in((45,50,.46),(46,55,.42),(46.5,57,.40),(47,50,.44)): ruan(t,p,v,2)
for t,p in((45.5,69),(46.25,71),(46.75,69),(47.25,66),(47.5,69)): yq(t,p,.30,1.4)
me2(47.45,.40)
# ══ 渲染
n=int(b.dur*SR)//64*64; x=np.arange(n)/SR; I=lambda *p:np.interp(x,*np.array(p,float).reshape(-1,2).T)[:,None]
dry=np.zeros((n,2)); wet=np.zeros((n,2)); LEN=n
def put(y,w,pan=0): y=y*np.array([1-max(0,pan),1+min(0,pan)]); dry[:len(y)]+=y[:n]; wet[:len(y)]+=y[:n]*w
# 二胡：长弓那套录音要三分之一秒才拉到位、才准，走旋律一律用顿弓的，很短的用短弓的；每个键偏多少先校回来；两个音不能叠着按，一叠它就换成慢吞吞的连弓；弓自己推，滑音自己加，长音晚一点再揉
TUNE={64:-5,65:-5,66:-5,67:23,68:8,70:-13,71:-5,72:-20,74:3,76:-12,78:2,79:5,80:38,81:13}; end=-9
for i,(t,p,d,v) in enumerate(ER):
    nm='er' if d>.16 else 'es'; t+=.018; fresh=t-end>.12; end=t+d; nx=ER[i+1][0] if i+1<len(ER) else 99; b.ev[nm]+=[(t-.015,1,p-12,100),(min(t+d+.05,nx-.01),0,p-12,0)]; b.score.append([round(t,3),p,round(d,3),'melody'])
    c=(-90 if fresh else 55*np.sign(ER[i-1][1]-p) if d>.3 else 0)
    for k in range(int((d+.05)/.01)): q=k*.01; b.bend(nm,t-.018+q,c*np.exp(-q/.028)-TUNE.get(p,0)+22*np.clip((q-.20)/.25,0,1)*np.sin(2*np.pi*5.6*q)*(d>.3))
E_=b.render('er')+b.render('es'); g=np.zeros(n)
for i,(t,p,d,v) in enumerate(ER):
    t+=.018; tied=i+1<len(ER) and ER[i+1][0]+.018-(t+d)<.08; g=np.maximum(g,np.interp(x,[t-.02,t+.01,t+.07,t+d*.6,t+d,t+d+(.05 if tied else .16)],[0,.95,1,.9,.75 if tied else .5,0]))
E_=ride(E_,[(t,p,d,v) for t,p,d,v in ER],14)*g[:,None]; E_=E_-.45*bp(E_,2600,6500,1)+.9*bp(E_,380,950,1); echo=I(0,.22,33.4,.22,33.6,.62,37.8,.62,38.3,.3,44.9,.3,45.2,.42,50,.42)
E_=level(E_,1.5); dry+=E_; wet+=E_*echo
# 二胡滑大的：先拉一个长音，再把录音当橡皮筋拽
src=Band(5,1); src.add('e','erhu',cc=[(21,0),(1,110)]); src.note('e',.1,69,4.5,.8,0); S0=src.render('e').mean(1)[int(.35*SR):]; S0=S0/np.sqrt((S0[:SR]**2).mean())*.1
def pull(t,d,curve,v,trem=0,growl=0,w=.3):                                                # curve: [(秒, 真实音高), …]
    k=int((d+.12)*SR); y=np.arange(k)/SR; m=np.interp(y,*np.array(curve,float).T); pos=np.cumsum(2**((m-69)/12)); z=np.interp(pos,np.arange(len(S0)),S0)
    z*=np.clip(y/.04,0,1)*np.where(y>d,np.exp(-(y-d)/.035),1)*(1-trem*.5+trem*.5*np.sin(2*np.pi*12*y))*(1-growl*.6*(np.sin(2*np.pi*33*y)>0))
    i=int(t*SR); z=np.c_[z,z]*v; dry[i:i+k]+=z; wet[i:i+k]+=z*w
pull(.42,1.05,[(0,62),(.75,69),(1.05,69)],.34)
for t,k,v in((3.5+.55,1.,.6),(8.98,.35,.4),(9.95+.12,.3,.4)): pull(t,.40*k+.05,[(0,47),(.12*k,51),(.4*k,46)],v,0,1)        # 老虎一吼
pull(11.02,.27,[(0,46),(.1,51),(.27,49)],.65,0,1); pull(11.33,.78,[(0,62),(.32,73),(.45,73),(.78,57)],.62)                        # 吼着吼着成了哈欠
pull(12.75,.98,[(0,64),(.98,74)],.42,1)
pull(17.02,.80,[(0,50),(.8,51)],.42,1)                                                                                   # 凑过来
for a,z,v in((18.54,18.92,.36),(19.14,19.44,.40),(19.64,19.94,.44)): pull(a,z-a,[(0,62),(z-a,74)],v)                     # 尾巴把手提起来
pull(28.1,.36,[(0,62),(.36,71)],.28); pull(32.38,.93,[(0,66),(.93,76)],.44,.8)
pull(38.5,.45,[(0,45),(.45,44)],.45,0,1); pull(38.76,.16,[(0,70),(.1,85),(.16,84)],.5)                                  # 弹起来
pull(41.55,1.3,[(0,69),(1.3,69)],.11,0,0,.8); pull(43.05,.98,[(0,74),(.3,74),(.98,69.5)],.30,1)                         # 灯小下去，弦在抖
# 阮：同一把琴，高两个半音弹、放慢到低八度，最低的 D 就够得着了
RR=2**(14/12)
Q=Band(D/1,4,seed=3); Q.add('r',YQ)
for t,o,k,v in b.ev['ruan']: Q.ev['r'].append((t/RR,o,k,v))
Q.dur=D+4; Rn=Q.render('r')
b2=np.stack([np.interp(np.arange(n)/RR,np.arange(len(Rn)),Rn[:,c]) for c in(0,1)],1)
Rn=b2+.8*bp(b2,90,300,1)
ymr=ride(b.render('ym'),YM,14)
put(level(ymr,.5),.35,-.05); put(level(b.render('yq'),-6),.26,.22); put(level(Rn,-6),.2,-.22); put(level(b.render('yx'),-7),.2,.3)
put(level(b.render('wood'),-9),.18,-.15); put(level(b.render('ban'),-13),.2,.3); put(level(b.render('slit'),-3),.18); put(level(b.render('drum'),-7),.2,.05)
put(level(b.render('luo'),-9),.3,.12); put(level(b.render('da'),-6),.35,.05); put(level(b.render('bo'),-12),.25,.2); put(level(b.render('star'),-11),.6,.15); put(level(b.render('slap'),0),.12); put(level(b.render('guiro'),-9),.15,.15)
# ══ 布、灯、人
Z=.11
def fx(t,y,v,pan=0,w=.25): i=int(t*SR); y=y[:,None]*np.array([1-max(0,pan),1+min(0,pan)])*v*Z; k=min(len(y),n-i); dry[i:i+k]+=y[:k]; wet[i:i+k]+=y[:k]*w
def tt(d): return np.arange(int(d*SR))/SR
def whoosh(t,d,a,c,v,pan=0): y=tt(d); z=R.normal(0,1,len(y)); k=y/d; fx(t,(bp(z,max(60,a*.6),a*1.7,1)*(1-k)+bp(z,max(60,c*.6),c*1.7,1)*k)*np.sin(np.pi*k)**1.3,v,pan)
def ha(t,f0,v,pan,m,sp):                                                                  # 台下的笑：隔着人、隔着布，听个大概
    for i in range(m): y=tt(.11); f=f0*(1-.045*i)*(1+.08*np.exp(-y/.02)); ph=2*np.pi*np.cumsum(f)/SR; q=sum(np.sin(h*ph)/h for h in range(1,12)); q=lp(bp(q,600,1300,1)+bp(R.normal(0,1,len(y)),900,2600,1)*.35,1700); fx(t+i*sp,q*np.sin(np.pi*np.clip(y/.11,0,1))**.8,v*(1-.12*i),pan,.9)
def crowd(t,d,v,den): [ha(t+R.uniform(0,d),R.uniform(300,600),v*R.uniform(.5,1),R.uniform(-.8,.8),int(R.integers(2,6)),R.uniform(.11,.16)) for _ in range(int(d*den))]
def snore(t,v): y=tt(.7); fx(t,lp(R.normal(0,1,len(y)),520,2)*(.5+.5*np.sin(2*np.pi*(26+5*y)*y))*np.sin(np.pi*y/.7)**1.4,v,.3); y=tt(.5); fx(t+.72,bp(R.normal(0,1,len(y)),500,1700,1)*np.sin(np.pi*y/.5),v*.3,.3)
y=tt(.34); fx(.10,bp(R.normal(0,1,len(y)),1800,6500,1)*np.exp(-y/.09)*np.clip(y/.01,0,1),1.1); whoosh(.30,.8,250,900,.8)
whoosh(4.5,.5,500,1800,.5); crowd(6.55,.4,.12,9)
whoosh(12.0,.16,900,400,.5); whoosh(14.03,.4,900,300,.35)
for i,t in enumerate((19,19.5,20)): crowd(t+.10,.22,.16+.08*i,14)
[whoosh(t,.16,1200,500,.45) for t in(20.55,20.74,20.93)]; crowd(21.5,.3,.16,16); crowd(21.95,.95,.32,18); crowd(22.8,.7,.16,9)
[fx(22.75+R.uniform(0,1.2),lp(R.normal(0,1,900),500)*np.exp(-np.arange(900)/260),.5,R.uniform(-.9,.9)) for _ in range(14)]
snore(23.55,1.7); snore(24.12+.05,1.9); whoosh(24.55,.35,500,150,.6)
[whoosh(t,.3,900,250,.35) for t in(25.12,25.56)]
whoosh(32.6,.72,300,2600,.8); whoosh(33.5,.6,300,1500,.7); whoosh(38.05,.45,120,500,.9); whoosh(39.52,.1,800,300,.5)
y=tt(1.05); fx(43.0,bp(R.normal(0,1,len(y)),300,1600,1)*(R.random(len(y)//400+1).repeat(400)[:len(y)])*np.interp(y,[0,.9,1.05],[1,.2,0]),.35); whoosh(44.53,.5,500,2400,1.1)
g=I(0,1,13.70,1,13.75,1,33.36,1,33.42,0,33.495,0,33.5,1,47.2,1,47.98,0,60,0); m=(dry+room(wet,1.0,4400))*g
# 断的那一下：所有的声音跟着断，只留木头裂开的那点尾巴
c=I(0,1,13.744,1,13.746,1,13.95,1,14.0,.55,14.6,.8,14.62,1,60,1); m=master((m*c)[:D*SR],-17.)
os.makedirs(H+'/out',exist_ok=True); write(H+'/out/music.wav',m); json.dump(sorted([q for q in b.score if q[3] in('melody','yueqin','ruan')]),open(H+'/out/score.json','w'))
print('每半秒',[round(float(20*np.log10(np.sqrt((m[i*SR//2:(i+1)*SR//2]**2).mean())+1e-6))) for i in range(D*2)])
