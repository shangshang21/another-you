# 黏土棚的材料和人物：全部程序生成。1 单位≈一根大拇指；小人高约 2.1。正面朝 -Y
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector as V, Matrix, Euler, noise as mn
TAU=math.tau; HERE=os.path.dirname(os.path.abspath(__file__)); D2=math.pi/180
def ss(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def mix(a,b,t): return a+(b-a)*t
def lin(h): return [(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in(1,3,5)]]+[1]
SC=None; COL=None; BOIL=None; BTEX=None
def reset():
    global SC,COL,BOIL,BTEX
    bpy.ops.wm.read_factory_settings(use_empty=True); SC=bpy.context.scene; COL=SC.collection; MAT.clear()
    BOIL=empty('BOIL'); BTEX=bpy.data.textures.new('dent','CLOUDS'); BTEX.noise_scale=.33; BTEX.noise_depth=1
    g=bpy.data.node_groups.new('Boil','ShaderNodeTree'); g.interface.new_socket('n',in_out='OUTPUT',socket_type='NodeSocketFloat'); v=g.nodes.new('ShaderNodeValue'); v.name='v'; o=g.nodes.new('NodeGroupOutput'); g.links.new(v.outputs[0],o.inputs[0])
def boil(n):                                   # 每拍一张，黏土就重新捏过一点点
    bpy.data.node_groups['Boil'].nodes['v'].outputs[0].default_value=n; BOIL.location=(math.sin(n*1.7)*.05+n*.011,math.cos(n*2.3)*.05,math.sin(n*.9)*.05)
def empty(n,p=None): o=bpy.data.objects.new(n,None); COL.objects.link(o); o.parent=p; return o

# ---------- 材质 ----------
MAT={}
class NG:                                      # 写节点图的小工具
    def __init__(s,m): m.use_nodes=True; s.t=m.node_tree; s.bsdf=s.t.nodes['Principled BSDF']; s.out=s.t.nodes['Material Output']
    def n(s,ty,props=None,**ins):
        x=s.t.nodes.new('ShaderNode'+ty)
        for k,v in (props or {}).items(): setattr(x,k,v)
        for k,v in ins.items(): s.set(x.inputs[int(k[1:])] if k[0]=='i' and k[1:].isdigit() else x.inputs[k.replace('_',' ')],v)
        return x
    def set(s,sock,v):
        if hasattr(v,'is_output') or isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,sock)
        elif isinstance(v,bpy.types.Node): s.t.links.new(v.outputs[0],sock)
        else: sock.default_value=v
    def m(s,op,a,b=0.,c=None): k=dict(i0=a,i1=b); (k.update(i2=c) if c is not None else None); return s.n('Math',{'operation':op},**k).outputs[0]
    def vm(s,op,a,b=None,out=0): k=dict(i0=a); (k.update(i1=b) if b is not None else None); return s.n('VectorMath',{'operation':op},**k).outputs[out]
    def ramp(s,x,a,b): return s.n('MapRange',{'interpolation_type':'SMOOTHSTEP'},i0=x,i1=a,i2=b,i3=0.,i4=1.).outputs[0]
    def b(s,**k):
        for a,v in k.items(): s.set(s.bsdf.inputs[a.replace('_',' ')],v)
def boiln(g): x=g.t.nodes.new('ShaderNodeGroup'); x.node_tree=bpy.data.node_groups['Boil']; return x.outputs[0]
def clay(name,hexc,rough=.52,var=.10,fp=1.,sss=.12,dark=None,k=1.,print_amt=.62):
    m=bpy.data.materials.new(name); MAT[name]=m; g=NG(m); P=g.n('Attribute',{'attribute_name':'rest'}).outputs['Vector']; B=boiln(g); c=lin(hexc)
    big=g.n('TexNoise',{'noise_dimensions':'4D'},Vector=P,W=g.m('MULTIPLY',B,.21),Scale=2.6*k,Detail=2.).outputs[0]
    mid=g.n('TexNoise',{'noise_dimensions':'4D'},Vector=P,W=g.m('MULTIPLY',B,.37),Scale=9*k,Detail=3.,Roughness=.6).outputs[0]
    fine=g.n('TexNoise',{'noise_dimensions':'3D'},Vector=P,Scale=70.*k,Detail=2.).outputs[0]
    # 指纹：每个格子里一枚，圈圈被揉歪；哪几枚在，隔几张换一批
    wob=g.vm('SCALE',g.vm('SUBTRACT',g.n('TexNoise',Vector=P,Scale=5.*k,Detail=1.).outputs[1],(.5,.5,.5))); wob.node.inputs['Scale'].default_value=.16/k
    vo=g.n('TexVoronoi',{'feature':'F1'},Vector=P,Scale=2.9*k); d=g.vm('ADD',g.vm('SUBTRACT',P,vo.outputs['Position']),wob); L=g.vm('LENGTH',g.vm('MULTIPLY',d,(1.,.72,.82)),out=1); L2=g.vm('LENGTH',g.vm('MULTIPLY',g.vm('ADD',d,(.05/k,.02/k,.085/k)),(1.,.80,.62)),out=1)
    ridge=g.m('SINE',g.m('MULTIPLY',L2,TAU/.0165*k)); sep=g.n('SeparateColor',i0=vo.outputs['Color'])
    wn=g.n('TexWhiteNoise',{'noise_dimensions':'4D'},Vector=vo.outputs['Color'],W=g.m('FLOOR',g.m('ADD',g.m('MULTIPLY',B,.22),sep.outputs[0]))).outputs[0]
    on=g.m('MULTIPLY',g.ramp(L,.17/k,.07/k),g.m('GREATER_THAN',wn,1-print_amt)); pr=g.m('MULTIPLY',g.m('MULTIPLY',ridge,on),g.ramp(mid,.30,.55)); press=g.m('MULTIPLY',on,-1.)
    pit=g.ramp(g.n('TexVoronoi',{'feature':'F1'},Vector=P,Scale=11.*k).outputs['Distance'],.16,.05); pit=g.m('MULTIPLY',pit,g.ramp(big,.50,.62))
    h=g.m('ADD',g.m('ADD',g.m('MULTIPLY',big,.115/k),g.m('MULTIPLY',mid,.013/k)),g.m('ADD',g.m('MULTIPLY',pr,.0019*fp/k),g.m('ADD',g.m('MULTIPLY',press,.013*fp/k),g.m('ADD',g.m('MULTIPLY',pit,-.012/k),g.m('MULTIPLY',fine,.0022/k)))))
    bu=g.n('Bump',Strength=.85,Distance=1.,Height=h)
    dk=lin(dark) if dark else [c[0]*.62,c[1]*.58,c[2]*.60,1]; lt=[min(1,x*1.10+.015) for x in c[:3]]+[1]
    c1=g.n('Mix',{'data_type':'RGBA'},Factor=g.m('MULTIPLY',g.ramp(big,.35,.70),1.)); g.set(c1.inputs[6],[a*(1-var)+b*var for a,b in zip(c,dk)]); g.set(c1.inputs[7],lt)
    fl=g.ramp(g.n('TexVoronoi',{'feature':'F1'},Vector=P,Scale=17.*k).outputs['Distance'],.075,.045); fl=g.m('MULTIPLY',fl,g.ramp(mid,.56,.60))
    c2=g.n('Mix',{'data_type':'RGBA'},Factor=g.m('MULTIPLY',fl,.5)); g.set(c2.inputs[6],c1.outputs[2]); g.set(c2.inputs[7],dk)
    c3=g.n('Mix',{'data_type':'RGBA'},Factor=g.m('MULTIPLY',g.m('MAXIMUM',g.m('MULTIPLY',pr,-1.),0.),.16*fp)); g.set(c3.inputs[6],c2.outputs[2]); g.set(c3.inputs[7],dk)
    g.b(Base_Color=c3.outputs[2],Roughness=g.m('ADD',rough-.09,g.m('MULTIPLY',mid,.18)),Normal=bu.outputs[0],Specular_IOR_Level=.42,Subsurface_Weight=sss,Subsurface_Scale=.10/k); g.bsdf.inputs['Subsurface Radius'].default_value=(1,.45,.3); return m
