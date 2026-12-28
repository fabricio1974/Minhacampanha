# navios do mar aberto, riscados como gravura de carta antiga (só tinta, sem cor): caíque latino, xaveco e nau de três mastros
import os
SO_FIGURAS=True;ARTE=os.path.dirname(os.path.abspath(__file__));exec(open(os.path.join(ARTE,'arte-figuras.py')).read());os.makedirs(OUT+'/enfeites',exist_ok=True)
TI=(66,38,26);from shapely.geometry import Polygon,LineString;from shapely import affinity
def tela(w,h,k=3.): s=cairo.ImageSurface(cairo.FORMAT_ARGB32,int(w*k),int(h*k));c=cairo.Context(s);c.scale(k,k);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND);return s,c
def rk(c,P,w=1.3,al=.92,n=8,tr_=.35,fim=.55):
    """risco de buril: engrossa no meio, treme um pouco, falha de vez em quando"""
    Q=np.array(curv(P,n)) if len(P)>2 else np.linspace(P[0],P[1],max(3,int(np.hypot(P[1][0]-P[0][0],P[1][1]-P[0][1])/5)));m=len(Q);Q=Q+rng.normal(0,tr_*.4,Q.shape)
    for i in range(m-1): u=i/max(1,m-2);c.set_source_rgba(*rgb(TI,al*rng.uniform(.82,1)));c.set_line_width(w*(fim+(1-fim)*math.sin(math.pi*min(1,u*.9+.08)))*rng.uniform(.85,1.12));c.move_to(*Q[i]);c.line_to(*Q[i+1]);c.stroke()
def hach(c,P,ang,passo,w=.7,al=.75,a=0.,b=1.,falha=.08,curvo=0):
    """hachura presa a uma forma. a..b = faixa da largura que recebe os riscos"""
    G=Polygon(P).buffer(0);x0,y0,x1,y1=G.bounds;cx,cy=(x0+x1)/2,(y0+y1)/2;R=max(x1-x0,y1-y0);n=int(2*R/passo)
    for i in range(n):
        t=-R+i*passo+rng.normal(0,passo*.12);L=affinity.rotate(LineString([(cx-R,cy+t),(cx+R,cy+t)]),ang,origin=(cx,cy)).intersection(G)
        for g in(getattr(L,'geoms',None) or [L]):
            if g.is_empty or g.length<2 or rng.random()<falha: continue
            p,q=np.array(g.coords[0]),np.array(g.coords[-1]);A=p+(q-p)*(a+rng.uniform(0,.06));B=p+(q-p)*(b-rng.uniform(0,.14)*(b<1 or 1));m=(A+B)/2+np.array([0,curvo]);rk(c,[A,m,B],w,al,6,.2,.35)
def limpa(c,P): pol(c,P);c.save();c.set_operator(cairo.OPERATOR_CLEAR);c.fill();c.restore()
def corpo(c,P,w=1.7): limpa(c,P);rk(c,list(P)+[P[0]],w,.95,1,.3,.9)
def pano(c,P,ang,passo=2.6,a=.45,b=1.,w=1.6): Q=curv(P+[P[0]],6);limpa(c,Q);hach(c,Q,ang,passo,.95,.82,a,b);hach(c,Q,ang+26,passo*1.15,.85,.75,.70,1.);hach(c,Q,ang-6,passo*1.3,.9,.8,.84,1.);rk(c,P+[P[0]],w*1.25,.95,6,.4,.7)
def flamula(c,x,y,l=20,h=6,k=-1): P=[(x,y),(x+k*l*.35,y-1.5),(x+k*l*.7,y+2.5),(x+k*l,y+.5),(x+k*l*.8,y+h*.7),(x+k*l*.4,y+h*.6),(x,y+h)];Q=curv(P,4);limpa(c,Q);rk(c,Q+[Q[0]],1.1,.95,1);hach(c,Q,10,1.8,.6,.8)
def mastro(c,x0,y0,x1,y1,w=2.6): rk(c,[(x0,y0),(x1,y1)],w,.95,8,.2,.9);rk(c,[(x0+w*.8,y0),(x1+w*.5,y1)],.7,.7)
def corda_(c,a,b,f=0,w=.6,al=.75): m=((a[0]+b[0])/2,(a[1]+b[1])/2+f);rk(c,[a,m,b],w,al,8,.2,.7)
def ovem(c,topo,ys,xs,n=6):
    for x in xs: corda_(c,topo,(x,ys),0,.65,.8)
    for i in range(1,n): t=i/n;a=np.array(topo)+(np.array([xs[0],ys])-np.array(topo))*t;b=np.array(topo)+(np.array([xs[-1],ys])-np.array(topo))*t;corda_(c,a,b,.4,.45,.6)
