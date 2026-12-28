# lagos naturais (Overture, sem represas) e os do delta como eram: o Mareotis desenhado inteiro, atrás de Alexandria
from common import *
import pyarrow.parquet as pq,re
from shapely.ops import unary_union
T=pq.read_table('ov/agua.parquet',filters=[('class','in',['lake','lagoon','water'])]).to_pylist();out={};k=0
fora=re.compile(r'(?i)مارينا|حوض|Ιχθυοτ|Τεχνητ|Baraj|Dam\b|Reservoir|المقاطي')
for r in T:
    n=(r['names'] or {}).get('primary') or '';g=wkb.loads(r['geometry'])
    if g.geom_type not in('Polygon','MultiPolygon') or fora.search(n): continue
    c=g.centroid
    if not CAIXA.contains(c): continue
    if not n and 28.3<c.x<33 and c.y<32: continue
    a=g.area*111**2*math.cos(math.radians(c.y));egito=28.3<c.x<33 and c.y<32
    if egito and (c.y<30.8 and not 32.2<c.x<32.7 and 'قارون' not in n or 29.3<c.x<30.1): continue
    if c.y<31 and not egito: continue
    if a<(3 if JP.contains(c) else 24): continue
    g=g.simplify(.0006).buffer(0);g=unary_union([shapely.Polygon(p.exterior,[h for h in p.interiors if shapely.Polygon(h).area*111**2>.8]) for p in getattr(g,'geoms',[g])]);g=g.buffer(.0016).buffer(-.0022).buffer(.0006)
    if g.is_empty: continue
    k+=1;out[f'{n or "lago"} {k}']=g
M=shapely.Polygon([(29.79,31.075),(29.835,31.115),(29.885,31.150),(29.935,31.158),(29.985,31.172),(30.04,31.155),(30.095,31.12),(30.12,31.06),(30.09,31.0),(30.03,30.965),(29.95,30.95),(29.87,30.955),(29.80,30.985),(29.74,30.97),(29.62,30.925),(29.50,30.88),(29.40,30.855),(29.345,30.86),(29.40,30.893),(29.50,30.927),(29.60,30.977),(29.69,31.02)]).buffer(.012).buffer(-.012)
rg=np.random.default_rng(4)
def treme(g,am=.0042):
    a=[(rg.uniform(0,6.28),6.28/(w*rg.uniform(.8,1.3)),rg.uniform(0,6.28)) for w in(.05,.05,.05,.02,.02,.02)]
    f=lambda c:np.c_[c[:,0]+am*sum(np.sin((c[:,0]*np.cos(q)+c[:,1]*np.sin(q))*k+s) for q,k,s in a)/2,c[:,1]+am*sum(np.sin((c[:,0]*np.sin(q)-c[:,1]*np.cos(q))*k+s) for q,k,s in a)/2]
    return shapely.transform(shapely.segmentize(g,.004),f).buffer(0)
def ilha(x,y,r,al):            # ilhota comprida e irregular, sem quina
    t=np.linspace(0,2*math.pi,90,endpoint=False);f=1+sum(a/k*np.sin(k*t+rg.uniform(0,6.28)) for k,a in((2,.30),(3,.34),(4,.24),(6,.22),(9,.18)));g=rg.uniform(-.7,.7)
    X=r*f*np.cos(t)*al;Y=r*f*np.sin(t)/al;return shapely.Polygon(np.c_[x+X*np.cos(g)-Y*np.sin(g),y+(X*np.sin(g)+Y*np.cos(g))*.86])
liso=lambda g,d=.0022:g.buffer(d).buffer(-2*d).buffer(d)
ilhas=unary_union([ilha(*q) for q in((29.915,31.055,.013,1.35),(29.985,31.088,.008,1.5),(30.03,31.03,.010,1.2),(29.855,31.028,.007,1.4),(29.945,31.012,.005,1.3))])
out['Mareotis']=liso(treme(M)).difference(ilhas)
I=shapely.Polygon([(30.105,31.24),(30.15,31.275),(30.21,31.292),(30.27,31.288),(30.31,31.262),(30.30,31.235),(30.25,31.222),(30.19,31.217),(30.135,31.222)]).buffer(.008)
out['Idku']=liso(treme(I,.003))
print(len(out),[k for k in out]);pickle.dump(out,open('grid/lakes.pkl','wb'))
