// 离线光线追踪：分别记下屏幕上、中、下三段的光各把屋子照成什么样，外加一层极暗的夜光。
uniform sampler2D uDecal,uA,uB;uniform vec4 uView;uniform vec2 uRes;uniform float uN;uniform int uSpp;
layout(location=0) out vec4 oZ;layout(location=1) out vec4 oA;layout(location=2) out vec4 oK;layout(location=3) out vec4 oN;
vec3 gK,gN;
uint sd;float rnd(){sd=sd*747796405u+2891336453u;uint w=((sd>>((sd>>28u)+4u))^sd)*277803737u;return float((w>>22u)^w)/4294967296.;}
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+1.),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn(p);p=p*2.03+17.1;a*=.5;}return s;}
float cap(vec3 p,vec3 a,vec3 b,float r){vec3 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.))-r;}
float cyl(vec3 p,float r,float h,float e){vec2 q=vec2(length(p.xy)-r+e,abs(p.z)-h+e);return min(max(q.x,q.y),0.)+length(max(q,0.))-e;}
float cylY(vec3 p,float r,float h,float e){return cyl(p.xzy,r,h,e);}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}

const float DEP=.52; // 机身半深
float holes(vec2 p){
#if WIDE
  vec2 c=vec2(.55,.44),h=vec2(.20,.27);
#else
  vec2 c=vec2(-.345,.30),h=vec2(.155,.155);
#endif
  float s=.050;vec2 q=p-c;if(abs(q.x)>h.x+s||abs(q.y)>h.y+s)return max(abs(q.x)-h.x,abs(q.y)-h.y);
  vec2 g=vec2(s,s*1.732);
  vec2 a=round(q/g)*g,b=(floor(q/g)+.5)*g;vec2 n=length(q-a)<length(q-b)?a:b;
  if(rb2(n,h,.06)>-.008)return .02;return length(q-n)-.0165;}
vec2 U(vec2 a,vec2 b){return a.x<b.x?a:b;}
float knob(vec3 p,vec3 k){vec3 q=p-vec3(k.xy,.055);float a=atan(q.y,q.x);float r=k.z*.86;
  r+=.0035*cos(a*44.)*smoothstep(-.03,.0,q.z)*smoothstep(.062,.045,q.z);
  float body=cyl(q,r,.07,.014);return max(body,-cyl(q-vec3(0,0,.076),r-.022,.012,.004))*.8;}
vec2 tv(vec3 p){
  vec3 c=vec3(TVC,-DEP+.02);
  float bb=rb3(p-c,vec3(TVH,DEP)+.12,0.);if(bb>.25)return vec2(bb,3.);
  vec3 q=p-c;
  // 外壳：前沿厚一圈，往后略收
  float tp=smoothstep(-.1,-.95,p.z);
  float sh=rb3(vec3(q.xy*(1.+.10*tp),q.z),vec3(TVH,DEP),.075);
  float f2=rb2(p.xy-TVC,TVH-.043,.045);
  sh=max(sh,-max(f2,-.075-p.z)); // 前面挖出凹槽
  sh=max(sh,-max(scr(p.xy-SC)-.02,-.5-p.z)); // 屏幕后面是空的
  sh=max(sh,-max(abs(p.z+.34)-.005,-(sh+.012))); // 前后壳的接缝
  vec2 r=vec2(sh*.93,3.);
  // 面板：屏幕四周是一圈往里斜的边
  float d2=scr(p.xy-SC);
  float slope=(d2-.055*smoothstep(-.125,-.028,p.z))*.86;
  float fp=max(rb3(p-vec3(TVC,-.10),vec3(TVH-.047,.072),.012),-slope);
  float ho=holes(p.xy);fp=max(fp,-max(ho,-.10-p.z));
  // 旋钮的浅坑
  fp=max(fp,-cyl(p-vec3(K1.xy,-.028),K1.z*1.10,.012,.004));fp=max(fp,-cyl(p-vec3(K2.xy,-.028),K2.z*1.10,.012,.004));
  r=U(r,vec2(fp,4.));
  // 金属细边
  r=U(r,vec2(length(vec2(rb2(p.xy-TVC,TVH-.049,.045),p.z+.026))-.0085,6.));
  // 旋钮
  r=U(r,vec2(knob(p,K1),5.));r=U(r,vec2(knob(p,K2),5.));
  // 玻璃：往外鼓
  vec2 n=(p.xy-SC)/SH;float gz=GZ+.055*(1.-.5*dot(n,n));
  r=U(r,vec2(max(p.z-gz,max(d2-.012,-.3-p.z))*.8,7.));
  // 原来的底脚，现在朝着侧面
#if WIDE
  float sx=1.;
#else
  float sx=-1.;
#endif
  vec3 ft=p-vec3(TVC.x+sx*(TVH.x+.012),0.,-.30);
  float fd=min(cyl((ft-vec3(0,TVC.y+TVH.y*.62,0)).zyx,.05,.028,.010),cyl((ft-vec3(0,TVC.y-TVH.y*.62,0)).zyx,.05,.028,.010));
  r=U(r,vec2(fd,8.));
  return r;}