def mar(c,x0,x1,y,h,casco):
    """ondas curtas em volta do casco; mais escuras junto da linha d'água"""
    a,b=casco
    m=(a+b)/2;manchas=[(rng.uniform(x0+20,x1-20),rng.uniform(.25,.95),rng.uniform(26,60)) for _ in range(9)]+[(m,0,(b-a)*.62),(b+24,.12,46),(a-10,.3,40)]
    for i in range(int((x1-x0)*h/29)):
        v=rng.random()**1.25;l=rng.uniform(8,34)*(1-.25*v);x=rng.uniform(x0,x1-l);yy=y+v*h
        d=max(math.exp(-((x+l/2-mx)/r)**2-((v-mv)/.22)**2) for mx,mv,r in manchas);borda=min(1,(x-x0)/46,(x1-x-l)/46)
        if rng.random()>d*borda*.95: continue
        k=rng.uniform(1.2,3);rk(c,[(x,yy),(x+l*.28,yy-k),(x+l*.6,yy+k*.3),(x+l,yy-k*.5)],rng.uniform(1.,2.3)*(1-.35*v),.8,6,.3,.15)
    for i in range(12): x=rng.uniform(a-4,b-20);rk(c,[(x,y+rng.uniform(-1,3)),(x+rng.uniform(8,20),y+rng.uniform(0,3)),(x+rng.uniform(22,34),y+rng.uniform(-1,3))],2.2,.9,5,.3,.2)
def gente(c,x,y,k=1.): c.arc(x,y-6.6*k,1.7*k,0,7);c.set_source_rgba(*rgb(TI));c.fill();P=[(x-2.2*k,y),(x-1.8*k,y-4.6*k),(x+1.8*k,y-4.6*k),(x+2.4*k,y)];pol(c,P);c.set_source_rgba(*rgb(TI,.85));c.fill()
def casco(c,H,tab,w=1.9,rem=()):
    corpo(c,H,w*1.25);hach(c,H,4,2.3,1.0,.88,0,1.,.05,1.2);hach(c,H,62,2.5,.9,.78,0,.66,.12);hach(c,H,112,3,.8,.7,0,.4,.15);meio=(min(x for x,_ in H)+max(x for x,_ in H))/2;hach(c,[(x,y) for x,y in H if x>=meio],70,2.2,1,.8,0,.9,.1)
    for P in tab: rk(c,P,1.3,.95,8,.25,.7)
def salva(s,nome,w,h):
    a=arr2(s);im=Image.fromarray(a,'RGBA').resize((w,h),Image.LANCZOS);im.save(f'{OUT}/enfeites/{nome}.webp',quality=88,method=6);return im
