# árvores de perto, a pena e aguada, para o 3D (viradas sempre para a câmera)
import cairocffi as cairo,numpy as np,math,json,cv2,os
from PIL import Image
OUT='/home/claude/minhacampanha/assets';rng=np.random.default_rng(21);INK=(54,28,12);C=192;K=256/192;CP=256
def rgb(c,a=1): return [c[0]/255,c[1]/255,c[2]/255,a]
def surf(w=CP,h=CP):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);c=cairo.Context(s);c.scale(K,K);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND);return s,c
def arr(s):
    w,h=s.get_width(),s.get_height();b=np.frombuffer(s.get_data(),np.uint8).reshape(h,s.get_stride()//4,4)[:,:w].astype(np.float32);return b[...,[2,1,0,3]]
def tr(c,p,w0,w1,col=INK,al=.96):
    p=np.asarray(p,float);n=len(p)-1
    for i in range(n):
        c.set_source_rgba(*rgb(col,al));c.set_line_width(max(.6,(w0+(w1-w0)*i/n)*rng.uniform(.86,1.14)));c.move_to(*p[i]);c.line_to(*p[i+1]);c.stroke()
def pol(c,p): c.move_to(*p[0]);[c.line_to(*q) for q in p[1:]];c.close_path()
def mix(a,b,t): return tuple(a[i]*(1-t)+b[i]*t for i in range(3))
def lobo(cx,cy,rx,ry,n=9,am=.16):
    """contorno de copa: meias-luas emendadas"""
    P=[];ph=rng.uniform(0,6.28)
    for i in range(n):
        a0=ph+2*np.pi*i/n;a1=ph+2*np.pi*(i+1)/n;p0=np.array([cx+rx*math.cos(a0),cy+ry*math.sin(a0)]);p1=np.array([cx+rx*math.cos(a1),cy+ry*math.sin(a1)]);d=p1-p0;L=np.hypot(*d);nn=np.array([d[1],-d[0]])/L;h=L*rng.uniform(am,am*1.9)
        for t in np.linspace(0,1,8)[:-1]: P.append(p0+d*t+nn*h*math.sin(np.pi*t))
    return np.array(P)
def tronco(c,x,y0,y1,w,cor=(120,78,44),galhos=2,incl=0):
    e=[(x-w*.5,y1),(x-w*.36+incl*.5,(y0+y1)/2),(x-w*.28+incl,y0)];d=[(x+w*.28+incl,y0),(x+w*.38+incl*.5,(y0+y1)/2),(x+w*.55,y1)]
    pol(c,e+d);c.set_source_rgba(*rgb(cor));c.fill();tr(c,e,2.4,2.0);tr(c,d,2.6,3.2)
    for i in range(3): yy=y0+(y1-y0)*(.25+.24*i);tr(c,[(x+w*.05+incl*.4,yy),(x+w*.3+incl*.3,yy+5)],1.7,1.0,al=.8)
    for i in range(galhos):
        s=1 if i%2 else -1;yy=y0+(y1-y0)*rng.uniform(.05,.3);tr(c,[(x+incl*.8,yy+8),(x+s*w*.9+incl,yy-6),(x+s*w*1.7+incl,yy-18)],3.0,1.6)
def sombra(c,x,y,rx):
    c.save();c.translate(x+rx*.22,y);c.scale(1,.22);g=cairo.RadialGradient(0,0,1,0,0,rx);g.add_color_stop_rgba(0,*rgb((70,38,16),.50));g.add_color_stop_rgba(.6,*rgb((70,38,16),.26));g.add_color_stop_rgba(1,*rgb((70,38,16),0));c.set_source(g);c.arc(0,0,rx,0,7);c.fill();c.restore()
def massa(c,L,claro,escuro,luz=(-.5,-.75)):
    """lobos de trás para a frente, cada um com luz em cima à esquerda e hachura embaixo à direita"""
    for cx,cy,rx,ry in L:
        p=lobo(cx,cy,rx,ry,int(rng.integers(8,11)));pol(c,p);g=cairo.RadialGradient(cx+rx*luz[0]*.8,cy+ry*luz[1]*.8,rx*.12,cx,cy,max(rx,ry)*1.25);g.add_color_stop_rgba(0,*rgb(mix(claro,(255,250,226),.35)));g.add_color_stop_rgba(.45,*rgb(claro));g.add_color_stop_rgba(1,*rgb(escuro));c.set_source(g);c.fill_preserve();c.save();c.clip()
        for i in range(int(rx*ry/62)+3):
            a=rng.uniform(-.25,1.7);r=rng.uniform(.35,.96);x=cx+rx*r*math.cos(a);y=cy+ry*r*math.sin(a);l=rng.uniform(3.5,7.5);tr(c,[(x-l*.55,y-l*.15),(x,y+l*.32),(x+l*.55,y-l*.1)],1.7,1.1,al=.62)
        for i in range(3):
            a=rng.uniform(2.6,4.6);r=rng.uniform(.3,.75);x=cx+rx*r*math.cos(a);y=cy+ry*r*math.sin(a);l=rng.uniform(3,6);tr(c,[(x-l*.5,y),(x,y-l*.35),(x+l*.5,y)],1.4,.9,al=.42)
        c.restore();q=np.vstack([p,p[:1]])
        for i in range(len(q)-1):
            m=(q[i]+q[i+1])/2;k=((m[0]-cx)/rx*.6+(m[1]-cy)/ry*.8);c.set_source_rgba(*rgb(INK,.95));c.set_line_width(2.1+1.5*max(0,k)+rng.normal(0,.15));c.move_to(*q[i]);c.line_to(*q[i+1]);c.stroke()
def folhosa(claro,escuro,alt=1.,larg=1.):
    s,c=surf();b=178;sombra(c,96,b,52*larg);tronco(c,96,112,b,13,galhos=2);W=50*larg;top=96-64*alt
    L=[(96-W*.62,92,W*.52,30*alt),(96+W*.62,94,W*.52,30*alt),(96-W*.30,72,W*.56,32*alt),(96+W*.34,72,W*.56,32*alt),(96+rng.uniform(-8,8),top+30*alt,W*.60,31*alt),(96-W*.12,104,W*.46,22*alt),(96+W*.30,106,W*.42,20*alt)]
    massa(c,[(x+rng.normal(0,3),y+rng.normal(0,2.5),rx*rng.uniform(.92,1.08),ry*rng.uniform(.92,1.08)) for x,y,rx,ry in L],claro,escuro);return arr(s)
def pinheiro(claro,escuro):
    """matsu: tronco torto e nuvens de agulhas"""
    s,c=surf();b=178;sombra(c,96,b,46);k=rng.choice([-1,1]);T=[(96,b),(96+k*9,146),(96-k*5,112),(96+k*8,78),(96+k*2,48)]
    t=np.linspace(0,1,24);px=np.interp(t,np.linspace(0,1,5),[p[0] for p in T]);py=np.interp(t,np.linspace(0,1,5),[p[1] for p in T]);px=cv2.GaussianBlur(px.astype(np.float32).reshape(1,-1),(0,0),1.6).ravel();w=np.linspace(12,4,24)
    for i in range(23): c.set_source_rgba(*rgb(INK));c.set_line_width(w[i]+3.6);c.move_to(px[i],py[i]);c.line_to(px[i+1],py[i+1]);c.stroke()
    for i in range(23): c.set_source_rgba(*rgb((136,86,48)));c.set_line_width(max(1,w[i]-.6));c.move_to(px[i]-.8,py[i]);c.line_to(px[i+1]-.8,py[i+1]);c.stroke()
    N=[(96-k*40,122,30,11),(96+k*42,108,31,12),(96-k*36,86,28,11),(96+k*30,70,27,11),(96-k*14,54,27,11),(96+k*6,34,24,12)]
    for x,y,rx,ry in N: tr(c,[(np.interp(y+8,py[::-1],px[::-1]),y+12),((x+96)/2,y+7),(x,y+3)],4,2.2)
    for x,y,rx,ry in N:
        p=lobo(x,y,rx*rng.uniform(.9,1.1),ry,10,.22);p[:,1]=np.where(p[:,1]>y+ry*.45,y+ry*.45+(p[:,1]-y-ry*.45)*.3,p[:,1]);pol(c,p);g=cairo.LinearGradient(0,y-ry,0,y+ry);g.add_color_stop_rgba(0,*rgb(mix(claro,(255,250,226),.25)));g.add_color_stop_rgba(1,*rgb(escuro));c.set_source(g);c.fill_preserve();c.save();c.clip()
        for i in range(17): xx=x+rng.uniform(-rx,rx);yy=y+rng.uniform(-.4,1)*ry;tr(c,[(xx,yy),(xx+rng.normal(0,1.6),yy-rng.uniform(4,7))],1.5,.9,al=.7)
        c.restore();tr(c,np.vstack([p,p[:1]]),2.5,2.5)
    return arr(s)
def cedro(claro,escuro,larg=1.):
    """sugi: conífera alta em andares"""
    s,c=surf();b=180;sombra(c,96,b,34*larg);tronco(c,96,150,b,9,galhos=0);n=7;top=12
    for i in range(n-1,-1,-1):
        y0=top+(150-top)*(i/n)**.92;y1=top+(158-top)*((i+1.45)/n)**.92;w=(9+37*larg*((i+1)/n)**.86);m=7;P=[(96,y0-3)]
        R=[];L=[]
        for j in range(m+1):
            t=j/m;x=w*(1-2*t);yy=y1+(5 if j%2 else -4)+abs(x/w)*-5+rng.normal(0,1);R.append((96+x,yy))
        P=[(96,y0-3),(96+w*.45,(y0+y1)/2-1)]+R+[(96-w*.45,(y0+y1)/2-1)];pol(c,P);g=cairo.LinearGradient(96-w,0,96+w,0);g.add_color_stop_rgba(0,*rgb(mix(claro,(255,250,226),.22)));g.add_color_stop_rgba(.45,*rgb(claro));g.add_color_stop_rgba(1,*rgb(escuro));c.set_source(g);c.fill_preserve();c.save();c.clip()
        for j in range(int(5+w*.24)):
            x=96+w*rng.uniform(-.15,.95);yy=rng.uniform(y0+4,y1);l=rng.uniform(5,10);tr(c,[(x,yy-l*.5),(x+2.2,yy+l*.5)],1.7,1.0,al=.72)
        c.restore();tr(c,[P[0],P[1],P[2]],2.4,2.9);tr(c,R,2.8,2.4);tr(c,[P[-1],P[0]],2.2,2.2);tr(c,[R[-1],P[-1]],2.3,2.2)
    return arr(s)
def bambu(claro,escuro):
    """touceira de bambu: colmos verdes com nos e tufos de folhas claras no alto"""
    s,c=surf();b=178;sombra(c,96,b,40);H=[]
    for i in rng.permutation(7):
        x=96+(i-3)*8.5+rng.normal(0,2);d=(i-3)*rng.uniform(4,8);h=rng.uniform(104,140);P=[(x,b-rng.uniform(0,4)),(x+d*.25,b-h*.5),(x+d,b-h)];H.append(P);tr(c,P,7.4,4.6);tr(c,P,5.0,2.8,col=mix((168,176,104),(128,140,74),rng.random()*.8))
        for j in range(5): t=.12+.17*j;xx=np.interp(t,[0,.5,1],[p[0] for p in P]);yy=np.interp(t,[0,.5,1],[p[1] for p in P]);tr(c,[(xx-3.2,yy),(xx+3.2,yy)],1.5,1.5,al=.8)
    for P in H:
        x,y=P[2];massa(c,[(x+rng.normal(0,4),y+rng.uniform(0,8),rng.uniform(13,18),rng.uniform(9,12)),(x*.7+P[1][0]*.3+rng.normal(0,7),y+rng.uniform(22,38),rng.uniform(11,15),rng.uniform(7,10))],claro,escuro)
    return arr(s)
def arbusto(claro,escuro):
    s,c=surf();sombra(c,96,176,40);massa(c,[(74,152,25,20),(118,154,26,19),(96,142,28,23),(96,162,30,14)],claro,escuro);return arr(s)
def capim():
    s,c=surf();b=176
    for i in range(24):
        x=96+rng.normal(0,20);d=(x-96)*.5+rng.normal(0,7);h=rng.uniform(26,62);p=[(x,b+rng.normal(0,3)),(x+d*.35,b-h*.6),(x+d,b-h)];tr(c,p,4.0,1.6,al=.9,col=(120,90,48));tr(c,p,2.6,.8,al=.95,col=mix((196,170,98),(150,140,74),rng.random()))
    return arr(s)
def junco():
    """moita de junco num espelho d'agua: folhas verde-oliva curvas e poucas espigas"""
    s,c=surf();b=172;c.save();c.translate(96,b);c.scale(1,.24);c.arc(0,0,50,0,7);c.set_source_rgba(*rgb((134,156,152),.85));c.fill_preserve();c.restore();c.set_source_rgba(*rgb(INK,.55));c.set_line_width(1.4);c.stroke()
    for i in range(20):
        x=96+rng.normal(0,15);d=(x-96)*.8+rng.normal(0,9);h=rng.uniform(26,66);p=[(x,b+rng.normal(0,2)),(x+d*.25,b-h*.55),(x+d,b-h*rng.uniform(.82,1))];tr(c,p,5.2,2.0);tr(c,p,3.0,.9,col=mix((150,160,92),(104,116,62),rng.random()))
    for i in range(3): x=96+rng.normal(0,16);d=rng.normal(0,6);h=rng.uniform(56,76);tr(c,[(x,b),(x+d,b-h)],2.4,1.6,col=(110,104,58));tr(c,[(x+d*.9,b-h+2),(x+d*1.05,b-h-12)],6.4,5.6,col=(134,86,48))
    for y,l in((b+4,40),(b+9,22)): tr(c,[(96-l,y),(96,y+1.5),(96+l,y)],1.8,1.2,al=.6)
    return arr(s)
def susuki():
    """capim-dos-pampas: hastes altas com pluma clara"""
    s,c=surf();b=176
    for i in range(15): x=96+rng.normal(0,13);d=(x-96)*1.0+rng.normal(0,9);h=rng.uniform(26,50);p=[(x,b),(x+d*.35,b-h*.7),(x+d,b-h*.9)];tr(c,p,4.2,1.6,col=(116,92,48));tr(c,p,2.6,.8,col=(178,166,98))
    for i in range(7):
        x=96+rng.normal(0,11);d=(x-96)*1.1+rng.normal(0,7);h=rng.uniform(62,92);q=(x+d,b-h);tr(c,[(x,b),(x+d*.4,b-h*.55),q],2.6,1.6,col=(140,110,58));p=[q,(q[0]+d*.16+2,q[1]-10),(q[0]+d*.42+5,q[1]-17)];tr(c,p,9.5,3.4,col=(128,92,50));tr(c,p,7.0,2.0,col=(240,224,184))
    return arr(s)
def higanbana():
    """flores vermelhas de outono, em moita"""
    s,c=surf();b=176
    for i in range(12): x=96+rng.normal(0,20);h=rng.uniform(12,24);tr(c,[(x,b),(x+rng.normal(0,6),b-h)],3.0,1.2,col=(132,132,72))
    for i in range(9):
        x=96+rng.normal(0,22);h=rng.uniform(26,46);y=b-h+rng.uniform(-3,3);tr(c,[(x,b),(x+1,y)],2.4,1.8,col=(116,110,56))
        for a in np.linspace(.2,2.94,6): tr(c,[(x,y),(x+7.5*math.cos(a),y-7.5*math.sin(a)-1)],3.6,2.2,col=(104,30,16))
        for a in np.linspace(.2,2.94,6): tr(c,[(x,y),(x+7*math.cos(a),y-7*math.sin(a)-1)],2.2,1.2,col=(206,74,42))
    return arr(s)
def pedra():
    s,c=surf();sombra(c,96,174,40)
    for x,y,r in((118,162,20),(80,158,28)):
        t=np.linspace(np.pi,2*np.pi,8);p=[(x+r*1.15*math.cos(a)*rng.uniform(.9,1.1),y+14+r*1.25*math.sin(a)*rng.uniform(.85,1.12)) for a in t];pol(c,p);g=cairo.LinearGradient(x-r,0,x+r,0);g.add_color_stop_rgba(0,*rgb((238,220,180)));g.add_color_stop_rgba(1,*rgb((168,132,92)));c.set_source(g);c.fill();tr(c,p,3.2,3.6)
        for i in range(6): xx=x+r*rng.uniform(.1,.85);yy=y+rng.uniform(-8,10);tr(c,[(xx,yy-6),(xx-2,yy+6)],1.9,1.1,al=.75)
    return arr(s)
def fumo(r):
    s,c=surf()
    for i in range(5):
        a=rng.uniform(0,6.28);x=96+24*math.cos(a)*(i>0);y=96+18*math.sin(a)*(i>0);p=lobo(x,y,r*rng.uniform(.62,.9),r*rng.uniform(.52,.76),9,.2);pol(c,p);c.set_source_rgba(*rgb((236,218,180),.96));c.fill();k=int(rng.integers(0,len(p)));tr(c,np.roll(p,-k,axis=0)[:int(len(p)*.55)],3.2,1.8,al=.75)
    return arr(s)

PAREDE=(240,222,182);PAR2=(196,160,112);TELHA=(112,92,78);TEL2=(66,50,42);MAD=(140,92,52);MAD2=(92,56,30);PEDRA=(206,186,150);PED2=(146,116,84);VERM=(176,66,34);PALHA=(206,170,104);PAL2=(142,104,54)
def face(c,p,a,b=None,w=2.4):
    pol(c,p)
    if b is None: c.set_source_rgba(*rgb(a))
    else:
        x=[q[0] for q in p];g=cairo.LinearGradient(min(x),0,max(x),0);g.add_color_stop_rgba(0,*rgb(a));g.add_color_stop_rgba(1,*rgb(b));c.set_source(g)
    c.fill();tr(c,list(p)+[p[0]],w,w)
def telhado(c,x,y,w,h,cor=TELHA,cor2=TEL2,bico=7,cume=.42,fio=True):
    """telhado japonês: beiral curvo que sobe nas pontas. y = beiral"""
    t=np.linspace(0,1,9);e=[(x-w-bico*.4+ (w*(1-cume))*u, y-5*(1-u)**3*1.2-h*(u**1.35)) for u in t];d=[(2*x-p[0],p[1]) for p in e][::-1];base=[(x+w+bico*.4-(2*w+bico*.8)*u,y+3.2*math.sin(math.pi*u)) for u in np.linspace(0,1,9)]
    P=e+d+base[1:-1];pol(c,P);g=cairo.LinearGradient(x-w,y-h,x+w,y);g.add_color_stop_rgba(0,*rgb(mix(cor,(255,246,220),.22)));g.add_color_stop_rgba(1,*rgb(cor2));c.set_source(g);c.fill_preserve();c.save();c.clip()
    n=int(w/4.4)
    for i in range(n+1):
        u=(i+.5)/(n+1)*2-1;x0=x+u*w*cume;x1=x+u*(w+2);tr(c,[(x0,y-h),(x0+(x1-x0)*.45,y-h*.38),(x1,y+3)],1.5,1.7,al=.62)
    c.restore();tr(c,P+[P[0]],2.7,2.7)
    if fio: tr(c,[(x-w*cume-3,y-h-1),(x,y-h+.6),(x+w*cume+3,y-h-1)],4.6,4.6)
def janelas(c,x,y,w,h,n):
    for i in range(n):
        xx=x-w+(2*w)*(i+.5)/n;c.rectangle(xx-w/n*.42,y,w/n*.84,h);c.set_source_rgba(*rgb((78,46,26)));c.fill()
        for j in(-1,0,1): tr(c,[(xx+j*w/n*.28,y),(xx+j*w/n*.28,y+h)],1.2,1.2,col=(214,184,132),al=.8)
def base_pedra(c,x,y0,y1,w0,w1):
    P=[(x-w0,y0),(x-w0-(w1-w0)*.35,(y0+y1)/2),(x-w1,y1),(x+w1,y1),(x+w0+(w1-w0)*.35,(y0+y1)/2),(x+w0,y0)];pol(c,P);g=cairo.LinearGradient(x-w1,0,x+w1,0);g.add_color_stop_rgba(0,*rgb(PEDRA));g.add_color_stop_rgba(1,*rgb(PED2));c.set_source(g);c.fill_preserve();c.save();c.clip();h=7
    for r in range(int((y1-y0)/h)+1):
        y=y0+r*h;tr(c,[(x-w1,y),(x,y+rng.normal(0,.8)),(x+w1,y)],1.3,1.3,al=.6)
        for i in range(int(w1/5)): xx=x-w1+i*10+(r%2)*5+rng.normal(0,1);tr(c,[(xx,y),(xx+.6,y+h)],1.2,1.2,al=.55)
    c.restore();tr(c,P+[P[0]],2.7,2.7)
def casa(tipo=0,w=30):
    s,c=surf();b=172;sombra(c,96,b,w*1.35);h=22;face(c,[(96-w*.82,b-h),(96+w*.82,b-h),(96+w*.82,b),(96-w*.82,b)],PAREDE,PAR2);janelas(c,96-w*.34,b-h+6,w*.36,10,2);c.rectangle(96+w*.26,b-h+4,w*.34,h-4);c.set_source_rgba(*rgb(MAD2));c.fill();tr(c,[(96+w*.43,b-h+4),(96+w*.43,b)],1.6,1.6)
    if tipo==0: telhado(c,96,b-h+3,w,30,PALHA,PAL2,3,.34)
    elif tipo==1: telhado(c,96,b-h+3,w,20)
    else: telhado(c,96,b-h+3,w,15);face(c,[(96-w*.46,b-h-22),(96+w*.46,b-h-22),(96+w*.46,b-h-10),(96-w*.46,b-h-10)],PAREDE,PAR2,2);janelas(c,96,b-h-20,w*.36,7,3);telhado(c,96,b-h-20,w*.62,14)
    return arr(s)
def castelo(andares=4,w=50,cor=TELHA,cor2=TEL2):
    s,c=surf();b=180;sombra(c,96,b,w*1.4);ph=26 if andares>3 else 20;base_pedra(c,96,b-ph,b,w*.84,w*1.06);y=b-ph;ww=w*.80
    for i in range(andares):
        h=17-i*1.4;face(c,[(96-ww,y-h),(96+ww,y-h),(96+ww,y),(96-ww,y)],PAREDE,PAR2,2.2);janelas(c,96,y-h+6,ww*.82,6.5,max(3,int(ww/7)));y-=h;ul=i==andares-1;rh=(19 if ul else 11.5);telhado(c,96,y+2.5,ww+7.5,rh,cor,cor2,7,.40 if ul else .80,ul)
        if not ul and i%2==0: q=ww*.34;P=[(96-q,y+1),(96,y-12),(96+q,y+1)];pol(c,P);c.set_source_rgba(*rgb(PAREDE));c.fill();tr(c,P,3.2,3.2,col=cor2);tr(c,P,1.6,1.6)
        y-=rh-3 if not ul else 0;ww*=.80
    yt=y-19+1
    for k in(-1,1): xx=96+k*(ww/.8+7.5)*.40;tr(c,[(xx,yt),(xx+k*3,yt-7),(xx+k*8,yt-9)],3.2,1.6,col=(168,118,40));tr(c,[(xx,yt),(xx+k*3,yt-7),(xx+k*8,yt-9)],1.2,.8)
    return arr(s)
def pagode():
    s,c=surf();b=180;sombra(c,96,b,38);base_pedra(c,96,b-8,b,30,33);y=b-8;w=24
    for i in range(5): h=13-i*.6;face(c,[(96-w,y-h),(96+w,y-h),(96+w,y),(96-w,y)],VERM if i%1==0 else PAREDE,(120,40,22),2);janelas(c,96,y-h+4,w*.6,5.5,2);y-=h;telhado(c,96,y+3,w+12,11,TELHA,TEL2,8,.62,i==4);y-=7;w*=.89
    tr(c,[(96,y-3),(96,y-30)],3.4,1.6);[tr(c,[(96-4.5+i*.6,y-9-i*4.5),(96+4.5-i*.6,y-9-i*4.5)],1.9,1.9) for i in range(4)];return arr(s)
def templo():
    s,c=surf();b=176;sombra(c,96,b,66);base_pedra(c,96,b-9,b,54,57);h=30;y=b-9;face(c,[(96-46,y-h),(96+46,y-h),(96+46,y),(96-46,y)],PAREDE,PAR2);c.rectangle(84,y-24,24,24);c.set_source_rgba(*rgb(MAD2));c.fill();tr(c,[(96,y-24),(96,y)],1.6,1.6)
    for i in range(5): xx=96-46+23*i;c.rectangle(xx-2.6,y-h,5.2,h);c.set_source_rgba(*rgb(VERM));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.6);c.stroke()
    telhado(c,96,y-h+3,60,40,TELHA,TEL2,12,.40);P=[(96-20,y-h+4),(96,y-h-12),(96+20,y-h+4)];pol(c,P);c.set_source_rgba(*rgb(PAREDE));c.fill();tr(c,P,4,4,col=TEL2);tr(c,P,1.8,1.8);return arr(s)
