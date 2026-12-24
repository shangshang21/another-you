# 《两遍》配乐。同一条夜路放两遍，两遍都是一分钟 96 拍、24 拍长，路灯、停步、回头、蹲下落在同一个时间上。曲子原创。
#   第一遍 暖：钢琴唱（Salamander Grand Piano V3，Alexander Holm，CC BY 3.0）、吉他垫（Emily Guitar，CC0）、低音提琴走路（Sneakybass，CC0）；虫子、人家洗碗说话
#   第二遍 冷：没有主旋律。拉弦的长低音（二胡录音降两个八度放慢，aliexpress-erhu，CC0）、二胡贴着走、低音提琴单拨、很稀的高音钢琴；只剩风和贴在耳边的脚步。
#     橙色露出来以后，才把第一遍的最后三个音还回来
#   脚步是真人跺脚的录音（body_percussion，CC0）；虫、风、碗、刻刀是算的
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','lib')); sys.path.insert(0,os.path.join(H,'..','lib'))
from snd import *; from play import Band,level,finish,ride,loud
B=.625; CARD=40/24; PASS=15.; TAIL=21/24; T1=CARD; C2=CARD+PASS; T2=C2+CARD; D=T2+PASS+TAIL; SC=[]
BODY=os.path.expanduser('~/.earshot/samples/body_percussion/Programs/body.sfz')
PN='SalamanderGrandPiano/Salamander Grand Piano V3.sfz'; BS='karoryfer.sneakybass/Programs/02-sneakybass_pluck.sfz'; GT='karoryfer.emilyguitar/emily_clean.sfz'
def note(t,n,d,p): SC.append([round(t,3),int(n),round(d,3),p])

# ---------------- 刻字 ----------------
def carve(M,t,v=1.):                       # 刻刀推过木头：一道沙沙的长音，末了木屑崩开
    n=int(.20*SR); y=np.arange(n)/SR; r=M.rng; x=bp(r.normal(0,1,n),1400,7000)*np.interp(y,[0,.02,.13,.2],[.2,.7,1,0])*(1+.7*np.sin(2*np.pi*95*y+3*np.sin(40*y))); x+=1.4*bp(r.normal(0,1,n),260,620)*np.interp(y,[0,.03,.15,.2],[0,1,.8,0]); M.put(t,x,.030*v,0,.18)
    k=int(.07*SR); q=np.arange(k)/SR; M.put(t+.15,(np.sin(2*np.pi*640*q)*np.exp(-q/.010)+.8*r.normal(0,1,k)*np.exp(-q/.004)),.075*v,.05,.25)

