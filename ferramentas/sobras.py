# sobras de porto vistas na revisao: apagadas por coordenada. Rodar depois de coast.py
from common import *
from shapely.ops import unary_union
kx=math.cos(math.radians(36));km=1/111.0
P=[wkb.loads(b) for b in pickle.load(open('grid/land_jp.pkl','rb'))]
esc=lambda g,f:shapely.transform(g,lambda a:np.c_[a[:,0]*f,a[:,1]])
APAGAR=[(140.0946,35.579,1.7),(136.8235,35.0375,1.75)];ALISAR=[(141.283,38.408,3.2)]
o=[];n=0
for p in P:
    q=p
    for lo,la,r in APAGAR:
        c=shapely.Point(lo,la)
        if q.distance(c)<.05 and q.area*111**2*kx<40: 
            if esc(q,kx).centroid.distance(shapely.Point(lo*kx,la))<r*km: q=None;n+=1;break
    if q is None: continue
    for lo,la,r in ALISAR:
        c=shapely.Point(lo*kx,la).buffer(r*km);s=esc(q,kx)
        if not s.intersects(c): continue
        i=s.intersection(c.buffer(3*km));i=i.buffer(.9*km).buffer(-1.8*km).buffer(.9*km);s=unary_union([s.difference(c),i.intersection(c)]).buffer(.0004).buffer(-.0004);q=esc(max(getattr(s,'geoms',[s]),key=lambda g:g.area),1/kx);n+=1
    o.append(q)
print('sobras',n,len(P),len(o));pickle.dump([p.wkb for p in o],open('grid/land_jp.pkl','wb'))
