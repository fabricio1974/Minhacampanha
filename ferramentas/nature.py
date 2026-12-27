import sys,time
from common import *
import cv2
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
t0=time.time()
VOLC=[('Monte Fuji',138.7274,35.3606,3),('Asama',138.523,36.406,2),('Ontake',137.48,35.893,2),('Hakusan',136.771,36.155,2),('Tateyama',137.596,36.571,1),('Yake',137.587,36.227,1),('Norikura',137.554,36.106,1),('Kusatsu-Shirane',138.528,36.618,1),('Akagi',139.193,36.56,1),('Haruna',138.851,36.477,1),('Nantai',139.491,36.765,1),('Nasu',139.963,37.125,1),('Bandai',140.072,37.601,2),('Azuma',140.244,37.735,1),('Adatara',140.283,37.647,1),('Zao',140.44,38.144,2),('Chokai',140.049,39.099,3),('Gassan',140.027,38.549,1),('Kurikoma',140.788,38.961,1),('Iwate',141.001,39.853,2),('Hachimantai',140.854,39.958,1),('Iwaki',140.303,40.656,2),('Hakkoda',140.877,40.659,1),('Osore',141.12,41.277,1),('Hakone',139.021,35.233,1),('Amagi',139.0,34.863,1),('Miyakejima',139.526,34.094,1),('Izu-Oshima',139.394,34.724,1),('Hachijojima',139.766,33.137,1),('Yotei',140.811,42.827,3),('Usu',140.839,42.544,1),('Tarumae',141.377,42.69,1),('Komagatake (Hokkaido)',140.677,42.063,2),('Tokachi',142.686,43.418,2),('Asahi (Daisetsu)',142.854,43.664,3),('Meakan',144.013,43.384,1),('Shiretoko-Io',145.161,44.133,1),('Rausu',145.122,44.076,1),('Rishiri',141.242,45.179,2),('Chachadake',146.252,44.354,1),('Daisen',133.546,35.371,2),('Sanbe',132.622,35.141,1),('Aso',131.104,32.885,3),('Kuju',131.249,33.086,2),('Yufu',131.39,33.282,1),('Tsurumi',131.43,33.287,1),('Unzen',130.299,32.761,2),('Kirishima',130.862,31.934,2),('Sakurajima',130.657,31.593,3),('Kaimon',130.528,31.18,2),('Satsuma-Iojima',130.305,30.793,1),('Kuchinoerabu',130.217,30.443,1),('Suwanosejima',129.714,29.638,1),('Yakushima',130.504,30.336,0),('Nishinoshima',140.874,27.247,1),('Iwo Jima',141.289,24.751,1),('Aogashima',139.759,32.458,1),('Esan',141.166,41.805,1),('Kuttara',141.16,42.491,0)]
VOLC=[v for v in VOLC if v[3]>0]
z,x0,y0,w,h=pickle.load(open('grid/jp_meta.pkl','rb'))
JM=dict(z=z,x0=x0,y0=y0,w=w,h=h)
def load(name):
    z,x0,y0,w,h=pickle.load(open(f'grid/{name}_meta.pkl','rb'))
    D=np.load(f'grid/{name}_dem.npy');M=np.load(f'grid/{name}_land.npy');L=np.load(f'grid/{name}_lakes.npy')>0;A=np.load(f'grid/{name}_acc.npy')
    D=np.where(M>0,np.maximum(D,0),0).astype(np.float32)
    return z,x0,y0,w,h,D,M,L,A
def box(a,k,f): 
    k=max(3,int(k)|1);return f(a,np.ones((k,k),np.uint8))
def noise(shape,scale,seed,oct=4,gain=.55):
    rng=np.random.default_rng(seed);h,w=shape;o=np.zeros(shape,np.float32);amp=1;tot=0
    for i in range(oct):
        s=max(2,scale/2**i);g=rng.standard_normal((int(h/s)+4,int(w/s)+4)).astype(np.float32)
        mapx=(np.arange(w)/s+1).astype(np.float32);mapy=(np.arange(h)/s+1).astype(np.float32)
        # cubic interp separavel
        o+=amp*cv2.remap(g,np.tile(mapx,(h,1)),np.tile(mapy[:,None],(1,w)),cv2.INTER_CUBIC);tot+=amp*amp;amp*=gain
    return o/np.sqrt(tot)/0.75
