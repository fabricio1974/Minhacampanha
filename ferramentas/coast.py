# costa "3000 anos depois": sem portos, aterros e ilhas artificiais
from common import *
from shapely.ops import unary_union
import time
t=time.time()
P=[wkb.loads(b) for b in pickle.load(open('coast/land.pkl','rb'))]
tr=shapely.STRtree(P); ij=set(tr.query(JP,predicate='intersects').tolist())
jp=[P[i] for i in ij if P[i].representative_point().within(JP)]; fo=[P[i] for i in range(len(P)) if i not in ij or not P[i].representative_point().within(JP)]
kx=math.cos(math.radians(36));km=1/111.0
def scale(g,f): return shapely.transform(g,lambda a:np.c_[a[:,0]*f,a[:,1]])
def op(g,d): return g.buffer(-d,quad_segs=3).buffer(d,quad_segs=3)
def cl(g,d): return g.buffer(d,quad_segs=3).buffer(-d,quad_segs=3)
jp=[scale(p,kx).simplify(6/111000) for p in jp]
jp=[p if p.is_valid else p.buffer(0) for p in jp]
def pt(lo,la,r): return shapely.Point(lo*kx,la).buffer(r*km)
art=[(135.24,34.432,3.2),(135.225,34.633,1.9),(135.215,34.668,1.9),(135.27,34.69,2.0),(136.808,34.86,3.0),(131.035,33.845,2.6),(135.39,34.655,2.0),(135.41,34.64,1.6),(139.80,35.60,2.6),(139.83,35.625,2.2),(139.78,35.55,3.6)]
A=unary_union([pt(*a) for a in art])
bays=unary_union([pt(139.85,35.52,34),pt(135.33,34.62,26),pt(136.85,34.98,24),pt(130.85,33.92,20),pt(133.75,34.45,16),pt(132.45,34.33,10),pt(134.0,34.35,8),pt(131.65,33.25,9),pt(132.6,34.25,8),pt(141.45,42.6,10),pt(140.7,35.92,9),pt(137.2,34.73,9),pt(131.6,33.95,10),pt(133.1,33.95,10),pt(133.42,34.45,9),pt(133.15,34.36,7),pt(140.05,35.55,12),pt(136.62,34.95,9)])
# zonas de porto: trechos retos longos na costa (cais, quebra-mares, aterros)
mids=[]
for p in jp:
    if p.area/km**2<.05: continue
    for r in [p.exterior]:
        c=np.array(r.simplify(14/111000).coords);d=np.hypot(*np.diff(c,axis=0).T)/km*1000
        v=np.diff(c,axis=0);n=len(v)
        cs=np.abs((v[:-1]*v[1:]).sum(1)/(np.hypot(*v[:-1].T)*np.hypot(*v[1:].T)+1e-12))   # canto reto
        reto=np.r_[cs<.26,False]&(d>70)&(np.r_[d[1:],0]>70)
        for i in np.flatnonzero(reto): mids.append(c[i+1])
        for i in np.flatnonzero(d>650): mids.append((c[i]+c[i+1])/2)
mids=np.array(mids);print('trechos retos',len(mids),time.time()-t,flush=True)
g=np.unique(np.round(mids/(.5*km)).astype(int),axis=0)*(.5*km)
Zp=unary_union(shapely.buffer(shapely.points(g),.95*km,quad_segs=2));shapely.prepare(Zp);print('zona',Zp.area/km**2,'km2',time.time()-t,flush=True)
Zs=shapely.STRtree([z for z in Zp.geoms]);zg=list(Zp.geoms)
big=[p for p in jp if p.area/km**2>0.25]; small=[p for p in jp if 0.02<p.area/km**2<=0.25]
rng=np.random.default_rng(9)
def field(seed,wl):
    r=np.random.default_rng(seed);a=r.uniform(0,2*np.pi,(10,));f=2*np.pi/(wl*r.uniform(.7,1.4,10));p=r.uniform(0,6.28,10)
    return lambda x,y:sum(np.sin((x*np.cos(q)+y*np.sin(q))*k+s) for q,k,s in zip(a,f,p))/np.sqrt(5)
F=[(field(1,1.5*km),field(2,1.5*km),.055*km),(field(3,.6*km),field(4,.6*km),.030*km)]
def rough(g):
    def f(a):
        x,y=a[:,0],a[:,1];return np.c_[x+sum(u(x,y)*k for u,_,k in F),y+sum(v(x,y)*k for _,v,k in F)]
    o=shapely.transform(shapely.segmentize(g,.09*km),f);return o if o.is_valid else o.buffer(0)
res=[]
for p in big:
    q=cl(op(p,0.06*km),0.05*km)
    if q.is_empty: continue
    zs=[zg[i] for i in Zs.query(q,predicate='intersects')]
    if q.intersects(bays): zs.append(bays)
    if zs:
        out=[];Z=unary_union(zs);
        for z in getattr(Z,'geoms',[Z]):
            r=.75*km if z.intersects(bays) else .33*km
            inn=q.intersection(z.buffer(1.1*km));o=rough(cl(op(inn,r),r*.8).buffer(.0002));out.append(o.intersection(z))
        q=unary_union([q.difference(Z)]+out).buffer(.00035).buffer(-.00035)
    if q.intersects(A): q=op(q.difference(A),0.3*km) if q.area/km**2<40 else unary_union([q.difference(A.buffer(2*km)),rough(op(q.difference(A),.4*km)).intersection(A.buffer(2*km))]).buffer(.0003).buffer(-.0003)
    # ilhotas que sobraram perto de portos
    ps=[g for g in getattr(q,'geoms',[q]) if g.area/km**2>(3.0 if g.intersects(bays) else 1.2 if g.intersects(Zp) else .06)]
    res+=ps
print('grandes',time.time()-t,flush=True)
for p in small:
    if p.intersects(bays) or p.intersects(Zp): continue
    res.append(op(p,0.02*km))
u=unary_union([r for r in res if not r.is_empty]);u=scale(u,1/kx)
polys=[shapely.Polygon(p.exterior,[h for h in p.interiors if shapely.Polygon(h).area*111**2*kx>1.0]) for p in getattr(u,'geoms',[u]) if p.area>0]
polys.sort(key=lambda p:-p.area);print(len(polys),[round(p.area*111**2*kx) for p in polys[:8]],sum(len(p.exterior.coords) for p in polys))
pickle.dump([p.wkb for p in polys],open('grid/land_jp.pkl','wb'))
fo2=[p for p in fo if p.area*111**2>0.6];pickle.dump([p.wkb for p in fo2],open('grid/land_fo.pkl','wb'));print(time.time()-t)
