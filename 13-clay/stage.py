# 桌面上的小摄影棚：剪垫、卡纸、棉花云、台灯、相机、那双大手、那个睡着的人
import math, random, os
import numpy as np
import clay as K
from clay import *

# ---------- 大手：几根粗条捏在一起 ----------
def hand_mesh(pose):
    def chain(p0,sp,fl,Ls,rs):
        P=[V(p0)]; a=0; d0=V((math.sin(sp),math.cos(sp),0)); up=V((0,0,1))
        for f,L in zip(fl,Ls): a+=f*D2; P.append(P[-1]+(d0*math.cos(a)-up*math.sin(a))*L)
        dors=(d0*math.sin(a)+up*math.cos(a)); return P,rs,dors,(d0*math.cos(a)-up*math.sin(a))
    F=pose['f']; B=[(-1.02,3.05,.05),(-.34,3.25,.10),(.34,3.15,.06),(.95,2.80,-.04)]; LL=[(1.25,.85,.62),(1.40,.95,.66),(1.30,.90,.62),(1.0,.68,.55)]; RR=[.40,.42,.40,.35]; C=[]
    for i in range(4): C.append(chain(B[i],F[i][0]*D2,F[i][1:],LL[i],RR[i]))
    T=pose['t']; thumb=[V(x) for x in T]; bm=bmesh.new(); nails=[]
    def add(vs,fs): b=[bm.verts.new(v) for v in vs]; [bm.faces.new([b[i] for i in f]) for f in fs]
    def fing(P,r,tipd):
        pts=[]; rad=[]                                             # 指节鼓一点，指肚圆
        P=[P[0]-(P[1]-P[0]).normalized()*.5]+P+[P[-1]+tipd*.22]
        for i in range(len(P)-1):
            for j in range(6): pts.append(P[i].lerp(P[i+1],j/6)); rad.append(r)
        pts.append(P[-1]); n=len(pts); q=[Vsm(pts,i) for i in range(n)]; rad=[r*(1.06-.10*(i/n))*(1 if i<n-4 else [.96,.84,.60,.22][i-n+4]) for i in range(n)]; add([tuple(v) for v in tube_np(q,rad,n=14)],tube_f(n,14))
    def Vsm(p,i): a=p[max(0,i-1)]; b=p[i]; c=p[min(len(p)-1,i+1)]; return (a+b*2+c)/4
    for (P,r,dors,td) in C: fing(P,r,td); nails.append((P[-1]+td*(-.10)+dors*(r*.86),td,dors,r*.70))
    td=(thumb[-1]-thumb[-2]).normalized(); fing(thumb,.46,td); s=td.cross(V((0,0,1))); do=V(pose['tn']).normalized(); nails.append((thumb[-1]-td*.08+do*.40,td,do,.36))
    palm=[(0,-.6,0,.95,.60),(0,.2,.02,1.05,.62),(-.05,1.2,.05,1.34,.66),(-.05,2.2,.08,1.46,.60),(-.02,2.9,.08,1.40,.50),(0,3.25,.06,1.18,.38),(0,3.4,.05,.5,.2)]; Q=[cr(palm,i/18) for i in range(19)]
    add([(q[0]+q[3]*math.copysign(abs(math.cos(a))**.8,math.cos(a)),q[1],q[2]+q[4]*math.copysign(abs(math.sin(a))**.8,math.sin(a))) for q in Q for a in [j/24*TAU for j in range(24)]]+[Q[0][:3],Q[-1][:3]],tube_f(19,24))
    add([tuple(v) for v in tube_np([(-.55,.7,-.05),(-.85,1.2,-.12),tuple(thumb[0]),tuple(thumb[0].lerp(thumb[1],.5))],[.55,.66,.60,.50],n=14)],tube_f(4,14))
    add([tuple(v) for v in tube_np([(0,-3.,0),(0,-2,0),(0,-1,0),(0,0,0)],[.95,.92,.88,.9],[.75,.72,.66,.62],n=20)],tube_f(4,20))
    me=bpy.data.meshes.new('h'); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('h',me); K.COL.objects.link(o)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.085; r.use_smooth_shade=True; q=o.modifiers.new('s','SMOOTH'); q.factor=.5; q.iterations=7; bpy.context.view_layer.update(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return m2,nails,C,thumb
POSE={                                                              # f: 四指 (岔开, 三节弯多少)；t: 拇指折线；tn: 拇指甲朝向
 'pinch':dict(f=[(8,42,42,18),(2,58,62,34),(-3,66,70,40),(-8,72,72,42)],t=[(-1.35,1.5,-.35),(-1.75,2.5,-1.0),(-1.42,3.35,-1.72),(-1.12,3.95,-2.12)],tn=(-.8,.35,.5)),
 'open' :dict(f=[(10,22,26,12),(2,28,30,16),(-4,34,34,18),(-10,40,36,20)],t=[(-1.35,1.5,-.35),(-1.98,2.4,-.8),(-2.10,3.3,-1.35),(-2.02,3.9,-1.7)],tn=(-.9,.1,.4)),
 'point':dict(f=[(4,14,10,6),(1,78,84,46),(-3,82,86,48),(-7,84,84,48)],t=[(-1.3,1.5,-.45),(-1.45,2.4,-1.1),(-.75,3.0,-1.45),(-.15,3.2,-1.55)],tn=(-.4,.2,-.8)),
 'flat' :dict(f=[(14,8,12,8),(4,6,12,8),(-6,8,14,8),(-17,10,14,10)],t=[(-1.35,1.4,-.2),(-2.05,2.1,-.32),(-2.45,2.9,-.38),(-2.6,3.5,-.42)],tn=(-.2,0,1)),
 'limp' :dict(f=[(10,20,26,16),(3,24,32,20),(-5,30,36,22),(-15,26,30,18)],t=[(-1.35,1.4,-.3),(-1.95,2.2,-.6),(-2.1,3.0,-.85),(-2.0,3.6,-1.0)],tn=(-.6,0,.8)) }
class Hand:                                                         # 换姿势就是换一只：定格里大家都这么干
    def __init__(s,side=1):
        s.g=empty('hand'); s.p={}; s.tip={}
        for k,P in POSE.items():
            me,nails,C,th=hand_mesh(P); G=empty('h_'+k,s.g); finish('hm',me,'Gskin',G,1.,.05); s.tip[k]=((C[0][0][-1]+C[0][3]*.2)+th[-1])/2 if k in('pinch','open') else C[0][0][-1]+C[0][3]*.12
            for c,td,do,r in nails:
                x=td.cross(do).normalized(); R=Matrix((x,td,do)).transposed(); ball('nail',c,(r*.72,r*.95,.075),'Gnail',G,R,n=18,dent=.0)
            s.p[k]=G
        ring=lambda nm,y,a,b,r,m:finish_ring(nm,y,a,b,r,m,s.g)
        s.slv=loft('sleeve',[(0,-1.5,0,1.05,.86),(0,-1.9,0,1.28,1.08),(0,-3,0,1.42,1.2),(0,-6,0,1.62,1.42),(0,-10,0,1.9,1.7),(0,-12,0,2.0,1.8)],'Gblue',s.g,n=30,k=26,up=(0,0,1),dent=.12,wob=lambda t,a:.03*math.sin(t*40+2*math.cos(a)))
        ring('c1',-1.42,1.12,.92,.30,'Gcream'); ring('c2',-3.1,1.42,1.2,.17,'Gcream'); s.set('pinch')
    def set(s,k): s.k=k; [hide(o,n!=k) for n,o in s.p.items()]
    def show(s,on=True): hide(s.g,not on); (s.set(s.k) if on else None)
    def at(s,tip,yaw=0,pitch=0,roll=0,scale=1.,side=1,k=None,grip=True):   # 让指尖正好落在 tip 上
        if k: s.set(k)
        s.g.rotation_mode='XYZ'; s.g.rotation_euler=(pitch,roll,yaw); s.g.scale=(scale*side,scale,scale); R=Euler((pitch,roll,yaw)).to_matrix(); t=s.tip[s.k]; s.g.location=V(tip)-(R@V((t.x*scale*side,t.y*scale,t.z*scale)) if grip else V((0,0,0)))
def finish_ring(nm,y,a,b,r,m,par): return obj(nm,tube_np([(math.cos(t)*a,y+.02*math.sin(3*t),math.sin(t)*b) for t in np.linspace(0,TAU,41)],r,n=12,up=(0,1,0)),tube_f(41,12),m,par,1.,.05)

def cloud(name,par=None,seed=1,w=1.):                               # 棉花：几团揉在一起，外面一层飞丝
    G=empty(name,par); R=random.Random(seed); L=[(0,0,.05,.50),(-.52,.03,-.06,.36),(.52,-.02,-.05,.38),(-.24,.02,.26,.34),(.26,0,.24,.36),(.86,0,-.14,.22),(-.85,0,-.15,.22)]; bt=bpy.data.textures.get('fluff')
    if not bt: bt=bpy.data.textures.new('fluff','CLOUDS'); bt.noise_scale=.16; bt.noise_depth=3
    vs=[]; fs=[]
    for x,y,z,r in L:
        o=ball('puff',(x*w,y,z),(r*w,r*.72*w,r*.86*w),'cotton',G,n=30,dent=0); d=o.modifiers.new('f','DISPLACE'); d.texture=bt; d.strength=.26*w; d.mid_level=.62
        for i in range(int(2300*r/.4)):
            a=R.uniform(0,TAU); b=math.asin(R.uniform(-1,1)); n=V((math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b))); p=V((x*w+n.x*r*w,y+n.y*r*.72*w,z+n.z*r*.86*w)); t=n.cross(V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)))).normalized(); q=n.cross(t); l=R.uniform(.05,.15)*w; th=R.uniform(1,5); P=[p-n*.04+n*(l*.55*j/5)+(t*math.sin(th*j/5)+q*(1-math.cos(th*j/5)))*l*.42 for j in range(6)]; bi=len(vs); vs+=list(tube_np(P,[.0010*w]*5+[.0004],n=3)); fs+=[tuple(bi+k for k in f) for f in tube_f(6,3)]
    obj('fuzz',vs,fs,'cotton',G,1.,0); return G
