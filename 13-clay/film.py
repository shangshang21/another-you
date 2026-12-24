# 第 0024 号宇宙：黏土人。时间表和每张怎么摆。t 秒；前半一秒 12 张，29.75 秒以后他自己动，一秒 24 张
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; from bpy_extras.object_utils import world_to_camera_view
import json, clay as K, stage; from clay import *
DUR=49.; SM0=29.75; SM1=37.; SM2=40.; SM3=44.              # 流畅的两段：SM0–SM1、SM2–SM3
def fps(t): return 24 if SM0-1e-6<=t<SM1-1e-6 or SM2-1e-6<=t<SM3-1e-6 else 12
def pic(f): t=f/24; return f if fps(t)==24 else f-f%2       # 第 f 格用哪一张
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def h1(n): x=math.sin(n*127.1+311.7)*43758.5453; return x-math.floor(x)
def back(x): x=cl(x); return 1+2.2*(x-1)**3+1.2*(x-1)**2
def seq(u,*L):                                              # 时刻表：[(开始,值)…] 取当前那个，定格就是跳着来
    r=L[0][1]
    for a,v in L:
        if u>=a-1e-6: r=v
    return r
class Film:
    def __init__(s):
        s.t=0; K.reset(); s.SC=K.SC; mats(); stage.extra_mats(); s.m=Man(); s.o=Orange(); s.S=stage.Stage(); s.S.fill_tray(s.m.face); s.letters()
        s.lump=ball('lump',(0,0,0),(.44,.44,.40),'face',None,n=30,dent=.06)
        cd=s.cd=bpy.data.cameras.new('c'); s.cam=bpy.data.objects.new('c',cd); K.COL.objects.link(s.cam); s.SC.camera=s.cam; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.dof.use_dof=True; cd.dof.aperture_blades=0
        r=s.SC.render; r.resolution_x=1080; r.resolution_y=1920; r.engine='BLENDER_EEVEE'; e=s.SC.eevee; e.taa_render_samples=24; e.use_raytracing=True; s.SC.view_settings.view_transform='Khronos PBR Neutral'; r.image_settings.file_format='JPEG'; r.image_settings.quality=96
    def letters(s):                                          # 开头两行字也是黏土搓的
        f=bpy.data.fonts.load(os.path.join(HERE,'..','fonts','ZCOOLKuaiLe-Regular.ttf')); f2=bpy.data.fonts.load(os.path.join(HERE,'..','fonts','LXGWWenKai-Medium.ttf')); s.let=[]
        for txt,z,sz in(('第0024号宇宙',2.72,.37),('你是一个黏土人',2.24,.33)):
            W=[]; x=0
            for ch in txt:
                c=bpy.data.curves.new('t','FONT'); c.body=ch; c.font=f2 if ch.isdigit() else f; c.size=sz*(1.12 if ch.isdigit() else 1); c.bevel_depth=.010 if ch.isdigit() else .006; c.offset=.010 if ch.isdigit() else -.007 if ch in '黏宙第' else -.005; c.extrude=.030; c.bevel_depth=.016; c.bevel_resolution=2; c.resolution_u=5; o=bpy.data.objects.new('t',c); K.COL.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); adv=max(v.co.x for v in me.vertices)+.03; bpy.data.objects.remove(o); me.materials.clear(); W.append((finish('let',me,'letter',None,1.,0),x)); x+=adv if ch.isdigit() else sz*1.0
            for i,(o,a) in enumerate(W): o.location=(a-x/2,.75,z+(h1(i*3+z)-.5)*.03); o.rotation_euler=(math.pi/2,(h1(i+z)-.5)*.16,0); s.let.append((o,z))
    def look(s,p,t,lens,f=1.6,foc=None,roll=0): s.cam.location=p; s.cam.rotation_euler=((V(t)-V(p)).to_track_quat('-Z','Y')@Euler((0,0,roll)).to_quaternion()).to_euler(); s.cd.lens=lens; s.cd.dof.focus_distance=(V(foc or t)-V(p)).length; s.cd.dof.aperture_fstop=f*.42
    def show(s,*on,man=1,org=1,hand=0,hand2=0,clouds=1):
        for k,o in s.S.g.items(): hide(o,k not in on)
        for c in s.S.cl: hide(c,not clouds)
        for i,c in enumerate(s.S.cl): c.location=s.S.home[i]; c.scale=(1,1,1); c.rotation_euler=(0,0,0)
        hide(s.m.root,not man); hide(s.o.root,not org); s.S.hand.show(hand); s.S.hand2.show(hand2); hide(s.lump); hide(s.S.trail); [hide(o) for o,_ in s.let]; s.S.btn.location.z=2.0; [hide(c,'prints' not in on) for c in s.S.prints.children_recursive]
        for i in(0,): s.S.g['pin'].rotation_euler=(0,0,0); s.S.g['pin'].location=(stage.HOLE[0],stage.HOLE[1]+.05,stage.HOLE[2])
        s.o.pose(loc=(3.9,.35,.52),yaw=-.8,tuck=.6); s.m.face.set(); s.m.specs.location=(0,FACE_Y-.075,-.005); s.m.specs.rotation_euler=(0,0,0); s.S.g['clock'].location=(-5.2,-1.6,-.1)   # 每张都从同一个摆法开始，不留上一张的状态
        if not man: hide(s.m.root)
        if not org: hide(s.o.root)
        s.S.g['mug'].location=(.8,.9,0); s.S.g['cam'].location=(1.7,-9.4,2.12)
        if s.t>=21: s.S.cl[0].location=(-2.3,1.5,.42)
    def poplight(s,k=1.): c=V(s.S.g['cam'].location); p=s.S.pop; p.location=c+V((.6,-6.0,4.6)); p.rotation_euler=(c+V((.5,0,.9))-p.location).to_track_quat('-Z','Y').to_euler(); p.data.energy=520*k; p.data.size=2.2; p.data.color=(1,.90,.76)
    def walk(s,ph,L=.26,lift=.17,arm=.20,hip=.60,**k):        # 走路：着地的脚往后蹬，抬起的脚往前摆
        def ft(p,x): p%=1; return (x,mix(-L,L,p/.5),0,0) if p<.5 else (x,mix(L,-L,ss(0,1,(p-.5)/.5)),lift*math.sin(math.pi*(p-.5)/.5),-.35*math.sin(TAU*(p-.5)))
        a=ft(ph,.13); b=ft(ph+.5,-.13); q=math.cos(TAU*ph); d=dict(fl=(*a,.08),fr=(*b,-.08),hip=hip+.030*abs(math.sin(TAU*ph))-.02,hl=(.42,-.06+arm*q,.64+.05*abs(q)),hr=(-.42,-.06-arm*q,.64+.05*abs(q)),twist=.10*q,hyaw=-.06*q); d.update(k); return d

    # ================= 每一段 =================
    def s1(s,u):                                             # 捏
        S=s.S; s.show('table','set','threads',man=1,org=0); n=int(round(u*12)); s.look((0,-6.6,1.75),(0,0,1.42),52,2.6,(0,.05,1.2)); S.light('eve',(0,0,.8),fill=1.2); hide(S.sky.children[0],False)
        s.m.pose(loc=(0,0,0),hip=0); H=s.m.H; [hide(c,c!=s.m.body) for c in s.m.root.children]
        for c in s.m.body.children: hide(c,c!=s.m.head)
        s.m.head.location=(0,0,.47); s.m.head.rotation_euler=(0,0,0); on=u>=1.; hide(s.m.head,not on); hide(s.lump,on); s.lump.location=(0,0,.38); s.lump.scale=seq(u,(0,(1,1,1)),(.42,(.98,1.0,1.02)),(.5,(.78,1.05,1.16)),(.67,(.84,1.04,1.12)),(.83,(1.02,1,1.12)))
        if on:
            f=s.m.face; hs=H['hair']; k=0 if u<1.33 else 1+int((u-1.33)*12)*4; 
            for i,o in enumerate(hs): hide(o,i>=k)
            hide(s.m.specs,u<2.5); f.set(eye=seq(u,(0,'shut'),(3.42,'wide'),(3.67,'shut'),(3.75,'open')) if u>=3. else 'none',mouth=seq(u,(0,None),(3.25,'flat'),(3.75,'smile')),gx=seq(u,(0,0),(3.75,.0)))
            [hide(b,u<2.92) for b in f.brow]; s.m.head.rotation_euler=(0,0,seq(u,(0,.0),(1.08,.12),(1.42,-.1),(1.9,.08),(2.3,-.06),(2.6,0))); 
            if 2.5<=u<2.75: s.m.specs.location.z=.10-.05*int((u-2.5)*12); s.m.specs.rotation_euler=(0,.12*(1-int((u-2.5)*12)*.5),0)
            else: s.m.specs.location.z=-.005; s.m.specs.rotation_euler=(0,0,0)
        hv=.25<=u<.92 or (1.0<=u<2.4 and n%2==0) or 2.42<=u<2.7 or (2.9<=u<3.45 and n%3!=2); S.hand.show(hv)
        if hv:
            if u<.92: S.hand.at(seq(u,(0,(.75,-.5,1.5)),(.33,(.42,-.25,.8)),(.42,(.36,-.10,.62)),(.75,(.55,-.3,.95))),yaw=1.32,pitch=-.22,roll=.0,scale=.46,k='open' if u<.42 or u>=.75 else 'pinch')
            elif u<2.4: j=n%6; a=[-.7,.5,-.2,.9,.1,-.5][j%6]; S.hand.at((.50*math.sin(a)+.08,-.42*math.cos(a),.98+.05*h1(n)),yaw=1.32+.3*(h1(n+3)-.5),pitch=-.28,scale=.46,k='pinch')
            elif u<2.9: S.hand.at((.50,-.36,.60),yaw=1.35,pitch=-.15,scale=.46,k='pinch')
            else: S.hand.at(((.24 if u<3.17 else .10),-.62,(.46 if u<3.17 else .24)),yaw=1.35,pitch=-.12,scale=.46,k='pinch')
        for i,(o,z) in enumerate(s.let): a=.5+i*.083 if z>2.4 else 2.0+(i-8)*.083; hide(o,u<a); o.rotation_euler=(math.pi/2,(h1(i+z+(n//3))-.5)*.14,0); o.scale=(1.15,)*3 if u<a+.08 else (1,1,1)
    MX=[-2.3,-2.1,-1.85,-1.65,-1.5]
    def s2(s,u):                                             # 挪一点，拍一张
        S=s.S; n=int(round(u*12))
        if u<2:
            s.show('table','set','threads','pin','bench','lamp','star'); hide(S.g['star']); s.look((-1.2,-9.6,2.5),(-1.15,0,2.15),50,1.5,(-1.8,-.3,1.2)); S.light('eve',(-1.5,0,1)); c=n//6; j=n%6; ph=c*.125+(.125 if j>=2 else .0)*1; x=-2.3+ph*1.04
            s.m.pose(loc=(x,.2,0),yaw=.62,**s.walk(ph+.55)); s.m.face.set(gx=.6,mouth='smile'); s.o.pose(loc=(3.6,.4,.52),yaw=-.6,tuck=.6)
            k=[0,1,1,2,9,9][j]; S.hand.show(k<9)
            if k<9: S.hand.at([(x+.95,-.9,1.35),(x+.22,-.42,.42),(x+.8,-.8,1.2)][k],yaw=1.28,pitch=-.16,scale=.56,k='open' if k!=1 else 'pinch')
        else:                                                # 从相机背后看过去：一只手挪他，一只手按快门
            v=u-2; n-=24; s.show('table','set','threads','pin','bench','lamp','cam','clock','junk','room',hand2=1); S.g['cam'].location.x=.35; S.pop.data.energy=0; s.look((.3,-19.5,7.8),(.1,-2,2.7),50,2.8,(0,-3.,2)); S.light('eve',(0,0,1)); s.poplight(1.3); S.time(9.1+v*.8); per=6 if v<1 else 4; c=n//per if v<1 else 2+(n-12)//4; j=n%per; press=j>=per-2; ph=(c*.12+(.12 if j>=2 else 0)); x=-1.7+ph*1.04
            s.m.pose(loc=(x,.2,0),yaw=.62,**s.walk(ph+1.05)); s.m.face.set(gx=.6); s.o.pose(loc=(3.6,.4,.52),yaw=-.6,tuck=.6,eye='open'); S.hand.show(not press)
            if not press: S.hand.at((x+.2+(.9 if j==0 else 0),-.45-(.8 if j==0 else 0),.45+(1.2 if j==0 else 0)),yaw=1.25,pitch=-.18,scale=.62,k='pinch')
            S.btn.location.z=1.86 if press else 2.0; b=V(S.g['cam'].location)+V(S.bt); S.hand2.at(b+V((.05,-.05,-.08 if press else .42)),yaw=.95,pitch=-.42,scale=.52,k='point'); S.lcd_img(s.lcd('w%d'%(c%4)))
    def s3(s,u):                                             # 远处走过来，手一张有一张没有
        S=s.S; n=int(round(u*12)); s.show('table','set','threads','pin','bench','lamp',hand=n%2); s.look((7.3,-2.3,1.75),(.05,1.05,1.25),37,1.3,(-.6,.2,1.2)); S.light('eve',(0,0,1)); p=S.pop; p.location=(8,-5,5); p.rotation_euler=(V((0,0,1))-p.location).to_track_quat('-Z','Y').to_euler(); p.data.energy=700; p.data.size=3; p.data.color=(1,.93,.84); ph=u*1.25; x=-3.3+ph*1.04
        s.m.pose(loc=(x,.2,0),yaw=1.35,**s.walk(ph,hyaw=-.15)); s.m.face.set(gx=.3,mouth='laugh' if u>1 else 'smile'); s.o.pose(loc=(3.9,.35,.52),yaw=-1.75,tuck=.6*(n%3!=0),h=.10*(n%3==0),eye='happy' if n%6>2 else 'open')
        if n%2: S.hand.at([(x-.2,-.3,1.9),(x+.1,-.35,.5),(x-.35,-.1,1.1),(x+.25,-.4,.9)][(n//2)%4],yaw=.45+.3*h1(n),pitch=-.35,scale=.56,k=['pinch','pinch','point','open'][(n//2)%4])
    def s4(s,u):                                             # 换脸
        S=s.S; n=int(round(u*12))
        if u<.75:
            s.show('table','tray','junk',man=0,org=0,hand=1); s.look((-2.5,-8.6,5.2),(-3.0,-4.75,.15),52,1.5); S.light('eve',(-3.4,-4.6,0),kpos=(-7,-3,6)); c=V(S.tr[7].location); w=S.g['tray'].matrix_basis@c; k=seq(u,(0,0),(.25,1),(.42,2)); hide(S.tr[7],False); S.tr[7].location.z=.09 if k<2 else .09+.35*(n-4); hide(S.tr[7],k==2 and False)
            S.hand.at(w+V((.10,.0,[.9,.12,.12+.35*(n-4)][k])),yaw=.95,pitch=-.30,scale=.50,k='open' if k==0 else 'pinch'); return
        S.tr[7].location.z=.09; v=u-.75; s.show('table','set','threads','pin'); s.look((-.55,-4.4,1.72),(-.6,0,1.66),66,1.3,(-.6,-.45,1.6)); S.light('eve',(-.6,0,1.5)); i=min(3,int(v/.4375)); j=int((v-i*.4375)*12+.01); A=[('open','smile',0),('wide','o',.9),('half','sad',-.7),('happy','laugh',.7)]
        cur=A[i]; e,mo,br=cur; nxt=A[min(3,i+1)]; s.m.pose(loc=(-.6,0,0),hyaw=[.05,-.10,.10,-.04][i],hrol=[0,.03,-.09,.06][i],hpit=[0,-.05,.12,-.05][i]); s.o.pose(loc=(3.9,.35,.52)); hold=j<3 or i==3
        s.m.face.set(eye=e,mouth=mo if hold else None,brow=br); hv=i<3 and j>=3 or (i>0 and j==0); S.hand.show(hv)
        if hv: S.hand.at(((-.42,-.62,1.36) if j==3 or j==0 else (-.05,-1.0,1.15)),yaw=1.30,pitch=-.02,scale=.40,k='pinch'); 
    def s5(s,u):                                             # 半夜，越来越错
        S=s.S; n=int(round(u*12)); m=s.m; N='night'
        if u<1.5:                                            # 胳膊装反
            s.show('table','set','threads','pin','clock'); S.g['clock'].location=(-2.9,1.9,-.1); s.look((-.95,-6.9,1.95),(-1.05,0,1.42),56,1.3,(-.8,-.2,1.4)); S.time(1.4); S.light(N,(-.6,0,1.2),fill=1.6); k=seq(u,(0,0),(.25,1),(.42,2),(.67,3),(.83,4)); 
            m.pose(loc=(-.6,0,0),yaw=.0,hyaw=-.35 if k==4 else 0,hrol=.06 if k==4 else 0,hpit=.12 if k==4 else 0); m.face.set(gx=-.9 if k==4 else 0,gy=-.4 if k==4 else 0,mouth='flat' if k>1 else 'smile',brow=.6 if k==4 else 0)
            if k>=2: m.rev_arm(hip=.6); m.off_arm(to=1 if k>2 else None)
            S.hand.show(k<4); (S.hand.at([(-1.3,-.6,1.6),(-1.08,-.2,.85),(-1.9,-.9,.9),(-1.35,-.25,1.05)][k],yaw=-1.25,pitch=-.25,scale=.46,side=-1,k='open' if k==0 else 'pinch') if k<4 else 0)
        elif u<3.:                                           # 嘴贴到额头上
            v=u-1.5; s.show('table','set','threads','pin'); s.look((-.5,-4.9,1.75),(-.6,0,1.68),62,1.3,(-.6,-.45,1.6)); S.light(N,(-.6,0,1.5),fill=1.6); k=seq(v,(0,0),(.17,1),(.33,2),(.5,3),(.67,4),(1.17,5)); m.pose(loc=(-.6,0,0),hrol=[0,0,0,.05,.05,-.04][k],hpit=-.03); up=(0.03,-.66,.31); m.rev_arm()
            m.face.set(eye='open',gy=1. if k>=4 else .2,gx=0,mouth=['flat','flat','laugh','laugh','laugh','laugh'][k],mabs=up if k>=3 else None,brow=1. if k>=4 else 0)
            if k==2: m.face.set(eye='open',mouth='laugh',mabs=(.35,-.9,.05),gx=.6)
            S.hand.show(k<4); (S.hand.at([(-.1,-.9,1.3),(-.42,-.62,1.34),(-.25,-1.05,1.62),(-.46,-.78,1.95)][k],yaw=1.28,pitch=-.05-.08*k,scale=.40,k='pinch') if k<4 else 0)
        else:                                                # 茶杯忘在路中间
            v=u-3; s.show('table','set','threads','pin','bench','mug','lamp',hand=1); s.look((-.35,-10.2,2.3),(-.25,0,1.95),52,1.5,(-.8,0,1.2)); S.light(N,(-.5,0,1),fill=1.5); s.o.pose(loc=(3.6,.4,.52),yaw=-.8,tuck=.6,eye='shut' if n%8>5 else 'open'); hit=v>.55; ph=v*1.5; x=min(-.78,-1.7+v*1.6); b=(n%4<2)*1.
            w=s.walk(ph,L=.24,hyaw=0); w['lean']=.22 if hit else 0; m.pose(loc=(x+.05*b*hit,.35,0),yaw=1.25,sq=.05*b*hit,**w); m.rev_arm(); m.face.set(eye='squeeze' if hit and b else 'open',gx=.4,mouth='laugh',mabs=(0.03,-.66,.31))
            S.g['mug'].location=(.8+.0*b,.75,0); S.hand.at((x-.42-(.55 if not b else 0),.1,1.05),yaw=-.95,pitch=-.42,scale=.62,side=1,k='point')
    def frozen(s,x=-1.0,y=.35,sh=0):                         # 没拍完的那一步：单脚悬空
        s.m.pose(loc=(x,y,sh),yaw=.55,lean=.10,hip=.60,fl=(.13,-.36,.26,-.5,.05),fr=(-.13,.05,0,0,-.1),hl=(.46,-.10,.72),hr=(-.42,.2,.7),hyaw=-.34); s.m.rev_arm()
    def cap_cloud(s): c=s.S.cl[0]; c.location=s.m.root.matrix_basis@V((0,-.24,2.10)); c.rotation_euler=(0,.08,s.m.root.rotation_euler.z); c.scale=(.94,1.0,.95)
    def s6(s,u):                                             # 手慢下来，倒了
        S=s.S; n=int(round(u*12)); m=s.m; N='night'; MU=(0.03,-.66,.31)
        if u<1.25:
            s.show('table','set','threads','pin','bench','mug','lamp',hand=1); s.look((-.35,-10.2,2.3),(-.25,0,1.95),52,1.5,(-.6,-.3,1.0)); S.light(N,(-.5,0,1),fill=1.5); s.frozen(); m.face.set(gx=.3,mouth='laugh',mabs=MU); s.o.pose(loc=(3.6,.4,.52),yaw=-.8,tuck=.6)
            k=seq(u,(0,0),(.33,1),(.67,2),(.92,3),(1.0,4)); P=[(-.05,-.75,.75),(.05,-.85,.95),(.25,-1.2,.62),(.35,-1.4,.10),(.35,-1.4,.10)][k]; S.hand.at(P,yaw=1.2,pitch=[-.18,-.22,-.30,-.12,-.10][k],scale=.62,k=['pinch','pinch','open','limp','limp'][k])
        elif u<2.5:                                          # 从布景这边看出去：一个很大的他，趴下了
            v=u-1.25; s.show('table','set','bench','mug','cam','giant','room','lamp','junk',hand=1,clouds=0); [hide(x,x.name[:5]!='floor') for x in S.g['set'].children]; s.look((-3.4,11.,6.6),(-2.2,-4.5,3.6),36,2.8,(-1.6,-3,2.2)); S.light(N,(-1.8,-5.2,2.4),fill=2.4,kpos=(-6.5,-1.2,9.0)); S.g['cam'].location.x=2.6; d=seq(v,(0,7.),(.17,3.2),(.25,.0),(.33,-.25),(.42,.10),(.5,0)); sh=seq(v,(0,0),(.25,.28),(.33,.34),(.42,.14),(.5,0)); S.gh.location.z=4.6+d; s.frozen(sh=sh); m.face.set(mouth='laugh',mabs=MU); s.o.pose(loc=(3.6,.4,.52+sh*1.6),yaw=-.8,tuck=.6-sh); S.g['mug'].location=(.8,.75,sh*.4)
            S.hand.at((3.6,-3.0,.22),yaw=.10,pitch=-.05,scale=.95,k='limp'); S.g['cam'].location.z=2.12+sh*.3; S.gface.set('half' if v<.25 else 'shut','tiny' if v<.25 else 'o',brow=-.3); [hide(x) for x in S.gplates]
            [hide(c,v<.17) for c in S.g['giant'].children if c.name.startswith('back')]
        else:                                                # 图钉掉了，云掉下来
            v=u-2.5; s.show('table','set','threads','pin','mug','star'); hide(S.g['star'],v<.17); s.look((-.9,-8.8,4.0),(-.85,0,3.60),44,1.8,(-.9,.4,2.6)); S.light(N,(-.6,0,1.6),fill=1.6); s.frozen(); m.face.set(mouth='laugh',mabs=MU,gx=0)
            f=max(0,v-.17); p=S.g['pin']; p.location=V(stage.HOLE)+V((.25*f*2,-1.6*min(1,f*2.2),.7*f*4-9.*f*f*2)) if f>0 else V(stage.HOLE)+V((.02*(n%2),.05-.12*(n%2),.02*(n%2))); p.rotation_euler=(f*14,f*9,0); hide(p,p.location.z<0)
            q=max(0,v-.25)/.5; a=V(S.home[0]); 
            if q>0: s.cap_cloud(); b=V(S.cl[0].location); q=min(1,q); S.cl[0].location=a.lerp(b,ss(0,1,q))+V((.45*math.sin(q*TAU),-.5*math.sin(q*math.pi),0)); S.cl[0].rotation_euler=(0,.4*math.sin(q*TAU),.55*q); S.cl[0].scale=[mix(1,x,q) for x in(.94,1.,.95)] if v<.75 else (1.08,1.1,.76) if v<.84 else (.94,1.,.95)
    def s7(s,u):                                             # 没人了
        S=s.S; n=int(round(u*12)); m=s.m; s.show('table','set','threads','mug','star','bench'); s.look(*((((-1.0,-5.7,1.78),(-.92,0,1.72),50) if u<1. or u>=2. else ((-.92,-5.7,1.70),(-.86,0,1.66),92)) + (1.4,(-.9,-.2,1.6)))); S.light('night',(-.6,0,1.5),fill=1.5); MU=(0.03,-.66,.31); s.frozen(); s.cap_cloud(); s.o.pose(loc=(3.6,.4,.52)); f=m.face
        ey=seq(u,(0,(0,0)),(1.17,(-1.7,0)),(1.5,(1.7,0)),(1.92,(0,0))); f.set(gx=ey[0],gy=ey[1],mouth='laugh',mabs=MU,eye='shut' if 1.75<=u<1.92 else 'open'); L=dict(loc=(-1.0,.35,0),yaw=.55,lean=.10,fl=(.13,-.36,.26,-.5,.05),fr=(-.13,.05,0,0,-.1)); H0=(.46,-.10,.72)
        if u>=2.0:                                           # 自己把嘴揭下来，贴回去
            k=seq(u,(2.0,0),(2.17,1),(2.33,2),(2.5,3),(2.92,4)); hl=[(.40,-.55,1.4),(.12,-.74,1.86),(.22,-.80,1.55),(.14,-.62,1.36),H0][k]; m.pose(**L,hl=hl,el=(.22,-.05,.0),hr=(-.42,.2,.7),hyaw=-.34,hrol=[0,.04,0,-.05,.0][k]); m.rev_arm(); f.set(gx=[.2,0,.3,0,0][k],gy=[.8,1,-.3,-.8,0][k],mouth='laugh' if k<4 else 'flat',mabs=[MU,MU,(.16,-.92,.05),None,None][k],eye='squeeze' if k==3 else 'open')
        if u>=3.0:                                           # 胳膊拔下来，拧一圈，装好
            k=seq(u,(3.0,0),(3.17,1),(3.33,2),(3.5,3),(3.75,4)); m.pose(loc=(-1.0,.35,0),yaw=[.35,.3,.3,.3,.45][k],hip=.60,fl=(.13,-.1,0,0,.1),fr=(-.13,.05,0,0,-.1),hl=[(-.10,-.42,1.02),(-.25,-.55,.95),(-.15,-.5,.9),H0,H0][k],el=(.15,-.18,-.1),hr=(-.42,-.06,.62) if k!=3 else (-.6,-.25,1.35),hyaw=[-.45,-.45,-.35,-.35,.25][k],hpit=.05)
            if k==0: m.rev_arm()
            if k in(1,2): m.rev_arm(out=(-.55,-.35,.05) if k==1 else (.1,-.5,.45))
            f.set(gx=[-.8,-.8,-.4,-.6,.9][k],gy=[-.4,-.4,0,.3,0][k],mouth=['flat','wave','wave','smile','smile'][k],brow=[0,.5,.5,.6,.5][k])
        s.cap_cloud()
        if u>=3.67: c=S.cl[0]; q=(u-3.67)*3; c.location=V(c.location)+V((-.9*q,.35*q,-2.3*q*q)); c.rotation_euler=(0,-1.2*q,.5)
    ST=[(-1.0,.35),(-.95,-.50),(-.45,-1.10),(.35,-1.45),(1.2,-1.6)]
    def s8(s,u):                                             # 小橙块按快门：第一下没按动
        S=s.S; n=int(round(u*12)); m=s.m; s.show('table','set','threads','mug','star','bench','cam','lamp'); c=V(S.g['cam'].location); s.look((3.3,-15.4,8.6),(1.45,-3.6,.85),52,3.2,c+V((.6,2,1.2))); S.light('night',(0,-1,1),fill=2.2); s.poplight(1.); b=c+V(S.bt)
        J=[(0.,.0),(.75,.55),(1.42,1.0),(2.25,.8),(2.75,.8),(3.25,.8),(3.62,.7)]; LA=[1.17,1.92,2.58,3.08,3.5,3.87]                     # 起跳、落地
        z=0; sq=0; pr=0; TK=[(.80,1.17,.6),(1.42,1.92,1.55),(2.25,2.58,.9),(2.75,3.08,.9),(3.25,3.5,.8),(3.62,3.87,.7)]
        for a,d,hh in TK:
            if a<=u<d-1e-6: q=(u-a)/(d-a); z=hh*4*q*(1-q); sq=-.10
            if a-.17<=u<a-1e-6: sq=.22
            if d-1e-6<=u<d+.17: sq=.25; pr=.05 if hh==.6 else .16
        x0=0
        if u<.5: q=cl(u/.42); b0=b+V((-1.6,.0,-.1)); p=b0.lerp(b,q); p.z+=.9*4*q*(1-q)*.8; s.o.pose(loc=p,yaw=-1.2+1.5*q,tuck=.3)
        else: s.o.pose(loc=b+V((0,0,z-pr)),yaw=.35 if u<1.3 or u>2 else -.5,sq=sq,tuck=.5*(z>0),eye='shut' if (.5*(z>0) and u>1.4 and u<2) else 'open',gy=-1 if .5<u<.75 or 1.25<u<1.42 else 0,roll=.06*math.sin(n*2) if 1.17<=u<1.4 else 0)
        S.btn.location.z=2.0-pr; k=sum(u>=a+.17 for a in(1.92,2.58,3.08,3.5)); x,y=s.ST[k]; P=[s.walk(.12+.25*i) for i in range(5)]; m.pose(loc=(x,y,0),yaw=[.35,.2,.45,.7,.6][k],**P[k]); m.face.set(gx=.2,gy=.4,mouth='smile'); S.lcd_img(s.lcd('g%d'%sum(u>=a-1e-6 for a in(1.92,2.58,3.08,3.5)))) if u>=1.92 else S.lcd_img(s.lcd('g0'))
    def eight(s,th):                                         # 两片镜片上的 ∞，中间跨过鼻梁
        x=2.95*math.sin(th); y=-.84*math.sin(2*th); dx=2.95*math.cos(th); dy=-1.68*math.cos(2*th); hop=max(0,1-(x/.95)**2); return x,y-5.6,math.atan2(dx,-dy),.55*hop**.8 if hop>0 else 0
    def track(s,a,b):                                        # 冰上划出来的印子
        b=max(b,a+.02); P=[]; 
        for i in range(s.S.tn): x,y,_,_=s.eight(mix(a,b,i/(s.S.tn-1))); P.append((x,y,s.S.ice-.028 if abs(x)>.36 else -.3))
        me=s.S.trail.data; me.vertices.foreach_set('co',tube_np(P,.030,.006,n=6,up=(0,0,1)).astype(np.float32).ravel()); me.update(); hide(s.S.trail,False)
    def skate(s,th,beat,lift=0):
        x,y,yaw,z=s.eight(th); b=beat%2; q=b if b<1 else 2-b; w=ss(0,1,abs(math.sin(math.pi*beat/2))); L=int(math.floor(beat/2))%2; tu=1 if z>.12 else 0; sw=.62*w*(1-tu*.7); up=.30*w+.18*tu
        g=(.06,-.06,.14*tu,0,.05); e=(.18+.14*w,sw,up,.7*w,.35); fl,fr=(g,e) if L else (e,g); fl=(abs(fl[0]),*fl[1:4],fl[4]); fr=(-abs(fr[0]),*fr[1:4],-fr[4]); cv=math.sin(th)*(.30 if 1 else 0)
        s.m.pose(loc=(x,y,s.S.ice-.03+z),yaw=yaw,roll=-cv*.8,lean=.26*w,hip=.58-.05*w+.05*tu,fl=fl,fr=fr,hl=(.66,-.25+.3*w*(1 if L else -1),1.02+.12*w),hr=(-.66,-.25-.3*w*(1 if L else -1),1.02+.12*w),el=(.05,.05,.03),er=(-.05,.05,.03),hpit=-.22*w,hyaw=-.25*math.sin(th))
        x2,y2,yw2,z2=s.eight(th-.62); s.o.pose(loc=(x2,y2,s.S.ice-.03+z2),yaw=yw2+.25*math.sin(beat*math.pi),roll=.12*math.sin(math.pi*beat),tuck=.3+.4*(z2>.1),eye='happy' if z2>.05 else 'open')
    def s9(s,u):                                             # 顺了
        S=s.S; m=s.m; G=('table','gls','junk','room','lamp','set','threads','star','bench','mug')
        if u<1.75:                                           # 脚：一格，一格，然后滑出去
            s.show(*G); hide(S.g['room']); t0=.75; S.light('night',(-1.6,-4.4,.3),fill=1.7,kpos=(-6,-5.5,6.5)); j0=min(5,int(u/.125)); y0=[-2.45,-2.75,-3.05,-3.40,-3.70,-4.02][j0]; z0=[0,-.1,-.1,-.1,.02,.22][j0]; 
            if u<t0: i=min(5,int(u/.125)); m.pose(loc=(-1.75,y0,z0),yaw=.0,**(s.walk(.30+i*.26) if i<5 else dict(hl=(.62,-.1,.98),hr=(-.62,-.1,.98),el=(.05,.05,.03),er=(-.05,.05,.03),fl=(.12,-.05,0,0,.1),fr=(-.12,.03,0,0,-.1)))); s.cy=0; cx=-1.75; cy=y0
            else: v=u-t0; e=v*2.05-.35*v*v; cx=-1.75+.35*v*v; cy=-4.02-e; m.pose(loc=(cx,cy,mix(.22,S.ice-.03,ss(.04,.26,v))),yaw=.0+.35*v,lean=.10,hip=.585,fl=(.12,-.16-.06*math.sin(v*3),0,0,.1),fr=(-.12,.12+.35*ss(.2,.9,v),.14*ss(.2,.9,v),.5*ss(.2,.9,v),-.25),hl=(.62,-.1,.98),hr=(-.62,-.1,.98),el=(.05,.05,.03),er=(-.05,.05,.03),hpit=.35*(1-ss(.3,.8,v)))
            m.face.set(gy=-.8 if u<1.2 else 0,eye='wide' if u>.8 else 'open',mouth='o' if u>.8 else 'smile'); s.o.pose(loc=(-3.0,-2.2,0),yaw=.6)
            q=ss(.95,1.6,u); s.look((-5.4+1.0*q,-6.0-3.2*q,2.2-.3*q),(cx-.05,cy-.12,mix(.20,1.05,q)),mix(165,46,q),1.5,(cx,cy-.1,.3))
        elif u<4.75:                                         # 环绕
            s.show(*G); v=u-1.75; th=-.5+v*TAU/4.; s.skate(th,(u)*2); m.face.set(eye='happy' if v%1<.5 else 'open',mouth='laugh',gx=.2); S.light('night',(0,-5.6,.5),fill=1.8,kpos=(-6.5,-7.5,8)); a=1.0-v*.66; r=9.0-.9*math.sin(v*1.0); mx,my=s.m.root.location.x,s.m.root.location.y; s.track(-.5,th); s.look((r*math.sin(a),-5.6-r*math.cos(a),2.9+1.0*math.sin(v*.9)),(mx*.62,mix(-5.6,my,.5),1.55),42,1.8,(mx,my,1.1))
        elif u<6.5:                                          # 正俯视：眼镜框，∞
            s.show(*G); hide(S.g['lamp']); v=u-1.75; w=u-4.75; th=-.5+v*TAU/4.; s.skate(th,u*2); s.track(-.5,th); m.face.set(eye='happy',mouth='laugh'); S.light('night',(0,-5.6,.5),fill=1.6,kpos=(-7,-7,8)); s.look((0,-5.6,13.6-1.2*w),(0,-5.59,0),36,4.,roll=math.pi/2-.10+.12*w)
        else:                                                # 举起来，转
            s.show(*G); w=u-6.5; sp=ss(0,.35,w)*w*7.6-1.2*w*w; cx,cy=-2.05,-5.5; S.light('night',(cx,cy,1.2),fill=1.8,kpos=(-6.5,-9.,7)); m.pose(loc=(cx,cy,S.ice-.03),yaw=.3+sp*1.0,hip=.60,fl=(.07,-.05,0,0,.3),fr=(-.05,.12,.10,.5,-.4),hl=(.38,-.12,2.26),hr=(-.38,-.12,2.26),el=(.30,-.02,-.1),er=(-.30,-.02,-.1),hpit=-.30); m.face.set(eye='happy',mouth='laugh'); s.o.pose(loc=(cx+.10*math.sin(.3+sp),cy-.10*math.cos(.3+sp),2.20+S.ice),yaw=.3+sp,tuck=.55,eye='happy'); s.look((cx+.7-1.0*w,-12.0,1.0+.5*w),(cx,cy,1.55),50,1.7,(cx,cy-.3,1.4))
    def s10(s,u):
        S=s.S; m=s.m; G=('table','gls','junk','lamp','set','threads','star','bench','mug')
        if u<1.33:                                           # 躺在镜片上喘气
            s.show(*G); hide(S.g['lamp']); S.light('night',(-2,-5.5,.3),fill=1.5,kpos=(-6.5,-8.5,6)); br=.025*math.sin(u*5); m.pose(loc=(-2.45,-6.35,S.ice+.20),pitch=-math.pi/2,yaw=0,sq=br,hip=.60,fl=(.20,-.05,.02,0,.5),fr=(-.20,-.05,.02,0,-.5),hl=(.62,.12,1.05),hr=(-.70,.12,1.15),el=(.04,.02,.03),er=(-.04,.02,.03)); m.face.set(gx=.0,gy=.3+.4*ss(.4,.8,u),mouth='laugh' if u<.6 else 'tiny',eye='shut' if .5<=u<.62 else 'open'); s.o.pose(loc=(-1.12,-5.05+.0,S.ice+.02),yaw=.35,tuck=.9,sq=.05+br,pitch=-1.15,eye='open',gy=.4); s.look((-2.0,-6.0,7.4-.25*u),(-2.0,-5.55,0),44,2.6)
        else:                                                # 背影，两个小脑袋，纸板上的洞
            s.show(*G); v=u-1.33; S.light('night',(-.5,-3.5,.8),fill=1.4); m.pose(loc=(-1.62,-4.10,.05),yaw=math.pi-.12,hip=.16,fl=(.16,-.62,.10,-.6,.1),fr=(-.16,-.62,.10,-.6,-.1),hl=(.42,.24,.24),hr=(-.42,.24,.24),hpit=-.38-.10*ss(.2,.6,v),lean=-.12); m.face.set(gy=1); s.o.pose(loc=(-.62,-4.05,.17),yaw=math.pi+.10,tuck=.85,pitch=-.32-.1*ss(.4,.8,v)); s.look((-.80,-9.8,1.0),(-.85,0,3.70),38,5.5,(-1.3,-4.0,1.5))
    def s11(s,u):
        S=s.S; m=s.m; n=int(round(u*24))
        if u<2:                                              # 把云拖过来，盖在小拇指上
            s.show('table','gls','junk','lamp','set','threads','star','bench','mug',hand=1); hide(S.g['lamp']); S.light('night',(.6,-1.5,.8),fill=1.8); p=S.pop; p.location=(-2.5,-8,4.5); p.rotation_euler=(V((0,-1.5,.6))-p.location).to_track_quat('-Z','Y').to_euler(); p.data.energy=420; p.data.size=3; p.data.color=(1,.90,.76); S.hand.at((1.15,-1.35,.16),yaw=1.22,pitch=-.05,scale=.85,k='limp'); q=ss(-.35,1.05,u); C=V((mix(-1.3,1.25,q),mix(-1.9,-1.55,q),.34+.42*ss(.55,1.0,u))); c=S.cl[0]; c.location=C; c.scale=(1.0,1.15,.80-.12*ss(1.0,1.25,u)); c.rotation_euler=(0,-.10*math.sin(u*9)*(u<1),.35)
            ph=u*2.1; m.pose(loc=(C.x-1.28,C.y-.10,0),yaw=1.45 if u<1.15 else 1.1,**(s.walk(ph,hl=(.24,-.52,.80),hr=(-.24,-.52,.80),lean=.20,hyaw=-.2) if u<1.05 else dict(hl=(.24,-.60,.72+.10*max(0,math.sin((u-1.25)*14))*(u<1.75)),hr=(-.40,-.06,.62),lean=.16,hyaw=-.1,hpit=.10))); m.face.set(mouth='tiny',eye='half' if u>1.2 else 'open'); s.o.pose(loc=(C.x-.55,C.y-.92,0),yaw=1.9,step=ph*1.3 if u<1.05 else None,pitch=.08 if u<1.05 else 0,eye='open'); q2=ss(0,1.1,u); s.look((-1.3+.5*q2,-10.4,2.7),(mix(-.35,.30,q2),-1.5,1.15),50,2.,(.0,-1.9,.9))
        else:                                                # 自拍：嘀、嘀、嘀嘀嘀
            v=u-2; s.show('table','set','threads','star','bench','mug','lamp'); s.photo(v)
    def photo(s,v,light='night'):
        S=s.S; m=s.m; s.show('table','set','threads','star','bench','mug','lamp') if light=='night' else None; hide(S.g['lamp']); hide(S.cl[0]); S.light(light,(2.6,0,1),fill=1.9 if light=='night' else 1.); s.look((2.8,-9.2,1.9),(3.12,.3,1.72),50,2.2,(3.4,.3,1.1)); bx,by=3.9,.35; pz=.52
        wv=v<1.05; m.pose(loc=(bx-.62,by+.05,pz-.42),yaw=-.10,hip=.50,fl=(.14,-.42,.30,-.15,.15),fr=(-.14,-.42,.30,-.15,-.15),hl=(.42,-.05,.50) if v<1.45 else (.52,-.02,.58),hr=(-.55,-.22,1.25+.10*math.sin(v*22)) if wv else (-.40,-.1,.50),er=(-.2,.0,-.1),hrol=.0 if v<1.45 else .10,hyaw=.25 if 1.1<v<1.5 else .06); m.face.set(mouth='laugh' if v>.9 else 'smile',gx=.5 if 1.1<v<1.5 else 0,eye='open')
        a,b,c=.25,1.17,1.45
        if v<a: s.o.pose(loc=(2.85,-6.5,2.35-37*max(0,v)**2),yaw=math.pi-.2,tuck=.3)
        elif v<b: q=(v-a)/(b-a); s.o.pose(loc=(mix(2.85,bx+.40,q),mix(-6.5,-1.0,q),.05*abs(math.sin(v*26))),yaw=math.pi-.35,step=v*4.6,roll=.10*math.sin(v*26))
        elif v<c: q=(v-b)/(c-b); s.o.pose(loc=(mix(bx+.40,bx+.36,q),mix(-1.0,by-.02,q),pz*q+.75*4*q*(1-q)),yaw=mix(math.pi-.35,-.12,q),tuck=.6)
        else: s.o.pose(loc=(bx+.36,by-.02,pz),yaw=-.12,tuck=.6,sq=.25*math.exp(-(v-c)*14)*math.cos((v-c)*30),eye='happy' if v>1.6 else 'open')
    def s12(s,u):                                            # 早上
        S=s.S; m=s.m; n=int(round(u*12)); M='morn'
        if u<1.5:
            s.show('table','gls','junk','set','threads','bench','mug',man=0,org=0,hand=1); S.light(M,(1.2,-1.5,.5)); k=seq(u,(0,0),(.5,1),(.58,0),(.75,1),(.83,0),(1.0,2)); z=[0,.05,.55][k]; S.hand.at((1.15,-1.35,.16+z),yaw=1.22,pitch=-.05+[0,.02,.10][k],roll=[0,.0,-.12][k],scale=.85,k='limp' if k<2 else 'flat'); c=S.cl[0]; c.location=(1.25,-1.55,.76+[0,.06,.62][k]); c.scale=(1.0,1.15,.68); c.rotation_euler=(0,-.3*(k==2),.35); s.look((.0,-9.4,2.7),(1.5,-1.5,1.05),50,2.)
        elif u<3.33:                                         # 相机背屏：多出来的那一张；快门键上四个脚印
            v=u-1.5; s.show('table','set','threads','bench','mug','cam','prints',hand2=1); hide(S.g['mug']); S.light(M,(1,-6,3)); hide(S.cl[0]); S.g['cam'].location.x=.75; c=V(S.g['cam'].location); s.photo_pose(); s.look((1.15-.1*v,-15.4,5.5-.1*v),(.95,-8.6,2.55),50,3.6,c+V((.4,-.4,.6))); S.lcd_img(s.lcd('p')); b=c+V(S.bt); k=seq(v,(0,0),(.25,1),(.42,2),(1.17,3)); S.hand2.at(b+V([(-1.4,-1.0,1.4),(-.25,-.1,.42),(-.12,-.05,.24),(-.55,-.4,.75)][k]),yaw=-1.15,pitch=-.42,scale=.56,side=-1,k='point')
        else:                                                # 一根手指头，摸了摸小橙块的头
            v=u-3.33; s.show('table','set','threads','bench','mug'); hide(S.cl[0]); S.light(M,(3.4,0,1)); s.photo_pose(); k=seq(v,(0,0),(.17,1),(.33,2),(.42,1),(.58,2),(.67,1),(.83,0),(.92,9)); S.hand.show(k<9); sq=.14 if k==2 else 0; s.o.pose(loc=(4.26,.33,.52),yaw=-.12,tuck=.6,sq=sq,eye='happy' if k in(1,2) else 'open',gx=-1.7 if v>=1.25 else 0); m.face.set(mouth='smile',gx=1.7 if v>=1.08 else 0,eye='open'); s.look((3.2,-6.6,1.75),(3.62,.3,1.50),52,1.8,(3.6,.1,1.4))
            if k<9: S.hand.at([(5.1,-.8,2.3),(4.30,.22,1.16),(4.30,.22,1.02)][k],yaw=.95,pitch=-.55,scale=.52,k='point')
    def photo_pose(s): s.m.pose(loc=(3.28,.40,.10),yaw=-.10,hip=.50,fl=(.14,-.42,.30,-.15,.15),fr=(-.14,-.42,.30,-.15,-.15),hl=(.52,-.02,.58),hr=(-.40,-.1,.50),hrol=.10,hyaw=.06); s.m.face.set(mouth='laugh'); s.o.pose(loc=(4.26,.33,.52),yaw=-.12,tuck=.6,eye='happy')
    CUTS=[(0,'s1'),(4,'s2'),(8,'s3'),(10,'s4'),(12.5,'s5'),(17.5,'s6'),(21,'s7'),(25,'s8'),(29,'s9'),(37,'s10'),(40,'s11'),(44,'s12')]
    def draw(s,f):
        t=s.t=f/24; i=max(k for k,(a,_) in enumerate(s.CUTS) if a<=t+1e-6); a,nm=s.CUTS[i]; b=0 if SM0<=t<44 else int(t*12+.01)+1; K.boil(b); getattr(s,nm)(t-a+1e-7); fl=1 if b==0 else 1+(h1(b*3.3)-.5)*.05; s.S.key.data.energy*=fl; bpy.context.view_layer.update(); w=world_to_camera_view(s.SC,s.cam,V((stage.HOLE[0],4.28,stage.HOLE[2]))); s.star=[round(w.x,4),round(1-w.y,4)] if w.z>0 and not s.S.g['star'].children[0].hide_render else None
    # ---------- 相机屏幕里的小照片 ----------
    def lcd(s,k): p=os.path.join(HERE,'lcd',k+'.jpg'); return p if os.path.exists(p) else os.path.join(HERE,'lcd','blank.jpg')
    def lcd_all(s):
        os.makedirs(os.path.join(HERE,'lcd'),exist_ok=True); r=s.SC.render; q=(r.resolution_x,r.resolution_y,r.resolution_percentage); r.resolution_x,r.resolution_y,r.resolution_percentage=960,624,100; S=s.S
        def go(k): bpy.context.view_layer.update(); r.filepath=os.path.join(HERE,'lcd',k+'.jpg'); bpy.ops.render.render(write_still=True); print('LOG lcd',k,flush=True)
        for i in range(4): s.show('table','set','threads','pin','bench'); S.light('eve',(0,0,1)); ph=.24+i*.12; s.m.pose(loc=(-1.7+ph*1.04,.2,0),yaw=.62,**s.walk(ph+1.05)); s.m.face.set(gx=.6); s.o.pose(loc=(3.6,.4,.52),yaw=-.6,tuck=.6); s.look((.6,-9.,2.3),(.6,0,1.75),50,2.); go('w%d'%i)
        for i in range(5): s.show('table','set','threads','mug','star','bench'); S.light('night',(0,-1,1),fill=2.); x,y=s.ST[i]; S.cl[0].location=(-1.9,1.3,.42); hide(s.o.root); s.m.pose(loc=(x,y,0),yaw=[.35,.2,.45,.7,.6][i],**s.walk(.12+.25*i)); s.m.face.set(gx=.2); s.look((.6,-9.,2.3),(.6,0,1.75),50,2.); go('g%d'%i)
        s.photo(1.75); s.look((3.3,-9.2,1.9),(3.35,.3,1.45),70,2.2,(3.2,.3,1.1)); s.S.pop.data.energy=0; go('p'); r.resolution_x,r.resolution_y,r.resolution_percentage=q

if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:]; mode=A[0]; F=Film(); r=F.SC.render
    if mode=='lcd': F.lcd_all()
    elif mode=='still':                                      # still 百分比 采样 秒,秒,…
        r.resolution_percentage=int(A[1]); F.SC.eevee.taa_render_samples=int(A[2])
        for x in A[3].split(','): f=int(round(float(x)*24)); F.draw(f); r.filepath=os.path.join(HERE,'out','st','%05.2f.jpg'%float(x)); t=time.time(); bpy.ops.render.render(write_still=True); print('TIME',x,round(time.time()-t,1),flush=True)
    elif mode=='seq':                                        # seq 目录 百分比 采样 起秒 止秒 [每几张取一张]
        d=os.path.join(HERE,A[1]); os.makedirs(d,exist_ok=True); r.resolution_percentage=int(A[2]); a,b=float(A[4]),float(A[5]); F.SC.eevee.taa_render_samples=int(A[3]) if a<19 else min(20,int(A[3])); st=int(A[6]) if len(A)>6 else 1; fs=sorted({pic(f) for f in range(int(a*24),int(b*24),st)}); T=time.time(); k=0
        for f in fs:
            p=os.path.join(d,'%04d.jpg'%f)
            if os.path.exists(p) and not os.environ.get('FORCE'): continue
            F.draw(f); r.filepath=os.path.join(d,'_tmp.jpg'); bpy.ops.render.render(write_still=True); os.replace(r.filepath,p); k+=1; open(os.path.join(d,'star.txt'),'a').write(json.dumps([f,F.star])+'\n')
            if k%10==0: print('TIME',f,k,'张 平均',round((time.time()-T)/k,2),flush=True)
        print('LOG done',k,round(time.time()-T),flush=True)
