#pragma once
#include "optics.hpp"
// The picture as a painting: flat patches that follow the form (oriented Kuwahara filter), then bristle marks along the same directions, then canvas.
struct Painter{
 int w,h;vector<V>&c;vector<float> ang,ani;
 Painter(int w,int h,vector<V>&c):w(w),h(h),c(c){}
 static void box(vector<float>&a,int w,int h,int r){
  vector<float>b(a.size());float k=1.f/(2*r+1);
  for(int y=0;y<h;y++){float s=0;for(int i=-r;i<=r;i++)s+=a[y*w+clamp(i,0,w-1)];for(int x=0;x<w;x++){b[y*w+x]=s*k;s+=a[y*w+min(w-1,x+r+1)]-a[y*w+max(0,x-r)];}}
  for(int x=0;x<w;x++){float s=0;for(int i=-r;i<=r;i++)s+=b[clamp(i,0,h-1)*w+x];for(int y=0;y<h;y++){a[y*w+x]=s*k;s+=b[min(h-1,y+r+1)*w+x]-b[max(0,y-r)*w+x];}}
 }
 void flow(){
  int n=w*h;vector<float>E(n),F(n),G(n),l(n);ang.resize(n);ani.resize(n);for(int i=0;i<n;i++)l[i]=sqrt(pos(luma(c[i])));
  for(int y=1;y<h-1;y++)for(int x=1;x<w-1;x++){int i=y*w+x;float gx=l[i+1-w]+2*l[i+1]+l[i+1+w]-l[i-1-w]-2*l[i-1]-l[i-1+w],gy=l[i+w-1]+2*l[i+w]+l[i+w+1]-l[i-w-1]-2*l[i-w]-l[i-w+1];E[i]=gx*gx;F[i]=gx*gy;G[i]=gy*gy;}
  int r=max(1,w/200);for(auto*v:{&E,&F,&G}){box(*v,w,h,r);box(*v,w,h,r);}
  for(int i=0;i<n;i++){float d=sqrt(sq(E[i]-G[i])+4*sq(F[i]));ang[i]=.5f*atan2f(2*F[i],E[i]-G[i])+pi/2;ani[i]=min(1.f,d/max(1e-6f,E[i]+G[i]+1e-6f));}
 }
 // size(i) = brush radius in pixels at that place, 0 leaves it untouched
 template<class Fn>void patches(Fn size){
  vector<V> out(c);
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){
   int i=y*w+x;float R=size(i);if(R<1.2f)continue;
   float A=ani[i],a=R*(1+.9f*A),b=R/(1+.9f*A),C=cs(ang[i]),D=sn(ang[i]);int m=int(a+1),st=R>7?2:1;
   V sum[8];float var[8]={},wt[8]={};
   for(int dy=-m;dy<=m;dy+=st)for(int dx=-m;dx<=m;dx+=st){
    float u=(dx*C+dy*D)/a,v=(-dx*D+dy*C)/b,q=u*u+v*v;if(q>1)continue;
    const V&s=c[clamp(y+dy,0,h-1)*w+clamp(x+dx,0,w-1)];float g=1-.75f*q,t=dot(s,s)*g;
    int k=(u>=0)|((v>=0)<<1)|((abs(u)>abs(v))<<2);
    if(q<.04f){for(int j=0;j<8;j++){sum[j]+=s*(g*.3f);var[j]+=t*.3f;wt[j]+=g*.3f;}}else{sum[k]+=s*g;var[k]+=t;wt[k]+=g;}
   }
   V r;float tw=0;for(int k=0;k<8;k++){if(wt[k]<=0)continue;V q=sum[k]/wt[k];float s2=pos(var[k]/wt[k]-dot(q,q)),e=1/(1e-6f+powf(s2/(dot(q,q)+2e-4f)*60,3.2f)+.002f);r+=q*e;tw+=e;}
   out[i]=r/tw;
  }
  c.swap(out);
 }
 template<class Fn>void bristles(float amount,Fn where,int seed){
  float sc=1080.f/w;int L=max(4,int(15/sc));
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){
   int i=y*w+x;float k=where(i)*amount;if(k<=0)continue;float dx=cs(ang[i]),dy=sn(ang[i]),s=0,t=0;
   for(int j=-L;j<=L;j+=2){float px=(x+dx*j)*sc,py=(y+dy*j)*sc;s+=noise(int(px*.8f+900),int(py*.8f+900),seed);t++;}
   float v=(s/t-.5f)*sqrt(t)*3.4f;c[i]=c[i]*(1+k*clamp(v,-1.4f,1.4f));
  }
 }
};
