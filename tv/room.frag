// 把烘好的光和视频此刻的颜色乘在一起，再画上屏幕、雪花、字、地板倒影和旋钮的指针。
uniform sampler2D uRoom,uTv,uVid,uSoft,uOsd;
uniform vec4 uRoomV,uTvV;          // 两张贴图各盖住哪一块：左、下、宽、高
uniform vec2 uPx,uOrg;             // 画布大小；画布左下角在屋子里的位置
uniform float uPpu,uT,uSnow,uWob,uHas,uCh,uVol,uOn;
uniform vec3 uZ[3];uniform vec2 uHot;
out vec4 o;
const float REFL=4.2;
float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+1.),f.x),f.y);}
void look(sampler2D t,vec4 v,vec2 w,out vec3 z,out vec3 a){
  vec2 u=clamp((w-v.xy)/v.zw,.002,.998);u.y=1.-u.y;
  z=pow(texture(t,vec2(u.x,u.y*.5)).rgb,vec3(2.6))*.45;a=pow(texture(t,vec2(u.x,.5+u.y*.5)).rgb,vec3(2.6));}
vec3 soft(vec2 u){return texture(uSoft,vec2(u.x,1.-u.y)).rgb;}
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
vec3 screen(vec2 p){
  vec2 n=p/SH;vec2 q=p/(SH*(1.+.020*vec2(1.-n.y*n.y,.7*(1.-n.x*n.x)))); // 和玻璃一样鼓的坐标
  vec2 u=q*.5*.992+.5;float r2=dot(q,q);
  // 换台时行同步还没稳住
  float line=floor(u.y*240.);u.x+=uWob*(.10*sin(u.y*9.+uT*31.)*exp(-3.*u.y)+.03*(h1(vec2(line,floor(uT*24.)))-.5));u.y+=uWob*uWob*.10;
  vec3 c=vec3(.0);
  if(uHas>.5){vec2 v=vec2(u.x,1.-fract(u.y));float ca=.0011*(.4+r2);c=vec3(texture(uVid,v+vec2(ca,0)).r,texture(uVid,v).g,texture(uVid,v-vec2(ca,0)).b);}
  if(uSnow>.001){
    float f=floor(uT*25.);vec2 g=vec2(u.x*250.,floor(u.y*330.));
    float a=h1(vec2(floor(g.x+h1(vec2(g.y,f))*7.),g.y+f*17.)),b=h1(vec2(floor(g.x*.38+h1(vec2(g.y,f+3.))*5.),g.y*1.7+f*31.));
    float s=pow(mix(a,b,.55),1.5)*1.45;s*=.80+.34*vn(vec2(u.y*5.+uT*2.1,f*.13));s+=.22*step(.988,h1(vec2(g.y,f*1.3)))*b;
    c=mix(c,vec3(.93,.98,1.04)*s*.84,uSnow);}
  // 绿字和小方块
  vec2 gs=vec2(textureSize(uOsd,0)),gv=vec2(u.x,1.-u.y)*gs;vec4 k=texelFetch(uOsd,ivec2(clamp(gv,vec2(0),gs-1.)),0);
  vec2 fr=fract(gv)-.5;float cell=smoothstep(.62,.40,max(abs(fr.x),abs(fr.y)));
  
  if(k.a>.5){bool txt=k.g>k.r;if(txt)c=mix(c*.35,k.rgb*(.80+.28*cell),.96);else c=mix(k.rgb,c,clamp(.24*step(.60,h1(floor(gv*vec2(1.6,2.))+floor(uT*25.))),0.,1.));}
  else{ // 字有一圈黑边，压在浅色画面上也看得清
    float ed=0.;for(int i=0;i<9;i++){vec4 e=texelFetch(uOsd,ivec2(clamp(gv+vec2(i%3-1,i/3-1),vec2(0),gs-1.)),0);if(e.a>.5&&e.g>e.r)ed=1.;}c=mix(c,vec3(.0,.03,.01),ed*.80);}
  // 扫描线：至少三个像素一条，免得起摩尔纹
  float pr=max(3.,round(uPpu*1.778/250.));c*=1.-.085*(.5+.5*cos(6.2832*gl_FragCoord.y/pr));
  c+=.05*soft(clamp(u,.02,.98));
  c*=1.-.30*smoothstep(.75,2.,r2);
  float e=-scr(p);c*=.25+.75*smoothstep(0.,.030,e);
  return c*uOn;}
