# 《夜班员》配乐：144 拍，F 大调。八个人的老剧场小乐队，外加他的呼噜。旋律是原来那条，原创。
#   立式钢琴、低音响板、木琴、竖笛（滑哨）、玩具火车汽笛 VCSL（Versilian Studios），CC0
#   单簧管、直筒弱音小号、长号、大号、大管 VSCO 2 CE（Versilian Studios），CC0
#   鼓棒套鼓 Virtuosity Drums（Versilian Studios × Karoryfer），CC0     鼓刷 Swirly Drums（Karoryfer Samples），CC0
# 片头只有钢琴 → 机器哄睡（单簧管最低那一截）→ 一双一双睁眼（大号踮脚）→ 下班舞会：小号起头、单簧管抢话、第三小节全队刹住听他打呼噜 → 俯拍：小号吹舞会那条、单簧管在上面绕、长号在底下拱
# → 汽笛，全停 → 逃 → 他醒了，谁也不敢出声 → 装睡：单簧管把旋律吹到最后一个音，是他的鼻哨替它吹完的。
# 用 ~/work/ears/v/bin/python 跑。
import sys,os,re,json; os.environ['EARSHOT_HOME']=os.path.expanduser('~/.earshot/samples'); H=os.path.dirname(os.path.abspath(__file__))
for p in(os.path.join(H,'..','lib'),os.path.join(H,'..','lib'),os.path.join(H,'..','lib')): sys.path.insert(0,p)
from snd import *; from play import finish; from earshot import Band,level,ride; from earshot.band import aweight
B=60/144; D=40; M=Mix(D,1930); R=M.rng; h=np.random.default_rng(7); BD=Band(D,1.5,seed=30); os.makedirs(H+'/out',exist_ok=True)
SM=os.path.expanduser('~/.earshot/samples/')
def tight(src,rel,name):                 # VSCO 的抬键尾巴有 0.6 秒，快曲子会糊成一片；另存一份收得快的
    s=open(SM+src,newline='').read().replace('\r\n','\n').replace('\\','/'); q=re.search(r'default_path=([^\n]*)',s); a=os.path.dirname(SM+src)+'/'+(q[1] if q else ''); s=re.sub(r'default_path=[^\n]*','default_path='+a,s); s=re.sub(r'ampeg_release=[\d.]+',f'ampeg_release={rel}',s); f=f'{H}/out/{name}.sfz'; open(f,'w').write(s); return f
V='VSCO-2-CE/'; W='VCSL/'
for k,f,r in(('cs','ClarinetSus',.10),('ct','ClarinetStac',.10),('tp','TrumpetStraightMuteSus',.07),('tb','TromboneSus',.12),('tu','TubaStac',.10),('tus','TubaSus',.10),('bn','BassoonStac',.10)): BD.add(k,tight(V+f+'.sfz',r,'_'+k),64)
for k in('_cs','_ct'):                   # 单簧管 A#4 那组录音第二泛音比本音还响，听着像高了八度：不用它，拿 D5 往下匀三个键；断奏的 D4 低了 28 音分，扶正
    f=f'{H}/out/{k}.sfz'; q=open(f).read(); q=re.sub(r'(_A#4_v\d_rr\d_sum\.wav\s+)lokey=80(\s+)hikey=83',r'\1lokey=120\2hikey=120',q); q=re.sub(r'(_D5_v\d_rr\d_sum\.wav\s+)lokey=84',r'\1lokey=80',q); open(f,'w').write(re.sub(r'(stac_D4_v\d_rr\d_sum\.wav)',r'\1\ntune=26',q))
for k in('pl','pr'): BD.add(k,'upright-piano')
BD.add('xy','xylophone',64); BD.add('kit','jazz-kit',128); BD.add('br','brush-kit',128); BD.add('wb','woodblock',32); BD.add('cr','jazz-kit',64)
def onset(k,m,v,_c={}):                  # 真人吹长音，气先走、声音后到：量一量每个键晚多少，就提前多少
    q=(k,m,round(v,1))
    if q not in _c: b=Band(.8,.1); b.add('x',f'{H}/out/_{k}.sfz'); b.note('x',.1,m,.7,q[2],human=0); x=np.abs(b.render('x').mean(1)); w=int(.01*SR); e=np.sqrt(np.convolve(x*x,np.ones(w)/w,'same')); _c[q]=float(np.clip(np.argmax(e>.5*np.median(e[int(.35*SR):int(.6*SR)]))/SR-.1,.005,.2))
    return _c[q]
