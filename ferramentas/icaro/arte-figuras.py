# figuras do perfil Ícaro: árvores, casas e monumentos gregos, com a mesma pena e a mesma aguada de ../arvores3d.py
# python3 arte-figuras.py  -> mundos/icaro/assets/arvores.webp e .json. Os outros arte-*.py reaproveitam este arquivo.
import os,sys
AQUI=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.environ['ARTE'];RAIZ=os.path.join(AQUI,'..','..');src=open(os.path.join(AQUI,'..','arvores3d.py')).read();exec(src[:src.index("V=[((190,188,120)")])
OUT=os.path.join(RAIZ,'mundos/icaro/assets');PROVA=os.environ.get('PROVA','/tmp/prova-icaro');os.makedirs(OUT,exist_ok=True);os.makedirs(PROVA,exist_ok=True)
rng=np.random.default_rng(44)
PED=(226,206,166);PEDE=(150,120,86);PEDF=(120,92,64);TER=(204,122,76);TERE=(132,66,38);CAL=(251,244,226);CALE=(206,188,154);AZ=(92,128,150);AZE=(54,82,104);BUR=(46,26,14);FERR=(176,66,34);ADB=(232,200,146);ADBE=(170,126,78)
def grad(c,p,a,b,vert=False):
    x=[q[0] for q in p];y=[q[1] for q in p];g=cairo.LinearGradient(0,min(y),0,max(y)) if vert else cairo.LinearGradient(min(x),0,max(x),0);g.add_color_stop_rgba(0,*rgb(a));g.add_color_stop_rgba(1,*rgb(b));c.set_source(g)
def muro(c,p,a=PED,b=PEDE,fiada=6.5,w=2.5,al=.5,junta=1.):
    """parede de pedra seca: fiadas tortas e juntas soltas"""
    pol(c,p);grad(c,p,a,b);c.fill_preserve();c.save();c.clip();x0,x1=min(q[0] for q in p),max(q[0] for q in p);y0,y1=min(q[1] for q in p),max(q[1] for q in p);y=y1;r=0
    while y>y0:
        n=max(2,int((x1-x0)/14));L=[(x0+(x1-x0)*i/n,y+rng.normal(0,.7)) for i in range(n+1)]
        for i in range(n):
            if rng.random()<.72*junta: tr(c,[L[i],L[i+1]],1.15,1.15,al=al)
        x=x0+rng.uniform(1,7)
        while x<x1:
            if rng.random()<.62*junta: tr(c,[(x,y),(x+rng.normal(0,.6),y-fiada)],1.1,1.0,al=al*.95)
            if rng.random()<.10: c.rectangle(x,y-fiada+.6,rng.uniform(5,9),fiada-1.2);c.set_source_rgba(*rgb((255,240,206) if rng.random()<.5 else (120,84,52),.28));c.fill()
            x+=rng.uniform(6,12)
        y-=fiada*rng.uniform(.88,1.12);r+=1
    c.restore();tr(c,list(p)+[p[0]],w,w)
def liso(c,p,a=CAL,b=CALE,w=2.4): face(c,p,a,b,w)
def vao(c,x,y,w,h,arco=False,cor=BUR,verga=True):
    """janela ou porta: buraco escuro, com verga de pedra"""
    if arco: P=[(x-w/2,y+h),(x-w/2,y+w*.45)]+[(x-w/2*math.cos(t),y+w*.45-w/2*math.sin(t)) for t in np.linspace(0,math.pi,7)]+[(x+w/2,y+w*.45),(x+w/2,y+h)]
    else: P=[(x-w/2,y),(x+w/2,y),(x+w/2,y+h),(x-w/2,y+h)]
    pol(c,P);c.set_source_rgba(*rgb(cor));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.5);c.stroke()
    if verga and not arco: tr(c,[(x-w/2-2,y-1.4),(x+w/2+2,y-1.4)],2.6,2.6,col=(238,220,180));tr(c,[(x-w/2-2,y-2.9),(x+w/2+2,y-2.9)],1.1,1.1,al=.8)
def telha(c,x,y,w,h,a=TER,b=TERE,cume=.62,aba=4,n=None):
    """telhado baixo de telha de barro. y = beiral"""
    P=[(x-w-aba,y),(x-w*cume,y-h),(x+w*cume,y-h),(x+w+aba,y)];pol(c,P);g=cairo.LinearGradient(x-w,y-h,x+w,y);g.add_color_stop_rgba(0,*rgb(mix(a,(255,244,214),.22)));g.add_color_stop_rgba(1,*rgb(b));c.set_source(g);c.fill_preserve();c.save();c.clip();n=n or max(4,int(w/3.6))
    for i in range(n+1):
        u=(i+.5)/(n+1)*2-1;tr(c,[(x+u*w*cume,y-h),(x+u*(w+aba),y)],1.3,1.7,al=.6)
    for k in(.36,.7): tr(c,[(x-w-aba,y-h*k+rng.normal(0,.5)),(x,y-h*k),(x+w+aba,y-h*k+rng.normal(0,.5))],1.0,1.0,al=.38)
    c.restore();tr(c,P+[P[0]],2.5,2.5);m=int((2*w+2*aba)/6)
    for i in range(m): xx=x-w-aba+(i+.5)*(2*w+2*aba)/m;c.arc(xx,y+.4,2.1,0,math.pi);c.set_source_rgba(*rgb(b));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.1);c.stroke()
    tr(c,[(x-w*cume-1,y-h-.6),(x+w*cume+1,y-h-.6)],3.6,3.6);tr(c,[(x-w*cume,y-h-1.2),(x+w*cume,y-h-1.2)],1.3,1.3,col=a)
def cruz(c,x,y,h=11,w=2.4):
    for k,q in((1.9,INK),(0,(222,190,120))): tr(c,[(x,y),(x,y-h)],w+k,w+k,col=q);tr(c,[(x-h*.3,y-h*.68),(x+h*.3,y-h*.68)],w+k,w+k,col=q)
def cupula(c,x,y,r,tb=9,a=TER,b=TERE,pa=PED,pb=PEDE,jan=3,cz=11,achat=.92):
    """tambor com janelas em arco e cúpula de telha. y = base do tambor"""
    muro(c,[(x-r*.92,y-tb),(x+r*.92,y-tb),(x+r*.92,y),(x-r*.92,y)],pa,pb,4.5,2.1) if pa is PED else liso(c,[(x-r*.92,y-tb),(x+r*.92,y-tb),(x+r*.92,y),(x-r*.92,y)],pa,pb,2.1)
    for i in range(jan): vao(c,x+(i-(jan-1)/2)*r*1.7/jan,y-tb+1.8,r*.62/jan*1.35,tb-2.6,True)
    t=np.linspace(math.pi,2*math.pi,19);P=[(x+r*1.06*math.cos(q),y-tb+r*achat*math.sin(q)) for q in t];pol(c,P);g=cairo.RadialGradient(x-r*.4,y-tb-r*.6,r*.1,x,y-tb,r*1.25);g.add_color_stop_rgba(0,*rgb(mix(a,(255,246,222),.42)));g.add_color_stop_rgba(.45,*rgb(a));g.add_color_stop_rgba(1,*rgb(b));c.set_source(g);c.fill_preserve();c.save();c.clip()
    for u in np.linspace(-.82,.82,max(5,int(r/2.6))): tr(c,[(x+u*r*.12,y-tb-r*achat),(x+u*r*.72,y-tb-r*.62*achat),(x+u*r*1.06,y-tb)],1.0,1.4,al=.5)
    c.restore();tr(c,P+[P[0]],2.5,2.5);tr(c,[(x-r*1.12,y-tb+.4),(x+r*1.12,y-tb+.4)],3,3)
    if cz: cruz(c,x,y-tb-r*achat+1,cz)
def ameia(c,x0,x1,y,n,h=5,a=PED,b=PEDE):
    d=(x1-x0)/(2*n-1)
    for i in range(n): p=[(x0+2*i*d,y-h),(x0+(2*i+1)*d,y-h),(x0+(2*i+1)*d,y+1),(x0+2*i*d,y+1)];face(c,p,mix(a,b,i/n*.8),None,1.9)
def torreM(c,x,b,w,h,lado=.36,ameias=True,and_=4,porta=True,a=PED,e=PEDE,mata=True):
    """torre de guerra da Mani: quadrada, alta, janelas miúdas, lateral na sombra"""
    s=w*lado;t=.90;x0,x1=x-w/2-s/2,x+w/2-s/2;y=b-h;F=[(x0+w*(1-t)/2,y),(x1-w*(1-t)/2,y),(x1,b),(x0,b)];D=[(x1-w*(1-t)/2,y),(x1+s*.92-w*(1-t)/2,y+2),(x1+s,b-3),(x1,b)]
    muro(c,D,mix(a,e,.75),mix(e,PEDF,.8),6,2.3);muro(c,F,mix(a,(255,248,226),.18),mix(a,e,.55),6.2,2.5)
    for k in(.30,.62):
        if h>62: tr(c,[(x0+w*(1-t)/2*(1-k)-.6,y+h*k),(x1-w*(1-t)/2*(1-k)+.6,y+h*k),(x1+s*.95,y+h*k+.8)],2.6,2.2,al=.72);tr(c,[(x0+w*(1-t)/2*(1-k)-.6,y+h*k-1.6),(x1-w*(1-t)/2*(1-k),y+h*k-1.6)],1.3,1.3,col=(250,234,198))
    for i in range(and_):
        yy=y+h*(.09+i*.235)
        if yy>b-14: break
        xs=[x-s/2] if (i+int(w))%2 else [x-s/2-w*.21,x-s/2+w*.21]
        for xx in xs: vao(c,xx,yy,max(3.2,w*.13),max(5.4,w*.2))
        if i%2==0: vao(c,x1+s*.45,yy+2,2.6,6,verga=False)
    if porta: vao(c,x-s/2,b-14,w*.24,13,True)
    if ameias: ameia(c,x0+w*(1-t)/2-1,x1-w*(1-t)/2+.6,y,3 if w<26 else 4,max(4.5,w*.18),mix(a,(255,248,226),.12),mix(a,e,.6));face(c,[(x1+s*.5,y-3.5),(x1+s*.9-1,y-3),(x1+s*.9-1,y+3),(x1+s*.5,y+2)],mix(a,e,.9),None,1.7)
    else: tr(c,[(x0+w*(1-t)/2-2,y),(x1-w*(1-t)/2+1,y),(x1+s*.92,y+2)],3.6,3.2)
    if mata and w>15: vao(c,x-s/2,y+h*.03+1,w*.3,3.4,verga=False)
