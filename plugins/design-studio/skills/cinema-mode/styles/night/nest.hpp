#pragma once
#include "lens.hpp"
enum Material { OAK=1,HAY,BRASS,GRAPHITE,COIL,STEM,DOWN,SHELL,MEMBRANE,PUPIL,BILL,SLIT };
V tungsten=V(1,.407f,.112f),dark=col(0x1e1714),straw=col(0xe5a935),shell=col(0xffdeb4),
  chick=col(0xfcd55d),apricot=col(0xf58c28),brass=col(0xb2843a),clay=col(0x8f5230);
V lamp(1.165f,1.201f,.263f),egg(-.649f,.814f,0);
float peak(float t,float a,float w){return gauss((t-a)/w);}
float brace(float t,float a,float b,float c,float d){return ss(a,b,t)-ss(c,d,t);}
void tidelamp(Stage&S){
 S.cast=false;
 V foot(lamp.x,0,lamp.z);
 auto turn=[&](float from,float to,float low,float high,V c,int m){
  S.mesh(69,3,[&](float u,float v){
   float r=mix(low,high,v),a=u*TAU;
   V p=foot+V(sin(a)*r,mix(from,to,v),cos(a)*r);
   return Point{p,c,p,m};
  });
 };
 auto rib=[&](float y,float r,float w,V c,int m){
  S.pipe(49,8,[&](float u){
   return Point{foot+V(sin(u*TAU)*r,y,cos(u*TAU)*r),c,w,m};
  });
 };
 S.pipe(58,10,[&](float u){
  return Point{foot+V(2.67f*u,.053f,.21f*sin(6*u)-.54f*u),dark,.039f,GRAPHITE};
 });
 turn(.0f,.127f,.459f,.446f,clay,OAK);
 turn(.127f,.15f,.446f,.389f,clay,OAK);
 turn(.15f,.161f,.389f,0.f,clay,OAK);
 rib(.067f,.449f,.021f,brass,BRASS);
 turn(.161f,.218f,.29f,.271f,dark,GRAPHITE);
 turn(.218f,.273f,.271f,.191f,dark,GRAPHITE);
 turn(.27f,.431f,.187f,.161f,brass,BRASS);
 rib(.224f,.256f,.017f,brass,BRASS);
 rib(.414f,.176f,.019f,brass,BRASS);
 turn(.43f,.52f,.154f,.153f,dark,GRAPHITE);
 turn(.51f,.766f,.151f,.172f,brass,BRASS);
 for(int i=0;i<7;i++)rib(.52f+.033f*i,.168f+.002f*i,.014f,brass,BRASS);
 S.oval(foot+V(0,.657f,0),V(.192f,.087f,.192f),brass,BRASS,{},42);
 S.oval(foot+V(0,.761f,0),V(.164f,.044f,.164f),dark,GRAPHITE,{},28);
 // Support wires and the incandescent double V.
 for(float d:{-1.f,1.f}){
  S.pipe(13,6,[&](float u){
   V p=bez(foot+V(.074f*d,.76f,.01f),foot+V(.091f*d,.93f,.01f),
     lamp+V(d*.229f,-.15f,0),lamp+V(d*.221f,.066f,0),u);
   return Point{p,brass,.006f,STEM};
  });
 }
 S.pipe(7,7,[&](float u){return Point{foot+V(0,.735f+.539f*u,0),brass,.006f,STEM};});
 for(int i=0;i<4;i++){
  float a=-.221f+i*.1105f;
  S.pipe(55,6,[&](float v){
   float y=mix(i%2?-.114f:.066f,i%2?.066f:-.114f,v);
   V p=lamp+V(a+.1105f*v+.0051f*sin(27*PI*v),y,.0051f*cos(27*PI*v));
   return Point{p,V(1),.0071f,COIL};
  });
 }
}
