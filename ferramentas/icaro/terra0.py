# junta a costa (faixas de 1 grau) num só conjunto de polígonos
import pyarrow.parquet as pq,pickle,shapely,numpy as np,time
from shapely import wkb
t=time.time();T=pq.read_table('ov/costa.parquet',columns=['class','geometry']).to_pylist()
G=[wkb.loads(r['geometry']) for r in T if r['class']=='land']
# as faixas se tocam em graus inteiros: engorda de leve só o que encosta na emenda
def e(g):
    a=shapely.get_coordinates(g);r=np.abs(a-np.round(a))<1e-7
    return g.buffer(2e-7,join_style='mitre') if r.any() else g
U=shapely.union_all([e(g if g.is_valid else g.buffer(0)) for g in G]);P=[p for p in U.geoms if p.area>0];P.sort(key=lambda p:-p.area)
pickle.dump([p.wkb for p in P],open('coast/land.pkl','wb'));print(len(G),len(P),[round(p.area,2) for p in P[:8]],round(time.time()-t))
