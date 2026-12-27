# largura maxima do cone: a base desenhada tem de caber na terra
from common import *
P=[wkb.loads(b) for b in pickle.load(open('grid/land_jp.pkl','rb'))];T=shapely.STRtree(P);V=pickle.load(open('grid/volc.pkl','rb'));o=[]
for v in V:
    n,x,y=v[:3];b=1.0;w=80/40075/.81
    while w>.4/40075/.81:
        yb=y+.40*w;L=shapely.LineString([(float(lon(x-w*.52)),float(lat(yb))),(float(lon(x+w*.52)),float(lat(yb)))]);d=sum(P[i].intersection(L).length for i in T.query(L,predicate='intersects'))
        if d/L.length>.95: b=w;break
        w*=.93
    else: b=w
    if b>79/40075/.81: b=1.0
    o.append((*v[:5],b))
pickle.dump(o,open('grid/volc.pkl','wb'));print([(q[0],round(q[5]*40075*.81,1)) for q in o if q[5]<1][:40])
