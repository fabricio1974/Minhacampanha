from atlas_base import *
import os
D='/home/claude/minhacampanha/assets/marcos';os.makedirs(D,exist_ok=True)
rng=np.random.default_rng(4);S0=160;K='kma/'
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
def rdb(p): return rd(K+p)
def comp(a,W,fill=(242,222,178),sh=(204,160,104),close=11,base=False,pad=10,gain=1.0,ground=False):
    """tinta + miolo de papel + halo"""
    h,w=a.shape;s=W/w;a=cv2.resize(a.astype(np.float32),(W,max(1,round(h*s))),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);a=np.clip(a*gain,0,1);a=np.pad(a,pad);h,w=a.shape
    nl,lb,st,_=cv2.connectedComponentsWithStats((a>.25).astype(np.uint8),connectivity=8);tiny=np.isin(lb,[i for i in range(1,nl) if st[i,4]<14]);a[tiny]=0
    m=(a>.28).astype(np.uint8);m=cv2.morphologyEx(np.pad(m,close*2),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(close,close)))[close*2:-close*2,close*2:-close*2]
    cn,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);g=np.zeros_like(m);cv2.drawContours(g,cn,-1,1,-1);f=cv2.GaussianBlur(g.astype(np.float32),(0,0),.8)
    if base:
        ys,xs=np.where(g>0);yb=int(np.percentile(ys,99));xa,xb=np.percentile(xs,[1,99]).astype(int);L=np.zeros_like(a);t=np.linspace(0,1,40);pts=np.c_[xa-6+(xb-xa+12)*t,yb+1.5*np.sin(t*9)].astype(np.int32);cv2.polylines(L,[pts],False,1.0,4,cv2.LINE_AA);a=np.maximum(a,L);g=np.maximum(g,(cv2.fillPoly(np.zeros_like(g),[np.array([[xa,yb-int((yb-ys.min())*.38)],[xb,yb-int((yb-ys.min())*.30)],[xb,yb],[xa,yb]])],1)));f=np.maximum(f,g.astype(np.float32))
    X=np.linspace(0,1,w)[None,:,None];col=np.array(fill)*(1-ss(.5,1,X)*.55)+np.array(sh)*ss(.5,1,X)*.55
    halo=cv2.GaussianBlur(cv2.dilate(g,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),3.2)*.8
    hc=np.array([238,218,172.])
    A=a;C=INK*A[...,None];r=1-A;C+=col*(f*r)[...,None];A=A+f*r;r=1-A;C+=hc*(halo*r)[...,None];A=A+halo*r
    return np.dstack([C,A*255])
def out(n,P):
    al=np.maximum(P[...,3:],1e-3);o=np.dstack([np.clip(P[...,:3]/al*255,0,255),np.clip(P[...,3],0,255)]).astype(np.uint8);im=Image.fromarray(o,'RGBA');im.thumbnail((S0,S0),Image.LANCZOS);im.save(f'{D}/{n}.webp',quality=88);R[n]=im
R={}
def city(n,box,lo=.62,hi=.9):
    a=rdb(f'ishikawa/City {n:03d}.png');h,w=a.shape;x0,y0,x1,y1=[int(v) for v in(box[0]*w,box[1]*h,box[2]*w,box[3]*h)];a=a[y0:y1,x0:x1];a=cv2.GaussianBlur(a,(0,0),.7);return crop(ss(lo,hi,a))
def thick(a,k=1.6): return np.clip(cv2.GaussianBlur(cv2.dilate(a.astype(np.float32),np.ones((2,2),np.uint8)),(0,0),.6)*k,0,1)
out('capital',comp(thick(city(15,(.085,.09,.945,.925),.55,.8)),150,close=17,base=True))

out('cidade',comp(thick(city(14,(.08,.06,.56,.77),.58,.85),1.3),104,close=17,base=True))
out('fortaleza',comp(thick(city(4,(.15,.08,.60,.66),.55,.8)),120,close=19,base=True))
a=rdb('ishikawa/Fancy House_2.png');out('templo',comp(crop(a[:, int(a.shape[1]*.36):]),140,gain=1.55,close=15))
out('santuario',comp(crop(rdb('ishikawa/Fancy Torii.png')),104,close=3,gain=1.7))
# vila: tres casas
v=np.zeros((150,230),np.float32)
def put(v,p,x,y,W):
    a=crop(rdb(p));s=W/a.shape[1];a=np.clip(cv2.resize(a,(W,round(a.shape[0]*s)),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC),0,1);h,w=a.shape;m=cv2.morphologyEx((a>.3).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((13,13),np.uint8));v[y:y+h,x:x+w]=np.maximum(v[y:y+h,x:x+w]*(1-m),a)
