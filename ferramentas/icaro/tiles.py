from common import *
import mercantile
P=[wkb.loads(b) for b in pickle.load(open('grid/land_jp.pkl','rb'))];t=shapely.STRtree(P)
for z in(9,10):
    o=[]
    for b in JP.geoms:
        for m in mercantile.tiles(*b.bounds,z):
            if len(t.query(shapely.box(*mercantile.bounds(m)),predicate='intersects')): o.append((m.x,m.y))
    o=sorted(set(o));print(z,len(o));pickle.dump(o,open(f'tiles_jp_{z}.pkl','wb'))
