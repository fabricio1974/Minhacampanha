import cairocffi as cairo, numpy as np, glob, json, math, cv2
from PIL import Image
OUT='/home/claude/minhacampanha/assets';import os;os.makedirs(OUT,exist_ok=True)
INK=np.array([54,28,12.]);rng=np.random.default_rng(11)
def rd(p): 
    a=np.array(Image.open(p).convert('RGBA')).astype(np.float32);lum=a[...,:3].mean(2)/255
    return a[...,3]/255*(1-lum) if a[...,:3].std()>1 else a[...,3]/255
def crop(a):
    ys,xs=np.where(a>.25);return a[ys.min():ys.max()+1,xs.min():xs.max()+1]
def mount(path,W,warm=0,inkf=1.0):
    a=crop(rd(path));h,w=a.shape;k=4  # trabalha na resolucao original
    pad=8;a=np.pad(a,((pad,pad),(pad,pad)));h,w=a.shape
    top=np.full(w,-1.);bot=np.full(w,-1.)
    for x in range(w):
        y=np.where(a[:,x]>.4)[0]
        if len(y): top[x]=y[0];bot[x]=y[-1]
    ok=top>=0;xs=np.where(ok)[0];top=np.interp(np.arange(w),xs,top[ok]);
    x0,x1=xs[0],xs[-1];yl,yr=np.interp([x0,x1],xs,bot[ok])
    t=np.clip((np.arange(w)-x0)/(x1-x0),0,1);base=yl+(yr-yl)*t+np.sin(t*np.pi)*h*.05;base=np.maximum(base,h*.80*np.sin(t*np.pi)**.25)
    Y=np.arange(h)[:,None];f=((Y>=top[None])&(Y<=base[None])).astype(np.float32);f[:,:x0]=0;f[:,x1+1:]=0
    fade=np.clip((base[None]-Y)/(h*.22),0,1);f=cv2.GaussianBlur(f,(0,0),1.5)*np.maximum(fade,.0)**.7
    # sombra: lado direito do pico
    pkx=int(np.argmin(np.where(ok,top,1e9)));sh=cv2.GaussianBlur(a.astype(np.float32),(0,0),w*.035);sh=np.clip(sh*1.9,0,1)
    lit=np.array([240,222,176.]);dk=np.array([176,132,82.]) if not warm else np.array([186,116,62.])
    if warm: lit=np.array([236,205,150.])
    col=lit*(1-sh[...,None]*.75)+dk*sh[...,None]*.75
    s=W/w;H=max(1,round(h*s));ia=np.clip(a*inkf,0,1)
    A=ia+f*(1-ia);C=(INK*ia[...,None]+col*(f*(1-ia))[...,None])   # premultiplicado
    P=np.dstack([C,A*255]);P=cv2.resize(P,(W,H),interpolation=cv2.INTER_AREA);return P
