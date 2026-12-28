# cartela do título à grega: mesmo pergaminho de ../cartela.py, com grega na moldura, coroa de oliveira no alto e ramos nos cantos
import os,sys
ARTE=os.path.dirname(os.path.abspath(__file__));FE=os.path.join(ARTE,'..');RAIZ=os.path.join(FE,'..');PROVA=os.environ.get('PROVA','/tmp/prova-icaro');OUT=os.path.join(RAIZ,'mundos/icaro/assets')
SO_FIGURAS=True;exec(open(os.path.join(ARTE,'arte-figuras.py')).read());pinta=tr
p=open(FE+'/picos.py').read();exec(p[p.index('def traco('):p.index('def monte(')]);rng=np.random.default_rng(12)
W,H=960,340;s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W*2,H*2);c=cairo.Context(s);c.scale(2,2);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
S=open(FE+'/cartela.py').read();a=S.index('def poly(');b=S.index('def folha(');exec(S[a:b]);exec(S[S.index('# folha de papel'):S.index('for off,w in(')])
# moldura: dois fios e a grega entre eles, em cima e embaixo
for off,w in((13,2.2),(36,1.5)): q=np.array([[128,46+off+4],[832,46+off+2],[830,300-off],[130,300-off+2],[128,46+off+4]],float);traco(c,q,w,w,.9)
def grega(x0,x1,y,h,cima=1):
    n=int((x1-x0)/(h*1.5));p=(x1-x0)/n;f=lambda u,v:(u,y+h*v if cima>0 else y-h*v)
    for i in range(n):
        x=x0+i*p;P=[f(x,1),f(x,0),f(x+p*.78,0),f(x+p*.78,.70),f(x+p*.30,.70),f(x+p*.30,.36),f(x+p*.52,.36)];traco(c,P,1.9,1.9,.72);traco(c,[f(x,1),f(x-p*.02,1)],1.9,1.9,.72)
        if i: traco(c,[f(x-p*.0,1),f(x,1)],1.9,1.9,.72)
grega(150,424,67,11);grega(537,812,66,11);grega(214,748,281,11,-1)
exec(S[S.index('# rolos'):S.index('# sol nascente')])
def folhas(P,n=9,r=13,w=2.6,cor=(150,152,92),azeit=()):
    Q=curv(P,14);pinta(c,Q,w+1.6,w*.7);pinta(c,Q,w*.5,w*.2,col=(150,112,66));L=len(Q)
    for i in range(n):
        j=int((i+.6)/n*(L-1));p=Q[j];d=Q[min(j+2,L-1)]-Q[max(j-2,0)];a=math.atan2(d[1],d[0]);R=r*(1-.38*i/n)
        for k in(-1,1):
            q=a+k*rng.uniform(.6,.85);e=np.array([math.cos(q),math.sin(q)]);m=np.array([-e[1],e[0]]);z=p+e*R*1.75;F=[p,p+e*R*.5+m*R*.30,p+e*R*1.1+m*R*.26,z,p+e*R*1.1-m*R*.26,p+e*R*.5-m*R*.30,p];F=curv(F,5);pol(c,F);c.set_source_rgba(*rgb(mix(cor,(238,226,176),.42 if k<0 else .08)));c.fill();pinta(c,F,1.9,1.9);pinta(c,[p+e*R*.25,p+e*R*1.4],1.0,.7,al=.7)
        if i in azeit:
            k=1 if i%2 else -1;o=p+np.array([-math.sin(a),math.cos(a)])*k*R*.72;c.save();c.translate(*o);c.rotate(a);c.scale(5.6,4.4);c.arc(0,0,1,0,7);c.restore();c.set_source_rgba(*rgb((92,58,44)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.7);c.stroke();c.arc(o[0]-1.6,o[1]-1.5,1.1,0,7);c.set_source_rgba(*rgb((226,200,160)));c.fill()
    d=Q[-1]-Q[-4];d=d/np.hypot(*d);m=np.array([-d[1],d[0]]);z=Q[-1]+d*r*1.1;F=curv([Q[-1],Q[-1]+d*r*.4+m*r*.2,z,Q[-1]+d*r*.4-m*r*.2,Q[-1]],5);pol(c,F);c.set_source_rgba(*rgb(mix(cor,(238,226,176),.3)));c.fill();pinta(c,F,1.8,1.8)
# coroa de oliveira com a estrela dos ventos
sx=480;sy=48
c.arc(sx,sy,30,0,7);c.set_source_rgba(*rgb((240,218,170)));c.fill()
for k in(-1,1): folhas([(sx+k*3,sy+34),(sx+k*24,sy+25),(sx+k*33,sy+4),(sx+k*26,sy-17),(sx+k*13,sy-28)],7,9.5,2.2,azeit=(1,4))
pinta(c,[(sx-7,sy+38),(sx,sy+33),(sx+7,sy+38)],3.4,2)
for i in range(16):
    a=i*math.pi/8-math.pi/2;R=20 if i%4==0 else 14 if i%2==0 else 9;e=np.array([math.cos(a),math.sin(a)]);m=np.array([-e[1],e[0]]);o=np.array([sx,sy]);q=3.6 if i%2==0 else 2
    if i%2: pinta(c,[o+e*7,o+e*R],1.4,.9,al=.8);continue
    pol(c,[o,o+e*5+m*q,o+e*R]);c.set_source_rgba(*rgb((178,72,36)));c.fill();pol(c,[o,o+e*5-m*q,o+e*R]);c.set_source_rgba(*rgb((226,140,84)));c.fill();pinta(c,[o+e*5+m*q,o+e*R,o+e*5-m*q],1.5,1.5)
c.arc(sx,sy,3.4,0,7);c.set_source_rgba(*rgb((236,190,96)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.6);c.stroke()
# ramos nos cantos de baixo
for k,x in((1,104),(-1,856)): folhas([(x-k*4,312),(x+k*22,296),(x+k*54,291),(x+k*86,297)],8,12.5,2.8,azeit=(1,3,5));folhas([(x+k*2,306),(x+k*4,280),(x+k*14,256),(x+k*13,236)],6,10.5,2.4,azeit=(2,))
A=np.array(Image.fromarray(np.frombuffer(s.get_data(),np.uint8).reshape(H*2,s.get_stride()//4,4)[:,:W*2][...,[2,1,0,3]].copy(),'RGBa').convert('RGBA').resize((W,H),Image.LANCZOS)).astype(np.float32)
tex=np.array(Image.open(RAIZ+'/assets/papel-terra.webp').convert('RGB')).astype(np.float32)[300:300+H,400:400+W];m=tex/np.array([241,215,163.]);o=np.dstack([np.clip(A[...,:3]*np.clip(m,.72,1.12),0,255),A[...,3]]).astype(np.uint8);im=Image.fromarray(o,'RGBA');im.save(OUT+'/cartela.webp',quality=88)
b=Image.new('RGBA',(W,H+130),(228,205,155,255));b.alpha_composite(im);q=im.resize((336,119),Image.LANCZOS);b.alpha_composite(q,(300,345));b.convert('RGB').save(PROVA+'/cart.png')
