#pragma once
#include "optics.hpp"
// A stylised head made of planes. Millimetres, +Z out of the face, +Y up. One height field carries brow, nose, cheek, lips and lids,
// so the lids really wrap the eyeballs. Engine: stage.hpp / optics.hpp from C++ 3D Styles (MIT).
inline float plane(float a,float in,float out){return sat((out-a)/(out-in));}          // 1 inside, 0 outside, straight side between: a facet
inline float soft(float x){return x*x*(3-2*x);}
struct Slit{float lo,hi,u,m;};
struct Head{
 Lens& s;Frame skull;V gaze;
 // who it is. 1 = the man of the first film; change several together, a little each
 float wide=1,jawWide=1,nose=1,full=1,stubble=1,browThick=1,browLift=0,lashes=1,age=1;
 // what the face does, 0 to 1
 float blink=0,squint=0,sad=0,raise=0,open=0,press=0,asym=0,lookDown=0,swallow=0,corner=0;
 V skin=rgb(0xd3ab98),flush=rgb(0xa9544c),cool=rgb(0x7d6a80),lips=rgb(0x9c5148),hair=rgb(0x3a2c2a),grey=rgb(0xa39a97),iris=rgb(0x6f8f7a);
 static constexpr float ex=31.5f,ey=3,er=14.6f,ew=15.5f,mw=23.5f;
 V form(float y)const{
  static constexpr float q[][4]={{-110,1,42,38},{-108,15,55,26},{-103,24,63,8},{-93,31,67.5f,-10},{-80,39,68,-24},{-66,49,67,-40},{-50,58,67,-56},{-34,64,66,-68},{-18,68,65,-76},{0,70,63,-84},
   {18,70,64,-88},{36,71,67,-88},{54,70.5f,66,-84},{70,66.5f,61,-76},{86,58,50,-64},{100,42,32,-46},{109,22,12,-26},{112,1,-8,-10}};
  constexpr int N=18;int a=0;while(a<N-2&&q[a+1][0]<y)++a;
  auto k=[&](int i){auto v=q[clamp(i,0,N-1)];return V(v[1]*wide*mix(1.f,jawWide,S(-10,-70,v[0])),v[2],v[3]);};
  return spline(k(a-1),k(a),k(a+1),k(a+2),lin(q[a][0],q[a+1][0],y));
 }
 Slit mouth(float x)const{
  float u=clamp(x/mw,-1.f,1.f),m=sqrt(pos(1-u*u));
  float c=-59.5f-1.2f*g(x,0,4.2f)+1.5f*g(abs(x),7,5)-(2.1f+2.0f*sad-corner)*u*u+asym*u;
  return {c-m*open*5,c+m*open*1.6f,u,m};
 }
 Slit lids(float x)const{
  float d=clamp(x/14,-1.f,1.f),u=clamp((abs(x)-ex)/ew,-1.f,1.f),m=powf(pos(1-u*u),.62f),n=powf(pos(1-sq(sq((u+.22f)/1.22f))),.8f)*m;
  float ax=ey+1.7f*u-.5f*d-lookDown*1.4f;
  float up=n*(8.4f-5.2f*squint-4.6f*lookDown+1.6f*raise),dn=m*(5.1f-1.9f*squint+.5f*u);
  float k=sat(blink),seal=ax-m*3.6f;
  return {mix(ax-dn,seal,k),mix(ax+up,seal,k),u,m};
 }
 V globe(float d)const{return {ex*d,ey-.5f*d,43.5f};}
 float onGlobe(float x,float y)const{V c=globe(x<0?-1:1);return c.z+sqrt(max(9.f,er*er-sq(x-c.x)-sq(y-c.y)));}
 float browY(float a)const{float u=lin(9,58,a);return 20.5f+browLift+6*sn(pi*pow(u,.8f))-5.5f*u+raise*4+sad*(7.5f-15*u)*(1-.2f*u);}
 float relief(float x,float y)const{
  float a=abs(x),d=a-ex;
  float by=browY(a)-3,z=0;
  // forehead: a flat front plane, corners at the temples
  z+=2.4f*plane(a,30,50)*S(30,52,y)*S(96,70,y);
  z-=3.4f*g(a,60,9)*g(y,30,26);
  z-=age*sad*1.1f*g(a,0,30)*(g(y,47,2.2f)+.8f*g(y,56,2.2f))+.5f*g(a,0,34)*(g(y,46,1.8f)+g(y,57,1.8f)+.7f*g(y,67,1.8f));
  z-=(.7f+1.5f*sad)*g(a,5.2f,1.5f)*g(y,27,8);
  // brow shelf and the socket below it
  z+=7.2f*S(by+13,by+2,y)*S(by-7,by-1,y)*S(66,48,a)*S(2,11,a);
  z-=11.5f*S(by-1,by-9,y)*S(-19,-6,y)*S(9,17,a)*S(57,43,a);
  z-=5*g(a,14,5)*g(y,6,9);
  // nose: flat top, flat sides, flat underside
  float t=lin(17,-35,y);float rise=17.5f*t*t*.45f+15.f*t*.55f+4.6f*sq(nose)*g(y,-3,10)+.6f*g(y,-29,7),top=3.1f+2.1f*t+1.3f*g(y,-31,6)+.8f*g(y,-3,8),base=9.5f+6.8f*t;
  float under=S(-45.f,-31.5f,y),bx=x-.8f*g(y,-8,18);
  rise*=nose;top*=nose;base*=mix(1.f,nose,.7f);
  z+=(rise+3)*soft(plane(abs(bx),top,base))*.35f*under*S(23,8,y)+(rise+3)*plane(abs(bx),top,base)*.65f*under*S(23,8,y);
  z+=8.4f*sqrt(pos(1-sq((a-12.6f)/6.6f)-sq((y+34.5f)/7.4f)));
  z-=1.8f*g(a,18.6f,2)*g(y,-32,7);
  z-=5*g(a,8.2f,3.2f)*g(y,-41.5f,2.4f);
  // cheekbone: a ridge falling to the mouth, a hollow plane under it
  float r=(y+17)-(a-46)*.42f;
  z+=5.6f*S(-13,0,r)*S(17,3,r)*S(20,38,a)*S(70,56,a);
  z-=6.2f*g(a,45,13)*g(y,-49,15);
  z-=1.5f*age*g(d,-3,13)*g(y,-13.5f-.012f*sq(d),2.6f)*(1+.4f*sad);     // bag under the eye
  z+=1.3f*g(d,-2,12)*g(y,-8.5f-.012f*sq(d),3);
  float fold=17.5f-.42f*(y+34)+1.5f*asym*(x>0?1:-1);
  z-=2.7f*age*g(a,fold,2.6f)*S(-68,-52,y)*S(-30,-38,y);z+=1.9f*g(a,fold+6.5f,5.5f)*g(y,-46,12);
  // mouth: barrel, groove under the nose, lips, chin
  z+=6.2f*g(a,0,24)*g(y,-58,15);z-=1.5f*g(a,0,2.4f)*g(y,-48.5f,4.6f);z+=.9f*g(a,4,1.7f)*g(y,-48.5f,5);
  Slit m=mouth(x);float up=y-m.hi,dn=m.lo-y,ed=pos(a-mw);
  if(y>=m.hi)z+=full*(4.2f-1.2f*press)*S(9.2f,2.6f,up/(.3f+.7f*m.m))*m.m*S(4,0,ed)-1.6f*g(up,0,1.1f)*S(3,0,ed);
  else if(y<=m.lo)z+=full*(5.2f-1.6f*press)*g(dn,4.2f,3.7f)*m.m*S(4,0,ed)-1.6f*g(dn,0,1.1f)*S(3,0,ed);
  z-=2.6f*g(a,mw+2,3.4f)*g(y,-61.5f-2*sad,3.6f);
  z-=3.2f*g(a,0,19)*g(y,-73.5f,5.6f);
  z+=5.4f*soft(plane(a,7,30))*S(-76,-85,y)*S(-109,-101,y);z-=.9f*g(a,0,1.8f)*g(y,-93,6);
  z+=2.5f*g(a,50,10)*g(y,-72,13);
  return z;
 }
 float jaw(float y)const{return y-7*open*S(-56,-78,y);}
 V at(float q,float y,float ex_=0)const{
  V f=form(y);float x=q*f.x,c=powf(pos(1-powf(abs(q),2.55f)),1/2.55f);
  float z=mix(f.z,f.y,.5f+.5f*c)+relief(x,y)*S(.05f,.62f,c);
  Slit e=lids(x);float out=pos(abs(abs(x)-ex)-ew),v=y>=e.hi?y-e.hi:pos(e.lo-y),dist=sqrt(v*v+out*out);
  if(dist<15){
   float sx=(x<0?-1:1)*(ex+ew*e.u),sy=y>=e.hi?e.hi:e.lo;bool upper=y>=e.hi;
   float lid=onGlobe(sx+(x-sx)*.3f,sy+(y-sy)*.62f)+1.15f;
   lid+=(upper?1.5f:.7f)*g(dist,2.6f,2.4f)*e.m-(upper?1.9f*(1-.55f*blink):.5f)*g(dist,upper?6.4f:5.2f,1.25f)*e.m;
   z=mix(z,lid,S(10.5f+(upper?3*e.m:0),2.2f,dist));
  }
  return {x,jaw(y),z+ex_};
 }
 V spot(float x,float y,float ex_=0)const{return at(clamp(x/form(y).x,-1.f,1.f),y,ex_);}
 V colour(float x,float y)const{
  float a=abs(x),n=.5f+.5f*fbm(x*.09f,y*.09f);
  V c=skin;
  c=mix(c,flush,.42f*g(a,45,16)*g(y,-20,14)+.5f*g(a,0,15)*g(y,-32,10)+.05f*n);
  c=mix(c,rgb(0xdcbba0),.25f*S(26,50,y));
  c=mix(c,cool,.55f*g(a,ex-4,17)*g(y,-8,8)+.45f*g(a,ex,17)*g(y,13,7));
  float beard=S(-40,-60,y)*(1-.8f*g(a,0,20)*g(y,-59,8))+.6f*g(a,0,20)*g(y,-49,4)+.5f*S(56,66,a)*S(0,-30,y);
  c=mix(c,rgb(0x8a6f68),.30f*stubble*sat(beard));
  c=mix(c,hair*1.15f,.72f*S(-9,9,y-(66-34*S(40,62,a))+3*fbm(x*.3f,y*.12f))*S(20,46,a));                 // roots shade the temple before the hair begins
  Slit m=mouth(x);float ed=pos(a-mw);
  if(y>=m.hi)c=mix(c,lips*.72f,S(6.6f*full,5.2f*full,(y-m.hi)/(.2f+.8f*m.m)+.8f*g(x,0,2.5f))*S(1.5f,-1,ed));
  else c=mix(c,lips*1.12f,S(8.6f*full,6.6f*full,(m.lo-y)/(.2f+.8f*m.m))*S(1.5f,-1,ed));
  float line=min(abs(y-m.hi),abs(m.lo-y));c=mix(c,rgb(0x3a1719),.85f*g(line,0,.75f)*S(2,0,ed));
  c=mix(c,rgb(0x47201f),.9f*g(a,8.2f,3)*g(y,-42,2));
  Slit e=lids(x);float out=pos(abs(a-ex)-ew),v=y>=e.hi?y-e.hi:pos(e.lo-y),dd=sqrt(v*v+out*out);
  c=mix(c,flush*.8f,.55f*g(dd,0,4));if(y>=e.hi)c=mix(c,rgb(0x5a3a3c),.5f*g(dd,6.4f,1.2f)*e.m);
  return c;
 }
 template<class Fn>void sheet(int a,int b,Material m,Fn yOf){
  int start=s.verts.size(),step=a+1;
  for(int j=0;j<=b;j++)for(int i=0;i<=a;i++){
   float q=sn((float(i)/a-.5f)*pi),y=yOf(q,float(j)/b);V f=form(y);float x=q*f.x;constexpr float e=.45f;
   float qe=e/max(8.f,f.x);float qq=clamp(q,-.975f,.975f);V n=unit(cross(at(min(.9999f,qq+qe),y)-at(max(-.9999f,qq-qe),y),at(q,min(111.9f,y+e))-at(q,max(-109.9f,y-e))));
   s.verts.push_back({s.F(at(q,y)),s.F.dir(n),colour(x,y),x,y});
   if(i<a&&j<b){int k=start+j*step+i;s.tri.push_back({k,k+1,k+step,m});s.tri.push_back({k+1,k+step+1,k+step,m});}
  }
 }
 void draw(){
  Local L(s,skull);
  auto X_=[&](float q,float y){return q*form(y).x;};
  sheet(300,110,FACE,[&](float q,float v){return mix(-109.9f,mouth(X_(q,-60)).lo,sn(v*pi*.5f));});
  sheet(300,120,FACE,[&](float q,float v){return mix(mouth(X_(q,-60)).hi,lids(X_(q,3)).lo,.5f-.5f*cs(v*pi));});
  sheet(300,130,FACE,[&](float q,float v){return mix(lids(X_(q,3)).hi,111.9f,1-cs(v*pi*.5f));});
  s.grid(60,60,SKIN,[&](float u,float v){float q=sn((u-.5f)*pi),y=mix(-109.9f,111.9f,.5f-.5f*cs(v*pi));V f=form(y);float c=powf(pos(1-powf(abs(q),2.55f)),1/2.55f);return Point({q*f.x,jaw(y),mix(f.z,f.y,.5f-.5f*c)},colour(q*f.x,y)*.96f,q*80,y);});
  if(open>.01f)s.grid(40,8,LASH,rgb(0x1c0a0c),1,1,[&](float u,float v){float x=(2*u-1)*mw*.80f;Slit m=mouth(x);V a=spot(x,m.lo),b=spot(x,m.hi);return mix(a,b,v)-Z*(1.5f+6.5f*m.m);});
  for(float d:{-1.f,1.f}){eye(d);brow(d);ear(d);}
 }
 void eye(float d){
  V c=globe(d),dir=unit(skull.inverse(gaze)-c);dir=unit(V(clamp(dir.x,-.36f,.36f)-.045f*d,clamp(dir.y,-.24f,.45f),dir.z));
  Frame look=basis({},dir);
  if(blink<.985f)s.grid(64,34,EYE,[&](float u,float v){
    float x=d*(ex+ew*.995f*(2*u-1));Slit e=lids(x);float y=mix(e.lo-.5f,e.hi+.5f,v);V p(x,y,onGlobe(x,y)),n=unit(p-c),q=look.inverse(n);
    float r=sqrt(q.x*q.x+q.y*q.y);p+=n*(1.1f*S(.47f,.2f,r)*(q.z>0));
    float up=(e.hi-y),sh=S(.0f,4.6f,up)*.72f+.28f;sh*=.6f+.4f*S(0,.16f,min(u,1-u));
    return Point(p,V(sh,(2*u-1)*d,0),q.x/.445f,q.y/.445f);});
  for(int k:{0,1}){                                                                      // lid rim, wet below, dark lashes above
   auto rim=[&](float u){float x=d*(ex+ew*sn((u-.5f)*pi));Slit e=lids(x);float y=k?e.hi:e.lo;return V(x,y,onGlobe(x,y)+(k?1.5f:1.1f));};
   s.tube(46,8,k?LASH:LIPS,k?rgb(0x1d1213):rgb(0xb77468),rim,[&](float u){return (k?.25f+1.05f*powf(sn(pi*u),.6f)*(.75f+.45f*u):.18f+.42f*sn(pi*u));});
   if(k)for(int i=0;i<15;i++){float u=.3f+.68f*(i+.5f*noise(i,9))/15;V p=rim(u);float l=lashes*(2.2f+4.2f*u*u)*(.8f+.4f*noise(i,3));s.tube(5,4,LASH,rgb(0x1a1011),[&](float t){return p+V(d*(u-.25f)*l*t,(.75f*t*t-.35f*t)*l*(1-.9f*blink)-blink*l*.5f*t,l*t*.8f);},[&](float t){return .42f*(1-t)+.04f;});}
  }
  s.egg({d*(ex-ew*.96f),ey-1.6f-.5f*d-lookDown,onGlobe(d*(ex-ew*.96f),ey)+.3f},{1.9f,1.5f,1.4f},rgb(0xc27a6c),LIPS,10,8);
 }
 void brow(float d){
  auto mid=[&](float u,float v){float a=9.5f+47*u;return spot(d*a,browY(a)+v*browThick*(5.4f-3.4f*u)*(.75f+.25f*S(0,.12f,u)),1.2f);};
  for(int i=0;i<620;i++){
   float u=.97f*noise(i,31),v=randpm(i,32),l=.13f+.07f*noise(i,33);V a=mid(u,v),b=mid(min(1.04f,u+l*.5f),v*.75f+.22f),c=mid(min(1.1f,u+l),v*.3f+.18f);
   V col=mix(hair,grey,noise(i,35)<.1f?.4f:.12f*noise(i,36));
   s.tube(5,5,LASH,col*.72f,[&](float t){return mix(mix(a,b,t),mix(b,c,t),t)+Z*(1.7f*sn(pi*t)+.4f);},[&](float t){return (.34f+.24f*noise(i,37))*(1-t*t*.92f)*(1-.35f*u);});
  }
 }
 void ear(float d){
  V p(68.5f*d,-5,-12),n=unit(V(d,.05f,.42f)),e=unit(V(d*.62f,0,-1));
  s.grid(64,26,SKIN,[&](float u,float v){
   float a=tau*u,x=cs(a)*v,y=sn(a)*v,lobe=1-.26f*S(.1f,-1,y);
   float rim=g(v,.88f,.10f)*S(-1.0f,-.35f,y+.5f*x),fold=g(x-.18f+.25f*sq(y-.1f),0,.13f)*S(-.75f,-.35f,y)*S(.62f,.3f,y),arm=g(y-.42f-.35f*(x+.25f),0,.10f)*S(-.55f,-.2f,x)*S(.3f,.0f,x),bowl=g(x+.16f,0,.26f)*g(y+.16f,0,.30f);
   float z=7*rim+5.2f*fold+4*arm-7*bowl-7*S(.92f,1,v),deep=sat(bowl*1.2f+.5f*g(v,.70f,.09f)*S(-.3f,.2f,y+x)-.5f*fold);
   return Point(p+e*(x*14*lobe+3*y)+Y*(y*26)+n*(z+2.5f),mix(mix(skin,flush,.28f)*.80f,rgb(0x4a2a2c),.72f*deep),a*14,v*30);},true);
  s.egg(p+n*4.5f-e*12.5f-Y*4,{4.2f,7.5f,4.5f},mix(skin,flush,.2f)*.86f,SKIN,14,10);
 }
};