def cut(name,pts,y,th,m,par=None,edge='kraft'):                     # 卡纸剪片：正面颜色，侧边露出牛皮纸
    n=len(pts); vs=[(x,y,z) for x,z in pts]+[(x,y+th,z) for x,z in pts]; o=obj(name,vs,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],[m,edge],par,1.,0,False)
    for p in o.data.polygons: p.material_index=0 if len(p.vertices)>4 and p.center.y<y+th*.5 else 1
    return o
def hill(seed,x0,x1,base,amp,n=60):
    R=random.Random(seed); f=[(R.uniform(.3,1.4),R.uniform(0,6),R.uniform(.4,1)) for _ in range(4)]; xs=np.linspace(x0,x1,n); return [(x0,-.02)]+[(x,base+amp*sum(a*math.sin(x*w+p) for w,p,a in f)/2.4+R.uniform(-.012,.012)) for x in xs]+[(x1,-.02)]
def tape(c,w,h,rot,par=None,m='tapeS'): return box('tape',(0,0,0),(w,.012,h),m,par,bev=0).__setattr__('matrix_basis',Matrix.Translation(V(c))@Euler(rot).to_matrix().to_4x4())

HOLE=(-.95,4.10,6.55)                                               # 图钉／后来的星星
class Stage:
    def __init__(s):
        g=s.g={}; E=lambda n:g.setdefault(n,empty(n))
        T=E('table'); box('mat',(0,-2,-.17),(44,34,.1),'mat',T,.0); box('desk',(0,6,-.45),(90,60,.5),'desk' if 'desk' in MAT else 'black',T,.0)
        S=E('set'); box('floor',(0,.9,-.06),(12.6,7.0,.11),'card',S,.01); box('sky',(0,4.35,6.9),(12.6,.10,14.0),'sky',S,.01); s.sky=S
        cut('h3',hill(3,-6.3,6.3,2.1,.55),4.0,.09,'hill3',S); cut('h2',hill(8,-6.3,6.3,1.35,.45),3.65,.09,'hill2',S); cut('h1',hill(21,-6.3,6.3,.72,.28),3.30,.09,'hill1',S)
        for c,w,h,r in(((-6.0,4.28,9.3),1.5,.42,(0,.7,0)),((6.0,4.28,9.35),1.6,.42,(0,-.75,0)),((-5.7,4.28,1.9),1.3,.40,(0,.1,0)),((4.6,-2.45,.0),1.3,.5,(1.57,0,.3)),((-5.2,-2.4,.0),1.4,.5,(1.57,0,-.5)),((-3.6,3.27,.35),.36,.8,(0,.1,0))): tape(c,w,h,r,S)
        s.cl=[cloud('cl%d'%i,None,i+1,w) for i,w in enumerate((1.35,1.7,1.15))]; s.pinned=s.cl[0]
        s.home=[(-.95,3.95,6.15),(2.9,3.55,7.2),(-3.9,3.6,7.7)]
        for c,h in zip(s.cl,s.home): c.location=h
        TH=E('threads'); [cyl('thread',(s.home[i][0],s.home[i][1],8.3+.55),.008,2.2 if i==1 else 1.6,'white2',TH,n=6,bev=0) for i in(1,2)]
        P=E('pin'); cyl('pinh',(0,-.12,0),.13,.12,'pin',P,.10,rot=Matrix.Rotation(math.pi/2,3,'X')); cyl('pinb',(0,-.02,0),.17,.05,'pin',P,rot=Matrix.Rotation(math.pi/2,3,'X')); cyl('pinn',(0,.18,0),.018,.4,'steel',P,.004,n=10,bev=0,rot=Matrix.Rotation(-math.pi/2,3,'X')); P.location=(HOLE[0],HOLE[1]-.02,HOLE[2])
        H=E('star'); cyl('hole',(HOLE[0],4.285,HOLE[2]),.075,.02,'star',H,n=20,bev=0,rot=Matrix.Rotation(math.pi/2,3,'X'))
        b=E('bench'); box('eraser',(0,0,.27),(2.9,.95,.50),'white2',b,.07,4); box('wrap',(-.5,0,.27),(1.7,.975,.525),'hill2',b,.06,4); box('wrap2',(-.5,0,.27),(.34,.985,.535),'card',b,.05,3); b.location=(3.9,.5,0)
        # 台灯
        L=E('lamp'); LX=(-4.6,-1.7,8.6); s.LX=V(LX); cyl('base',(-8.2,4.2,.12),1.7,.35,'enamel',L,bev=.12); rod=lambda a,b,r,m='enamel':obj('rod',tube_np([V(a).lerp(V(b),i/6) for i in range(7)],r,n=12),tube_f(7,12),m,L,1.,0)
        rod((-8.2,4.2,.2),(-9.6,4.4,6.6),.13); rod((-9.6,4.4,6.6),(-5.7,-1.0,9.9),.13); ball('j',(-9.6,4.4,6.6),.28,'steel',L,dent=0); rod((-9.3,4.1,6.0),(-7.6,1.7,8.2),.05,'steel')
        d=(V((.3,.3,.4))-V(LX)).normalized(); R=V((0,0,-1)).rotation_difference(d).to_matrix(); c=V(LX); vs=[]; prof=[(1.45,0),(1.40,.35),(1.18,.9),(.82,1.35),(.42,1.65),(.36,2.2),(.30,2.3),(0.01,2.3)]
        for r,z in prof: vs+=[c+R@V((math.cos(a)*r,math.sin(a)*r,z)) for a in [i/36*TAU for i in range(36)]]
        o=obj('shade',vs,[(i*36+j,i*36+(j+1)%36,(i+1)*36+(j+1)%36,(i+1)*36+j) for i in range(len(prof)-1) for j in range(36)],'enamel',L,1.,0); sd=o.modifiers.new('so','SOLIDIFY'); sd.thickness=.05; sb=o.modifiers.new('ss','SUBSURF'); sb.levels=sb.render_levels=1; s.bulb=ball('bulb',c+R@V((0,0,.62)),(.42,.42,.5),'bulb',L,dent=0)
        s.camera_prop(E('cam')); s.clock(E('clock')); s.mug(E('mug')); s.glasses(E('gls')); s.tray(E('tray')); s.clutter(E('junk')); s.room(E('room')); s.giant(E('giant'))
        s.tn=170; s.trail=obj('trail',tube_np([(i*.01,0,0) for i in range(s.tn)],.02,n=6),tube_f(s.tn,6),'track',None,1.,0); s.hand=Hand(); s.hand2=Hand(); s.lights()
    def camera_prop(s,g):                                           # 相机背对我们，屏幕朝着拍的人；快门键在右上角
        s.camS=2.35; box('body',(0,0,0),(5.0,1.5,3.1),'camB',g,.28,5); box('top',(0,.05,1.62),(4.9,1.35,.34),'camS',g,.12,4); box('hump',(-.1,.05,1.95),(1.7,1.25,.75),'camB',g,.18,4); box('grip',(2.35,.3,-.05),(.75,1.9,2.9),'rubber',g,.28,4)
        cyl('lens',(-.35,1.35,-.05),1.22,1.5,'camB',g,rot=Matrix.Rotation(math.pi/2,3,'X'),bev=.08); cyl('lens2',(-.35,2.15,-.05),1.05,.5,'camS',g,rot=Matrix.Rotation(math.pi/2,3,'X'),bev=.06); cyl('glass',(-.35,2.38,-.05),.86,.1,'camG',g,rot=Matrix.Rotation(math.pi/2,3,'X'),bev=.02)
        cyl('bring',(1.60,.05,1.84),.84,.14,'steel',g,bev=.04); s.btn=cyl('btn',(0,0,0),.72,.30,'btn',g,bev=.09); s.btn.location=(1.60,.05,2.0); cyl('dial',(.98-2.7,.05,1.92),.42,.26,'camS',g,bev=.03); s.bt=(1.60*.6,.05*.6,2.15*.6); s.prints=empty('prints',s.btn); [ball('pr',(x,y,.150),(.115,.115,.014),'orangeD',s.prints,n=12,dent=0) for x in(-.35,.35) for y in(-.22,.22)]
        box('bez',(-.42,-.775,-.18),(3.5,.06,2.36),'black',g,.03); W,H=3.2,2.08; o=obj('lcd',[(-.42-W/2,-.812,-.18-H/2),(-.42+W/2,-.812,-.18-H/2),(-.42+W/2,-.812,-.18+H/2),(-.42-W/2,-.812,-.18+H/2)],[(0,1,2,3)],'black',g,1.,0,False); uv=o.data.uv_layers.new(name='uv'); [setattr(uv.data[i],'uv',((1,0) if abs(o.data.vertices[o.data.loops[i].vertex_index].co.x-(-.42+W/2))<.01 else (0,0))) for i in range(4)]
        for i in range(4): v=o.data.vertices[o.data.loops[i].vertex_index].co; uv.data[i].uv=(1 if v.x>-.42 else 0,1 if v.z>-.18 else 0)
        s.lcd=o; [cyl('b%d'%i,(1.75,-.78,.35-i*.55),.17,.08,'camS',g,bev=.02,rot=Matrix.Rotation(math.pi/2,3,'X')) for i in range(3)]
        for i,a in enumerate((.5,2.6,4.7)): obj('leg',tube_np([(0,0,-1.6),(math.cos(a)*.7,math.sin(a)*.7,-2.6),(math.cos(a)*1.3,math.sin(a)*1.3,-3.75)],.13,n=10),tube_f(3,10),'camB',g,1.,0)
        cyl('plate',(0,0,-1.65),.75,.22,'camS',g); g.location=(1.7,-9.4,2.12); g.scale=(.6,.6,.6)
    def lcd_img(s,path):
        if getattr(s,'lp',None)==path: return
        s.lp=path; m=bpy.data.materials.get('lcdm')
        if not m: m=bpy.data.materials.new('lcdm'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.01,.01,.01,1); b.inputs['Roughness'].default_value=.5; b.inputs['Specular IOR Level'].default_value=.1; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.name='img'; m.node_tree.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.25
        s.lcd.data.materials[0]=m; m.node_tree.nodes['img'].image=bpy.data.images.load(path,check_existing=True)
    def clock(s,g):
        R=Matrix.Rotation(math.pi/2,3,'X'); cyl('cb',(0,0,1.25),1.15,.7,'enamel',g,rot=R,bev=.14); cyl('cf',(0,-.34,1.25),.98,.06,'white2',g,rot=R,bev=.01)
        for i in range(12): a=i/12*TAU; box('t%d'%i,(math.sin(a)*.82,-.385,1.25+math.cos(a)*.82),(.05 if i%3 else .09,.02,.16),'black',g,0,rot=Matrix.Rotation(a,3,'Y'))
        s.hh=empty('hh',g); s.mh=empty('mh',g); box('h',(0,0,.24),(.10,.03,.56),'black',s.hh,.01); box('m',(0,-.03,.36),(.06,.03,.80),'black',s.mh,.01); s.hh.location=s.mh.location=(0,-.40,1.25); cyl('cc',(0,-.45,1.25),.07,.08,'steel',g,rot=R)
        for q in(1,-1): ball('bell',(q*.62,0,2.42),(.44,.44,.34),'steel',g,Matrix.Rotation(q*.5,3,'Y'),dent=0); box('cl',(q*.7,0,.12),(.16,.4,.4),'steel',g,.05,rot=Matrix.Rotation(q*-.4,3,'Y'))
        g.location=(-5.2,-1.6,-.1); g.rotation_euler=(0,0,.35)
    def time(s,h): s.hh.rotation_euler=(0,h/12*TAU,0); s.mh.rotation_euler=(0,(h%1)*TAU,0)
    def mug(s,g):
        K2=44; N2=44; pr=[cr([(.02,0),(.9,0),(1.14,.06),(1.22,.5),(1.20,1.6),(1.24,2.40),(1.20,2.58),(1.12,2.58),(1.07,2.40),(1.05,1.9)],i/K2) for i in range(K2+1)]; obj('mb',[(r*math.cos(a),r*math.sin(a),z) for r,z in pr for a in [j/N2*TAU for j in range(N2)]],[(i*N2+j,i*N2+(j+1)%N2,(i+1)*N2+(j+1)%N2,(i+1)*N2+j) for i in range(K2) for j in range(N2)],'mug',g,.5,.05); cyl('cof',(0,0,2.28),1.12,.05,'mugin',g,bev=0)
        obj('mh',tube_np([cr([(1.10,0,2.0),(1.75,0,2.15),(2.05,0,1.35),(1.65,0,.6),(1.10,0,.65)],i/16) for i in range(17)],.20,n=12,up=(0,1,0)),tube_f(17,12),'mug',g,.5,.04)
        ring=[(math.cos(t)*1.225,math.sin(t)*1.225,1.95) for t in np.linspace(0,TAU,41)]; obj('band',tube_np(ring,.09,.13,n=8,up=(0,0,1)),tube_f(41,8),'cream',g,.5,.02); obj('str',tube_np([(.30,-1.12,2.5),(.31,-1.27,2.58),(.32,-1.33,2.3),(.33,-1.36,1.5)],.014,n=6),tube_f(4,6),'white2',g,1.,0); box('tag',(.33,-1.40,1.22),(.52,.03,.62),'white2',g,.01); ball('dot',(.33,-1.43,1.24),(.13,.012,.13),'hill1',g,n=14,dent=0)
        g.scale=(.85,)*3; g.rotation_euler=(0,0,-.50); g.location=(.8,.9,0)
    def glasses(s,g):                                               # 那个人摘下来的眼镜，平放在剪垫上
        s.GS=9.; q=specs(g,s.GS,r=.021,temple=False,lens='ice'); q.rotation_euler=(-math.pi/2,0,0); q.location=(0,0,.19); [setattr(o,'location',(0,0,0)) for o in q.children]
        for o in q.children:                                        # 压平：镜片别带弧度
            me=o.data; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); c=co.reshape(-1,3); c[:,1]-=.55*(c[:,0]/s.GS)**2*s.GS; me.vertices.foreach_set('co',c.ravel()); me.update()
        for i,(a,b) in enumerate((((-3.95,.2),(3.3,1.35)),((3.95,.2),(-3.2,.75)))): obj('arm',tube_np([(mix(a[0],b[0],t),mix(a[1],b[1],t),.0) for t in np.linspace(0,1,18)],.13,n=10),tube_f(18,10),'wire',g,1.,0)
        g.location=(0,-5.6,-.12); s.ice=.19-.12+.03
    def tray(s,g):                                                  # 一托盘的嘴和眼睛，全是备用的
        box('card',(0,0,0),(4.6,3.0,.08),'white2',g,.01); f=Face.__new__(Face); s.tr=[]
        R=random.Random(3)
        for r in range(3):
            for c in range(5):
                h=empty('tm',g); h.location=(-1.75+c*.87,.95-r*.92,.09); h.rotation_euler=(-math.pi/2,0,R.uniform(-.12,.12)); h.scale=(2.4,)*3; s.tr.append(h)
        g.location=(-3.4,-4.6,-.08); g.rotation_euler=(0,0,.12)
    def fill_tray(s,face):
        ks=['smile','laugh','o','flat','wave','sad','big','tiny']
        for i,h in enumerate(s.tr):
            k=ks[(i*5+i//5)%8]
            for ch in face.mouth[k].children: c=ch.copy(); K.COL.objects.link(c); c.parent=h; hide(c,False)
    def clutter(s,g):
        cs=[('blue',(-6.3,-4.6)),('cream',(-6.6,-5.5)),('skin',(-6.2,-6.5)),('hair',(-6.7,-7.4))]
        for i,(m,(x,y)) in enumerate(cs): box('bar',(0,0,0),(2.3,.72,.62),m,g,.10,4,dent=.05,cuts=6).__setattr__('matrix_basis',Matrix.Translation((x,y,.2))@Matrix.Rotation(.1+.18*math.sin(i*4),4,'Z'))
        o=obj('roll',[((1.15 if k in(0,1) else .80)*math.cos(a),(1.15 if k in(0,1) else .80)*math.sin(a),(0 if k in(0,3) else .62)) for k in range(4) for a in [i/48*TAU for i in range(48)]],[(k*48+j,k*48+(j+1)%48,((k+1)%4)*48+(j+1)%48,((k+1)%4)*48+j) for k in range(4) for j in range(48)],'tapeS',g,1.,0,True); o.modifiers.new('e','EDGE_SPLIT'); o.location=(6.2,-4.9,-.1); s.roll=o
        for x,y,a,m in((5.2,-7.5,.30,'hill2'),(6.0,-7.9,.34,'enamel')): o=empty('pen',g); obj('p',tube_np([(0,t,.16) for t in np.linspace(0,5.4,8)],.16,n=6),tube_f(8,6),m,o,1.,0,False); cyl('pt',(0,5.75,.16),.16,.7,'kraft',o,.02,n=12,bev=0,rot=Matrix.Rotation(-math.pi/2,3,'X')); o.location=(x,y,-.1); o.rotation_euler=(0,0,a)
        ball('lump1',(-4.2,-7.6,.12),(.5,.46,.30),'blue',g); ball('lump2',(4.7,-5.9,.05),(.30,.26,.20),'skin',g)
        obj('coil',tube_np([(5.0+.75*math.cos(t)*(1+.02*math.sin(9*t)),-3.3+.75*math.sin(t),-.04+.012*t) for t in np.linspace(0,TAU*3,190)],.035,n=8),tube_f(190,8),'wire',g,1.,0)
    def room(s,g):
        s.wall=box('wall',(0,30,10),(120,1,60),'wall',g,0); s.wall2=box('wall2',(0,-46,10),(120,1,60),'wall',g,0); R=random.Random(9); s.win=box('win',(-13,29.2,15),(9,.2,13),'win',g,0); [box('wf',(-13+dx,28.9,15+dz),(w,.3,h),'black',g,0) for dx,dz,w,h in((0,0,.5,13),(0,0,9,.5),(4.6,0,.6,13.6),(-4.6,0,.6,13.6),(0,6.6,9.6,.6),(0,-6.6,9.6,.6))]
        for i in range(110): t=(i*.618034)%1; o=ball('bk%d'%i,(-34+68*t,26,(4+4*abs(math.sin(t*19)) if i%3 else 14+8*abs(math.sin(t*7+1)))+R.uniform(-.5,.5)),(R.uniform(.14,.34),)*3,'bok1' if R.random()<.68 else 'bok2',g,n=8,dent=0)
        for i in range(60): t=(i*.618034)%1; ball('bs%d'%i,(-34,-16+48*t,4+13*R.random()),(R.uniform(.14,.34),)*3,'bok1' if R.random()<.68 else 'bok2',g,n=8,dent=0)
        s.win2=box('win2',(9,-45.2,17),(9,.2,14),'win',g,0); box('shelf',(12,-44,4),(18,2,.6),'black',g,0)
        for i in range(11): box('bk',(5+i*1.3+R.uniform(-.1,.1),-43.5,6+R.uniform(-.4,.4)),(.9,2,3.4+R.uniform(-.6,.6)),R.choice(['hill1','hill2','hill3','card','camB']),g,.05)
    def giant(s,g):                                                 # 睡着的那个人。和小人是同一张脸
        P=empty('gh',g); H=build_head(P,1); s.gface=Face(H); s.gface.set('shut','tiny',brow=-.3); [hide(o) for o in P.children_recursive if o.name.startswith('plate')]; P.scale=(8,8,8); P.rotation_euler=Euler((.25,1.28,math.pi+.35)); P.location=(-3.6,-10.6,4.6); s.gh=P; s.gplates=[o for o in P.children_recursive if o.name.startswith('plate')]
        loft('garm',[(-9,-14.5,1.3,2.0,1.8),(-7,-13,1.0,2.1,1.7),(-3,-11.4,.85,1.9,1.5),(1.2,-9.9,.8,1.6,1.3),(3.2,-8.6,.75,1.3,1.05),(3.6,-8.2,.7,1.0,.8)],'Gblue',g,n=30,k=30,dent=.12)
        loft('back',[(-12,-20,-2,3,3),(-9,-19,3,6,6),(-3,-18.5,4.5,7,7.2),(4,-19,3.5,6,6),(8,-20,-2,3,3)],'Gblue',g,n=36,k=30,dent=.2)
    def lights(s):
        def L(n,ty,size,**k): l=bpy.data.lights.new(n,ty); (setattr(l,'size',size) if ty=='AREA' else setattr(l,'shadow_soft_size',size)); [setattr(l,a,b) for a,b in k.items()]; o=bpy.data.objects.new(n,l); K.COL.objects.link(o); return o
        s.key=L('key','SPOT',.9,spot_size=1.5,spot_blend=.75); s.fill=L('fill','AREA',5.); s.rim=L('rim','AREA',2.5); s.bounce=L('bounce','AREA',6.); s.pop=L('pop','AREA',4.)
        s.world=bpy.data.worlds.new('w'); K.SC.world=s.world; s.world.use_nodes=True; T=s.world.node_tree; bg=T.nodes['Background']; b2=T.nodes.new('ShaderNodeBackground'); b2.name='see'; mx=T.nodes.new('ShaderNodeMixShader'); lp=T.nodes.new('ShaderNodeLightPath'); T.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); T.links.new(bg.outputs[0],mx.inputs[1]); T.links.new(b2.outputs[0],mx.inputs[2]); T.links.new(mx.outputs[0],T.nodes['World Output'].inputs[0])
    def light(s,mode='eve',tgt=(0,0,1),key=1.,fill=1.,kpos=None):   # eve 傍晚＋台灯；night 只剩灯；morn 清晨
        def aim(o,loc,t): o.location=loc; o.rotation_euler=(V(t)-V(loc)).to_track_quat('-Z','Y').to_euler()
        M=dict(eve=(8200,(1,.90,.74),460,(.70,.82,1),700,(.75,.86,1),480,(1,.92,.8),(.075,.085,.11),.45,18),night=(8600,(1,.87,.67),260,(.50,.66,1),760,(.50,.68,1),420,(1,.90,.76),(.028,.036,.060),.10,18),morn=(1100,(1,.95,.88),1850,(.80,.90,1),1000,(1,.97,.90),420,(.9,.95,1),(.26,.31,.38),5.5,1.2))[mode]
        t=V(tgt); aim(s.key,kpos or s.LX,t); s.key.data.energy=M[0]*key; s.key.data.color=M[1]; aim(s.fill,t+V((7,-7,4)),t); s.fill.data.energy=M[2]*fill; s.fill.data.color=M[3]; aim(s.rim,t+V((3.6,5.2 if t.y>-3 else 4.5,5.5)),t); s.rim.data.energy=M[4]; s.rim.data.color=M[5]; aim(s.bounce,t+V((-1,-7,-.0)),t+V((0,0,.4))); s.bounce.data.energy=M[6]; s.bounce.data.color=M[7]
        s.pop.data.energy=0; s.world.node_tree.nodes['Background'].inputs[0].default_value=(*M[8],1); s.world.node_tree.nodes['see'].inputs[0].default_value=(*((.30,.36,.44) if mode=='morn' else (.010,.016,.030)),1); MAT['win'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=M[9]; MAT['bulb'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=M[10]
def extra_mats(): paper('desk','#4d463f',stroke=1.,var=.25); paper('wall','#2c3947'); plain('track','#f4fbfb',.6,emit=.12); plain('bok1','#ffe9bd',.5,emit=9); plain('bok2','#9fc4ff',.5,emit=7); plain('win','#a9c4e6',.5,emit=.4)