# ================ 第一遍：暖 ================
def warm():
    L=PASS+2; M=Mix(T1+L,11); h=np.random.default_rng(4); BD=Band(T1+L,2); BD.inst('piano',PN,300); BD.inst('bass',BS,64); BD.inst('gtr',GT,96); BD.inst('foot',BODY,32)
    at=lambda b: T1+b*B
    def key(b,n,d,v,part,lag=0.): note(at(b),n,d*B,part); BD.on('piano',at(b)+lag+h.normal(0,.006),n,d*B,v+h.normal(0,.015))
    A=[(-.66,67,.3,.44),(-.33,69,.3,.48),
       (0,71,.95,.62),(1,74,.62,.60),(1.66,76,.32,.54),(2,74,1.5,.62),                       # 哼的那一句
       (4,71,.95,.60),(5,74,.62,.60),(5.66,76,.32,.58),(6,79,1.1,.68),(7.2,78,.5,.56),(7.66,76,.32,.54),
       (8,74,.62,.60),(8.66,72,.32,.54),(9,71,1.0,.56),(10,72,.62,.58),(10.66,75,.32,.56),(11,74,1.1,.60),
       (12.66,74,.32,.50),(13,78,.95,.60),(14,83,1.7,.66),
       (16,81,.95,.62),(17,79,.62,.60),(17.66,76,.32,.54),(18,78,.62,.60),(18.66,81,.32,.60),(19,78,.62,.60),(19.66,76,.32,.54),
       (20,74,1.3,.60),(22.5,74,.48,.54),(23,76,.48,.58),(23.5,79,3.0,.62)]
    for b,n,d,v in A: key(b,n,d,v+.03,'melody',.026)
    for b,n in((2.5,67),(6.66,71),(9.5,67),(14.5,74),(20.66,71)): key(b,n,.8,.32,'fill',.02)          # 长音下面搭一个轻的
    for b in(-.66,0,2,4,6,8,10,12.6,14,16,18,20,22.5): BD.pedal('piano',at(b)-.01,0); BD.pedal('piano',at(b)+.09,1)
    V=dict(G=[55,59,62,64],Em=[52,55,59,66],C=[52,55,59,62],Cm=[51,55,57,60],Bm=[54,57,62],E9=[56,62,66],Am=[55,60,64],D13=[54,60,64],Cg=[52,57,60])
    def strum(b,c,d,v):
        for j,n in enumerate(V[c]): note(at(b)+j*.014,n,d*B,'chord'); BD.on('gtr',at(b)+j*.014+h.normal(0,.004),n,d*B,v*(.86+.07*j)+h.normal(0,.02))
    for b,c,d,v in[(0,'G',1.6,.40),(2.66,'G',1.0,.30),(4,'Em',1.6,.38),(6.66,'Em',1.0,.30),(8,'C',.85,.38),(9.0,'C',.9,.24),(10,'Cm',.9,.38),(12,'Bm',1.7,.26),(14,'E9',1.8,.34),(16,'Am',.9,.38),(17,'Am',.5,.28),(17.66,'Am',.3,.26),(18,'D13',.9,.38),(19,'D13',.5,.28),(19.66,'D13',.3,.26),(20,'G',1.9,.36),(22.5,'Cg',.9,.26)]: strum(b,c,d,v)
    for j,n in enumerate([43,50,55,59,64]): note(at(23.5)+j*.05,n,1.6,'chord'); BD.on('gtr',at(23.5)+j*.05,n,1.9,.34)
    for b,n,d in[(0,43,1.8),(2,38,1.4),(3.66,38,.3),(4,40,1.8),(6,35,1.4),(7.66,35,.3),(8,36,.95),(9,43,.9),(10,36,.95),(11,39,.5),(14,40,1.8),(16,33,.95),(17,40,.95),(18,38,.95),(19,42,.95),(20,43,1.9),(22.5,36,.9),(23.5,31,1.8)]: note(at(b),n,d*B,'bass'); BD.on('bass',at(b)+h.normal(0,.004),n+12,d*B,.62+h.normal(0,.03))
    P,G,Q=(BD.render(k) for k in('piano','gtr','bass')); Q=ride(Q,[(t,n,d,.6) for t,n,d,p in SC if p=='bass']); Q=Q-.68*lp(Q,95,1)
    M.put(0,level(P,0),1,-.05,.20); M.put(0,level(G,-9),1,.22,.18); M.put(0,level(Q,-12),1,0,.05)
    steps(M,BD,at,near=0)
    # 虫子：两三只，各叫各的；远处人家洗碗、说话
    r=M.rng; n=int(PASS*SR); y=np.arange(n)/SR
    for f,rate,pan,v,ph in((4150,2.1,-.6,.0034,0),(4620,1.63,.65,.0028,.4),(3780,.9,.1,.0018,.2)):
        e=np.clip(np.sin(2*np.pi*(rate*y+ph)),0,1)**.6*(.5+.5*np.sign(np.sin(2*np.pi*27*y))); M.put(T1,lp(np.sin(2*np.pi*f*y)*e,7000)*np.interp(y,[0,.8,14,15],[0,1,1,.6]),v*1.5,pan,.35)
    for b,f in((2.4,2350),(3.1,1880),(5.3,2620),(6.2,2100),(9.6,1750),(15.2,2480),(16.4,1950)):
        for j in range(r.integers(1,4)): k=int(.25*SR); q=np.arange(k)/SR; g=f*r.uniform(.96,1.05); M.put(at(b)+j*r.uniform(.07,.16),sum(np.sin(2*np.pi*g*m*q)*np.exp(-q/(.05/m**.4))*a for m,a in((1,1),(2.76,.5),(5.4,.2))),.0065,-.45,1.3)
    m=np.zeros(n); t0=0.
    while t0<14: 
        d=r.uniform(.10,.24); k=int(d*SR); q=np.arange(k)/SR; f0=r.uniform(105,190); s=np.sign(np.sin(2*np.pi*np.cumsum(f0*(1+.12*np.sin(2*np.pi*r.uniform(1,4)*q)))/SR)); i=int(t0*SR); s=bp(s,r.uniform(320,520),r.uniform(900,1400))*np.sin(np.pi*q/d); m[i:i+k]+=s[:max(0,min(k,n-i))]; t0+=d*r.uniform(.8,1.3)+(r.uniform(.5,1.3) if r.random()<.18 else 0)
    M.put(T1,lp(m,900),.013,.5,1.0)
    c=int(.03*SR); M.put(at(9),r.normal(0,1,c)*np.exp(-np.arange(c)/SR/.003),.03,.2,.5)
    for t in(.08,.5,.92): carve(M,t)
    return M

