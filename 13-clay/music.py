# 《黏土人》配乐：手掌大的声音，都在桌面上。A 小调，一百二十拍，旋律用原来那条（原创）。
#   被人一格一格挪着的时候：卡林巴，一个音是一格，弹完就断；垫的是三弦小琴和姆比拉琴。贴嘴、揭嘴用真的弹腮帮子，捏身体用真的拍肚皮。
#   那个人睡着：全停。
#   自己动起来：头一回出现连着的声音，一支陶笛。陶笛也是泥捏的。低音提琴和拍手也到这儿才进来。
#   卡林巴、姆比拉琴、三弦小琴、陶笛、沙锤、木鱼、箱鼓等 VCSL（Versilian Studios），CC0；拍腿弹腮 body_percussion（见目录 body 一条）；低音提琴 Sneakybass（Karoryfer），CC0
# 快门、自拍的嘀嘀、灯的嗡嗡、鸟是算出来的，压低了。用 ~/work/ears/v/bin/python 跑。
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); os.environ['EARSHOT_HOME']=os.path.expanduser('~/.earshot/samples'); sys.path.insert(0,os.path.join(H,'..','lib'))
from snd import *; from earshot import Band,level,ride; from earshot.band import aweight,room,master,write,lufs
D=49; M=Mix(D,24); R=M.rng; X=lambda d:np.arange(int(d*SR))/SR; SC=[]; os.makedirs(H+'/out',exist_ok=True)
_c={}
TN={'kalimba':{**dict.fromkeys((59,60,61,62),-9),**dict.fromkeys((63,64),15),**dict.fromkeys((65,66,67),13),**dict.fromkeys((68,69),6),**dict.fromkeys((70,71,72),-3),**dict.fromkeys((73,74),19),**dict.fromkeys((75,76),27),**dict.fromkeys((77,78,79),-7),**dict.fromkeys((80,81,82),7)},'mbira':{48:36,50:-22,52:16,53:17,55:10,57:19,59:31,60:30}}   # 量出来的偏差，逐键校回去
def one(inst,p,vel,d=1.2,cents=0,ref=.027):
    k=(inst,p,vel,d,cents)
    if k not in _c:
        q=Band(d,1.6); q.add('x',inst); q.bend('x',0,cents-TN.get(inst,{}).get(p,0)); q.note('x',.03,p,d,vel,0); y=next(y for y in(q.render('x') for _ in range(9)) if np.abs(y).max()>1e-4); w=aweight(y.mean(1)); i=int(.02*SR); y=y*ref/np.sqrt((w[i:i+int(.22*SR)]**2).mean()); y[-3000:]*=np.linspace(1,0,3000)[:,None]; _c[k]=y
    return _c[k]
def hit(inst,t,p,v,db=0,pan=0,wet=.15,part=None,d=1.2,cents=0,cut=9):
    y=one(inst,p,round(float(np.clip(.35+.6*v,.3,.95)),1),d,cents); y=y*np.interp(np.arange(len(y))/SR,[0,cut+.03,cut+.12],[1,1,0])[:,None]
    M.put(t-.03+(R.normal(0,.0025) if part else 0),y,10**((db+20*np.log10(max(v,.02)/.5))/20),pan,wet)
    if part: SC.append([round(t,3),p,round(min(d,cut),3),part])
ka=lambda t,p,v=.5,pan=-.08,part='kalimba',cents=0,cut=9,wet=.2:hit('kalimba',t,p,v,3,pan,wet,part,1.4,cents,cut)
st=lambda t,p,v=.35,pan=.25,part='strum',cut=9:hit('strumstick',t,p,v,-4,pan,.18,part,1.2,0,cut)
mb=lambda t,p,v=.45,part='mbira',cents=0:hit('mbira',t,p,v,-4,-.2,.12,part,1.,cents)
bo=lambda t,k,v=.5,pan=0,db=-4:hit('body',t,k,v,db,pan,.12)          # 拍肚皮 42–45，拍胸 46–48，弹腮 52/54，打响指 56/57，跺脚 40
pop=lambda t,v=.5,pan=0,k=54:bo(t,k,v,pan,-3)
wd=lambda t,v=.3,k=60,pan=0:hit('woodblock',t,k,v,-6,pan,.15)
cl=lambda t,v=.3,k=60,pan=0:hit('claves',t,k,v,-8,pan,.15)
F=.055
def shut(t,v=.5,pan=0):                                    # 快门：啪—嗒。去掉刺耳的那一截
    for dt,f,g in((0,1700,1),(.055,1150,.7)): x=X(.07); M.put(t+dt,lp(bp(R.normal(0,1,len(x)),f*.6,f*2.6,1)*np.exp(-x/.009)+np.sin(2*np.pi*f*.33*x)*np.exp(-x/.012)*.5,4000)*g,v*F*2.9,pan,.10)
    cl(t,.12*min(1.4,v*1.6),61,pan)