put(v,'ishikawa/Individual Building 004.png',74,8,84);put(v,'ishikawa/Individual Building 003.png',4,42,104);put(v,'ishikawa/Individual Building 005.png',116,58,100);out('vila',comp(thick(crop(v),2.3),150,close=15))
out('mansao',comp(crop(rdb('ishikawa/Individual Building 010.png')),150,gain=1.7,close=13))
out('torre',comp(crop(rdb('braun/Tower.png')),84))
a=rdb('braun/Old Gate.png');out('ruina',comp(thick(crop(a[:,int(a.shape[1]*.14):int(a.shape[1]*.80)]),1.5),158,close=9,gain=1.4))
out('porto',comp(crop(thick(rdb('ishikawa/Boat 008.png'),2.2)),150,close=9,gain=1.6))
out('ponte',comp(crop(rdb('ishikawa/Bridge 004.png')),150,close=9,gain=1.7))
out('arvore',comp(crop(rdb('ishikawa/Willow.png')),130,close=41,gain=1.5))
def draw(f,W=150,H=150):
    s,c=surf(W,H);f(c);return arr(s)[...,3]/255
def P_(c,pts,w0,w1=None): wob(c,pts,w0,w1)
def caverna(c):
    wob(c,[(12,128),(22,92),(34,66),(52,46),(74,34),(98,40),(118,62),(130,92),(140,128)],7,5.5)
    t=np.linspace(np.pi,2*np.pi,16);q=np.c_[76+27*np.cos(t),104+40*np.sin(t)];c.move_to(49,130);[c.line_to(*p) for p in q];c.line_to(103,130);c.close_path();c.set_source_rgba(*rgb(INK,.95));c.fill()
    for i in range(8): x=108+rng.uniform(-6,14);y=62+i*8;wob(c,[(x+10,y),(x-6,y+8)],3.4,1.6)
    for x in(60,70,82,92): wob(c,[(x,70),(x+1,80+rng.uniform(0,8))],0,0)
    wob(c,[(24,96),(34,88)],2.6,1.6);wob(c,[(40,70),(50,60)],2.6,1.6);wob(c,[(8,131),(76,133),(146,130)],4,3)
def cranio(c):
    p=blob(75,62,42,40,40,.02);wob(c,np.vstack([p,p[:1]]),6.5)
    # chifres de oni
    wob(c,[(42,38),(30,22),(28,4)],7,3);wob(c,[(54,28),(42,18),(28,4)],5,3);wob(c,[(108,38),(120,22),(122,4)],7,3);wob(c,[(96,28),(108,18),(122,4)],5,3)
    for x in(57,93):
        e=blob(x,66,11,13,20,.06);c.move_to(*e[0]);[c.line_to(*q) for q in e[1:]];c.close_path();c.set_source_rgba(*rgb(INK));c.fill()
    c.move_to(75,78);c.line_to(69,90);c.line_to(81,90);c.close_path();c.fill()
    wob(c,[(48,96),(50,118),(62,126),(75,128),(88,126),(100,118),(102,96)],6)
    for x in(60,70,80,90): wob(c,[(x,104),(x,122)],3.6,3)
    wob(c,[(52,102),(75,106),(98,102)],4)
def cratera(c):
    for r,w in((58,5.5),(36,5)):
        p=blob(75,84,r,r*.42,40,.05);wob(c,np.vstack([p,p[:1]]),w)
    e=blob(75,86,27,9,26,.08);c.move_to(*e[0]);[c.line_to(*q) for q in e[1:]];c.close_path();c.set_source_rgba(*rgb(INK,.95));c.fill()
    for a in np.linspace(0,2*np.pi,22,endpoint=False)+.1: wob(c,[(75+40*math.cos(a),84+17*math.sin(a)),(75+53*math.cos(a),84+22.5*math.sin(a))],2.8,1.6)
    for a in np.linspace(.1,2*np.pi,14): 
        l=rng.uniform(1.12,1.3);wob(c,[(75+61*math.cos(a),84+26*math.sin(a)),(75+61*l*math.cos(a),84+27*l*math.sin(a))],3.4,1.4)
    wob(c,[(75,56),(72,38),(78,24),(74,10)],3.2,1.4);wob(c,[(60,58),(56,44),(61,32)],2.6,1.2);wob(c,[(92,58),(96,46),(91,34)],2.6,1.2)
