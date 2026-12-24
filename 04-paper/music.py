# 《守塔人》配乐：手摇钟叠钟琴当八音盒，竖琴，弦乐群；鲸是大提琴群加低音提琴，一弓拉到底，中间全靠滑。降 E 大调，三拍，原创。
#   手摇钟、钟琴、竖琴、音树 VCSL（Versilian Studios），CC0；弦乐 VSCO 2 CE（Versilian Studios），CC0；鼓刷 Swirly Drums（Karoryfer），CC0
# 灯每转半圈是一小节（画面里灯的角度 = 1.15t + 0.6），所以每小节第一拍光正好扫到最宽。八音盒的调子，后来鲸用自己的嗓子唱了一遍：它听了三十年。
# 用 ~/work/ears/v/bin/python 跑。
import sys,os,json,re; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); os.environ['EARSHOT_HOME']=os.path.expanduser('~/.earshot/samples'); sys.path.insert(0,os.path.join(H,'..','lib'))
from snd import *; from earshot import Band,level,ride; from earshot.band import aweight,room,master,write,lufs,loud
from scipy.ndimage import gaussian_filter1d
D=40; BAR=np.pi/1.15; B=BAR/3; T0=(np.pi-.6)/1.15; M=Mix(D,7702); R=M.rng; os.makedirs(H+'/out',exist_ok=True)
tb=lambda k,b=0: T0+k*BAR+b*B
def wide(name,src):                        # 同一套录音，把弯音的范围放宽到上下一个八度，才滑得出鲸
    s=open(os.path.join(os.environ['EARSHOT_HOME'],'VSCO-2-CE',src),encoding='utf-8',errors='ignore').read().replace('\\','/'); s=re.sub(r'default_path=',lambda m:'default_path='+os.path.join(os.environ['EARSHOT_HOME'],'VSCO-2-CE')+'/',s); s=s.replace('<global>','<global>\nbend_up=1200\nbend_down=-1200',1); f=f'{H}/out/{name}.sfz'; open(f,'w').write(s); return f
b=Band(D,2,seed=77)
b.add('harp','concert-harp'); b.add('gliss','concert-harp'); b.add('tree','mark-tree'); b.add('brush','brush-kit')
b.add('vn','violins'); b.add('va','violas'); b.add('vc','cellos'); b.add('cb','contrabass')
b.add('wc',wide('whale-cello','CelloEnsSusVib.sfz')); b.add('wb',wide('whale-bass','ContrabassSusVB.sfz'))
_c={}
def one(inst,p,d=1.6,vel=.5,ref=.027):     # 单独弹一个音，量一遍响度，推到一样重：录音里每个键轻重差得远
    if (inst,p,d,vel) not in _c:
        q=Band(d,2.2); q.add('x',inst); q.bend('x',0,-12 if inst=='glockenspiel' else 0); q.note('x',.03,p,d,vel,0); y=next(y for y in(q.render('x') for _ in range(9)) if np.abs(y).max()>1e-4); w=aweight(y.mean(1)); i=int(.03*SR); e=np.sqrt((w[i:i+int(.35*SR)]**2).mean()); y=y*ref/e; y[-4000:]*=np.linspace(1,0,4000)[:,None]; _c[inst,p,d,vel]=y
    return _c[inst,p,d,vel]
def hit(inst,t,p,v,db=0,pan=0,wet=.3,part='x',d=1.6,cut=9.):
    y=one(inst,p,d,round(.3+.5*v,1)); M.put(t-.03,y*np.interp(np.arange(len(y))/SR,[0,cut,cut+.25],[1,1,0])[:,None],10**((db+(v-.5)*18)/20),pan,wet); b.score.append([round(t,3),p,d,part])
def box(t,p,v=.5,part='melody',cut=9.):
    hit('hand-chimes',t,p,v,4+(1.5 if p==84 else 4 if p>84 else 0),.10,.42,part,1.6,cut)
    if p>=79: hit('glockenspiel',t,p,v,-7,.16,.6,'box',1.2,cut)
