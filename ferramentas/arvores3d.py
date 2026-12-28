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
    """templo de colunas com cúpula"""
    s,c=surf();b=178;sombra(c,96,b,64);cl=(238,226,198);es=(176,150,116)
    for i,w in enumerate((60,55,50)): face(c,[(96-w,b-5-i*5),(96+w,b-5-i*5),(96+w,b-i*5),(96-w,b-i*5)],cl,es,2)
    cupula(c,96,b-92,25,26,(206,160,78),(128,82,40));face(c,[(96-27,b-92),(96+27,b-92),(96+25,b-76),(96-25,b-76)],cl,es,2.2);y=b-15;h=38;c.rectangle(96-44,y-h,88,h);c.set_source_rgba(*rgb((96,66,44)));c.fill();c.rectangle(88,y-28,16,28);c.set_source_rgba(*rgb((44,24,14)));c.fill()
    for i in range(6): x=96-43+17.2*i;face(c,[(x-3.4,y-h),(x+3.4,y-h),(x+4.2,y),(x-4.2,y)],cl,es,1.7)
    face(c,[(96-52,y-h-6),(96+52,y-h-6),(96+52,y-h),(96-52,y-h)],cl,es,2.2);face(c,[(96-54,y-h-6),(96,y-h-26),(96+54,y-h-6)],cl,es,2.4);return arr(s)
def torii():
    """santuário: arco de pedra com um braseiro aceso embaixo"""
    s,c=surf();b=178;sombra(c,96,b,50);cl=(214,202,174);es=(138,120,96);t=np.linspace(np.pi,2*np.pi,13)
    face(c,[(44,b-9),(148,b-9),(152,b),(40,b)],cl,es,2.2);E=[(96+45*math.cos(a),104+50*math.sin(a)) for a in t];I=[(96+27*math.cos(a),108+31*math.sin(a)) for a in t][::-1];face(c,[(51,b-9)]+E+[(141,b-9),(123,b-9)]+I+[(69,b-9)],cl,es,2.7)
    for a in t[1:-1:2]: tr(c,[(96+28*math.cos(a),108+32*math.sin(a)),(96+44*math.cos(a),104+49*math.sin(a))],1.7,1.7,al=.75)
    for y in (118,134,150): [tr(c,[(96+k*46,y),(96+k*28,y+1)],1.6,1.6,al=.7) for k in (-1,1)]
    face(c,[(88,50),(96,36),(104,50),(96,62)],(206,160,78),(140,86,40),2);face(c,[(82,b-30),(110,b-30),(104,b-20),(88,b-20)],(120,92,68),(66,46,34),2);tr(c,[(96,b-20),(96,b-9)],6,7)
    for w,h,co in ((13,34,(206,78,30)),(8.5,24,(240,150,52)),(4.5,13,(255,222,140))): P=[(96-w,b-31),(96-w*.9,b-31-h*.4),(96-w*.2,b-31-h*.62),(96+w*.1,b-31-h),(96+w*.55,b-31-h*.6),(96+w,b-31-h*.3),(96+w*.8,b-31)];pol(c,P);c.set_source_rgba(*rgb(co));c.fill()
    return arr(s)
def pedrao(c,x,b,w,h,l=0,cor=(150,146,132),esc=(74,70,62),lasca=.12,cortes=True):
    """uma pedra em pé, mais fina no alto, gasta pelo tempo, com riscos que ninguém sabe ler"""
    n=5;tp=[(x-w*.74+l+2*w*.74*i/n,b-h+rng.uniform(-.2,1)*h*lasca*(1 if i in(0,n) else .45)) for i in range(n+1)];e=[(x-w,b),(x-w*.96+l*.3,b-h*.3),(x-w*.86+l*.7,b-h*.68)];d=[(x+w*.88+l*.7,b-h*.64),(x+w*.98+l*.3,b-h*.28),(x+w,b)];P=e+tp+d;pol(c,P);g=cairo.LinearGradient(x-w,0,x+w,0);g.add_color_stop_rgba(0,*rgb(mix(cor,(255,250,226),.32)));g.add_color_stop_rgba(.5,*rgb(cor));g.add_color_stop_rgba(1,*rgb(esc));c.set_source(g);c.fill_preserve();c.save();c.clip()
    for k in range(4): yy=b-h*(.16+.2*k)+rng.uniform(-4,4);tr(c,[(x-w,yy),(x-w*.2,yy+rng.uniform(-2,3)),(x+w,yy+rng.uniform(-3,3))],1.4,1.0,al=.35)
    for k in range(int(h/14)): xx=x+w*rng.uniform(.1,.95)+l*.4;yy=b-h*rng.uniform(.05,.92);tr(c,[(xx,yy-7),(xx-2.5,yy+7)],1.8,1.0,al=.6)
    if cortes:
        xx=x-w*.12+l*.5
        for k in range(int(h/24)):
            yy=b-h*.3-k*15;q=int(rng.integers(0,4));aro=lambda r,i=0,f=6.4:[(xx+r*math.cos(t),yy+r*math.sin(t)) for t in np.linspace(i,f,12)];[tr(c,p,2.0,1.8,col=(44,40,34),al=.72) for p in {0:[aro(5)],1:[aro(6,3.4,6.0),aro(1.2)],2:[aro(1.3),[(xx-7,yy),(xx-3.5,yy)],[(xx+3.5,yy),(xx+7,yy)]],3:[aro(6),aro(1.6)]}[q]]
    c.restore();tr(c,P+[P[0]],2.8,2.8)
