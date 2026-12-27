#include <math.h>
#include <stdlib.h>
// rebaixa o terreno ate o leito, com margens inclinadas. x,y em celulas; bed e hw em metros; cel = metros por celula
void carve(float*H,int W,int Hh,int n,double*x,double*y,float*bed,float*hw,float cel,float s,int R){
 for(int i=0;i<n;i++){int cx=(int)x[i],cy=(int)y[i];
  for(int j=-R;j<=R;j++)for(int k=-R;k<=R;k++){int X=cx+k,Y=cy+j;if(X<0||Y<0||X>=W||Y>=Hh)continue;
   float d=(float)hypot(X+.5-x[i],Y+.5-y[i])*cel-hw[i];float a=d>0?d:0;float b=bed[i]+s*a*(0.55f+0.45f*fminf(1,a/350.f));
   float*h=H+(size_t)Y*W+X;if(*h>b)*h=b;}}
}
void minjan(float*H,int W,int Hh,int n,double*x,double*y,int R,float*out){
 for(int i=0;i<n;i++){int cx=(int)x[i],cy=(int)y[i];float m=1e9;for(int j=-R;j<=R;j++)for(int k=-R;k<=R;k++){if(j*j+k*k>R*R+1)continue;int X=cx+k,Y=cy+j;if(X<0||Y<0||X>=W||Y>=Hh)continue;float h=H[(size_t)Y*W+X];if(h<m)m=h;}out[i]=m;}
}