vec2 room(vec3 p){
  // 地板
  float x=p.x+.13,k=x/.40,fx=abs(fract(k)-.5)*.40;float gap=smoothstep(.1935,.1985,fx);
  float row=floor(k);float ez=abs(fract(p.z/2.3+h1(vec2(row,3.))*7.)-.5)*2.3;gap=max(gap,smoothstep(1.144,1.1485,ez));
  vec2 r=vec2(p.y-FLOOR+gap*.012,1.);
  r=U(r,vec2(p.z-WALL,0.));
  // 踢脚线
  float sk=rb3(p-vec3(0,.12,WALL),vec3(50.,.12,.035),.012);r=U(r,vec2(sk,2.));
  // 兔耳天线
  float ty=TVC.y+TVH.y;vec3 b=vec3(TVC.x
#if WIDE
  +.30
#else
  +.42
#endif
  ,ty,-.52);
  if(length(p-b)<2.6){
    r=U(r,vec2(max(length((p-b-vec3(0,-.045,0))/vec3(1.,.8,1.))-.13,b.y-p.y)*.8,8.));
    vec3 o=b+vec3(0,.05,0);
    
#if WIDE
    vec3 e1=o+vec3(-.62,1.55,-.12),e2=o+vec3(.50,1.25,.05);
#else
    vec3 e1=o+vec3(-.34,1.60,-.12),e2=o+vec3(.62,1.10,.05);
#endif

    float t1=dot(p-o,normalize(e1-o)),t2=dot(p-o,normalize(e2-o));
    r=U(r,vec2(cap(p,o,e1,.0125-.003*step(.5,t1)-.0025*step(1.,t1))*.9,6.));
    r=U(r,vec2(cap(p,o,e2,.0125-.003*step(.42,t2)-.0025*step(.85,t2))*.9,6.));}
  // 电源线和插座
#if WIDE
  vec3 s=vec3(1.46,.52,WALL);
#else
  vec3 s=vec3(.98,.50,WALL);
#endif
  if(p.x>.2&&p.x<3.&&p.y<1.2&&p.z<.4){
    r=U(r,vec2(rb3(p-s,vec3(.125,.085,.018),.01),9.));
    r=U(r,vec2(rb3(p-s-vec3(.03,-.005,.05),vec3(.036,.04,.05),.014),8.));
    vec3 a0=s+vec3(.03,-.045,.07),a1=vec3(s.x+.05,.02,WALL+.22),a2=vec3(s.x-.28,.016,WALL+.52),a3=vec3(.35,.016,WALL+.30);
    float d=9.;vec3 pv=a0;for(int i=1;i<=14;i++){float t=float(i)/14.,u=1.-t;vec3 c=u*u*u*a0+3.*u*u*t*a1*vec3(1,.4,1)+3.*u*t*t*a2+t*t*t*a3;c.y=max(c.y,FLOOR+.014);d=min(d,cap(p,pv,c,.0135));pv=c;}
    r=U(r,vec2(d,8.));}
#if WIDE
  // 一把矮凳，上面一只搪瓷杯
  vec3 t=p-vec3(-1.56,0.,-.42);float an=.5;t.xz=mat2(cos(an),-sin(an),sin(an),cos(an))*t.xz;
  float bb=length(t-vec3(0,.5,0));if(bb<1.4){
    float w=rb3(t-vec3(0,.80,0),vec3(.40,.034,.24),.016);
    vec3 l=vec3(abs(t.x),t.y,abs(t.z));
    w=min(w,cap(l,vec3(.30,.78,.16),vec3(.37,.0,.21),.030));
    w=min(w,rb3(l-vec3(0.,.30,.193),vec3(.34,.022,.014),.006));w=min(w,rb3(l-vec3(.338,.42,0.),vec3(.014,.022,.18),.006));
    r=U(r,vec2(w*.9,10.));
    vec3 m=t-vec3(.10,.93,.02);float cu=max(cylY(m,.085,.096,.008),-cylY(m-vec3(0,.02,0),.077,.096,.004));
    float ha=length(vec2(length((m-vec3(.098,.0,0)).xy*vec2(1.,.8))-.045,m.z))-.011;cu=min(cu,max(ha,.080-length(m.xz)));
    r=U(r,vec2(cu*.85,11.));
  } else r=U(r,vec2(bb-1.3,10.));
#endif
  return r;}