def plain(name,hexc,rough=.5,metal=0.,emit=0.,alpha=1.,bump=0.,scale=20.,spec=.5,coat=0.):
    m=bpy.data.materials.new(name); MAT[name]=m; g=NG(m); c=lin(hexc); g.b(Base_Color=c,Roughness=rough,Metallic=metal,Specular_IOR_Level=spec,Coat_Weight=coat,Alpha=alpha)
    if emit: g.b(Emission_Color=c,Emission_Strength=emit)
    if bump: P=g.n('TexCoord').outputs['Object']; g.set(g.bsdf.inputs['Normal'],g.n('Bump',Strength=.6,Distance=bump,Height=g.n('TexNoise',Vector=P,Scale=scale,Detail=6.).outputs[0]).outputs[0])
    return m
def paper(name,hexc,fib=.02,var=.12,stroke=0.):       # 卡纸：纤维、压痕、一点刷痕
    m=bpy.data.materials.new(name); MAT[name]=m; g=NG(m); c=lin(hexc); P=g.n('TexCoord').outputs['Object']
    n1=g.n('TexNoise',Vector=P,Scale=.55,Detail=5.).outputs[0]; n2=g.n('TexNoise',Vector=P,Scale=48.,Detail=4.).outputs[0]; st=g.n('TexNoise',Vector=g.vm('MULTIPLY',P,(1.1,1.1,16.)),Scale=1.6,Detail=4.).outputs[0]
    a=g.n('Mix',{'data_type':'RGBA'},Factor=g.m('ADD',g.m('MULTIPLY',g.ramp(n1,.3,.7),1-stroke),g.m('MULTIPLY',g.ramp(st,.35,.65),stroke))); g.set(a.inputs[6],[x*(1-var*1.6) for x in c[:3]]+[1]); g.set(a.inputs[7],[min(1,x*(1+var)) for x in c[:3]]+[1])
    g.b(Base_Color=a.outputs[2],Roughness=.88,Specular_IOR_Level=.2,Normal=g.n('Bump',Strength=.5,Distance=fib,Height=g.m('ADD',n2,g.m('MULTIPLY',st,stroke*.8))).outputs[0]); return m
def cotton(name,hexc='#f4f1ea'):
    m=bpy.data.materials.new(name); MAT[name]=m; g=NG(m); g.b(Base_Color=lin(hexc),Roughness=.95,Specular_IOR_Level=.05,Subsurface_Weight=.5,Subsurface_Scale=.25); g.bsdf.inputs['Subsurface Radius'].default_value=(1,.95,.9); return m