def torii():
    s,c=surf();b=178;sombra(c,96,b,50)
    for k in(-1,1): P=[(96+k*31-4.6,b),(96+k*28-3.8,84),(96+k*28+3.8,84),(96+k*31+4.6,b)];face(c,P,VERM,(122,40,20),2.3);c.rectangle(96+k*31-6.5,b-8,13,8);c.set_source_rgba(*rgb((52,34,26)));c.fill()
    face(c,[(56,98),(136,98),(136,106),(56,106)],VERM,(122,40,20),2.2);P=[(38,70)]+[(38+116*u,76-6*(2*u-1)**2) for u in np.linspace(0,1,9)]+[(152,82)]+[(152-112*u,88-6*(2*u-1)**2) for u in np.linspace(0,1,9)]+[(40,82)];face(c,P,VERM,(122,40,20),2.4);tr(c,[(36,69)]+[(36+120*u,75-6*(2*u-1)**2) for u in np.linspace(0,1,9)],5.4,5.4,col=(52,34,26));face(c,[(91,88),(101,88),(101,98),(91,98)],(210,170,90),None,1.8);return arr(s)
def ruina(v=0):
    """arranha-céus do mundo antigo, quebrados e tomados por mato"""
    s,c=surf();b=178;sombra(c,96,b,60)
    for x,w,h,l in((66,17,104,-3),(126,15,72,4),(97,20,146 if v==0 else 118,1.5)):
        n=6;tp=[(x-w+l+2*w*i/n,b-h+rng.uniform(-3,15)*(1 if i%2 else .3)) for i in range(n+1)];P=[(x-w,b)]+tp+[(x+w,b)];pol(c,P);g=cairo.LinearGradient(x-w,0,x+w,0);g.add_color_stop_rgba(0,*rgb((206,194,168)));g.add_color_stop_rgba(.55,*rgb((172,156,130)));g.add_color_stop_rgba(1,*rgb((112,92,72)));c.set_source(g);c.fill_preserve();c.save();c.clip();r=int(h/9)
        for j in range(r):
            for i in range(4):
                if rng.random()<.82: xx=x-w+l*(j/r)+3+i*(2*w-3)/4;yy=b-8-j*9;c.rectangle(xx,yy-5,(2*w-3)/4-3,5.4);c.set_source_rgba(*rgb((58,40,28),.88));c.fill()
        for i in range(3): xx=x+rng.uniform(-w,w);yy=b-h*rng.uniform(.3,.9);tr(c,[(xx,yy),(xx+4,yy+9),(xx-1,yy+17),(xx+5,yy+27)],1.8,1.0)
        c.restore();tr(c,P+[P[0]],2.7,2.7)
        for i in range(3): xx=tp[i*2][0];tr(c,[(xx,tp[i*2][1]),(xx+rng.normal(0,3),tp[i*2][1]-rng.uniform(5,12))],1.6,1.1)
    massa(c,[(58,170,17,10),(88,173,15,8),(128,171,18,10),(108,172,12,8)],(182,176,120),(108,104,62));
    for x,y in((84,b-62),(120,b-44),(72,b-86)): massa(c,[(x,y,9,6),(x+7,y+7,7,6)],(182,176,120),(108,104,62))
    return arr(s)