def surf(w,h):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);c=cairo.Context(s);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND);return s,c
def arr(s):
    w,h=s.get_width(),s.get_height();b=np.frombuffer(s.get_data(),np.uint8).reshape(h,s.get_stride()//4,4)[:,:w].astype(np.float32);return b[...,[2,1,0,3]]
def rgb(c,a=1): return [c[0]/255,c[1]/255,c[2]/255,a]
def wob(c,pts,w0,w1=None,col=INK,al=1):
    w1=w0 if w1 is None else w1;n=len(pts)-1
    for i in range(n):
        c.set_source_rgba(*rgb(col,al));c.set_line_width(max(.3,w0+(w1-w0)*i/n+rng.normal(0,.12*w0)));c.move_to(*pts[i]);c.line_to(*pts[i+1]);c.stroke()
def blob(cx,cy,rx,ry,n=26,am=.09):
    ph=rng.uniform(0,6.28,4);t=np.linspace(0,2*np.pi,n,endpoint=False)
    r=1+am*np.sin(2*t+ph[0])+am*.8*np.sin(3*t+ph[1])+am*.5*np.sin(5*t+ph[2]);return np.c_[cx+rx*r*np.cos(t),cy+ry*r*np.sin(t)]
def canopy(kind):
    S=48;s,c=surf(S,S);rx=rng.uniform(16,19.5);ry=rng.uniform(17,20.5);cx,cy=24,23.5
    p=blob(cx,cy,rx,ry)
    f={'n':(245,220,173),'w':(239,206,158),'g':(242,215,166),'d':(233,205,156)}[kind]
    f=np.array(f)+rng.normal(0,7)*np.array([1,.95,.8])
    c.move_to(*p[0]);[c.line_to(*q) for q in p[1:]];c.close_path();c.set_source_rgba(*rgb(f,1));c.fill_preserve();c.save();c.clip()
    g=cairo.RadialGradient(cx-5,cy-7,3,cx,cy,24);g.add_color_stop_rgba(.50,*rgb((120,66,30),0));g.add_color_stop_rgba(1,*rgb((120,66,30),.34 if kind!='d' else .46));c.set_source(g);c.paint()
    # hachuras na base direita
    nh={'n':2,'w':2,'g':2,'d':3}[kind]
    for i in range(nh):
        a0=rng.uniform(.1,1.2);r0=rng.uniform(.45,.75);x=cx+rx*r0*math.cos(a0);y=cy+ry*r0*math.sin(a0);l=rng.uniform(4,8)
        wob(c,[(x,y-l*.6),(x+rng.normal(0,.6),y),(x-1,y+l*.6)],2.4,1.6,al=.7)
    c.restore()
    q=np.vstack([p,p[:2]]);n=len(q)
    for i in range(n-1):
        ang=2*np.pi*i/len(p);w=3.7+1.7*max(0,math.sin(ang+.3))+rng.normal(0,.25);c.set_source_rgba(*rgb(INK,.95));c.set_line_width(w);c.move_to(*q[i]);c.line_to(*q[i+1]);c.stroke()
    return arr(s)
def trunkcan(kind):
    a=canopy(kind);S=48;s,c=surf(S,64)
    for x in np.linspace(14,34,4)+rng.normal(0,1.2,4): wob(c,[(x,40),(x+rng.normal(0,.7),50),(x+rng.normal(0,1),rng.uniform(51,56))],4.4,2.6)
    b=arr(s);o=np.zeros((64,48,4),np.float32);o[:]=b;t=np.zeros_like(o);t[:48]=a;al=t[...,3:]/255;return t+o*(1-al)
def tree(path,W,fill=(214,190,132),al=.95):
    a=crop(rd(path));a=np.pad(a,3);h,w=a.shape
    f=cv2.morphologyEx((a>.3).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)).astype(np.float32);cnt,_=cv2.findContours(f.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);g=np.zeros(a.shape,np.uint8);cv2.drawContours(g,cnt,-1,1,-1);f=g*.95
    H=round(h*W/w);C=INK*a[...,None]+np.array(fill)*(f*(1-a))[...,None];A=a+f*(1-a);return cv2.resize(np.dstack([C,A*255]).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)*al
def conif(small=0):
    W,H=40,60;s,c=surf(W,H);cx=20;top=4+rng.uniform(0,4);bw=rng.uniform(11,14);bot=50
    L=[(cx,top)];R=[(cx,top)];n=5
    for i in range(1,n+1):
        y=top+(bot-top)*i/n;x=bw*i/n
        L+= [(cx-x-rng.uniform(0,1.5),y),(cx-x*.62,y-1.5)] ;R+=[(cx+x+rng.uniform(0,1.5),y),(cx+x*.62,y-1.5)]
    P=L[:-1]+R[:-1][::-1];c.move_to(*P[0]);[c.line_to(*q) for q in P[1:]];c.close_path();c.set_source_rgba(*rgb((206,186,128),1));c.fill_preserve();c.save();c.clip()
    for i in range(9):
        y=top+8+i*4.6;x=cx+rng.uniform(-1,2);wob(c,[(x,y),(x+bw*.6,y+5),(x+bw,y+9)],2.7,1.8,al=.9)
    c.restore();wob(c,L[:-1],2.6,2.9);wob(c,R[:-1],3.0,3.6);wob(c,[(cx,bot-2),(cx,bot+7)],3.2,2.4);return arr(s)
def reed():
    W,H=64,36;s,c=surf(W,H);n=rng.integers(4,7);b=26
    for i in range(n):
        x=20+24*i/(n-1)+rng.normal(0,1);d=(i-(n-1)/2)*rng.uniform(1.5,3.2);wob(c,[(x,b),(x+d*.5,b-9),(x+d,b-rng.uniform(13,21))],2.2,1.1,al=.85)
    wob(c,[(6+rng.uniform(0,6),b+2),(32,b+2.6),(58-rng.uniform(0,6),b+1.8)],1.8,1.5,al=.7)
    if rng.random()<.7: wob(c,[(18,b+7),(44+rng.uniform(-6,6),b+7)],1.6,1.2,al=.55)
    return arr(s)
