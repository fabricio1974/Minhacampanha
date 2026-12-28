from common import *
import json,os,sys,time
from multiprocessing import Pool
from scipy import ndimage as ndi
OUT='/home/user/mc/mundos/icaro/data/v';t0=time.time()
EXT=4096;BUF=640  # 80px css
jp=[wkb.loads(b) for b in pickle.load(open('grid/land_jp.pkl','rb'))]
fo=[wkb.loads(b) for b in pickle.load(open('grid/land_fo.pkl','rb'))]
lakes=pickle.load(open('grid/lakes.pkl','rb'))
merc=lambda g:shapely.transform(g,lambda a:np.c_[mx(a[:,0]),my(a[:,1])])
jp=[merc(p) for p in jp];fo=[merc(p) for p in fo];lk=[merc(p) for p in lakes.values()]
_t=shapely.STRtree(jp);_km=1/40075/math.cos(math.radians(36));_n=[]
for p in jp:
    fur=[shapely.Polygon(r) for r in p.interiors]
    if not fur: _n.append(p);continue
    peq=[f for f in fur if f.area/_km**2<260];_n.append(shapely.Polygon(p.exterior,[r for r,f in zip(p.interiors,fur) if f.area/_km**2>=260]))
    for f in peq:
        ilh=[jp[i] for i in _t.query(f,predicate='intersects') if jp[i] is not p and jp[i].area<f.area]
        g=f.difference(shapely.union_all(ilh)) if ilh else f
        if not any(g.intersects(l) for l in lk): lk.append(g.buffer(0))