LEAD={'cl':[],'tp':[]}
def sw(b): return b+.12 if abs(b%1-.5)<.01 else b
def nt(k,b,m,d,v,part='chord',adv=0.): BD.note(k,b*B-adv,m,d*B,float(np.clip(v,.08,1)),human=.004,part=part)
def cl(b,m,d,v,part='melody',lag=.008):  # 单簧管：短的用断奏录音，长的用长音录音；长音起得慢，提前一点吹
    s=d*B<.3; t=b*B+lag; w=v; v=.66+.30*v; a=.018 if s else onset('cs',m,v); nt('ct' if s else 'cs',t/B,m,d*.95 if s else d+a/B,v,part,a); LEAD['cl'].append((t,m,d*B,w))
    if not s: vib('cs',t-a,d*B+a,16)
def vib(k,t,d,c,scoop=0):
    for i in range(int(d/.015)): x=i*.015; BD.bend(k,t+x,-scoop*max(0,1-x/.09)**1.5+c*np.clip((x-.22)/.3,0,1)*np.sin(2*np.pi*5.6*x))
    BD.bend(k,t+d+.06,0)
def tp(b,m,d,v,part='melody'): t=b*B+.006; nt('tp',t/B,m,d,v,part,.022); LEAD['tp'].append((t,m,d*B,v)); vib('tp',t-.022,d*B,(24 if d>=.8 else 0),70 if d>=.8 else 25)
def tbn(b,m,d,v,scoop=200): nt('tb',b,m,d,v,'brass',.05); vib('tb',b*B-.05,d*B,14,scoop)
def tuba(b,m,d=.6,v=.7): nt('tu',b,m,d,v,'bass',.03)
def mel(bar,txt,f,v,**k):
    b=bar*4
    for tok in txt.split():
        m,d=tok.split(':'); d=float(d)
        if m!='r': f(sw(b),int(m),d*.86,v*(1.06 if b%2<.01 else .93 if b%1 else 1.),**k)
        b+=d
def pr(b,m,d,v,part='melody'): nt('pr',b,m,d,v,part)
def oc(b,m,d,v): pr(b,m,d,v,'piano'); pr(b+.012,m-12,d,v*.72,'piano')      # 右手八度
def hit(k,b,n,v,d=.3): BD.note(k,b*B,n,d,float(np.clip(v+h.normal(0,.025),.05,1)),human=.004,part='drum')
KICK,SN,RIM,TOM,HT,CRASH,SPL,HH,FOOT,BELL,WH,WL=36,38,40,41,48,49,55,42,44,56,76,77
def solo(k,m,d,v=.8,curve=None):         # 单独录一个音，再照着曲线拉高拉低：滑哨、长号大滑音
    q=Band(d+.6,.2); q.add('x',k); q.note('x',.02,m,d+.4,v,human=0); x=q.render('x').mean(1); e=np.abs(x); x=x[np.argmax(e>.25*e.max()):]
    n=int(d*SR); r=2**(np.interp(np.linspace(0,1,n),*curve)/12); y=np.interp(np.cumsum(r),np.arange(len(x)),x,right=0); return y/np.abs(y).max()*np.interp(np.arange(n)/SR,[0,.012,d-.05,d],[0,1,1,0])
RS='recorder-soprano'

# ── 0–2 片头：幕前一架走音的钢琴，木鱼在它换气的地方应两下
hit('cr',0,CRASH,.48,2.5)
b=0.
for tok in '72:.5 74:.5 75:.5 76:.5 77:1 r:1 81:.5 77:.5 74:.5 72:.5 69:1 r:1 67:.5 69:.5 70:.5 71:.5 72:1 60:1'.split():
    m,d=tok.split(':'); d=float(d)
    if m!='r': pr(sw(b),int(m),d*(.8 if d<1 else .7),.62+.10*(d==1)); 
    b+=d