def casaM(c,x,b,w,h,th=13,a=PED,e=PEDE,porta=1,jan=2,cor=BUR):
    muro(c,[(x-w,b-h),(x+w,b-h),(x+w,b),(x-w,b)],mix(a,(255,248,226),.12),e,5.6);vao(c,x+w*.42*porta,b-15,8,14.5,False,cor)
    for i in range(jan): vao(c,x-w*.62*porta+i*w*.52*porta,b-h+6,4.8,6.6)
    telha(c,x,b-h+1,w,th)
def casinha(v):
    s,c=surf();b=174
    if v==0: sombra(c,96,b,44);casaM(c,96,b,30,25,17,porta=1)
    elif v==1: sombra(c,96,b,30);torreM(c,96,b,29,72,and_=3)
    elif v==2: sombra(c,94,b,48);torreM(c,76,b,25,64,and_=3,porta=False);casaM(c,110,b,23,22,13,porta=-1,jan=1)
    else: sombra(c,96,b,46);casaM(c,82,b,20,31,12,jan=1,porta=-1);casaM(c,116,b,20,20,12,jan=1)
    return arr(s)
def casaIlha(v):
    s,c=surf();b=174;sombra(c,96,b,44)
    if v==0: liso(c,[(66,b-29),(120,b-29),(120,b),(66,b)]);tr(c,[(63,b-29),(123,b-29)],4.6,4.6);tr(c,[(63,b-29.4),(123,b-29.4)],2.2,2.2,col=CAL);liso(c,[(108,b-46),(134,b-46),(134,b),(108,b)],CAL,(190,170,136));tr(c,[(105,b-46),(137,b-46)],4.6,4.6);tr(c,[(105,b-46.4),(137,b-46.4)],2.2,2.2,col=CAL);vao(c,82,b-18,9,17.5,False,AZE);vao(c,99,b-20,6,8,False,AZE);vao(c,121,b-38,6,8,False,AZE);vao(c,121,b-19,8,18,True,AZE)
    else: liso(c,[(60,b-25),(104,b-25),(104,b),(60,b)]);t=np.linspace(math.pi,2*math.pi,13);P=[(82+22*math.cos(q),b-25+13*math.sin(q)) for q in t];liso(c,P,CAL,CALE);tr(c,[(57,b-25),(107,b-25)],2.4,2.4);liso(c,[(100,b-34),(134,b-34),(134,b),(100,b)],CAL,(190,170,136));tr(c,[(97,b-34),(137,b-34)],4.6,4.6);tr(c,[(97,b-34.4),(137,b-34.4)],2.2,2.2,col=CAL);vao(c,74,b-17,8,16.5,True,AZE);vao(c,91,b-18,5,7,False,AZE);vao(c,112,b-25,5.6,8,False,AZE);vao(c,125,b-25,5.6,8,False,AZE);[face(c,[(134+0,b-18+i*6),(139+i*4,b-18+i*6),(139+i*4,b-12+i*6),(134,b-12+i*6)],CAL,CALE,1.6) for i in range(3)]
    return arr(s)
def casaEgito(v):
    s,c=surf();b=174;sombra(c,96,b,46)
    if v==0:
        face(c,[(62,b-33),(116,b-33),(118,b),(60,b)],mix(ADB,(255,246,220),.2),ADBE);face(c,[(104,b-52),(134,b-52),(136,b),(103,b)],ADB,mix(ADBE,PEDF,.4))
        for x0,x1,y in((60,104,b-33),(103,135,b-52)): ameia(c,x0,x1,y,4,4.4,ADB,ADBE)
        vao(c,76,b-19,10,18.5,True);vao(c,95,b-23,5,7);vao(c,119,b-44,6,9,True);vao(c,119,b-22,5,7);[tr(c,[(x,b-29),(x+1,b-26)],3.4,3.4,col=MAD2) for x in(66,74,82,90)]
    else:
        face(c,[(58,b-26),(134,b-26),(136,b),(56,b)],mix(ADB,(255,246,220),.2),ADBE);cupula(c,80,b-26,15,3,mix(ADB,(255,250,230),.3),ADBE,ADB,ADBE,0,0,.86);face(c,[(104,b-46),(128,b-46),(130,b-26),(102,b-26)],ADB,ADBE);tr(c,[(101,b-46),(131,b-46)],3.4,3.4)
        for i in range(3): vao(c,108+i*8,b-41,3.2,4,verga=False)
        vao(c,96,b-19,10,18.5,True);vao(c,70,b-18,5,7);vao(c,120,b-18,5,7)
    return arr(s)
def coluna(c,x,b,h,w=7,quebra=False,jon=False):
    P=[(x-w*.5,b),(x-w*.42,b-h),(x+w*.42,b-h),(x+w*.5,b)]
    if quebra: P=[(x-w*.5,b),(x-w*.44,b-h+4),(x-w*.1,b-h-2),(x+w*.2,b-h+3),(x+w*.44,b-h+1),(x+w*.5,b)]
    face(c,P,(250,238,208),(176,146,106),2.1);[tr(c,[(x+u*w,b-2),(x+u*w*.9,b-h+4)],1.0,1.0,al=.55) for u in(-.18,.1,.3)]
    if not quebra: face(c,[(x-w*.5,b-h),(x-w*.78,b-h-4),(x+w*.78,b-h-4),(x+w*.5,b-h)],(250,238,208),(186,156,114),1.9);face(c,[(x-w*.84,b-h-7),(x+w*.84,b-h-7),(x+w*.84,b-h-4),(x-w*.84,b-h-4)],(250,238,208),(186,156,114),1.7)
def frontao(c,x,y,w,h,a=(250,238,208),e=(182,150,108)):
    face(c,[(x-w,y-7),(x+w,y-7),(x+w,y),(x-w,y)],a,e,2.2);[tr(c,[(x-w+4+i*(2*w-8)/13,y-6),(x-w+4+i*(2*w-8)/13,y-1.5)],1.6,1.6,al=.7) for i in range(14)];P=[(x-w-4,y-7),(x,y-7-h),(x+w+4,y-7)];face(c,P,TER,TERE,2.6);Q=[(x-w+5,y-9),(x,y-3.5-h),(x+w-5,y-9)];face(c,Q,a,e,1.7);[tr(c,[(x+dx,y-10),(x+dx*.8,y-10-hh)],3,2.2,col=(150,110,70)) for dx,hh in((-14,4),(-5,8),(5,8),(14,4))]
def degraus(c,x,y,w,n=3,d=4.2,pas=4):
    for i in range(n): face(c,[(x-w-i*pas,y+i*d),(x+w+i*pas,y+i*d),(x+w+i*pas,y+(i+1)*d),(x-w-i*pas,y+(i+1)*d)],(246,232,198),(178,146,104),2)
def grande():
    """a grande cidade: templo sobre a escadaria, rotunda com cúpula e torre"""
    s,c=surf();b=180;sombra(c,96,b,72);torreM(c,42,b-22,25,96,and_=4,porta=False,mata=False)
    muro(c,[(108,b-86),(160,b-86),(162,b-20),(106,b-20)],PED,PEDE,6)
    for i in range(4): vao(c,115+i*12.6,b-79,6,13,True)
    cupula(c,134,b-86,25,13,TER,TERE,PED,PEDE,5,12,.86);muro(c,[(26,b-24),(168,b-24),(174,b),(20,b)],PED,PEDF,6)
    y=b-37;degraus(c,96,y,42,3,4.4,4.5);face(c,[(60,y-34),(132,y-34),(132,y),(60,y)],(196,162,116),(110,76,48),2);vao(c,96,y-26,13,26,False)
    for i in range(6): coluna(c,62+i*13.6,y,31,7)
    frontao(c,96,y-37,40,19);[face(c,[(76+k*0,y+13+i*4.0),(116,y+13+i*4.0),(118+i,y+17+i*4.0),(74-i,y+17+i*4.0)],(250,238,208),(190,158,114),1.6) for i in range(6) for k in(0,)];cruz(c,96,y-62,0.1) if False else tr(c,[(96,y-62),(96,y-70)],3.6,2,col=(168,118,40));return arr(s)
def cidadela():
    s,c=surf();b=178;sombra(c,96,b,64);torreM(c,56,b-26,22,84,and_=4,porta=False);torreM(c,138,b-22,24,98,and_=4,porta=False);torreM(c,86,b-34,19,62,and_=3,porta=False)
    muro(c,[(92,b-54),(130,b-54),(130,b-14),(92,b-14)],PED,PEDE,5.4);telha(c,111,b-53,19,8,cume=.8);cupula(c,111,b-60,13,8,jan=3,cz=10);[vao(c,x,b-44,4.4,10,True) for x in(100,111,122)]
    casaM(c,58,b-4,19,22,12,jan=1,porta=-1);casaM(c,134,b-3,20,20,12,jan=1);casaM(c,96,b,19,20,12,jan=1,porta=-1);return arr(s)