def squish(t,v=.5,k=1.,pan=0):                             # 噗叽：湿的那一层是算的，肉的那一层是真拍的肚皮
    x=X(.16); e=np.clip(x/.008,0,1)*np.exp(-x/.04); w=lp(R.normal(0,1,len(x)),1300*k,2)*(.6+.4*np.sign(np.sin(2*np.pi*(38+90*x)*x))); M.put(t,(w*1.6+np.sin(2*np.pi*np.cumsum((380*np.exp(-x/.05)+130)*k)/SR)*.6)*e,v*F*1.8,pan,.10); bo(t,(42,43,44,45)[int(k*10)%4],v*.8,pan,-6)
def swish(t,d,v=.12,a=900,b=5200,pan=0): x=X(d); u=x/d; M.put(t,bp(R.normal(0,1,len(x)),a,b,1)*np.sin(np.pi*u**.7)**1.6,v*F*2.2,pan,.25)
def tok(t,f=900,v=.2,pan=0,d=.02): x=X(.12); M.put(t,(np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.71*x))*np.exp(-x/d),v*F*2,pan,.2)
TUNE='76:1 72:.5 69:.5 71:1 72:1 74:1 71:.5 67:.5 69:2 72:1 76:.5 81:.5 79:1 76:1 74:.5 76:.5 74:.5 71:.5 72:2'
def tune(t0,f,B=.5,a=0,b=99):
    u=0
    for k in TUNE.split():
        m,d=k.split(':'); d=float(d)
        if a<=u<b: f(t0+(u-a)*B,int(m),d*B)
        u+=d
CH=[(57,[60,64]),(55,[59,62]),(53,[60,65]),(55,[59,65])]
# ━━ 1 捏：一拍一下
for t,k in((.42,1),(.75,1.25),(1.0,.8)): squish(t,.62,k)
for i in range(6): t=1.333+i/6; squish(t,.22,1.5+.1*(i%3),(-1)**i*.35); ka(t,[57+12,72,76,72,76,79][i],.26+.02*i,(-1)**i*.3)
cl(2.5,.34,60); cl(2.75,.40,61); squish(3.0,.4,1.5); squish(3.25,.45,1.1); pop(3.42,.5); pop(3.75,.6,0,52); [ka(3.5+i*.125,m,.34+.03*i) for i,m in enumerate((69,72,76,81))]
# ━━ 2 挪：放进去，咔嚓；放进去，咔嚓
for i in range(4): t=4+i*.5; squish(t+.08,.38,1+.1*i,.25); shut(t+.333,.55,-.1); mb(t,[57,52,57,55][i],.46)
for i in range(2): t=6+i*.5; squish(t+.08,.34,1.2,.2); shut(t+.333,.6); mb(t,[57,52][i],.48); st(t+.25,64,.24)
for i in range(3): t=7+i/3; squish(t+.05,.32,1.3,.2); shut(t+.1667,.6); mb(t,[57,59,60][i],.50)
[wd(7.667+i/12,.12+.03*i,60,.3) for i in range(4)]
# ━━ 3–4 旋律第一遍：一个音一格，弹完就按住
def comp(t0,bars,v=.30):
    for i in range(bars):
        lo,c=CH[i%4]; t=t0+i*2; mb(t,lo,.46); mb(t+1,lo-5 if lo-5>=48 else lo,.38); [st(t+q*.5+.25,m,v*(1 if q%2 else .8),cut=.16) for q in range(4) for m in c]; [hit('shaker',t+q*.25,66 if q%2==0 else 67,.16 if q%2 else .10,-7,.35,.08) for q in range(8)]