def mats():
    clay('skin','#f6d3b6',rough=.50,sss=.24,dark='#c98f78'); clay('face','#f6d3b6',rough=.50,sss=.26,dark='#dba58b',fp=.35,print_amt=.4); clay('Gface','#efc9aa',rough=.5,sss=.2,dark='#cf9a82',k=.34,fp=.5); clay('lip','#5e2a2c',k=1.4); clay('blush','#e9a393',sss=.2); clay('tongue','#d9707a')
    clay('hair','#3a3033',rough=.44,var=.35,dark='#1e1719',sss=.02); clay('blue','#2f6190',dark='#1d3f66'); clay('cream','#efe4cc',dark='#c4b391'); clay('pants','#4a4650',dark='#2d2a33'); clay('shoe','#e9e2d3',dark='#a99f8c')
    clay('orange','#f08a3c',dark='#cf6420',sss=.16); clay('orangeD','#dd7429',dark='#b85316'); clay('eye','#17130f',rough=.22,fp=.25,sss=0); clay('white','#fbf8f0',rough=.4,fp=.3)
    clay('Gskin','#e8bc9c',rough=.52,sss=.18,dark='#c08a73',k=.34,fp=1.); clay('Ghair','#352b2e',rough=.46,var=.4,dark='#1b1517',sss=.02,k=.25); clay('Gblue','#2f6190',dark='#1d3f66',k=.3); clay('Gcream','#efe4cc',dark='#c4b391',k=.3); clay('Gnail','#efcab4',k=.6,rough=.4)
    clay('letter','#f3ead6',dark='#cbbb9c'); clay('mug','#7fa7a0',dark='#4f7770',k=.5); clay('mugin','#4a2f25',rough=.62,k=.5,fp=.1)
    plain('wire','#2a2a2e',.34,.85,bump=.004,scale=30); plain('steel','#8c9095',.3,1.); plain('enamel','#d9d3c0',.28,0,bump=.004,scale=3,coat=.4); plain('bulb','#fff0d0',.5,emit=18); plain('black','#1b1b1d',.45); plain('rubber','#26262a',.7,bump=.01,scale=60)
    plain('camB','#23242a',.55,bump=.006,scale=90); plain('camS','#b9bab6',.32,.9); plain('camG','#0c0f16',.05,coat=1.); plain('btn','#e8e2d0',.35,coat=.3); plain('tape','#d9d1b0',.5,alpha=.55); plain('tapeS','#e6dfc6',.45,alpha=.92); plain('pin','#c9d6df',.2,.0,coat=1.); plain('star','#fff3cf',.5,emit=60)
    paper('sky','#33506e',stroke=.7,var=.18); paper('card','#e5dcc6'); paper('kraft','#a58f70'); paper('hill1','#5f8f86'); paper('hill2','#3f6f70'); paper('hill3','#2c5560'); paper('white2','#f4f1ea'); cotton('cotton'); mat_cut(); mat_glass()
def mat_cut():                                        # 绿色剪垫：格子线、刻度、刀痕
    m=bpy.data.materials.new('mat'); MAT['mat']=m; g=NG(m); P=g.n('TexCoord').outputs['Object']; x=g.n('SeparateXYZ',i0=P)
    def ln(s,st,w): return g.m('LESS_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',g.m('FRACT',g.m('ADD',g.m('DIVIDE',x.outputs[s],st),.5)),.5)),w/st)
    a=g.m('MAXIMUM',ln(0,2.,.022),ln(1,2.,.022)); b=g.m('MULTIPLY',g.m('MAXIMUM',ln(0,.4,.007),ln(1,.4,.007)),.35); wear=g.ramp(g.n('TexNoise',Vector=P,Scale=1.3,Detail=6.).outputs[0],.25,.6); k=g.m('MULTIPLY',g.m('MAXIMUM',a,b),g.m('MULTIPLY',wear,.55))
    cut=0.
    for s,(r,sc) in enumerate(((.5,2.2),(-.9,1.7),(1.9,2.6))): q=g.vm('MULTIPLY',g.n('VectorRotate',{'rotation_type':'Z_AXIS'},Vector=P,Angle=r).outputs[0],(.16,sc,0.)); c1=g.ramp(g.n('TexVoronoi',{'feature':'DISTANCE_TO_EDGE'},Vector=q,Scale=1.).outputs['Distance'],.006,.0); cut=g.m('MAXIMUM',cut,g.m('MULTIPLY',c1,g.ramp(g.n('TexNoise',Vector=P,Scale=.6+s*.3).outputs[0],.5,.62)))
    c=g.n('Mix',{'data_type':'RGBA'},Factor=k); n1=g.n('TexNoise',Vector=P,Scale=.8,Detail=5.).outputs[0]; bs=g.n('Mix',{'data_type':'RGBA'},Factor=n1); g.set(bs.inputs[6],lin('#1c4a45')); g.set(bs.inputs[7],lin('#2f6a60')); g.set(c.inputs[6],bs.outputs[2]); g.set(c.inputs[7],lin('#cfe0cf'))
    g.b(Base_Color=c.outputs[2],Roughness=.62,Specular_IOR_Level=.3,Normal=g.n('Bump',Strength=.5,Distance=.03,Height=g.m('SUBTRACT',g.m('MULTIPLY',g.n('TexNoise',Vector=P,Scale=60.).outputs[0],.12),cut)).outputs[0])
def mat_glass():                                      # 大眼镜片：当冰面用。不透明，格子淡淡印在底下，上面照得出人
    m=bpy.data.materials.new('ice'); MAT['ice']=m; g=NG(m); P=g.n('NewGeometry').outputs['Position']; x=g.n('SeparateXYZ',i0=P); ln=lambda k,st,w:g.m('LESS_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',g.m('FRACT',g.m('ADD',g.m('DIVIDE',x.outputs[k],st),.5)),.5)),w/st)
    a=g.m('MAXIMUM',ln(0,2.,.03),ln(1,2.,.03)); b=g.m('MULTIPLY',g.m('MAXIMUM',ln(0,.4,.012),ln(1,.4,.012)),.3); n=g.n('TexNoise',Vector=P,Scale=1.0,Detail=6.).outputs[0]; bs=g.n('Mix',{'data_type':'RGBA'},Factor=g.ramp(n,.3,.7)); g.set(bs.inputs[6],lin('#6fa9ab')); g.set(bs.inputs[7],lin('#93c3c4')); c=g.n('Mix',{'data_type':'RGBA'},Factor=g.m('MULTIPLY',g.m('MAXIMUM',a,b),.45)); g.set(c.inputs[6],bs.outputs[2]); g.set(c.inputs[7],lin('#e2f2ee'))
    sc=g.n('TexNoise',Vector=g.vm('MULTIPLY',P,(1.,9.,1.)),Scale=2.,Detail=5.).outputs[0]
    g.b(Base_Color=c.outputs[2],Roughness=g.m('ADD',.05,g.m('MULTIPLY',g.ramp(sc,.5,.8),.14)),Specular_IOR_Level=1.,Coat_Weight=1.,Coat_Roughness=.02)

