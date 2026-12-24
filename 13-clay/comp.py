# comp.py 序列目录 输出 [高度]：贴字幕胶带、星星的光、闪光灯、照片白边，合上声音
import sys,os,json,subprocess,math; import numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
H0=os.path.dirname(os.path.abspath(__file__)); FF=os.environ.get('FFMPEG','ffmpeg'); d=os.path.join(H0,sys.argv[1]); out=os.path.join(H0,sys.argv[2]); HH=int(sys.argv[3]) if len(sys.argv)>3 else 1920; WW=round(HH*9/16/2)*2; K=HH/1920; DUR=49.
SM=((29.75,37.),(40.,44.)); pic=lambda f:f if any(a-1e-6<=f/24<b-1e-6 for a,b in SM) else f-f%2
CAP=[(4.25,7.5,'每走一步，要被摸二十四次。',575),(10.92,12.42,'高兴，也是贴上去的。',235),(12.92,15.4,'夜越深，错得越多。',270),(21.33,22.83,'那个人睡着了。',235),(23.58,24.92,'还差最后几步。',235),(30.9,33.5,'没人挪的时候，可以很顺。',285),(38.42,39.92,'那颗星，是图钉留下的洞。',300),(45.83,47.33,'最后一张，不是他拍的。',1745)]
FL=[(a,.55) for a in(26.917,27.583,28.083,28.5,28.875)]+[(43.75,1.)]
F=ImageFont.truetype(os.path.join(H0,'..','fonts','ZCOOLKuaiLe-Regular.ttf'),68); h1=lambda n:(lambda x:x-math.floor(x))(math.sin(n*127.1+311.7)*43758.5453)
def tape(s,seed):                                                # 一截撕下来的美纹胶带，黑笔写字
    w=int(F.getlength(s))+120; h=122; S=2; m=Image.new('L',(w*S,h*S),0); g=ImageDraw.Draw(m); P=[(x*S,(6+2*h1(x*.3+seed))*S) for x in range(26,w-26,40)]; n=14
    R=[((w-22+14*h1(i*3.7+seed))*S,(6+(h-12)*i/n)*S) for i in range(n+1)]; L=[((8+14*h1(i*5.1+seed+4))*S,(h-6-(h-12)*i/n)*S) for i in range(n+1)]; g.polygon(P+R+[(x*S,(h-6-2*h1(x*.7+seed))*S) for x in range(w-26,26,-40)]+L,fill=236); m=m.resize((w,h),3)
    t=np.empty((h,w,3)); t[:]=(238,229,203); r=np.random.default_rng(seed); t+=r.normal(0,3.2,(h,w,1))+r.normal(0,4.5,(1,w,1))*.8+np.sin(np.arange(w)*.9)[None,:,None]*1.5; t=Image.fromarray(t.clip(0,255).astype(np.uint8)); g=ImageDraw.Draw(t); x=60
    for i,c in enumerate(s): g.text((x,h/2+2+(h1(i+seed)-.5)*5),c,font=F,fill=(38,36,40),anchor='lm'); x+=F.getlength(c)
    im=t.convert('RGBA'); im.putalpha(m); return im
TP=[tape(c[2],i+1) for i,c in enumerate(CAP)]; star={}
p=os.path.join(d,'star.txt')
if os.path.exists(p):
    for l in open(p): a,b=json.loads(l); star[a]=b
yy,xx=np.mgrid[0:HH,0:WW]; vig=1-.20*np.clip((((xx/WW-.5)*1.15)**2+((yy/HH-.5)*1.05)**2)*2.2,0,1)**1.4; vig=vig[...,None].astype(np.float32); G=420; gy,gx=np.mgrid[-G:G,-G:G]/K/1.; rr=np.hypot(gx,gy); glow=(np.exp(-(rr/11)**2)*.9+np.exp(-rr/46)*.42+np.exp(-rr/150)*.13)[...,None]*np.array([1.,.93,.74])*255; rng=np.random.default_rng(24); GR=[rng.normal(0,1.1,(HH,WW,1)).astype(np.float32) for _ in range(6)]
ff=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(WW,HH),'-r','24','-i','-','-i',os.path.join(H0,'out','music.wav'),'-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','21' if HH==1920 else '23','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE); last=None; lk=-1
for f in range(int(DUR*24)):
    t=f/24; k=pic(f) if t<43.79 or t>=44 else int(43.75*24); q=os.path.join(d,'%04d.jpg'%k)
    if k!=lk: im=Image.open(q).convert('RGB'); im=im if im.size==(WW,HH) else im.resize((WW,HH),3); last=np.asarray(im).astype(np.float32); lk=k
    a=last.copy(); s=star.get(k)
    if s:
        x,y=int(s[0]*WW),int(s[1]*HH)
        if 8<x<WW-8 and 8<y<HH-8 and last[y-1:y+2,x-1:x+2].mean()>222:
            tw=1+.10*math.sin(t*5.1)+.06*math.sin(t*11.3); X0,Y0=max(0,x-G),max(0,y-G); X1,Y1=min(WW,x+G),min(HH,y+G); a[Y0:Y1,X0:X1]+=glow[Y0-y+G:Y1-y+G,X0-x+G:X1-x+G]*(tw*(1.25 if 38.3<t<40 else .8))
    a=a*vig+GR[(f//2)%6]
    for b,v in FL:
        u=t-b
        if -1e-3<=u<.3: a+=(255-a.clip(0,255))*v*math.exp(-u*13)
    if 43.79<=t<44:                                              # 变成一张照片
        a=np.full_like(a,18)+0*a; im=Image.fromarray(last.clip(0,255).astype(np.uint8)); w=int(WW*.80); h=int(w*1.18); cx=int(WW*.575); cy=int(HH*.555); b=im.crop((max(0,cx-w//2),cy-h//2,max(0,cx-w//2)+w,cy+h//2)); P=Image.new('RGB',(w+int(70*K),h+int(210*K)),(244,240,230)); P.paste(b,(int(35*K),int(35*K))); P=P.convert('RGBA').rotate(-3,3,True); B=Image.fromarray((last*.28).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(24*K)); B.paste(P,((WW-P.width)//2,(HH-P.height)//2),P); a=np.asarray(B).astype(np.float32); u=t-43.79; a+=(255-a)*.55*math.exp(-u*16)
    if t>48.62: a=a*max(0.,1-(t-48.62)/.36)
    o=Image.fromarray(a.clip(0,255).astype(np.uint8))
    for i,(b,e,_,y) in enumerate(CAP):
        if b<=t<e:
            n=int((t-b)*12+.01); sm=30<t<44; an=-1.6+3.2*h1(i*7+3)+(0 if sm else (h1(n//4+i)-.5)*.7); z=[1.16,.97][n] if n<2 and not sm else 1+.12*max(0,1-(t-b)/.16) if sm else 1
            T=TP[i]; T=T.resize((int(T.width*K*z),int(T.height*K*z)),3).rotate(an,3,True); sh=Image.new('RGBA',T.size,(8,10,16,0)); sh.putalpha(T.getchannel('A').point(lambda v:int(v*.34))); sh=sh.filter(ImageFilter.GaussianBlur(5*K)); x=(WW-T.width)//2; Y=int(y*K-T.height/2); o.paste(sh,(x+int(5*K),Y+int(9*K)),sh); o.paste(T,(x,Y),T)
    ff.stdin.write(o.tobytes())
ff.stdin.close(); ff.wait(); print('ok',out,os.path.getsize(out)//1024,'KB')