TH={3:9000,4:4000,5:1500,6:480,7:170,8:60,9:22,10:8,11:3}
MIT={3:1150,4:1050,5:980,6:860,7:720,8:560,9:430,10:400,11:240}
res={};PREV={}
for name in ('jp','asia'):
    z,x0,y0,w,h,D,M,L,A=load(name);T=2**z
    km_px=156543.03/2**z*math.cos(math.radians(36))/1000
    # relevo em 8 km, em grade reduzida
    f=4 if name=='jp' else 2
    d=cv2.resize(D,(w//f,h//f),interpolation=cv2.INTER_AREA);m=cv2.resize(M,(w//f,h//f),interpolation=cv2.INTER_AREA)
    dmax=box(D,f+1,cv2.dilate)[::f,::f][:h//f,:w//f]
    k=8/(km_px*f)
    mx_=box(dmax,k,cv2.dilate);dd=np.where(m>0,d,9999).astype(np.float32);mn=box(dd,k,cv2.erode)
    MI=cv2.GaussianBlur(np.where(m>0,mx_-np.minimum(mn,mx_),0).astype(np.float32),(0,0),k/5)
    np.save(f'grid/{name}_MI.npy',MI.astype(np.float32))
    print(name,'MI pct',np.percentile(MI[m>0],[10,25,50,75,90,97]).round(),time.time()-t0,flush=True)
    zs=range(3,10) if name=='jp' else range(3,9)
    mask_ok=None
    if name=='asia':
        zz,yy=0,0
        # fora do Japao
        J=np.zeros((h,w),np.uint8);c=np.array(JP.exterior.coords);p=np.c_[(mx(c[:,0])*T-x0)*256,(my(c[:,1])*T-y0)*256]
        cv2.fillPoly(J,[p.astype(np.int32)],1);mask_ok=J==0
    if name=='jp':
        J=np.zeros((h,w),np.uint8);c=np.array(JP.exterior.coords);p=np.c_[(mx(c[:,0])*T-x0)*256,(my(c[:,1])*T-y0)*256]
        cv2.fillPoly(J,[p.astype(np.int32)],1);mask_ok=J==1
    for Z in zs:
        s=512*2.0**Z/(256*T)      # px css por celula
        q=max(1,int(round(3/s)))  # reducao
        if q>1:
            H=box(D,q,cv2.dilate)[q//2::q,q//2::q];Lk=box(L.astype(np.uint8),q,cv2.dilate)[q//2::q,q//2::q];La=M[q//2::q,q//2::q]
        else: H,Lk,La=D,L.astype(np.uint8),M
        c=s*q  # px css por celula reduzida
        hh,ww=H.shape
        Hs=cv2.GaussianBlur(H,(0,0),max(.6,2.0/c))
        MIz=cv2.resize(MI,(ww,hh),interpolation=cv2.INTER_LINEAR)
        riv=((A>=TH[Z]*2.2)&(M>0)).astype(np.uint8)
        if q>1: riv=box(riv,q,cv2.dilate)[q//2::q,q//2::q]
        block=box(((riv>0)|(Lk>0)|(La==0)).astype(np.uint8),max(3,5/c),cv2.dilate)
        if Z>=7:
            for vn_,lo_,la_,kk_ in VOLC:
                X_=((mx(lo_)*T-x0)*256)/q;Y_=((my(la_)*T-y0)*256)/q;rr=[0,2.6,4.5,9.5][kk_]/(km_px*q)
                if -50<X_<ww+50 and -50<Y_<hh+50: cv2.ellipse(block,(int(X_),int(Y_)),(int(rr),int(rr*.9)),0,0,360,1,-1)
        win=max(3,int((11 if Z<10 else 46)/c)|1)
        pk=(Hs>=box(Hs,win,cv2.dilate)-1e-3)&(La>0)&(MIz>MIT[Z]*0.62)&(Hs>MIT[Z]*0.33)
        if mask_ok is not None: pk&=mask_ok[q//2::q,q//2::q][:hh,:ww] if q>1 else mask_ok
        ys,xs=np.nonzero(pk);v=Hs[ys,xs]
        # candidatos extras: grade com tremor nas cristas entre picos
        rng=np.random.default_rng(100+Z)
        gx,gy=11/c,6.5/c;GX,GY=np.meshgrid(np.arange(0,ww,gx if Z<10 else ww*2),np.arange(0,hh,gy if Z<10 else hh*2))
        GX=(GX+rng.uniform(-.45,.45,GX.shape)*gx+(np.arange(GX.shape[0])%2)[:,None]*gx/2).ravel();GY=(GY+rng.uniform(-.45,.45,GY.shape)*gy).ravel()
        ix=np.clip(GX.astype(int),0,ww-1);iy=np.clip(GY.astype(int),0,hh-1)
        ok=(La[iy,ix]>0)&(MIz[iy,ix]>MIT[Z])&(Hs[iy,ix]>MIT[Z]*0.45)
        # preferir cristas: altura acima da media local
        mean=cv2.blur(H,(max(3,int(24/c)|1),)*2)
        ok&=(Hs[iy,ix]>mean[iy,ix]*0.92)
        if mask_ok is not None:
            mo=mask_ok[q//2::q,q//2::q] if q>1 else mask_ok; ok&=mo[np.clip(iy,0,mo.shape[0]-1),np.clip(ix,0,mo.shape[1]-1)]
        X=np.r_[xs+.5,GX[ok]];Y=np.r_[ys+.5,GY[ok]];V=np.r_[v+60,Hs[iy,ix][ok]*0.9];PK=np.r_[np.ones(len(xs)),np.zeros(ok.sum())]
        mi=MIz[np.clip(Y.astype(int),0,hh-1),np.clip(X.astype(int),0,ww-1)]
        rl=np.clip((mi-MIT[Z]*0.6)/(2300-MIT[Z]*0.6),0,1);el=np.clip(V/3000,0,1)
        ZF={3:.95,4:.98,5:1.0,6:1.05,7:1.15,8:1.35,9:1.7}[Z]
        if Z==10: loc=(box(Hs,46/c,cv2.dilate)-box(Hs,46/c,cv2.erode))[np.clip(Y.astype(int),0,hh-1),np.clip(X.astype(int),0,ww-1)]
        W=(22+58*np.clip(loc/1100,0,1)**.8*(.85+.3*rng.random(len(X)))) if Z==10 else ZF*(14+38*(0.5*rl+0.5*el)**1.25*np.clip(rng.lognormal(0,.26,len(X)),.62,1.5)+PK*4)
        o=np.argsort(-(V+W*20))
        X,Y,V,W,PK,mi=X[o],Y[o],V[o],W[o],PK[o],mi[o]
        # 1) picos do nivel anterior, no mesmo lugar; 2) cadeias que seguem a crista; 3) picos soltos
        R=90;cell={};LP=[];FXY=(.78,.54) if Z<8 else (.86,.60) if Z==8 else (.95,.68);MINW=13 if Z<8 else 16 if Z==8 else 20
        G={3:1,4:1.12,5:1.12,6:1.14,7:1.18,8:1.25,9:1.35}
        def livre(px_,py_,wi,pai=-1):
            a=int((py_+wi*.18)/c);b=int(px_/c);bb=int(wi*.24/c)
            if a<0 or a>=hh or b<0 or b>=ww: return False
            if block[a,b] or block[a,max(0,b-bb)] or block[a,min(ww-1,b+bb)]: return False
            cx,cy=int(px_//R),int(py_//R)
            for u in(cx-1,cx,cx+1):
                for g in(cy-1,cy,cy+1):
                    for (qx,qy,qw,i) in cell.get((u,g),()):
                        jt=.72+.62*(((i*7919+len(LP)*104729)%997)/997);mw=(qw+wi)/2;f=.56 if i==pai else FXY[0]*jt;fy=.18 if i==pai else FXY[1]*jt
                        ex=(px_-qx)/(mw*f);ey=(py_-qy)/(mw*fy)
                        if ex*ex+ey*ey<1: return False
            return True
        def por(px_,py_,wi,v,m_,pk_):
            cell.setdefault((int(px_//R),int(py_//R)),[]).append((px_,py_,wi,len(LP)));LP.append((px_,py_,wi,v,m_,pk_))
        ant=PREV.get(name)
        if ant is not None:
            e=2*1.0
            for (wx_,wy_,wi,v,m_,pk_) in ant:
                px_,py_=(wx_*T-x0)*256/q*c,(wy_*T-y0)*256/q*c;wi=min(wi*G[Z],70)
                if livre(px_,py_,wi): por(px_,py_,wi,v,m_,pk_)
        def crescer(i0):
            for sg in(1,-1):
                i=i0;n_=0
                while n_<5:
                    px_,py_,wi,v,m_,_=LP[i];wn=wi*rng.uniform(.60,1.12)
                    if wn<MINW: break
                    best=None
                    for th in rng.uniform(-48,48,8):
                        r=(wi+wn)/2*rng.uniform(.58,.78);X2=px_+sg*r*math.cos(math.radians(th));Y2=py_+r*math.sin(math.radians(th))*.75
                        a,b=int(Y2/c),int(X2/c)
                        if a<0 or b<0 or a>=hh or b>=ww or La[a,b]==0: continue
                        if MIz[a,b]<MIT[Z]*.72 or Hs[a,b]<mean[a,b]*.93: continue
                        s_=Hs[a,b]-abs(th)*1.2
                        if (best is None or s_>best[0]) and livre(X2,Y2,wn,i): best=(s_,X2,Y2,Hs[a,b],MIz[a,b])
                    if best is None: break
                    por(best[1],best[2],wn,best[3],best[4],0);i=len(LP)-1;n_+=1
        for i in range(len(LP)): crescer(i)
        CN=noise((max(64,int(hh*c/8)),max(64,int(ww*c/8))),26,300+Z,3)
        for i in range(len(X)):
            px_,py_=X[i]*c,Y[i]*c
            if W[i]<24 and CN[min(CN.shape[0]-1,int(py_/8)),min(CN.shape[1]-1,int(px_/8))]>.55: continue
            if livre(px_,py_,W[i]): por(px_,py_,W[i],V[i],mi[i],PK[i]);crescer(len(LP)-1)
        LP=np.array(LP,float).reshape(-1,6);wx=((LP[:,0]/c*q)/256+x0)/T;wy=((LP[:,1]/c*q)/256+y0)/T
        PREV[name]=np.c_[wx,wy,LP[:,2:]];res.setdefault(Z,[]).append(PREV[name]);keep=LP
        print(name,Z,'cand',len(X),'montanhas',len(keep),round(time.time()-t0),flush=True)
    del D,M,L,A
for Z in res: res[Z]=np.vstack(res[Z])
pickle.dump(res,open('grid/mountains.pkl','wb'))
# vulcoes: encaixar no cume real
z,x0,y0,w,h,D,M,L,A=load('jp');T=2**z;vo=[]
for n,lo,la,k in VOLC:
    X=(mx(lo)*T-x0)*256;Y=(my(la)*T-y0)*256;r=8;iy,ix=int(Y),int(X);sub=D[iy-r:iy+r+1,ix-r:ix+r+1]
    if sub.size==0 or sub.max()<=0: print('fora',n);continue
    j=np.unravel_index(sub.argmax(),sub.shape);vo.append((n,((ix-r+j[1]+.5)/256+x0)/T,((iy-r+j[0]+.5)/256+y0)/T,float(sub.max()),k))
P_=[wkb.loads(b) for b in pickle.load(open('grid/land_jp.pkl','rb'))]
MAN={'Sakurajima':10.5,'Unzen':16,'Kaimon':9,'Osore':16,'Rishiri':15}
def larg(x_,y_,n_):
    if n_ in MAN: return MAN[n_]/40075/math.cos(lat(y_)*math.pi/180)
    pt_=shapely.Point(float(lon(x_)),float(lat(y_)));g_=[p for p in P_[:1200] if p.distance(pt_)<.02]
    if not g_: return .00002
    g_=max(g_,key=lambda p:p.area);b_=g_.bounds
    return 1.0 if g_.area*111**2>2500 else .8*float(mx(b_[2])-mx(b_[0]))
vo=[v+(larg(v[1],v[2],v[0]),) for v in vo]
pickle.dump(vo,open('grid/volc.pkl','wb'));print(len(vo),[(v[0],round(v[3])) for v in vo][:12])