# ---------- 造型 ----------
def cr(P,t):
    n=len(P)-1; x=min(max(t,0),1)*n; i=min(int(x),n-1); f=x-i; g=lambda j:P[min(max(j,0),n)]
    return [.5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3) for a,b,c,d in zip(g(i-1),g(i),g(i+1),g(i+2))]
CNT=[0]
def obj(name,vs,fs,m,par=None,k=1.,dent=.022,smooth=True,sub=0):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],fs); me.validate(); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return finish(name,me,m,par,k,dent,smooth,sub)
def finish(name,me,m,par=None,k=1.,dent=.022,smooth=True,sub=0):
    CNT[0]+=1; off=np.array([math.sin(CNT[0]*7.1)*9,math.cos(CNT[0]*3.7)*9,math.sin(CNT[0]*1.3)*9]); n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co)
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',(co.reshape(-1,3)*k+off).astype(np.float32).ravel())
    o=bpy.data.objects.new(name,me); COL.objects.link(o); o.parent=par
    for x in (m if isinstance(m,(list,tuple)) else [m]): me.materials.append(MAT[x])
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    if dent: d=o.modifiers.new('d','DISPLACE'); d.texture=BTEX; d.texture_coords='OBJECT'; d.texture_coords_object=BOIL; d.strength=dent; d.mid_level=.5
    return o
def tube_np(P,A,B=None,n=14,up=None):                 # 搓出来的粗条：P 中心线，A/B 两个方向的半径
    P=np.asarray(P,float); k=len(P); A=np.broadcast_to(np.asarray(A,float),k); B=A if B is None else np.broadcast_to(np.asarray(B,float),k); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; u=np.array(up if up is not None else ((0,0,1) if abs(T[0][2])<.8 else (0,1,0)),float); out=[]; a=np.arange(n)/n*TAU; ca,sa=np.cos(a)[:,None],np.sin(a)[:,None]
    for i in range(k):
        s=np.cross(T[i],u); s/=np.linalg.norm(s)+1e-9; w=np.cross(s,T[i]); (0 if up is not None else 0); u=w; out.append(P[i]+s*ca*A[i]+w*sa*B[i])
    return np.concatenate(out+[P[:1],P[-1:]])
def tube_f(k,n): return [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]+[(k*n,(j+1)%n,j) for j in range(n)]+[(k*n+1,(k-1)*n+j,(k-1)*n+(j+1)%n) for j in range(n)]
def loft(name,keys,m,par=None,n=18,k=20,up=(0,0,1),sq=2.,kk=1.,dent=.022,wob=None):   # 每个截面 (x,y,z,a,b)
    Q=[cr(keys,i/k) for i in range(k+1)]; vs=[]; U0=V(up)
    for i,q in enumerate(Q):
        t=V(Q[min(i+1,k)][:3])-V(Q[max(i-1,0)][:3]); t=t.normalized() if t.length>1e-9 else V((0,0,1)); s=t.cross(U0); s=s.normalized() if s.length>1e-6 else V((1,0,0)); u=s.cross(t).normalized(); p=V(q[:3])
        for j in range(n): a=j/n*TAU; c,d=math.cos(a),math.sin(a); e=2/sq; x=math.copysign(abs(c)**e,c); y=math.copysign(abs(d)**e,d); r=1+(wob(i/k,a) if wob else 0); vs.append(p+s*(x*q[3]*r)+u*(y*q[4]*r))
    vs+=[V(Q[0][:3]),V(Q[-1][:3])]; return obj(name,vs,tube_f(k+1,n),m,par,kk,dent)
def ball(name,c,r,m,par=None,rot=None,n=24,kk=1.,dent=.022,sq=2.):   # 搓圆再按扁
    N,M=n,max(8,n//2+2); r=r if hasattr(r,'__len__') else (r,r,r); vs=[]; R=rot or Matrix.Identity(3); e=2/sq; f=lambda x:math.copysign(abs(x)**e,x)
    for i in range(M+1):
        for j in range(N): b=(-.5+i/M)*math.pi; a=j/N*TAU; vs.append(R@V((f(math.cos(b))*f(math.cos(a))*r[0],f(math.cos(b))*f(math.sin(a))*r[1],f(math.sin(b))*r[2]))+V(c))
    o=obj(name,vs,[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(M) for j in range(N)],m,par,kk,0); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(o.data); bm.free()
    if dent: d=o.modifiers.new('d','DISPLACE'); d.texture=BTEX; d.texture_coords='OBJECT'; d.texture_coords_object=BOIL; d.strength=dent
    return o
def box(name,c,s,m,par=None,bev=.04,seg=3,rot=None,dent=0,cuts=0,kk=1.):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=s,verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:]+bm.verts[:],offset=bev,segments=seg,profile=.5,affect='EDGES')
    if cuts: bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>bev*1.5],cuts=cuts,use_grid_fill=True)
    me=bpy.data.meshes.new(name); bm.transform(Matrix.Translation(V(c))@(rot or Matrix.Identity(3)).to_4x4()); bm.to_mesh(me); bm.free(); o=finish(name,me,m,par,kk,dent); (o.modifiers.new('w','WEIGHTED_NORMAL') if not dent else None); return o
def cyl(name,c,r,h,m,par=None,r2=None,n=40,bev=.03,rot=None,cap=True):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=cap,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if bev and cap: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-5],offset=bev,segments=3,profile=.5,affect='EDGES')
    me=bpy.data.meshes.new(name); bm.transform(Matrix.Translation(V(c))@(rot or Matrix.Identity(3)).to_4x4()); bm.to_mesh(me); bm.free(); o=finish(name,me,m,par,1.,0); o.modifiers.new('w','WEIGHTED_NORMAL'); return o
def hide(o,h=True):
    o.hide_render=h
    for c in o.children: hide(c,h)