def harp(t,p,v=.4,d=2.2,part='harp'): b.note('harp',t,p,d,v,.006,part)
def pad(name,t,ps,d,v): [b.note(name,t,p,d,v,.02,'pad') for p in ps]
# ── 一层一层翻开：三个音，灯还没亮
box(1.0,70,.34); box(1.62,75,.40); box(tb(0),79,.50); harp(tb(0),51,.36); harp(tb(0)+.05,58,.30); harp(tb(0)+.10,63,.30)
for i,p in enumerate((51,55,58,60,63,67,70,72,75,79,82,84,87)): b.note('gliss',3.55+i*.068,p,1.2,.22+.014*i,.003,'harp')
# ── 每晚照样点灯
CH={1:(39,58,63,67),2:(44,56,63,68),3:(46,58,62,65)}
def bar(k,v=1.,arp=(.5,1.5)):
    c=CH[k] if k in CH else CH[{11:1,12:2}[k]]; harp(tb(k),c[0],.34*v,2.0)
    for q in arp: harp(tb(k,q),c[2],.17*v); harp(tb(k,q)+.03,c[3],.19*v)
TUNE={1:((0,79,.56),(1,82,.50),(2,87,.60)),2:((0,84,.58),(2,80,.46)),3:((0,82,.54),(1,77,.44),(2,74,.40))}
for k in(1,2,3): bar(k); [box(tb(k,q),p,v) for q,p,v in TUNE[k]]
harp(tb(1,2.5),70,.22); harp(tb(2,2.5),72,.20)
pad('va',tb(2)-.1,(56,63),BAR+.1,.22); pad('va',tb(3),(58,62),BAR*.72,.22); pad('vc',tb(2)-.1,(44,),BAR+.1,.22); pad('vc',tb(3),(46,),BAR*.72,.20)
# ── 星星灭了一颗，又一颗：本来该响的地方不响
harp(tb(4),39,.36,3); box(tb(4),79,.42); box(tb(4,1),82,.36); box(tb(5),84,.28)
# ── 眼睛
for i,p in enumerate((39,46,51,55,58,63,67,70,75,79,82,87)): b.note('gliss',18.14+i*.038,p,2.4,.30+.03*i,.002,'harp')
t=tb(6); harp(t,39,.62,3); box(t,79,.62); box(t+.10,87,.44); box(t+.22,91,.40)
pad('vn',t-.18,(67,70,75),BAR+.12,.42); pad('va',t-.18,(58,65),BAR+.12,.42); pad('vc',t-.18,(51,),BAR+.12,.42); pad('cb',t-.18,(39,),BAR+.12,.42)
hit('glockenspiel',20.02,99-12+4,.22,-9,.2,.6,'box',1.2)                                                    # 它眨了一下眼
# ── 整头鲸：弦乐铺开，竖琴一浪一浪
for k,cb,vc,va,vn,ar in((7,39,51,(58,63),(67,70,75),(51,58,63,67,70,75)),(8,44,51,(60,63),(68,72,75),(56,60,63,68,72,75)),(9,46,53,(58,62),(70,74,77),(53,58,62,65,70,74)),(10,36,48,(60,63),(67,72,75),(48,55,60,63,67,72))):
    t=tb(k); w=BAR+.08; vv=.50 if k<10 else .36; w=w if k<10 else 1.5
    pad('cb',t,(cb,),w,vv); pad('vc',t,(vc,),w,vv*.8); pad('va',t,va,w,vv*.8); pad('vn',t,vn,w,vv*.86)
    for i,p in enumerate(ar[:6 if k<10 else 3]): harp(t+i*B/2,p,(.40 if i==0 else .30)*(1 if k<10 else .8),1.6)
box(tb(8,1),84,.40,'answer'); box(tb(8,1.5),87,.44,'answer')
# 喷出来的一把星星
b.note('tree',25.98,62,3,.62,0,'fx')
for i,p in enumerate((87,82,91,86,94,91,87,82,79)): hit('glockenspiel',26.10+i*.15+R.uniform(-.025,.025),p,.62-.025*i,-6,(-1)**i*.45,.8,'stars',1.2)
# ── 围着灯塔睡下
for k in(11,12): bar(k,.82,(.5,1.5) if k==11 else (1.5,)); [box(tb(k,q),p,v*.84,'melody',.85 if p==80 else 9) for q,p,v in TUNE[k-10]]
hit('glockenspiel',33.62,91,.30,-9,.2,.6,'box',1.2)                                                        # 新吊下来的那颗
pad('va',tb(12)-.1,(56,63),BAR,.18); pad('va',tb(13)-.1,(55,58,63),2.6,.17)
t=tb(13); [harp(t+i*.075,p,.34-.02*i,3) for i,p in enumerate((39,51,58,63,67))]; box(t+.02,79,.44); box(tb(13,1),87,.30)
# ── 鲸：一整句只有一弓，音高自己慢慢走
def whale(pts,v,oct=12,ends=(.5,.9)):       # pts=[(秒, 听到的音高)]，两个音之间滑三分之一秒多
    a,z=pts[0][0],pts[-1][0]; x=np.arange(a,z,.01); y=np.zeros(len(x)); q=[p for _,p in pts[:-1]]
    for (s,p),(e,_) in zip(pts,pts[1:]): y[(x>=s)&(x<e)]=p
    y[x<a+.05]=q[0]; y=gaussian_filter1d(y,13,mode='nearest'); y-=5*np.exp(-(x-a)/.22); y+=.16*np.sin(2*np.pi*4.3*(x-a))*np.clip((x-a-1)/1.5,0,1)
    c=int(round(np.mean(q)));
    for nm,o in(('wc',0),('wb',-oct)):
        b.note(nm,a,c+o,z-a,v,0,'whale-low' if o else '_'); [b.bend(nm,s,100*(m-c),1200) for s,m in zip(x,y)]; b.bend(nm,z+1.2,0,1200)
    for (s,p),(e,_) in zip(pts,pts[1:]): b.score.append([round(s+.12,3),p,round(e-s-.12,3),'whale'])
    return a,z
