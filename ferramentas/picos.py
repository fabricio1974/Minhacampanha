# picos a nanquim com hachura fina, desenhados para cada tamanho de tela (3 px de atlas = 1 px css)
from atlas_base import *
def jag(p0,p1,n,amp,rng,bow=0.):
    """linha quebrada de p0 a p1, com saliencias"""
    t=np.sort(np.r_[0,np.clip(np.linspace(0,1,n+1)[1:-1]+rng.uniform(-.35,.35,n-1)/n,.04,.96),1]);d=np.array(p1)-np.array(p0);L=np.hypot(*d);nx,ny=-d[1]/L,d[0]/L
    o=rng.uniform(-1,1,len(t))*amp;o[1::2]=np.abs(o[1::2]);o[::2]=-np.abs(o[::2])*.8;o[0]=o[-1]=0;o=o+bow*np.sin(np.pi*t)*L
    return np.c_[p0[0]+d[0]*t+nx*o,p0[1]+d[1]*t+ny*o]
def at(poly,x=None,y=None):
    if x is not None: return np.interp(x,poly[:,0],poly[:,1])
def traco(c,pts,w0,w1,al=.96):
    pts=np.asarray(pts,float);q=[pts[0]]
    for a,b in zip(pts[:-1],pts[1:]):
        L=np.hypot(*(b-a));n=max(1,int(L/5));
        for i in range(1,n+1): q.append(a+(b-a)*i/n+rng.normal(0,.28,2)*(i<n))
    n=len(q)-1
    for i in range(n):
        c.set_source_rgba(*rgb(INK,al));c.set_line_width(max(.7,(w0+(w1-w0)*i/n)*rng.uniform(.85,1.15)));c.move_to(*q[i]);c.line_to(*q[i+1]);c.stroke()
def monte(css,alt=1.,quente=0.,sub=None):
    K=3;W=int(css*K);H=int(W*1.02)+8;s,c=surf(W+10,H);b=H-6;x0=5
    r=rng.uniform(.56,.80)*alt;ap=(x0+W*rng.uniform(.36,.62),b-W*r);n=2 if css<26 else 3 if css<40 else 5
    fl=(x0,b-rng.uniform(0,.05)*W);fr=(x0+W,b-rng.uniform(0,.05)*W)
    E=jag(fl,ap,n+rng.integers(0,2),W*.028,rng,bow=.035);D=jag(ap,fr,n+rng.integers(0,2),W*.032,rng,bow=-.045)
    top=np.vstack([E,D[1:]])
    # miolo de papel, some na base
    P=np.vstack([top,[fr[0]-W*.12,b+2],[fl[0]+W*.12,b+2]]);c.move_to(*P[0]);[c.line_to(*q) for q in P[1:]];c.close_path()
    g=cairo.LinearGradient(0,ap[1],0,b+2);A=(240,218,172);g.add_color_stop_rgba(0,*rgb(A,1));g.add_color_stop_rgba(.70,*rgb(A,.97));g.add_color_stop_rgba(1,*rgb(A,.0));c.set_source(g);c.fill_preserve();c.save();c.clip()
    # crista que desce do cume
    cx=ap[0]+W*rng.uniform(-.02,.05);ce=(cx+W*rng.uniform(-.02,.08),ap[1]+(b-ap[1])*rng.uniform(.62,.82));C=jag(ap,ce,3 if css<40 else 5,W*.03,rng)
    # aguada na face direita
    F=np.vstack([C,[ce[0]+W*.06,b],[fr[0],b],D[::-1]]);c.move_to(*F[0]);[c.line_to(*q) for q in F[1:]];c.close_path()
    g=cairo.LinearGradient(cx,0,fr[0],0);sh=(150,96,48);g.add_color_stop_rgba(0,*rgb(sh,.36));g.add_color_stop_rgba(.55,*rgb(sh,.20));g.add_color_stop_rgba(1,*rgb(sh,.04));c.push_group();c.set_source(g);c.fill();m=c.pop_group();c.set_source(m);v=cairo.LinearGradient(0,ap[1]+(b-ap[1])*.35,0,b-2);v.add_color_stop_rgba(0,0,0,0,1);v.add_color_stop_rgba(1,0,0,0,0);c.mask(v)
    # hachuras finas: partem da encosta direita e descem
    gap=1.6*K if css<34 else 1.8*K;x=cx+gap*.7
    while x<fr[0]-W*.06:
        y=np.interp(x,D[:,0],D[:,1]);u=(x-cx)/(fr[0]-cx);l=(b-y)*(.92-.22*u)*rng.uniform(.66,1.0)
        if l>2.2*K:
            sl=rng.uniform(.10,.20)*l;traco(c,[(x,y+1),(x-sl*.4,y+l*.5),(x-sl,y+l)],.80*K*(1.15 if css<40 else 1),.48*K*(1.2 if css<40 else 1),.97)
        x+=gap*rng.uniform(.82,1.2)
    # poucas marcas na face clara
    for i in range(2 if css<26 else 4 if css<40 else 7):
        x=rng.uniform(fl[0]+W*.16,ap[0]-W*.07);y=np.interp(x,E[:,0],E[:,1])+rng.uniform(.08,.3)*(b-ap[1]);l=rng.uniform(.09,.17)*W;traco(c,[(x,y),(x-l*.35,y+l)],.55*K,.35*K,.7)
    c.restore()
    E_=1.17 if css<40 else 1.0;traco(c,C,.95*K*E_,.55*K*E_,.92);traco(c,E,1.1*K*E_,1.35*K*E_);traco(c,D,1.65*K*E_,1.2*K*E_)
    return arr(s)