# ---------- 头：可以是小人的，也可以是那个睡着的人的 ----------
HR=(.475,.44,.485)
def headp(a,b):                                       # a 绕圈，0 在正前；b 从下到上 -1..1
    z=math.sin(b*math.pi/2); r=abs(math.cos(b*math.pi/2))**.88; x=math.sin(a)*r; y=-math.cos(a)*r; low=ss(.0,1.,-z); x*=1-.13*low; y*=1-.06*low
    return V((x*HR[0],y*HR[1],z*HR[2]*(1. if z>0 else .98)))
def headn(a,b): e=.01; p=headp(a,b); n=(headp(a+e,b)-headp(a-e,b)).cross(headp(a,b+e)-headp(a,b-e)); n=n if n.length>1e-9 else p; return (n if n.dot(p)>0 else -n).normalized()
def petal(name,path,w,th,m,par,kk=1.,lift=0.,tip=.15,dent=.012,curl=0.):   # 一片头发：path 是头皮上的 (a,b,离头皮多高)
    K=16; n=12; vs=[]; P=[]; N=[]
    for i in range(K+1):
        a,b,h=cr(path,i/K); nn=headn(a,min(.995,max(-.995,b))); P.append(headp(a,min(1,max(-1,b)))+nn*h); N.append(nn)
    for i in range(K+1):
        t=i/K; T=(P[min(K,i+1)]-P[max(0,i-1)]).normalized(); s=T.cross(N[i]).normalized(); u=s.cross(T).normalized(); u=u if u.dot(N[i])>0 else -u
        ww=w*(.45+.55*ss(0,.35,t))*(1-(1-tip)*ss(.52,1.,t)**1.25); tt=th*(.7+.3*ss(0,.3,t))*(1-.55*ss(.6,1.,t))
        for j in range(n): q=j/n*TAU; c,d=math.cos(q),math.sin(q); vs.append(P[i]+s*(c*ww)+u*(d*tt*(1.15 if d>0 else .7)+tt*.35*(1-c*c)))   # 中间有一道鼓起来的脊
    vs+=[P[0]-(P[1]-P[0])*.3,P[-1]+(P[-1]-P[-2])*.22]; return obj(name,vs,tube_f(K+1,n),m,par,kk,dent)
def hair(par,m='hair',kk=1.,seed=5):
    R=random.Random(seed); J=lambda s:R.uniform(-s,s); H=[]; N,M=44,14; vs=[]                       # 先贴一层底，像薄薄一顶帽子
    for i in range(M+1):
        for j in range(N): a=j/N*TAU; f=math.cos(a); lo=-.42+.62*ss(-.35,.35,f)+.18*ss(.35,.9,f); b=1-(1-lo)*i/M; p=headp(a,b); vs.append(p+headn(a,min(.99,b))*(.045+.03*ss(.2,1.,b))*(1-.7*ss(.8,1,i/M)))
    H.append(obj('cap',vs,[(i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N) for i in range(M) for j in range(N)],m,par,kk,.012))
    def L(p,w,th=.036,tip=.15): H.append(petal('lock%d'%len(H),p,w,th,m,par,kk,tip=tip))
    for i in range(15):                                                                              # 两侧和后面：短，贴头
        a=math.pi*(.37+1.26*i/14)+J(.05); side=ss(.35,.9,abs(math.sin(a))); e=-.40+.36*side+J(.05); L([(a,.42,.03),(a+J(.05),.16,.04),(a+J(.07),e,.012)],.082+J(.01),.026,.35)
    for i in range(13): a=math.pi*(.27+1.46*i/12)+J(.06); L([(a+.25,.82,.08),(a+.10,.56,.10),(a+J(.08),.26+J(.06),.035)],.094+J(.012),.032,.25)
    for i in range(9): a=i/9*TAU+J(.12); L([(a+.9,.97,.15),(a+.5,.80,.21),(a+.12,.60+J(.05),.14)],.102+J(.012),.038,.2)     # 头顶一圈，蓬一点
    # 刘海：从头顶往前垂到眉毛，一缕一缕分开，长短错落，方向略乱
    for a,e,w,s in ((-1.05,.00,.062,.10),(-.80,.12,.074,-.03),(-.56,.06,.080,.08),(-.31,.17,.078,-.04),(-.08,.07,.084,.07),(.17,.18,.076,.10),(.40,.08,.084,-.05),(.64,.15,.074,.07),(.86,.05,.074,-.02),(1.08,-.02,.060,.05)):
        L([(a*.50+.10,.88,.15),(a*.78+.05,.64,.205),(a*.96,.40,.145),(a+s,max(.06,e),.070)],w,.034,.20)
    for a,w,s in ((-.66,.066,.10),(-.20,.072,-.10),(.29,.070,.12),(.74,.062,-.06)): L([(a*.4+.3,.94,.20),(a*.7+.15,.74,.265),(a+s,.40,.18)],w,.034,.18)      # 上面再压几片，做层次
    return H
def rrect(w,h,r,n=6):
    P=[(qx*(w-r)+r*math.cos(math.radians(a0+90*i/n)),qz*(h-r)+r*math.sin(math.radians(a0+90*i/n))) for qx,qz,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for i in range(n+1)]; Q=[]
    for i,(x,z) in enumerate(P): x2,z2=P[(i+1)%len(P)]; m=max(1,int(math.hypot(x2-x,z2-z)/.035)); Q+=[(mix(x,x2,j/m),mix(z,z2,j/m)) for j in range(m)]
    return Q