W=[whale([(21.30,55),(tb(7,1),58),(tb(7,2),63),(tb(8),60),(tb(8,2),56),(tb(9)-.12,0)],.62),
   whale([(tb(9),58),(tb(9,1),53),(tb(9,2),50),(tb(10),55),(30.9,0)],.62),
   whale([(33.95,51),(35.3,56),(tb(12,2)+.1,53),(tb(13)+.1,51),(39.2,0)],.34)]
low=[(14.2,39),(15.5,43),(16.5,38),(17.35,0)]            # 还没看见它的时候：黑里头哼了一声
x=np.arange(14.2,17.35,.01); y=gaussian_filter1d(np.interp(x,[14.2,15.4,16.3,17.35],[36,42,43,37.5]),30); b.note('wb',14.2,39,3.15,.5,0,'hum'); [b.bend('wb',s,100*(m-39),1200) for s,m in zip(x,y)]; b.bend('wb',18.2,0,1200)
b.score=[s for s in b.score if s[3]!='_']
# ── 纸的声音：刷子在鼓皮上蹭，比算出来的噪声像纸
for i in range(6): b.note('brush',.1+i*.22,60,.32,.36-.02*i,.01,'fx')
b.note('brush',3.45,60,.9,.40,0,'fx'); b.note('brush',18.12,60,.6,.40,0,'fx')
S={k:b.render(k) for k in b.src}; N=len(S['harp']); x=np.arange(N)/SR
env=lambda *p:np.interp(x,p[::2],p[1::2])[:,None]
w=np.zeros(N)
for (a,z),(u,g) in zip(W,((.7,1),(.5,.95),(1.0,.50))): w=np.maximum(w,np.interp(x,[a,a+u,(a+z)/2,z-.7,z+.35],[0,.85*g,g,.8*g,0]))
hum=env(14.2,0,16.2,1,17.0,.7,17.45,0); w=gaussian_filter1d(w,900)[:,None]
def put(n,db,v=1.,pan=0,wet=.3): M.put(0,level(S[n],db)*v,1,pan,wet)
put('harp',-8,1,-.18,.34); put('gliss',-8,env(0,.8,10,.8,17,1),-.10,.45); put('tree',-14,1,.2,.5); put('brush',-13,1,-.1,.15)
put('vn',-11.5,1,-.22,.5); put('va',-12,1,.14,.5); put('vc',-13,1,.2,.4); put('cb',-17,1,.1,.25)
low_=S['wb']; S['wb']=low_*(x<20)[:,None]; put('wb',-9,hum,0,.6); S['wb']=low_*(x>=20)[:,None]; put('wb',-15,w,.05,.35); put('wc',2.0,w,-.08,.55)
# 喷水的那口气，压得很低
n=int(1.5*SR); y=np.arange(n)/SR; M.put(25.8,bp(R.normal(0,1,n),500,4000,1)*np.exp(-((y-.35)/.26)**2),.010,-.2,.5)
X=M.dry+.62*room(M.wet,2.0,4600); X=X[:int(D*SR)]; X=master(X); t=np.arange(len(X))/SR; X*=np.interp(t,[0,.01,D-.9,D-.03],[0,1,1,0])[:,None]
write(H+'/out/music.wav',X); json.dump(sorted(b.score),open(H+'/out/score.json','w')); print('响度',round(lufs(X),1)); print('每秒',[round(float(20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6))) for i in range(D)])
