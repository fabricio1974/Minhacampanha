from common import *
import mercantile
P=[wkb.loads(b) for b in pickle.load(open('coast/land.pkl','rb'))]
t=shapely.STRtree(P)
idx=t.query(JP,predicate='intersects'); jp=[P[i] for i in idx]
print('ilhas JP',len(jp), 'maior', max(p.area for p in jp))
tj=shapely.STRtree(jp)
for z in (9,10):
    out=[]
    for m in mercantile.tiles(122.5,23.6,149.4,45.9,z):
        b=mercantile.bounds(m); bx=shapely.box(*b)
        if bx.intersects(JP) and len(tj.query(bx,predicate='intersects')): out.append((m.x,m.y))
    print(z,len(out)); pickle.dump(out,open(f'tiles_jp_{z}.pkl','wb'))