GX,GW,GH=.232,.196,.170
def specs(par,s=1.,m='wire',r=.021,temple=True,lens=None):   # 铁丝弯的大方框眼镜：两圈＋鼻梁拧两圈＋两条腿
    G=empty('specs',par); wb=lambda i:(math.sin(i*.5)*.004,math.cos(i*.37)*.004); gy=lambda x:.55*x*x
    def wirep(nm,P,rr=r,closed=False):
        k=len(P); vs=tube_np([(x*s,y*s,z*s) for x,y,z in P],rr*s,n=10); n=10; f=tube_f(k,n); (f:=f[:-2*n]+[((k-1)*n+j,(k-1)*n+(j+1)%n,(j+1)%n,j) for j in range(n)]) if closed else None; return obj(nm,vs,f if not closed else f,m,G,1.,0)
    for q in(1,-1):
        C=rrect(GW,GH,.045); wirep('rim%d'%q,[(q*GX+x+wb(i)[0],gy(q*GX+x),z+wb(i+q)[1]) for i,(x,z) in enumerate(C)],closed=True)
        wirep('tie%d'%q,[(q*(GX+GW)+.0+.026*math.cos(i*.9),gy(GX+GW)+.0+i*.004,.075+.026*math.sin(i*.9)-0*i) for i in range(15)],r*.62)
        if temple: wirep('temple%d'%q,[(q*(GX+GW+.0),gy(GX+GW),.075),(q*(GX+GW+.045),gy(GX+GW)+.05,.078),(q*(GX+GW+.075),.28,.07),(q*(GX+GW+.075),.46,.05),(q*(GX+GW+.06),.53,-.04)],r*.9)
        if lens: k=len(C); v=[((q*GX+x)*s,gy(q*GX+x)*s,z*s) for x,z in C]+[(q*GX*s,gy(GX)*s,0)]; obj('lens%d'%q,v,[(i,(i+1)%k,k) for i in range(k)],lens,G,1.,0,False)
    wirep('bridge',[(mix(-(GX-GW),GX-GW,i/24)+.0,gy(0)-.012+.018*math.cos(i*1.05)*(0<i<24),.045+.018*math.sin(i*1.05)*(0<i<24)+.018*math.sin(math.pi*i/24)) for i in range(25)],r*.8); return G
FACE_Y=-.452
def strip(name,P,r,m,par,kk=1.): return obj(name,tube_np(P,[r*(.55+.45*math.sin(math.pi*(i+.6)/(len(P)+.2))) for i in range(len(P))],n=8),tube_f(len(P),8),m,par,kk,0)
def fy(x,z): return -HR[1]*math.sqrt(max(.02,1-(x/HR[0])**2*1.0-(z/HR[2])**2*.95))      # 脸的表面
def build_head(par,big=0):
    G=empty('head',par); H={'g':G}; kk=.9 if not big else 8.; S=lambda n:n if not big else {'skin':'Gskin','hair':'Ghair'}.get(n,n)
    N,M=56,40; H['skull']=obj('skull',[headp(j/N*TAU,-1+2*i/M) for i in range(M+1) for j in range(N)],[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(M) for j in range(N)],'Gface' if big else 'face',G,kk,.016)
    ball('nose',(0,fy(0,-.09)-.022,-.09),(.050,.052,.046),S('skin'),G,kk=kk,dent=.008,n=16)
    for q in(1,-1):
        ball('ear%d'%q,(q*.505,.03,-.05),(.050,.085,.115),S('skin'),G,Matrix.Rotation(q*.25,3,'Z'),kk=kk,dent=.01,n=18); ball('earin%d'%q,(q*.548,.0,-.05),(.012,.045,.068),'blush',G,Matrix.Rotation(q*.25,3,'Z'),kk=kk,dent=.0,n=14)
        ball('blush%d'%q,(q*.315,fy(.315,-.205)+.004,-.205),(.075,.020,.048),'blush',G,Matrix.Rotation(q*.72,3,'Z'),kk=kk,dent=.004,n=16)
    H['hair']=hair(G,S('hair'),kk); return H
