from picos import *
from PIL import Image
import picos
W,H=960,340;s,c=surf(W,H)
def poly(p): c.move_to(*p[0]);[c.line_to(*q) for q in p[1:]];c.close_path()
def folha(x,y,r,a):
    # folha de bordo
    pts=[];n=7
    for i in range(n):
        th=a+(-110+220*i/(n-1))*math.pi/180;R=r*(1-.34*abs(i-3)/3);pts.append((x+R*math.cos(th),y+R*math.sin(th)))
        if i<n-1: t2=a+(-110+220*(i+.5)/(n-1))*math.pi/180;pts.append((x+r*.42*math.cos(t2),y+r*.42*math.sin(t2)))
    pts.append((x-r*.12*math.cos(a),y-r*.12*math.sin(a)));poly(pts);c.set_source_rgba(*rgb((206,140,78),1));c.fill();traco(c,pts+pts[:1],2.6,2.6)
    for i in range(0,len(pts)-1,2): traco(c,[(x,y),(x+(pts[i][0]-x)*.78,y+(pts[i][1]-y)*.78)],1.8,1.0,.8)
    traco(c,[(x,y),(x-r*.75*math.cos(a+.15),y-r*.75*math.sin(a+.15))],3.4,2.0)
# folha de papel
t=np.linspace(0,1,40);top=np.c_[70+820*t,46+7*np.sin(t*5)+rng.normal(0,1.0,40)];bot=np.c_[70+820*t,300+6*np.sin(t*6+1)+rng.normal(0,1.0,40)]
P=np.vstack([top,bot[::-1]]);poly(P);c.set_source_rgba(*rgb((240,218,170),1));c.fill()
for k in range(14):  # sombra junto aos rolos
    for m in(1,-1): x=(96 if m>0 else 864);traco(c,[(x+m*k*3.4,60+rng.uniform(0,10)),(x+m*k*3.4+rng.normal(0,1),288-rng.uniform(0,10))],1.7,1.0,.55*(1-k/14))
traco(c,top,4.2,4.2);traco(c,bot,5.4,5.4)
for off,w in((17,2.6),(25,1.4)): q=np.array([[128,46+off+4],[832,46+off+2],[830,300-off],[130,300-off+2],[128,46+off+4]],float);traco(c,q,w,w,.9)
# rolos
for m,x0 in((1,18),(-1,942)):
    X=lambda u:x0+m*u
    R=[(X(8),28),(X(20),20),(X(62),20),(X(76),30),(X(76),312),(X(62),322),(X(20),322),(X(8),312)];poly(R);c.set_source_rgba(*rgb((222,188,130),1));c.fill()
    for i in range(24):
        u=14+i*2.6;d=abs((u-34)/42)**1.4;y0=30+rng.uniform(0,6)
        if rng.random()<.25+.75*d: traco(c,[(X(u),y0),(X(u)+rng.normal(0,1),170),(X(u),312-rng.uniform(0,6))],1.0+1.6*d,.8+1.6*d,.35+.5*d)
    traco(c,R+R[:1],4.4,4.4);traco(c,[(X(76),30),(X(88),44),(X(88),298),(X(76),312)],3.0,3.0)
    for y in(20,322):
        sg=-1 if y<100 else 1;K_=[(X(26),y),(X(24),y+sg*9),(X(34),y+sg*17),(X(50),y+sg*17),(X(58),y+sg*9),(X(56),y)];poly(K_);c.set_source_rgba(*rgb((150,98,50),1));c.fill();traco(c,K_,3.6,3.6)
        for i in range(6): traco(c,[(X(30+i*4.6),y+sg*2),(X(31+i*4.4),y+sg*14)],1.6,1.2,.8)
# estrela dos ventos no alto
sx=480;sy=float(np.interp(480,top[:,0],top[:,1]))-1;n=8
for q in (0,1):
    for i in range(4):
        a=i*math.pi/2+(math.pi/4 if q==0 else 0);R=(27 if q==0 else 44);r=11;P1=[(sx,sy),(sx+r*math.cos(a-math.pi/4),sy+r*math.sin(a-math.pi/4)),(sx+R*math.cos(a),sy+R*math.sin(a))];P2=[(sx,sy),(sx+r*math.cos(a+math.pi/4),sy+r*math.sin(a+math.pi/4)),(sx+R*math.cos(a),sy+R*math.sin(a))]
        for P,co in ((P1,(240,218,170)),(P2,(178,72,36) if q else (120,78,44))): poly(P);c.set_source_rgba(*rgb(co,1));c.fill();traco(c,P+P[:1],2.2,2.2)
c.arc(sx,sy,5,0,7);c.set_source_rgba(*rgb((240,218,170),1));c.fill();traco(c,[(sx+5*math.cos(a),sy+5*math.sin(a)) for a in np.linspace(0,6.3,18)],2,2)
A=arr(s);al=A[...,3:]/255;tex=np.array(Image.open('/home/claude/minhacampanha/assets/papel-terra.webp').convert('RGB')).astype(np.float32)[300:300+H,400:400+W];m=tex/np.array([241,215,163.]);rg=np.where(al>.003,A[...,:3]/np.maximum(al,1e-3),0)*np.clip(m,.72,1.12)
o=np.dstack([np.clip(rg,0,255),A[...,3]]).astype(np.uint8);im=Image.fromarray(o,'RGBA');im.save('/home/claude/minhacampanha/assets/cartela.webp',quality=88);b=Image.new('RGBA',(W,H),(150,120,80,255));b.alpha_composite(im);b.save('cart.png')