def tenda():
    s,c=surf();b=176;sombra(c,96,b,54)
    for x,w,h,co in((66,26,40,(214,186,132)),(130,24,36,(196,160,110)),(98,34,58,(230,206,156))): P=[(x,b-h),(x-w,b),(x+w,b)];pol(c,P);g=cairo.LinearGradient(x-w,0,x+w,0);g.add_color_stop_rgba(0,*rgb(co));g.add_color_stop_rgba(1,*rgb(mix(co,(110,66,34),.55)));c.set_source(g);c.fill();tr(c,P+[P[0]],2.8,2.8);pol(c,[(x,b-h*.8),(x-w*.26,b),(x+w*.26,b)]);c.set_source_rgba(*rgb((62,34,18)));c.fill();tr(c,[(x-4,b-h-7),(x+1,b-h+2)],2,2);tr(c,[(x+4,b-h-7),(x-1,b-h+2)],2,2)
    return arr(s)
def caverna(oni=False):
    s,c=surf();b=176;sombra(c,96,b,62);t=np.linspace(np.pi,2*np.pi,15);P=[(96+60*math.cos(a)*rng.uniform(.94,1.05),b-3+82*math.sin(a)*rng.uniform(.92,1.06)) for a in t];pol(c,P);g=cairo.LinearGradient(40,0,152,0);g.add_color_stop_rgba(0,*rgb((226,202,156)));g.add_color_stop_rgba(1,*rgb((140,102,66)));c.set_source(g);c.fill_preserve();c.save();c.clip()
    for i in range(26): x=rng.uniform(100,154);y=rng.uniform(100,b);tr(c,[(x+5,y-8),(x-3,y+7)],2.1,1.1,al=.8)
    c.restore();tr(c,P,3.6,3.6);t=np.linspace(np.pi,2*np.pi,12);Q=[(96+25*math.cos(a),b+44*math.sin(a)) for a in t];pol(c,Q);c.set_source_rgba(*rgb((38,20,10)));c.fill();tr(c,Q,2.6,2.6)
    if oni:
        for k in(-1,1): tr(c,[(96+k*24,102),(96+k*34,84),(96+k*32,62)],10,3,col=(232,214,172));tr(c,[(96+k*24,102),(96+k*34,84),(96+k*32,62)],2.2,1.4);c.arc(96+k*9,b-24,3.6,0,7);c.set_source_rgba(*rgb((214,74,26)));c.fill()
        for x in(78,87,105,114): pol(c,[(x-4,b-36+abs(x-96)*.7),(x+4,b-36+abs(x-96)*.7),(x,b-24+abs(x-96)*.7)]);c.set_source_rgba(*rgb((238,222,184)));c.fill()
    else:
        for x in(70,122): tr(c,[(x,b),(x,b-46)],6,5,col=MAD);tr(c,[(x-3,b),(x-3,b-46)],1.6,1.6);tr(c,[(x+3,b),(x+3,b-46)],1.6,1.6)
        tr(c,[(62,b-47),(130,b-47)],8,8,col=MAD);tr(c,[(62,b-51),(130,b-51)],2,2);tr(c,[(62,b-43),(130,b-43)],2,2)
    return arr(s)
