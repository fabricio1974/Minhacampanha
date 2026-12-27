# monta grade: python3 grid.py nome z lon0 lat0 lon1 lat1 origem_z
import sys,os,ctypes,time
from common import *
import cv2
from PIL import Image
name,z=sys.argv[1],int(sys.argv[2]);b=list(map(float,sys.argv[3:7]))
T=2**z;x0,x1=int(mx(b[0])*T),int(mx(b[2])*T);y0,y1=int(my(b[3])*T),int(my(b[1])*T)
w,h=(x1-x0+1)*256,(y1-y0+1)*256;print(name,z,w,h,flush=True)
D=np.zeros((h,w),np.float32)
miss=0
def tile(z,x,y):
    p=f'dem/{z}/{x}/{y}.png'
    if not os.path.exists(p) or not os.path.getsize(p): return None
    a=cv2.imread(p,cv2.IMREAD_COLOR).astype(np.float32);return a[...,2]*256+a[...,1]+a[...,0]/256-32768
for ty in range(y0,y1+1):
    for tx in range(x0,x1+1):
        a=tile(z,tx,ty)
        if a is None:
            miss+=1
            for up in range(1,5):
                q=tile(z-up,tx>>up,ty>>up)
                if q is not None:
                    s=256>>up;ox,oy=(tx&((1<<up)-1))*s,(ty&((1<<up)-1))*s
                    a=cv2.resize(q[oy:oy+s,ox:ox+s],(256,256),interpolation=cv2.INTER_LINEAR);break
            else: a=np.full((256,256),-1000,np.float32)
        D[(ty-y0)*256:(ty-y0+1)*256,(tx-x0)*256:(tx-x0+1)*256]=a
print('faltaram',miss)
np.save(f'grid/{name}_dem.npy',D);pickle.dump((z,x0,y0,w,h),open(f'grid/{name}_meta.pkl','wb'))