# ---------------- 脚步：两遍踩在同一个点上，远近不一样 ----------------
HIS=[0,1,2,3,4,5,6,7,8,9,10,11,17,18,19,20]; ITS=[11.25,11.52,17.45,17.95,18.45,18.95,19.45,19.95,21.12,21.38,21.62,21.86,22.36,22.55,22.74,22.92]
FOOT=(38,39)
def steps(M,BD,at,near):
    r=np.random.default_rng(9 if near else 8)
    for i,b in enumerate(HIS): BD.on('foot',at(b)+r.uniform(-.004,.004),FOOT[i%2],.4,(.62 if near else .50)*r.uniform(.94,1.06))
    F=ride(BD.render('foot'),[(at(b),0,.22,.6) for b in HIS],0); F=F*np.sqrt(2)*.1/np.sqrt((F[np.abs(F).max(1)>.05*np.abs(F).max()]**2).mean())
    if near:
        M.put(0,bp(F,45,7500,1),.95,0,.06)
        for i,b in enumerate(HIS):          # 鞋底碾着沙子，从脚跟滚到脚尖
            n=int(.22*SR); y=np.arange(n)/SR; g=np.interp(y,[0,.004,.05,.12,.17,.22],[0,1,.25,.55,.4,0]); s=bp(r.normal(0,1,n),900,6500)*g*(.4+.6*np.clip(np.interp(np.arange(n),np.arange(0,n,60),r.normal(0,1,len(range(0,n,60)))),0,2)); M.put(at(b),s,.115,.18*(-1)**i,.05)
    else: M.put(0,lp(bp(F,90,2500,1),1100),.13,0,.45)
    for i,b in enumerate(ITS):              # 小东西的脚：四条腿，嗒嗒
        for j in(0,.055): n=int(.08*SR); q=np.arange(n)/SR; f=(1500 if not near else 1050)*(1+.12*(i%2)+.06*(j>0)); x=np.sin(2*np.pi*f*q)*np.exp(-q/.008)+.6*np.sin(2*np.pi*f*2.3*q)*np.exp(-q/.004)+.5*r.normal(0,1,n)*np.exp(-q/.0018); M.put(at(b)+j,x,(.030 if not near else .062)*(1 if j==0 else .7),-.35 if b<20 else -.5,.35 if not near else .16)