def torre():
    s,c=surf();b=180;sombra(c,96,b,34);base_pedra(c,96,b-14,b,22,27)
    P=[(96-17,b-14),(96-12,b-92),(96+12,b-92),(96+17,b-14)];face(c,P,MAD,MAD2);[tr(c,[(96-16+i*.9,b-26-i*13),(96+16-i*.9,b-26-i*13)],1.7,1.7,al=.7) for i in range(5)];face(c,[(96-19,b-112),(96+19,b-112),(96+19,b-92),(96-19,b-92)],PAREDE,PAR2);janelas(c,96,b-108,15,9,3);telhado(c,96,b-109,27,20);return arr(s)
def porto():
    s,c=surf();b=172;c.save();c.translate(96,b-4);c.scale(1,.24);c.arc(0,0,66,0,7);c.set_source_rgba(*rgb((134,105,74),.7));c.fill();c.restore();H=[(38,b-26),(56,b-12),(80,b-4),(118,b-4),(142,b-14),(158,b-36),(138,b-26),(60,b-24)];face(c,H,MAD,MAD2,2.8);tr(c,[(48,b-20),(96,b-14),(148,b-24)],1.7,1.7,al=.7)
    for x,h,w in((82,92,25),(122,72,19)):
        tr(c,[(x,b-22),(x,b-28-h)],3.6,2.6);S_=[(x-w,b-32-h*.9),(x+w,b-36-h*.9),(x+w*1.08,b-36),(x-w*.96,b-33)];face(c,S_,(236,212,164),(188,146,96),2.4);[tr(c,[(x-w,b-33-h*.9*u),(x+w,b-36-h*.9*u)],2.2,2.2) for u in(.2,.4,.6,.8)]
    for y,l in((b+3,50),(b+9,32)): tr(c,[(96-l,y),(96,y+2),(96+l,y)],2.1,1.5,al=.7)
    return arr(s)
