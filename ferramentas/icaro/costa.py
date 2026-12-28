# costa sem portos, quebra-mares e aterros modernos. Grécia e Egito (detalhe) em land_jp; o resto do Mediterrâneo em land_fo
from common import *
from shapely.ops import unary_union
import time,shapely.affinity
t=time.time();kx=math.cos(math.radians(36));km=1/111.0
P=[wkb.loads(b) for b in pickle.load(open('coast/land.pkl','rb'))]
P=[p for p in P if p.intersects(CAIXA)]
esc=lambda g,f:shapely.transform(g,lambda a:np.c_[a[:,0]*f,a[:,1]])
op=lambda g,d:g.buffer(-d,quad_segs=3).buffer(d,quad_segs=3)
cl=lambda g,d:g.buffer(d,quad_segs=3).buffer(-d,quad_segs=3)
pt=lambda lo,la,r:shapely.Point(lo*kx,la).buffer(r*km)
val=lambda g:g if g.is_valid else g.buffer(0)
def field(seed,wl):
    r=np.random.default_rng(seed);a=r.uniform(0,2*np.pi,10);f=2*np.pi/(wl*r.uniform(.7,1.4,10));p=r.uniform(0,6.28,10)
    return lambda x,y:sum(np.sin((x*np.cos(q)+y*np.sin(q))*k+s) for q,k,s in zip(a,f,p))/np.sqrt(5)
F=[(field(1,1.5*km),field(2,1.5*km),.05*km),(field(3,.6*km),field(4,.6*km),.028*km)]
def rough(g):
    def f(a): x,y=a[:,0],a[:,1];return np.c_[x+sum(u(x,y)*k for u,_,k in F),y+sum(v(x,y)*k for _,v,k in F)]
    return val(shapely.transform(shapely.segmentize(g,.09*km),f))
JPs=esc(JP,kx);big=unary_union([shapely.clip_by_rect(val(p),11.5,25.5,40.5,44) for p in P if p.area*111**2*.8>.004]);print('união',round(time.time()-t),flush=True)
S=esc(big,kx).simplify(5/111000);det=S.intersection(shapely.box(*[v*(kx if i%2==0 else 1) for i,v in enumerate((18.9,34.0,29.2,40.9))]).union(shapely.box(28.0*kx,29.8,33*kx,32.2)));det=[val(p) for p in det.geoms if p.geom_type=='Polygon']
print('detalhe',len(det),round(time.time()-t),flush=True)
# portos: onde há muitas quinas retas de trecho longo
mids=[]
for p in det:
    if p.area/km**2<.05: continue
    c=np.array(p.exterior.simplify(12/111000).coords);v=np.diff(c,axis=0);d=np.hypot(*v.T)/km*1000
    cs=np.abs((v[:-1]*v[1:]).sum(1)/(np.hypot(*v[:-1].T)*np.hypot(*v[1:].T)+1e-12))
    for i in np.flatnonzero((cs<.26)&(d[:-1]>70)&(d[1:]>70)): mids.append(c[i+1])
g=np.unique(np.round(np.array(mids)/(.5*km)).astype(int),axis=0)*(.5*km);print('quinas',len(g))
baias=unary_union([pt(23.60,37.95,9),pt(23.55,38.02,8),pt(21.72,38.25,5),pt(25.14,35.345,4),pt(24.05,35.49,4),pt(28.23,36.45,2.5),pt(24.02,35.515,1.2),pt(26.14,38.37,2),pt(29.85,31.17,7.5),pt(29.80,31.14,6),pt(30.06,31.31,4),pt(31.76,31.47,9),pt(32.3,31.28,14),pt(22.11,37.02,2.2),pt(23.0,37.93,4),pt(22.93,37.94,3),pt(27.15,38.43,8),pt(23.03,38.36,5),pt(20.27,39.5,3),pt(22.95,39.35,3)])
Z=unary_union([unary_union(shapely.buffer(shapely.points(g),.55*km,quad_segs=2)),baias]);zg=[z for z in Z.geoms];Zs=shapely.STRtree(zg);Zb=shapely.STRtree([baias]);shapely.prepare(baias)
res=[]
for p in det:
    a=p.area/km**2
    if a<=.25:
        if not p.intersects(baias): res.append(op(p,.012*km) if a>.03 else p)
        continue
    q=cl(op(p,.045*km),.03*km)
    if q.is_empty: continue
    I=Zs.query(q,predicate='intersects')
    if len(I):
        Zq=unary_union([zg[i] for i in I]);out=[]
        for z in getattr(Zq,'geoms',[Zq]):
            r=(.32 if z.intersects(baias) else .16)*km;inn=q.intersection(z.buffer(.9*km));out.append(rough(cl(op(inn,r),r*.8).buffer(.0002)).intersection(z))
        q=unary_union([q.difference(Zq)]+out).buffer(.0002).buffer(-.0002)
    res+=[g for g in getattr(q,'geoms',[q]) if g.area/km**2>(.9 if g.intersects(baias) else .02)]