vec2 map(vec3 p){return U(room(p),tv(p));}
vec3 nor(vec3 p,float e){vec2 k=vec2(1,-1);return normalize(k.xyy*map(p+k.xyy*e).x+k.yyx*map(p+k.yyx*e).x+k.yxy*map(p+k.yxy*e).x+k.xxx*map(p+k.xxx*e).x);}
float march(vec3 o,vec3 d,float mx,out float id,bool noTv){float t=.002;id=-1.;for(int i=0;i<190;i++){vec2 m=noTv?room(o+d*t):map(o+d*t);if(m.x<.00035+.00006*t){id=m.y;return t;}t+=m.x;if(t>mx)break;}return mx;}
bool vis(vec3 o,vec3 l,bool noTv){vec3 d=l-o;float L=length(d);d/=L;float id;float t=march(o,d,L-.01,id,noTv);return id<0.;}

struct M{vec3 al;float ro,f0;bool metal;};
float edgeS;
M mat(float id,inout vec3 n,vec3 p){
  M m;m.metal=false;m.f0=.04;m.ro=.4;m.al=vec3(.4);
  if(id<.5){ // 墙：上白下绿，一道线
    float w=fbm(p.xy*2.1),g=vn(p.xy*90.);float y=1.62+.004*vn(p.xx*9.);
#if !WIDE
    y=1.85+.004*vn(p.xx*9.);
#endif
    bool lo=p.y<y;m.al=lo?vec3(.235,.315,.285):vec3(.60,.585,.545);m.al*=.86+.26*w;
    if(abs(p.y-y)<.013)m.al=vec3(.13,.17,.155);
    m.ro=lo?.34:.75;m.f0=lo?.045:.02;
    float e=.004;vec2 q=p.xy*vec2(24.,20.);float a=fbm(q),bx=fbm(q+vec2(.12,0)),by=fbm(q+vec2(0,.12));n=normalize(n+vec3(a-bx,a-by,0.)*(lo?.55:.75));
    float st=smoothstep(.62,.8,fbm(p.xy*vec2(1.3,.8)+7.));m.al*=1.-.22*st;
  }else if(id<1.5){ // 木地板
    float k=(p.x+.13)/.40,row=floor(k),pl=floor(p.z/2.3+h1(vec2(row,3.))*7.+.5);float v=h1(vec2(row,pl));
    float g=fbm(vec2(p.x*26.+v*50.,p.z*1.7+v*9.)),g2=vn(vec2(p.x*150.+v*9.,p.z*5.));
    m.al=mix(vec3(.105,.060,.036),vec3(.25,.155,.092),g*.85+.25*g2)*(.86+.30*v);
    m.ro=.20+.22*fbm(p.xz*3.1)+.10*g2;m.f0=.045;
    n=normalize(n+vec3((g2-.5)*.035,0.,(vn(p.xz*vec2(9.,5.))-.5)*.022));
    float sc=smoothstep(.955,1.,vn(vec2(p.x*7.+p.z*31.,p.z*2.-p.x*3.)*2.));m.al*=1.+.5*sc;
  }else if(id<2.5){m.al=vec3(.20,.265,.24)*(.85+.3*fbm(p.xy*5.));m.ro=.35;}
  else if(id<3.5){ // 机壳
    float w=fbm(p.xy*3.+p.z*2.);m.al=vec3(.36,.56,.48)*(.88+.22*w);
    vec3 q=abs(p-vec3(TVC,-DEP+.02))-vec3(TVH,DEP);float ed=smoothstep(-.075,-.02,q.x)*smoothstep(-.06,-.02,q.z)+smoothstep(-.075,-.02,q.y)*smoothstep(-.06,-.02,q.z)+smoothstep(-.05,-.004,q.x)*smoothstep(-.05,-.004,q.y);
    float cor=smoothstep(.38,.02,length(vec2(q.xy)));
    float s=fbm(p.xy*vec2(23.,19.)+p.z*13.);float wr=ed*smoothstep(.50-.14*cor,.60-.14*cor,s);
    m.al=mix(m.al,vec3(.60,.63,.57),.75*wr);
    float gr=smoothstep(.10,.0,p.y-FLOOR)*(.5+.8*fbm(p.xy*9.));m.al*=1.-.55*clamp(gr,0.,1.);
    float sr=smoothstep(.955,.99,vn(vec2(p.x*9.+p.y*70.,p.y*5.7-p.x*13.)));m.al=mix(m.al,vec3(.62,.66,.6),.6*sr);
    m.ro=.24+.22*w+.3*wr;m.f0=.05;
    if(p.z<-.06&&rb2(p.xy-TVC,TVH-.045,.045)<0.)m.al=vec3(.012);
    float e=70.;n=normalize(n+.035*vec3(vn(p.xy*e)-.5,vn(p.yz*e+9.)-.5,vn(p.xz*e+5.)-.5));
  }else if(id<4.5){ // 面板
    vec2 uv=(p.xy-TVC)/(2.*TVH)+.5;vec4 de=texture(uDecal,uv);float w=fbm(p.xy*4.);
    m.al=vec3(.060,.064,.068)*(.8+.4*w);m.ro=.34+.12*w;m.f0=.045;
    n=normalize(n+.055*vec3(vn(p.xy*210.)-.5,vn(p.xy*210.+31.)-.5,0.));
    if(n.z>.8&&p.z>-.05){m.al=mix(m.al,de.rgb*de.rgb*1.0,de.a);m.ro=mix(m.ro,.6,de.a);}
    float sr=smoothstep(.965,1.,vn(vec2(p.x*61.-p.y*17.,p.y*6.+p.x*7.)));m.al+=.07*sr;
    float kr=min(length(p.xy-K1.xy)/K1.z,length(p.xy-K2.xy)/K2.z);m.al+=.035*smoothstep(1.55,1.15,kr)*smoothstep(.45,.7,fbm(p.xy*17.));
  }else if(id<5.5){ // 旋钮：黑边，铝面
    float r1=length(p.xy-K1.xy)/K1.z,r2=length(p.xy-K2.xy)/K2.z,r=min(r1,r2);vec2 c=r1<r2?K1.xy:K2.xy;
    if(n.z>.7&&r<.84){m.metal=true;float ring=vn(vec2(length(p.xy-c)*420.,1.));m.al=vec3(.62,.62,.60)*(.86+.2*ring);m.ro=.22;vec2 rd=normalize(p.xy-c+1e-5);n=normalize(n+vec3(rd*(rnd()-.5)*.55,0.));}
    else{m.al=vec3(.045);m.ro=.32;}
  }else if(id<6.5){m.metal=true;m.al=vec3(.70,.70,.68);m.ro=.10+.10*fbm(p.xy*9.);}
  else if(id<7.5){m.al=vec3(.012);m.ro=.03;}
  else if(id<8.5){m.al=vec3(.03);m.ro=.42;}
  else if(id<9.5){m.al=vec3(.62,.60,.54);m.ro=.25;vec2 q=p.xy-vec2(
#if WIDE
  1.46
#else
  .98
#endif
  ,.52);if(abs(abs(q.x+.06)-.016)<.005&&abs(q.y)<.018)m.al=vec3(.02);}
  else if(id<10.5){float g=fbm(vec2(p.x*7.+p.z*4.,p.y*2.+p.z*22.));m.al=mix(vec3(.20,.125,.075),vec3(.40,.27,.17),g);m.ro=.36;}
  else {m.al=p.y>1.012?vec3(.05,.08,.16):vec3(.74,.74,.70);m.ro=.12;m.f0=.05;}
  return m;}