def tumulos():
    s,c=surf();b=176;sombra(c,96,b,52)
    for x,y,h in((62,b-4,52),(130,b-2,46),(96,b,76)): w=11 if h<60 else 14;face(c,[(x-w-5,y-9),(x+w+5,y-9),(x+w+5,y),(x-w-5,y)],PEDRA,PED2);face(c,[(x-w,y-9),(x-w+1,y-h),(x,y-h-7),(x+w-1,y-h),(x+w,y-9)],PEDRA,PED2);[tr(c,[(x-4,y-h+10+i*9),(x+4,y-h+11+i*9)],2.4,1.8) for i in range(3)]
    return arr(s)
def marco():
    s,c=surf();b=178;sombra(c,96,b,36);P=[(78,b),(74,b-46),(82,b-88),(96,b-104),(112,b-90),(118,b-44),(114,b)];face(c,P,(222,202,162),(142,110,78),3);tr(c,[(72,b-66),(96,b-60),(119,b-67)],7,7,col=(226,200,140));tr(c,[(72,b-66),(96,b-60),(119,b-67)],2,2)
    for x in(82,96,110): pol(c,[(x-4,b-61),(x+4,b-61),(x+1,b-52),(x+5,b-43),(x-3,b-46)]);c.set_source_rgba(*rgb((250,240,214)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.5);c.stroke()
    return arr(s)
def espadas():
    s,c=surf();b=178;sombra(c,96,b,46)
    for x0,x1 in((70,118),(122,74)): tr(c,[(x0,b),(x1,b-104)],6,5,col=(226,214,190));tr(c,[(x0-2.6,b),(x1-2.6,b-104)],1.8,1.6);tr(c,[(x0+2.6,b),(x1+2.6,b-104)],1.8,1.6);k=(x1-x0)/104;tr(c,[(x1-10,b-100-k*4),(x1+10,b-100+k*4)],7,7);tr(c,[(x1,b-104),(x1+k*30,b-134)],9,8,col=(120,40,24));tr(c,[(x1,b-104),(x1+k*30,b-134)],1.6,1.6)
    return arr(s)
def ponte():
    s,c=surf();b=172;sombra(c,96,b,66);t=np.linspace(0,1,13);f=lambda o:[(34+124*u,b-6-o-30*math.sin(math.pi*u)) for u in t];pol(c,f(0)+f(9)[::-1]);c.set_source_rgba(*rgb(MAD));c.fill();tr(c,f(0),2.6,2.6);tr(c,f(9),2.4,2.4);tr(c,f(26),4.6,4.6,col=VERM);tr(c,f(28),1.6,1.6);tr(c,f(24),1.6,1.6)
    for u in np.linspace(.04,.96,8): x=34+124*u;y=b-6-30*math.sin(math.pi*u);tr(c,[(x,y-9),(x,y-31)],5,5,col=VERM);tr(c,[(x-2.6,y-9),(x-2.6,y-31)],1.4,1.4);tr(c,[(x+2.6,y-9),(x+2.6,y-31)],1.4,1.4)
    return arr(s)
def sagrada():
    s=pinheiro((186,176,116),(104,96,56));return s
# ---- uso da terra: pomar, queimada, corte, bichos, salina, mina
def frutifera(claro,escuro,fruta,flor=False):
    s,c=surf();b=178;sombra(c,96,b,44);tronco(c,96,120,b,12,galhos=2);L=[(66,100,27,23),(126,102,27,23),(80,78,28,24),(114,78,28,24),(96,62,27,22),(96,104,30,20)];massa(c,[(x+rng.normal(0,2),y+rng.normal(0,2),a,b_) for x,y,a,b_ in L],claro,escuro)
    for i in range(34 if flor else 17):
        a=rng.uniform(0,6.28);r=rng.uniform(.1,.92);x=96+48*r*math.cos(a);y=86+34*r*math.sin(a);c.arc(x,y,rng.uniform(2.6,3.8) if flor else 4.2,0,7);c.set_source_rgba(*rgb(fruta if not flor or i%3 else (255,240,236)));c.fill_preserve();c.set_source_rgba(*rgb(INK,.5 if flor else .85));c.set_line_width(1.0 if flor else 1.5);c.stroke()
    return arr(s)
def queimada(v=0):
    s,c=surf();b=180;c.save();c.translate(96,b);c.scale(1,.2);c.arc(0,0,40,0,7);c.set_source_rgba(*rgb((40,28,22),.45));c.fill();c.restore();T=[(96,b),(93+v*6,130),(99-v*5,84),(95+v*4,34+v*18)]
    tr(c,T,15,4,col=(30,20,14));tr(c,T,10,2,col=(74,60,50))
    for y,k,l,h in ((126,1,34,30),(106,-1,38,34),(82,1,28,30),(66,-1,22,24),(50,1,14,18)):
        if v and y<60: continue
        P=[(96,y),(96+k*l*.55,y-h*.35),(96+k*l,y-h)];tr(c,P,7,2.6,col=(30,20,14));tr(c,P,4,1,col=(70,56,46));tr(c,[(96+k*l*.55,y-h*.35),(96+k*l*.95,y-h*.25)],3.4,1.6,col=(30,20,14))
    for i in range(6): x=96+rng.uniform(-5,5);y=rng.uniform(100,168);c.arc(x,y,1.5,0,7);c.set_source_rgba(*rgb((206,98,40),.9));c.fill()
    return arr(s)
def toco(v=0):
    s,c=surf();b=174;sombra(c,96,b,44);w=30+v*7;h=34-v*8;e=[(96-w-12,b),(96-w-1,b-10),(96-w,b-h)];d=[(96+w,b-h),(96+w+1,b-9),(96+w+13,b)];pol(c,e+d+[(96+w*.3,b-5),(96-w*.25,b+3)]);c.set_source_rgba(*rgb((134,90,54)));c.fill();tr(c,e,3,3);tr(c,d,3.2,3.4);tr(c,[(96-w-12,b),(96-w*.25,b+3),(96+w*.3,b-5),(96+w+13,b)],2.6,2.6)
    for x in(-.6,-.2,.25,.65): tr(c,[(96+w*x,b-h+12),(96+w*x*1.1,b-6)],2,1.4,al=.7)
    for r,cor in((1,(228,196,142)),(.66,(206,166,110)),(.34,(228,196,142))):
        c.save();c.translate(96,b-h);c.scale(1,.36);c.arc(0,0,w*r,0,7);c.restore();c.set_source_rgba(*rgb(cor));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.8 if r==1 else 1.4);c.stroke()
    if v: tr(c,[(96+16,b-h-6),(96+42,b-h-50)],5,5,col=(150,104,62));tr(c,[(96+13,b-h-6),(96+39,b-h-50)],1.6,1.6);tr(c,[(96+19,b-h-5),(96+45,b-h-49)],1.6,1.6);pol(c,[(96+6,b-h-2),(96+12,b-h-20),(96+28,b-h-10),(96+20,b-h+3)]);c.set_source_rgba(*rgb((176,178,172)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.4);c.stroke()
    return arr(s)
def toras():
    s,c=surf();b=176;sombra(c,96,b,66)
    for x,y in((52,b-14),(82,b-14),(112,b-14),(67,b-38),(97,b-38),(82,b-62)):
        P=[(x,y-14),(x+46,y-26),(x+46,y+2),(x,y+14)];pol(c,P);g=cairo.LinearGradient(0,y-24,0,y+14);g.add_color_stop_rgba(0,*rgb((176,126,80)));g.add_color_stop_rgba(1,*rgb((104,66,38)));c.set_source(g);c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.4);c.stroke();tr(c,[(x+14,y-6),(x+40,y-13)],1.5,1.2,al=.7)
        for r,cor in((14,(232,202,150)),(8,(208,168,112)),(3,(232,202,150))): c.arc(x,y,r,0,7);c.set_source_rgba(*rgb(cor));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.4 if r==14 else 1.2);c.stroke()
    return arr(s)