class Face:                                           # 替换片：眼睛一套、嘴一套，哪片露出来就是哪种表情
    def __init__(s,head):
        s.g=head['g']; s.eyes={}; s.brow=[]; s.mouth={}; s.eg=[]
        for q in(1,-1):
            E=empty('eye%d'%q,s.g); E.location=(q*.205,fy(.205,-.0)-.004,-.005); E.rotation_euler=(0,0,q*.36); s.eg.append(E)
            def add(k,o): s.eyes.setdefault(k,[]).append(o)
            for k,(w,h) in dict(open=(.068,.096),wide=(.080,.112),half=(.070,.055)).items():
                g=empty('e_'+k,E); ball('pupil',(0,0,0),(w,.030,h),'eye',g,n=20,dent=0); ball('hi',(w*.34,-.027,h*.42),(w*.27,.010,w*.27),'white',g,n=12,dent=0); ball('hi2',(-w*.36,-.026,-h*.40),(w*.13,.007,w*.13),'white',g,n=10,dent=0); add(k,g)
            add('shut',strip('e_shut',[(x*.082,-.014-.0*x,-.030*(1-x*x)-.0) for x in np.linspace(-1,1,11)],.016,'eye',E)); add('happy',strip('e_happy',[(x*.084,-.014,.052*(1-x*x)-.03) for x in np.linspace(-1,1,11)],.017,'eye',E))
            sq=empty('e_squeeze',E); [strip('sq',[(-q*.06*(1-2*abs(t-.5)*1.)+q*.02,-.014,(t-.5)*.12) for t in np.linspace(0,1,9)],.015,'eye',sq)]; add('squeeze',sq)
            b=strip('brow%d'%q,[(q*(x*.080+.01),-.02+.02*max(0,x),.012*(1-x*x)) for x in np.linspace(-1,1,9)],.017,'hair',s.g); b.location=(q*.215,fy(.215,.125)-.008,.112); b.rotation_euler=(0,0,q*.35); s.brow.append(b)
        s.mg=empty('mouth',s.g)
        def plate(k,fn,w=.15,h=.088): g=empty('m_'+k,s.mg); ball('plate',(0,.014,0),(w,.020,h),'face',g,n=22,dent=.003); fn(g); s.mouth[k]=g
        ln=lambda P,r=.013:(lambda g:strip('l',P,r,'lip',g)); X=np.linspace(-1,1,13)
        plate('smile',ln([(x*.095,-.014,-.036*(1-x*x)+.014) for x in X])); plate('flat',ln([(x*.07,-.014,0) for x in X])); plate('sad',ln([(x*.075,-.014,.030*(1-x*x)-.014) for x in X])); plate('wave',ln([(x*.095,-.014,.016*math.sin(x*7.5)) for x in X])); plate('tiny',ln([(x*.045,-.014,-.014*(1-x*x)) for x in X]))
        def om(w,h,tn=1):
            def f(g):
                K=20; P=[(math.cos(a)*w,-.012,(math.sin(a) if math.sin(a)<0 else math.sin(a)*.22)*h) for a in [i/K*TAU for i in range(K)]] if tn else [(math.cos(i/K*TAU)*w,-.012,math.sin(i/K*TAU)*h) for i in range(K)]
                obj('hole',P+[(0,-.010,-h*.3 if tn else 0)],[(i,(i+1)%K,K) for i in range(K)],'eye',g,1.,0); obj('rimm',tube_np(P+[P[0]],.011,n=8),tube_f(K+1,8),'lip',g,1.,0)
                if tn: ball('ton',(0,-.012,-h*.66),(w*.52,.012,h*.26),'tongue',g,n=14,dent=0); box('teeth',(0,-.016,h*.09),(w*1.3,.012,h*.18),'white',g,.006)
            return f
        plate('laugh',om(.098,.098),.155,.112); plate('o',om(.040,.050,0),.105,.090); plate('big',om(.070,.082,0),.13,.115); s.set()
    def set(s,eye='open',mouth='smile',gx=0,gy=0,brow=0,bt=0,mpos=None,mrot=0,mabs=None):
        for k,L in s.eyes.items(): [hide(o,k!=eye) for o in L]
        for k,o in s.mouth.items(): hide(o,k!=mouth)
        for E,q in zip(s.eg,(1,-1)): x=q*.205+gx*.052; z=-.005+gy*.042; E.location=(x,fy(x,z)-.004,z); E.rotation_euler=(z*.9,0,x*1.75)
        for b,q in zip(s.brow,(1,-1)): b.location.z=.112+brow*.035; b.rotation_euler=(0,-q*bt,q*.35)
        x,z=mpos or (0,-.255); s.mg.location=(x,fy(x,z)-.004,z); s.mg.rotation_euler=(z*1.15 if z<0 else z*1.2,mrot,x*1.6)
        if mabs: s.mg.location=mabs; s.mg.rotation_euler=(-.25,mrot,0)