def redonda(c,x,b,w,h,a=PED,e=PEDF,n=4):
    t=np.linspace(0,math.pi,9);P=[(x-w*.92,b-h)]+[(x+w*.92,b-h),(x+w,b-6)]+[(x+w*math.cos(q),b-6+5*math.sin(q)) for q in t]+[(x-w,b-6)];muro(c,P,mix(a,(255,248,226),.15),e,6.4,2.6);face(c,[(x-w*1.08,b-h-6),(x+w*1.08,b-h-6),(x+w*.96,b-h+3),(x-w*.96,b-h+3)],a,e,2.3);ameia(c,x-w*1.08,x+w*1.08,b-h-6,n,6,a,e);vao(c,x-w*.2,b-h+15,3.4,10);vao(c,x+w*.3,b-h*.42,3.2,9)
def castro():
    s,c=surf();b=178;sombra(c,96,b,72);muro(c,[(72,b-96),(122,b-96),(124,b-30),(70,b-30)],mix(PED,(255,248,226),.1),PEDE,6.4);ameia(c,70,124,b-96,6,7);[vao(c,x,b-84,5,9) for x in(84,97,110)];[vao(c,x,b-62,4,8) for x in(90,104)]
    tr(c,[(97,b-100),(97,b-134)],4,3);tr(c,[(97,b-100),(97,b-134)],1.8,1.4,col=(170,122,76));face(c,[(99,b-133),(126,b-129),(118,b-122),(127,b-115),(99,b-113)],(206,92,56),(150,52,26),2.2)
    muro(c,[(38,b-44),(154,b-44),(154,b),(38,b)],PED,PEDF,6.6);ameia(c,56,136,b-44,8,6.5);redonda(c,40,b,17,62);redonda(c,152,b,17,62);P=[(82,b),(82,b-22)]+[(96-14*math.cos(q),b-22-13*math.sin(q)) for q in np.linspace(0,math.pi,9)]+[(110,b-22),(110,b)];pol(c,P);c.set_source_rgba(*rgb((236,214,170)));c.fill();tr(c,P,2.4,2.4);P=[(86,b),(86,b-21)]+[(96-10*math.cos(q),b-21-10*math.sin(q)) for q in np.linspace(0,math.pi,9)]+[(106,b-21),(106,b)];pol(c,P);c.set_source_rgba(*rgb(BUR));c.fill();[tr(c,[(x,b-1),(x,b-28)],1.6,1.6,col=(150,104,62)) for x in(90,96,102)];tr(c,[(86,b-13),(106,b-13)],1.6,1.6,col=(150,104,62));return arr(s)
def campanario():
    s,c=surf();b=180;sombra(c,96,b,30);muro(c,[(78,b-46),(114,b-46),(116,b),(76,b)],mix(PED,(255,248,226),.12),PEDE,6);vao(c,96,b-26,12,25,True);y=b-46;w=17.5
    for i in range(3):
        h=27-i*2;muro(c,[(96-w,y-h),(96+w,y-h),(96+w,y),(96-w,y)],mix(PED,(255,248,226),.12),PEDE,5,2.3)
        n=2 if i<2 else 1;[vao(c,96+(k-(n-1)/2)*w*.9,y-h+6,w*.52,h-9,True) for k in range(n)]
        if i==2: P=[(92,y-9),(93,y-15),(96,y-17.5),(99,y-15),(100,y-9)];pol(c,P);c.set_source_rgba(*rgb((196,146,62)));c.fill();tr(c,P+P[:1],1.4,1.4)
        face(c,[(96-w-3,y-h-3),(96+w+3,y-h-3),(96+w+1,y-h+1),(96-w-1,y-h+1)],(246,230,194),(170,138,98),1.9);y-=h+2;w*=.90
    telha(c,96,y-.5,w,17,cume=.05,aba=5,n=6);cruz(c,96,y-16,12);return arr(s)
def igreja():
    """igreja bizantina: nave cruzada, tambor com cúpula, absides"""
    s,c=surf();b=176;sombra(c,96,b,66);W=mix(PED,(255,248,226),.14)
    muro(c,[(36,b-30),(156,b-30),(156,b),(36,b)],W,PEDE,5.6);telha(c,96,b-29,60,13,cume=.9,aba=4)
    P=[(64,b),(64,b-48),(96,b-66),(128,b-48),(128,b)];muro(c,P,mix(W,(255,250,232),.2),PEDE,5.6)
    for y in(b-20,b-38): 
        for i in range(10): c.rectangle(65+i*6.3,y,4.6,2.6);c.set_source_rgba(*rgb((188,96,58),.9));c.fill()
    tr(c,[(59,b-45),(96,b-68),(133,b-45)],7,7);tr(c,[(60,b-46),(96,b-68.5),(132,b-46)],3.6,3.6,col=TER)
    vao(c,96,b-30,17,29.5,True);tr(c,[(96,b-22),(96,b-1)],1.4,1.4,col=(170,120,76));[vao(c,x,b-26,6,14,True) for x in(47,145)];[vao(c,x,b-24,5,12,True) for x in(75,117)];c.arc(96,b-50,5,0,7);c.set_source_rgba(*rgb(BUR));c.fill();c.arc(96,b-50,6.6,0,7);c.set_source_rgba(*rgb((188,96,58)));c.set_line_width(2);c.stroke()
    cupula(c,96,b-66,23,17,jan=5,cz=15,achat=.80);[cupula(c,x,b-42,10,7,jan=2,cz=8,achat=.8) for x in(48,144)];return arr(s)
def capela():
    s,c=surf();b=176;sombra(c,96,b,44);liso(c,[(66,b-34),(134,b-34),(134,b),(66,b)],CAL,(196,176,142));telha(c,100,b-33,35,16,cume=.86);liso(c,[(58,b),(58,b-40),(78,b-58),(98,b-40),(98,b)],(255,250,236),(226,208,176));tr(c,[(54,b-37),(78,b-60),(102,b-37)],6.4,6.4);tr(c,[(55,b-38),(78,b-60),(101,b-38)],3.2,3.2,col=TER)
    liso(c,[(70,b-82),(86,b-82),(86,b-56),(70,b-56)],(255,250,236),(222,204,170),2.2);P=[(68,b-82),(78,b-92),(88,b-82)];liso(c,P,CAL,CALE,2.2);vao(c,78,b-78,8,13,True);P=[(75.5,b-68),(76,b-73),(78,b-74.6),(80,b-73),(80.500,b-68)];pol(c,P);c.set_source_rgba(*rgb((206,156,66)));c.fill();cruz(c,78,b-91,13);vao(c,78,b-24,13,23.5,True,AZ);tr(c,[(78,b-22),(78,b-1)],1.3,1.3);[vao(c,x,b-24,5.4,10,True,AZE) for x in(110,124)];return arr(s)
def farol():
    s,c=surf();b=178;sombra(c,92,b,46);casaM(c,118,b,24,20,12,CAL,CALE,jan=1);P=[(66,b),(70,b-98),(94,b-98),(98,b)];liso(c,P,(255,250,236),(188,164,126),2.6)
    for k in(.24,.5,.76): y=b-98*k;tr(c,[(66+4*k,y),(98-4*k,y)],1.4,1.4,al=.45)
    [vao(c,82,b-98*k,5.4,9,True) for k in(.42,.68,.93)];vao(c,82,b-19,10,18.5,True,AZE);face(c,[(63,b-104),(101,b-104),(96,b-96),(68,b-96)],(246,230,194),(160,128,88),2.3);[tr(c,[(x,b-104),(x,b-112)],1.7,1.7) for x in(65,71,77,87,93,99)];tr(c,[(64,b-112),(100,b-112)],2,2)
    g=cairo.RadialGradient(82,b-117,2,82,b-117,34);g.add_color_stop_rgba(0,*rgb((255,226,140),.95));g.add_color_stop_rgba(1,*rgb((255,214,120),0));c.set_source(g);c.arc(82,b-117,34,0,7);c.fill();face(c,[(74,b-125),(90,b-125),(90,b-106),(74,b-106)],(255,240,180),(240,190,96),2.1);[tr(c,[(x,b-125),(x,b-106)],1.5,1.5) for x in(79.300,84.700)];t=np.linspace(math.pi,2*math.pi,11);P=[(82+11*math.cos(q),b-125+11*math.sin(q)) for q in t];face(c,P,FERR,(110,36,20),2.3);tr(c,[(82,b-136),(82,b-144)],2.6,1.6);return arr(s)
def torreSo():
    s,c=surf();b=180;sombra(c,96,b,40);torreM(c,98,b,42,134,lado=.40,and_=4);muro(c,[(38,b-15),(80,b-13),(80,b),(36,b)],PED,PEDE,5,2.2);return arr(s)
