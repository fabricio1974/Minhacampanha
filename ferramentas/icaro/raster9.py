exec(open('raster_tiles.py').read().split("z,x0,y0,w,h=loadm('asia')")[0])
import gc
pq={'h':{},'d':{}}
# z9 em blocos por tile
z,x0,y0,w,h=loadm('jp');D=np.load('grid/jp_dem.npy',mmap_mode='r');M=np.load('grid/jp_land.npy',mmap_mode='r')
jp9=pickle.load(open('tiles_jp_9.pkl','rb'));P=8;by=[0,0]
def win(a,X,Y,p,fill=0):
    H,W=a.shape;o=np.full((256+2*p,256+2*p),fill,np.float32);ys,xs=max(0,Y-p),max(0,X-p);ye,xe=min(H,Y+256+p),min(W,X+256+p)
    o[ys-Y+p:ye-Y+p,xs-X+p:xe-X+p]=a[ys:ye,xs:xe];return o
def demenc(H,step):
    v=np.round(H/step).astype(np.int32)*step
    return np.dstack([np.zeros(v.shape,np.uint8),(v&255).astype(np.uint8),(v>>8).astype(np.uint8)])
l9=[]
for tx,ty in jp9:
    X,Y=(tx-x0)*256,(ty-y0)*256;d=win(D,X,Y,P);m=win(M,X,Y,P)
    if not m.any(): continue
    d=np.where(m>0,np.maximum(d,0),0).astype(np.float32);lt=lat((ty+.5)/2**9);res=156543.03/2**9*math.cos(math.radians(lt))
    s=shade(d,res,KX[9],0.9)[P-B:-(P-B),P-B:-(P-B)];p=f'{OUT}/h/9/{tx}_{ty}.webp';save(p,s,62);by[0]+=os.path.getsize(p)
    p=f'{OUT}/d/9/{tx}_{ty}.webp';save(p,demenc(d[P-B:-(P-B),P-B:-(P-B)],2),101);by[1]+=os.path.getsize(p);l9.append([tx,ty])
print(9,len(l9),by)
pq['h'][9]=l9;pq['d'][9]=l9
# z10 so relevo
jp10=pickle.load(open('tiles_jp_10.pkl','rb'));l=[];b=0
from functools import lru_cache
@lru_cache(64)
def png(x,y):
    a=cv2.imread(f'dem/10/{x}/{y}.png')
    if a is None: return np.zeros((256,256),np.float32)
    a=a.astype(np.float32);return a[...,2]*256+a[...,1]+a[...,0]/256-32768
for tx,ty in jp10:
    G=np.zeros((256+2*P,256+2*P),np.float32)
    big=np.vstack([np.hstack([png(tx+i,ty+j) for i in(-1,0,1)]) for j in(-1,0,1)])[256-P:512+P,256-P:512+P]
    X,Y=(tx/2-x0)*256,(ty/2-y0)*256
    m=win(M,int(X)-64,int(Y)-64,0);m=cv2.resize(m[64-P//2:64+128+P//2,64-P//2:64+128+P//2],(256+2*P,)*2,interpolation=cv2.INTER_LINEAR)
    if not (m>.3).any(): continue
    d=np.where(m>.3,np.maximum(big,0),0).astype(np.float32);lt=lat((ty+.5)/2**10);res=156543.03/2**10*math.cos(math.radians(lt))
    s=shade(d,res,KX[10],1.0)[P-B:-(P-B),P-B:-(P-B)];p=f'{OUT}/h/10/{tx}_{ty}.webp';save(p,s,60);b+=os.path.getsize(p);l.append([tx,ty])
print(10,len(l),b);pq['h'][10]=l
pickle.dump(pq,open('grid/idx9.pkl','wb'))