def bicho(tipo):
    s,c=surf();b=172;sombra(c,96,b,50);cor,esc={'boi':((150,98,60),(92,56,34)),'cavalo':((186,140,92),(112,74,44)),'ovelha':((244,234,206),(196,178,140))}[tipo];pern=dict(boi=34,cavalo=48,ovelha=24)[tipo];y0=b-pern
    for x in(62,76,114,128): tr(c,[(x,y0-8),(x+(1 if x<96 else -1),b-14),(x,b)],10,7,col=INK);tr(c,[(x,y0-8),(x+(1 if x<96 else -1),b-14),(x,b)],6,3.6,col=esc if x in(76,128) else cor)
    if tipo=='ovelha':
        p=lobo(94,y0-20,42,28,12,.24);pol(c,p);g=cairo.RadialGradient(80,y0-36,4,94,y0-18,48);g.add_color_stop_rgba(0,*rgb((255,250,232)));g.add_color_stop_rgba(1,*rgb(esc));c.set_source(g);c.fill();tr(c,np.vstack([p,p[:1]]),2.6,2.8);[tr(c,[(x,y),(x+5,y+4),(x+10,y)],1.7,1.3,al=.6) for x,y in((70,y0-26),(90,y0-14),(106,y0-28),(82,y0-6),(112,y0-12))]
        pol(c,[(128,y0-38),(150,y0-34),(158,y0-20),(148,y0-14),(130,y0-20)]);c.set_source_rgba(*rgb((92,70,54)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.6);c.stroke()
    else:
        k=0 if tipo=='boi' else 6;C_=[(48,y0-30-k),(60,y0-46-k),(98,y0-42-k),(126,y0-52-k),(138,y0-30),(130,y0-4),(96,y0+4),(60,y0),(48,y0-10)]
        t=np.linspace(0,1,64,endpoint=False);q=np.array(C_);n=len(q);P=[]
        for u in t: i=int(u*n);f=u*n-i;a,b0,c0,d0=[q[(i+j)%n] for j in(-1,0,1,2)];P.append(.5*((2*b0)+(-a+c0)*f+(2*a-5*b0+4*c0-d0)*f*f+(-a+3*b0-3*c0+d0)*f**3))
        P=np.array(P);pol(c,P);g=cairo.LinearGradient(0,y0-52,0,y0+6);g.add_color_stop_rgba(0,*rgb(mix(cor,(255,244,214),.3)));g.add_color_stop_rgba(1,*rgb(esc));c.set_source(g);c.fill();tr(c,np.vstack([P,P[:1]]),2.8,2.8)
        if tipo=='boi':
            H=[(130,y0-50),(152,y0-52),(168,y0-34),(162,y0-22),(140,y0-26)];pol(c,H);c.set_source_rgba(*rgb(cor));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.8);c.stroke();tr(c,[(146,y0-52),(142,y0-68),(152,y0-76)],6,2.4,col=INK);tr(c,[(146,y0-53),(143,y0-67),(151,y0-74)],3,1,col=(238,222,184));tr(c,[(134,y0-48),(124,y0-42)],5,3);tr(c,[(48,y0-30),(40,y0-8),(42,b-18)],3.4,4.4)
            pol(c,[(76,y0-44),(94,y0-42),(98,y0-22),(82,y0-16),(72,y0-28)]);c.set_source_rgba(*rgb((238,222,190)));c.fill()
        else:
            H=[(118,y0-50),(138,y0-92),(150,y0-96),(172,y0-74),(168,y0-64),(150,y0-72),(138,y0-34)];pol(c,H);c.set_source_rgba(*rgb(cor));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.8);c.stroke();tr(c,[(144,y0-95),(142,y0-108)],5,2)
            for i in range(7): tr(c,[(142-i*4,y0-94+i*8),(128-i*4,y0-86+i*8)],5,2,col=(70,42,24))
            tr(c,[(48,y0-32),(34,y0-16),(36,b-22)],9,4,col=(70,42,24))
    return arr(s)