def junta(a,b,dx,dy):
    """b na frente de a"""
    H=max(a.shape[0],b.shape[0]);W=max(a.shape[1],b.shape[1]);o=np.zeros((H,W,4),np.float32);h,w=a.shape[:2];o[H-h-dy:H-dy,dx:dx+w]=a if H-h-dy>=0 else 0
    h,w=b.shape[:2];x=0 if dx+a.shape[1]>w else 0;r=o[H-h:,x:x+w];al=b[...,3:]/255;o[H-h:,x:x+w]=b+r*(1-al);return o
def massa(css,**k):
    m=monte(css,**k)
    if rng.random()<(.30 if css<40 else .55):
        s=monte(css*rng.uniform(.42,.58),alt=k.get('alt',1)*1.0);dx=0 if rng.random()<.5 else max(0,m.shape[1]-s.shape[1]);m=junta(s,m,dx,int(m.shape[0]*.02)) if rng.random()<.5 else junta(m,np.pad(s,((0,0),(dx,m.shape[1]-s.shape[1]-dx),(0,0))),0,0)
    return m
def colina(css):
    K=3;W=int(css*K);H=int(W*.5)+8;s,c=surf(W+10,H);b=H-6;x0=5;ap=(x0+W*rng.uniform(.40,.55),b-W*rng.uniform(.26,.36))
    t=np.linspace(0,1,9);f=lambda a,b_,e:np.c_[a[0]+(b_[0]-a[0])*t,a[1]+(b_[1]-a[1])*(np.sin(t*np.pi/2)**e)]
    E=f((x0,b),ap,1.0);D=np.c_[ap[0]+(x0+W-ap[0])*t,ap[1]+(b-ap[1])*(1-np.cos(t*np.pi/2))**.9];top=np.vstack([E,D[1:]])
    c.move_to(*top[0]);[c.line_to(*q) for q in top[1:]];c.close_path();g=cairo.LinearGradient(0,ap[1],0,b);A=(240,218,172);g.add_color_stop_rgba(0,*rgb(A,1));g.add_color_stop_rgba(.6,*rgb(A,.9));g.add_color_stop_rgba(1,*rgb(A,0));c.set_source(g);c.fill_preserve();c.save();c.clip()
    x=ap[0]+2.2*K
    while x<x0+W*.93:
        y=np.interp(x,D[:,0],D[:,1]);l=(b-y)*rng.uniform(.45,.8);
        if l>1.6*K: traco(c,[(x,y+1),(x-l*.12,y+l)],.6*K,.36*K,.85)
        x+=1.9*K*rng.uniform(.8,1.2)
    c.restore();traco(c,top,.95*K,1.1*K);return arr(s)