for b,m in((2,41),(4,46),(6,41),(8,43)): nt('pl',b,m,.7,.42,'left'); [nt('pl',b+1,n,.35,.30,'left') for n in((57,60) if m!=43 else (59,65))] if b in(2,6) else None
nt('pl',10,48,.5,.45,'left'); nt('pl',11,36,.6,.5,'left'); tuba(11,36,.6,.62)
for b,n,v in((5,62,.55),(5.62,60,.45)): hit('wb',b,n,v)
# ── 3–4 机器哐当哐当，催眠；头一点一点。单簧管用最低最暗的那一截
for i in range(16): b=12+i; q=1-.028*i; hit('kit',b,WL if i%2==0 else WH,(.40 if i%4==0 else .30)*q); (hit('kit',b,KICK,.20*q) if i%4==0 else None); (hit('br',b+.5,38,.16*q,.1) if i%2 else None)
for i in range(6): nt('pl',12+i*2,[53,48][i%2],1.5,.40-.02*i,'left'); [nt('pl',13+i*2,m,.5,.24-.01*i,'left') for m in((57,60) if i%2==0 else (58,60))]
for b,m,d,v in((12,69,1.9,.60),(14,67,.95,.56),(15,65,.95,.54),(16,62,1.9,.52),(18,60,.6,.42)): cl(b,m,d,v,lag=.03)
M_=[]                                    # 单独录的声音，最后再摆进去
def fx(t,x,db,pan=0,wet=.25): e=np.sort(aweight(x)**2); M_.append((t,x*.027*10**(db/20)/np.sqrt(e[len(e)//2:].mean()),pan,wet))     # 按人耳定音量，0 就是旋律那么响
def smear(b,d,k,m,curve,db,pan=0): fx(b*B,solo(k,m,d,.75,curve),db,pan)
smear(18.0,.30,H+'/out/_tb.sfz',57,([0,.2,1],[0,0,-9]),-3,-.1); hit('kit',18.6,KICK,.62); hit('kit',18.6,TOM,.45); hit('wb',19.0,60,.35); hit('wb',19.33,60,.22)     # 头往下一沉，磕桌上
# ── 5–6 呼噜当节拍器，眼睛一双一双睁开
def snore(b,v=-4,inn=2.,out=2.,note=76):                                    # 吸气：软腭哒哒哒；呼气：气声里带一个有调的鼻哨
    n=int(inn*B*SR); t=np.arange(n)/SR; u=t/t[-1]; f=np.cumsum((25+7*u)*(1+.12*lp(R.normal(0,1,n),9)*40).clip(.6,1.4))/SR; g=((1-f%1)**2.6); e=np.sin(np.pi*u**.8)**1.3; z=R.normal(0,1,n)
    s=(bp(z,170,420,1)*1.5+bp(z,650,1150,1)*.9+bp(z,1900,2700,1)*.30)*g*e+bp(z,500,2500,1)*e*.05; fx(b*B,s,v,0,.12)
    n=int(out*B*SR); t=np.arange(n)/SR; u=t/t[-1]; e=np.sin(np.pi*u**.6)**1.3; p=note+np.interp(u,[0,.16,.8,1],[-5,0,0,-6])+.16*np.sin(2*np.pi*5.2*t); w=np.sin(2*np.pi*np.cumsum(hz(p))/SR); z=bp(R.normal(0,1,n),500,2300,1)
    fx((b+inn)*B,w*e*(1+lp(R.normal(0,1,n),30)*4).clip(.5,1.4)*.13+z*e*.13+bp(z,hz(note)*.94,hz(note)*1.06,1)*e*.5,v-1.5,0,.25)
for b in(20,24): snore(b,-2)
for b,m,n in((22,84,62),(23,88,62),(24.5,81,60),(25.5,79,60)): nt('xy',b,m,.3,.62,'melody'); hit('wb',b,n,.5)
for b,m,v in((24,41,.55),(25,44,.60),(26,47,.66),(26.5,48,.66),(27,50,.74),(27.5,52,.80)): tuba(b,m,.45,v)
for i in range(8): hit('br',26+i*.25,38,.16+.05*i,.08)                       # 鼓刷越来越急
smear(26.9,1.05*B,H+'/out/_cs.sfz',72,([0,.25,1],[-12,-9,0]),-2,.1)
# ── 7–10 下班舞会
CH={'F':(41,48,[57,60,65]),'F7':(41,48,[57,60,63]),'Bb':(46,41,[58,62,65]),'Bo':(47,41,[59,62,65]),'C7':(36,43,[58,60,64]),'D7':(38,45,[60,62,66]),'G7':(43,38,[59,62,65]),'Fc':(48,41,[57,60,65])}
PR=['F','D7','G7','C7',('F','F7'),('Bb','Bo'),('Fc','D7'),('G7','C7')]
ME=['72:.5 r:.5 72:.5 74:.5 77:1 74:.5 72:.5','78:.5 r:.5 78:.5 81:.5 86:1 81:1','83:.5 81:.5 79:.5 77:.5 74:.5 r:.5 71:.5 74:.5','76:1 79:.5 82:.5 84:1 r:1',
    '84:.5 81:.5 77:.5 81:.5 84:.5 r:.5 87:1','86:.5 82:.5 77:.5 82:.5 86:.5 r:.5 83:1','84:.5 81:.5 77:.5 72:.5 78:.5 81:.5 84:.5 86:.5','83:.5 79:.5 77:.5 74:.5 76:.5 79:.5 82:.5 84:.5']
def stride(bar,ch,v,tub=.72,beats=(0,1,2,3)):                                # 左手跨着弹：一三拍砸低八度，二四拍跳上来抓和弦
    p=[ch,ch] if isinstance(ch,str) else ch
    for i in beats:
        c=CH[p[i//2]]; b=bar*4+i
        if i%2==0: lo=c[0 if p[0]!=p[1] or i==0 else 1]; nt('pl',b,lo,.62,v,'left'); nt('pl',b-.03,lo-12 if lo>40 else lo+12,.55,v*.7,'left'); tuba(b,lo,.6,tub+.06*(i==0))
        else: [nt('pl',b+j*.012,m,.30,v*.60,'left') for j,m in enumerate(c[2])]
stride(7,'F',.64); mel(7,ME[0],tp,.74); mel(7,ME[0],oc,.46)
stride(8,'D7',.64); mel(8,'78:.5 r:.5 78:.5 81:.5 86:1 81:1',cl,.84); mel(8,ME[1],oc,.40); [tp(b,m,.30,.44,'stab') for b,m in((33,66),(33.62,69))]
stride(9,'G7',.72,.8,(0,)); mel(9,ME[2],cl,.72); nt('pl',39,47,.4,.55,'left'); nt('pl',39.62,50,.3,.5,'left')          # 刹住：一声，剩下的留给他
stride(10,'C7',.66); mel(10,ME[3],tp,.80); mel(10,'67:1 70:.5 76:.5 79:1 r:1',cl,.55,part='under'); mel(10,ME[3],oc,.52)
for b,n,v in((43,WH,.6),(43.33,WH,.5),(43.62,WL,.62)): hit('kit',b,n,v)
for i in(0,1,3):
    b=(7+i)*4
    for k in range(4):
        if i==3 and k==3: continue
        hit('br',b+k,36 if k%2==0 else 38,.42 if k%2==0 else .52,.15); hit('br',b+k+.62,38,.20,.1); (hit('kit',b+k,FOOT,.42) if k%2 else None)
hit('br',36,36,.5); hit('kit',36,SPL,.45,.5); [hit('br',39+k*.25,38,.22+.07*k,.08) for k in range(4)]
snore(28,-13,note=77); snore(32,-13,note=78); snore(36,1.5,note=79); snore(40,-14,note=76)
tbn(39.4,43,.55,.62); tbn(42.9,48,1.0,.70)
# ── 11–14 俯拍万花筒：三条线各走各的。小号＝舞会那条，单簧管＝上面绕，长号＝底下拱
for i in range(4,8): stride(7+i,PR[i],.70,.78); mel(7+i,ME[i],cl,.80)
mel(11,'72:.5 r:.5 72:.5 74:.5 77:1 75:.5 72:.5',tp,.62,part='second'); mel(12,'74:.5 r:.5 74:.5 77:.5 82:1 80:1',tp,.64,part='second'); mel(13,'81:1 77:.5 72:.5 74:.5 r:.5 78:1',tp,.64,part='second'); mel(14,'77:.5 r:.5 77:.5 r:.5 76:.5 r:.5 76:.5 78:.5',tp,.66,part='second')
for b,m,d,s in((44,53,1.6,200),(46,51,1.6,120),(48,50,1.7,120),(50,47,1.6,150),(52,48,1.6,120),(54,54,1.6,200),(56,53,1.4,150),(57.9,52,.9,200),(59,58,.95,200)): tbn(b,m,d,.72,s)
for i in range(4,8):
    b=(7+i)*4
    for k in range(4):
        hit('kit',b+k,KICK if k%2==0 else SN,.50 if k%2==0 else .56); hit('br',b+k+.62,38,.30,.1)
        if k%2: hit('kit',b+k,HH,.5)
        hit('wb',b+k+.62,60,.42) if k!=1 else (hit('wb',b+k+.33,62,.42),hit('wb',b+k+.66,62,.38))
    snore(b,-11,note=[81,82,84,79][i-4])
hit('cr',44,CRASH,.85,2.5); hit('cr',52,CRASH,.62,2.); [mel(13,ME[6],lambda b,m,d,v,**k:nt('xy',b,m,.3,v,'xylo'),.5)]; mel(14,ME[7],lambda b,m,d,v,**k:nt('xy',b,m,.3,v,'xylo'),.58)
for i in range(8): hit('kit',58+i*.25,SN,.22+.08*i,.1)
# ── 15 汽笛，全停。真汽笛录音，再叠两支更大的
def wav(f): return np.frombuffer(subprocess.run([FF,'-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).astype(float)
wh=bp(wav(SM+W+'Aerophones/Edge-blown Aerophones/Train Whistle, Toy/Main_TrainLow_Sus-001.wav'),420,9000,1); wh=wh[int(.06*SR):]; n=int(3.5*B*SR); t=np.arange(n)/SR; e=np.interp(t,[0,.05,2.7*B,3.4*B],[0,1,1,0]); w=0
for s,v,p in((0,1.,0),(-5,1.1,-.1),(-9,.9,.1)):
    r=2**((s-1.3*np.exp(-t/.07)-2.2*np.clip((t/B-2.8)/.6,0,1)**1.5)/12); y=np.interp(np.cumsum(r),np.arange(len(wh)),wh,right=0); w=w+y/np.abs(y).max()*v
fx(60*B,(w*.40+bp(R.normal(0,1,n),1300,7500,1)*.55*np.interp(t,[0,.03,.25,3.4*B],[0,1.4,.55,.25]))*e,5,0,.45)
# ── 16 逃回原位：木琴从右边滚到左边
XR=[65,68,71,74,77,80,83,86,89,86,83,80,77,74,71,68]
for i in range(15): b=64+i*.25; nt('xy',b,XR[i]+12,.2,.60-.012*i,'run'); hit('wb',b,60 if i%2 else 62,.40-.012*i); hit('br',b,38,.24-.01*i,.06); (nt('pr',b,XR[i]-12,.2,.34,'run') if i%2==0 else None)
hit('kit',67.7,KICK,.85); hit('kit',67.7,TOM,.8); hit('cr',67.7,SPL,.75,.4); nt('pl',67.7,29,.35,.6,'left')
# ── 17–19 他醒了：左看，右看，汗一滴。一屋子不敢喘气，只剩钟
fx(68*B,solo(RS,79,.36,.7,([0,.75,1],[-8,9,8.4])),-1,0,.3)
for i in range(9): hit('wb',69+i,60,.13 if i%2 else .19)
for b,ms in((70.9,(53,59)),(72.8,(56,62))): [nt('bn',b,m,.35,.55,'look',.03) for m in ms]
fx(74.2*B,solo(RS,84,.52,.6,([0,.1,1],[0,1,-9])),-9,.2,.4); hit('wb',76.4,62,.40); hit('wb',76.9,62,.34)
for i,m in enumerate((72,69,65)): pr(78+i*.62,m,.4,.44-.03*i)
# ── 20–23 其实没睡着：同一条旋律，慢半拍，轻
for i,m in enumerate((53,50,55,48)): nt('pl',80+i*2,m,1.7,.36,'left'); [nt('pl',81+i*2,q,.8,.22,'left') for q in([57,60],[60,66],[59,65],[58,64])[i]]
for b,m,d,v in((80,72,.92,.56),(81,74,.92,.58),(82,77,1.9,.64),(84,74,.92,.54),(85,72,.8,.48)): cl(b,m,d,v,lag=.03)
snore(84.6,-5,1.4,2.0,note=81)                                             # 装出来的呼噜，最后那个音是他吹的
pr(88.8,96,.5,.42,'wink'); pr(89.1,101,.8,.46,'wink')
stride(22,('F','F7'),.38,.46); mel(22,'84:.5 81:.5 77:.5 81:.5 84:1',tp,.58); [hit('br',88+i,38 if i%2 else 36,.26,.1) for i in range(5)]; [hit('br',88+i+.62,38,.14,.1) for i in range(4)]
tuba(92,46,.5,.5); tuba(92.5,47,.4,.5); [nt('pl',92+.5*i,m,.4,.34,'left') for i,m in enumerate((46,47))]
[nt('pl',93.+j*.02,m,2.4,.36,'left') for j,m in enumerate((41,53,57,60))]; tuba(93,41,.8,.6); cl(93.5,77,1.6,.66); pr(93.5,89,1.2,.40,'wink'); hit('wb',94.5,60,.50)

# ── 混音
r_=BD.render; L={k:r_(k) for k in BD.src}; T=np.arange(len(L['pl']))/SR
C=ride(L['cs']*.9+L['ct'],LEAD['cl'],16,0); P=ride(L['tp'],LEAD['tp'],16,0)
P=lp(P,4200); TB=L['tb']; TU=L['tu']-.5*lp(L['tu'],70,1)
cr=L['cr'].copy()                                                          # 汽笛一响，手把镲捏住
for a,z in((60*B,63*B),(67.7*B+.22,70*B)): cr*=(1-np.clip((T-a)/.05,0,1)*(T<z))[:,None]
for x in(C,P,TB,TU,L['pl'],L['pr'],L['kit'],L['xy']): x*=(1-np.interp(T,[60*B-.01,60*B+.05,64*B-.06,64*B-.03],[0,1,1,0]))[:,None]
def au(x,*p): a=np.array(p,float).reshape(-1,2); return x*10**(np.interp(T/B/4,a[:,0],a[:,1])/20)[:,None]      # 推子：(第几小节, 几分贝)
P=au(P,0,0,10.99,0,11,-4.5,15,-4.5,15.1,0); L['pl']=au(L['pl'],0,0,6.9,0,7,-5.5,10.99,-5.5,11,-6.5,15,-6.5,15.5,0,19.9,0,20,-5,21.9,-5,22,-4,24,-6); C=au(C,0,0,10.99,0,11,2,15,2,15.1,0,23,0,23.2,4); L['pr']=au(L['pr'],0,0,6.9,0,7,-2,11,-2,11.1,0)
ST=[]; nar=lambda x,p=0.,w=.5:(x.mean(1,keepdims=True)*(1-w)+x*w)*np.array([1-max(0,p),1+min(0,p)])
for x,db,p,wet in((C,1.0,.12,.20),(P,.4,-.15,.22),(L['pr'],-3.0,0,.12),(L['pl'],-8.5,0,.10),(TU,-9.5,-.12,.12),(TB,-9,.2,.22),(L['xy'],-3.5,.25,.20),(L['bn'],-7,-.2,.25),(L['kit'],-9.5,0,.14),(L['br'],-11.5,0,.10),(L['wb'],-8,.3,.18),(cr,-8,0,.15)):
    y=level(nar(x),db); M.put(0,y,1,p,wet); ST.append(y)
if 'v' in sys.argv:                       # 每小节各声部有多响，心里有数
    for nm,y in zip('单簧管 小号 钢琴右 钢琴左 大号 长号 木琴 大管 套鼓 鼓刷 木鱼 吊镲'.split(),ST): a=aweight(y.mean(1)); print(nm.ljust(4,'　'),' '.join('%4d'%max(-99,20*np.log10(np.sqrt((a[int(i*4*B*SR):int((i+1)*4*B*SR)]**2).mean())/.027+1e-5)) for i in range(24)))
for t,x,p,wet in M_: M.put(t,x,1,p,wet)
g=np.interp(np.arange(M.N)/SR/B/4,[0,2.9,3,6.4,7,10.9,11,14.9,15,19.9,20,21.9,22,24],[-2.5,-2.5,-3.5,-2.5,0,0,2,2.5,1,0,-1,-1,0,0]); g=10**(g/20)[:,None]; M.dry*=g; M.wet*=g      # 舞会要比哄睡大，俯拍要比舞会大
# 老唱片：两头收一点，留真乐器的木头味；沙沙声若有若无
for a in('dry','wet'): x=getattr(M,a); x=sosfilt(butter(2,85,btype='high',fs=SR,output='sos'),x,axis=0); setattr(M,a,lp(x,7800,2))
q=np.abs(M.dry).max(); cr=R.normal(0,1,(M.N,1))*(R.random((M.N,1))>.99990); M.dry+=(bp(cr,900,6000,1)*.20+bp(R.normal(0,1,(M.N,1)),1500,7000,1)*.0011)*q
json.dump(sorted(x for x in BD.score if x[3]!='drum'),open(H+'/out/score.json','w')); M.out(H+'/out/music.wav',room=.75,tone=3800,fade=.4,drive=.26,comp=.06); finish(H+'/out/music.wav',FF)