def ruinaG(v=0):
    s,c=surf();b=178;sombra(c,96,b,66)
    if v==0:
        degraus(c,96,b-13,56,3,4.3,4);H=[74,74,74,50,74,28];y=b-13
        for i,h in enumerate(H): coluna(c,46+i*20,y,h,10.5,quebra=i in(3,5))
        P=[(37,y-82),(37,y-95),(58,y-94),(74,y-96),(97,y-93),(100,y-87),(96,y-81)];face(c,P,(250,238,208),(182,150,108),2.4);[tr(c,[(42+i*8,y-92),(42+i*8,y-84)],2,2,al=.75) for i in range(7)];face(c,[(37,y-95),(37,y-103),(52,y-108),(62,y-102),(60,y-95)],(250,238,208),(182,150,108),2.2)
        for x,y2,r in((140,b-3,7.5),(156,b-1,6)): c.save();c.translate(x,y2);c.rotate(.2);face(c,[(-r-3,-r),(r+3,-r),(r+3,r),(-r-3,r)],(246,232,198),(170,136,96),2);c.arc(r+3,0,r,0,7);c.set_source_rgba(*rgb((226,204,160)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.8);c.stroke();c.restore()
    else:
        P=[(40,b),(40,b-66),(48,b-72),(54,b-64),(62,b-78),(70,b-92),(82,b-100),(96,b-104),(106,b-100),(112,b-90),(118,b-94),(122,b-76),(132,b-70),(136,b-50),(146,b-44),(150,b-24),(158,b-20),(158,b)];muro(c,P,mix(PED,(255,248,226),.1),PEDE,6.2,2.7)
        Q=[(76,b),(76,b-46)]+[(94-18*math.cos(q),b-46-19*math.sin(q)) for q in np.linspace(0,math.pi,11)]+[(112,b-46),(112,b)];pol(c,Q);g=cairo.LinearGradient(76,0,112,0);g.add_color_stop_rgba(0,*rgb((96,64,40)));g.add_color_stop_rgba(1,*rgb((168,132,92)));c.set_source(g);c.fill();tr(c,Q,2.4,2.4);[tr(c,[(94-19.500*math.cos(q),b-46-20.5*math.sin(q)),(94-26*math.cos(q),b-46-27*math.sin(q))],2,2,col=(188,96,58)) for q in np.linspace(.1,3.04,13)]
        vao(c,55,b-44,8,18,True,(74,48,30));vao(c,130,b-40,8,16,True,(74,48,30));coluna(c,94,b,34,7,True)
    massa(c,[(38,173,13,8),(132 if v==0 else 150,174,13,7),(70,176,12,6)],(178,176,114),(98,98,56))
    if v: massa(c,[(122,b-78,9,6),(48,b-70,8,5)],(178,176,114),(98,98,56))
    return arr(s)
def caique(c,x,b,k=1.):
    c.save();c.translate(x,b);c.scale(k,k);c.save();c.translate(0,-3);c.scale(1,.22);c.arc(0,0,64,0,7);c.set_source_rgba(*rgb((112,120,112),.45));c.fill();c.restore()
    H=[(-58,-34),(-50,-22),(-36,-8),(-8,-3),(24,-4),(46,-14),(58,-36),(50,-33),(30,-22),(0,-19),(-30,-22),(-50,-33)];Q=H;face(c,Q,(176,120,72),(88,52,28),2.8);tr(c,[(-54,-30),(-30,-19),(0,-15.5),(30,-18),(54,-32)],3.6,3.6,col=(240,224,184));tr(c,[(-47,-22),(-28,-12),(0,-9),(28,-11),(46,-20)],1.5,1.5,al=.7);c.arc(41,-21,3.2,0,7);c.set_source_rgba(*rgb((250,240,214)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.4);c.stroke();c.arc(41.6,-21,1.3,0,7);c.set_source_rgba(*rgb(INK));c.fill()
    tr(c,[(-6,-18),(-2,-106)],5.6,3.8);tr(c,[(-6,-18),(-2,-106)],2.6,1.6,col=(170,122,76))
    P=[(-47,-34)]+[(-47+(38+47)*u,-34-92*u-7*math.sin(math.pi*u)) for u in(.0,.25,.5,.75,1)][1:]+[(33,-96),(38,-62),(34,-30),(14,-24),(-16,-24)];pol(c,P);g=cairo.LinearGradient(-40,0,42,0);g.add_color_stop_rgba(0,*rgb((252,242,216)));g.add_color_stop_rgba(.6,*rgb((236,212,166)));g.add_color_stop_rgba(1,*rgb((188,148,100)));c.set_source(g);c.fill();tr(c,P+P[:1],2.4,2.4);[tr(c,[(-47+85*u,-34-92*u-3),(-16+50*u+4,-25-3*u)],1.2,1.0,al=.45) for u in(.2,.4,.6,.8)]
    tr(c,[(-54,-28),(-8,-84),(44,-134)],5,3.2);tr(c,[(-54,-28),(-8,-84),(44,-134)],2.2,1.2,col=(170,122,76));tr(c,[(-2,-106),(54,-36)],1.2,1.0,al=.7);tr(c,[(-2,-106),(-54,-34)],1.1,1.0,al=.5);face(c,[(-2,-106),(-2,-116),(-17,-112)],FERR,(130,44,22),1.6)
    for y,l in((4,46),(10,28)): tr(c,[(-l,y),(0,y+2),(l,y)],2.0,1.3,al=.6)
    c.restore()
def barco(): s,c=surf();caique(c,96,170,1.05);return arr(s)
def nau3():
    """três mastros, velas quadradas e uma latina na popa"""
    s,c=surf();b=170;c.save();c.translate(96,b-3);c.scale(1,.2);c.arc(0,0,74,0,7);c.set_source_rgba(*rgb((112,120,112),.45));c.fill();c.restore()
    tr(c,[(150,b-34),(180,b-58)],4.4,2.6);tr(c,[(150,b-34),(180,b-58)],1.8,1,col=(170,122,76))
    for x,h in((58,86),(96,122),(132,104)): tr(c,[(x,b-26),(x+1,b-26-h)],5,3);tr(c,[(x,b-26),(x+1,b-26-h)],2.2,1.2,col=(170,122,76))
    for x,y0,w,h in((96,b-124,15,17),(96,b-103,20,27),(96,b-72,24,34),(132,b-110,12,15),(132,b-91,16,23),(132,b-64,20,28)): P=[(x-w*.9,y0),(x+w*.9,y0),(x+w*1.16,y0+h*.55),(x+w,y0+h),(x+w*.3,y0+h*.86),(x-w*.3,y0+h*.86),(x-w,y0+h),(x-w*.84,y0+h*.5)];face(c,P,(252,242,216),(196,156,108),2.2);tr(c,[(x-w-3,y0),(x+w+3,y0)],3,3);[tr(c,[(x+u*w,y0+3),(x+u*w*1.1,y0+h*.8)],1,1,al=.4) for u in(-.4,.1,.55)]
    P=[(34,b-44),(74,b-108),(70,b-40),(52,b-36)];face(c,P,(252,242,216),(210,172,124),2.2);tr(c,[(30,b-40),(80,b-114)],3.4,2.4)
    H=[(26,b-46),(30,b-26),(40,b-9),(60,b-2),(116,b-2),(140,b-10),(158,b-36),(140,b-30),(118,b-22),(70,b-22),(56,b-34),(52,b-44)];face(c,H,(170,114,68),(84,48,26),2.8);tr(c,[(30,b-32),(58,b-26),(70,b-16),(118,b-16),(146,b-27)],3.2,3.2,col=(240,224,184));tr(c,[(36,b-18),(60,b-9),(116,b-9),(140,b-16)],1.5,1.5,al=.7);[vao(c,x,b-14.5,3.6,3.8,verga=False) for x in(74,86,98,110)];[vao(c,x,b-40,4,5,verga=False) for x in(35,43)]
    for x,h in((58,86),(96,122),(132,104)): face(c,[(x+1,b-26-h),(x+1,b-34-h),(x-13,b-30-h)],FERR,(130,44,22),1.5)
    for y,l in((b+4,54),(b+10,32)): tr(c,[(96-l,y),(96,y+2),(96+l,y)],2.0,1.3,al=.6)
    return arr(s)
def gruta():
    """boca de caverna na falésia, com água entrando"""
    s,c=surf();b=176;sombra(c,96,b,64);P=[(28,b),(34,b-34),(30,b-58),(44,b-76),(52,b-104),(74,b-112),(92,b-126),(118,b-116),(136,b-98),(150,b-86),(154,b-56),(164,b-30),(166,b)];P=[(x+rng.normal(0,1.5),y+rng.normal(0,1.5)) for x,y in P];pol(c,P);grad(c,P,(244,228,192),(150,116,80));c.fill_preserve();c.save();c.clip()
    for i in range(26): x=rng.uniform(100,160);y=rng.uniform(60,b);tr(c,[(x+4,y-9),(x-3,y+8)],2,1,al=.72)
    for x,y in((50,b-72),(66,b-98),(108,b-104),(46,b-40)): tr(c,[(x,y),(x+9,y+3),(x+16,y-1)],1.8,1,al=.7)
    c.restore();tr(c,P,3.4,3.4);Q=[(58,b),(60,b-30),(68,b-54),(84,b-70),(98,b-73),(114,b-62),(126,b-40),(132,b)];pol(c,Q);g=cairo.LinearGradient(0,b-70,0,b);g.add_color_stop_rgba(0,*rgb((30,16,10)));g.add_color_stop_rgba(.7,*rgb((44,30,22)));g.add_color_stop_rgba(1,*rgb((70,92,96)));c.set_source(g);c.fill();tr(c,Q,2.8,2.8)
    for x,y,h in((74,b-60,14),(86,b-70,20),(99,b-72,13),(110,b-64,19),(119,b-52,11)): pol(c,[(x-3.4,y-1),(x+3.4,y-1),(x,y+h)]);c.set_source_rgba(*rgb((222,198,154)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.4);c.stroke()
    c.save();pol(c,Q);c.clip();c.rectangle(50,b-12,90,14);c.set_source_rgba(*rgb((134,162,162)));c.fill();[tr(c,[(x,y),(x+7,y+1.6),(x+15,y)],1.4,1,al=.6) for x,y in((64,b-8),(84,b-9),(104,b-7),(76,b-3),(98,b-3),(116,b-3))];c.restore();return arr(s)
def tolo():
    """porta de tumba antiga: umbrais de pedra, verga enorme e triângulo por cima"""
    s,c=surf();b=176;sombra(c,96,b,66);t=np.linspace(np.pi,2*np.pi,15);P=[(96+62*math.cos(a)*rng.uniform(.95,1.04),b-2+88*math.sin(a)*rng.uniform(.93,1.05)) for a in t];pol(c,P);grad(c,P,(206,196,138),(116,108,66));c.fill_preserve();c.save();c.clip();[tr(c,[(x,y),(x+rng.uniform(-3,3),y-7)],2,1,al=.65) for x,y in((rng.uniform(40,152),rng.uniform(86,b)) for _ in range(34))];c.restore();tr(c,P,3.4,3.4)
    muro(c,[(56,b),(56,b-58),(74,b-74),(118,b-74),(136,b-58),(136,b)],mix(PED,(255,248,226),.1),PEDE,8,2.8);pol(c,[(78,b),(81,b-46),(111,b-46),(114,b)]);c.set_source_rgba(*rgb((34,18,10)));c.fill();tr(c,[(78,b),(81,b-46),(111,b-46),(114,b)],2.6,2.6);face(c,[(68,b-55),(124,b-55),(124,b-46),(68,b-46)],(250,238,208),(182,150,108),2.4);pol(c,[(84,b-56),(96,b-72),(108,b-56)]);c.set_source_rgba(*rgb((50,28,16)));c.fill();tr(c,[(84,b-56),(96,b-72),(108,b-56)],2.2,2.2);[tr(c,[(x,b-36+i*9),(x+3,b-32+i*9),(x,b-28+i*9)],1.5,1.2,al=.6) for x in(64,126) for i in range(3)];return arr(s)
def toca():
    s,c=surf();a=gruta;b=176;sombra(c,96,b,62);t=np.linspace(np.pi,2*np.pi,15);P=[(96+62*math.cos(a)*rng.uniform(.93,1.05),b-3+92*math.sin(a)*rng.uniform(.9,1.07)) for a in t];pol(c,P);grad(c,P,(232,210,166),(132,98,64));c.fill_preserve();c.save();c.clip()
    for i in range(26): x=rng.uniform(100,154);y=rng.uniform(90,b);tr(c,[(x+5,y-8),(x-3,y+7)],2.1,1.1,al=.8)
    c.restore();tr(c,P,3.6,3.6);Q=[(64,b),(66,b-30),(78,b-50),(92,b-57),(110,b-52),(124,b-32),(127,b)];pol(c,Q);c.set_source_rgba(*rgb((30,15,8)));c.fill();tr(c,Q,2.8,2.8)
    for k in(-1,1): c.save();c.translate(95+k*10,b-31);c.rotate(k*.35);c.scale(1,.58);c.arc(0,0,5,0,7);c.restore();c.set_source_rgba(*rgb((240,170,60)));c.fill();c.arc(95+k*9.6,b-31,1.3,0,7);c.set_source_rgba(*rgb(INK));c.fill()
    for i in range(3): tr(c,[(136+i*6,b-66+i*5),(131+i*6,b-44+i*5)],3.2,1.4)
    c.save();c.translate(52,b-4);
    for a in(-.3,.35): tr(c,[(-16*math.cos(a),-16*math.sin(a)-3),(16*math.cos(a),16*math.sin(a)-3)],7,7);tr(c,[(-16*math.cos(a),-16*math.sin(a)-3),(16*math.cos(a),16*math.sin(a)-3)],3.8,3.8,col=(246,234,204))
    c.restore();P=[(130,b-2),(128,b-12),(134,b-20),(144,b-20),(150,b-12),(147,b-4),(143,b),(135,b)];face(c,P,(250,240,214),(206,180,136),2.2);[(c.arc(x,b-11,2.8,0,7),c.set_source_rgba(*rgb(BUR)),c.fill()) for x in(135,143.500)];[tr(c,[(x,b-1),(x,b-5)],1.2,1.2) for x in(136,139,142)];return arr(s)
def cemi():
    s,c=surf();b=176;sombra(c,96,b,58);A=(250,238,208);E=(170,138,98)
    for x,y,h,w in((56,b-4,48,6),(138,b-3,42,5.6)): face(c,[(x-w-6,y-7),(x+w+6,y-7),(x+w+8,y),(x-w-8,y)],A,E,2.2);k=w*.52;P=[(x-k,y-7),(x-k,y-h*.52),(x-w*1.9,y-h*.52),(x-w*1.9,y-h*.52-2*k),(x-k,y-h*.52-2*k),(x-k,y-h),(x+k,y-h),(x+k,y-h*.52-2*k),(x+w*1.9,y-h*.52-2*k),(x+w*1.9,y-h*.52),(x+k,y-h*.52),(x+k,y-7)];face(c,P,A,E,2.3)
    face(c,[(74,b-9),(118,b-9),(121,b),(71,b)],A,E,2.3);face(c,[(80,b-9),(81,b-72),(111,b-72),(112,b-9)],A,E,2.5);P=[(77,b-72),(96,b-88),(115,b-72)];face(c,P,A,E,2.4);[tr(c,[(96,b-74),(96+math.cos(a)*9,b-75-math.sin(a)*8)],2,1.2) for a in np.linspace(.4,2.74,5)];[tr(c,[(86,b-60+i*7),(106-rng.uniform(0,6),b-60+i*7)],1.8,1.3,al=.75) for i in range(3)];c.arc(96,b-28,7.5,0,7);c.set_source_rgba(*rgb(INK));c.set_line_width(1.8);c.stroke();[tr(c,[(96,b-28),(96+7*math.cos(a),b-28+7*math.sin(a))],1.3,1.1) for a in np.linspace(0,6.28,7)[:-1]]
    [tr(c,[(x,b),(x+rng.normal(0,3),b-rng.uniform(6,12))],1.7,1,al=.8) for x in(42,66,124,128,152)];return arr(s)
def proskin():
    """proskynitári: capelinha de beira de estrada, com lamparina"""
    s,c=surf();b=178;sombra(c,96,b,32);muro(c,[(84,b-52),(108,b-52),(112,b),(80,b)],mix(PED,(255,248,226),.12),PEDE,6);face(c,[(74,b-59),(118,b-59),(115,b-51),(77,b-51)],(250,238,208),(176,144,102),2.2);liso(c,[(78,b-92),(114,b-92),(114,b-59),(78,b-59)],(255,250,236),(214,194,158));g=[(84,b-61),(84,b-80)]+[(96-12*math.cos(q),b-80-9*math.sin(q)) for q in np.linspace(0,math.pi,9)]+[(108,b-80),(108,b-61)];pol(c,g);c.set_source_rgba(*rgb((64,38,24)));c.fill();tr(c,g+g[:1],1.9,1.9)
    r=cairo.RadialGradient(96,b-70,1,96,b-70,15);r.add_color_stop_rgba(0,*rgb((255,214,120),.95));r.add_color_stop_rgba(1,*rgb((255,190,90),0));c.set_source(r);c.arc(96,b-70,13,0,7);c.fill();face(c,[(91,b-83),(101,b-83),(101,b-70),(91,b-70)],(226,186,98),(178,122,52),1.4);c.arc(96,b-78,2.2,0,7);c.set_source_rgba(*rgb((110,50,28)));c.fill();tr(c,[(93.500,b-71),(94,b-74),(98,b-74),(98.500,b-71)],2,2,col=(110,50,28));face(c,[(93.500,b-65),(98.500,b-65),(97.500,b-61),(94.500,b-61)],(206,92,56),None,1.2);telha(c,96,b-91,18,13,cume=.3,aba=4,n=6);cruz(c,96,b-103,15);return arr(s)
def armas():
    s,c=surf();b=178;sombra(c,96,b,46)
    a,z=np.array([64.,b]),np.array([132.,b-132]);d=(z-a)/np.hypot(*(z-a));n=np.array([-d[1],d[0]]);tr(c,[a,z-d*20],7.4,7);tr(c,[a,z-d*20],3.8,3.6,col=(170,118,70));P=[z-d*28+n*2,z-d*20+n*8.5,z+d*8,z-d*20-n*8.5,z-d*28-n*2];face(c,P,(246,238,216),(170,160,140),2.4);tr(c,[z-d*24,z+d*3],1.5,1.2);[tr(c,[z-d*(31+i*4)+n*4,z-d*(31+i*4)-n*4],2.6,2.6,col=(196,146,62)) for i in range(2)];tr(c,[a,a-d*7],6,2.6,col=(196,146,62))
    a,z=np.array([124.,b-2]),np.array([68.,b-108]);a,z=z,a;d=(z-a)/np.hypot(*(z-a));n=np.array([-d[1],d[0]]);g=a+d*26;P=[g+n*4.4,g+d*28+n*5,g+d*62+n*8.6,z-d*12+n*6.500,z,z-d*12-n*6.500,g+d*62-n*8.6,g+d*28-n*5,g-n*4.4];face(c,P,(250,242,220),(176,166,146),2.5);tr(c,[g+d*2,z-d*6],1.7,1.1);tr(c,[a+d*3,g],8.6,8.6);tr(c,[a+d*3,g],5,5,col=(126,64,36));[tr(c,[a+d*(7+i*5)+n*3,a+d*(9+i*5)-n*3],1.3,1.3) for i in range(4)];tr(c,[g-n*12,g+n*12],8,8);tr(c,[g-n*11.5,g+n*11.5],4.6,4.6,col=(206,156,66));c.arc(*a,5.6,0,7);c.set_source_rgba(*rgb((206,156,66)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2);c.stroke();return arr(s)
def ponteP():
    s,c=surf();b=172;sombra(c,96,b,68);t=np.linspace(0,1,15);topo=[(24+144*u,b-22-32*math.sin(math.pi*u)) for u in t];P=[(24,b)]+topo+[(168,b)];muro(c,P,mix(PED,(255,248,226),.12),PEDE,6.4,2.7)
    Q=[(66,b+1)]+[(96-30*math.cos(q),b-37*math.sin(q)) for q in np.linspace(0,math.pi,15)]+[(126,b+1)];c.save();pol(c,Q);c.set_operator(cairo.OPERATOR_CLEAR);c.fill();c.restore();c.save();pol(c,Q);c.clip();c.rectangle(60,b-7,72,10);c.set_source_rgba(*rgb((134,156,152),.9));c.fill();[tr(c,[(x,b-3),(x+8,b-2),(x+15,b-3.4)],1.4,1,al=.6) for x in(70,92,110)];c.restore();tr(c,Q,2.8,2.8);[tr(c,[(96-31.500*math.cos(q),b-38.500*math.sin(q)),(96-40*math.cos(q),b-47*math.sin(q))],1.8,1.8,al=.85) for q in np.linspace(.12,3.02,15)]
    up=[(x,y-9) for x,y in topo];pol(c,topo+up[::-1]);c.set_source_rgba(*rgb((244,228,192)));c.fill();tr(c,up,2.8,2.8);tr(c,topo,1.8,1.8);[tr(c,[(24+144*u,b-22-32*math.sin(math.pi*u)),(24+144*u,b-31-32*math.sin(math.pi*u))],1.4,1.4,al=.7) for u in np.linspace(.06,.94,12)];return arr(s)
def tendaG():
    s,c=surf();b=176;sombra(c,96,b,60)
    for x,w,h,co in((58,30,42,(222,196,144)),(138,28,38,(206,172,122)),(98,40,64,(244,226,184))):
        P=[(x-w*.5,b-h),(x+w*.42,b-h+2),(x+w,b),(x-w,b)];pol(c,P);grad(c,P,co,mix(co,(110,66,34),.5));c.fill_preserve();c.save();c.clip();[tr(c,[(x+u*w*.5,b-h),(x+u*w,b)],4.4,5.4,col=(178,84,50),al=.62) for u in(-.62,-.1,.45)] if w>35 else None;c.restore();tr(c,P+[P[0]],2.7,2.7);pol(c,[(x-w*.02,b-h*.86),(x-w*.28,b),(x+w*.24,b)]);c.set_source_rgba(*rgb((58,32,18)));c.fill();[tr(c,[(x+k*w,b),(x+k*w*1.2,b+2)],1.6,1.4) for k in(-1,1)]
    tr(c,[(80,b-64),(80,b-98)],3.4,2.6);face(c,[(82,b-97),(104,b-91),(82,b-83)],FERR,(130,44,22),2);return arr(s)
# ---- plantas
def azinheira(claro,escuro,alt=1.,larg=1.):
    s,c=surf();b=178;sombra(c,96,b,54*larg);T=11*larg+3;tronco(c,96,122,b,T,(112,80,54),2,rng.uniform(-4,4));W=52*larg;top=96-46*alt
    L=[(96-W*.66,104,W*.48,25*alt),(96+W*.66,104,W*.48,25*alt),(96-W*.34,84,W*.52,28*alt),(96+W*.36,82,W*.52,28*alt),(96+rng.uniform(-7,7),top+22*alt,W*.56,26*alt),(96-W*.14,112,W*.46,19*alt),(96+W*.30,113,W*.40,17*alt)]
    massa(c,[(x+rng.normal(0,3),y+rng.normal(0,2.4),rx*rng.uniform(.92,1.08),ry*rng.uniform(.92,1.08)) for x,y,rx,ry in L],claro,escuro);return arr(s)
def pinhoM(claro,escuro):
    """pinheiro-manso: tronco nu e copa em guarda-sol"""
    s,c=surf();b=178;sombra(c,98,b,48);k=rng.choice([-1,1]);T=curv([(96-k*5,b),(96-k*2,140),(96+k*4,104),(96+k*2,74)]);n=len(T)
    for col,ex in((INK,3.6),((150,98,60),0)):
        w=np.linspace(12,6,n)
        for i in range(n-1): c.set_source_rgba(*rgb(col));c.set_line_width(w[i]+ex);c.move_to(*T[i]);c.line_to(*T[i+1]);c.stroke()
    tr(c,[(96-k*5-5,b+1),(96-k*5-11,b+3)],3.4,1.6);tr(c,[(96-k*5+5,b+1),(96-k*5+12,b+3)],3.4,1.6)
    for i in range(6): y=164-i*14;x=np.interp(y,[p[1] for p in T[::-1]],[p[0] for p in T[::-1]]);tr(c,[(x+1,y),(x+4,y+4)],1.6,1,al=.7)
    tx,ty=T[-1]
    for dx,dy in((-34,-16),(30,-14),(-14,-22),(14,-24)): tr(c,[(tx,ty+18),(tx+dx*.5,ty+2),(tx+dx,ty+dy)],5,2.4)
    M=[(tx-42,ty-14,24,14),(tx+42,ty-13,24,14),(tx-22,ty-27,27,17),(tx+23,ty-28,27,17),(tx+rng.uniform(-5,5),ty-37,28,17),(tx-8,ty-12,27,12),(tx+20,ty-10,24,11)];massa(c,[(x+rng.normal(0,2.4),y+rng.normal(0,1.8),a*rng.uniform(.93,1.08),e*rng.uniform(.93,1.08)) for x,y,a,e in M],claro,escuro);return arr(s)
def curv(P,n=9):
    q=[np.array(p,float) for p in P];O=[]
    for i in range(len(q)-1):
        a,b,c_,d=q[max(i-1,0)],q[i],q[i+1],q[min(i+2,len(q)-1)]
        for t in np.linspace(0,1,n,endpoint=False): O.append(.5*(2*b+(-a+c_)*t+(2*a-5*b+4*c_-d)*t*t+(-a+3*b-3*c_+d)*t**3))
    return O+[q[-1]]
def cipreste(claro,escuro,larg=1.,alt=1.):
    s,c=surf();b=180;sombra(c,96,b,22*larg);tr(c,[(96,b),(96,b-16)],9,8);tr(c,[(95.5,b),(95.5,b-16)],5,4.6,col=(120,80,48));H=158*alt;w=17.5*larg;E=[];D=[];n=15
    for i in range(n+1):
        u=i/n;r=w*(math.sin(math.pi*min(1,(u*.93+.07))**.62))**.8*(1-.12*u);y=b-9-H*u;E.append((96-r*(1+rng.uniform(-.06,.10))-(1.8 if i%2 else 0),y));D.append((96+r*(1+rng.uniform(-.06,.10))+(1.8 if i%2 else 0),y+rng.normal(0,1.5)))
    E[-1]=D[-1]=(96+rng.normal(0,1.5),b-9-H);P=E+D[::-1];pol(c,P);g=cairo.LinearGradient(96-w,0,96+w,0);g.add_color_stop_rgba(0,*rgb(mix(claro,(255,250,226),.24)));g.add_color_stop_rgba(.42,*rgb(claro));g.add_color_stop_rgba(1,*rgb(escuro));c.set_source(g);c.fill_preserve();c.save();c.clip()
    for i in range(int(46*alt*larg)): u=rng.random();x=96+w*rng.uniform(-.55,.98);y=b-12-H*u*.95;l=rng.uniform(6,12);tr(c,[(x+(96-x)*.02,y),(x+(96-x)*.16,y-l)],1.6,.9,al=.66 if x>96 else .36)
    c.restore();tr(c,E,2.4,2.2);tr(c,D,2.8,2.4);tr(c,[E[0],(96,b-6),D[0]],2.4,2.4);return arr(s)
def abeto(claro,escuro,larg=1.): return cedro(claro,escuro,larg)
def figueira(claro,escuro):
    """figueira-da-índia: raquetes com frutos"""
    s,c=surf();b=178;sombra(c,96,b,36);R=[(96,b-20,13,20,0),(78,b-40,11,17,-.6),(114,b-42,11.5,17,.55),(96,b-56,11,17,.05),(66,b-60,9,14,-.3),(124,b-66,9.5,15,.25),(86,b-80,9,14,-.3),(108,b-84,9,14,.35),(60,b-26,9,13,-1.0)]
    for x,y,a,e,g_ in R:
        c.save();c.translate(x,y);c.rotate(g_);c.scale(a,e);c.arc(0,0,1,0,7);c.restore();g=cairo.RadialGradient(x-a*.4,y-e*.4,1,x,y,e*1.2);g.add_color_stop_rgba(0,*rgb(mix(claro,(255,250,226),.3)));g.add_color_stop_rgba(.5,*rgb(claro));g.add_color_stop_rgba(1,*rgb(escuro));c.set_source(g);c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.4);c.stroke()
        for i in range(5): u,v=rng.uniform(-.55,.55,2);X=x+(u*a*math.cos(g_)-v*e*math.sin(g_));Y=y+(u*a*math.sin(g_)+v*e*math.cos(g_));tr(c,[(X-1.5,Y-1.500),(X+1.5,Y+1.5)],1.1,.9,al=.7)
        if y<b-50:
            for k in(-.5,.1,.6): X=x+math.sin(g_+k)*(a+e)/2*1.1;Y=y-math.cos(g_+k)*e*1.06;c.arc(X,Y,2.9,0,7);c.set_source_rgba(*rgb((204,84,48)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.2);c.stroke()
    return arr(s)
def agave(claro,escuro):
    s,c=surf();b=177;sombra(c,96,b,44);tr(c,[(97,b-10),(99,b-84)],5,3);tr(c,[(97,b-10),(99,b-84)],2.4,1.2,col=(166,140,84))
    for i in range(6): y=b-84+i*8;k=1 if i%2 else -1;l=16-i*.2+i;tr(c,[(99,y+4),(99+k*l*.6,y-2)],2.4,1.6);c.save();c.translate(99+k*l*.8,y-4);c.scale(6.5,3);c.arc(0,0,1,0,7);c.restore();c.set_source_rgba(*rgb((212,184,92)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.6);c.stroke()
    for a in sorted(np.linspace(.12,3.02,11),key=lambda a:-abs(math.sin(a))):
        l=rng.uniform(42,54)*(1-.12*abs(math.cos(a)));d=np.array([math.cos(a),-math.sin(a)*.9]);n=np.array([-d[1],d[0]]);o=np.array([96.+9*math.cos(a),b-5-3*abs(math.sin(a))]);m=o+d*l*.45;z=o+d*l-np.array([0,6*abs(math.cos(a))]);P=[o+n*4,m+n*5,z,m-n*5,o-n*4];pol(c,P);g=cairo.LinearGradient(*(m+n*6),*(m-n*6));g.add_color_stop_rgba(0,*rgb(escuro));g.add_color_stop_rgba(1,*rgb(mix(claro,(255,250,226),.2)));c.set_source(g);c.fill();tr(c,[P[0],P[1],P[2]],2.2,1.8);tr(c,[P[4],P[3],P[2]],2.2,1.8)
    return arr(s)
def palmeira(claro,escuro):
    s,c=surf();b=178;sombra(c,96,b,36);k=rng.choice([-1,1]);T=curv([(96-k*4,b),(96+k*1,136),(96+k*7,92),(96+k*6,62)]);n=len(T)
    for col,ex in((INK,3.4),((158,114,72),0)):
        w=np.linspace(12,7,n)
        for i in range(n-1): c.set_source_rgba(*rgb(col));c.set_line_width(w[i]+ex);c.move_to(*T[i]);c.line_to(*T[i+1]);c.stroke()
    for i in range(1,n-1,2): x,y=T[i];q=5.4-i/n*2;tr(c,[(x-q,y-2),(x,y+1.500),(x+q,y-2)],1.5,1.5,al=.75)
    x0,y0=T[-1]
    for dx in(-7,0,7): c.save();c.translate(x0+dx,y0+9);c.scale(4.2,7);c.arc(0,0,1,0,7);c.restore();c.set_source_rgba(*rgb((190,104,44)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.6);c.stroke()
    for a,l,q in((3.35,52,20),(-.22,52,20),(2.85,54,30),(.30,54,30),(2.4,50,30),(.75,50,30),(1.95,46,20),(1.2,46,20),(1.57,44,8)):
        a+=rng.normal(0,.06);t=np.linspace(0,1,13);M=[(x0+l*u*math.cos(a),y0-l*u*math.sin(a)*1.0+q*1.25*u*u) for u in t];U=[];D=[]
        for i,(x,y) in enumerate(M):
            u=t[i];h=11*math.sin(math.pi*min(1,u*.86+.12))**.7+(-2.2 if i%2 else 1.2);j=min(i+1,12);d=np.array(M[j])-np.array(M[max(0,j-1)]);d=d/(np.hypot(*d)+1e-6);nn=np.array([-d[1],d[0]]);U.append(np.array([x,y])-nn*h*.55);D.append(np.array([x,y])+nn*h)
        P=U+D[::-1];pol(c,P);g=cairo.LinearGradient(0,y0-44,0,y0+34);g.add_color_stop_rgba(0,*rgb(mix(claro,(255,250,226),.25)));g.add_color_stop_rgba(1,*rgb(escuro));c.set_source(g);c.fill();tr(c,U,1.9,1.5);tr(c,D,2.0,1.6);tr(c,M,1.8,1.2)
        for i in range(2,12): tr(c,[M[i],D[i]],1.0,.8,al=.55)
    return arr(s)
def tomilho():
    """almofadas de tomilho e eufórbia"""
    s,c=surf();b=176;sombra(c,96,b,34)
    for x,r in((74,17),(118,18),(96,23)):
        P=lobo(x,b-r*.55,r*1.18,r*.8,11,.14);P[:,1]=np.minimum(P[:,1],b);pol(c,P);g=cairo.RadialGradient(x-r*.4,b-r*1.1,2,x,b-r*.4,r*1.5);g.add_color_stop_rgba(0,*rgb((206,202,150)));g.add_color_stop_rgba(1,*rgb((112,114,72)));c.set_source(g);c.fill();tr(c,np.vstack([P,P[:1]]),2.2,2.4)
        for i in range(int(r*.9)): a=rng.uniform(math.pi*1.02,math.pi*1.98);q=rng.uniform(.3,1);X=x+r*1.12*q*math.cos(a);Y=b-r*.3+r*1.0*q*math.sin(a);tr(c,[(X,Y+5),(X,Y)],1.2,.8,al=.6);c.arc(X,Y,1.9,0,7);c.set_source_rgba(*rgb((172,128,158) if x!=118 else (222,206,96)));c.fill_preserve();c.set_source_rgba(*rgb(INK,.6));c.set_line_width(.8);c.stroke()
    return arr(s)
def papoula():
    s,c=surf();b=176
    for i in range(14): x=96+rng.normal(0,21);h=rng.uniform(12,26);tr(c,[(x,b),(x+rng.normal(0,6),b-h)],2.8,1.1,col=(126,130,72))
    for i in range(9):
        x=96+(i-4)*9.5+rng.normal(0,3);h=rng.uniform(24,46);y=b-h;tr(c,[(x,b),(x+rng.normal(0,2),y)],2.2,1.6,col=(112,112,58));r=rng.uniform(4.6,6.2)
        for k in(-1,1,0): c.save();c.translate(x+k*r*.7,y-(1.5 if k==0 else 0));c.scale(r*.86,r*.78);c.arc(0,0,1,0,7);c.restore();c.set_source_rgba(*rgb((214,72,42) if k else (232,98,60)));c.fill_preserve();c.set_source_rgba(*rgb((92,24,12)));c.set_line_width(1.3);c.stroke()
        c.arc(x,y+.6,1.7,0,7);c.set_source_rgba(*rgb((52,22,14)));c.fill()
    return arr(s)
def pedraC():
    s,c=surf();sombra(c,96,174,42)
    for x,y,r in((122,162,18),(98,152,20),(74,160,25)):
        t=np.linspace(np.pi,2*np.pi,7);p=[(x+r*1.2*math.cos(a)*rng.uniform(.9,1.1),y+14+r*1.2*math.sin(a)*rng.uniform(.8,1.16)) for a in t];pol(c,p);grad(c,p,(250,242,218),(176,152,120));c.fill();tr(c,p,3,3.4)
        m=p[3];tr(c,[m,(m[0]+3,(m[1]+y+14)/2),(m[0]-2,y+12)],2,1.2,al=.75)
        for i in range(5): xx=x+r*rng.uniform(.15,.85);yy=y+rng.uniform(-7,10);tr(c,[(xx,yy-6),(xx-2,yy+6)],1.8,1.0,al=.7)
    return arr(s)
def oliveira(claro=(196,200,156),escuro=(112,120,82),grande=False):
    s,c=surf();b=178;e=1.25 if grande else 1.;sombra(c,96,b,50*e);w=13*e;P=curv([(96-w-9*e,b),(96-w*.7,b-14),(96-w*.95,b-30),(96-w*.35,b-46),(96-w*1.5,b-66)],6);D=curv([(96+w*1.6,b-66),(96+w*.45,b-46),(96+w*.8,b-28),(96+w*.75,b-13),(96+w+10*e,b)],6);Q=P+[(96-w*.55,b-68),(96,b-52),(96+w*.7,b-68)]+D;pol(c,Q);grad(c,Q,(176,144,104),(94,66,42));c.fill();tr(c,P,2.6,2.4);tr(c,D,2.8,3.2)
    for x0,x1,x2 in((-.55,-.2,-.6),(-.1,.25,-.05),(.4,.1,.5)): tr(c,curv([(96+w*x0,b-3),(96+w*x1,b-24),(96+w*x2,b-44)],5),1.8,1.2,al=.75)
    if grande: c.save();c.translate(97,b-20);c.scale(5,9);c.arc(0,0,1,0,7);c.restore();c.set_source_rgba(*rgb(BUR));c.fill()
    top=b-66;W=1.12 if grande else 1.;L=[(96-44*W,top-8,25*W,19),(96+45*W,top-7,25*W,19),(96-24*W,top-25,27*W,21),(96+26*W,top-26,27*W,21),(96+rng.uniform(-4,4),top-40*W,27*W,20),(96-12,top-6,24,15),(96+18,top-5,23,14)];massa(c,[(x+rng.normal(0,2),y+rng.normal(0,2),a,q) for x,y,a,q in L],claro,escuro)
    for i in range(16): a=rng.uniform(0,6.28);r=rng.uniform(.2,.9);x=96+54*r*math.cos(a);y=top-20+26*r*math.sin(a);c.save();c.translate(x,y);c.scale(2,2.8);c.arc(0,0,1,0,7);c.restore();c.set_source_rgba(*rgb((74,62,54)));c.fill()
    return arr(s)
def cabra():
    s,c=surf();b=172;sombra(c,96,b,46);cor,esc=(206,170,124),(124,84,52);y0=b-36
    for x in(66,78,112,124): tr(c,[(x,y0-8),(x+(1 if x<96 else -1),b-14),(x,b)],8.4,6);tr(c,[(x,y0-8),(x+(1 if x<96 else -1),b-14),(x,b)],4.6,2.8,col=esc if x in(78,124) else cor);tr(c,[(x-2.4,b-1),(x+2.4,b-1)],3.6,3.6)
    P=curv([(56,y0-26),(68,y0-38),(98,y0-35),(122,y0-42),(134,y0-28),(126,y0-6),(98,y0+3),(66,y0),(54,y0-10),(56,y0-26)],7);pol(c,P);grad(c,P,mix(cor,(255,246,220),.35),esc,True);c.fill();tr(c,P,2.7,2.7);[tr(c,[(x,y),(x+2,y+8)],1.5,1,al=.6) for x,y in((72,y0-14),(82,y0-8),(94,y0-10),(106,y0-6),(116,y0-14),(88,y0-24),(110,y0-26))]
    pol(c,[(68,y0-36),(96,y0-34),(100,y0-16),(80,y0-10),(66,y0-20)]);c.set_source_rgba(*rgb((92,58,36),.8));c.fill()
    H=[(120,y0-36),(130,y0-62),(142,y0-68),(158,y0-54),(155,y0-46),(144,y0-48),(136,y0-24)];H=H;pol(c,H);c.set_source_rgba(*rgb(cor));c.fill();tr(c,H+H[:1],2.6,2.6);tr(c,curv([(139,y0-66),(134,y0-84),(120,y0-90),(110,y0-82)],5),7,3);tr(c,curv([(139,y0-67),(134,y0-83),(121,y0-88),(112,y0-82)],5),3.4,1.2,col=(238,222,184));tr(c,[(134,y0-58),(122,y0-54)],5,2.6);tr(c,[(134,y0-58),(123,y0-54.5)],2.2,1,col=cor);tr(c,[(151,y0-46),(149,y0-32)],4.4,1.6);c.arc(143,y0-58,1.7,0,7);c.set_source_rgba(*rgb(INK));c.fill();tr(c,[(56,y0-28),(48,y0-38)],5,2.4);tr(c,[(126,y0-31),(138,y0-27)],4,4,col=(150,60,32));c.arc(134,y0-22,3.4,0,7);c.set_source_rgba(*rgb((206,156,66)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.6);c.stroke();return arr(s)
def burro():
    s,c=surf();b=172;sombra(c,96,b,52);cor,esc=(176,160,142),(104,86,72);y0=b-40
    for x in(62,76,114,128): tr(c,[(x,y0-8),(x+(1 if x<96 else -1),b-16),(x,b)],10,7);tr(c,[(x,y0-8),(x+(1 if x<96 else -1),b-16),(x,b)],6,3.6,col=esc if x in(76,128) else cor)
    P=curv([(48,y0-28),(60,y0-42),(96,y0-36),(126,y0-44),(138,y0-28),(130,y0-4),(96,y0+5),(60,y0+1),(48,y0-10),(48,y0-28)],7);pol(c,P);grad(c,P,mix(cor,(255,246,224),.3),esc,True);c.fill();tr(c,P,2.8,2.8)
    H=[(120,y0-42),(132,y0-72),(146,y0-78),(170,y0-58),(168,y0-47),(152,y0-52),(140,y0-26)];pol(c,H);c.set_source_rgba(*rgb(cor));c.fill();tr(c,H+H[:1],2.8,2.8);pol(c,[(161,y0-64),(170,y0-58),(168,y0-47),(159,y0-50)]);c.set_source_rgba(*rgb((240,228,204)));c.fill();tr(c,[(161,y0-65),(170,y0-58),(168,y0-47),(159,y0-50)],2.4,2.4)
    for x,k in((136,-10),(145,-2)): Q=[(x-3,y0-74),(x+k-3,y0-90),(x+k+1,y0-104),(x+k+5,y0-90),(x+5,y0-75)];face(c,Q,cor,esc,2.3)
    c.arc(149,y0-65,1.9,0,7);c.set_source_rgba(*rgb(INK));c.fill();[tr(c,[(132-i*3.2,y0-74+i*7),(125-i*3,y0-72+i*7)],4,2,col=(64,44,32)) for i in range(5)];tr(c,[(48,y0-28),(38,y0-12),(40,b-24)],4,2.4);tr(c,[(40,b-27),(41,b-16)],6,4,col=(64,44,32))
    face(c,[(74,y0-44),(110,y0-42),(112,y0-28),(74,y0-28)],(196,92,56),(132,50,28),2.2);[tr(c,[(80+i*8,y0-43),(80+i*8,y0-29)],1.6,1.6,col=(240,206,130)) for i in range(4)];face(c,[(66,y0-30),(92,y0-30),(89,y0-4),(70,y0-4)],(206,166,106),(140,98,58),2.3);[tr(c,[(68,y),(91,y)],1.3,1.3,al=.6) for y in(y0-23,y0-16,y0-10)];return arr(s)
def espantalhoG():
    s,c=surf();b=178;sombra(c,96,b,30)
    for q in([(96,b),(97,b-104)],[(48,b-78),(96,b-82),(146,b-74)]): tr(c,q,7,6);tr(c,q,4,3,col=(150,104,62))
    P=[(58,b-88),(134,b-86),(131,b-66),(117,b-64),(122,b-32),(108,b-38),(97,b-28),(86,b-38),(73,b-30),(78,b-66),(60,b-68)];pol(c,P);grad(c,P,(222,196,146),(160,118,76));c.fill_preserve();c.save();c.clip();[tr(c,[(50,b-y),(140,b-y+1)],4.4,4.4,col=(150,60,36),al=.8) for y in(44,58,82)];c.restore();tr(c,P+P[:1],2.8,2.8);tr(c,[(80,b-62),(116,b-62)],5,5,col=(74,44,26))
    c.arc(97,b-103,14,0,7);c.set_source_rgba(*rgb((236,212,158)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2.6);c.stroke();P=curv([(82,b-107),(84,b-122),(96,b-130),(110,b-126),(122,b-114),(118,b-108),(110,b-112),(97,b-110),(82,b-107)],5);pol(c,P);c.set_source_rgba(*rgb((150,60,36)));c.fill();tr(c,P,2.4,2.4);[tr(c,[(91+i*11,b-104),(94+i*11,b-101)],1.8,1.6) for i in(0,1)];tr(c,[(92,b-95),(103,b-95)],1.8,1.4)
    for x in(50,56,140,146): tr(c,[(x,b-76),(x+rng.uniform(-5,5),b-60)],2,1.2)
    return arr(s)
V=[((182,186,126),(98,100,58)),((168,172,110),(86,92,50)),((194,186,122),(116,102,58)),((156,164,108),(80,86,50))]
G=dict(f=[azinheira(*V[i%4],alt=rng.uniform(.9,1.1),larg=rng.uniform(.88,1.06)) for i in range(8)],o=[folhosa((224,178,104),(154,96,46),alt=.95,larg=.98),folhosa((208,154,92),(140,78,40),alt=.98,larg=.95)],m=[pinhoM((166,172,108),(84,90,50)) for _ in range(4)],c=[cipreste((146,150,100),(70,76,44),larg=l,alt=a) for l,a in((1,1),(.86,.94),(1.12,.9),(.94,1.02))]+[abeto((150,152,106),(74,78,46),larg=l) for l in(.80,.96)],b=[figueira((168,182,122),(96,112,70)),agave((172,186,146),(98,116,86))],a=[arbusto(*V[i]) for i in range(3)],g=[capim() for _ in range(3)],j=[junco() for _ in range(3)],p=[pedraC() for _ in range(3)],s=[fumo(34),fumo(40)],
 h=[casinha(i) for i in range(4)],K=[grande()],C=[cidadela()],F=[castro()],P=[campanario()],T=[igreja()],I=[capela()],R=[ruinaG(0),ruinaG(1)],A=[tendaG()],M=[tolo()],O=[toca()],W=[torreSo()],N=[barco()],G=[cemi()],L=[proskin()],E=[armas()],B=[ponteP()],S=[oliveira((204,206,158),(116,124,82),True)],u=[tomilho() for _ in range(2)],l=[papoula() for _ in range(2)])
G.update(y=[oliveira(),frutifera((170,182,108),(92,106,56),(226,134,40))],q=[queimada(0),queimada(1)],t=[toco(0),toco(1)],r=[toras()],v=[cabra(),burro(),bicho('ovelha')],e=[espantalhoG()],z=[sal()],w=[guindaste()])
G.update(n=[abeto((150,152,106),(74,78,46),larg=l) for l in(.74,.86,.98)],d=[palmeira((174,184,112),(92,102,52)) for _ in range(2)],D=[farol()],V=[gruta()],U=[nau3()],i=[casaIlha(0),casaIlha(1)],x=[casaEgito(0),casaEgito(1)])
def folha_(G,N=8):
    L=[(k,i,im) for k,l in G.items() for i,im in enumerate(l)];C=CP;R=math.ceil(len(L)/N);A=np.zeros((R*C,N*C,4),np.float32);meta={}
    for n,(k,i,im) in enumerate(L): A[n//N*C:(n//N+1)*C,n%N*C:(n%N+1)*C]=im;meta.setdefault(k,[]).append(n)
    al=np.maximum(A[...,3:],1e-3);return np.dstack([np.clip(np.where(A[...,3:]>.5,A[...,:3]/al*255,INK),0,255),A[...,3]]).astype(np.uint8),meta,R
if __name__=='__main__' and not globals().get('SO_FIGURAS'):
    o,meta,R=folha_(G);Image.fromarray(o,'RGBA').save(f'{OUT}/arvores.webp',quality=88,method=6);json.dump(dict(n=8,linhas=R,q=meta),open(f'{OUT}/arvores.json','w'),separators=(',',':'))
    bg=Image.new('RGBA',(o.shape[1],o.shape[0]),(228,205,155,255));bg.alpha_composite(Image.fromarray(o,'RGBA'));bg.convert('RGB').save(f'{PROVA}/arv.png');print(R,meta,os.path.getsize(f'{OUT}/arvores.webp')//1024,'KB')