def espantalho():
    s,c=surf();b=178;sombra(c,96,b,30);tr(c,[(96,b),(97,b-104)],7,6,col=INK);tr(c,[(96,b),(97,b-104)],4,3,col=(150,104,62));tr(c,[(48,b-78),(96,b-82),(146,b-74)],7,6,col=INK);tr(c,[(48,b-78),(96,b-82),(146,b-74)],4,3,col=(150,104,62))
    P=[(60,b-88),(134,b-86),(130,b-66),(116,b-64),(120,b-34),(108,b-40),(98,b-30),(86,b-40),(74,b-32),(78,b-66),(62,b-68)];pol(c,P);g=cairo.LinearGradient(60,0,130,0);g.add_color_stop_rgba(0,*rgb((96,120,140)));g.add_color_stop_rgba(1,*rgb((54,70,90)));c.set_source(g);c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.8);c.stroke()
    c.arc(97,b-104,15,0,7);c.set_source_rgba(*rgb((232,206,150)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.6);c.stroke();pol(c,[(64,b-108),(97,b-138),(130,b-108),(97,b-101)]);c.set_source_rgba(*rgb((206,166,92)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.stroke();[tr(c,[(97,b-137),(97+x,b-105)],1.4,1.2,al=.7) for x in(-22,-9,6,19)]
    for x in(50,56,140,146): tr(c,[(x,b-76),(x+rng.uniform(-5,5),b-60)],2,1.2)
    return arr(s)
def sal():
    s,c=surf();b=172;sombra(c,96,b,48);P=[(48,b),(66,b-24),(84,b-52),(97,b-66),(108,b-50),(126,b-24),(146,b),(118,b+5),(78,b+5)];pol(c,P);g=cairo.LinearGradient(60,b-50,140,b);g.add_color_stop_rgba(0,*rgb((255,253,244)));g.add_color_stop_rgba(1,*rgb((196,190,178)));c.set_source(g);c.fill();tr(c,P+P[:1],2.8,2.8);[tr(c,[(x,y),(x+4,y+12)],1.6,1.0,al=.55) for x,y in((104,b-44),(112,b-28),(100,b-22),(122,b-16),(108,b-10))]
    return arr(s)
def guindaste():
    s,c=surf();b=178;sombra(c,96,b,52)
    for q in([(58,b),(96,b-112)],[(134,b),(96,b-112)],[(100,b-6),(96,b-112)]): tr(c,q,9,8,col=INK);tr(c,q,5,4.4,col=(156,110,68))
    tr(c,[(70,b-36),(122,b-36)],7,7,col=INK);tr(c,[(70,b-36),(122,b-36)],4,4,col=(156,110,68));c.arc(96,b-104,12,0,7);c.set_source_rgba(*rgb((206,166,110)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.8);c.stroke();tr(c,[(96,b-92),(96,b-62)],2,2);face(c,[(84,b-62),(108,b-62),(104,b-44),(88,b-44)],(150,104,62),(96,62,36),2.4)
    for x in(140,152,146): pol(c,[(x-9,b),(x-5,b-11),(x+5,b-10),(x+9,b)]);c.set_source_rgba(*rgb((178,150,112)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2);c.stroke()
    return arr(s)
V=[((190,188,120),(112,106,56)),((180,174,106),(102,92,46)),((202,188,120),(130,108,58)),((166,170,104),(90,92,48))]
OUTONO=[((222,166,104),(158,88,44)),((214,146,92),(146,70,36))]
G=dict(f=[folhosa(*V[i%4],alt=rng.uniform(.9,1.12),larg=rng.uniform(.9,1.12)) for i in range(8)],o=[folhosa(*OUTONO[i%2],alt=.95,larg=.95) for i in range(2)],m=[pinheiro((176,168,112),(98,92,54)) for _ in range(4)],c=[cedro((166,158,108),(88,82,48),larg=rng.uniform(.72,1.0)) for _ in range(6)],b=[bambu((186,192,112),(112,122,58)) for _ in range(2)],a=[arbusto(*V[i]) for i in range(3)],g=[capim() for _ in range(3)],j=[junco() for _ in range(3)],p=[pedra() for _ in range(3)],s=[fumo(34),fumo(40)],
 h=[casa(0,30),casa(1,29),casa(2,31),casa(0,25)],K=[castelo(5,50)],C=[castelo(3,42)],F=[castelo(3,54,(92,70,56),(48,34,28))],P=[pagode()],T=[templo()],I=[torii()],R=[ruina(0),ruina(1)],A=[tenda()],M=[caverna()],O=[caverna(True)],W=[torre()],N=[porto()],G=[tumulos()],L=[marco()],E=[espadas()],B=[ponte()],S=[folhosa((226,204,160),(168,134,86),1.12,1.12)],u=[susuki() for _ in range(2)],l=[higanbana() for _ in range(2)])
G.update(y=[frutifera((176,184,108),(98,108,56),(214,104,38)),frutifera((230,184,176),(176,112,108),(250,214,206),True)],q=[queimada(0),queimada(1)],t=[toco(0),toco(1)],r=[toras()],v=[bicho('boi'),bicho('cavalo'),bicho('ovelha')],e=[espantalho()],z=[sal()],w=[guindaste()])
L=[(k,i,im) for k,l in G.items() for i,im in enumerate(l)];N=8;C=CP;R=math.ceil(len(L)/N);A=np.zeros((R*C,N*C,4),np.float32);meta={}
for n,(k,i,im) in enumerate(L): A[n//N*C:(n//N+1)*C,n%N*C:(n%N+1)*C]=im;meta.setdefault(k,[]).append(n)
al=np.maximum(A[...,3:],1e-3);o=np.dstack([np.clip(np.where(A[...,3:]>.5,A[...,:3]/al*255,INK),0,255),A[...,3]]).astype(np.uint8)
Image.fromarray(o,'RGBA').save(f'{OUT}/arvores.webp',quality=88,method=6);json.dump(dict(n=N,linhas=R,q=meta),open(f'{OUT}/arvores.json','w'),separators=(',',':'))
bg=Image.new('RGBA',(N*C,R*C),(228,205,155,255));bg.alpha_composite(Image.fromarray(o,'RGBA'));bg.convert('RGB').save('arv.png');print(R,meta,os.path.getsize(f'{OUT}/arvores.webp')//1024,'KB')