void main(){
  vec2 w=uOrg+gl_FragCoord.xy/uPpu;vec3 z,a,z2,a2;
  look(uRoom,uRoomV,w,z,a);
  vec2 tq=abs(w-uTvV.xy-uTvV.zw*.5)-uTvV.zw*.5;float tm=smoothstep(0.,-.03,max(tq.x,tq.y));
  if(tm>0.){look(uTv,uTvV,w,z2,a2);z=mix(z,z2,tm);a=mix(a,a2,tm);}
  vec3 tint=a/max(dot(a,vec3(.3,.59,.11)),.0015);
  vec3 L=(z.r*uZ[0]+z.g*uZ[1]+z.b*uZ[2])*tint+a*vec3(.55,.72,1.)*.0075;
  L*=mix(1.,.42,smoothstep(1.0,2.7,length((w-SC)*vec2(1.,.85))));L=pow(L,vec3(1.08));
  // 屏幕边那圈斜面，照的是它旁边那一小块画面
  vec2 s=CAM.xy+(w-CAM.xy)*(CAM.z-GZ)/CAM.z-SC;float d=scr(s);
  if(d>-.01&&d<.10){vec2 su=s/SH*.5+.5,al=abs(s.x/SH.x)>abs(s.y/SH.y)?vec2(0.,1.):vec2(1.,0.);vec3 near=vec3(0);float ws=0.;for(int i=-4;i<=4;i++){float f=float(i)/4.,g=exp(-2.5*f*f);near+=g*soft(clamp(su+al*f*.20,.05,.95));ws+=g;}near/=ws;vec3 zm=z.r*uZ[0]+z.g*uZ[1]+z.b*uZ[2];float m=smoothstep(.095,.055,d);L=mix(L,dot(zm,vec3(.333))*tint*(near*1.6+dot(near,vec3(.2)))/(dot(near,vec3(.333))+.06)*.75,m*.6);}
  // 地板上的倒影
  vec3 rd=normalize(vec3(w,0.)-CAM);
  if(rd.y<0.){float t=(FLOOR-CAM.y)/rd.y;vec3 P=CAM+rd*t;
    bool tvIn=abs(w.x-TVC.x)<TVH.x&&w.y>.035;
    if(P.z>GZ+.02&&!tvIn){vec3 R=vec3(rd.x,-rd.y,rd.z);float k=(GZ-P.z)/R.z;
      float pl=floor((P.x+.13)/.40);float wob=(vn(vec2(P.x*9.,P.z*5.))-.5)*.05+(h1(vec2(pl,4.))-.5)*.05;
      vec3 acc=vec3(0);float jt=h1(gl_FragCoord.xy);
      for(int i=0;i<24;i++){float f=(float(i)+jt)/24.*2.-1.;vec3 Q=P+R*k;vec2 q=(Q.xy-SC)/SH+vec2(wob*k*.5+f*f*f*.14*k,wob*k*.8+f*(.14+.42*k)+.42*k);
        vec2 b=smoothstep(vec2(1.28,1.30),vec2(.62,.70),abs(q));acc+=soft(clamp(q*.5+.5,.02,.98))*b.x*b.y;}
      float fr=.045+.955*pow(1.-max(0.,-rd.y),5.);float gl=.55+.75*smoothstep(.02,.16,a.g);
      L+=acc/24.*fr*gl*uOn*REFL;}}
  vec3 c=1.-exp(-L);
  // 旋钮：指针和拉丝跟着转
  for(int i=0;i<2;i++){vec3 K=i==0?K1:K2;float sc=CAM.z/(CAM.z-.118);vec2 q=(w-CAM.xy)/sc+CAM.xy-K.xy;float r=length(q),R=K.z*.86-.024;
    if(r<K.z*1.1){float an=i==0?uCh:uVol;vec2 v=mat2(cos(an),sin(an),-sin(an),cos(an))*q;float px=1.2/uPpu;
      float f=smoothstep(R+px,R-px,r);float br=vn(vec2(atan(v.y,v.x)*22.,r*30.));c*=1.+f*.16*(br-.5);
      float ln=max(abs(v.x)-.0085,max(R*.34-v.y,v.y-R*.97));float hi=max(abs(v.x-.0035)-.0085,max(R*.34-v.y,v.y-R*.97)+.002);
      c+=f*.10*c*smoothstep(px,-px,hi);c=mix(c,c*.08,f*smoothstep(px,-px,ln-.006));vec3 wl=1.-exp(-(uZ[0]+uZ[1]+uZ[2])*.055-.02);c=mix(c,wl,f*smoothstep(px,-px,ln));
      c*=1.+.22*uHot[i]*smoothstep(K.z,K.z*.7,r);}}
  // 屏幕
  float aa=1./uPpu;
  if(d<aa){vec3 sc=lin(screen(s));
    // 玻璃上的反光：顶上一道软的，跟着屋子亮暗
    vec2 n=s/SH;vec2 rf=n*vec2(1.,1.)+vec2(.18,-.52);float gl=smoothstep(.62,.0,abs(rf.x+.12*rf.y+.1*n.x*n.x))*smoothstep(.34,.05,abs(rf.y+.10*n.x*n.x));
    vec3 am=(uZ[0]+uZ[1]+uZ[2])*.33;sc+=gl*(am*.020+vec3(.0035,.0045,.006));
    sc+=vec3(.0030,.0036,.0040);
    float rim=smoothstep(-.034,-.012,d)*smoothstep(.0,-.010,d);sc+=rim*(.05*am+.006)*smoothstep(-.2,1.,n.y);
    c=mix(c,sc,smoothstep(aa,-aa,d));}
  c=pow(max(c,0.),vec3(1./2.2));c+=(h1(gl_FragCoord.xy)-.5)*.012;
  o=vec4(c,1.);}