OFF=.50      # 二胡这套"靠指板拉"的录音整体高了半个半音，要拨回来
# ================ 第二遍：冷 ================
def cold():
    L=PASS+TAIL; M=Mix(L,23); h=np.random.default_rng(6); BD=Band(L,1); BD.inst('piano',PN,200); BD.inst('bass',BS,48); BD.inst('foot',BODY,32); at=lambda b:b*B
    N=lambda b,n,d,p: note(T2+at(b),n,d*B,p)
    # 长低音：二胡的录音慢放成四分之一，就是一把很大的琴在拉
    def bow(notes,k,dur):                   # notes=(拍,真实音高,拍长,[(拍,音量)…])；k 倍慢放
        Z=np.zeros((int((dur+2)*SR),2)); up=int(round(12*np.log2(k)))
        for b,n,d,env in notes:
            Y=Band(d*B/k+.6,.2); Y.inst('e','aliexpress-erhu/Programs/05-erhu_sul_tasto.sfz',16); Y.on('e',.02,n+up-12,d*B/k,.8); Y.cc('e',0,1,100); Y.cc('e',0,21,6); x=Y.render('e'); kk=k*2**(OFF/12); m=int(len(x)*kk); q=np.arange(m)/kk; x=np.stack([np.interp(q,np.arange(len(x)),x[:,c]) for c in(0,1)],1); x/=np.sqrt((x**2).mean()); tt=np.arange(m)/SR/B+b; x*=np.interp(tt,[e[0] for e in env],[e[1] for e in env])[:,None]; i=int(at(b)*SR); j=min(len(Z),i+m); Z[i:j]+=x[:j-i]
        return Z
    low=bow([(0,40,9,[(0,0),(.12,1),(1.2,.75),(4,.7),(6.9,.9),(7.05,1.25),(8.9,1.1),(9,.0)]),(0.05,41,9,[(0,0),(1.5,.25),(4,.5),(7,.9),(8.9,1),(9,0)]),
             (9,39,2.2,[(9,0),(9.05,1.3),(10,1.1),(10.96,1.5),(11.03,0)]),(9,45,2.2,[(9,0),(9.3,.4),(10.96,1.0),(11.03,0)]),
             (17,40,3.2,[(17,0),(17.1,.8),(19,1.1),(19.93,1.7),(19.99,0)]),(17,46,3.2,[(17,0),(18,.4),(19.93,1.3),(19.99,0)])],4,L)
    for b,n,d in((0,40,9),(9,39,2),(17,40,3)): N(b,n,d,'bow')
    M.put(0,level(low,-3),1,-.1,.05)
    # 二胡：贴着他走，一次只挪半个音
    E=Band(L,1); E.inst('erhu','aliexpress-erhu/Programs/05-erhu_sul_tasto.sfz',32)
    line=[(1.0,71,2.7,.52),(3.7,72,2.2,.60),(5.9,71,1.1,.55),(7.0,77,1.7,.92),(8.7,76,.28,.6),(9.0,70,1.94,.66),(13.0,69,.96,.40),(16.0,68,.9,.42),(17.0,71,.95,.60),(17.95,72,.9,.70),(18.85,74,.55,.80),(19.4,75,.52,1.0)]
    for b,n,d,v in line: N(b,n,d,'erhu')
    E.sing('erhu',[(at(b)-(.17 if b!=13 else 0),n-12,d*B,v) for b,n,d,v in line],h,scoop=130,vib=(21,16),exp=1,slur=.05); E.ev['erhu']=[(t,w,int(np.clip(a/6-OFF*100/1200*8191,-8191,8191)),v) if w==3 else (t,w,a,v) for t,w,a,v in E.ev['erhu']]; S=E.render('erhu'); S=ride(S,[(at(b),n,d*B,v) for b,n,d,v in line],20)
    x=np.arange(len(S))/SR/B; S*=np.interp(x,[0,10.93,10.99,12.8,13.0,13.9,14.0,15.9,16,16.2,16.9,17,19.93,19.98,99],[1,1,0,0,.4,1,0,0,.3,1,0,1,1,0,0])[:,None]
    M.put(0,level(S,-1),1,.15,.12)
    # 低音提琴单拨、高音钢琴
    for b,n,v in((0,28,.86),(4,28,.6),(7.0,34,.92),(7.33,33,.7),(9,27,.95),(17,28,.7),(18,29,.76),(19,31,.84),(19.5,32,.9)): N(b,n,1.4,'bass'); BD.on('bass',at(b),n+12,1.6*B,v)
    for b,n,v,d in((.5,95,.34,3),(.58,96,.30,3),(2.5,89,.26,3),(5,95,.30,3),(9.0,96,.34,2),(9.04,97,.32,2),(14.0,95,.30,3),(16.1,90,.28,2),(16.22,91,.26,2)): N(b,n,d,'piano'); BD.on('piano',at(b)+h.normal(0,.004),n,d*B,v)
    for b,n,d,v in((22.5,74,.48,.50),(23,76,.48,.50),(23.5,79,2.2,.56)): N(b,n,d,'melody'); BD.on('piano',at(b)+.02,n,d*B,v)       # 第一遍的最后三个音
    BD.pedal('piano',.02,1); BD.pedal('piano',at(10.97),0); BD.pedal('piano',at(13.9),1); BD.pedal('piano',at(16.95),0); BD.pedal('piano',at(22.4),1)
    P=BD.render('piano'); Q=BD.render('bass'); x=np.arange(len(P))/SR/B; hi=np.where(x<22.3,1.,0)[:,None]; g=level(P*(1-hi),0); g*=np.interp(x,[0,99],[1,1])[:,None]
    M.put(0,level(P*hi,-6),1,.3,.6); M.put(0,g,1,0,.34); Q*=np.interp(x,[0,10.93,10.98,16.9,17,19.93,19.98,99],[1,1,0,0,1,1,0,0])[:,None]; M.put(0,level(Q,-3),1,0,.12)
    M0=M.dry.copy(); steps(M,BD,at,near=1); print('冷：脚步响度',round(20*np.log10(loud(M.dry-M0)/.027),1),'其余',round(20*np.log10(loud(M0)/.027),1)); json.dump(0,open(H+'/out/_','w'))
    from scipy.io import wavfile as wf; wf.write(H+'/out/stem_erhu.wav',SR,(S/np.abs(S).max()*2e4).astype(np.int16)); wf.write(H+'/out/stem_low.wav',SR,(low/np.abs(low).max()*2e4).astype(np.int16))
    r=M.rng; n=int(L*SR); y=np.arange(n)/SR; w=r.normal(0,1,(n,2)); lfo=.55+.45*np.sin(2*np.pi*y/4.7+1)*np.sin(2*np.pi*y/2.9); wind=bp(w,240,620,1)*lfo[:,None]+.35*bp(w,900,1500,2)*(lfo**3)[:,None]
    M.put(0,wind*np.interp(y/B,[0,.1,10.9,11,12.2,13,13.9,14,16.9,19.9,20,22.4,23,24],[.3,1,1,.32,.32,.8,1,.55,.8,1.2,.10,.10,.3,.0])[:,None],.052,0,.1)
    def cloth(b,d,v): k=int(d*SR); q=np.arange(k)/SR; M.put(at(b),bp(r.normal(0,1,k),500,3800)*np.sin(np.pi*q/d)**1.5*(.6+.4*np.sin(2*np.pi*13*q)),v,0,.1)
    cloth(12.42,.36,.045); cloth(20.45,.40,.050); cloth(21.72,.26,.036)
    c=int(.05*SR); q=np.arange(c)/SR; M.put(at(9),(r.normal(0,1,c)*np.exp(-q/.002)+np.sin(2*np.pi*1900*q)*np.exp(-q/.004)),.12,.15,.35)       # 开关啪的一声
    for b in(3.05,15.12): k=int(.12*SR); q=np.arange(k)/SR; M.put(at(b),bp(np.sign(np.sin(2*np.pi*100*q)),900,5000)*np.exp(-q/.03),.06,.1,.2)        # 灯闪
    k=int(3*B*SR); q=np.arange(k)/SR; M.put(at(14),bp(np.sign(np.sin(2*np.pi*100*q)),1500,5200)*np.interp(q,[0,.02,1.8,1.87],[0,1,1,0]),.010,0,.1)       # 只剩灯在响
    BD2=Band(L,1); BD2.inst('foot',BODY,8); BD2.on('foot',at(24.45),FOOT[0],.4,.66); F=BD2.render('foot'); M.put(0,F/np.abs(F).max(),.60,0,.08)          # 画面黑了，又多一步
    k=int(.22*SR); q=np.arange(k)/SR; M.put(at(24.45),bp(r.normal(0,1,k),900,6500)*np.interp(q,[0,.004,.05,.12,.17,.22],[0,1,.25,.6,.4,0]),.07,0,.05)
    return M

