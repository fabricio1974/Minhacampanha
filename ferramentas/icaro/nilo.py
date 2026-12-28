# os braços do Nilo de verdade (Overture), já na ordem da correnteza, com a largura que tinham
from common import *
import pyarrow.parquet as pq
from shapely.ops import linemerge,unary_union
T=pq.read_table('ov/agua.parquet',filters=[('class','=','river')]).to_pylist();R=[]
for r in T:
    g=wkb.loads(r['geometry']);n=(r['names'] or {}).get('primary') or '';b=g.bounds
    if 'Line' in g.geom_type and 28.3<b[0] and b[2]<33.6 and b[3]<32 and any(k in n for k in('النيل','Nil','فرع رشيد','فرع دمياط')): R.append((n,g))
import heapq
N={};
def nid(p): return (round(p[0],4),round(p[1],4))
for n,g in R:
    for l in getattr(g,'geoms',[g]):
        c=np.array(l.coords)[:,:2]
        # nós em todos os vértices: os trechos se tocam no meio um do outro
        for a,b in zip(c[:-1],c[1:]):
            a_,b_=nid(a),nid(b)
            if a_!=b_: d=math.dist(a_,b_);N.setdefault(a_,{})[b_]=d;N.setdefault(b_,{})[a_]=d
V=np.array(list(N))
# emenda os vãos curtos
from scipy.spatial import cKDTree
pontas=[p for p in N if len(N[p])==1];k=cKDTree(V)
for p in pontas:
    for j in k.query_ball_point(p,.02):
        q=tuple(V[j])
        if q!=p: d=math.dist(p,q);N[p].setdefault(q,d*3);N[q].setdefault(p,d*3)
def perto(x,y): return min(N,key=lambda p:(p[0]-x)**2+(p[1]-y)**2)
def caminho(a,b):
    D={a:0};A={};h=[(0,a)]
    while h:
        d,p=heapq.heappop(h)
        if p==b: break
        if d>D[p]: continue
        for q,w in N[p].items():
            if d+w<D.get(q,9e9): D[q]=d+w;A[q]=p;heapq.heappush(h,(d+w,q))
    o=[b]
    while o[-1]!=a: o.append(A[o[-1]])
    return np.array(o[::-1])
sul=perto(31.6,26.4);cairo=perto(31.13,30.17);ros=perto(30.37,31.47);dam=perto(31.845,31.53)
P=[wkb.loads(b) for b in pickle.load(open('grid/land_jp.pkl','rb'))];t=shapely.STRtree(P);emterra=lambda p:len(t.query(shapely.Point(p),predicate='within'))>0
O=[]
def linha(c,a):
    c=shapely.get_coordinates(shapely.segmentize(shapely.LineString(c).simplify(.0008),.004))
    d=c[-1]-c[-4];d/=np.hypot(*d);k=0
    while a>20000 and emterra(c[-1]) and k<30: c=np.r_[c,[c[-1]+d*.002]];k+=1
    O.append((np.c_[mx(c[:,0]),my(c[:,1])],np.full(len(c),a,np.float32)));print(len(c),c[0],c[-1])
m1=caminho(sul,ros);m2=caminho(cairo,dam)
linha(m1,400000.);linha(m2,300000.)
# o canal de água doce que sempre ligou o Nilo a Alexandria, e dois braços antigos do delta
def curva(pts,a):
    from scipy.interpolate import splprep,splev
    p=np.array(pts);tck,_=splprep(p.T,s=0,k=3);u=np.linspace(0,1,160);q=np.array(splev(u,tck)).T;r=np.random.default_rng(len(pts));n=np.sin(u[:,None]*40+r.uniform(0,6,2))*.006+np.sin(u[:,None]*95+r.uniform(0,6,2))*.003;n[0]=n[-1]=0;c=q+n;O.append((np.c_[mx(c[:,0]),my(c[:,1])],np.full(len(c),a,np.float32)))
r=lambda x,y:tuple(m1[np.argmin(np.hypot(m1[:,0]-x,m1[:,1]-y))]);d=lambda x,y:tuple(m2[np.argmin(np.hypot(m2[:,0]-x,m2[:,1]-y))])
curva([r(30.55,31.17),(30.40,31.16),(30.27,31.14),(30.16,31.17),(30.05,31.19),(29.96,31.185),(29.90,31.176),(29.872,31.176)],900.)
curva([d(31.18,30.45),(31.10,30.62),(31.02,30.80),(31.02,31.0),(31.05,31.2),(31.03,31.38),(30.98,31.46)],2600.)
curva([d(31.24,30.70),(31.45,30.80),(31.62,30.95),(31.78,31.08),(31.92,31.17),(32.03,31.235)],2600.)
curva([r(30.80,30.65),(30.68,30.80),(30.60,30.95),(30.52,31.05),(30.40,31.12),(30.30,31.215)],1400.)
pickle.dump(O,open('grid/nilo.pkl','wb'))
