# 《同一副眼镜》裁片：从 11 部片里取镜头，换算到"锁定物在原点"的坐标，存成 clips/<名>/<帧>.jpg 和 clips.js
# 用法：python cut.py [只裁这些名字]
import subprocess,os,sys,json,io,base64
import numpy as np
from PIL import Image
from scipy.ndimage import label,find_objects,binary_dilation
H=os.path.dirname(os.path.abspath(__file__)); R=H+'/..'; FF=os.environ.get('FFMPEG','ffmpeg')
GW,BW,SW=430,330,130            # 眼镜、小橙块、星星锁定后的宽
LC={'g':(540,900),'b':(540,960),'s':(540,620)}; M=100
F={'ink':'01-ink','hose':'02-hose','pixel':'03-pixel','paper':'04-paper','neon':'05-neon','red':'06-red','bau':'07-bauhaus','wave':'08-wave','cub':'09-cubism','nou':'10-nouveau','cray':'12-crayon'}
HI={'hose','paper','neon','red','cray'}
# 名: (片, 起, 长, 类, cx, cy, 宽, 倾角度)
C={
'g_ink':('ink',14.2,1.1,'g',537,1088,459,0),'g_hose':('hose',6.1,1.1,'g',540,1245,220,0),'g_pixel':('pixel',13.1,1.1,'g',680,1151,190,0),'g_paper':('paper',13.2,1.1,'g',411,1291,220,-4),
'g_neon':('neon',13.1,.6,'g',540,1114,445,0),'g_red':('red',9.95,.5,'g',570,993,765,0),'g_bau':('bau',15.2,.6,'g',558,985,508,0),'g_wave':('wave',10.3,.6,'g',545,817,515,0),
'g_cub':('cub',2.2,.6,'g',530,820,430,0),'g_nou':('nou',4.3,.6,'g',540,908,440,0),'g_cray':('cray',6.1,.6,'g',550,1088,420,0),'g_ink2':('ink',27.3,.6,'g',540,1088,455,0),
'h_hose':('hose',28.3,.35,'g',540,1245,220,0),'h_pixel':('pixel',35.3,.35,'g',496,1301,200,0),'h_paper':('paper',19.4,.35,'g',406,1294,222,-5),'h_neon':('neon',31.4,.35,'g',457,1097,238,0),
'h_red':('red',22.4,.35,'g',250,942,185,0),'h_bau':('bau',33.2,.35,'g',541,938,410,0),'h_wave':('wave',27.4,.35,'g',362,846,330,0),'h_cub':('cub',14.3,.35,'g',546,780,545,0),
'h_nou':('nou',19.2,.35,'g',547,1480,450,0),'h_cray':('cray',43.0,.35,'g',491,917,420,0),'h_ink':('ink',39.1,.35,'g',540,1094,455,0),'h_wave2':('wave',46.2,.35,'g',789,1091,255,0),
'f_cub':('cub',22.2,.2,'g',435,1010,626,0),'f_nou':('nou',34.3,.2,'g',891,1346,350,3),'f_cray':('cray',13.3,.2,'g',661,941,215,0),'f_wave':('wave',22.3,.2,'g',543,1010,990,0),
'f_bau':('bau',43.4,.2,'g',534,1026,282,-8),'f_hose':('hose',23.4,.2,'g',529,963,262,0),'f_cray2':('cray',28.3,.2,'g',915,1045,325,0),'f_red':('red',31.4,.2,'g',524,1097,150,0),
'fall':('ink',18.85,1.0,'g',540,1140,440,0),
'b_ink':('ink',23.05,1.35,'b'),'b_hose':('hose',12.3,1.1,'b'),'b_pixel':('pixel',30.5,.6,'b'),'b_paper':('paper',14.2,.6,'b'),'b_neon':('neon',35.2,.6,'b'),'b_red':('red',30.6,.6,'b'),
'b_bau':('bau',17.2,.6,'b'),'b_wave':('wave',23.2,.6,'b'),'b_cub':('cub',42.4,.6,'b'),'b_nou':('nou',31.2,.6,'b'),'b_cray':('cray',42.8,.6,'b'),
'c_ink':('ink',46.8,.35,'b'),'c_hose':('hose',23.45,.35,'b'),'c_pixel':('pixel',35.3,.35,'b'),'c_neon':('neon',6.2,.35,'b'),'c_wave':('wave',27.4,.35,'b'),'c_cub':('cub',36.3,.35,'b'),'c_nou':('nou',18.4,.35,'b'),'c_cray':('cray',21.3,.35,'b'),
's_ink':('ink',49.4,.7,'s',330,430,60,0),'s_hose':('hose',32.4,.7,'s',590,310,80,0),'s_pixel':('pixel',37.4,.7,'s',752,292,80,0),'s_neon':('neon',34.4,.7,'s',237,228,80,0),'s_red':('red',34.2,.7,'s',180,381,80,0),
's_bau':('bau',27.0,.7,'s',760,470,150,0),'s_wave':('wave',44.0,.7,'s',700,329,80,0),'s_cub':('cub',44.3,.7,'s',803,202,116,0),'s_nou':('nou',30.3,.7,'s',540,519,107,0),'s_cray':('cray',43.95,2.0,'s',611,420,170,0),
# 窗子里和墙上照片用的小图：cx, cy, 取景宽
'w_ink':('ink',46.8,2.,'w',560,1250,900),'w_hose':('hose',33.6,2.,'w',640,1190,880),'w_pixel':('pixel',34.9,1.6,'w',500,1250,800),'w_paper':('paper',13.2,2.,'w',560,1290,860),'w_neon':('neon',34.8,2.,'w',650,1200,800),
'w_red':('red',34.6,2.,'w',620,1230,760),'w_bau':('bau',44.0,1.8,'w',534,1000,880),'w_wave':('wave',45.4,2.,'w',560,1330,1000),'w_cub':('cub',44.2,2.,'w',580,1200,820),'w_nou':('nou',45.4,2.,'w',540,1200,1000),'w_cray':('cray',42.9,.9,'w',560,1190,950),
}
HIJS="""(()=>{const D=Film.draw;c.width=2160;c.height=3840;Film.draw=(g,w,h,t)=>{g.setTransform(2,0,0,2,0,0);const s=g.setTransform.bind(g);g.setTransform=(a,b,c,d,e,f)=>a&&typeof a==='object'?s(a):s(2*a,2*b,2*c,2*d,2*e,2*f);g.resetTransform=()=>s(2,0,0,2,0,0);D(g,1080,1920,t);delete g.setTransform;delete g.resetTransform}})()"""
def frames(film,t0,L):
    n=max(1,round(L*30)); d=F[film]
    if film in HI:
        js=f"""import {{ open }} from '{R}/lib/open.mjs';const [p]=await open('{d}',1080,1920);await p.eval({json.dumps(HIJS)});for(let i=0;i<{n};i++){{const b=Buffer.from(await p.eval(`frame(${{{t0}+i/30}})`),'base64');const h=Buffer.alloc(4);h.writeUInt32LE(b.length);process.stdout.write(h);process.stdout.write(b);}}await p.close();await new Promise(r=>process.stdout.write('',r));process.exit(0)"""
        o=subprocess.run(['node','--input-type=module','-e',js],stdout=subprocess.PIPE,check=True).stdout; r=[]; k=0
        while k<len(o): m=int.from_bytes(o[k:k+4],'little'); r.append(Image.open(io.BytesIO(o[k+4:k+4+m])).convert('RGB')); k+=4+m
        return r,2
    o=subprocess.run([FF,'-v','error','-ss',str(t0),'-i',f'{R}/{d}/out/film.mp4','-t',str(L+.2),'-r','30','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,check=True).stdout
    a=np.frombuffer(o,np.uint8).reshape(-1,1920,1080,3)[:n]; return [Image.fromarray(x) for x in a],1
def orange(im,f):              # 找最大的橙色块：中心、宽（含腿）
    a=np.asarray(im.resize((540,960)),float); r,g,b=a[...,0],a[...,1],a[...,2]
    m=(r>195)&(r<255)&(g>95)&(g<170)&(b<105)&(r-g>70)&(g-b>30); m=binary_dilation(m,iterations=2); l,n=label(m)
    if not n: return None
    s=np.bincount(l.ravel())[1:]; k=s.argmax()+1; Y,X=np.where(l==k); x0,x1=np.percentile(X,[1,99]); y0,y1=np.percentile(Y,[1,99]); return (x0+x1),(y0+y1),(x1-x0-3)*2
only=set(sys.argv[1:]); P=H+'/clips/clips.json'; J=json.load(open(P)) if os.path.exists(P) else {}
for k,v in C.items():
    if only and k not in only: continue
    film,t0,L,ty=v[:4]; fr,f=frames(film,t0,L)
    if ty=='w':
        cx,cy,w=v[4:]; h=w*1.2; os.makedirs(f'{H}/clips/{k}',exist_ok=True); x0=min(max(0,cx-w/2),1080-w); y0=min(cy-h/2,1920-h); fr=fr[::3]
        for i,im in enumerate(fr): im.resize((400,480),Image.NEAREST if film=='pixel' else Image.LANCZOS,box=(x0*f,y0*f,(x0+w)*f,(y0+h)*f)).save(f'{H}/clips/{k}/{i}.jpg',quality=88)
        J[k]={'film':film,'n':len(fr),'k':'w'}; print(k,len(fr),flush=True); continue
    lx,ly=LC[ty]; os.makedirs(f'{H}/clips/{k}',exist_ok=True); T=[]
    if ty=='b':
        q=[orange(x,f) for x in fr]; last=next(z for z in q if z)
        q=[(last:=z) if z else last for z in q]; w=float(np.median([z[2] for z in q])); cs=[(z[0],z[1]) for z in q]; a=0
    else: cs=[(v[4],v[5])]*len(fr); w=v[6]; a=v[7]
    S={'g':GW,'b':BW,'s':SW}[ty]/w
    for i,(im,(cx,cy)) in enumerate(zip(fr,cs)):
        x0=max(0,cx-(lx+M)/S); x1=min(1080,cx+(1080-lx+M)/S); y0=max(0,cy-(ly+M)/S); y1=min(1920,cy+(1920-ly+M)/S)
        W,Hh=max(1,round((x1-x0)*S)),max(1,round((y1-y0)*S)); im.resize((W,Hh),Image.NEAREST if film=='pixel' else Image.LANCZOS,box=(x0*f,y0*f,x1*f,y1*f)).save(f'{H}/clips/{k}/{i}.jpg',quality=90)
        T.append([round((x0-cx)*S,1),round((y0-cy)*S,1),W,Hh])
    J[k]={'film':film,'n':len(fr),'k':ty,'a':a,'S':round(S,3),'f':T}; print(k,len(fr),'放大',round(S,2),flush=True)
json.dump(J,open(P,'w')); open(H+'/clips/clips.js','w').write('window.CLIPS='+json.dumps(J,separators=(',',':'))+';')
