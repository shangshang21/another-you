// 屋子和电视的形状。单位：1 = 屏幕宽。地面差不多 y=0，电视前脸 z=0，墙在后面。
// 竖版（WIDE=0）：喇叭和旋钮在屏幕下面；横版（WIDE=1）：在屏幕右边。
#if WIDE
const vec2 SC=vec2(-.265,1.054), TVC=vec2(0.,1.054), TVH=vec2(.9,1.024);
const vec3 K1=vec3(.565,1.52,.17), K2=vec3(.565,.985,.13);
const vec3 CAM=vec3(0.,1.75,7.);
#else
const vec2 SC=vec2(0.,1.549), TVC=vec2(0.,1.3015), TVH=vec2(.635,1.2715);
const vec3 K1=vec3(.36,.30,.155), K2=vec3(-.01,.30,.12);
const vec3 CAM=vec3(0.,1.95,7.);
#endif
const vec2 SH=vec2(.5,.889);      // 屏幕半宽半高
const float WALL=-1.25, GZ=-.11;  // 墙的位置；玻璃边缘的深度
const float FLOOR=.027;           // 地板比 0 高一点，电视的圆边正好压进去
const float PI=3.14159265;

float rb2(vec2 p,vec2 h,float r){vec2 q=abs(p)-h+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
float rb3(vec3 p,vec3 h,float r){vec3 q=abs(p)-h+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
// 屏幕轮廓：四边微微往外鼓的圆角长方形
float scr(vec2 p){vec2 n=p/SH;p/=1.+.020*vec2(1.-n.y*n.y,.7*(1.-n.x*n.x));return rb2(p,SH,.105);}