tune(8,lambda t,m,d:ka(t,m,.58,part='melody',cut=min(d*.8,.36)),a=0,b=8); comp(8,2); [wd(8+i*.5+.04,.12,60,-.3) for i in range(4)]
squish(10.42,.3,1.4,.2); tune(10.75,lambda t,m,d:ka(t,m,.50,part='melody',cut=min(d*.8,.36)) if t<12.4 else None,a=8,b=12)
for i in range(3): t=10.75+i*.4375; squish(t+.25,.24,1.3); pop(t+.4375,.62,.05,(52,54,52)[i])                                   # 换嘴：弹腮帮子
# ━━ 5 半夜：音越弹越低，越弹越晚。座钟
for i in range(9): wd(12.5+i*.5,.20 if i%2==0 else .14,60+2*(i%2==0),-.5)
def drunk(t,m,d): k=(t-12.6)/5; ka(t+R.uniform(0,.05)*k*2,m,.50-.08*k,part='melody' if k<.3 else 'drunk',cents=round(-100*k*R.uniform(.5,1.15)))
tune(12.6,drunk,B=.62,a=0,b=7.6); [mb(12.6+i*1.24,[57,55,53,52][i],.38,cents=-18*i) for i in range(4)]
squish(12.75,.4,1.); pop(12.92,.4); squish(13.33,.5,.8); pop(13.5,.3,0,52)
squish(14.17,.4,1.2); squish(14.5,.4,.9); pop(14.67,.7); pop(15.17,.28,0,53)
for i in range(6): t=16.167+i*.3333; hit('body',t,51,.34,-5,.1,.12); squish(t+.03,.14,.7)                                      # 顶在杯子上走不动
# ━━ 6 倒
for i,m in enumerate((69,67,64)): t=17.6+i*.45+i*i*.05; ka(t,m,.44-.07*i,part='drunk',cents=-60-50*i)
swish(18.35,.25,.10,300,1800); hit('cajon',18.5,60,.3,-6); swish(18.72,.28,.26,200,1500)
hit('bass-drum',19.0,60,.95,2,0,.35); bo(19.0,40,.9,0,-1); hit('cajon',19.02,60,.9,-2,0,.3)
[(wd if i%2 else cl)(19.12+i*.055,.30-.025*i,60+i%2,R.uniform(-.7,.7)) for i in range(8)]; hit('triangle',19.30,64,.10,-10,.4,.4)
x=X(25-19.2); M.put(19.2,(np.sin(2*np.pi*100*x)+.5*np.sin(2*np.pi*200*x)+.35*np.sin(2*np.pi*300*x)+.2*np.sin(2*np.pi*500*x))*(1+.12*np.sin(2*np.pi*1.7*x))*np.clip(x/.6,0,1)*np.clip((5.8-x)/.8,0,1),.0022,-.45,.15)
for i in range(3): t=19.5+i*1.75; y=X(1.5); M.put(t,lp(R.normal(0,1,len(y)),520,2)*np.sin(np.pi*y/1.5)**2,.016,.5,.35)
tok(20.17,3300,.34,0,.03); [tok(20.62+[0,.13,.21,.26][i],3600-120*i,.20-.04*i,.2,.02) for i in range(4)]; swish(20.3,.45,.07,1500,7000); bo(20.76,46,.34,0,-7)
# ━━ 7 愣：眼珠左，右。揭下来，贴回去
pop(22.0,.24,-.3,53); pop(22.5,.24,.3,55); [cl(22.75+i*.17,.10) for i in range(2)]
swish(23.05,.12,.08); x=X(.22); M.put(23.17,(np.sin(2*np.pi*np.cumsum(240+900*(x/.22)**2)/SR)*np.sin(np.pi*x/.22)*.4+lp(R.normal(0,1,len(x)),1500,2)*(x/.22)),.02,0,.12); squish(23.5,.42,1.); pop(23.52,.7)
pop(24.0,.4,0,53); [wd(24.17+i*.055,.14+.02*i,60+i%2,.2) for i in range(5)]; squish(24.5,.45,.8); swish(24.67,.4,.09,1200,6000); ka(24.6,64,.28); ka(24.725,69,.30)
# ━━ 8 自己按快门：第一下没按动
bo(25.42,43,.4,.3); bo(25.46,42,.3,.3); pop(25.8,.24,.3,53); bo(26.17,43,.4,.3); hit('guiro',26.2,61,.10,-10,.3,.1)
pop(26.42,.34,.3,52); swish(26.45,.4,.10,900,4000,.3)
for i,t in enumerate((26.917,27.583,28.083,28.5,28.875)): shut(t,.95,.2); squish(t,.22,1.2,.3); wd(t+.17,.26,60,-.3); mb(t+.17,[57,55,53,55,52][i],.46); ka(t+.17,[69,71,72,74,76][i],.50+.02*i,part='melody',cut=.30); (pop(t-.33,.2,.3,53) if i else None)
# ━━ 9 六个碎步，一滑，没有格子了
for i in range(6): wd(29+i*.125,.24+.02*i,60+i%2); ka(29+i*.125,[64,67,69,71,72,74][i],.30+.03*i,cut=.12)
swish(29.75,.7,.24,1200,8000)
bd=Band(D,2,seed=24); bd.add('oc','ocarina'); bd.add('bass','upright-bass'); OC=[]; BN=[]
def onset(p): y=np.abs(one('ocarina',p,.6,.8).mean(1)); e=np.sqrt(np.convolve(y*y,np.ones(441)/441,'same')); return float(np.clip(np.argmax(e>.4*np.median(e[int(.4*SR):int(.75*SR)]))/SR-.03,0,.12))
def oc(notes,t0=0,lag=.012):                             # 陶笛：手指不抬干净，音和音之间是滑过去的
    for i,(t,p,d,v) in enumerate(notes):
        t=t0+t+lag; o=onset(p); s=t-o; pr=notes[i-1] if i and abs(notes[i-1][0]+notes[i-1][2]-notes[i][0])<.06 else None; g=np.clip((pr[1]-p)*42,-190,190) if pr else -70
        bd.note('oc',s,p,d+o+(.03 if i+1<len(notes) else .0),v,.003,'melody'); [bd.bend('oc',s+k*.008,g*max(0,1-max(0,k*.008-o*.6)/.075)+(13*np.sin(2*np.pi*4.9*k*.008)*np.clip((k*.008-.4)/.4,0,1))) for k in range(int((d+o)/.008))]; OC.append((t,p,d,v)); SC.append([round(t,3),p,round(d,3),'melody'])
