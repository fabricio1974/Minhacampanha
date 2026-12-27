from common import *
import cv2,os,sys,time,json
OUT='/home/claude/minhacampanha/data';t0=time.time()
def loadm(name): return pickle.load(open(f'grid/{name}_meta.pkl','rb'))
KX={3:13,4:11,5:8.5,6:6,7:4.2,8:3.0,9:2.3,10:1.8}
def shade(H,res,k,sig):
    H=cv2.GaussianBlur(H,(0,0),sig)
    gy,gx=np.gradient(H);gx=gx/res*k;gy=gy/res*k
    n=1/np.sqrt(1+gx*gx+gy*gy)
    out=0
    for az,wt in((315,.62),(355,.22),(275,.16)):
        a=math.radians(az);alt=math.radians(42);lx,ly,lz=math.sin(a)*math.cos(alt),-math.cos(a)*math.cos(alt),math.sin(alt)
        out=out+wt*((-gx*lx-gy*ly+lz)*n-lz)
    sl=1-n
    v=np.clip(out*1.15-0.22*sl,-1,1)
    return np.clip(128+127*v,0,255).astype(np.uint8)
def save(p,a,q):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    cv2.imwrite(p,a,[cv2.IMWRITE_WEBP_QUALITY,q])
idx={'h':{},'d':{},'e':{}};B=2
z,x0,y0,w,h=loadm('asia')
D=np.load('grid/asia_dem.npy');M=np.load('grid/asia_land.npy')
# profundidade do mar
dp=cv2.resize(np.where(M>0,0,np.clip(-D,0,9000)).astype(np.float32),(w//8,h//8),interpolation=cv2.INTER_AREA);dp=cv2.GaussianBlur(dp,(0,0),1.6)
save(f'{OUT}/mar.webp',np.clip(np.sqrt(dp/9000)*255,0,255).astype(np.uint8),70)
json.dump(dict(z=z,x0=x0,y0=y0,w=w//256,h=h//256),open(f'{OUT}/mar.json','w'))
D=np.where(M>0,np.maximum(D,0.),0).astype(np.float32)
E=np.load('grid/eco.npy')
def cut(kind,z,a,x0,y0,q,need,only=None,quantdem=False):
    H,W=a.shape[:2];pad=cv2.copyMakeBorder(a,B,B,B,B,cv2.BORDER_REPLICATE);n=0;by=0;lst=[]
    for ty in range(H//256):
        for tx in range(W//256):
            if only is not None and (x0+tx,y0+ty) not in only: continue
            if not need[ty*256:(ty+1)*256,tx*256:(tx+1)*256].any(): continue
            t=pad[ty*256:(ty+1)*256+2*B,tx*256:(tx+1)*256+2*B]
            p=f'{OUT}/{kind}/{z}/{x0+tx}_{y0+ty}.webp';save(p,t,q);by+=os.path.getsize(p);n+=1;lst.append([x0+tx,y0+ty])
    idx[kind].setdefault(z,[]).extend(lst);print(kind,z,n,by//1024,'KB',round(time.time()-t0),flush=True)
def demenc(H,step):
    v=np.round(H/step).astype(np.int32)*step
    return np.dstack([np.zeros(v.shape,np.uint8),(v&255).astype(np.uint8),(v>>8).astype(np.uint8)])
def level(D,M,E,z,x0,y0,only=None):
    lt=lat(((np.arange(D.shape[0])+.5)/256+y0)/2**z);res=(156543.03/2**z*np.cos(np.radians(lt)))[:,None]
    need=cv2.dilate(M,np.ones((9,9),np.uint8))>0
    cut('h',z,shade(D,res,KX[z],0.9),x0,y0,58,need,only)
    cut('d',z,demenc(D,1 if z<=6 else 2),x0,y0,101,need,only)
    if E is not None: cut('e',z,E,x0,y0,101,need,only)
def aligned(a,x0,y0):
    # alinhar para origem par e reduzir 2x
    px,py=(x0%2)*256,(y0%2)*256
    H,W=a.shape[:2];qx=(-(W+px))%512;qy=(-(H+py))%512
    a=cv2.copyMakeBorder(a,py,qy,px,qx,cv2.BORDER_CONSTANT,value=0)
    return a
def eq(E): 
    E=E.copy();E[...,0]=(E[...,0]//12)*12;E[...,2]=(E[...,2]//16)*16;return E
cz,cx,cy=z,x0,y0
jp9=set(pickle.load(open('tiles_jp_9.pkl','rb')))
while cz>=3:
    level(D,M,None,cz,cx,cy)
    D,M,E=aligned(D,cx,cy),aligned(M,cx,cy),aligned(E,cx,cy)
    Mf=M.astype(np.float32);S=(D.shape[1]//2,D.shape[0]//2)
    D=cv2.resize(D,S,interpolation=cv2.INTER_AREA);ty=E[::2,::2,1].copy();E=cv2.resize(E,S,interpolation=cv2.INTER_AREA);E[...,1]=ty
    M=(cv2.resize(Mf,S,interpolation=cv2.INTER_AREA)>0.4).astype(np.uint8);cx//=2;cy//=2;cz-=1