# ---------- 小人的身子：腿和胳膊每张重新搓 ----------
class Man:
    def __init__(s):
        s.root=empty('man'); s.body=empty('body',s.root); s.H=build_head(s.body); s.head=s.H['g']; s.face=Face(s.H); s.specs=specs(s.head); s.specs.location=(0,FACE_Y-.075,-.005)
        loft('torso',[(0,0,-.10,.10,.10),(0,0,-.085,.245,.205),(0,0,.0,.292,.240),(0,0,.12,.300,.245),(0,0,.28,.268,.220),(0,0,.42,.215,.180),(0,0,.52,.13,.12),(0,0,.545,.03,.03)],'blue',s.body,n=30,k=26,up=(0,1,0),dent=.028)
        ring=lambda nm,z,a,b,r,m:obj(nm,tube_np([(math.cos(t)*a,math.sin(t)*b,z+.006*math.sin(3*t)) for t in np.linspace(0,TAU,33)],r,n=10,up=(0,0,1)),tube_f(33,10),m,s.body,1.,.012)
        ring('hem',-.062,.262,.222,.042,'blue'); ring('band',.165,.272,.222,.030,'cream'); ring('collar',.485,.140,.125,.044,'cream'); s.blob=ball('seat',(0,0,-.10),(.235,.195,.11),'pants',s.body)
        s.limb={}; f=tube_f(15,14)
        for q,k in((1,'L'),(-1,'R')):
            s.limb['leg'+k]=obj('leg'+k,tube_np([(q*.12,0,.5-.03*i) for i in range(15)],.10),f,'pants',s.root,1.,.022); s.limb['arm'+k]=obj('arm'+k,tube_np([(q*(.2+.03*i),0,.9) for i in range(15)],.08),f,'blue',s.root,1.,.02)
            F=empty('foot'+k,s.root); loft('shoe',[(0,.105,.055,.03,.03),(0,.09,.065,.088,.062),(0,.0,.080,.108,.080),(0,-.10,.075,.118,.074),(0,-.185,.062,.098,.058),(0,-.225,.05,.03,.03)],'shoe',F,n=20,k=16,dent=.016); loft('sole',[(0,.115,.018,.05,.018),(0,.09,.02,.100,.022),(0,-.05,.02,.122,.022),(0,-.19,.02,.105,.022),(0,-.236,.02,.04,.018)],'cream',F,n=16,k=14,dent=.006); s.limb['foot'+k]=F
            A=empty('hand'+k,s.root); loft('palm',[(0,0,.03,.045,.04),(0,0,.0,.062,.055),(0,-.004,-.06,.094,.066),(0,-.014,-.125,.096,.062),(0,-.028,-.175,.070,.048),(0,-.035,-.195,.02,.02)],'skin',A,n=20,k=14,up=(0,1,0),dent=.010,wob=lambda t,a:-.10*ss(.5,.9,t)*max(0,math.cos(3*a+.0))**6); loft('thumb',[(-q*.05,-.02,-.02,.03,.03),(-q*.098,-.045,-.065,.036,.036),(-q*.112,-.062,-.115,.032,.032),(-q*.110,-.066,-.135,.012,.012)],'skin',A,n=12,k=8,up=(0,1,0),dent=.006)
            obj('cuff',tube_np([(math.cos(t)*.064,math.sin(t)*.064,.030) for t in np.linspace(0,TAU,21)],.034,n=8,up=(0,0,1)),tube_f(21,8),'cream',A,1.,.008); s.limb['hand'+k]=A
        s.pose()
    def tube(s,k,p0,p1,p2,r0,r1):
        t=np.linspace(0,1,15)[:,None]; P=(1-t)**2*np.array(p0)+2*t*(1-t)*np.array(p1)+t*t*np.array(p2); r=mix(r0,r1,t[:,0]); r[0]*=.6; me=s.limb[k].data; me.vertices.foreach_set('co',tube_np(P,r).astype(np.float32).ravel()); me.update()
    # 所有数都在小人自己的坐标里；ha/hb 手的位置，fa/fb 脚（x,y,z,抬脚尖,外撇），eb 胳膊肘往哪边弯
    def pose(s,loc=(0,0,0),yaw=0,hip=.60,lean=0,side=0,twist=0,sq=0,hyaw=0,hpit=0,hrol=0,fl=(.13,0,0,0,.12),fr=(-.13,0,0,0,-.12),hl=(.42,-.06,.62),hr=(-.42,-.06,.62),el=(.16,.14,-.04),er=(-.16,.14,-.04),sway=0,fore=0,pitch=0,roll=0,scale=1.,wl=None,wr=None,nod=0):
        s.root.location=loc; s.root.rotation_euler=(pitch,roll,yaw); s.root.scale=(scale,)*3; s.body.location=(sway,fore,hip); s.body.rotation_euler=(lean,side,twist); s.body.scale=(1+sq*.5,1+sq*.5,1-sq); s.head.location=(0,-.01-.05*math.sin(lean),.965); s.head.rotation_euler=(hpit,hrol,hyaw)
        M=Matrix.Translation((sway,fore,hip))@Euler((lean,side,twist)).to_matrix().to_4x4()@Matrix.Diagonal((1+sq*.5,1+sq*.5,1-sq,1))
        for q,k,f,h,e,w in((1,'L',fl,hl,el,wl),(-1,'R',fr,hr,er,wr)):
            a=M@V((q*.13,0,-.08)); F=V(f[:3]); an=F+V((0,.03,.13)); d=(an-a); L=.52; bend=max(0,L*L-d.length_squared)**.5*.75; kn=(a+an)/2+V((math.sin(f[4])*bend,-bend*1.15,0)); s.tube('leg'+k,a,kn,an,.118,.090); G=s.limb['foot'+k]; G.location=F; G.rotation_euler=(f[3],0,f[4])
            sh=M@V((q*.150,0,.405)); T=V(h); mid=(sh+T)/2+V(e); s.tube('arm'+k,sh,mid,T,.098,.074); A=s.limb['hand'+k]; A.location=T; dr=(T-mid).normalized(); A.rotation_euler=w if w else V((0,0,-1)).rotation_difference(dr).to_euler()

    def rev_arm(s,q=-1,hip=.6,out=(-.62,-.05,.02)):                 # 胳膊装反：手掌贴在肩膀上，袖口朝里，断头朝外
        k='L' if q==1 else 'R'; sh=V((q*.30,-.02,hip+.40)); e=sh+V(out)*1.0; m=(sh+e)/2+V((0,0,.10)); s.tube('arm'+k,sh+(e-sh)*.12,m,e,.080,.100); A=s.limb['hand'+k]; A.location=sh+(e-sh)*.20; A.rotation_euler=V((0,0,-1)).rotation_difference((sh-e).normalized()).to_euler()
    def off_arm(s,q=-1,to=None): k='L' if q==1 else 'R'; hide(s.limb['arm'+k],to is None); hide(s.limb['hand'+k],to is None)

# ---------- 小橙块 ----------
class Orange:
    def __init__(s):
        s.root=empty('orange'); s.b=empty('ob',s.root); box('obox',(0,0,.0),(.64,.46,.44),'orange',s.b,.11,5,dent=.030,cuts=5); s.legs=[]; s.e={}
        for x in(-.21,.21):
            for y in(-.13,.13): L=empty('ol',s.b); L.location=(x,y,-.19); loft('oleg',[(0,0,.05,.05,.05),(0,0,.0,.066,.066),(0,0,-.10,.064,.064),(0,0,-.15,.058,.058),(0,0,-.165,.02,.02)],'orangeD',L,n=14,k=10,up=(0,1,0),dent=.010); s.legs.append(L)
        for q in(1,-1):
            for k in('open','shut','happy'):
                E=empty('oe',s.b); E.location=(q*.125,-.236,.035); s.e.setdefault(k,[]).append((E,q))
                if k=='open': ball('p',(0,0,0),(.044,.022,.070),'eye',E,n=16,dent=0); ball('h',(.014,-.021,.030),(.014,.006,.016),'white',E,n=10,dent=0)
                else: g=1 if k=='happy' else -1; strip('s',[(x*.055,-.008,g*.030*(1-x*x)) for x in np.linspace(-1,1,9)],.013,'eye',E)
        s.pose()
    def pose(s,loc=(0,0,0),yaw=0,pitch=0,roll=0,sq=0,eye='open',gx=0,gy=0,step=None,tuck=0,h=0,scale=1.):  # step 走路相位；tuck 收腿
        s.root.location=loc; s.root.rotation_euler=(pitch,roll,yaw); s.root.scale=(scale,)*3; s.b.scale=(1+sq*.5,1+sq*.5,1-sq); s.b.location=(0,0,(.352-.15*tuck)*(1-sq)+h)
        for i,L in enumerate(s.legs): p=0 if step is None else step*TAU+(0 if i in(0,3) else math.pi); L.rotation_euler=((0 if step is None else .55*math.sin(p)),0,0); L.scale=(1,1,1-tuck*.8); L.location.z=-.19+(0 if step is None else .05*max(0,math.cos(p)))
        for k,E in s.e.items():
            for o,q in E: hide(o,k!=eye); o.location=(q*.125+gx*.035,-.236,.035+gy*.03)