def grass():
    W,H=36,24;s,c=surf(W,H);n=rng.integers(2,4);b=17
    for i in range(n):
        x=18+(i-(n-1)/2)*5;d=(i-(n-1)/2)*3.2;wob(c,[(x,b),(x+d*.6,b-5),(x+d,b-rng.uniform(7,11))],1.9,1.0,al=.7)
    return arr(s)
def shrub():
    W,H=28,24;s,c=surf(W,H);p=blob(13,11,rng.uniform(5,8),rng.uniform(4.5,6.5),14,.14);c.move_to(*p[0]);[c.line_to(*q) for q in p[1:]];c.close_path();c.set_source_rgba(*rgb((188,150,92),.8));c.fill();wob(c,np.vstack([p,p[:1]]),1.5,2.4,al=.75);wob(c,[(9,18),(20,18.6)],1.4,.9,al=.5);return arr(s)
def volcano(big):
    W,H=(200,190);s,c=surf(W,H);b=162;cx=96+rng.normal(0,2);top=78 if big else 88;cr=15 if big else 12;hw=84
    f=lambda u:top+(b-top)*(u**.62)
    lx=[(cx-cr-(hw-cr)*u,top+(b-top)*u**.72+rng.normal(0,.8)) for u in np.linspace(0,1,16)]
    rx=[(cx+cr+(hw-cr)*u,top+3+(b-top)*u**.72+rng.normal(0,.8)) for u in np.linspace(0,1,16)]
    rim=[(cx-cr,top),(cx-cr*.45,top+7),(cx,top+4),(cx+cr*.5,top+9),(cx+cr,top+3)]
    P=lx[::-1]+rim[1:-1]+rx;c.move_to(*P[0]);[c.line_to(*q) for q in P[1:]];c.close_path()
    g=cairo.LinearGradient(0,top,0,b);g.add_color_stop_rgba(0,*rgb((236,214,166),1));g.add_color_stop_rgba(.75,*rgb((236,214,166),.95));g.add_color_stop_rgba(1,*rgb((236,214,166),0));c.set_source(g);c.fill_preserve();c.save();c.clip()
    g=cairo.LinearGradient(cx-10,0,cx+70,0);g.add_color_stop_rgba(0,*rgb((150,84,40),0));g.add_color_stop_rgba(.5,*rgb((150,84,40),.50));g.add_color_stop_rgba(1,*rgb((150,84,40),.25));c.set_source(g);c.paint()
    g=cairo.RadialGradient(cx,top+4,2,cx,top+4,30);g.add_color_stop_rgba(0,*rgb((190,62,20),.85));g.add_color_stop_rgba(1,*rgb((190,62,20),0));c.set_source(g);c.paint()
    for i in range(15):
        u=.08+i/15*.86;x=cx+cr*.2+(hw*.93-cr)*u*rng.uniform(.93,1);y=top+3+(b-top)*u**.72;l=rng.uniform(20,40)*(1-.35*u);wob(c,[(x,y),(x-l*.10,y+l*.5),(x-l*.05,y+l)],4.2,2.0,al=.95)
    for i in range(4):
        x=cx-rng.uniform(16,50);y=rng.uniform(top+40,b-18);wob(c,[(x,y),(x-7,y+9),(x-12,y+14)],2.6,1.6,al=.7)
    c.restore();wob(c,lx,5.4,3.6);wob(c,rim,4.8,4.8);wob(c,rx,6.0,4.2)
    # fumaca
    x,y=cx,top-2;R=[7,10,13,16] if big else [6,8.5,11]
    for i,r in enumerate(R):
        x+=rng.uniform(2,6)*(1 if i%2 else -.2);y-=r*1.05;p=blob(x,y,r*1.15,r*.9,20,.07);c.move_to(*p[0]);[c.line_to(*q) for q in p[1:]];c.close_path();c.set_source_rgba(*rgb((226,204,160),.92));c.fill();k=int(rng.integers(0,6));q=np.roll(p,-k,axis=0)[:15];wob(c,q,3.4,1.8,al=.9);wob(c,[(x-r*.3,y),(x,y-r*.35),(x+r*.4,y-r*.1)],2.0,1.2,al=.6)
    return arr(s)