# ================ 接起来 ================
from scipy.io import wavfile
O=H+'/out/'; os.makedirs(O,exist_ok=True); only=sys.argv[1] if len(sys.argv)>1 else ''
A=warm(); A.out(O+'warm.wav',room=1.7,tone=5500,fade=.5,drive=.22,comp=.08); finish(O+'warm.wav',FF,-16.5); n1=len(SC)
C=cold(); C.out(O+'cold.wav',room=1.1,tone=4200,fade=.03,drive=.22,comp=.0); finish(O+'cold.wav',FF,-18.5)
rd=lambda f: wavfile.read(f)[1].astype(float)/32768
W_,K_=rd(O+'warm.wav'),rd(O+'cold.wav'); N_=int(D*SR); X=np.zeros((N_,2)); q=np.arange(len(W_))/SR; cut_=C2+.5+.15
W_=W_*np.interp(q,[0,cut_,cut_+.02,99],[1,1,0,0])[:,None]; X[:len(W_)]+=W_[:N_]; i=int(T2*SR); j=min(N_,i+len(K_)); X[i:j]+=K_[:j-i]
S2=Mix(2,5); carve(S2,.5,1.); c=S2.dry; c=c/np.abs(c).max()*.42; i=int(C2*SR); X[i:i+len(c)]+=c[:max(0,N_-i)]       # 第二张字卡那一刀，把第一遍的余音切断
X=np.clip(X,-.98,.98); wavfile.write(O+'music.wav',SR,(X*32767).astype(np.int16))
SC.sort(); json.dump(SC,open(O+'score.json','w')); json.dump([[t,*r] for t,*r in SC if t<C2],open(O+'s1.json','w')); json.dump([[t,*r] for t,*r in SC if t>=T2],open(O+'s2.json','w'))
print('每半秒',[int(round(20*np.log10(np.sqrt((X[int(k*SR/2):int((k+1)*SR/2)]**2).mean())+1e-5))) for k in range(int(D*2))])