def ruina(v=0):
    """monólitos antigos, tortos e tomados por mato"""
    s,c=surf();b=178;sombra(c,96,b,60)
    for x,w,h,l in(((62,14,92,-5),(130,13,70,6),(97,17,148,3)) if v==0 else ((66,15,112,-4),(128,12,54,8),(100,14,84,2))): pedrao(c,x,b,w,h,l)
    massa(c,[(54,172,15,9),(84,174,14,7),(130,172,17,9),(110,174,12,7)],(182,176,120),(108,104,62));return arr(s)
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
    """torre de vigia, de pedra"""
    s,c=surf();b=180;sombra(c,96,b,32);corpo(c,96,b,22,86,PEDRA,PED2,.10);[tr(c,[(96-21+i*.3,b-12-i*12),(96+21-i*.3,b-12-i*12)],1.4,1.4,al=.5) for i in range(7)];porta(c,96,b,8,20);fresta(c,96,b-58,2,16);face(c,[(96-24,b-102),(96+24,b-102),(96+24,b-86),(96-24,b-86)],PEDRA,PED2,2.4);fresta(c,96,b-99,3,14,3,8);cone(c,96,b-102,29,42,(150,96,62),(84,48,32));tr(c,[(96,b-142),(96,b-160)],2.4,1.8);pol(c,[(97,b-160),(115,b-154),(97,b-148)]);c.set_source_rgba(*rgb((176,66,34)));c.fill();return arr(s)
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
    """pedra marcada na beira do caminho"""
    s,c=surf();b=178;sombra(c,96,b,30);pedrao(c,96,b,17,96,2);massa(c,[(78,173,13,8),(116,174,12,7)],(182,176,120),(108,104,62));return arr(s)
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
# ---- biomas mágicos e estações
def cogumelo(ch,ce,pt=(252,240,214)):
    s,c=surf();b=178;sombra(c,96,b,46)
    for x,h,w,t in((132,52,20,6),(58,70,24,7),(98,128,46,12)):
        y=b-h;e=[(x-t*1.3,b),(x-t*.8,b-h*.5),(x-t*.7,y+4)];d=[(x+t*.7,y+4),(x+t*.9,b-h*.5),(x+t*1.4,b)];pol(c,e+d);g=cairo.LinearGradient(x-t,0,x+t,0);g.add_color_stop_rgba(0,*rgb((250,238,208)));g.add_color_stop_rgba(1,*rgb((176,146,104)));c.set_source(g);c.fill();tr(c,e,2.3,2.3);tr(c,d,2.5,2.7)
        a=np.linspace(np.pi,2*np.pi,15);P=[(x+w*math.cos(q),y+8+w*.86*math.sin(q)) for q in a]+[(x+w*.6,y+15),(x,y+17),(x-w*.6,y+15)];pol(c,P);g=cairo.RadialGradient(x-w*.35,y-w*.4,2,x,y,w*1.2);g.add_color_stop_rgba(0,*rgb(mix(ch,(255,250,230),.4)));g.add_color_stop_rgba(.5,*rgb(ch));g.add_color_stop_rgba(1,*rgb(ce));c.set_source(g);c.fill_preserve();c.save();c.clip()
        for q in range(7): xx=x+w*rng.uniform(-.75,.75);yy=y-w*rng.uniform(-.05,.62);c.save();c.translate(xx,yy);c.scale(1,.72);c.arc(0,0,w*rng.uniform(.08,.16),0,7);c.restore();c.set_source_rgba(*rgb(pt,.95));c.fill()
        c.restore();tr(c,P+[P[0]],2.8,2.8)
    return arr(s)
def cristal(cl,ce):
    s,c=surf();b=176;sombra(c,96,b,46)
    for x,w,h,l in((62,11,62,-20),(130,11,56,20),(78,13,96,-10),(116,12,84,12),(97,16,136,1)):
        P=[(x-w*.7,b),(x-w+l*.7,b-h*.72),(x+l,b-h),(x+w+l*.7,b-h*.70),(x+w*.7,b)];pol(c,P);g=cairo.LinearGradient(x-w,0,x+w,0);g.add_color_stop_rgba(0,*rgb(mix(cl,(255,255,255),.55)));g.add_color_stop_rgba(.48,*rgb(cl));g.add_color_stop_rgba(.5,*rgb(mix(cl,ce,.55)));g.add_color_stop_rgba(1,*rgb(ce));c.set_source(g);c.fill();tr(c,P+[P[0]],2.6,2.6);tr(c,[(x+l,b-h),(x+l*.62-1,b-h*.66),(x,b)],1.7,1.4,al=.7);tr(c,[(x-w+l*.7,b-h*.72),(x+l*.62-1,b-h*.66),(x+w+l*.7,b-h*.70)],1.5,1.5,al=.6)
    return arr(s)
