from common import *
import cv2,time
exec(open('nature.py').read().split("TH={3:")[0].split("VOLC=[")[0])
def load(name):
    z,x0,y0,w,h=pickle.load(open(f'grid/{name}_meta.pkl','rb'))
    return z,x0,y0,w,h
src=open('nature.py').read();exec(src[src.index('def box'):src.index('TH={3:')])
z,x0,y0,w,h=load('asia');T=2**z
D=np.load('grid/asia_dem.npy');M=np.load('grid/asia_land.npy');L=np.load('grid/asia_lakes.npy')>0;A=np.load('grid/asia_acc.npy')
D=np.where(M>0,np.maximum(D,0),0).astype(np.float32)
MI=cv2.resize(np.load('grid/asia_MI.npy'),(w,h),interpolation=cv2.INTER_LINEAR)
LA=lat((np.arange(h)+.5)/256/T+y0/T)[:,None].astype(np.float32);LO=lon((np.arange(w)+.5)/256/T+x0/T)[None,:].astype(np.float32)
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
n1=noise((h,w),150,1,5);n2=noise((h,w),40,2,4);n3=noise((h,w),70,3,4)
treeline=np.where(LA>41.3,1550,np.where(LA>39,1900,2500-(LA-35)*90)).astype(np.float32)
suit=0.30+0.45*ss(60,300,MI)-0.60*ss(520,980,MI)
suit+=0.10*ss(38,43,LA)            # norte mais fechado
F=suit+0.34*n1+0.16*n2
F*=1-ss(treeline-250,treeline+50,D)
flat=1-ss(25,90,MI)
low=1-ss(6,22,D)
wet=ss(20,400,cv2.GaussianBlur(np.minimum(A,3000)*(M>0),(0,0),6))
B=flat*0.35+low*0.45+wet*0.35+0.28*n3-0.35      # brejo
B*=(low>0.05)
_r=np.hypot((LO-144.38)*math.cos(math.radians(43.1)),LA-43.10)*111          # Brejos de Kushiro
B=np.maximum(B,((1-ss(8,11.5,_r+n2*1.2))*(D<30)*.95).astype(np.float32));del _r
F-=0.55*np.clip(B,0,1)
for lo_,la_,r_ in((138.655,35.475,4.6),(140.13,40.48,13),(130.52,30.34,9)):   # matas famosas: Aokigahara, Shirakami, Yakushima
    X_,Y_=int((float(mx(lo_))*T-x0)*256),int((float(my(la_))*T-y0)*256);R_=int(r_/.35)+6;sl=(slice(Y_-R_,Y_+R_),slice(X_-R_,X_+R_))
    d_=np.hypot((LO[:,sl[1]]-lo_)*math.cos(math.radians(la_)),LA[sl[0]]-la_)*111+n2[sl]*.6;F[sl]=np.maximum(F[sl],1-ss(r_*.75,r_*1.15,d_))
F=np.where((M>0)&~L,np.clip(F,0,1),0)
B=np.where((M>0)&~L,np.clip(B,0,1),0)
# tipo: 1 folhosas (faia), 2 coniferas, 3 louro/perenifolia
con=ss(1250,1700,D+ (LA-36)*170+n2*180)+ (LA>43.2)*ss(-.2,.5,n3)*0.7
con=np.where((LA>41.3),np.maximum(con,ss(450,800,D+n2*150)),con)
lau=ss(0,1,(36.2-LA)*0.8+ (550-D)/420+n2*0.35-0.2)
ty=np.where(con>0.5,2,np.where(lau>0.5,3,1)).astype(np.uint8)
land=(M>0)
print('floresta >.5',(F>.5)[land].mean(),'>.4',(F>.4)[land].mean(),'>.6',(F>.6)[land].mean(),'brejo>.5',(B>.5)[land].mean(),np.bincount(ty[land&(F>.45)])/ (land&(F>.45)).sum())
np.save('grid/eco.npy',np.dstack([(F*255).astype(np.uint8),(ty*60*((M>0)&~L)).astype(np.uint8),(B*255).astype(np.uint8)]))