oc([(0,76,.5,.70),(.5,72,.25,.58),(.75,69,.25,.54),(1.0,71,.5,.62),(1.5,72,.46,.64),(2.0,74,.5,.70),(2.5,71,.25,.58),(2.75,69,1.12,.62),
    (4.0,72,.5,.66),(4.5,76,.25,.68),(4.75,81,.25,.80),(5.0,79,.5,.80),(5.5,76,.46,.70),(6.0,74,.25,.66),(6.25,76,.25,.68),(6.5,79,.62,.74)],30)
for i,(r,f,c) in enumerate(((33,40,[60,64,69]),(31,38,[59,62,67]),(29,36,[60,65,69]))):
    t=30+i*2
    for b,m,v in((0,r,.72),(.75,f,.50),(1.0,r+12 if r<33 else r,.62),(1.75,r+(2 if i==1 else -1) if i<2 else 31,.50)): bd.note('bass',t+b,m,.42,.35+.7*v,.003); BN.append((t+b,m,.42,v)); SC.append([round(t+b,3),m,.42,'bass'])
    for k in range(8): p=(c+[c[1]+12])[(0,1,2,3,2,1,2,1)[k]]; st(t+k*.25,p,.34 if k%2==0 else .26,.28)
    for k in range(8): hit('shaker',t+k*.25,66 if k%2==0 else 67,.20 if k%2 else .13,-7,.4,.08)
    for k in(1,3): hit('hand-claps',t+k*.5,60,.34,-7,-.25,.2); bo(t+k*.5,56,.30,.2,-6)
    for k in(0,1.0): bo(t+k,46,.50,0,-5)
