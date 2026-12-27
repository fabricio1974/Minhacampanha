from atlas_base import *
from picos import *
import picos
G={}
G['S']=[monte(22,alt=rng.uniform(.75,1.2)) for _ in range(30)]
G['M']=[massa(32,alt=rng.uniform(.8,1.22)) for _ in range(32)]
G['L']=[massa(46,alt=rng.uniform(.95,1.2)) for _ in range(18)]
G['X']=[massa(66,alt=rng.uniform(.95,1.2)) for _ in range(14)]
G['H']=[colina(24) for _ in range(12)]
G['n']=[canopy('n') for _ in range(20)];G['w']=[canopy('w') for _ in range(12)];G['g']=[canopy('g') for _ in range(16)];G['d']=[canopy('d') for _ in range(18)]
G['t']=[trunkcan('n') for _ in range(8)]+[trunkcan('d') for _ in range(8)]
G['p']=[conif() for _ in range(18)]
g=sorted(glob.glob('kma/lumbia/Maple*.png'));G['a']=[tree(p,44) for p in g]
g=sorted(glob.glob('kma/lumbia/Pine*.png'));G['q']=[tree(p,34) for p in g]
G['r']=[reed() for _ in range(12)];G['i']=[grass() for _ in range(10)];G['b']=[shrub() for _ in range(10)]
G['V']=[vulcao2(40,'f')]+[vulcao2(40,'a') for _ in range(3)]+[vulcao2(36,'m') for _ in range(3)]
G['W']=[vulcao2(108,'f')]+[vulcao2(108,'a') for _ in range(3)]+[vulcao2(96,'m') for _ in range(3)]
G['K']=[boca(True),boca(False),boca(False),boca(False)]
AW=2048;x=y=rh=0;pl=[];meta={}
for k,l in G.items():
    meta[k]=[]
    for im in l:
        h,w=im.shape[:2]
        if x+w+2>AW: x=0;y+=rh+2;rh=0
        pl.append((im,x,y));meta[k].append([x,y,w,h]);x+=w+2;rh=max(rh,h)
AH=y+rh+2;A=np.zeros((AH,AW,4),np.float32)
for im,x,y in pl: A[y:y+im.shape[0],x:x+im.shape[1]]=im
al=np.maximum(A[...,3:],1e-3);rg=np.where(A[...,3:]>0.5,A[...,:3]/al*255,56);o=np.dstack([np.clip(rg,0,255),np.clip(A[...,3],0,255)]).astype(np.uint8)
Image.fromarray(o,'RGBA').save(f'{OUT}/glifos.webp',lossless=True,quality=80,exact=False);json.dump(meta,open(f'{OUT}/glifos.json','w'),separators=(',',':'))
bg=Image.new('RGBA',(AW,AH),(228,205,155,255));bg.alpha_composite(Image.fromarray(o,'RGBA'));bg.convert('RGB').save('atlas_prev.png');print(AW,AH,os.path.getsize(f'{OUT}/glifos.webp')//1024,'KB',{k:len(v) for k,v in G.items()})
