from common import *
import cv2,os
from scipy import ndimage as ndi
from skimage import measure
L=[('Biwa',136.1,35.35,84,669),('Kasumigaura',140.40,36.04,0,168),('Kitaura',140.57,36.0,0,35),('Saroma',143.83,44.15,0,151),('Inawashiro',140.09,37.48,514,103),('Nakaumi',133.2,35.47,0,86),('Shinji',132.96,35.45,0,79),('Kussharo',144.30,43.62,121,79),('Shikotsu',141.33,42.75,248,78),('Toya',140.83,42.57,84,70),('Hamana',137.58,34.75,0,65),('Ogawara',141.33,40.78,0,62),('Towada',140.88,40.47,400,61),('Notoro',144.17,44.05,0,58),('Furen',145.35,43.29,0,57),('Abashiri',144.17,43.97,0,32),('Akkeshi',144.88,43.06,0,32),('Hachiro',140.0,40.0,-4,220),('Tazawa',140.66,39.725,249,26),('Mashu',144.53,43.585,351,19),('Akan',144.1,43.455,420,13),('Suwa',138.085,36.05,759,13),('Chuzenji',139.46,36.735,1269,12),('Ikeda',130.565,31.235,66,11),('Kutcharo',142.33,45.14,0,48),('Tofutsu',144.4,43.93,0,9),('Kuttara',141.183,42.5,258,5),('Yamanaka',138.87,35.417,981,7),('Kawaguchi',138.75,35.517,831,6),('Motosu',138.585,35.463,900,5),('Sai',138.685,35.498,900,2),('Ashi',139.0,35.21,725,7),('Hibara',140.05,37.69,819,11),('Inba',140.25,35.78,0,9),('Jusan',140.37,41.03,0,18),('Nojiri',138.222,36.825,654,4.5),('Onuma',140.68,41.985,129,5),('Shinsei',0,0,0,0)][:-1]
P=[wkb.loads(b) for b in pickle.load(open('coast/land.pkl','rb'))]
P=[P[i] for i in shapely.STRtree(P).query(JP,predicate='intersects')]; tr=shapely.STRtree(P)
z=10;T=2**z;out={}
def tile(x,y):
    a=cv2.imread(f'dem/{z}/{x}/{y}.png')
    if a is None: return np.full((256,256),np.nan,np.float32)
    a=a.astype(np.float32);return a[...,2]*256+a[...,1]+a[...,0]/256-32768
for n,lo,la,el,ar in L:
    pt=shapely.Point(lo,la);onland=len(tr.query(pt,predicate='within'))>0
    cx,cy=mx(lo)*T,my(la)*T;x0,y0=int(cx)-1,int(cy)-1
    M=np.vstack([np.hstack([tile(x0+i,y0+j) for i in range(3)]) for j in range(3)])
    px,py=int((cx-x0)*256),int((cy-y0)*256)
    if n in('Kussharo','Kutcharo','Chuzenji','Hibara','Kitaura','Hamana','Tofutsu','Inba'):
        W=M[py-70:py+71,px-70:px+71];sd=ndi.generic_filter(W,np.std,size=5);dd=np.hypot(*np.mgrid[-70:71,-70:71])
        cost=sd*3+np.abs(W-el)*(0.5 if el>0 else 0.0)+np.where(W>el+4,50,0)+dd*0.03
        k=np.unravel_index(np.nanargmin(cost),cost.shape);py,px=py-70+k[0],px-70+k[1]
    s=np.median(M[py-2:py+3,px-2:px+3])
    A=(156543.03/2**z*math.cos(math.radians(la)))**2/1e6
    best=None
    for tol in (0.6,1.5,3,6,9):
        lo_=-99 if el<=0 else s-tol
        hi=(-0.5 if el<=0 and tol<2 else (0.3 if el<=0 else s+tol))
        m=(M>=lo_)&(M<=hi)&(np.hypot(*np.ogrid[-py:M.shape[0]-py,-px:M.shape[1]-px])*A**.5<max(6,2.6*(ar/3.14)**.5))
        m=ndi.binary_opening(m,iterations=1) if ar>8 else m
        lab,k=ndi.label(m);l=lab[py,px]
        if l==0:
            ys,xs=np.where(lab[py-6:py+7,px-6:px+7]>0)
            if len(ys)==0: continue
            l=lab[py-6+ys[0],px-6+xs[0]]
        c=(lab==l);a=c.sum()*A
        if best is None or abs(math.log(a/ar))<abs(math.log(best[0]/ar)): best=(a,tol,c)
    if best is None: print(n,'sem',s,onland);continue
    a,tol,c=best;print(f'{n:12s} onland={onland} seed={s:.1f} tol={tol} area={a:.0f}/{ar}')
    if not onland or not 0.55<a/ar<1.7: continue
    c=ndi.binary_closing(np.pad(c,4),iterations=2)[4:-4,4:-4] if ar>8 else c
    F=cv2.GaussianBlur(cv2.resize(c.astype(np.float32),None,fx=2,fy=2,interpolation=cv2.INTER_LINEAR),(0,0),1.3)
    polys=[]
    cs=measure.find_contours(np.pad(F,1),0.5)
    rings=[]
    for q in cs:
        xs=((q[:,1]-1+.5)/2/256+x0)/T;ys=((q[:,0]-1+.5)/2/256+y0)/T
        r=shapely.Polygon(np.c_[lon(xs),lat(ys)]).buffer(0)
        if r.area*1e4>0.3: rings.append(r)
    rings.sort(key=lambda r:-r.area)
    g=rings[0]
    for r in rings[1:]:
        if g.contains(r.representative_point()): g=g.difference(r)
    out[n]=g.simplify(0.0004)
pickle.dump(out,open('grid/lakes.pkl','wb'));print(len(out))
