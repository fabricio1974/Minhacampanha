# desenha a costa numa caixa: ver.py arq saida lon0 lat0 lon1 lat1 ...
import sys,pickle,shapely,numpy as np,math
from shapely import wkb
from PIL import Image,ImageDraw
P=[wkb.loads(b) for b in pickle.load(open(sys.argv[1],'rb'))];tr=shapely.STRtree(P);n=(len(sys.argv)-3)//4;S=640;im=Image.new('RGB',(S*min(n,3),S*((n+2)//3)),(130,160,170));d=ImageDraw.Draw(im)
for k in range(n):
    b=list(map(float,sys.argv[3+4*k:7+4*k]));ox,oy=(k%3)*S,k//3*S;c=math.cos(math.radians((b[1]+b[3])/2));e=S/max((b[2]-b[0])*c,b[3]-b[1])
    f=lambda a:[(ox+(x-b[0])*c*e,oy+S-(y-b[1])*e) for x,y in a]
    d.rectangle((ox,oy,ox+S,oy+S),fill=(130,160,170))
    for i in tr.query(shapely.box(*b)):
        g=shapely.clip_by_rect(P[i],*b)
        for q in getattr(g,'geoms',[g]):
            if q.geom_type!='Polygon' or q.is_empty: continue
            d.polygon(f(q.exterior.coords),fill=(225,205,160),outline=(60,30,10))
            for r in q.interiors:d.polygon(f(r.coords),fill=(130,160,170),outline=(60,30,10))
    d.rectangle((ox,oy,ox+S-1,oy+S-1),outline=(0,0,0))
im.save(sys.argv[2])
