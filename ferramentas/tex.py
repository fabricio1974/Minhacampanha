import numpy as np,cv2
from PIL import Image
OUT='/home/claude/minhacampanha/assets';N=2048
def per(beta,seed,lo=1,hi=1e9):
    rng=np.random.default_rng(seed);f=np.fft.rfft2(rng.standard_normal((N,N)));ky=np.fft.fftfreq(N)[:,None]*N;kx=np.fft.rfftfreq(N)[None]*N;k=np.hypot(kx,ky);k[0,0]=1
    f*=k**(-beta/2)*(k>=lo)*(k<=hi);f[0,0]=0;a=np.fft.irfft2(f,s=(N,N));return (a/a.std()).astype(np.float32)
def photo(n,size):
    a=np.array(Image.open(f'paper/{n}_1K-JPG_Color.jpg').convert('L').resize((size,size),Image.LANCZOS)).astype(np.float32);a-=cv2.GaussianBlur(a,(0,0),size/6);a/=a.std();r=N//size;return np.tile(a,(r,r))
crump=photo('Paper003',2048);fib=photo('Paper006',1024);sp=photo('Paper004',1024);lin=photo('Paper001',1024)
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
st=per(2.6,1,2,60);st2=per(2.4,2,3,120);st3=per(3.0,3,2,20);gr=per(.6,4,100);
def mix(a,b,t): return a*(1-t[...,None])+np.array(b,np.float32)*t[...,None]
# terra
c=np.ones((N,N,3),np.float32)*np.array([241,215,163.])
c=mix(c,[249,231,188],ss(-.2,1.8,st3)*.65)
c=mix(c,[231,198,120],ss(.3,2.2,st)*.62)
c=mix(c,[206,140,70],ss(2.1,3.6,st+.35*st2)*.40)
c=mix(c,[206,168,112],ss(.8,2.6,-st2)*.34)
c*=(1+.030*crump+.020*fib+.014*lin+.016*gr)[...,None]
rng=np.random.default_rng(5);d=np.zeros((N,N),np.float32)
for _ in range(1500):
    x,y=rng.integers(0,N,2);cv2.circle(d,(int(x),int(y)),int(rng.integers(0,2)),float(rng.uniform(.15,.55)),-1)
d=cv2.GaussianBlur(d,(0,0),.7);c=mix(c,[96,58,28],d)
Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save(f'{OUT}/papel-terra.webp',quality=72)
# mar
c=np.ones((N,N,3),np.float32)*np.array([155,126,83.])
c=mix(c,[178,149,100],ss(-.3,2.0,st3)*.75)
c=mix(c,[126,97,64],ss(.3,2.4,-st2)*.42)
c=mix(c,[166,116,60],ss(1.4,3.2,st)*.40)
c=mix(c,[188,166,118],ss(1.0,2.8,st2)*.4)
c*=(1+.036*crump+.034*fib+.018*sp+.040*gr)[...,None]
d=np.zeros((N,N),np.float32)
for _ in range(2600):
    x,y=rng.integers(0,N,2);cv2.circle(d,(int(x),int(y)),int(rng.integers(0,2)),float(rng.uniform(.15,.6)),-1)
d=cv2.GaussianBlur(d,(0,0),.7);c=mix(c,[60,40,24],d)
Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save(f'{OUT}/papel-mar.webp',quality=80)
# grao neutro para multiplicar tinta
g=np.clip(238+7*crump[:1024,:1024]*0+6*fib[:1024,:1024]+5*gr[:1024,:1024]*0+4*lin[:1024,:1024],0,255).astype(np.uint8)
Image.fromarray(g).convert('RGB').save(f'{OUT}/grao.webp',quality=60)