vec3 cosH(vec3 n){float a=2.*PI*rnd(),z=2.*rnd()-1.;vec3 s=vec3(sqrt(1.-z*z)*vec2(cos(a),sin(a)),z);return normalize(n+s*.999);}
vec3 zone(float v){ // v：0 屏幕底 到 1 屏幕顶；三段互相交叠
  float a=clamp((v-.5)*2.,0.,1.),b=clamp((.5-v)*2.,0.,1.);a=a*a*(3.-2.*a);b=b*b*(3.-2.*b);return vec3(a,1.-a-b,b);}
// 三种光：屏幕本身；屏幕光打到对面再弹回来的一片；机身背后漏到墙上的一圈
const float LS=6.5,LC=.46,LH=1.15;
#if WIDE
const vec3 CC=vec3(-.25,2.3,3.3);const vec2 CH=vec2(1.2,1.0);
#else
const vec3 CC=vec3(0.,2.6,3.6);const vec2 CH=vec2(1.1,1.0);
#endif
vec3 sky(vec3 d){float a=max(0.,dot(d,normalize(vec3(-.45,.55,.7))));return vec3(.25+.75*d.y*.5)+1.2*a*a*a;}
void path(vec2 px,out vec3 Z,out vec3 A){
  Z=vec3(0);A=vec3(0);gK=vec3(0);gN=vec3(0,0,1);
  vec2 ip=uView.xy+uView.zw*px/uRes;vec3 o=CAM,d=normalize(vec3(ip,0.)-CAM);
  // 直接从镜头前一点开始走，省步数
  o+=d*3.2;
  float tg=1.;vec3 tc=vec3(1);bool spec=false,flo=false;float bright=1.;
  for(int b=0;b<5;b++){
    float id;float t=march(o,d,30.,id,false);
    if(spec&&d.z>0.){float tt=(CC.z-o.z)/d.z;vec2 q=(o+d*tt).xy-CC.xy;if(tt>0.&&tt<t&&abs(q.x)<CH.x&&abs(q.y)<CH.y){float s=smoothstep(CH.x,CH.x*.3,abs(q.x))*smoothstep(CH.y,CH.y*.3,abs(q.y));Z+=tg*LC*1.6*s*vec3(.33);}}
    if(id<0.){if(b>0)A+=tc*sky(d);return;}
    vec3 p=o+d*t;vec3 n=nor(p,.0008);
    if(id>6.5&&id<7.5&&scr(p.xy-SC)<0.){
      if(b==0)return;
      if(spec&&!(flo&&b==1))Z+=tg*LS*zone(clamp((p.y-SC.y)/SH.y*.5+.5,0.,1.))*max(0.,dot(-d,n));
      return;}
    vec3 g=n;M m=mat(id,n,p);if(dot(n,-d)<0.)n=reflect(n,g);if(b==0){gK=m.al;gN=m.metal?g:n;}
    float c=max(0.,dot(n,-d));float F=m.metal?1.:m.f0+(1.-m.f0)*pow(1.-c,5.)*(1.-m.ro*.8);
    vec3 of=p+g*.0015;
    float pr=m.metal?1.:clamp(F,.12,.9);
    if(rnd()<pr){
      vec3 r=reflect(d,n);float a=2.*PI*rnd(),z=2.*rnd()-1.;vec3 s=vec3(sqrt(1.-z*z)*vec2(cos(a),sin(a)),z)*pow(rnd(),.333);
      d=normalize(r+s*m.ro*m.ro*1.9);if(dot(d,g)<0.)d=reflect(d,g);
      float w=F/pr;if(m.metal){tg*=m.al.g;tc*=m.al;}tg*=w;tc*=w;o=of;spec=true;if(b==0)flo=id>.5&&id<1.5;continue;}
    float w=(1.-F)/(1.-pr);float lu=dot(m.al,vec3(.3,.59,.11));tg*=w*lu;tc*=w*m.al;
    // 屏幕
    {vec2 u=vec2(rnd(),rnd())*2.-1.;vec3 l=vec3(SC+u*SH*.985,GZ+.055*(1.-.5*dot(u,u))+.004);vec3 v=l-of;float r2=dot(v,v);v/=sqrt(r2);
     vec3 ln=normalize(vec3(u*vec2(.12,.10),1.));float cs=dot(n,v),cl=dot(ln,-v);
     if(cs>0.&&cl>0.&&vis(of,l,false))Z+=min(tg*LS*zone(u.y*.5+.5)*cs*cl/max(r2,.0025)*(4.*SH.x*SH.y)/PI,vec3(6.));}
    // 对面弹回来的光
    {vec2 u=vec2(rnd()+rnd()-1.,rnd()+rnd()-1.);vec3 l=CC+vec3(u*CH,0.);vec3 v=l-of;float r2=dot(v,v);v/=sqrt(r2);float cs=dot(n,v),cl=v.z;
     if(cs>0.&&cl>0.&&vis(of,l,false))Z+=tg*LC*4.*CH.x*CH.y*cs*cl/r2/PI*mix(vec3(.333),zone(1.-(u.y*.5+.5)),.3);}
    // 机身背后漏出来的光
    {vec2 u=vec2(rnd(),rnd())*2.-1.;vec3 l=vec3(TVC+u*TVH*vec2(1.02,1.0),-.62);vec3 v=l-of;float r2=dot(v,v);v/=sqrt(r2);float cs=dot(n,v),cl=v.z;
     if(id<2.5||id>8.5)if(cs>0.&&cl>0.&&vis(of,l,true))Z+=min(tg*LH*zone(u.y*.5+.5)*cs*cl/max(r2,.02)*4.*TVH.x*TVH.y/PI,vec3(4.));}
    d=cosH(n);if(dot(d,g)<0.)d=reflect(d,g);o=of;spec=false;
  }}
void main(){
  sd=uint(gl_FragCoord.x)*1973u+uint(gl_FragCoord.y)*9277u*4099u+uint(uN)*26699u*7919u+1u;rnd();rnd();
  vec3 Z=vec3(0),A=vec3(0),K=vec3(0),N=vec3(0);for(int i=0;i<uSpp;i++){vec3 z,a;vec2 j=vec2(rnd()+rnd()-.5,rnd()+rnd()-.5);path(gl_FragCoord.xy-.5+j,z,a);K+=gK;N+=gN;if(!any(isnan(z)))Z+=min(z,vec3(8.));if(!any(isnan(a)))A+=min(a,vec3(8.));}
  ivec2 c=ivec2(gl_FragCoord.xy);oZ=vec4(Z/float(uSpp),1.);oA=vec4(A/float(uSpp),1.);oK=vec4(K/float(uSpp),1.);oN=vec4(N/float(uSpp),1.);
}