def boca(fria):
    """cratera vista de perto: so a boca, a fumaca e a queda em volta"""
    W,H=300,300;s,c=surf(W,H);cx,cy=150,214;rx,ry=66,24
    g=cairo.RadialGradient(cx,cy,4,cx,cy,120);g.add_color_stop_rgba(0,*rgb((240,218,172),.95));g.add_color_stop_rgba(.55,*rgb((240,218,172),.7));g.add_color_stop_rgba(1,*rgb((240,218,172),0));c.save();c.translate(0,cy*.45);c.scale(1,.55);c.set_source(g);c.arc(cx,cy,120,0,7);c.fill();c.restore()
    p=blob(cx,cy,rx,ry,46,.035);e=blob(cx+2,cy+5,rx*.72,ry*.62,40,.05)
    c.move_to(*p[0]);[c.line_to(*q) for q in p[1:]];c.close_path();c.set_source_rgba(*rgb((226,196,146),1));c.fill()
    c.move_to(*e[0]);[c.line_to(*q) for q in e[1:]];c.close_path();c.set_source_rgba(*rgb((104,62,34) if fria else (150,52,20),1));c.fill_preserve();c.save();c.clip()
    for i in range(16): x=cx-50+i*6.6;traco(c,[(x,cy-14),(x-2,cy-14+rng.uniform(8,16))],2.0,1.0,.9)
    c.restore();traco(c,np.vstack([p,p[:1]]),3.6,3.6);traco(c,np.vstack([e,e[:1]]),2.4,2.4)
    for a in np.linspace(0,2*np.pi,64,endpoint=False):
        if math.sin(a)<-.55 and rng.random()<.5: continue
        r0=1.07;l=rng.uniform(.35,.75)*(1 if math.cos(a)>-.2 else .6);traco(c,[(cx+rx*r0*math.cos(a),cy+ry*r0*math.sin(a)),(cx+(rx*r0+34*l)*math.cos(a),cy+(ry*r0+34*l)*math.sin(a)+4)],2.1,.9,.88)
    x,y=cx+4,cy-14
    for i,r in enumerate([12,18,25,33] if not fria else [9,13,17]):
        x+=r*(.42 if i%2 else -.15);y-=r*1.02;b=blob(x,y,r*1.2,r*.92,28,.07);c.move_to(*b[0]);[c.line_to(*q) for q in b[1:]];c.close_path();c.set_source_rgba(*rgb((232,212,170),.95));c.fill();k=int(rng.integers(0,8));traco(c,np.roll(b,-k,axis=0)[:20],2.6,1.3,.9);t=np.linspace(2.6,5.4,8);traco(c,np.c_[x+r*.55*np.cos(t),y+r*.45*np.sin(t)],1.7,.9,.6)
    return arr(s)
