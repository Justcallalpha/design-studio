#include "head.hpp"
#include "paint.hpp"
// One person, close, who understands something. A cold light from the window, a warm one from below.
// CHANGE FOR YOUR STORY: cast() who it is, act() what happens to them and when, run() light and camera, room() where they are.
struct Film{
 Lens s;Head A;float f;vector<float> sh2;View l2;int n2=0;const char* mode=getenv("FACE_VIEW");
 Film(int w,int h,int fr):s(w,h,2,fr,'a'),A{s},f(fr){}
 V kA,kB;V pA,pB;V wool=rgb(0x4a3a35);float longHair=0;
 void cast(){                                                                                  // who it is; examples in references/people.md
  A.skin=rgb(0xd3ab98);A.flush=rgb(0xa9544c);A.lips=rgb(0x9c5148);A.hair=rgb(0x3a2c2a);A.iris=rgb(0x6f8f7a);
  A.wide=1;A.jawWide=1;A.nose=1;A.full=1;A.stubble=1;A.browThick=1;A.browLift=0;A.lashes=1;A.age=1;
  wool=rgb(0x4a3a35);longHair=0;
 }
 void sweater(){
  A.s.grid(110,30,SKIN2,[&](float u,float v){                                                 // neck
   float a=(u-.5f)*tau;V top=A.skull(0,-22,-26),p=mix(V(0,-205,-34),top,v);float r=46+10*sq(1-v)-5*sn(pi*v);
   float cord=5*g(abs(a),.62f-.35f*(1-v),.13f)*S(1,.6f,v),adam=6*g(a,0,.16f)*g(v,.42f+A.swallow*.12f,.09f);
   return Point(p+V(sn(a),0,cs(a)*.95f)*(r+cord)+Z*adam,mix(A.skin,rgb(0x6a4448),.62f)*.80f,a*50,v*140);},true);
  auto knit=[&](float along){return 1.7f*abs(sn((along+.7f*sn(along*.31f)+.5f*sn(along*.83f+1))*pi));};
  s.grid(1300,60,CLOTH,[&](float u,float v){                                                  // rolled collar
   float a=u*tau,roll=v*tau*.82f-.9f;float sag=3.2f*sn(a*2+.8f)+1.6f*sn(a*5+2)+.8f*sn(a*8),cr=cs(roll),bx=(cr<0?-1:1)*powf(abs(cr),.55f);float R=61+5*cs(a*2)+(8.5f+1.f*sn(a*3))*bx+sag*.8f,y=-160+(23+1.6f*sn(a*4+1))*sn(roll)+7*sn(a+.5f)+sag-6*cs(a)*cs(a);
   float k=knit(u*118);V d(sn(a),0,cs(a));return Point(V(0,y,-30)+d*R*V(1.06f,1,1)+d*(k*.42f*cs(roll))+Y*(k*.42f*sn(roll)),wool,u*118,v*40);},true);
  s.grid(420,170,TEXTILE,[&](float u,float v){                                                 // shoulders
   float a=u*tau,e=sat(v),sh=sq(sn(a));float rx=mix(72.f,236.f,powf(e,.8f)),rz=mix(70.f,112.f,powf(e,.7f));
   float y=-164-30*e*(1-sh)-70*powf(e,.9f)-70*e*e-420*powf(pos(e-.62f)/.38f,1.5f);
   float fold=5*sn(a*5+v*7+1.3f*sn(a*3))*S(.15f,.6f,v);V d(sn(a),0,cs(a));fold+=4*sn(a*3-v*9)*S(.1f,.5f,v)+2.4f*fbm(u*26,v*5);
   return Point(V(d.x*rx,y+fold*.5f,d.z*rz-34)+d*fold,wool,u*230,v*150);},true);
 }
 template<class F,class R>void lock(F path,R rad,V col,V out,int seed,int n=22){          // a flattened clump with combed grooves
  int sides=22;vector<V> ln(n+1),ex(n+1),ey(n+1);V up=out;for(int i=0;i<=n;i++)ln[i]=path(float(i)/n);
  for(int i=0;i<=n;i++){V d=unit(ln[min(i+1,n)]-ln[max(i-1,0)]);ex[i]=unit(cross(up,d));ey[i]=cross(d,ex[i]);up=ey[i];}
  s.grid(sides*2,n,HAIR,[&](float u,float v){int i=int(v*n+.5f);float a=u*tau,r=rad(v),k=.80f+.20f*sn(a*9+seed+v*2.2f)+.08f*sn(a*17+seed*3);return Point(ln[i]+(ex[i]*(cs(a)*1.75f)+ey[i]*(sn(a)*.62f))*(r*k),col*(.62f+.5f*k),a*4+seed,v*30);},true);
 }
 void hairdo(){
  Local L(s,A.skull);V H=A.hair;
  auto shell=[&](float a,float b,float out){                                                 // a: round the head from the face, b: 0 hairline .. 1 crown
   float line=66-10*g(a,0,.5f)*-1-30*S(.62f,1.0f,abs(a))-10*S(1.0f,1.3f,abs(a))-56*S(1.5f,2.5f,abs(a));float y=mix(line,113.f,sn(b*pi/2));V fo=A.form(min(y,111.f));
   float c=cs(a),x=sn(a);V p(x*fo.x,y,c>0?mix((fo.y+fo.z)*.5f,fo.y,powf(c,.8f)):mix((fo.y+fo.z)*.5f,fo.z,powf(-c,.8f)));V n=unit(V(p.x/70,(y-20)/95,(p.z+8)/80));return p+n*out;};
  s.grid(120,40,HAIR,[&](float u,float v){float a=(u-.5f)*tau;return Point(shell(a,v,4.5f+3*sn(v*pi)),H*.8f,a*60,v*80);},true);
  auto put=[&](V p0,V p1,V p2,V p3,float r,V col,int i){lock([&](float t){return cubic(p0,p1,p2,p3,t);},[&](float t){return r*powf(pos(1-t*t*t),.75f)*(.45f+.55f*S(0,.2f,t))+.12f;},col,unit(p1-V(0,18,-8)),i);
   for(int k=0;k<2;k++){V o(randpm(i,k,1)*r,randpm(i,k,2)*r,randpm(i,k,3)*r+r*.5f);s.tube(14,4,HAIR,mix(col,A.grey,.15f),[&](float t){return cubic(p0+o,p1+o*1.4f,p2+o*1.7f,p3+o*2.4f,t);},[&](float t){return .42f*(1-t*t)+.04f;});}};
  auto tint=[&](int i,float a){return mix(H,A.grey,noise(i,8)<.05f+.30f*S(.9f,1.5f,abs(a))?.42f:.10f*noise(i,9));};
  for(int i=0;i<520;i++){                                                                     // combed from the parting over to one side, short at the ears and neck
   float a=(noise(i,1)*2-1)*pi,b=noise(i,2),r=2.3f+2.3f*noise(i,3);b=1-powf(1-b*.97f,.8f);bool low=longHair<=0&&abs(a)>1.1f&&b<.62f;
   if(low){float d=a>0?1:-1;V p0=shell(a,b+.10f,5),p1=shell(a+.10f*d,b*.8f,11+3*noise(i,4)),p2=shell(a+.18f*d,b*.35f,9);V p3=p2+V(0,-12-9*noise(i,6),-9);put(p0,p1,p2,p3,r,tint(i,a),i);continue;}
   if(longHair>0&&abs(a)>.75f&&b<.86f){                                                      // long hair: from the parting down behind the ears to the shoulders
    float d=a>0?1:-1,L=longHair*(150+70*noise(i,12)),w=7*sn(i*1.7f);V p0=shell(a,b,6),p1=shell(a+.06f*d,b*.35f,17+5*noise(i,4)),p2=V(p1.x*1.10f+w,p1.y-L*.55f,p1.z-6),p3=V(p1.x*.98f+w*1.6f,p1.y-L,p1.z-2+10*noise(i,13));put(p0,p1,p2,p3,r*1.15f,tint(i,a),i);continue;}
   float part=.55f,side=a<part&&a>-2.6f?-1:1,l=.45f+.35f*noise(i,5);V p0=shell(a,b,4);
   V p1=shell(a+side*l*.45f,min(1.f,b+.10f),15+6*noise(i,6)),p2=shell(a+side*l*1.1f,b*.93f,14+5*noise(i,7)),p3=shell(a+side*l*1.7f,b*.72f,8+6*noise(i,10));put(p0,p1,p2,p3,r,tint(i,a),i);
  }
  for(int i=0;i<34;i++){                                                                      // hairline swept up and over; a few strands fallen on the forehead
   float a=-.95f+1.75f*(i+.4f*randpm(i,20))/33;bool fall=false;V p0=shell(a,.02f+.08f*noise(i,22),3),p1=p0+V(-3,17,13),p2=p0+V(-19,19,5),p3=p0+V(-36,8,-14);
   if(fall){p1=p0+V(-6,12,15);p2=p0+V(-13,-6,19);p3=p0+V(-15-9*noise(i,24),-27-13*noise(i,25),7);}put(p0,p1,p2,p3,fall?1.9f:3.1f+1.3f*noise(i,26),tint(i,a),900+i);
  }
  for(int i=0;i<170;i++){                                                                     // short hairs lie across the parting and close it
   float a=.55f+.16f*randpm(i,41),b=.12f+.86f*noise(i,42),side=randpm(i,43)>0?1:-1;V p0=shell(a,b,5),p1=shell(a+side*.10f,min(1.f,b+.03f),12),p2=shell(a+side*.26f,b,13),p3=shell(a+side*.42f,b*.95f,10);put(p0,p1,p2,p3,1.7f+noise(i,44),H*(.9f+.2f*noise(i,45)),2000+i);
  }
  for(int i=0;i<620;i++){                                                                     // a soft hairline: fine short hairs over the edge of the skin
   float a=(noise(i,51)*2-1)*1.62f,b=.02f+.05f*noise(i,52);V p0=shell(a,b,.5f)-Y*(5*noise(i,53)*S(1.3f,.7f,abs(a)));float dir=a<.55f?-1:1;V p1=shell(a+dir*.10f,b+.10f,5+4*noise(i,54)),p2=shell(a+dir*.24f,b+.20f,8);
   s.tube(6,4,HAIR,mix(H,A.skin*.6f,.18f)*(.9f+.3f*noise(i,55)),[&](float t){return mix(mix(p0,p1,t),mix(p1,p2,t),t);},[&](float t){return .16f+.5f*S(0,.6f,t)*(1-.6f*t);});
  }
  for(int i=0;i<7;i++){                                                                       // one broken lock on the forehead
   float a=-.30f+.045f*i+.02f*randpm(i,61),l=.6f+.55f*noise(i,62);V p0=shell(a,.05f,5);put(p0,p0+V(-5,11,15),p0+V(-10-3*noise(i,63),-5*l,20),p0+V(-9-15*noise(i,64),-34*l,9),.9f+1.1f*noise(i,65),H*(.9f+.2f*noise(i,66)),3000+i);
  }
  for(float d:{-1.f,1.f})for(int i=0;i<60;i++){V p0(d*(66+3*noise(i,71)),30+14*randpm(i,72),-14-26*noise(i,73));put(p0,p0+V(d*7,-8,-3),p0+V(d*6,-24,-9),p0+V(d*1,-44-14*noise(i,74),-16),2.2f+1.4f*noise(i,75),tint(i,1.4f)*.9f,4000+i);}   // behind and above the ear
 }
 void second(int n,V src,V aim,float a){ // a second shadowed light: draw its depth map, then hand the first one back
  vector<float> keep;s.shadows(n,src,aim,a);s.raster<true>();sh2=s.shadow;l2=s.light;n2=n;
 }
 float vis2(V p,V n,float nl)const{V a=l2.screen(p+n*.7f);if(a.x<2||a.y<2||a.x>=n2-2||a.y>=n2-2)return 1;float d=sq(a.z)*1.1f,t=0;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){int k=int(a.y+j*2.5f)*n2+int(a.x+i*2.5f);if(k<0||k>=n2*n2)continue;t+=sat(1.75f-(sh2[k]-a.z)/(d*(1.2f+1.4f*(1-sat(nl)))));}return t/9;}
 // light in planes: three flat tones whose borders are pulled about by the brush
 float tones(float d,float n,float edge)const{float e=edge;d+=n*.026f;return .30f*S(.03f-e,.03f+e,d)+.32f*S(.27f-e,.27f+e,d)+.26f*S(.55f-e,.55f+e,d)+.14f*S(.80f-e,.80f+e,d);}
 V shade(Surface a,int x,int y)const{
  V p=a.p,n=a.n,v=a.view;float occ=s.obscurance(p,n,x,y),nv=sat(dot(n,v));
  if(a.mat==LAMP)return albedo(a.c)*a.u;
  V dA=unit(pA-p),dB=unit(pB-p);float na=dot(n,dA),nb=dot(n,dB),sa=s.visible(p,n,na),sb=vis2(p,n,nb);
  if(a.mat==SKIN2){V q=A.skull.inverse(p);sa*=.30f*S(-95,-150,q.y+.35f*q.x);sb*=.55f;}                 // the neck lives in the shadow of the jaw

  if(a.mat==EYE)return eye(a,dA,dB,sa,sb,occ);
  bool sk=a.mat==FACE||a.mat==SKIN||a.mat==SKIN2||a.mat==LIPS;
  float br=fbm(a.u*.07f+3,a.v*.055f+7),fi=fnoise(a.u*.34f+a.v*.12f,a.v*.2f),rough=.05f,edge=.055f;
  if(sk){n=unit(n+V(br,fi,0)*.035f);na=dot(n,dA);nb=dot(n,dB);a.c*=1+.03f*br+.02f*fi;rough=a.mat==LIPS?.16f:.075f;}
  if(a.mat==FACE){float m=S(30,24,abs(a.u))*S(-80,-74,a.v)*S(-52,-58,a.v)*up_;sa=max(sa,m);na=max(na,.34f*m);}                                // the upper lip throws no dot on the lower one
  if(a.mat==FACE){float X=abs(a.u),b=S(-38,-58,a.v)*(1-.85f*g(X,0,21)*g(a.v,-59.5f,8.5f))+.7f*g(X,0,19)*g(a.v,-49.5f,3.6f)+.7f*S(55,64,X)*S(8,-20,a.v);   // stubble: a cool shadow with fine dark points
   a.c=mix(a.c,V(104,92,98),.34f*A.stubble*sat(b));}
  if(a.mat==HAIR){a.c*=.9f+.25f*fi;rough=.12f;edge=.09f;}
  if(a.mat==CLOTH){float k=abs(sn(a.u*pi)),st=sn(a.v*4.4f+8*abs(frac(a.u)-.5f));a.c*=(.80f+.20f*k)*(.96f+.05f*st)*(1+.16f*br);rough=.012f;edge=.12f;}
  float knit=0;if(a.mat==TEXTILE){float row=a.v*1.1f,col=a.u*1.0f,q=abs(frac(col)-.5f)*2;knit=sn((row+q*.55f)*tau)*.5f+(.5f-g(q,0,.22f));a.c*=1+.10f*br;rough=.008f;edge=.14f;}
  float w=sk?.12f:.04f,la=tones((na+w)/(1+w)*sa-.10f*(1-sa),br+.25f*fi,edge),lb=tones((nb+w)/(1+w)*sb-.10f*(1-sb),br-.4f*fi,edge);
  V c=albedo(a.c),fill=mix(s.bounce,s.sky,.5f+.5f*n.y)*(occ*occ);
  V r=c*(fill+kA*(la*(.45f+.55f*occ))+kB*(lb*(.45f+.55f*occ)));
  if(a.mat==TEXTILE)r*=1+.30f*knit*sat(la*2.2f+lb*.6f);
  if(sk){r+=V(.12f,.020f,.018f)*(luma(kA)*g((na+.02f),.05f,.11f)*sa+luma(kB)*g(nb,.05f,.12f)*sb)*.55f*occ;}       // blood at the border of the light
  float ha=sat(dot(n,unit(v+dA))),hb=sat(dot(n,unit(v+dB)));
  float lick=S(.5f,.62f,p32(ha)+.12f*fi)*.75f+p16(ha)*.25f;r+=kA*(lick*rough*sa*S(0,.16f,na))+kB*(p32(hb)*rough*.6f*sb*S(0,.16f,nb));   // nothing shines on the side a light cannot reach
  V rim=s.rim*(a.mat==SKIN2?0.f:a.mat==SKIN?.40f:a.mat==FACE?.10f:a.mat==TEXTILE?.12f:1.f)*S(.32f,.62f,sat(dot(n,s.rimDir))*sqrt(1-nv)+.05f*fi)*occ;r+=rim*(c*.8f+K*.05f);
  return r;
 }
 V eye(Surface a,V dA,V dB,float sa,float sb,float occ)const{
  float x=a.u,y=a.v,r=sqrt(x*x+y*y),an=atan2f(y,x),lid=a.c.x,side=a.c.y;
  float fib=.5f+.5f*sn(31*an+2*sn(9*an));V ir=albedo(mix(A.iris*.75f,A.iris*1.5f+V(20,30,24),S(.35f,-.8f,y)))*(.7f+.5f*fib*S(.4f,.9f,r));
  ir=mix(ir,albedo(A.iris*.28f),S(.78f,.97f,r));ir=mix(ir,V(.004f,.004f,.006f),S(.47f,.42f,r));
  V white=mix(albedo(rgb(0xd9d3cb)),albedo(rgb(0xb98275)),.55f*S(.55f,1,abs(side)));V c=mix(ir,white,S(.985f,1.05f,r));
  float na=pos(dot(a.n,dA)),nb=pos(dot(a.n,dB));V out=c*((s.sky+s.bounce)*.8f+kA*((.2f+.5f*na)*(.35f+.65f*sa))+kB*((.12f+.5f*nb)*sb))*lid;
  // the window in the eye: four panes, and the page below
  float wx=(x+.36f)/.23f,wy=(y-.38f)/.27f;float pane=S(1,.86f,abs(wx))*S(1,.86f,abs(wy))*(1-.8f*S(.1f,.03f,abs(wx)))*(1-.8f*S(.1f,.03f,abs(wy)));
  out+=unit(kA)*(1.25f*pane*S(.3f,.6f,lid));out+=unit(kB)*(.24f*g(x,.2f,.5f)*g(y,-.62f,.14f));
  return out;
 }
 V back(int x,int y)const{return V(.004f,.006f,.012f);}
 void room(){ // far behind and out of focus: a tall window with bars, a dark wall, a shelf edge
  auto card=[&](V a,V b,V c,V d,V col,float e){int k=s.verts.size();for(V p:{a,b,c,d})s.verts.push_back({p,Z,col,e,0.f});s.tri.push_back({k,k+1,k+2,LAMP});s.tri.push_back({k,k+2,k+3,LAMP});};
  auto rect=[&](float x0,float x1,float y0,float y1,float z,V c,float e){card({x0,y0,z},{x1,y0,z},{x1,y1,z},{x0,y1,z},c,e);};
  rect(-2600,2600,-1600,2200,-1500,rgb(0x141a2c),.55f);
  for(int i=0;i<3;i++)for(int j=0;j<5;j++){float x=-838+i*255,y=-420+j*300;s.grid(6,6,LAMP,[&](float u,float v){float yy=y+280*v;V c=mix(rgb(0x3f6c92),rgb(0x9cc9d8),S(-500,700,yy)*(.55f+.25f*i));return Point({x+235*u,yy,-1480},c*(.92f+.16f*noise(int(u*6)+i*7,int(v*6)+j*7)),.5f);});}
  rect(-960,-70,-470,-425,-1440,rgb(0x20232f),.5f);
  for(int i=0;i<16;i++){float x=120+i*46+8*noise(i,1),h=150+110*noise(i,2);rect(x,x+38,-60,-60+h,-1300,mix(rgb(0x3a2020),rgb(0x23304a),noise(i,3)),.5f+.5f*noise(i,4));rect(x,x+38,330,330+h*.8f,-1300,mix(rgb(0x4a2c1c),rgb(0x1f2a3a),noise(i,5)),.5f+.4f*noise(i,6));}
  // the page in front of him, soft, crumpled, lit from behind by the lamp
  s.grid(160,120,LAMP,[&](float u,float v){float x=-74+150*u,y=-300+134*v;float cr=abs(fnoise(u*5+v*2,v*4-u))+.6f*abs(fnoise(u*9-v*3,v*8+3)),fold=S(.05f,0,cr);float ln=S(.35f,.5f,abs(frac(v*9)-.5f))*S(.08f,.14f,u)*S(.93f,.8f,u+.2f*noise(int(v*9),5))*S(.93f,.9f,v);V c=mix(rgb(0xcfb59a),rgb(0x8a6c60),sat(.75f*cr+.25f*fold));c=mix(c,rgb(0x3c3440),.35f*ln);return Point({x-34+10*sn(v*2),y+x*.16f+2.5f*sn(u*17)+2*sn(u*41),250+26*cr},c,.30f+.12f*v);});
  rect(100,1100,-90,-60,-1290,rgb(0x3b2a2c),.5f);rect(100,1100,300,330,-1290,rgb(0x3b2a2c),.5f);
 }
 float up_=0;
 // reads on, stops, reads the line again, it hits him, a breath, and he looks up into the light of the window
 void act(){
  float t=f/24;auto w=[&](float a,float b){return S(a,b,t);};
  float hit=w(2.35f,3.15f),lift=w(4.0f,5.1f);up_=lift;
  float read=cue(t,{{0,-.9f},{.18f,-.35f},{.42f,-.35f},{.52f,.15f},{.78f,.15f},{.88f,.75f},{1.12f,.75f},{1.26f,-.9f},{1.5f,-.9f},{1.58f,-.45f},{1.86f,-.45f},{1.94f,-.12f},{9,-.12f}});
  float breath=.5f+.5f*sn(t*1.9f-.6f);
  float yaw=-.46f+.03f*read*(1-lift)-.30f*lift,pit=.17f+.018f*breath+.035f*hit-.27f*lift,rol=.055f-.03f*hit+.02f*lift;
  A.skull=pose({0,1.2f*breath-1.5f*hit+4*lift,2*breath},yaw,pit,rol);
  V page=A.skull(V(-14+62*read,-230,330)),win=V(-800,230,860);A.gaze=mix(page,win,w(4.06f,4.16f));
  A.blink=max(max(window(1.24f,1.30f,1.33f,1.44f,t),window(2.92f,3.06f,3.16f,3.42f,t)),window(4.02f,4.10f,4.14f,4.28f,t));
  A.lookDown=.62f*(1-w(3.9f,4.3f));A.squint=.10f+.10f*(1-hit)-.08f*lift;A.corner=3.2f*lift;A.sad=.18f+.72f*hit-.40f*lift;A.raise=.35f*window(2.3f,2.7f,3.2f,3.9f,t)+.10f*lift;
  A.open=.34f*window(2.5f,3.1f,3.7f,4.6f,t)+.22f*lift;A.asym=.4f+.5f*w(5.3f,6.2f);A.swallow=window(4.75f,4.95f,5.05f,5.3f,t);
 }
 void run(){
  float t=f/24;int m=mode?atoi(mode):0;
  cast();act();
  pA={-640,250,60+150*up_};pB={60,-460,240};kA=V(.60f,.92f,1.36f)*(.86f+.70f*up_);kB=V(1.16f,.58f,.48f)*(.115f+.006f*fnoise(t*5,1));
  s.sky=V(.016f,.022f,.058f);s.bounce=V(.030f,.014f,.026f);s.rim=V(.30f,.52f,.86f)*1.25f;s.rimDir=unit(V(.95f,.25f,-.55f));
  V eye(-6,4,800-60*S(0,6.5f,t)),aim(-4,-14,0);if(m==1)eye={0,0,800};if(m==1)A.skull=pose({});if(m==2){A.skull=pose({},-1.35f);}if(m==3)A.skull=pose({},.9f);
  if(m){s.sky=K*.10f;kA=K*1.2f;kB=K*.2f;}
  s.camera(eye,aim,m?105:150);s.focus=len(eye-A.skull(-10,3,60));s.keep=30;s.aperture=30;s.maxdisc=24;
  s.bias=1.7f;s.penumbra=13;s.ao=.95f;
  A.draw();hairdo();sweater();
  second(1200,pB,{0,-50,0},.95f);room();s.shadows(2600,pA,{0,-40,0},.95f);
  auto broken=[](float q){uint32_t b;memcpy(&b,&q,4);return (b&0x7f800000)>=0x47000000;};          // not a number or endless: one such point would eat the whole picture
  for(auto&v:s.verts){if(broken(v.p.x)||broken(v.p.y)||broken(v.p.z))v.p=V(0,0,-900);if(broken(v.n.x)||broken(v.n.y)||broken(v.n.z))v.n=unit(eye-v.p);}
  s.shoot([&](Surface a,int x,int y){return shade(a,x,y);},[&](int x,int y){return back(x,y);});
  int bad=0;for(V&c:s.color)for(float*q:{&c.x,&c.y,&c.z}){uint32_t b;memcpy(&b,q,4);if((b&0x7f800000)>=0x43000000){c=V();bad++;}}if(bad)fprintf(stderr,"%d broken pixels\n",bad);
  s.focusPull();
  if(!getenv("RAW")){Painter P(s.w,s.h,s.color);P.flow();float u=s.w/1080.f;V e1=s.cam.screen(A.skull(A.globe(1))),e2=s.cam.screen(A.skull(A.globe(-1)));
   auto near=[&](int i){float x=(i%s.w)*2,y=(i/s.w)*2;float d=min(sqrt(sq(x-e1.x)+sq(y-e1.y)),sqrt(sq(x-e2.x)+sq(y-e2.y)))/(2*u);return S(60,210,d);};
   P.patches([&](int i){float far=S(1200,1700,1/max(1e-6f,s.z[i]));return u*mix(1.6f+4.2f*near(i),11.f,far);});P.flow();
   P.bristles(.085f,[&](int i){return (.35f+.65f*near(i))*S(1500,1000,1/max(1e-6f,s.z[i]));},3+int(f)/3);}
  s.exposure=1.15f;s.bloom=.10f;s.falloff=.75f;s.grain=1.8f;s.contrast=1.08f;s.print();s.emit();
 }
};
int main(int c,char**v){if(c!=6)return 2;int w=atoi(v[2]),h=atoi(v[3]),a=atoi(v[4]),n=atoi(v[5]);for(int i=a;i<a+n;i++){Film F(w,h,i);F.run();}}
