// Night desk: one lamp, a person without a face, and things made well enough to stand close.
// Frames 0-47 the clock and the shadow, 48-95 from behind, 96-143 the page. Take the parts, make another room.
// Lamp, lens and light handling: library style 568 (MIT, see LICENSE.txt). Story, room and things: ours.
#include "nest.hpp"
#include "tex.hpp"
enum { PAPER=30,WALL,DIAL,WOOL,SKIN,SCALP,LACQ,GOLD,CERAM,BOOK,LEAF,PANE,BALL,INKY,TIN };
int shot=0;
const V warm(1,.50f,.185f),night(.016f,.024f,.046f);
float tex(const char*const*r,int w,int h,float u,float v){
 u=clip(u*w-.5f,0,w-1.01f);v=clip(v*h-.5f,0,h-1.01f);int i=u,j=v;u-=i;v-=j;
 auto g=[&](int x,int y){return (r[y][x]-'A')/15.f;};
 return mix(mix(g(i,j),g(i+1,j),u),mix(g(i,j+1),g(i+1,j+1),u),v);
}
// ---------- the shadow on the wall: an outline kept as distances ----------
struct Outline{
 static constexpr int N=640;float x0=-3,y0=-5,size=9;vector<float> d;
 static float cap(V p,V a,V b,float r,float e){V q=b-a;p=p-a;float t=sat(dot(p,q)/max(1e-6f,norm2(q)));return length(p-q*t)-mix(r,e,t);}
 Outline():d(N*N){
  const float K=2.45f;const V O(.52f,-1.35f,0);const float A=.20f;
  auto put=[&](float x,float y,bool head){if(head){float X=x-.1f,Y=y;x=.1f+X*cos(A)-Y*sin(A);y=X*sin(A)+Y*cos(A);}return O+V(x,y,0)*K;};
  // profile looking left, chin to crown to nape, then a bent back
  float h[][2]={{-.115f,-.13f},{-.20f,-.055f},{-.31f,-.035f},{-.385f,-.008f},{-.418f,.035f},{-.412f,.085f},{-.388f,.118f},{-.418f,.150f},{-.421f,.172f},{-.402f,.186f},{-.432f,.206f},{-.434f,.226f},{-.412f,.250f},
   {-.452f,.262f},{-.523f,.278f},{-.532f,.300f},{-.500f,.350f},{-.462f,.415f},{-.432f,.462f},{-.436f,.492f},{-.458f,.535f},{-.462f,.60f},{-.443f,.68f},{-.40f,.755f},
   {-.415f,.83f},{-.34f,.93f},{-.20f,1.01f},{-.02f,1.045f},{.16f,1.02f},{.31f,.945f},{.41f,.82f},{.455f,.66f},{.45f,.50f},{.415f,.35f},{.365f,.22f},{.325f,.10f}};
  float b[][2]={{.36f,-.06f},{.50f,-.20f},{.78f,-.40f},{1.02f,-.75f},{1.16f,-1.25f},{1.2f,-2.2f},{-.30f,-2.2f},{-.36f,-1.5f},{-.42f,-1.05f},{-.38f,-.70f},{-.26f,-.44f},{-.215f,-.34f},{-.13f,-.30f}};
  vector<V> c,p;for(auto&q:h)c.push_back(put(q[0],q[1],true));for(auto&q:b)c.push_back(put(q[0],q[1],false));
  int n=c.size();for(int i=0;i<n;i++)for(int k=0;k<8;k++){float t=k/8.f;V a=c[(i+n-1)%n],e=c[i],f=c[(i+1)%n],g=c[(i+2)%n];
   p.push_back(e+(((f-a)+((a*2-e*5+f*4-g)+((e-f)*3+g-a)*t)*t)*(t*.5f)));}
  struct C{V a,b;float r,e;};vector<C> cs;
  RNG R{77};
  for(int i=0;i<34;i++){float a=mix(2.5f,-.45f,(i+.9f*R.r())/34),l=R.span(.05f,.125f)*(a<.3f?.6f:1.f),bend=R.span(-1.9f,-.9f);V q(-.02f+.41f*cos(a),.60f+.40f*sin(a),0);float th=a-.25f+.5f*R.s();
   for(int k=0;k<7;k++){V e=q+V(cos(th),sin(th),0)*(l/7);cs.push_back({put(q.x,q.y,true),put(e.x,e.y,true),mix(.034f,.002f,k/7.f)*K,mix(.034f,.002f,(k+1)/7.f)*K});q=e;th+=bend/7;}}
  for(int i=0;i<40;i++){float t=i/39.f,a=mix(2.55f,-.35f,t);V m(-.02f+.43f*cos(a),.60f+.415f*sin(a),0),dir(cos(a+.5f*R.s()+.35f),sin(a+.5f*R.s()+.35f),0);
   float l=R.span(.03f,.075f);V e=m+dir*l;cs.push_back({put(m.x,m.y,true),put(e.x,e.y,true),.030f*K,.002f*K});}
  auto add=[&](float x,float y,float X,float Y,float r,float e){cs.push_back({put(x,y,false),put(X,Y,false),r*K,e*K});};
  // glasses: one lens on edge and its bridge
  cs.push_back({put(-.525f,.375f,true),put(-.508f,.505f,true),.010f*K,.010f*K});cs.push_back({put(-.508f,.49f,true),put(-.42f,.485f,true),.007f*K,.007f*K});
  cs.push_back({put(-.17f,-.335f,false),put(.31f,-.115f,false),.060f*K,.066f*K});
  // forearm, cuff, hand closed round a pen held before the lips
  add(-.98f,-1.75f,-.99f,-.92f,.175f,.135f);add(-1.02f,-.92f,-.965f,-.90f,.15f,.15f);add(-.985f,-.86f,-.955f,-.60f,.088f,.092f);
  add(-.985f,-.55f,-.90f,-.42f,.115f,.098f);
  add(-1.065f,-.52f,-1.045f,-.40f,.040f,.036f);add(-1.05f,-.41f,-.975f,-.325f,.038f,.033f);add(-1.0f,-.35f,-.90f,-.30f,.036f,.030f);
  add(-.875f,-.47f,-.835f,-.345f,.046f,.034f);add(-.835f,-.345f,-.865f,-.285f,.034f,.028f);
  add(-1.07f,-.63f,-.80f,-.075f,.017f,.017f);add(-.80f,-.075f,-.785f,-.045f,.012f,.006f);
  int m=p.size();
  for(int j=0;j<N;j++)for(int i=0;i<N;i++){
   V q(x0+size*(i+.5f)/N,y0+size*(j+.5f)/N,0);float best=1e9f;bool in=false;
   for(int k=0,l=m-1;k<m;l=k++){V a=p[k],b=p[l],e=b-a,w=q-a;float t=sat(dot(w,e)/max(1e-9f,norm2(e)));best=min(best,norm2(w-e*t));
    if((a.y>q.y)!=(b.y>q.y)&&q.x<(b.x-a.x)*(q.y-a.y)/(b.y-a.y)+a.x)in=!in;}
   float s=sqrt(best)*(in?-1:1);for(auto&c:cs)s=min(s,cap(q,c.a,c.b,c.r,c.e));
   d[j*N+i]=s;
  }
 }
 float at(float x,float y)const{x=clip((x-x0)/size*N-.5f,0,N-1.01f);y=clip((y-y0)/size*N-.5f,0,N-1.01f);int i=x,j=y;x-=i;y-=j;const float*q=&d[j*N+i];return mix(mix(q[0],q[1],x),mix(q[N],q[N+1],x),y);}
};
const Outline*ghost=nullptr;
// ---------- how each thing answers the lamp ----------
V tone(Stage&S,int k,V p,V N,V E,Film a){
 if(a.tag==COIL)return V(11.87f,6.34f,1.9f);
 if(a.tag==PANE){float g=sat(a.s.y);V c=mix(V(.030f,.052f,.105f),V(.010f,.018f,.045f),g);float st=a.s.z;c=c*(1+.25f*fbm(a.s.x*3,a.s.y*4,4))+0*st;
  float x=a.s.x*9,roof=.21f+.10f*randf(int(floorf(x*.55f))+3)+.07f*max(0.f,1-abs(frac(x*.55f)-.5f)*3.2f)*randf(int(floorf(x*.55f))+40);
  float y=1-a.s.y;c=mix(c,V(.006f,.009f,.020f),ss(.0f,.006f,roof-(1-y)));
  float wx=(a.s.x-.735f)/.022f,wy=((1-y)-.135f)/.020f;if(abs(wx)<1&&abs(wy)<1&&abs(wx)>.10f)c=V(.62f,.27f,.075f);
  return c;}
 V c=a.c;float shiny=.03f,rough=16,thru=0,wrap=0;
 V V0=lamp-p,L=unit(V0);
 if(a.tag==OAK){
  float plank=floorf(p.z/.559f+20),x=p.x+plank*3.7f;
  float g=fbm3(V(x*1.1f,p.y*6,p.z*9),5),ring=sin(26*(p.z+.10f*fbm(x*.55f,p.z*1.7f+plank,3))+7*g);
  c*=.62f+.12f*ring+.30f*g+.10f*noise(x*2.2f,p.z*85);c*=mix(.8f,1.1f,randf(int(plank)+5));
  float worn=ss(.25f,.6f,fbm(p.x*.9f+3,p.z*.9f,4));c=mix(c,c*1.35f,worn);
  N=unit(N+V(.03f*noise(x*3,p.z*90),0,.10f*noise(x*2.2f,p.z*85)));
  shiny=.10f+.10f*worn;rough=26;
 }
 if(a.tag==WALL){
  float s=fbm(p.x*.7f+9,p.y*.7f,5),f=fbm(p.x*7,p.y*7,4),st=ss(-.2f,.2f,sin(p.x*TAU/.46f));
  c*=.86f+.12f*s+.05f*f;c=mix(c,c*V(.80f,.83f,.80f),st*.55f);
  float cr=abs(fbm(p.x*.8f+31,p.y*.45f,6));c*=1-.16f*ss(.018f,.0f,cr)*ss(.1f,.4f,noise(p.x*.5f,p.y*.4f+7));
  float e=.01f;V n(fbm(p.x*5+e*5,p.y*5,4)-fbm(p.x*5,p.y*5,4),fbm(p.x*5,p.y*5+e*5,4)-fbm(p.x*5,p.y*5,4),0);N=unit(N-n*.9f);
  shiny=.012f;
 }
 if(a.tag==PAPER){
  float t=1;int kind=int(a.s.z+.5f);
  if(kind==1)t=tex(pagetx_rows,pagetx_w,pagetx_h,a.s.x,a.s.y);
  c*=.95f+.035f*fbm(p.x*6,p.z*6+p.y*6,4)+.03f*noise(p.x*60,p.z*60+p.y*60);
  c=mix(V(.012f,.014f,.040f),c,t);
  if(kind==1&&shot==2){float r=len(a.s.x-.86f,(a.s.y-.80f)*1.415f);float q=.105f+.004f*noise(20*atan2f(a.s.y-.8f,a.s.x-.86f),3);
   float ring=gauss((r-q)/.0045f)*(.55f+.45f*noise(3*atan2f(a.s.y-.8f,a.s.x-.86f)+4,1))+.10f*ss(q,q-.02f,r);c*=mix(V(1),V(.62f,.44f,.28f),sat(ring));}
  thru=.30f;N=unit(N+.05f*V(noise(p.x*40,p.z*40),0,noise(p.x*40+9,p.z*40)));
 }
 if(a.tag==BALL){thru=.42f;c*=.93f+.07f*fbm3(p*6,3);wrap=.1f;}
 if(a.tag==DIAL){float t=tex(clocktx_rows,clocktx_w,clocktx_h,a.s.x,a.s.y);c*=.92f+.08f*fbm(p.x*3,p.y*3,4);c=mix(V(.02f,.016f,.012f),c,t);shiny=.02f;}
 if(a.tag==WOOL){
  float u=a.s.x,v=a.s.y;float cu=frac(u)-.5f,ch=sin(TAU*(v+abs(cu)*1.1f));
  c*=.62f+.38f*(.5f+.5f*ch)*(1-1.5f*sq(cu));c*=.86f+.25f*fbm3(p*9,3);
  N=unit(N+S.eye.u*(cu*1.2f)+Y*(.35f*cos(TAU*(v+abs(cu)*1.1f))));wrap=.22f;shiny=.0f;
 }
 if(a.tag==SKIN){wrap=.12f;thru=a.s.x>1?.55f:0;shiny=.06f;rough=12;c*=.93f+.1f*noise3(p*30);}
 if(a.tag==SCALP){shiny=.05f;rough=8;}
 if(a.tag==BRASS||a.tag==STEM||a.tag==GOLD){c*=.72f+.2f*noise3(p*37);shiny=1.3f;rough=42;}
 if(a.tag==GRAPHITE||a.tag==TIN){shiny=.7f;rough=34;}
 if(a.tag==LACQ){shiny=2.0f;rough=90;}
 if(a.tag==CERAM){shiny=.9f;rough=60;c*=.95f+.05f*fbm3(p*8,3);}
 if(a.tag==BOOK){shiny=.12f;rough=14;c*=.82f+.25f*fbm3(p*V(5,30,5),4);}
 if(a.tag==LEAF){c*=.70f+.30f*(.5f+.5f*sin(p.y*330+2*noise(p.x*9,p.z*9)));}
 float D=norm2(V0),fall=(shot==0?6.8f/(1.0f+D*.42f):shot==1?2.3f/(.30f+D*(a.tag==WALL||a.tag==DIAL||a.tag==PAPER?.40f:.60f)):7.4f/(.8f+D*.55f));
 float v=S.shade(p,N,shot==2?.10f:.075f,k*7+13);
 if(shot==0&&(a.tag==WALL||a.tag==PAPER||a.tag==DIAL||a.tag==BRASS)){
  float s=ghost->at(p.x,p.y);float soft=.030f+.045f*ss(1.0f,-4.0f,p.y);v*=ss(-soft,soft,s+.010f*noise(p.x*3,p.y*3));}
 float nl=dot(L,N),n=sat((nl+wrap)/(1+wrap)),glint=sat(dot(reflect(-E,N),L));
 float ao=1-.80f*S.occlusion(k,N,.34f);
 V bounce=warm*V(.050f,.045f,.05f)/(.6f+.35f*D)*(.6f+.5f*sat(-N.y))+night*(.55f+.45f*N.y);
 if(shot==1)bounce=bounce*1.5f+warm*.020f*sat(N.z)+night*.5f*sat(N.x*.6f+N.z*.5f);
 V o=c*(warm*(v*n*fall)+bounce);
 if(thru>0)o+=c*(a.tag==SKIN?V(1.f,.24f,.08f):V(1.f,.40f,.12f))*(thru*sat(-nl*.9f+.12f)*fall*(a.tag==SKIN?1.f:.55f+.45f*v));
 o+=warm*(shiny*pow(glint,rough)*fall*v);
 if(shiny>.6f){V R=reflect(-E,N);o+=warm*.05f*ss(.2f,.9f,R.y)+night*.8f*ss(.0f,-.6f,R.x);}
 return o*ao;
}
void glass(Stage&S){
 V C=lamp+Y*.048f;float r=.481f;
 for(int j=0;j<S.h;j++)for(int i=0;i<S.w;i++){
  V o=S.eye.p-C,dir=unit(S.eye.ray(i+.5f,j+.5f));float b=dot(o,dir),disc=b*b-dot(o,o)+r*r;if(disc<0)continue;
  float d=-b-sqrt(disc);int k=i+j*S.w;if(S.z[k]<d*dot(dir,S.eye.n))continue;
  V n=unit(o+dir*d),R=reflect(dir,n);float fog=pow(sat(1+dot(n,dir)),2.1f);
  S.image.px[k]+=V(.97f,.62f,.30f)*(.50f*fog+.23f*peak(R.x,-.91f,.064f)*peak(R.y,.034f,.23f)+.14f*peak(R.x,.73f,.086f)*peak(R.y,.442f,.27f)+.34f*peak(n.y,.77f,.022f)*peak(n.x,.35f,.14f)+.02f);
 }
}
void glow(Stage&S,float big){
 V l=S.eye.scan(lamp);
 for(int j=0;j<S.h;++j)for(int i=0;i<S.w;++i){float r2=(sq(i-l.x)+sq(j-l.y))/sq(S.eye.f/l.z);
  S.image(i,j)+=warm*(.30f/(1+16*r2)+big/(1+1.21f*r2));}
}
// ---------- things ----------
void desk(Stage&S,float front,float back){
 S.cast=false;V c=col(0x7a4526);
 for(float z=back;z<front-.01f;z+=.559f)S.mesh(1,1,[&](float u,float v){V p(mix(-9.f,9.f,u),0,mix(z,min(front,z+.555f),v));return Point{p,c,p,OAK};});
 S.mesh(1,1,[&](float u,float v){V p(mix(-9.f,9.f,u),-.22f*v,front);return Point{p,c*.8f,p,OAK};});
 S.cast=true;
}
void wall(Stage&S,float z){S.cast=false;S.mesh(1,1,[&](float u,float v){V p(mix(-12.f,12.f,u),mix(-9.f,12.f,v),z);return Point{p,V(.52f,.44f,.33f),p,WALL};});S.cast=true;}
// a sheet pressed into a ball: flat facets, sharp folds, open pockets
void ball(Stage&S,V at,float r,int seed){
 RNG R{(unsigned)seed};vector<std::pair<V,float>> pl;for(int i=0;i<34;i++){V n=unit(R.v());pl.push_back({n,R.span(.72f,1.0f)});}
 vector<std::pair<V,float>> cut;for(int i=0;i<30;i++)cut.push_back({unit(R.v()),R.s()*.55f});
 V sh=R.v()*9;
 S.mesh(420,260,[&](float u,float v){
  float a=u*TAU,b=(v-.5f)*PI;V n(cos(a)*cos(b),sin(b),sin(a)*cos(b));
  V q=n+V(noise3(n*2.1f+sh),noise3(n*2.1f+sh*2),noise3(n*2.1f+sh*3))*.16f;
  float d=1.15f;for(auto&[m,k]:pl){float t=dot(q,m);if(t>.05f)d=min(d,k/t);}
  for(auto&[m,k]:cut){float t=dot(q,m)-k;d-=.10f*max(0.f,1-abs(t)/.13f)*ss(-.1f,.35f,noise3(n*1.5f+m*5));}
  float f=noise3(q*5.5f+sh);d-=.07f*abs(f);
  V p=n*(d*r);p.y=max(p.y,-r*.78f);return Point{at+Y*(r*.78f)+p,V(.80f,.74f,.63f),0,BALL};});
}
template<class F>void lathe(Stage&S,V o,Axes ax,F prof,V c,int tag,int U=72,int J=60){
 S.mesh(U,J,[&](float u,float v){V q=prof(v);float a=u*TAU;return Point{o+ax(V(q.x*cos(a),q.y,q.x*sin(a))),c,q,tag};});
}
void clock(Stage&S,V o,float r){
 V wood=col(0x4a2412);
 S.mesh(120,24,[&](float u,float v){float a=u*TAU,b=v*PI;float R=r*(1.10f-.10f*cos(b));return Point{o+V(R*sin(a),R*cos(a),.02f+r*.17f*sin(b)),wood,0,BOOK};});
 S.pipe(120,8,[&](float u){return Point{o+V(sin(u*TAU)*r*1.0f,cos(u*TAU)*r*1.0f,r*.08f),brass,r*.022f,BRASS};});
 S.mesh(96,4,[&](float u,float v){float X=sin(u*TAU)*v*1.01f,Yy=cos(u*TAU)*v*1.01f;return Point{o+V(X*r,Yy*r,r*.05f),V(.80f,.73f,.58f),V(.5f+X*.5f,.5f-Yy*.5f,0),DIAL};});
 auto hand=[&](float deg,float l,float w){float a=deg*PI/180;V d(sin(a),cos(a),0),n(cos(a),-sin(a),0);float z=r*.085f;
  S.mesh(12,140,[&](float u,float v){float k=w*(1-.55f*v)*(1+.9f*gauss((v-.70f)/.07f));k*=1-ss(.90f,1.f,v)*.9f;return Point{o+d*(r*(-.16f+(l+.16f)*v))+n*(k*r*(u-.5f)*2)+Z*z,V(.012f,.010f,.010f),0,TIN};});};
 hand(HOUR_AT,.46f,.040f);hand(MINUTE_AT,.72f,.026f);
 S.oval(o+Z*(r*.14f),V(r*.05f,r*.05f,r*.03f),brass,BRASS);
}
void note(Stage&S,V o,float w,float h,float rot,float vv,int kind){
 S.mesh(20,26,[&](float u,float v){float c=.10f*sq(v)*v+.05f*sq(2*u-1)*v;V q((u-.5f)*w,(.5f-v)*h,0);V p(q.x*cos(rot)-q.y*sin(rot),q.x*sin(rot)+q.y*cos(rot),.012f+c*h);
  return Point{o+p,V(.78f,.71f,.58f),V(.04f+u*.88f,vv+v*.88f*(1300.f/1840)*h/w,kind),PAPER};});
 S.oval(o+V(-.45f*h*-sin(rot)*1.f,.44f*h*cos(rot),.05f),V(.038f,.038f,.022f),brass,BOOK,{},24);
}
void books(Stage&S,V o,int n,int seed){
 RNG R{(unsigned)seed};float y=0;V cs[]={col(0x35503f),col(0x6b2a20),col(0x2b3650),col(0x7c5a2c),col(0x40302a)};
 for(int i=0;i<n;i++){float t=R.span(.11f,.21f),w=R.span(.50f,.62f),d=R.span(.36f,.46f),a=R.s()*.20f;V q=o+Y*y+V(R.s()*.06f,0,R.s()*.05f);
  auto P=[&](float x,float yy,float z){return q+V(x*cos(a)-z*sin(a),yy,x*sin(a)+z*cos(a));};V c=cs[(i+seed)%5];
  auto slab=[&](float x0,float x1,float y0,float y1,float z0,float z1,V c,int tag){
   auto f=[&](V a,V b,V cc,V d){S.face({P(a.x,a.y,a.z),c,0,tag},{P(b.x,b.y,b.z),c,0,tag},{P(cc.x,cc.y,cc.z),c,0,tag},{P(d.x,d.y,d.z),c,0,tag});};
   f({x0,y1,z0},{x1,y1,z0},{x1,y1,z1},{x0,y1,z1});f({x0,y0,z1},{x1,y0,z1},{x1,y1,z1},{x0,y1,z1});f({x0,y0,z0},{x0,y0,z1},{x0,y1,z1},{x0,y1,z0});f({x1,y0,z0},{x1,y0,z1},{x1,y1,z1},{x1,y1,z0});f({x0,y0,z0},{x1,y0,z0},{x1,y1,z0},{x0,y1,z0});};
  slab(-w,w,0,.028f,-d,d,c,BOOK);slab(-w,w,t-.028f,t,-d,d,c,BOOK);slab(-w+.05f,w-.05f,.028f,t-.028f,-d+.05f,d-.05f,V(.62f,.54f,.40f),LEAF);
  S.mesh(12,10,[&](float u,float v){float b=(v-.5f)*PI;return Point{P(mix(-w,w,u),t*.5f+t*.5f*sin(b),d-.05f+.09f*cos(b)),c,0,BOOK};});
  y+=t+.004f;}
}
void mug(Stage&S,V o,float k,V c){
 lathe(S,o,{},[&](float t){if(t<.08f)return V(t/.08f*.30f,.0f,0)*k;if(t<.5f)return V(.30f+.03f*sin((t-.08f)/.42f*PI*.5f),(t-.08f)/.42f*.72f,0)*k;if(t<.56f){float a=(t-.5f)/.06f*PI;return V(.312f+.018f*cos(a),.72f+.018f*sin(a),0)*k;}return V(.294f,mix(.72f,.08f,(t-.56f)/.44f),0)*k;},c,CERAM,80,90);
 S.mesh(40,2,[&](float u,float v){float a=u*TAU;return Point{o+V(cos(a)*.296f*v,.50f,sin(a)*.296f*v)*k,V(.022f,.009f,.004f),0,LACQ};});
 S.pipe(30,14,[&](float u){float a=mix(-1.25f,1.25f,u);return Point{o+V(.31f+.21f*cos(a),.38f+.21f*sin(a),0)*k,c,.042f*k,CERAM};});
}
// ---------- the writer from behind ----------
struct Writer{
 V H=V(-.30f,2.33f,1.50f);Axes A=Axes{}.turn(X,-.30f).turn(Z,.10f);V R=V(.405f,.50f,.475f);
 void body(Stage&S){
  V wool=col(0x54606b);V skin=col(0xb9805c);
  S.oval(H,R,V(.030f,.016f,.009f),SCALP,A,80);
  S.pipe(20,40,[&](float u){return Point{mix(H+A(V(0,-.22f,.10f)),V(-.24f,1.42f,1.70f),u),skin,.225f+.012f*cos(u*7)+.01f*u,SKIN};});
  for(float s:{-1.f,1.f}){Axes E=A.turn(A.y,s*.45f);V c=H+A(V(s*.425f,-.07f,.02f));
   S.mesh(36,18,[&](float u,float v){float a=u*TAU;float r=v;V q(0,(.135f+.02f*sin(a))*r*sin(a),.085f*r*cos(a));q.x=s*(.035f*sq(r)+.022f*gauss((r-.86f)/.16f));return Point{c+E(q),skin,V(1.25f,0,0),SKIN};});}
  // jumper: rings from the neck to below the desk
  float y[][4]={{1.60f,.27f,.24f,1.68f},{1.52f,.33f,.29f,1.69f},{1.44f,.50f,.33f,1.66f},{1.33f,.74f,.37f,1.62f},{1.18f,.94f,.42f,1.58f},{.98f,.98f,.47f,1.56f},{.6f,.92f,.50f,1.58f},{0,.84f,.50f,1.62f},{-1,.82f,.50f,1.7f},{-2.4f,.92f,.52f,1.7f}};
  auto ring=[&](float t,int k){float q=t*9;int i=min(8,int(q));float f=q-i;auto g=[&](int j){return y[std::clamp(j,0,9)][k];};float a=g(i-1),b=g(i),c=g(i+1),d=g(i+2);return b+.5f*((c-a)+((2*a-5*b+4*c-d)+(3*(b-c)+d-a)*f)*f)*f;};
  S.mesh(180,150,[&](float u,float v){float a=u*TAU;float Yy=ring(v,0),w=ring(v,1),d=ring(v,2);
   float fold=.022f*sin(a*5+Yy*4)*ss(1.3f,.6f,Yy)+.03f*fbm(a*1.5f,Yy*1.4f,3);
   return Point{V(-.24f+spow(cos(a),.86f)*(w+fold),Yy,ring(v,3)+spow(sin(a),.9f)*(d+fold)),wool,V(u*64,Yy*13,0),WOOL};});
  S.pipe(60,14,[&](float u){float a=u*TAU;return Point{V(-.24f+.285f*cos(a),1.60f-.05f*sin(a),1.68f+.26f*sin(a)),wool,.062f,WOOL};});
  V oak=col(0x6b3a1c);float cz=2.28f;
  auto back=[&](float t){return V(-.24f+1.02f*(2*t-1),.60f+.10f*sin(PI*t),cz+.16f*sin(PI*t));};
  for(float k:{0.f,1.f})S.pipe(40,20,[&](float u){return Point{mix(back(k)+Y*.10f,V(-.24f+(k*2-1)*.92f,-2.6f,cz-.1f),u),oak,.052f+.012f*sin(u*40)*ss(.1f,.2f,u)*ss(.6f,.5f,u),BOOK};});
  S.mesh(60,24,[&](float u,float v){float a=v*TAU;V p=back(u);return Point{p+V(0,.115f*sin(a),.036f*cos(a)),oak,0,BOOK};});
  for(int i=1;i<7;i++)S.pipe(24,14,[&](float u){float t=i/7.f;V a=back(t);return Point{mix(a,V(a.x*.94f,-2.4f,cz+.05f),u),oak,.027f+.012f*gauss((u-.3f)/.12f),BOOK};});
  for(float s:{-1.f,1.f})S.pipe(60,40,[&](float u){
   V p=bez(V(-.24f+s*.55f,1.10f,1.58f),V(-.24f+s*1.12f,1.18f,1.62f),V(-.24f+s*1.50f,.02f,1.30f),V(-.24f+s*.62f,.19f,.42f),u);
   return Point{p,wool,(.20f+.085f*ss(0,.28f,u))*(1-.36f*ss(.45f,1,u))+.012f*sin(u*31)*ss(.3f,.6f,u),WOOL};});
 }
 void hairs(Stage&S){
  RNG Q{909};V crown=unit(V(.12f,.80f,.55f));
  auto lit=[&](V p,V T,V N,V base,float g){V L=unit(lamp-p),E=unit(S.eye.p-p);float v=S.shade(p,N,.05f,Q.state);
   float tl=dot(T,L),s=sqrt(max(0.f,1-tl*tl)),fw=pow(sat(-dot(L,E)*.5f+.5f),3.f),D=norm2(lamp-p);
   float edge=ss(-.45f,.35f,dot(N,L)),gr=ss(.62f,.10f,abs(dot(N,E)));return (base*warm*(s*1.6f*edge)+V(1,.42f,.13f)*(1.1f*g*fw*pow(s,3.f)*edge*(.10f+gr)))*(v*2.3f/(.26f+D*.55f))+base*(night*5.f+warm*.10f);};
  for(int i=0;i<52000;i++){
   float y=1-2*(i+.5f)/52000,r=sqrt(1-y*y),a=i*2.39996323f;V n(r*cos(a),y,r*sin(a));
   if(n.z<-.15f&&n.y<.15f)continue;if(n.y<-.76f+.12f*noise(n.x*9,2)+.10f*sq(n.x))continue;
   if(abs(n.x)>.86f&&n.y<.05f&&n.z<.35f)continue;
   V flow=n-crown;flow=unit(flow-n*dot(flow,n)+V(.35f*noise3(n*3.1f),.0f,.35f*noise3(n*3.1f+V(7,3,1))));
   int cl=int(noise3(n*7)*40);V tuft=V(randf(cl*3+1)-.5f,randf(cl*3+2)-.5f,randf(cl*3+5)-.5f);
   float l=Q.span(.12f,.23f)*(n.y<-.25f?.40f:1.f)*(1+.5f*ss(.3f,.9f,n.y)),stand=Q.span(.12f,.50f)+.22f*max(0.f,noise3(n*4+V(2,9,4)));if(Q.r()<.02f){stand+=.55f;l*=1.25f;}
   V p=H+A(n*R),d=A(unit(flow+n*stand+tuft*.45f));V N=A(n);V base=mix(V(.030f,.015f,.008f),V(.075f,.038f,.018f),Q.r());float g=Q.span(.5f,1.3f);
   for(int k=0;k<5;k++){V q=p+d*(l/5);S.hair(p,q,mix(.0032f,.0012f,k/5.f),lit(q,d,N,base,g),.92f,true);p=q;d=unit(d-A(n)*(.16f)-Y*.13f+Q.v()*.10f);}
  }
 }
 void fuzz(Stage&S){
  RNG Q{4411};
  int n=S.w*S.h;vector<int> ks;for(int i=0;i<90000;i++){int k=min(n-1,int(Q.r()*n));if(S.hit[k].tag==WOOL&&k/S.w<S.h*.79f)ks.push_back(k);}
  for(int k:ks){V dir=S.eye.ray(k%S.w+.5f,k/S.w+.5f),p=S.eye.p+dir*S.z[k],N=unit(S.hit[k].n);if(dot(N,dir)>0)N=-N;V d=unit(N+Q.v()*.9f);
   V L=unit(lamp-p);float v=S.shade(p+N*.03f,N,.06f,k);float edge=pow(1-abs(dot(N,unit(dir))),2.f);
   V c=warm*(v*1.1f/(.26f+norm2(lamp-p)*.62f)*(.15f+edge));V q=p+d*Q.span(.02f,.05f);S.hair(p,q,.0016f,c,.5f,false,true);}
 }
};
void draw(int w,int h,int f){
 shot=f/48;Stage S(w,h,2);auto sky=[&](V){return V(.003f,.004f,.008f);};
 if(shot==0){
  static Outline g;ghost=&g;lamp=V(1.0f,-1.6f,4.4f);
  S.aim(V(-.12f,.05f,9.f),V(-.02f,.02f,0),4.75f);S.lightAll(lamp,1600);
  wall(S,0);clock(S,V(-1.02f,2.05f,0),.88f);
  note(S,V(1.42f,2.72f,0),.82f,.62f,-.07f,.06f,1);note(S,V(.86f,3.34f,0),.66f,.50f,.10f,.06f,1);
  S.resolve([&](int k,V p,V N,V E,Film a){return tone(S,k,p,N,E,a);},sky);
  S.print(9.f,5,3,.06f,.014f,.95f,1.0f).write();return;
 }
 if(shot==1){
  lamp=V(1.12f,1.201f,.10f);
  S.aim(V(.42f,2.75f,9.4f),V(.10f,2.30f,0),4.75f);S.lightAll(lamp,1600);
  desk(S,1.02f,-1.7f);wall(S,-1.7f);
  clock(S,V(-1.18f,4.80f,-1.7f),.62f);
  // window: cold night, the only other colour
  float X0=.72f,X1=2.75f,Y0=3.25f,Y1=6.6f,z=-1.7f;S.cast=false;
  S.mesh(1,1,[&](float u,float v){return Point{V(mix(X0,X1,u),mix(Y0,Y1,v),z+.012f),0,V(u,v,0),PANE};});S.cast=true;
  V fr=col(0x6d6250);auto bar=[&](V a,V b){V c=(a+b)*.5f,e=(b-a)*.5f;for(int i=0;i<5;i++){V n=i==0?X:i==1?-X:i==2?Y:i==3?-Y:Z;V u=i<2?Y*e.y:X*e.x,v=i<4?Z*e.z:Y*e.y;V o=c+n*e;S.face({o-u-v,fr,0,BOOK},{o+u-v,fr,0,BOOK},{o+u+v,fr,0,BOOK},{o-u+v,fr,0,BOOK});}};
  bar(V(X0-.12f,Y0,z),V(X0,Y1,z+.14f));bar(V(X1,Y0,z),V(X1+.12f,Y1,z+.14f));bar(V(X0-.2f,Y0-.12f,z),V(X1+.2f,Y0,z+.30f));
  bar(V((X0+X1)*.5f-.04f,Y0,z),V((X0+X1)*.5f+.04f,Y1,z+.09f));bar(V(X0,4.86f,z),V(X1,4.94f,z+.09f));
  note(S,V(-.10f,4.05f,-1.7f),.52f,.40f,.06f,.06f,1);note(S,V(-.62f,3.62f,-1.7f),.46f,.36f,-.09f,.06f,1);
  tidelamp(S);S.cast=true;
  books(S,V(-1.95f,0,-.95f),9,3);books(S,V(2.12f,0,-1.05f),4,8);
  ball(S,V(1.72f,0,.72f),.20f,5);ball(S,V(2.12f,0,.25f),.17f,9);ball(S,V(.62f,0,-.95f),.18f,21);
  S.mesh(20,20,[&](float u,float v){V p(mix(.62f,1.42f,u),.012f+.02f*sq(u)*v,mix(.55f,.98f,v)+.12f*u);return Point{p,V(.80f,.74f,.62f),V(0),PAPER};});
  Writer W;W.body(S);
  S.resolve([&](int k,V p,V N,V E,Film a){return tone(S,k,p,N,E,a);},sky);
  W.fuzz(S);W.hairs(S);glass(S);glow(S,.030f);
  S.print(8.0f,9,5,.085f,.012f,1.05f,1.05f).write();return;
 }
 // the page
 lamp=V(-2.5f,2.3f,-2.7f);
 S.aim(V(.62f,5.8f,3.9f),V(.10f,0,.10f),3.15f);S.lightAll(lamp,1800);
 desk(S,6,-6);
 auto sheet=[&](V o,float rot,float lift,int kind){S.mesh(60,80,[&](float u,float v){float x=(u-.5f)*3.0f,zz=(v-.5f)*4.25f;
   float y=o.y+lift*(.16f*pow(sat(u*.75f+v*.55f-.62f),2.f)*3+.05f*pow(sat(1-u-v*.5f),2.f))+.012f*fbm(u*2+o.x,v*3,3)+.012f;
   return Point{V(o.x+x*cos(rot)-zz*sin(rot),y,o.z+x*sin(rot)+zz*cos(rot)),V(.82f,.77f,.66f),V(u,v,kind),PAPER};});};
 sheet(V(.24f,0,.05f),-.13f,.2f,0);sheet(V(-.10f,.02f,-.02f),.05f,.2f,0);sheet(V(0,.045f,0),-.035f,1,1);
 ball(S,V(-1.35f,.02f,-2.35f),.50f,5);ball(S,V(1.62f,0,-2.15f),.40f,31);
 // fountain pen, laid down where the sentence stopped
 {
  float u=LAST_U,v=LAST_V,rot=-.035f,x=(u-.5f)*3.0f,zz=(v-.5f)*4.25f;V tip(x*cos(rot)-zz*sin(rot),.085f,x*sin(rot)+zz*cos(rot));
  V d=unit(V(.40f,.045f,.92f));Axes P;P.y=d;P.x=unit(cross(Y,d));P.z=cross(P.x,P.y);
  auto prof=[&](vector<V> q){return [q](float t){float k=t*(q.size()-1);int i=min(int(k),int(q.size())-2);return mix(q[i],q[i+1],soft(k-i)*.4f+(k-i)*.6f);};};
  V o=tip;V blk(.010f,.010f,.014f);
  // nib: a curved leaf with a slit and a breather hole
  S.mesh(30,50,[&](float a,float b){float wd=.082f*pow(b,.62f)*(b>.72f?mix(1.f,.86f,(b-.72f)/.28f):1.f)+.004f;float s=(a-.5f)*2;float hgt=.055f*(1-sq(s))*ss(0,.5f,b)+.004f;
   bool slit=abs(s)*wd<.0035f&&b<.55f;bool hole=len(s*wd,(b-.56f)*.42f)<.013f;
   return Point{o+P.x*(s*wd)+d*(b*.42f)+P.z*(-hgt),(slit||hole)?V(.01f):col(0xd9a441),0,(slit||hole)?INKY:GOLD};});
  lathe(S,o,P,prof({{.0f,.33f,0},{.048f,.34f,0},{.064f,.41f,0},{.070f,.46f,0},{.078f,.72f,0},{.090f,.78f,0}}),blk,LACQ,64,70);
  lathe(S,o,P,prof({{.090f,.78f,0},{.104f,.785f,0},{.104f,.83f,0},{.098f,.835f,0}}),col(0xc9973f),GOLD,64,30);
  lathe(S,o,P,prof({{.098f,.835f,0},{.108f,1.05f,0},{.110f,1.6f,0},{.104f,2.2f,0},{.088f,2.55f,0},{.050f,2.66f,0},{0,2.69f,0}}),col(0x4a0f12),LACQ,72,120);
  // the drop that ran out while nothing came
  S.mesh(40,6,[&](float a,float b){float t=a*TAU,r=b*(.050f+.012f*noise(cos(t)*2+3,sin(t)*2));return Point{V(tip.x-.012f+r*cos(t),.075f+.006f*(1-b*b),tip.z-.004f+r*sin(t)),V(.004f,.005f,.02f),0,LACQ};});
 }
 S.resolve([&](int k,V p,V N,V E,Film a){return tone(S,k,p,N,E,a);},sky);
 S.print(7.0f,22,16,.07f,.012f,1.1f,1.12f).write();
}
int main(int argc,char**argv){
 if(argc!=6)return 1;initNoise();
 int w=atoi(argv[2]),h=atoi(argv[3]),f=atoi(argv[4]),count=atoi(argv[5]);
 for(int i=0;i<count;++i)draw(w,h,f+i);
}
