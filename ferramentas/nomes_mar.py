# confere nomes de mar (sobre a agua) e ilha (dentro dela) e procura lugar melhor perto
import re,json,sys
from common import *
import cv2
from PIL import ImageFont
z,x0,y0,w,h=pickle.load(open('grid/asia_meta.pkl','rb'));M=np.load('grid/asia_land.npy')
from fontTools.ttLib import TTFont
f=TTFont('/home/claude/minhacampanha/assets/fontes/cartografa.woff2');f.flavor=None;f.save('/tmp/c.ttf');F=ImageFont.truetype('/tmp/c.ttf',100)
P='/home/claude/minhacampanha/js/nomes.js';src=open(P).read();N=json.loads(src[src.index('['+'\n'):].replace('];',']'))
MM=cv2.dilate(M,np.ones((3,3),np.uint8))
def frac(n,lo,la,rot,tam,zz):
    s=512*2**zz/(256*2**z);esp=.09;L=(F.getlength(n)/100*tam*1.06+len(n)*tam*esp)*1.08/s;hh=tam*.42/s;cx=(mx(lo)*2**z-x0)*256;cy=(my(la)*2**z-y0)*256;a=math.radians(rot)
    T,U=np.meshgrid(np.linspace(-L/2,L/2,60),np.linspace(-hh,hh,5));X=(cx+T*math.cos(a)-U*math.sin(a)).astype(int);Y=(cy+T*math.sin(a)+U*math.cos(a)).astype(int)
    ok=(X>=0)&(Y>=0)&(X<w)&(Y<h);v=np.where(ok,MM[np.clip(Y,0,h-1),np.clip(X,0,w-1)],1);return 1-v.mean()
for r in N:
    if r[2]!='mar': continue
    n,lo,la,rot,tam,z0,z1=r[1],*r[3:9-0][:6][:2],r[5],r[6],r[7],r[8]
    zt=max(z0,4.7)+.1;f0=frac(n,lo,la,rot,tam,zt)
    if f0>=.985: continue
    best=None
    for dz in(0,.4,.8,1.2):
      for k in(1,.88):
        for dr in range(0,41,8):
            for sg in((1,-1) if dr else (1,)):
                s=512*2**(zt+dz)/360;R=np.linspace(0,150/s,7)
                for q in R:
                    for a in np.linspace(0,2*np.pi,12,endpoint=False) if q else [0]:
                        lo2,la2=lo+q*math.cos(a)*1.0,la+q*math.sin(a)*.8;ff=frac(n,lo2,la2,rot+sg*dr,tam*k,zt+dz);c=(max(0,.99-ff)*60)+q*s/150+dr/40+dz*1.2+(1-k)*4
                        if best is None or c<best[0]: best=(c,ff,lo2,la2,rot+sg*dr,tam*k,z0 if dz==0 else zt+dz-.1)
    c,ff,lo2,la2,ro,ta,zz=best;print(f'{n:26s} {f0:.2f}->{ff:.2f}  z0 {z0}->{zz:.1f} rot {rot}->{ro} tam {ta:.0f}');r[3],r[4],r[5],r[6],r[7]=round(lo2,3),round(la2,3),ro,round(ta,1),round(zz,1)
    if ff<.93: r[7]=99
for r in N:
    if r[1] in('Honshu','Hokkaido','Kyushu','Shikoku'): r[6]={'Honshu':32,'Hokkaido':27,'Kyushu':22,'Shikoku':19}[r[1]];r[7]={'Honshu':4,'Hokkaido':4.4,'Kyushu':5.2,'Shikoku':5.4}[r[1]]
    if r[1]=='Kyushu': r[3],r[4],r[5]=131.0,32.45,62
    if r[1]=='Península Coreana': r[6]=22
N=[r for r in N if r[7]<50 and r[1]!='Monte Kamui']
open(P,'w').write(src[:src.index('['+'\n')]+'[\n'+',\n'.join('  '+json.dumps(x,ensure_ascii=False) for x in N)+'\n];\n');print(len(N))