u=unary_union([r for r in res if not r.is_empty])
def poli(*c): return shapely.Polygon([(x*kx,y) for x,y in c])
solto=lambda g:rough(g.buffer(.03*km).buffer(-.03*km))
# Alexandria, desenhada como na planta antiga: a península de Pharos entre o porto do leste, redondo, e o do oeste
agua=[poli((29.884,31.2105),(29.8836,31.205),(29.8875,31.2015),(29.8942,31.2003),(29.9005,31.2025),(29.904,31.206),(29.9055,31.2105),(29.901,31.222),(29.884,31.222)),poli((29.88,31.198),(29.8835,31.1935),(29.878,31.187),(29.87,31.181),(29.86,31.1715),(29.845,31.165),(29.83,31.162),(29.825,31.19),(29.85,31.205),(29.87,31.215))]
terra=[poli((29.8394,31.1806),(29.847,31.189),(29.858,31.1985),(29.869,31.2065),(29.8745,31.2095),(29.879,31.2105),(29.8795,31.214),(29.8862,31.2149),(29.8866,31.2122),(29.8838,31.209),(29.8838,31.205),(29.8875,31.2015),(29.8942,31.2003),(29.8942,31.19),(29.883,31.1935),(29.88,31.1985),(29.8759,31.199),(29.8647,31.1952),(29.8563,31.188),(29.8492,31.1812),(29.8425,31.1788)),poli((29.903,31.2055),(29.9052,31.2125),(29.9076,31.213),(29.91,31.2085),(29.91,31.203))]
u=u.difference(unary_union([solto(a) for a in agua])).union(unary_union([solto(a) for a in terra]))
u=u.union(poli((23.0370,36.6862),(23.0452,36.6880),(23.0452,36.6875),(23.0372,36.6856)).buffer(.004*km))       # Monemvasia, presa por um fio de terra
g=shapely.affinity.translate(shapely.affinity.rotate(shapely.affinity.scale(shapely.Point(0,0).buffer(1),.26*km,.085*km),14),22.5742*kx,36.7541);u=u.union(rough(g))       # a ilhota de Gythio, solta
print("manual",round(time.time()-t),flush=True)
D=unary_union([shapely.box(19.0*kx,34.2,29.0*kx,40.7),shapely.box(28.2*kx,29.95,32.8*kx,32.05)])
fora=S.difference(D);fora=unary_union([val(cl(op(val(p.simplify(45/111000)),.09*km),.09*km)) for p in getattr(fora,'geoms',[fora]) if p.area/km**2>.3])
print("fora",round(time.time()-t),flush=True)
u=unary_union([u.intersection(D.buffer(1e-4)),fora.union(S.intersection(D.exterior.buffer(.004)) if D.geom_type=='Polygon' else unary_union([S.intersection(d.exterior.buffer(.004)) for d in D.geoms]))]).buffer(1e-5).buffer(-1e-5)
print("junto",round(time.time()-t),flush=True)
u=u.union(cl(u.intersection(shapely.box(32.1*kx,29.85,32.75*kx,31.29)),1.2*km))      # o canal de Suez ainda não existe
u=esc(u,1/kx);polys=[shapely.Polygon(p.exterior,[h for h in p.interiors if shapely.Polygon(h).area*111**2*kx>1.0]) for p in getattr(u,'geoms',[u]) if p.area*111**2*kx>.006]
polys.sort(key=lambda p:-p.area);print(len(polys),[round(p.area*111**2*kx) for p in polys[:8]],sum(len(p.exterior.coords) for p in polys),round(time.time()-t))
pickle.dump([p.wkb for p in polys],open('grid/land_jp.pkl','wb'));pickle.dump([],open('grid/land_fo.pkl','wb'))
