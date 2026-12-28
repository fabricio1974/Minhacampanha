import sys,ctypes,time
from common import *
import cv2
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
name=sys.argv[1]
z,x0,y0,w,h=pickle.load(open(f'grid/{name}_meta.pkl','rb'));T=2**z
D=np.load(f'grid/{name}_dem.npy');t=time.time()
polys=[wkb.loads(b) for b in pickle.load(open('grid/land_jp.pkl','rb'))]
if name=='asia': polys+= [wkb.loads(b) for b in pickle.load(open('grid/land_fo.pkl','rb'))]
def px(c): return np.c_[(mx(c[:,0])*T-x0)*256,(my(c[:,1])*T-y0)*256]
M=np.zeros((h,w),np.uint8);SH=4
def fill(M,g,v):
    for p in getattr(g,'geoms',[g]):
        if p.is_empty: continue
        rs=[np.round((px(np.array(r.coords))-0.5)*(1<<SH)).astype(np.int32) for r in [p.exterior,*p.interiors]]
        cv2.fillPoly(M,rs,int(v),shift=SH)
for p in polys: fill(M,p,1)
np.save(f'grid/{name}_land.npy',M)
lakes=pickle.load(open('grid/lakes.pkl','rb'))
LK=np.zeros((h,w),np.uint8)
for i,(n,g) in enumerate(lakes.items()): fill(LK,g,i+1)
np.save(f'grid/{name}_lakes.npy',LK)
print('mask',M.mean(),time.time()-t,flush=True)
H=D.copy();H[M==0]=-5
sm=cv2.GaussianBlur(np.maximum(H,-5),(0,0),1.2 if name=='jp' else 0.8)
rel=cv2.dilate(H,np.ones((5,5)))-cv2.erode(H,np.ones((5,5)))
H=np.where(rel<60,sm,H).astype(np.float32);H=np.maximum(H,0.2)
# no deserto e no delta o relevo não decide rio nenhum: lá só correm os braços do Nilo
la_=lat((np.arange(h)+.5)/256/T+y0/T)[:,None];lo_=lon((np.arange(w)+.5)/256/T+x0/T)[None,:]
SECO=(la_<33.28)|((lo_>36.3)&(la_<34.9))        # deserto e Levante seco: o Nilo e o Jordão entram à mão
# leve ruido para quebrar linhas paralelas em planicies
rng=np.random.default_rng(3)
n=sum(cv2.resize(rng.standard_normal((h//s+2,w//s+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*a for s,a in((8,.5),(24,.8),(70,1.0)))
H+=np.where(rel<25,n*0.9,0).astype(np.float32);H=np.maximum(H,0.2)
for i,(nm,g) in enumerate(lakes.items()):
    k=LK==i+1
    if k.any(): H[k]=max(0.1,np.percentile(H[k],5)-6)
lats=lat((np.arange(h)+.5)/256/T+y0/T);res=(156543.03/2**z*np.cos(np.radians(lats)))/1000
cell=(res**2).astype(np.float32)
rec=np.empty((h,w),np.int32);acc=np.empty((h,w),np.float32)
lib=ctypes.CDLL('./hydro.so');P=ctypes.c_void_p
H=np.ascontiguousarray(H)
lib.hydro(w,h,H.ctypes.data_as(P),M.ctypes.data_as(P),rec.ctypes.data_as(P),acc.ctypes.data_as(P),cell.ctypes.data_as(P))
print('hidro',time.time()-t,'max',acc.max(),flush=True)
np.save(f'grid/{name}_acc.npy',acc)
# tracar rios: do maior para o menor, cada curso principal vira uma linha
TH=4.5 if name=='jp' else 110
acc[SECO]=0
on=(acc>=TH)&(M==1);idx=np.flatnonzero(on.ravel());A=acc.ravel();R=rec.ravel()
print('celulas',len(idx))
# melhor montante (main stem)
up=np.full(w*h,-1,np.int32);ua=np.zeros(w*h,np.float32)
o=idx[np.argsort(A[idx])]
r=R[o];ok=r>=0
up[r[ok]]=o[ok]   # em ordem crescente: fica o maior
ismouth=[i for i in idx if R[i]<0 or M.ravel()[R[i]]==0]
heads=[]
stack=list(ismouth);lines=[]
child={}
for i in idx:
    j=R[i]
    if j>=0 and M.ravel()[j]: child.setdefault(int(j),[]).append(int(i))
while stack:
    s=stack.pop();c=int(s);ln=[]
    if R[c]>=0: ln.append(int(R[c]))
    while c>=0:
        ln.append(c);nx=int(up[c]) if (up[c]>=0 and on.ravel()[up[c]]) else -1
        for k in child.get(c,[]):
            if k!=nx: stack.append(k)
        c=nx
    if len(ln)>3: lines.append(np.array(ln[::-1],np.int64))
print('rios',len(lines),time.time()-t)
def nf(seed,sc):
    g=ndi.spline_filter(np.random.default_rng(seed).standard_normal((int(h/sc)+4,int(w/sc)+4)),order=3).astype(np.float32);return lambda x,y:ndi.map_coordinates(g,[y/sc+1,x/sc+1],order=3,mode='nearest',prefilter=False)
MS=[(26,7.0),(11,3.2),(5,1.5),(2.6,.7)] if name=='jp' else [(14,3.4),(6,1.6),(3,.8)]
FX=[(nf(50+i,s),a) for i,(s,a) in enumerate(MS)];FY=[(nf(80+i,s),a) for i,(s,a) in enumerate(MS)]
FL=cv2.GaussianBlur(np.clip(1-rel/45,0,1).astype(np.float32),(0,0),4)
def semvolta(q):
    # tira voltas e bicos: onde o curso volta a passar perto de si mesmo, liga direto
    for _ in range(3):
        if len(q)<8: break
        pr=cKDTree(q).query_pairs(3.3 if name=='jp' else 1.6,output_type='ndarray')
        if not len(pr): break
        i,j=pr.min(1),pr.max(1);cu=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];k=(cu[j]-cu[i])>7
        k&=(cu[j]-cu[i])<140
        if not k.any(): break
        i,j=i[k],j[k];o_=np.argsort(i);fim=-1
        for a_,b_ in zip(i[o_],j[o_]):
            if a_<=fim: continue
            b_=j[i==a_].max();t_=np.linspace(0,1,b_-a_+1)[:,None];q[a_:b_+1]=q[a_]*(1-t_)+q[b_]*t_;fim=b_
        q[1:-1]=ndi.gaussian_filter1d(q,1.4,axis=0,mode='nearest')[1:-1]
    return q
lines.sort(key=lambda l:-A[l[-2]])
dono={};out=[];S=[]
for li,ln in enumerate(lines):
    x=(ln%w).astype(float)+.5;y=(ln//w).astype(float)+.5;a=A[ln].copy();a[-1]=a[-2];q=np.c_[x,y]
    if len(q)>4:
        f=ndi.gaussian_filter1d(q,1.8 if name=='jp' else 1.2,axis=0,mode='nearest');f[0]=q[0];f[-1]=q[-1];q=f
    q=semvolta(q)
    foz=not M.ravel()[ln[-1]]
    k=.25+.75*ndi.map_coordinates(FL,[q[:,1],q[:,0]],order=1)
    if foz: k=k*np.clip((len(q)-1-np.arange(len(q)))/12,0,1)
    q=q+np.c_[sum(f(q[:,0],q[:,1])*c for f,c in FX)*k,sum(f(q[:,0],q[:,1])*c for f,c in FY)*k]*.8
    q=semvolta(q)
    d=dono.get(int(ln[-1]))
    if d is not None:       # prende a ponta no eixo do rio maior
        alvo=S[d[0]][d[1]];n=min(len(q),12);wt=np.linspace(0,1,n)**1.5;q[-n:]+=(alvo-q[-1])*wt[:,None]
    S.append(q)
    for i,c in enumerate(ln[:-1]): dono.setdefault(int(c),(li,i))
    out.append((np.c_[(q[:,0]/256+x0)/T,(q[:,1]/256+y0)/T],a.astype(np.float32)))
out+=pickle.load(open('grid/nilo.pkl','rb')) if name=='jp' else []
if name=='asia':       # Jordão: Hula, mar da Galileia, mar Morto
    from scipy.interpolate import splprep,splev
    for pts in ([(35.64,33.22),(35.61,33.12),(35.625,33.0),(35.62,32.87)],[(35.575,32.73),(35.565,32.6),(35.56,32.45),(35.55,32.3),(35.565,32.12),(35.53,31.95),(35.55,31.83),(35.55,31.72)]):
        P_=np.array(pts);t_,_=splprep(P_.T,s=0,k=3);u_=np.linspace(0,1,130);q=np.array(splev(u_,t_)).T;q[:,0]+=np.sin(u_*70)*.006*np.sin(u_*np.pi);out.append((np.c_[mx(q[:,0]),my(q[:,1])],np.full(130,9000,np.float32)))
pickle.dump(out,open(f'grid/{name}_rivers.pkl','wb'))
big=sorted(out,key=lambda r:-r[1].max())[:14]
for p,a in big: print(round(float(lon(p[-1,0])),2),round(float(lat(p[-1,1])),2),round(float(a.max())),len(p))
