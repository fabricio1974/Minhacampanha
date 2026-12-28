# relevo do 3D: z10 (123 m por celula) com os vales escavados ao longo dos rios desenhados
from common import *
import cv2,os,ctypes,time,sys
from scipy import ndimage as ndi
t0=time.time();OUT='/home/user/mc/mundos/icaro/data';Z=10
L=pickle.load(open('tiles_jp_10.pkl','rb'));xs=[a for a,_ in L];ys=[b for _,b in L];x0,y0=min(xs)-1,min(ys)-1;nx,ny=max(xs)-x0+2,max(ys)-y0+2;W,Hh=nx*256,ny*256;print(W,Hh)
H=np.zeros((Hh,W),np.float32);need=set()
for a,b in L:
    for i in(-1,0,1):
        for j in(-1,0,1): need.add((a+i,b+j))
for a,b in need:
    im=cv2.imread(f'dem/10/{a}/{b}.png')
    if im is None: continue
    im=im.astype(np.float32);H[(b-y0)*256:(b-y0+1)*256,(a-x0)*256:(a-x0+1)*256]=im[...,2]*256+im[...,1]+im[...,0]/256-32768
T=2**Z;px=lambda c:np.c_[(c[:,0]*T-x0)*256,(c[:,1]*T-y0)*256];ll=lambda c:px(np.c_[mx(c[:,0]),my(c[:,1])])
M=np.zeros((Hh,W),np.uint8)
def fill(A,g,v):
    for p in getattr(g,'geoms',[g]):
        if p.geom_type!='Polygon' or p.is_empty: continue
        cv2.fillPoly(A,[np.round((ll(np.array(r.coords))-.5)*16).astype(np.int32) for r in[p.exterior,*p.interiors]],int(v),shift=4)
for b in pickle.load(open('grid/land_jp.pkl','rb')): fill(M,wkb.loads(b),1)
np.maximum(H,.5,out=H);H[M==0]=0
# aterros e predios: alisa as planicies
N=np.memmap('grid/_tmp.dat',np.float32,'w+',shape=H.shape);K5=np.ones((5,5),np.uint8)
for y in range(0,Hh,1024):
    a_,b_=max(0,y-12),min(Hh,y+1024+12);h=H[a_:b_];sm=cv2.GaussianBlur(h,(0,0),1.6);rel=cv2.dilate(h,K5)-cv2.erode(h,K5);k=np.clip(1-(rel-12)/40,0,1);N[y:y+1024]=(h*(1-k)+sm*k)[y-a_:y-a_+min(1024,Hh-y)]
for y in range(0,Hh,1024): H[y:y+1024]=N[y:y+1024];H[y:y+1024][M[y:y+1024]==0]=0
print('relevo',round(time.time()-t0),flush=True)
lib=ctypes.CDLL('./carve.so');P=ctypes.c_void_p;ptr=lambda a:a.ctypes.data_as(P)
cel=40075016/(T*256)*math.cos(math.radians(36.5));print('celula',cel)
lk=pickle.load(open('grid/lakes.pkl','rb'))
for n,g in lk.items():
    if not JP.contains(g.centroid): continue
    b=ll(np.array([[g.bounds[0],g.bounds[3]],[g.bounds[2],g.bounds[1]]])).astype(int);a0,b0,a1,b1=max(0,b[0,0]-3),max(0,b[0,1]-3),b[1,0]+4,b[1,1]+4
    A=np.zeros((Hh if False else b1-b0,a1-a0),np.uint8)
    for p in getattr(g,'geoms',[g]): cv2.fillPoly(A,[np.round((ll(np.array(r.coords))-.5-[a0,b0])*16).astype(np.int32) for r in[p.exterior,*p.interiors]],1,shift=4)
    S=H[b0:b1,a0:a1]
    if A.any(): S[A>0]=max(.5,np.percentile(S[A>0],30))
G=pickle.load(open('grid/r1.pkl','rb'));S0=N;S0[:]=H;leito={};tot=0
for q,w,foz in G:
    c=px(q);
    if c[:,0].max()<0 or c[:,1].max()<0 or c[:,0].min()>=W or c[:,1].min()>=Hh: continue
    x=np.ascontiguousarray(c[:,0]);y=np.ascontiguousarray(c[:,1]);n=len(x);m=np.empty(n,np.float32);lib.minjan(ptr(S0),W,Hh,n,ptr(x),ptr(y),2,ptr(m))
    m=ndi.gaussian_filter1d(m,2.5,mode='nearest');E=0.
    if not foz:
        i,j=int(x[-1]),int(y[-1]);v=[leito[(i+a,j+b)] for a in(-1,0,1) for b in(-1,0,1) if(i+a,j+b) in leito];E=min(v) if v else 0.
    bed=np.maximum(np.minimum.accumulate(m),E);bed=ndi.gaussian_filter1d(bed,2.0,mode='nearest').astype(np.float32);bed=np.maximum(bed-np.clip(1.2+1.1*w,0,7),0.).astype(np.float32)
    hw=np.maximum(w*31*.5*1.05,58).astype(np.float32);lib.carve(ptr(H),W,Hh,n,ptr(x),ptr(y),ptr(bed),ptr(hw),ctypes.c_float(cel),ctypes.c_float(.50),8)
    for a,b,e in zip(x.astype(int),y.astype(int),bed):
        o=leito.get((a,b));leito[(a,b)]=e if o is None else min(o,e)
    tot+=n
del S0,N,leito;os.remove('grid/_tmp.dat')
print('rios',len(G),tot,round(time.time()-t0),flush=True)
for y in range(0,Hh,1024):
    h=H[y:y+1024];h[(M[y:y+1024]>0)&(h<.5)]=.5
pickle.dump((x0,y0,W,Hh),open('grid/vales_meta.pkl','wb'))
def enc(h):
    v=np.round(h).astype(np.int32);return np.dstack([np.zeros(v.shape,np.uint8),(v&255).astype(np.uint8),(v>>8).astype(np.uint8)])
def grava(z,a,b,t):
    p=f'{OUT}/d/{z}/{a}_{b}.webp';os.makedirs(os.path.dirname(p),exist_ok=True);cv2.imwrite(p,enc(t),[cv2.IMWRITE_WEBP_QUALITY,101]);return os.path.getsize(p)
by=n=0
for a,b in L:
    X,Y=(a-x0)*256,(b-y0)*256
    if not M[Y:Y+256,X:X+256].any(): continue
    by+=grava(10,a,b,H[Y-2:Y+258,X-2:X+258]);n+=1
print('d10',n,by//1024,'KB',flush=True)
# z9 por media, na origem par
ox,oy=x0%2,y0%2;A=H[(256 if oy else 0):,(256 if ox else 0):];A=A[:A.shape[0]//2*2,:A.shape[1]//2*2];D9=cv2.resize(A,(A.shape[1]//2,A.shape[0]//2),interpolation=cv2.INTER_AREA);X9,Y9=(x0+ox)//2,(y0+oy)//2;by=n=0
for f in os.listdir(f'{OUT}/d/9'):
    a,b=map(int,f[:-5].split('_'));X,Y=(a-X9)*256,(b-Y9)*256
    if X<2 or Y<2 or X+258>D9.shape[1] or Y+258>D9.shape[0]: print('fora',a,b);continue
    by+=grava(9,a,b,D9[Y-2:Y+258,X-2:X+258]);n+=1
print('d9',n,by//1024,'KB',round(time.time()-t0))