def ilha(v=0):
    """um pedaço de chão solto no ar, com raízes embaixo"""
    s,c=surf();y=104;R=[60,50,66][v];P=[(96-R,y),(96-R*.72,y+20),(96-R*.5,y+24),(96-R*.36,y+44),(96-R*.12,y+50),(96+[2,-6,8][v],y+[78,64,84][v]),(96+R*.2,y+48),(96+R*.42,y+42),(96+R*.55,y+22),(96+R*.8,y+17),(96+R,y)];pol(c,P);g=cairo.LinearGradient(96-R,0,96+R,0);g.add_color_stop_rgba(0,*rgb((214,186,146)));g.add_color_stop_rgba(.5,*rgb((160,126,92)));g.add_color_stop_rgba(1,*rgb((92,66,50)));c.set_source(g);c.fill_preserve();c.save();c.clip()
    for i in range(26): xx=96+rng.uniform(-R,R);yy=y+rng.uniform(4,66);tr(c,[(xx,yy-7),(xx+rng.uniform(-3,3),yy+8)],1.9,1.0,al=.65)
    c.restore();tr(c,P,2.9,2.9)
    for x in(-.5,.15,.6): tr(c,[(96+R*x,y+26),(96+R*x+rng.uniform(-5,5),y+44),(96+R*x+rng.uniform(-4,4),y+58)],2.0,.9)
    c.save();c.translate(96,y);c.scale(1,.24);c.arc(0,0,R,0,7);c.restore();c.set_source_rgba(*rgb((170,172,104)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.6);c.stroke()
    massa(c,[(96-R*.7,y+3,13,7),(96+R*.66,y+4,14,7)],(182,180,112),(106,108,60))
    if v==0: tronco(c,92,y-34,y+2,8,galhos=1);massa(c,[(76,y-40,18,14),(108,y-40,18,14),(92,y-56,20,15)],(182,180,112),(100,104,56));pedrao(c,126,y+3,6,26,2,cortes=False)
    if v==1:
        for x,h in((84,34),(108,26)): pedrao(c,x,y+3,7,h,1,cortes=False)
    if v==2:
        tronco(c,66,y-24,y+2,7,galhos=1);massa(c,[(56,y-28,15,12),(78,y-28,15,12),(66,y-42,16,12)],(182,180,112),(100,104,56));tronco(c,118,y-36,y+2,8,galhos=1);massa(c,[(104,y-42,17,13),(134,y-42,17,13),(118,y-58,18,14)],(166,170,104),(90,92,48));tr(c,[(96+R*.9,y+6),(96+R*.92,y+40),(96+R*.88,y+66)],7,4,col=(150,186,190));tr(c,[(96+R*.86,y+6),(96+R*.88,y+38),(96+R*.84,y+60)],1.5,1,col=(236,244,238))
    return arr(s)
def nevada(v=0):
    """árvore sem folha, com neve nos galhos"""
    s,c=surf();b=178;sombra(c,96,b,40);T=[(96,b),(95,132),(98,88),(96,44)];tr(c,T,12,3.4,col=INK);tr(c,T,7.6,1.4,col=(128,96,70))
    B=[(128,1,40,34),(112,-1,42,38),(94,1,34,34),(80,-1,28,30),(62,1,20,20)]
    for y,k,l,h in B:
        k=k if v==0 else -k;P=[(97,y),(96+k*l*.5,y-h*.4),(96+k*l,y-h)];tr(c,P,5.6,2.4,col=INK);tr(c,P,2.8,.8,col=(128,96,70));Q=[(96+k*l*.5,y-h*.4),(96+k*l*.98,y-h*.42)];tr(c,Q,3.4,1.6,col=INK);R_=[(96+k*l*.72,y-h*.68),(96+k*l*.55,y-h*1.05)];tr(c,R_,3,1.4,col=INK)
        for p,q in((P[1],P[2]),(Q[0],Q[1]),(P[0],P[1])): tr(c,[(p[0],p[1]-2.6),((p[0]+q[0])/2,(p[1]+q[1])/2-3.4),(q[0],q[1]-2)],4.8,2.8,col=(252,250,244))
    p=lobo(96,b-1,24,7,8,.2);pol(c,p);c.set_source_rgba(*rgb((250,248,242)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.8);c.stroke();return arr(s)
def cedro_neve(larg=1.):
    s,c=surf();b=180;sombra(c,96,b,36*larg);tronco(c,96,150,b,9,galhos=0);n=6;top=14
    for i in range(n-1,-1,-1):
        y0=top+(148-top)*(i/n)**.92;y1=top+(158-top)*((i+1.4)/n)**.92;w=(9+38*larg*((i+1)/n)**.86);m=6;R=[(96+w*(1-2*j/m),y1+(5 if j%2 else -4)+rng.normal(0,1)) for j in range(m+1)];P=[(96,y0-3),(96+w*.45,(y0+y1)/2-1)]+R+[(96-w*.45,(y0+y1)/2-1)];pol(c,P);g=cairo.LinearGradient(96-w,0,96+w,0);g.add_color_stop_rgba(0,*rgb((150,152,122)));g.add_color_stop_rgba(1,*rgb((66,72,58)));c.set_source(g);c.fill_preserve();c.save();c.clip();Q=[(96,y0-6),(96+w*.62,(y0+y1)/2+3),(96+w*.98,y1-6)]+[(96+w*(1-2*j/8),y1-10+(5 if j%2 else -3)) for j in range(1,8)]+[(96-w*.98,y1-6),(96-w*.62,(y0+y1)/2+3)];pol(c,Q);c.set_source_rgba(*rgb((251,249,243)));c.fill();c.restore();tr(c,P+[P[0]],2.5,2.5)
    return arr(s)
def morta(v=0):
    """árvore retorcida, sem vida"""
    s,c=surf();b=178;sombra(c,96,b,42);k=1 if v==0 else -1;T=[(96,b),(96-k*10,140),(96+k*8,108),(96-k*4,78),(96+k*12,52)];tr(c,T,16,5,col=INK);tr(c,T,10.5,2.4,col=(112,100,104))
    for y,x,q,l,h in((118,4,1,42,10),(104,8,-1,38,30),(84,-2,1,34,34),(70,0,-1,34,18),(56,10,1,20,22)): x0=96+k*x;P=[(x0,y),(x0+k*q*l*.45,y-h*.15),(x0+k*q*l*.7,y-h*.75),(x0+k*q*l,y-h)];tr(c,P,6.4,2,col=INK);tr(c,P,3,.7,col=(112,100,104));tr(c,[P[2],(P[2][0]+k*q*5,P[2][1]-14),(P[2][0]+k*q*1,P[2][1]-22)],3,1.2,col=INK)
    return arr(s)
def cacto(v=0):
    s,c=surf();b=178;sombra(c,96,b,34);cl,ce=(158,170,104),(86,100,58)
    def gomo(P,w): tr(c,P,w+4.6,w+4.6,col=INK);tr(c,P,w,w,col=ce);tr(c,[(x-w*.14,y) for x,y in P],w*.62,w*.62,col=cl);[tr(c,[(x+w*.2,y) for x,y in P],1.2,1.2,al=.5)]
    if v==0: gomo([(66,112),(66,136),(92,142)],15);gomo([(128,92),(128,120),(100,126)],15);gomo([(96,b-2),(96,70)],24)
    else: gomo([(96,b-4),(96,126)],34);gomo([(66,b-4),(66,150)],20);gomo([(130,b-4),(130,142)],24);[(c.arc(x,y,5,0,7),c.set_source_rgba(*rgb((222,96,110))),c.fill_preserve(),c.set_source_rgba(*rgb(INK)),c.set_line_width(1.6),c.stroke()) for x,y in((96,107),(130,128),(66,138))]
    for i in range(16): x=96+rng.uniform(-36,36);y=rng.uniform(90,172);tr(c,[(x-2,y-2),(x+2,y+2)],1.1,.8,al=.35)
    return arr(s)
def brasa(v=0):
    """rocha negra rachada, com fogo por dentro"""
    s,c=surf();b=176;sombra(c,96,b,54);L=[(96,34,58),(58,22,34),(136,20,30)] if v==0 else [(80,28,38),(122,24,50),(146,14,20)]
    for x,w,h in L[::-1]:
        P=[(x-w,b),(x-w*.8,b-h*.45),(x-w*.35,b-h*.86),(x+w*.1,b-h),(x+w*.5,b-h*.7),(x+w*.86,b-h*.35),(x+w,b)];pol(c,P);g=cairo.LinearGradient(x-w,0,x+w,0);g.add_color_stop_rgba(0,*rgb((104,84,74)));g.add_color_stop_rgba(1,*rgb((44,32,28)));c.set_source(g);c.fill_preserve();c.save();c.clip()
        for k in range(3): Q=[(x+w*rng.uniform(-.7,.7),b-h*rng.uniform(.6,.95))];[Q.append((Q[-1][0]+rng.uniform(-9,9),Q[-1][1]+h*.24)) for _ in range(4)];tr(c,Q,5,4,col=(196,66,20));tr(c,Q,2.2,1.8,col=(255,190,84))
        c.restore();tr(c,P,2.8,2.8)
    for x,h in(((92,34),(104,26)) if v==0 else ((116,30),(128,38))): y=b-(L[0][2] if v==0 else L[1][2])+8;P=[(x-9,y),(x-11,y-h*.4),(x-2,y-h*.62),(x+1,y-h),(x+9,y-h*.5),(x+9,y)];pol(c,P);c.set_source_rgba(*rgb((226,104,34)));c.fill();tr(c,P,1.9,1.9);pol(c,[(x-4,y),(x-4,y-h*.3),(x+1,y-h*.52),(x+5,y)]);c.set_source_rgba(*rgb((255,214,120)));c.fill()
    return arr(s)
def feerica(cl,ce,v=0):
    """árvore de sonho: tronco em voltas e copa em pompons"""
    s,c=surf();b=178;sombra(c,96,b,44);t=np.linspace(0,1,26);k=1 if v==0 else -1;px=96+k*np.sin(t*7.2)*11*(1-t*.3);py=b-t*112;w=np.linspace(13,5,26)
    for d,col in((4.2,INK),(-.8,(178,146,164))):
        for i in range(25): c.set_source_rgba(*rgb(col));c.set_line_width(max(1,w[i]+d));c.move_to(px[i],py[i]);c.line_to(px[i+1],py[i+1]);c.stroke()
    for y,x,q in((104,k*34,1),(88,-k*38,1)): tr(c,[(96,y+14),(96+x*.6,y+12),(96+x,y)],5.4,3,col=INK);tr(c,[(96,y+14),(96+x*.6,y+12),(96+x,y)],2,1,col=(178,146,164))
    massa(c,[(96+k*38,96,20,17),(96-k*42,78,22,19),(96-k*4,50,34,27),(96+k*24,62,20,17)],cl,ce)
    for i in range(14): a=rng.uniform(0,6.28);r=rng.uniform(10,58);x=96+r*math.cos(a);y=72+r*.7*math.sin(a);c.arc(x,y,rng.uniform(1.6,3),0,7);c.set_source_rgba(*rgb((255,248,206),.95));c.fill()
    return arr(s)
def florluz(cor,v=0):
    s,c=surf();b=176;sombra(c,96,b,34)
    for i in range(6):
        x=96+(i-2.5)*13+rng.uniform(-3,3);h=rng.uniform(30,66);k=rng.uniform(-10,10);P=[(x,b),(x+k*.3,b-h*.6),(x+k,b-h)];tr(c,P,3,1.8,col=(74,104,80));y=b-h
        for r,co in((8.6,cor),(4,(255,248,214))): c.save();c.translate(x+k,y);c.scale(1,.86);c.arc(0,0,r,0,7);c.restore();c.set_source_rgba(*rgb(co));c.fill_preserve();c.set_source_rgba(*rgb(INK,.9 if r>5 else 0));c.set_line_width(1.8);c.stroke()
    return arr(s)
def ossada():
    s,c=surf();b=176;sombra(c,96,b,66);O=(244,232,204)
    def osso(P,w): tr(c,P,w+4,w*.6+4,col=INK);tr(c,P,w,w*.55,col=O)
    osso([(30,b-6),(64,b-20),(104,b-24),(146,b-14),(170,b-2)],9)
    for i,x in enumerate((56,76,96,116,134)): h=[52,70,78,66,44][i];osso([(x,b-20),(x-14,b-20-h*.6),(x+2,b-20-h),(x+20,b-14-h*.8)],7)
    return arr(s)
def dolmen(v=0):
    s,c=surf();b=178;sombra(c,96,b,60);co,es=(182,172,150),(96,86,72)
    if v==0:
        for x in(58,132): pedrao(c,x,b,15,78,0,co,es,.06)
        P=[(30,b-80),(36,b-102),(94,b-108),(160,b-100),(164,b-78)];pol(c,P);g=cairo.LinearGradient(0,b-108,0,b-78);g.add_color_stop_rgba(0,*rgb((226,214,184)));g.add_color_stop_rgba(1,*rgb((128,112,92)));c.set_source(g);c.fill();tr(c,P+[P[0]],3,3)
    else:
        for x,w,h,l in((48,11,58,-3),(146,11,52,4),(76,13,92,-2),(120,13,84,3)): pedrao(c,x,b,w,h,l,co,es,.1)
    massa(c,[(44,174,15,7),(146,174,15,7)],(182,176,120),(108,104,62));return arr(s)
def titan():
    """cabeça de pedra de um gigante, meio enterrada"""
    s,c=surf();b=178;sombra(c,96,b,60);P=[(52,b),(46,120),(52,78),(74,48),(104,42),(132,58),(142,92),(140,130),(146,b)];pol(c,P);g=cairo.LinearGradient(46,0,146,0);g.add_color_stop_rgba(0,*rgb((222,208,178)));g.add_color_stop_rgba(.6,*rgb((168,152,126)));g.add_color_stop_rgba(1,*rgb((96,82,68)));c.set_source(g);c.fill_preserve();c.save();c.clip()
    for i in range(24): x=rng.uniform(96,146);y=rng.uniform(60,b);tr(c,[(x+3,y-7),(x-3,y+6)],2,1.1,al=.55)
    c.restore();tr(c,P,3.2,3.2);tr(c,[(58,96),(76,90),(92,98)],6,5);tr(c,[(106,98),(120,90),(134,96)],6,5);tr(c,[(98,98),(90,128),(102,134),(112,128)],3.4,3);tr(c,[(76,154),(98,148),(122,154)],4,3);pol(c,[(64,108),(88,106),(84,116),(68,116)]);c.set_source_rgba(*rgb((52,38,28)));c.fill();pol(c,[(110,106),(132,108),(128,116),(112,116)]);c.fill();massa(c,[(70,50,16,9),(100,42,20,10),(50,172,14,8),(140,172,14,8)],(182,176,120),(108,104,62));return arr(s)
def palmeira():
    s,c=surf();b=178;sombra(c,100,b,36);T=[(92,b),(98,136),(108,96),(112,62)];tr(c,T,12,7,col=INK);tr(c,T,7.6,3.6,col=(166,122,78));[tr(c,[(92+i*2.2-4,b-10-i*11),(92+i*2.4+5,b-12-i*11)],1.5,1.5,al=.7) for i in range(9)]
    for a,l in((-2.9,54),(-2.4,50),(-1.9,40),(-1.2,40),(-.7,50),(-.2,54),(.25,46),(2.9,46)):
        P=[(112,60),(112+l*.55*math.cos(a),60+l*.55*math.sin(a)-10),(112+l*math.cos(a),60+l*math.sin(a)+10)];q=[(P[0][0],P[0][1]-3),(P[1][0],P[1][1]-6),P[2],(P[1][0],P[1][1]+7)];pol(c,q);c.set_source_rgba(*rgb((158,164,92)));c.fill();tr(c,q+[q[0]],2.1,2.1);tr(c,P,1.2,.8,al=.6)
    return arr(s)
# ---- uma cidade por jeito de construir: v=0 grande (capital, fortaleza), v=1 menor
def corpo(c,x,b,w,h,cor,esc,inc=.0): face(c,[(x-w,b),(x-w*(1-inc),b-h),(x+w*(1-inc),b-h),(x+w,b)],cor,esc,2.5)
def cone(c,x,y,w,h,cor,esc,curva=0):
    P=[(x-w,y),(x-w*.42,y-h*(.5-curva)),(x,y-h),(x+w*.42,y-h*(.5-curva)),(x+w,y),(x,y+3)];face(c,P,cor,esc,2.5);tr(c,[(x+w*.1,y-h*.8),(x+w*.35,y)],1.3,1,al=.5);tr(c,[(x-w*.05,y-h*.8),(x-w*.3,y)],1.2,1,al=.4)
def agua2(c,x,y,w,h,cor,esc,cume=0): face(c,[(x-w,y),(x-cume,y-h),(x+cume,y-h),(x+w,y)],cor,esc,2.5);[tr(c,[(x+w*q*.35,y-h*.9*(1-abs(q)*.3)),(x+w*q,y-1)],1.2,1,al=.45) for q in(-.6,-.25,.15,.5)]
def cupula(c,x,y,r,h,cor,esc,bico=True):
    a=np.linspace(np.pi,2*np.pi,13);P=[(x+r*math.cos(q),y+h*math.sin(q)) for q in a];pol(c,P);g=cairo.RadialGradient(x-r*.4,y-h*.55,1,x,y-h*.2,r*1.25);g.add_color_stop_rgba(0,*rgb(mix(cor,(255,252,234),.45)));g.add_color_stop_rgba(.5,*rgb(cor));g.add_color_stop_rgba(1,*rgb(esc));c.set_source(g);c.fill();tr(c,P+[P[0]],2.5,2.5)
    if bico: tr(c,[(x,y-h),(x,y-h-9)],2.6,1.6)
def porta(c,x,b,w,h,arco=True):
    a=np.linspace(np.pi,2*np.pi,9);pol(c,[(x-w,b)]+[(x+w*math.cos(q),b-h+w*math.sin(q)) for q in a]+[(x+w,b)] if arco else [(x-w,b),(x-w,b-h),(x+w,b-h),(x+w,b)]);c.set_source_rgba(*rgb((58,36,22)));c.fill()
def fresta(c,x,y,n=3,p=11,w=2.4,h=7): [(c.rectangle(x+(i-(n-1)/2)*p-w/2,y,w,h),c.set_source_rgba(*rgb((58,36,22),.9)),c.fill()) for i in range(n)]
def ameia(c,x,y,w,cor,esc,n=5): [face(c,[(x-w+2*w*i/n+1,y),(x-w+2*w*i/n+1,y-6),(x-w+2*w*(i+.6)/n+1,y-6),(x-w+2*w*(i+.6)/n+1,y)],cor,esc,1.6) for i in range(n)]
def burgo(e,v=0):
    s,c=surf();b=178;g=v==0;sombra(c,96,b,66 if g else 52);z=lambda a,q:a if g else q
    if e=='pedra':
        P,Q,T,U=(214,204,182),(150,138,118),(112,124,140),(64,72,88)
        for x,w,h in z(((44,12,78),(150,12,70),(96,20,96)),((60,11,58),(134,11,50))): corpo(c,x,b,w,h,P,Q);ameia(c,x,b-h,w,P,Q,3);cone(c,x,b-h-3,w*1.12,h*z(.46,.62),T,U);fresta(c,x,b-h+12,2 if w>15 else 1);
        corpo(c,z(70,97),b,z(17,24),z(44,38),P,Q);agua2(c,z(70,97),b-z(44,38),z(20,28),z(20,24),T,U)
        if g: corpo(c,124,b,17,38,P,Q);agua2(c,124,b-38,20,20,T,U);porta(c,96,b,8,18)
        else: porta(c,97,b,6,13)
    elif e=='marmore':
        P,Q,T,U=(248,242,226),(200,188,164),(206,128,86),(142,78,50);corpo(c,96,b,z(60,46),z(12,10),P,Q);y=b-z(12,10);corpo(c,96,y,z(48,36),z(46,34),P,Q)
        for i in range(z(6,5)): x=96+(i-(z(6,5)-1)/2)*z(16,15);tr(c,[(x,y),(x,y-z(44,32))],5.4,5.4,col=INK);tr(c,[(x,y),(x,y-z(44,32))],2.8,2.8,col=(255,252,240))
        agua2(c,96,y-z(46,34),z(55,42),z(20,17),T,U)
        if g: corpo(c,96,y-60,22,16,P,Q);cupula(c,96,y-76,24,26,(120,152,150),(66,92,96));[(corpo(c,x,b,8,82,P,Q),cupula(c,x,b-82,9,12,T,U)) for x in(30,162)]
        else: cupula(c,96,y-46,15,15,(120,152,150),(66,92,96))
    elif e=='areia':
        P,Q,T,U=(236,206,152),(178,134,88),(96,152,156),(52,92,102)
        for x,w,h in z(((46,20,44),(146,22,40),(74,18,70),(122,17,62)),((62,20,34),(128,22,38))): corpo(c,x,b,w,h,P,Q,.05);ameia(c,x,b-h,w*.95,P,Q,4);fresta(c,x,b-h+12,2)
        corpo(c,97,b,z(24,20),z(82,52),P,Q);cupula(c,97,b-z(82,52),z(25,20),z(30,24),T,U);porta(c,97,b,z(8,7),z(20,16))
        if g: [(corpo(c,x,b,6,112,P,Q,.12),cupula(c,x,b-112,8,13,T,U)) for x in(30,164)]
    elif e=='rocha':
        P,Q,O=(160,146,130),(82,72,66),(222,172,72);n=z(5,3)
        for i in range(n): w=z(62,48)-i*z(12,14);corpo(c,96,b-i*z(22,20),w,z(24,22),mix(P,(255,240,210),.04*i),Q,.07);tr(c,[(96-w*.93,b-i*z(22,20)-z(23,21)),(96+w*.93,b-i*z(22,20)-z(23,21))],4.4,4.4,col=O);tr(c,[(96-w*.93,b-i*z(22,20)-z(26,24)),(96+w*.93,b-i*z(22,20)-z(26,24))],1.6,1.6)
        porta(c,96,b,z(12,9),z(24,18),False);tr(c,[(96-z(12,9),b),(96-z(12,9),b-z(24,18)),(96+z(12,9),b-z(24,18)),(96+z(12,9),b)],2.6,2.6,col=O)
        if g: pol(c,[(84,b-114),(96,b-142),(108,b-114)]);c.set_source_rgba(*rgb(O));c.fill();tr(c,[(84,b-114),(96,b-142),(108,b-114)],2.5,2.5);[fresta(c,x,b-62,1,w=5,h=9) for x in(70,122)]
    elif e=='feerica':
        P,Q=(246,236,226),(188,170,180)
        for x,w,h,T,U in z(((40,8,70,(206,150,196),(124,78,132)),(152,8,82,(124,182,176),(58,104,110)),(66,10,96,(124,182,176),(58,104,110)),(126,10,104,(206,150,196),(124,78,132)),(96,14,112,(150,132,200),(82,64,130))),((62,9,52,(206,150,196),(124,78,132)),(130,9,60,(124,182,176),(58,104,110)),(96,13,74,(150,132,200),(82,64,130)))): corpo(c,x,b,w,h,P,Q,.18);cone(c,x,b-h,w*1.45,h*.52,T,U,.12);fresta(c,x,b-h+10,1,w=4,h=9);fresta(c,x,b-h*.5,1,w=4,h=9)
        massa(c,[(50,174,18,10),(142,174,20,11),(82,176,12,7)],(196,160,196),(112,82,128))
    elif e=='gigante':
        P,Q=(188,176,150),(98,86,70)
        for x,w,h in z(((40,14,82),(152,14,82),(74,12,70),(118,12,70)),((56,14,62),(136,14,62))): pedrao(c,x,b,w,h,0,P,Q,.03,cortes=False)
        y=b-z(80,60);P0=[(z(16,30),y),(z(24,38),y-20),(96,y-26),(z(170,156),y-19),(z(176,162),y)];face(c,P0,(206,192,162),(108,94,78),3);porta(c,96,b,z(13,14),z(50,40),False)
        if g: pedrao(c,96,y-22,34,34,0,P,Q,.05,cortes=False);massa(c,[(40,y-20,14,8),(150,y-20,16,8)],(182,176,120),(108,104,62))
    elif e=='tendas':
        for x,w,h,co in z(((44,26,56,(214,170,110)),(150,26,52,(190,110,72)),(96,42,92,(232,210,160))),((66,28,50,(232,210,160)),(128,28,46,(190,110,72)))): cone(c,x,b,w,h,co,mix(co,(90,52,30),.55),.1);tr(c,[(x-5,b-h-9),(x+1,b-h+2)],2.4,2.4);tr(c,[(x+5,b-h-9),(x-1,b-h+2)],2.4,2.4);pol(c,[(x,b-h*.5),(x-w*.2,b),(x+w*.2,b)]);c.set_source_rgba(*rgb((60,36,22)));c.fill();tr(c,[(x-w*.72,b-h*.27),(x+w*.72,b-h*.27)],3,3,col=(150,70,44))
        if g: tr(c,[(20,b),(20,b-86)],4,3);face(c,[(22,b-84),(44,b-78),(22,b-64)],(196,72,44),(130,40,24),2.2);tr(c,[(174,b),(174,b-80)],4,3);face(c,[(172,b-78),(152,b-72),(172,b-60)],(196,72,44),(130,40,24),2.2)
    elif e=='gelo':
        P,Q=(236,244,246),(150,184,202)
        for x,r,h in z(((44,26,30),(148,28,32)),((60,26,28),(132,28,30))): cupula(c,x,b,r,h,P,Q,False);porta(c,x,b,6,8);[tr(c,[(x-r*q,b-h*(1-q*q)**.5*.98),(x+r*q,b-h*(1-q*q)**.5*.98)],1.2,1.2,al=.4) for q in(.94,.72)]
        for x,w,h,l in z(((70,11,86,-4),(122,11,78,5),(96,16,126,1)),((96,14,78,1),)): Y=[(x-w,b),(x-w*.9+l*.7,b-h*.72),(x+l,b-h),(x+w*.9+l*.7,b-h*.7),(x+w,b)];face(c,Y,P,Q,2.6);tr(c,[(x+l,b-h),(x+1,b-h*.64),(x,b)],1.5,1.2,al=.6);fresta(c,x,b-h*.5,1,w=4,h=9)
    elif e=='fungos':
        for x,h,w,t,ch,ce in z(((44,58,26,12,(214,150,82),(134,78,40)),(150,64,28,12,(112,150,160),(48,74,94)),(96,104,44,18,(206,86,58),(120,38,30))),((64,44,27,12,(112,150,160),(48,74,94)),(128,56,30,13,(206,86,58),(120,38,30)))):
            corpo(c,x,b,t*1.2,h,(250,238,208),(186,156,114),.22);y=b-h;a=np.linspace(np.pi,2*np.pi,15);P=[(x+w*math.cos(q),y+7+w*.8*math.sin(q)) for q in a]+[(x,y+14)];pol(c,P);gr=cairo.RadialGradient(x-w*.35,y-w*.4,2,x,y,w*1.2);gr.add_color_stop_rgba(0,*rgb(mix(ch,(255,250,230),.4)));gr.add_color_stop_rgba(.5,*rgb(ch));gr.add_color_stop_rgba(1,*rgb(ce));c.set_source(gr);c.fill();tr(c,P+[P[0]],2.7,2.7);[(c.arc(x+w*p,y-w*q,w*.1,0,7),c.set_source_rgba(*rgb((252,240,214))),c.fill()) for p,q in((-.4,.2),(.1,.5),(.5,.12))];porta(c,x,b,t*.42,t*.8);fresta(c,x,b-h*.62,1,w=5,h=6)
    elif e=='madeira':
        P,Q,T,U=(178,128,82),(104,68,42),(132,120,84),(78,66,46)
        for x,w,h,k in z(((46,24,18,40),(148,24,18,40),(96,38,26,74)),((62,26,16,38),(130,28,18,44))): corpo(c,x,b,w,h,P,Q);agua2(c,x,b-h+7,w*1.28,k,T,U);tr(c,[(x-6,b-h+7-k-10),(x+4,b-h+7-k+6)],3,2.6);tr(c,[(x+6,b-h+7-k-10),(x-4,b-h+7-k+6)],3,2.6);porta(c,x,b,w*.2,h*.7,False)
        if g: [(tr(c,[(x,b),(x,b-70)],10,9,col=INK),tr(c,[(x,b),(x,b-70)],6,5,col=(196,120,70)),tr(c,[(x-9,b-58),(x+9,b-58)],4,4),tr(c,[(x-7,b-40),(x+7,b-40)],3,3)) for x in(18,174)]
    return arr(s)
V=[((190,188,120),(112,106,56)),((180,174,106),(102,92,46)),((202,188,120),(130,108,58)),((166,170,104),(90,92,48))]
OUTONO=[((222,166,104),(158,88,44)),((214,146,92),(146,70,36))]
G=dict(f=[folhosa(*V[i%4],alt=rng.uniform(.9,1.12),larg=rng.uniform(.9,1.12)) for i in range(8)],o=[folhosa(*OUTONO[i%2],alt=.95,larg=.95) for i in range(2)],m=[pinheiro((176,168,112),(98,92,54)) for _ in range(4)],c=[cedro((166,158,108),(88,82,48),larg=rng.uniform(.72,1.0)) for _ in range(6)],b=[bambu((186,192,112),(112,122,58)) for _ in range(2)],a=[arbusto(*V[i]) for i in range(3)],g=[capim() for _ in range(3)],j=[junco() for _ in range(3)],p=[pedra() for _ in range(3)],s=[fumo(34),fumo(40)],
 h=[casa(0,30),casa(1,29),casa(2,31),casa(0,25)],K=[castelo(5,50)],C=[castelo(3,42)],F=[castelo(3,54,(92,70,56),(48,34,28))],P=[pagode()],T=[templo()],I=[torii()],R=[ruina(0),ruina(1)],A=[tenda()],M=[caverna()],O=[caverna(True)],W=[torre()],N=[porto()],G=[tumulos()],L=[marco()],E=[espadas()],B=[ponte()],S=[folhosa((226,204,160),(168,134,86),1.12,1.12)],u=[susuki() for _ in range(2)],l=[higanbana() for _ in range(2)])
G.update(y=[frutifera((176,184,108),(98,108,56),(214,104,38)),frutifera((230,184,176),(176,112,108),(250,214,206),True)],q=[queimada(0),queimada(1)],t=[toco(0),toco(1)],r=[toras()],v=[bicho('boi'),bicho('cavalo'),bicho('ovelha')],e=[espantalho()],z=[sal()],w=[guindaste()])
G.update(cogu=[cogumelo((206,86,58),(120,38,30)),cogumelo((112,150,160),(48,74,94),(214,240,226))],cris=[cristal((176,140,204),(86,56,122)),cristal((158,116,190),(70,46,108))],gelo=[cristal((190,220,232),(98,140,166)),cristal((206,230,236),(110,150,174))],ilha=[ilha(0),ilha(1),ilha(2)],nevf=[nevada(0),nevada(1)],nevc=[cedro_neve(1.),cedro_neve(.8)],morta=[morta(0),morta(1)],cact=[cacto(0),cacto(1)],lava=[brasa(0),brasa(1)],fada=[feerica((206,164,204),(118,78,132)),feerica((132,186,176),(56,102,108),1)],flor=[florluz((226,140,190)),florluz((132,198,220))],osso=[ossada()],mega=[dolmen(0),dolmen(1)],titan=[titan()],palm=[palmeira()],**{'cid_'+e:[burgo(e,0),burgo(e,1)] for e in('pedra','marmore','areia','rocha','feerica','gigante','tendas','gelo','fungos','madeira')},ama=[folhosa((228,196,104),(166,118,46),.95,.95)],bro=[frutifera((206,212,142),(132,146,78),(250,246,226),True)])
L=[(k,i,im) for k,l in G.items() for i,im in enumerate(l)];N=8;C=CP;R=math.ceil(len(L)/N);A=np.zeros((R*C,N*C,4),np.float32);meta={}
for n,(k,i,im) in enumerate(L): A[n//N*C:(n//N+1)*C,n%N*C:(n%N+1)*C]=im;meta.setdefault(k,[]).append(n)
al=np.maximum(A[...,3:],1e-3);o=np.dstack([np.clip(np.where(A[...,3:]>.5,A[...,:3]/al*255,INK),0,255),A[...,3]]).astype(np.uint8)
Image.fromarray(o,'RGBA').save(f'{OUT}/arvores.webp',quality=88,method=6);json.dump(dict(n=N,linhas=R,q=meta),open(f'{OUT}/arvores.json','w'),separators=(',',':'))
bg=Image.new('RGBA',(N*C,R*C),(228,205,155,255));bg.alpha_composite(Image.fromarray(o,'RGBA'));bg.convert('RGB').save('arv.png');print(R,meta,os.path.getsize(f'{OUT}/arvores.webp')//1024,'KB')