def vulcao2(css,tipo):
    """cone com boca, na mesma pena dos outros montes. tipo: f (neve), a (ativo), m (menor)"""
    K=3;W=int(css*K);H=int(W*1.25)+8;s,c=surf(W+10,H);b=H-6;x0=5;cx=x0+W*.48;h=W*{'f':.60,'a':.56,'m':.50}[tipo];top=b-h;cr=W*{'f':.065,'a':.095,'m':.08}[tipo]
    U=np.linspace(0,1,max(8,int(css/4)));ex=.62 if tipo=='f' else .70;hw=W*.5
    jj=lambda: np.r_[0,rng.normal(0,W*.006,len(U)-2),0]
    E=np.c_[cx-cr-(hw*.96-cr)*U+jj(),top+h*U**ex][::-1];D=np.c_[cx+cr+(hw*1.04-cr)*U+jj(),top+W*.012+(h-W*.012)*U**ex]
    n=5;R=[(cx-cr+2*cr*i/n,top+W*.012*i/n+(0 if i in(0,n) else rng.uniform(.02,.05)*W)) for i in range(n+1)]
    P=np.vstack([E,R[1:-1],D]);c.move_to(*P[0]);[c.line_to(*q) for q in P[1:]];c.close_path();A=(242,221,176);g=cairo.LinearGradient(0,top,0,b);g.add_color_stop_rgba(0,*rgb(A,1));g.add_color_stop_rgba(.72,*rgb(A,.97));g.add_color_stop_rgba(1,*rgb(A,0));c.set_source(g);c.fill_preserve();c.save();c.clip()
    c.push_group();g=cairo.LinearGradient(cx,0,cx+hw,0);sh=(150,92,46);g.add_color_stop_rgba(0,*rgb(sh,0));g.add_color_stop_rgba(.12,*rgb(sh,.38));g.add_color_stop_rgba(1,*rgb(sh,.05));c.set_source(g);c.paint();m=c.pop_group();c.set_source(m);v=cairo.LinearGradient(0,top+h*.3,0,b-2);v.add_color_stop_rgba(0,0,0,0,1);v.add_color_stop_rgba(1,0,0,0,0);c.mask(v)
    if tipo!='f':
        g=cairo.RadialGradient(cx,top+W*.02,1,cx,top+W*.02,W*.26);g.add_color_stop_rgba(0,*rgb((190,58,18),.85));g.add_color_stop_rgba(.45,*rgb((190,72,26),.36));g.add_color_stop_rgba(1,*rgb((190,62,20),0));c.set_source(g);c.paint()
    x=cx+cr*.2+1.6*K;gap=(1.75 if css<44 else 2.05)*K
    while x<cx+hw*.97:
        y=np.interp(x,D[:,0],D[:,1]);u=(x-cx)/hw;l=(b-y)*(.74-.2*u)*rng.uniform(.62,1)
        if l>2*K: sl=rng.uniform(.02,.10)*l;traco(c,[(x,y+1),(x+sl*.4,y+l*.5),(x+sl,y+l)],.68*K,.4*K,.92)
        x+=gap*rng.uniform(.82,1.2)
    if tipo=='f':
        z=[(cx-W*.2,top-9)];k=9
        for i,x in enumerate(np.linspace(cx-W*.17,cx+W*.18,k)): z.append((x,top+W*(.085 if i%2 else .165)+rng.normal(0,W*.008)))
        z.append((cx+W*.2,top-9));c.move_to(*z[0]);[c.line_to(*q) for q in z[1:]];c.close_path();c.set_source_rgba(*rgb((252,245,228),.97));c.fill();traco(c,z[1:-1],.75*K,.75*K,.85)
    for i in range(2 if css<44 else 5):
        x=rng.uniform(cx-hw*.75,cx-cr*1.6);y=np.interp(x,E[:,0],E[:,1])+rng.uniform(.1,.35)*h;l=rng.uniform(.08,.15)*W;traco(c,[(x,y),(x-l*.45,y+l)],.6*K,.36*K,.7)
    c.restore();traco(c,E,.95*K,1.25*K);traco(c,R,1.15*K,1.15*K);traco(c,D,1.5*K,1.05*K)
    x,y=cx+1,top-W*.01;rs={'f':[.03,.042],'a':[.036,.054,.074,.094],'m':[.032,.046]}[tipo]
    for i,r in enumerate(rs):
        r*=W;x+=r*(.42 if i%2 else -.12);y-=r*1.05;q=blob(x,y,r*1.2,r*.92,22,.06);c.move_to(*q[0]);[c.line_to(*p) for p in q[1:]];c.close_path();c.set_source_rgba(*rgb((234,212,168),.95));c.fill();k=int(rng.integers(0,6));traco(c,np.roll(q,-k,axis=0)[:16],.85*K,.5*K,.9)
    return arr(s)
