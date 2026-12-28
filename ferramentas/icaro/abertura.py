# desenho da tela de abertura: Peloponeso, Kythira, Cícladas e Creta num traço só
from common import *
from shapely.ops import unary_union
P=[wkb.loads(b) for b in pickle.load(open('grid/land_jp.pkl','rb'))]
A=shapely.box(20.6,34.6,26.4,38.45);X0,X1=20.95,26.45;k=860/(float(mx(X1))-float(mx(X0)));Y0=float(my(38.32))
f=lambda c:np.c_[700+(mx(c[:,0])-mx(X0))*k,600+(my(c[:,1])-Y0)*k]
pel=shapely.Polygon([(20.9,38.05),(21.5,38.255),(21.78,38.32),(22.2,38.27),(22.7,38.12),(22.93,37.965),(23.0,37.925),(23.05,37.85),(23.25,37.75),(23.6,37.5),(23.7,36.9),(23.35,36.0),(21.4,36.5),(20.95,37.5)])
O=[]
def poe(g,fecha=True,tol=1.5,mn=60):
    for q in getattr(g,'geoms',[g]):
        c=f(np.array(q.exterior.coords if fecha else q.coords));s=shapely.Polygon(c) if fecha else shapely.LineString(c)
        if fecha and s.area<mn: continue
        s=s.simplify(tol);r=np.round(np.array(s.exterior.coords if fecha else s.coords)).astype(int);d=[r[0]]
        for p in r[1:]:
            if (p!=d[-1]).any(): d.append(p)
        if fecha and len(d)<5: continue
        O.append((len(d),'M%d %d'%tuple(d[0])+'l'+' '.join('%d %d'%tuple(b-a) for a,b in zip(d[:-1],d[1:]))+('z' if fecha else '')))
for g in P:
    if not g.intersects(A): continue
    b=g.bounds
    i=g.intersection(pel)
    if not i.is_empty and b[2]-b[0]>2.6 and b[3]>37: poe(i);continue
    if b[2]-b[0]<3.2 and b[3]<38.0 and b[1]>34.5 and b[0]>21.0 and b[2]<26.42: poe(g)
d=''.join(x[1] for x in O);print(len(O),len(d))
open('/home/user/mc/mundos/icaro/abertura.svg','w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="700 460 860 960" aria-hidden="true"><path class="terra" d="%s"/></svg>\n'%d)
import cv2;I=np.full((960,860,3),255,np.uint8)
import re
for s in re.findall(r'M(\d+) (\d+)l([^Mz]*)(z?)',d):
    v=np.array(s[2].split(),int) if ' -' not in s[2] or 1 else 0;v=v.reshape(-1,2);q=np.cumsum(np.r_[[[int(s[0]),int(s[1])]],v],0)-[700,460];cv2.polylines(I,[q.astype(np.int32)],bool(s[3]),(60,50,40),2,cv2.LINE_AA)
cv2.imwrite('abertura.png',I)