def katanas(c):
    for m in(1,-1):
        X=lambda x:75+m*x
        a=[(X(-46),12),(X(-22),48),(X(6),84),(X(26),108)];b=[(X(-46),12),(X(-26),52),(X(1),89),(X(21),112)]
        c.move_to(*a[0]);[c.line_to(*p) for p in a[1:]+b[::-1]];c.close_path();c.set_source_rgba(*rgb(INK,.18));c.fill();wob(c,a,3.6,4);wob(c,b,2.4,3)
        wob(c,[(X(14),117),(X(33),101)],8,8);wob(c,[(X(24),111),(X(46),138)],9.5,8.5)
def tenda(c):
    wob(c,[(75,20),(40,80),(12,126)],6,5);wob(c,[(75,20),(108,78),(138,124)],6.5,5.5);wob(c,[(12,126),(75,130),(138,124)],4.6)
    wob(c,[(75,20),(66,80),(56,129)],4);wob(c,[(75,20),(84,80),(92,128)],4)
    c.move_to(75,46);c.line_to(62,128);c.line_to(88,128);c.close_path();c.set_source_rgba(*rgb(INK,.95));c.fill()
    for i in range(6): y=58+i*11;x=88+i*8.2;wob(c,[(x+4,y),(x-5+2*i,y+12)],3,1.6)
    wob(c,[(75,22),(68,8)],4,3);wob(c,[(75,22),(83,8)],4,3)
def tumulos(c):
    for x,y,h in((36,120,58),(76,126,84),(116,120,50)):
        w=15 if h>60 else 12;wob(c,[(x-w,y-14),(x-w+1,y-h+6),(x-w*.5,y-h-2),(x+w*.5,y-h-2),(x+w-1,y-h+6),(x+w,y-14)],5.2);wob(c,[(x-w-7,y-14),(x+w+7,y-14)],5);wob(c,[(x-w-7,y-14),(x-w-7,y),(x+w+7,y),(x+w+7,y-14)],5)
        for k in range(3): wob(c,[(x-3,y-h+14+k*11),(x+4,y-h+15+k*11)],3.2,2)
        for k in range(3): wob(c,[(x+w-2,y-h+16+k*10),(x+w-9,y-h+24+k*10)],2.4,1.4)
    for x in(54,97): wob(c,[(x,124),(x,64)],3.2,2.6)
    wob(c,[(6,128),(75,134),(144,127)],3.4,2.4)
def estrela(c):
    q=[]
    for i in range(16):
        r=(62 if i%4==0 else 44 if i%2==0 else 15);a=-np.pi/2+i*np.pi/8;q.append((75+r*math.cos(a),75+r*math.sin(a)))
    for i in range(8):
        a,b,d=q[2*i],q[(2*i+1)%16],(75,75);c.move_to(*a);c.line_to(*b);c.line_to(*d);c.close_path();c.set_source_rgba(*rgb(INK,.95));c.fill()
    wob(c,q+q[:1],3.6)
def mina(c):
    wob(c,[(26,128),(30,52),(120,52),(124,128)],7);wob(c,[(18,52),(75,46),(132,52)],8);c.rectangle(38,60,74,69);c.set_source_rgba(*rgb(INK,.93));c.fill()
    wob(c,[(6,130),(75,133),(144,130)],4);wob(c,[(30,34),(75,12),(122,34)],5);wob(c,[(12,60),(30,34)],5);wob(c,[(122,34),(140,62)],5)
for n,f in dict(masmorra=caverna,covil=cranio,cratera=cratera,batalha=katanas,acampamento=tenda,cemiterio=tumulos,marco=estrela).items(): out(n,comp(crop(draw(f)),112 if n!='covil' else 100,close=21))
B=Image.new('RGBA',(170*7,190*4*1),(228,205,155,255))
for i,(n,im) in enumerate(R.items()):
    x,y=i%7*170,i//7*190;B.alpha_composite(im,(x+(170-im.width)//2,y+8+(150-im.height)//2 if im.height<150 else y))
    t=im.copy();t.thumbnail((44,44),Image.LANCZOS);B.alpha_composite(t,(x+126,y+146-0))
B.convert('RGB').save('icons.png');print(list(R),{k:v.size for k,v in R.items()})
# rosa dos ventos, navio
for n,p,W in(('junco1','janssonius/Ship 003.png',360),('junco2','janssonius/Ship 004.png',360),('nau','donia/Ship 002.png',300)):
    a=crop(rdb(p));s=W/a.shape[1];a=cv2.resize(a,(W,round(a.shape[0]*s)),interpolation=cv2.INTER_AREA);Image.fromarray(np.dstack([np.full(a.shape,56),np.full(a.shape,32),np.full(a.shape,17),np.clip(a*255,0,255)]).astype(np.uint8),'RGBA').save(f'{D}/../{n}.webp',quality=85)