jp=_n;print('lagos',len(lk))
RJ=pickle.load(open('grid/jp_rivers.pkl','rb'));RA=pickle.load(open('grid/asia_rivers.pkl','rb'))
JPm=merc(JP);shapely.prepare(JPm)
mid=np.array([p[len(p)//2] for p,_ in RA]);ins=shapely.contains_xy(JPm,mid[:,0],mid[:,1]);RA=[r for r,i in zip(RA,ins) if not i]
MT=pickle.load(open('grid/mountains.pkl','rb'));VO=pickle.load(open('grid/volc.pkl','rb'))
TH={3:26000,4:12000,5:4200,6:1500,7:480,8:150,9:44,10:16,11:7}
def nomar(R,nome):
    z,x0,y0,w,h=pickle.load(open(f'grid/{nome}_meta.pkl','rb'));M=np.load(f'grid/{nome}_land.npy',mmap_mode='r');e=np.array([p[-1] for p,_ in R]);X=np.clip(((e[:,0]*2**z-x0)*256).astype(int),0,w-1);Y=np.clip(((e[:,1]*2**z-y0)*256).astype(int),0,h-1);return (M[Y,X]==0)|(X<6)|(Y<6)|(X>w-7)|(Y>h-7)   # mar ou borda dos dados
FJ=nomar(RJ,'jp');FA=nomar(RA,'asia')
def enc(c,x,y,S):
    a=np.round((c-np.array([x,y])/S)*S*EXT).astype(np.int64)
    if len(a)>1:
        k=np.r_[True,np.any(a[1:]!=a[:-1],axis=1)];a=a[k]
    d=a.copy();d[1:]=a[1:]-a[:-1];return d.ravel().tolist()
def width(Z,a): return np.clip(0.75*(a/TH[Z])**0.40,0.55,6.0)
def dp(pts,tol):
    l=shapely.LineString(pts).simplify(tol);q=np.array(l.coords)
    # indices dos vertices mantidos
    idx=[];j=0
    for v in q:
        while j<len(pts) and not (pts[j,0]==v[0] and pts[j,1]==v[1]): j+=1
        idx.append(j)
    return np.array(idx)
def build(Z):
    S=2**Z;pxu=1/(512*S);tol=.4*pxu;minA=(2.2*pxu)**2
    src=jp+(fo if Z<=8 else [p for p in fo if p.intersects(JPm)])
    pol=[]
    for p in src:
        if p.area<minA: continue
        q=p.simplify(tol)
        if not q.is_valid: q=q.buffer(0)
        for g in getattr(q,'geoms',[q]):
            if g.geom_type=='Polygon' and g.area>=minA: pol.append(shapely.Polygon(g.exterior,[r for r in g.interiors if shapely.Polygon(r).area>4*minA]))
    lks=[q for q in (l.simplify(tol) for l in lk) if q.area>minA*6]
    tiles={}
    def T(x,y): return tiles.setdefault((x,y),{})
    b=BUF/EXT
    bounds=lambda x,y:((x-b)/S,(y-b)/S,(x+1+b)/S,(y+1+b)/S)
    if Z<=8:
        xs=range(int(mx(12)*S),int(mx(40)*S-1e-9)+1);ys=range(int(my(43.5)*S),int(my(26)*S-1e-9)+1);want=[(x,y) for x in xs for y in ys]
    else: want=pickle.load(open(f'tiles_jp_{Z}.pkl','rb'))
    ws=set(want)
    tr=shapely.STRtree(pol);tl=shapely.STRtree(lks);bd=[p.boundary for p in pol]
    for x,y in want:
        bb=bounds(x,y);bx=shapely.box(*bb);f=[];c=[];k=[];kl=[]
        for i in tr.query(bx):
            g=shapely.clip_by_rect(pol[i],*bb)
            if g.is_empty: continue
            for q in getattr(g,'geoms',[g]):
                if q.geom_type!='Polygon': continue
                for r in [q.exterior,*q.interiors]:
                    e=enc(np.array(r.coords),x,y,S)
                    if len(e)>=6: f.append(e)
            g=shapely.clip_by_rect(bd[i],*bb)
            if g.geom_type=='MultiLineString': g=shapely.line_merge(g)
            for q in getattr(g,'geoms',[g]):
                if q.geom_type!='LineString' or q.is_empty: continue
                e=enc(np.array(q.coords),x,y,S)
                if len(e)>=4: c.append(e)
        if not f: continue
        t=T(x,y);t['f']=f;t['c']=c
        for i in tl.query(bx):
            g=shapely.clip_by_rect(lks[i],*bb)
            for q in getattr(g,'geoms',[g]):
                if q.geom_type!='Polygon' or q.is_empty: continue
                k+= [enc(np.array(r.coords),x,y,S) for r in [q.exterior,*q.interiors]]
            g=shapely.clip_by_rect(lks[i].boundary,*bb)
            if g.geom_type=='MultiLineString': g=shapely.line_merge(g)
            kl+=[enc(np.array(q.coords),x,y,S) for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and not q.is_empty]
        if k: t['k']=k;t['kl']=kl
    # rios
    GUARDA=[]
    def rivers(key,Z2):
        s2=2.0**(Z2-Z);px=pxu/s2;C=1.6
        for R,FZ in ((RJ,FJ),(RA,FA)) if Z<=8 else ((RJ,FJ),):
            occ={};oc2={};C2=12.0
            for (p,a),foz in zip(R,FZ):                      # do maior para o menor
                if a.max()<TH[Z2]: continue
                i0=int(np.argmax(a>=TH[Z2]));q=p[i0:];aa=a[i0:]
                if len(q)<3: continue
                # pontos a cada ~1,5 px para achar onde encosta num rio ja desenhado
                sg=np.hypot(*np.diff(q,axis=0).T)/px;cum=np.r_[0,np.cumsum(sg)];n=max(3,int(cum[-1]/1.5));t=np.linspace(0,cum[-1],n)
                X=np.interp(t,cum,q[:,0])/px;Y=np.interp(t,cum,q[:,1])/px;AA=np.interp(t,cum,aa);w=width(Z2,AA)
                # curva tao larga quanto o rio pede
                if n>12:
                    sm=float(np.clip(2.1*w.max(),3.0,13.0));Xs=ndi.gaussian_filter1d(X,sm,mode='nearest');Ys=ndi.gaussian_filter1d(Y,sm,mode='nearest');bl=np.clip(np.minimum(np.arange(n),np.arange(n)[::-1])/(2*sm),0,1);X=X*(1-bl)+Xs*bl;Y=Y*(1-bl)+Ys*bl
                # corre colado num rio maior por mais de 60 px? entra nele logo
                # braço do delta: nasce no rio maior, então só vale encostar nele depois de já ter saído
                i_s=0
                if len(a)>100 and np.ptp(a)==0:
                    longe=[min([math.hypot(h[0]-X[i],h[1]-Y[i])-h[2]*.5 for u in(-1,0,1) for g in(-1,0,1) for h in oc2.get((int(X[i]//C2)+u,int(Y[i]//C2)+g),())] or [99])>16 for i in range(n)]
                    if not longe[0] and any(longe): i_s=longe.index(True)
                junto=None
                if n>24:
                    ks=np.arange(i_s,n,4);dv=[]
                    for i in ks:
                        g0,g1=int(X[i]//C2),int(Y[i]//C2);b_=None
                        for u in(-1,0,1):
                            for g in(-1,0,1):
                                for h in oc2.get((g0+u,g1+g),()):
                                    d_=(h[0]-X[i])**2+(h[1]-Y[i])**2
                                    if d_<169 and (b_ is None or d_<b_[0]): b_=(d_,h)
                        dv.append(b_)
                    run=0
                    for a_ in range(len(ks)):
                        run=run+1 if dv[a_] is not None else 0
                        if run>=10: junto=(int(ks[a_-9]),dv[min(a_,a_-7)][1]);break
                cut=None;gi=(X/C).astype(int);gj=(Y/C).astype(int)
                for i in range(i_s,n):
                    for u in(-1,0,1):
                        for g in(-1,0,1):
                            h=occ.get((gi[i]+u,gj[i]+g))
                            if h is not None and (h[0]-X[i])**2+(h[1]-Y[i])**2<(1.3+h[2]*.5)**2: cut=(i,h);break
                        if cut: break
                    if cut: break
                if junto and (cut is None or junto[0]<cut[0]): cut=junto
                if cut:
                    i,h=cut;X=np.r_[X[:i],h[0]];Y=np.r_[Y[:i],h[1]];w=np.r_[w[:i],w[max(0,i-1)]];t=np.r_[t[:i],t[max(0,i-1)]+1.5]
                elif not foz:
                    b_=None
                    for rr in (1,2,4,6):
                        g0,g1=int(X[-1]//C2),int(Y[-1]//C2)
                        for u in range(-rr,rr+1):
                            for g in range(-rr,rr+1):
                                for h in oc2.get((g0+u,g1+g),()):
                                    d_=math.hypot(h[0]-X[-1],h[1]-Y[-1])
                                    if b_ is None or d_<b_[0]: b_=(d_,h)
                        if b_ is not None and b_[0]<=rr*C2: break
                    if b_ is None:
                        if w.max()<1.5: continue
                        b_=(0,(X[-1],Y[-1],w[-1]))
                    d_,h=b_
                    # ponto exato do eixo, na malha fina
                    f_=[o for u in range(-3,4) for g in range(-3,4) if (o:=occ.get((int(h[0]/C)+u,int(h[1]/C)+g))) is not None]
                    if f_: h=min(f_,key=lambda o:(o[0]-X[-1])**2+(o[1]-Y[-1])**2)
                    d_=math.hypot(h[0]-X[-1],h[1]-Y[-1])
                    if d_>.01:
                        k_=int(d_/1.5)+1
                        if d_>14: tt=np.linspace(0,1,k_+1)[1:];X=np.r_[X,X[-1]+(h[0]-X[-1])*tt];Y=np.r_[Y,Y[-1]+(h[1]-Y[-1])*tt];w=np.r_[w,np.full(k_,w[-1])];t=np.r_[t,t[-1]+1.5*np.arange(1,k_+1)]
                        else: m_=min(len(X),max(12,k_*2));tt=np.linspace(0,1,m_)**1.6;X=X.copy();Y=Y.copy();dx_,dy_=h[0]-X[-1],h[1]-Y[-1];X[-m_:]+=dx_*tt;Y[-m_:]+=dy_*tt
                comp=t[-1] if len(t) else 0
                if len(X)<4 or comp<max(18,(3.2*h[2]+10) if cut else 0): continue
                if cut and len(X)>8:       # chega ao rio maior em curva, sem quina
                    m_=min(7,len(X)-1);tt=np.linspace(0,1,m_+1);ax,ay=X[-m_-1],Y[-m_-1];X[-m_-1:]=X[-m_-1:]*(1-tt)+(ax+(X[-1]-ax)*tt)*tt;Y[-m_-1:]=Y[-m_-1:]*(1-tt)+(ay+(Y[-1]-ay)*tt)*tt
                for i in range(len(X)): occ.setdefault((int(X[i]/C),int(Y[i]/C)),(X[i],Y[i],w[i]))
                for i in range(0,len(X),3): oc2.setdefault((int(X[i]//C2),int(Y[i]//C2)),[]).append((X[i],Y[i],w[i]))
                if foz and not cut:        # entra 10 px na agua; a sobra e recortada pela terra ao desenhar
                    j_=max(0,len(X)-7);dx_,dy_=X[-1]-X[j_],Y[-1]-Y[j_];m_=math.hypot(dx_,dy_) or 1;s_=np.array([3.4,6.8,10.])
                    X=np.r_[X,X[-1]+dx_/m_*s_];Y=np.r_[Y,Y[-1]+dy_/m_*s_];w=np.r_[w,np.full(3,w[-1])];t=np.r_[t,t[-1]+s_]
                    for _v in range(2):    # chegou de lado? vira para a agua mais proxima
                        e_=shapely.Point(X[-1]*px,Y[-1]*px);cand_=tr.query(e_.buffer(14*px));den=[i for i in cand_ if pol[i].contains(e_)]
                        if not len(cand_): break
                        if den: n_=shapely.shortest_line(e_,bd[den[0]]).coords[-1];vx,vy=n_[0]/px-X[-1],n_[1]/px-Y[-1];dd=math.hypot(vx,vy);al=dd+7
                        else:
                            i_=min(cand_,key=lambda i:pol[i].distance(e_));n_=shapely.shortest_line(e_,bd[i_]).coords[-1];vx,vy=X[-1]-n_[0]/px,Y[-1]-n_[1]/px;dd=math.hypot(vx,vy);al=7-dd
                        if dd<1e-6 or al<=.3 or al>40: break
                        X=np.r_[X,X[-1]+vx/dd*al];Y=np.r_[Y,Y[-1]+vy/dd*al];w=np.r_[w,w[-1]];t=np.r_[t,t[-1]+al]
                Q=np.c_[X,Y]*px
                if key=='r1': GUARDA.append((Q.copy(),np.asarray(w,np.float32).copy(),bool(foz and not cut)))
                ii=dp(Q,tol*.9/s2);w=w*np.clip(.45+t/60,0,1);q=Q[ii];w=w[ii]
                tx0,ty0=(q.min(0)*S-b).astype(int);tx1,ty1=(q.max(0)*S+b).astype(int)
                for x in range(tx0,tx1+1):
                    for y in range(ty0,ty1+1):
                        if (x,y) not in tiles: continue
                        bb=bounds(x,y);inn=(q[:,0]>=bb[0])&(q[:,0]<=bb[2])&(q[:,1]>=bb[1])&(q[:,1]<=bb[3])
                        if not inn.any(): continue
                        inn=inn|np.r_[inn[1:],False]|np.r_[False,inn[:-1]]
                        e=np.flatnonzero(np.diff(np.r_[False,inn,False]));
                        for s_,e_ in zip(e[::2],e[1::2]):
                            c=np.round((q[s_:e_]*S-np.array([x,y]))*EXT).astype(int);dd=c.copy();dd[1:]=c[1:]-c[:-1]
                            tiles[(x,y)].setdefault(key,[]).append(np.c_[dd,np.round(w[s_:e_]*10).astype(int)].ravel().tolist())
    rivers('r',Z)
    if Z==10:
        rivers('r1',11);pickle.dump(GUARDA,open('grid/r1.pkl','wb'))
    # montanhas
    MG=.17 if Z>=9 else .15;VG=.55 if Z>=8 else .25
    m=MT[min(Z,9)] if Z>=9 else MT[Z];m=m[np.argsort(m[:,1])]
    for wx,wy,W,V,mi,pk in m:
        X,Y=wx*S,wy*S
        for x in range(int(X-MG),int(X+MG)+1):
            for y in range(int(Y-MG),int(Y+MG)+1):
                if (x,y) in tiles: tiles[(x,y)].setdefault('m',[]).extend([round((X-x)*EXT),round((Y-y)*EXT),round(W),int(min(255,V/15)),int(min(99,mi/25))])
    for i,(n,wx,wy,h,kk,lm) in enumerate(VO):
        X,Y=wx*S,wy*S
        for x in range(int(X-VG),int(X+VG)+1):
            for y in range(int(Y-VG),int(Y+VG)+1):
                if (x,y) in tiles: tiles[(x,y)].setdefault('v',[]).append([round((X-x)*EXT),round((Y-y)*EXT),kk,i,min(9999999,round(lm*4e7))])
    os.makedirs(f'{OUT}/{Z}',exist_ok=True);by=0
    for (x,y),t in tiles.items():
        s=json.dumps(t,separators=(',',':'));by+=len(s);open(f'{OUT}/{Z}/{x}_{y}.json','w').write(s)
    print(Z,len(tiles),by//1024,'KB',max((len(json.dumps(t)) for t in tiles.values()))//1024,'max',round(time.time()-t0),flush=True)
    return Z,[[x,y] for x,y in tiles]
if __name__=='__main__':
    zs=[int(a) for a in sys.argv[1:]] or [10,9,8,7,6,5,4,3]
    with Pool(2) as p: r=p.map(build,zs,chunksize=1)
    old=json.load(open('grid/vidx.json')) if os.path.exists('grid/vidx.json') else {}
    old.update({str(z):l for z,l in r});json.dump(old,open('grid/vidx.json','w'))