def volcao(kind):
    W,H=440,400;s,c=surf(W,H);b=352;cx=214+rng.normal(0,4);top={'f':132,'a':150,'m':176}[kind];cr={'f':24,'a':34,'m':27}[kind];hw=200;ex=.66 if kind=='f' else .72
    Yf=lambda u:top+(b-top)*u**ex
    U=np.linspace(0,1,40);jl=np.cumsum(rng.normal(0,.5,40));jl-=np.linspace(0,jl[-1],40);jr=np.cumsum(rng.normal(0,.5,40));jr-=np.linspace(0,jr[-1],40)
    lx=[(cx-cr-(hw-cr)*u,Yf(u)+j*1.6) for u,j in zip(U,jl)];rx=[(cx+cr+(hw-cr)*u,Yf(u)+5+j*1.6) for u,j in zip(U,jr)]
    n=7;rim=[(cx-cr+2*cr*i/n,top+(5*i/n)+(0 if i in(0,n) else rng.uniform(3,13))) for i in range(n+1)]
    P=lx[::-1]+rim[1:-1]+rx;c.move_to(*P[0]);[c.line_to(*q) for q in P[1:]];c.close_path()
    g=cairo.LinearGradient(0,top,0,b+4);g.add_color_stop_rgba(0,*rgb((238,219,174),1));g.add_color_stop_rgba(.72,*rgb((236,214,166),.96));g.add_color_stop_rgba(1,*rgb((236,214,166),0));c.set_source(g);c.fill_preserve();c.save();c.clip()
    g=cairo.LinearGradient(cx-6,0,cx+150,0);g.add_color_stop_rgba(0,*rgb((140,80,38),0));g.add_color_stop_rgba(.22,*rgb((140,80,38),.55));g.add_color_stop_rgba(1,*rgb((140,80,38),.12));c.set_source(g);c.paint()
    if kind=='f':
        Z=[(cx-cr-30,top-6)]
        for i,x in enumerate(np.linspace(cx-cr-34,cx+cr+36,13)): Z.append((x,Yf(min(1,abs(x-cx)/(hw)))*0+top+ (34 if i%2 else 62)+rng.normal(0,5)))
        Z.append((cx+cr+34,top-6));c.move_to(*Z[0]);[c.line_to(*q) for q in Z[1:]];c.close_path();c.set_source_rgba(*rgb((250,243,224),.96));c.fill();wob(c,Z[1:-1],2.4,2.4,al=.8)
    else:
        g=cairo.RadialGradient(cx,top+6,3,cx,top+6,74);g.add_color_stop_rgba(0,*rgb((186,58,18),.85));g.add_color_stop_rgba(.5,*rgb((186,70,24),.35));g.add_color_stop_rgba(1,*rgb((186,62,20),0));c.set_source(g);c.paint()
    # hachura inclinada, como a dos outros montes
    for i in range(34):
        u=(i+.5)/34;y0=top+18+(b-top-24)*u;xr=cx+cr+(hw-cr)*max(0,((y0-top-5)/(b-top)))**(1/ex)-6;ln=(xr-cx)*rng.uniform(.50,.80)*(1-.18*u);
        if kind=='f' and y0<top+62: ln*=.35
        x0=xr-ln;pts=[(xr,y0-5),(xr-ln*.5,y0+1.5+rng.normal(0,1.2)),(x0,y0+7+rng.normal(0,1.5))];wob(c,pts,3.4,1.3,al=.92)
    for i in range(9):
        u=rng.uniform(.3,.9);y=Yf(u)+16;x=cx-cr-(hw-cr)*u*rng.uniform(.55,.93);wob(c,[(x,y),(x-8,y+10),(x-15,y+17)],2.2,1.2,al=.6)
    for i in range(5):
        x=cx+rng.uniform(-26,14);y=top+rng.uniform(34,110);wob(c,[(x,y),(x+rng.uniform(-6,2),y+16),(x+rng.uniform(-9,3),y+34)],2.2,1.2,al=.55)
    c.restore();wob(c,lx,5.2,3.0);wob(c,rim,4.4,4.4);wob(c,rx,6.0,3.6)
    x,y=cx+2,top-4;R={'f':[8,11,14],'a':[13,19,25,31],'m':[10,14,18]}[kind]
    for i,r in enumerate(R):
        x+=r*(.45 if i%2 else -.12);y-=r*1.02;p=blob(x,y,r*1.18,r*.92,26,.07);c.move_to(*p[0]);[c.line_to(*q) for q in p[1:]];c.close_path();c.set_source_rgba(*rgb((228,207,164),.94));c.fill();k=int(rng.integers(0,8));q=np.roll(p,-k,axis=0)[:19];wob(c,q,3.0,1.5,al=.88)
        t=np.linspace(2.6,5.4,8);wob(c,np.c_[x+r*.55*np.cos(t),y+r*.45*np.sin(t)],1.8,.9,al=.55)
    return arr(s)