tune(30,lambda t,m,d:ka(t,m,.40,part='kalimba'),a=0,b=12)
for a,m in((1.75,79),(3.25,76),(3.5,79),(3.75,81)): ka(30+a,m,.34,.4)
bd.note('bass',36,36,.9,.8,.003); BN.append((36,36,.9,.45)); SC.append([36,36,.9,'bass'])
[st(36+i*.045,m,.30,(i-3)*.12) for i,m in enumerate((48,55,60,64,67,72,76))]; hit('hand-claps',36.0,60,.30,-7); swish(35.6,1.2,.10,800,5000); bo(37.0,42,.3,-.1); bo(37.08,43,.24,.2)
# ━━ 10 那颗星。一根弦
for t,m,v in((37.4,76,.44),(37.9,72,.38),(38.15,69,.36),(38.4,71,.40),(38.65,72,.42),(39.0,74,.40),(39.4,69,.44)): ka(t,m,v,part='melody',wet=.45)
mb(39.4,57,.32)
# ━━ 11 盖被子；嘀，嘀，嘀嘀嘀
for i in range(4): swish(40+i*.26,.24,.10,500,3500,-.3+i*.15)
bo(41.05,46,.36,.2,-6); [bo(41.32+i*.22,44,.18,.1,-7) for i in range(2)]
for t,m in((40.2,72),(40.7,76),(40.95,81),(41.2,79),(41.7,76)): ka(t,m,.42,part='melody')
def beep(t): x=X(.075); M.put(t,(np.sin(2*np.pi*1975*x)+.2*np.sin(2*np.pi*3950*x))*np.minimum(1,np.minimum(x/.004,(.075-x)/.004)),.013,.1,.12)
for t in(42.2,42.62,42.95,43.18,43.34,43.46,43.55,43.63): beep(t)
[wd(42.25+i*.11,.26,60+i%2,.35-.03*i) for i in range(8)]; pop(43.17,.4,0,52); squish(43.45,.34,1.3,.2); shut(43.75,1.2); [st(43.75+i*.02,m,.42) for i,m in enumerate((48,60,64,67,72))]
# ━━ 12 早上。陶笛回来，吹最后半句
def bird(t,v=.07,pan=0,k=1): n=int(.11*SR); y=np.arange(n)/SR; [M.put(t+j*.14,np.sin(2*np.pi*np.cumsum(3300*k+900*np.sin(2*np.pi*9*y+j)+4000*y)/SR)*np.sin(np.pi*y/.11),v,pan,.9) for j in range(3)]
for t,p,k in((44.1,.6,1),(44.9,-.5,1.2),(46.6,.7,1),(47.9,-.4,1.1)): bird(t,.0032,p,k)
swish(44.5,.12,.07,400,2500); swish(44.75,.12,.07,400,2500); swish(44.98,.4,.12,300,2800)
tune(45.0,lambda t,m,d:ka(t,m,.48,part='melody'),a=0,b=4); mb(45,57,.36); mb(46,52,.30); mb(47,55,.36)
oc([(0,74,.25,.56),(.25,71,.27,.52),(.52,71,.46,.50),(1.0,72,.86,.58)],47.0)
[st(48.0+i*.05,m,.36,(i-2)*.15) for i,m in enumerate((48,55,60,64))]; ka(48.02,72,.34); squish(47.67,.16,1.5,.3); squish(47.92,.16,1.6,.3); pop(48.41,.24,-.1,53); pop(48.58,.26,.2,55)
# ── 混
O=ride(bd.render('oc'),OC,14,0); Q=ride(bd.render('bass'),sorted(BN),14,0); Q=Q-.6*lp(Q,95,1); x=np.arange(len(O))/SR
M.put(0,level(O,2.2)*np.interp(x,[40,45],[1,.62])[:,None],1,-.04,.34); M.put(0,level(Q,-12),1,.04,.08)
Y=M.dry+.45*room(M.wet,.7,5000); Y*=np.interp(np.arange(len(Y))/SR,[29.6,30,36.8,37.4],[.95,1,1,.95])[:,None]; Y=master(Y[:int(D*SR)],ceiling=.78); t=np.arange(len(Y))/SR; Y*=np.interp(t,[0,.005,D-.45,D-.02],[0,1,1,0])[:,None]
write(H+'/out/music.wav',Y); json.dump(sorted(SC),open(H+'/out/score.json','w')); print('响度',round(lufs(Y),1)); print('每秒',[round(float(20*np.log10(np.sqrt((Y[i*SR:(i+1)*SR]**2).mean())+1e-6))) for i in range(D)])
