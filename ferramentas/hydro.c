// priority-flood + receptores + acumulacao. entrada: float32 h (mar = NaN->use mask), uint8 land
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef struct{float k;int32_t i;}N; static N*hp;static size_t hn=0,hc=0;
static void push(float k,int32_t i){if(hn==hc){hc=hc?hc*2:1<<20;hp=realloc(hp,hc*sizeof(N));}size_t c=hn++;while(c){size_t p=(c-1)/2;if(hp[p].k<=k)break;hp[c]=hp[p];c=p;}hp[c].k=k;hp[c].i=i;}
static N pop(){N r=hp[0],l=hp[--hn];size_t c=0;for(;;){size_t a=2*c+1;if(a>=hn)break;if(a+1<hn&&hp[a+1].k<hp[a].k)a++;if(hp[a].k>=l.k)break;hp[c]=hp[a];c=a;}hp[c]=l;return r;}
void hydro(int W,int H,float*h,uint8_t*land,int32_t*rec,float*acc,float*cell /*area por linha km2*/){
 size_t n=(size_t)W*H; uint8_t*done=calloc(n,1); int32_t*ord=malloc(n*4);size_t on=0;
 int dx[8]={1,1,0,-1,-1,-1,0,1},dy[8]={0,1,1,1,0,-1,-1,-1};
 for(size_t i=0;i<n;i++){rec[i]=-1;acc[i]=0;}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;if(land[i])continue;done[i]=1;
  int nb=0;for(int d=0;d<8;d++){int X=x+dx[d],Y=y+dy[d];if(X<0||Y<0||X>=W||Y>=H)continue;if(land[(size_t)Y*W+X]){nb=1;break;}}
  if(nb)push(-1,(int32_t)i);}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++)if(y==0||x==0||y==H-1||x==W-1){size_t i=(size_t)y*W+x;if(land[i]&&!done[i]){done[i]=1;push(h[i],(int32_t)i);}}
 while(hn){N a=pop();int32_t i=a.i;int x=i%W,y=i/W;if(land[i])ord[on++]=i;
  for(int d=0;d<8;d++){int X=x+dx[d],Y=y+dy[d];if(X<0||Y<0||X>=W||Y>=H)continue;size_t j=(size_t)Y*W+X;if(done[j])continue;done[j]=1;
   float z=h[j];float m=a.k+((d&1)?0.0014f:0.001f);if(a.k<0)m=0.001f;if(z<m)z=m;h[j]=z;push(z,(int32_t)j);rec[j]=i;}}
 // receptor = maior declive na superficie preenchida
 for(size_t q=0;q<on;q++){int32_t i=ord[q];int x=i%W,y=i/W;float b=0;int32_t r=rec[i];
  for(int d=0;d<8;d++){int X=x+dx[d],Y=y+dy[d];if(X<0||Y<0||X>=W||Y>=H)continue;size_t j=(size_t)Y*W+X;float zj=land[j]?h[j]:-1;float s=(h[i]-zj)/((d&1)?1.41421f:1.f);if(s>b){b=s;r=(int32_t)j;}}
  rec[i]=r;}
 for(size_t q=0;q<on;q++){acc[ord[q]]+=cell[ord[q]/W];}
 for(size_t q=on;q-->0;){int32_t i=ord[q],r=rec[i];if(r>=0)acc[r]+=acc[i];}
 free(done);free(ord);
}