def arr2(s):
    a=np.frombuffer(s.get_data(),np.uint8).reshape(s.get_height(),s.get_stride()//4,4)[:,:s.get_width()].astype(np.float32);al=np.maximum(a[...,3:],1);A=a[...,3];g=cv2.GaussianBlur(rng.random(A.shape).astype(np.float32),(0,0),1.6);g=(g-g.mean())/g.std();A=np.clip(A*(1-.16*np.clip(g,0,2)),0,255);return np.dstack([np.full(A.shape+(3,),TI,np.float32),A]).astype(np.uint8)
def caique_():
    s,c=tela(360,222)
    # vela de estai e latina grande
    mastro(c,186,166,192,46,3);pano(c,[(96,150),(120,110),(158,66),(206,24),(236,6),(231,50),(226,104),(214,146),(176,150),(130,153)],-62,2.7,.5);rk(c,[(88,158),(150,80),(242,0)],3.2,.95,8,.2,.6)
    for u in(.22,.4,.58,.76): p=(96+140*u,150-144*u**.95);corda_(c,p,(130+92*u,153-7*u),3,.55,.55)
    pano(c,[(198,54),(272,146),(228,149),(216,116)],58,2.7,.4);corda_(c,(192,46),(284,150));corda_(c,(192,46),(84,156));ovem(c,(192,58),160,(170,179,188),7);flamula(c,192,38,24,6);mastro(c,192,48,192,32,1.4)
    casco(c,[(76,150),(84,164),(102,178),(142,187),(208,188),(250,180),(272,162),(284,142),(276,146),(256,160),(212,168),(150,168),(106,162),(84,152)],[[(80,155),(108,167),(180,173),(250,164),(280,146)],[(92,170),(140,180),(210,181),(258,170)]]);rk(c,[(282,144),(308,130)],2.2,.95);corda_(c,(308,130),(192,46),2);[gente(c,x,163+k,1.2) for x,k in((112,0),(124,3),(236,0))];rk(c,[(76,150),(68,170),(74,188)],2.4,.95);mar(c,6,354,184,34,(74,286));return salva(s,'navio1',360,222)
def xaveco():
    s,c=tela(360,226)
    for x,y0,y1,V,L in((128,170,56,[(62,146),(92,98),(130,48),(150,30),(160,74),(158,118),(150,146),(104,152)],[(56,156),(108,74),(156,22)]),(206,172,34,[(132,150),(162,92),(204,34),(230,8),(244,62),(242,114),(232,146),(180,154)],[(124,160),(180,66),(236,-2)]),(278,166,70,[(226,144),(250,100),(284,58),(300,44),(306,84),(304,118),(298,142),(262,148)],[(220,152),(262,82),(306,36)])):
        mastro(c,x,y0,x+4,y1,2.8);pano(c,V,-62,2.6,.48);rk(c,L,2.8,.95,8,.2,.6);[corda_(c,V[i],V[-1],2,.5,.5) for i in(1,2,4)];ovem(c,(x+3,y1+14),164,(x-12,x-4,x+4),6);flamula(c,x+4,y1-10,20,5);mastro(c,x+4,y1,x+4,y1-14,1.3)
    casco(c,[(52,138),(58,158),(76,176),(110,186),(236,187),(276,178),(302,158),(322,132),(310,138),(290,152),(250,164),(130,166),(92,158),(84,140)],[[(56,148),(96,164),(180,171),(262,168),(316,138)],[(66,166),(120,178),(220,180),(286,168)]])
    for i in range(9): x=122+i*16;c.rectangle(x,171.5,4,3.4);c.set_source_rgba(*rgb(TI));c.fill();rk(c,[(x-2,178),(x-16,194)],1.3,.85)
    corpo(c,[(50,136),(86,138),(84,126),(54,122)],1.5);hach(c,[(50,136),(86,138),(84,126),(54,122)],80,3,.7,.8);flamula(c,54,104,22,8);mastro(c,54,124,54,102,1.4);rk(c,[(320,134),(350,112)],2.3,.95);corda_(c,(350,112),(282,70),2);corda_(c,(350,112),(210,34),4);[gente(c,x,y,1.15) for x,y in((66,124),(76,125),(164,167),(292,154))];mar(c,4,356,184,36,(50,318));return salva(s,'navio2',360,226)
def nau_():
    s,c=tela(320,340);M=((92,96),(168,30),(238,64))
    for x,y in M: mastro(c,x,272,x+2,y-8,3.2)
    corda_(c,(300,214),(240,62),6);corda_(c,(300,214),(240,120),5);corda_(c,(240,66),(170,60),5);corda_(c,(170,40),(94,110),6);corda_(c,(94,104),(40,232),4);corda_(c,(286,222),(170,130),6)
    def quad(x,y,w,h,a=0):
        P=[(x-w,y),(x-w*.3,y+1.5),(x+w,y-2),(x+w*1.12,y+h*.35),(x+w*1.2,y+h*.7),(x+w*1.06,y+h),(x+w*.3,y+h*.88),(x-w*.4,y+h*.89),(x-w*1.02,y+h),(x-w*.86,y+h*.66),(x-w*.84,y+h*.3)];Q=[P[0],P[1],P[2]]+curv(P[2:],5)+[P[0]];limpa(c,Q);hach(c,Q,84,2.7,.95,.82,0,.55);hach(c,Q,84,2.7,.85,.6,.75,1.);hach(c,[(x+w*.35,y),(x+w,y-2),(x+w*1.2,y+h*.7),(x+w*1.06,y+h),(x+w*.45,y+h*.88)],52,2.2,.95,.85);rk(c,P[:3],2.7,.95,6,.2,.9);rk(c,P[2:]+[P[0]],1.5,.95,6,.3,.85);[corda_(c,P[i],(x+a,y+h+22),0,.5,.6) for i in(5,8)]
    quad(168,44,20,28);quad(168,78,30,46);quad(168,132,40,68);quad(238,78,17,24);quad(238,106,25,40);quad(238,152,32,58);quad(92,104,15,26)
    P=[(46,222),(70,182),(112,136),(116,176),(108,214),(76,220)];pano(c,P,-60,2.8,.4);rk(c,[(40,232),(76,176),(118,128)],2.6,.95)
    for (x,y),l in zip(M,(24,34,28)): flamula(c,x+2,y-22,l,7);mastro(c,x+2,y-6,x+2,y-24,1.3)
    for x,y0 in((92,150),(168,120),(238,130)): ovem(c,(x+2,y0),250,(x-17,x-9,x,x+10,x+18),9)
    H=[(30,208),(34,240),(46,270),(74,292),(122,302),(210,300),(250,286),(276,256),(288,222),(270,230),(252,244),(214,254),(120,254),(90,240),(66,234),(60,206)];casco(c,H,[[(33,228),(72,248),(118,264),(216,264),(262,246),(284,228)],[(38,250),(84,272),(140,281),(214,279),(262,264)],[(50,272),(110,292),(200,292),(250,278)]],2.2)
    for i in range(8): x=98+i*18;c.rectangle(x,268+(1.5 if i in(0,7) else 3),6.4,5.4);c.set_source_rgba(*rgb(TI));c.fill()
    for i in range(3): c.rectangle(37+i*9,216,5,7);c.set_source_rgba(*rgb(TI));c.fill()
    corpo(c,[(26,208),(62,206),(60,196),(28,196)],1.5);hach(c,[(26,208),(62,206),(60,196),(28,196)],85,3,.7,.85);flamula(c,30,166,26,12);mastro(c,30,198,30,164,1.6);rk(c,[(284,226),(318,200)],3,.95);quad(300,206,9,14);[gente(c,x,y,1.25) for x,y in((40,196),(52,196),(110,254),(200,254),(262,238))];mar(c,4,316,298,36,(34,280));return salva(s,'navio3',300,319)
if __name__=='__main__':
    o=Image.new('RGB',(1120,360),(228,205,155));x=5
    for im in(caique_(),xaveco(),nau_()): o.paste(im,(x,10),im);x+=im.width+10
    o.save(PROVA+'/navios.png')
