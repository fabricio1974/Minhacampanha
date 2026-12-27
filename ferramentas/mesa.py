# tampo de cedro escuro, sem emenda, para o quadro e a teia; e a costa do Japão que se desenha na abertura
import numpy as np,cv2
from PIL import Image
r=np.random.default_rng(9);N=1024;fy=np.fft.fftfreq(N)[:,None]*N;fx=np.fft.fftfreq(N)[None]*N
def ruido(lx,ly,p=1.0):
    F=np.fft.fft2(r.normal(size=(N,N)));k=np.sqrt((fx*lx)**2+(fy*ly)**2);F*=1/(1+k**2)**p;F[0,0]=0;v=np.fft.ifft2(F).real;return v/v.std()
y=np.arange(N)[:,None]*np.ones((1,N));T=4;h=N//T;out=np.zeros((N,N,3))
veio=ruido(.9,.055,1.1);fino=ruido(.35,.010,.9);largo=ruido(.25,.12,1.4)
for i in range(T):
    s=slice(i*h,(i+1)*h);ro=lambda a,k:np.roll(a,k,1)
    v=ro(veio,i*313)[s];f=ro(fino,i*521)[s];l=ro(largo,i*177)[s];anel=np.sin((y[s]*.045+v*2.6+i*1.7)*2.2)*.5+.5;t=np.clip(.46+.10*l+.16*(anel-.5)+.055*f+[0,.05,-.045,.02][i],0,1)[...,None]
    c0=np.array([50,31,19.]);c1=np.array([112,76,48.]);out[s]=c0+(c1-c0)*t
for i in range(T):
    y0=i*h
    for d,a in((0,.42),(1,.55),(2,.78),(3,.93)): out[(y0+d)%N]*=a
    out[(y0+4)%N]*=1.07;out[(y0-1)%N]*=.9
    for x in((i*397+60)%N,(i*397+572)%N):
        for yy in(y0+26,y0+h-26):
            a=np.zeros((N,N),np.uint8);cv2.circle(a,(int(x),int(yy)),7,255,-1,cv2.LINE_AA);m=(a/255.)[...,None];out=out*(1-m)+np.array([34,24,18.])*m;a[:]=0;cv2.circle(a,(int(x)-1,int(yy)-2),3,255,-1,cv2.LINE_AA);m=(a/255.*.5)[...,None];out=out*(1-m)+np.array([120,96,74.])*m
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save('/home/claude/minhacampanha/assets/mesa.webp',quality=80,method=6)
a=np.array(Image.open('/home/claude/minhacampanha/data/alto.webp').convert('RGB'))[...,0];print(a.shape)
m=(a>0).astype(np.uint8)*255;m=cv2.resize(m,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);m=cv2.GaussianBlur(m,(0,0),1.6);cs,_=cv2.findContours((m>110).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);H,W=m.shape
P=[]
for c in sorted(cs,key=cv2.contourArea,reverse=True)[:40]:
    if cv2.contourArea(c)<60: continue
    q=cv2.approxPolyDP(c,1.6,True)[:,0].astype(int)
    if len(q)<5: continue
    P.append(q)
print(len(P),sum(len(q) for q in P),W,H)
import json;json.dump([q.tolist() for q in P],open('costa.json','w'))
im=np.full((H,W,3),255,np.uint8);[cv2.polylines(im,[q.reshape(-1,1,2)],True,(0,0,0),2,cv2.LINE_AA) for q in P];cv2.imwrite('costa.png',cv2.resize(im,None,fx=900/W,fy=900/W,interpolation=cv2.INTER_AREA))
