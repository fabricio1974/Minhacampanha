# quanto de cada célula z8 é mata de verdade (polígonos de floresta do OpenStreetMap, via Overture)
from common import *
import cv2,pyarrow.parquet as pq,pyarrow.compute as pc,pyarrow as pa
z,x0,y0,w,h=pickle.load(open('grid/asia_meta.pkl','rb'));T=2**z;K=2
f=pq.ParquetFile('ov/land.parquet');A=np.zeros((h*K,w*K),np.uint8);n=0;C=pa.array(['wood','forest'])
for g in range(f.num_row_groups):
    t=f.read_row_group(g,columns=['class','geometry']);t=t.filter(pc.is_in(t['class'],C))
    if not len(t): continue
    G=shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False));G=shapely.get_parts(G);G=G[(shapely.get_type_id(G)==3)&(shapely.area(G)>2e-7)]
    L=[]
    for p in G:
        for r in [p.exterior,*p.interiors][:40]:
            c=np.asarray(r.coords);L.append((np.c_[(mx(c[:,0])*T-x0)*256*K,(my(c[:,1])*T-y0)*256*K]*16-8).round().astype(np.int32))
    for l in L[:]: cv2.fillPoly(A,[l],1,shift=4)
    n+=len(G)
F=cv2.resize(A.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA);np.save('grid/mata.npy',F);print(n,F.mean())
