# florestas, tipo de mata e brejos: mata real suavizada, mais o que o clima pede. Mani seca, Taygetos e Parnon com pinheiro e abeto no alto, deserto nu, delta verde
from common import *
import cv2
src=open('nature.py').read();exec(src[src.index('def box'):src.index('TH={3:')])
z,x0,y0,w,h=pickle.load(open('grid/asia_meta.pkl','rb'));T=2**z
D=np.load('grid/asia_dem.npy');M=np.load('grid/asia_land.npy');L=np.load('grid/asia_lakes.npy')>0;R=np.load('grid/mata.npy')
D=np.where(M>0,np.maximum(D,0),0).astype(np.float32);MI=cv2.resize(np.load('grid/asia_MI.npy'),(w,h),interpolation=cv2.INTER_LINEAR)
LA=lat((np.arange(h)+.5)/256/T+y0/T)[:,None].astype(np.float32);LO=lon((np.arange(w)+.5)/256/T+x0/T)[None,:].astype(np.float32)
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
n1=noise((h,w),110,1,5);n2=noise((h,w),34,2,4);n3=noise((h,w),70,3,4)
r1=cv2.GaussianBlur(R,(0,0),1.6);r2=cv2.GaussianBlur(R,(0,0),6)
perto=lambda lo,la,a,b:1-ss(a,b,np.hypot((LO-lo)*math.cos(math.radians(la)),LA-la)*111+n2*2)      # 1 perto, 0 longe (km)
F=.16+.62*r1+.30*r2+.17*n1+.10*n2+.08*ss(37,41,LA)
def serra(pts,larg,h0,h1,f):          # mata de altitude ao longo de uma crista
    global F
    g=shapely.LineString(pts);d=np.full((h,w),99,np.float32);b=g.bounds;X=((mx(np.array([b[0]-.4,b[2]+.4]))*T-x0)*256).astype(int);Y=((my(np.array([b[3]+.4,b[1]-.4]))*T-y0)*256).astype(int);X=np.clip(X,0,w);Y=np.clip(Y,0,h)
    lo,la=np.meshgrid(LO[0,X[0]:X[1]],LA[Y[0]:Y[1],0]);d[Y[0]:Y[1],X[0]:X[1]]=shapely.distance(shapely.points(lo,la),g)*100
    F=np.maximum(F,f*(1-ss(larg*.6,larg*1.25,d+n2*2.2))*ss(h0-150,h0+150,D)*(1-ss(h1-120,h1+160,D)))
serra([(22.24,37.18),(22.30,37.05),(22.35,36.95),(22.36,36.87),(22.38,36.80)],9,760,1850,.92)      # Taygetos
serra([(22.52,37.42),(22.61,37.28),(22.68,37.16),(22.80,37.03),(22.90,36.93)],9,780,1800,.90)       # Parnon
serra([(22.22,37.55),(22.27,37.70),(22.30,37.80)],10,850,1900,.86)       # Mainalo
serra([(23.72,38.17),(23.80,38.17)],8,480,1350,.8)
secos=[(22.42,36.56,17,24),(22.40,36.40,14,20),(23.0,36.25,15,21),(23.29,35.86,9,12),(25.2,36.9,120,175),(25.4,36.4,70,95),(26.9,36.9,60,90),(23.08,36.6,13,22),(23.2,37.1,10,14)]
for s in secos: F-=.42*perto(*s)*(1-ss(900,1300,D))
F*=1-ss(1750,2050,D)
F*=1-.75*ss(33.6,31.8,LA)*(LO<36)                      # norte da África e Sinai
deserto=((LA<33.3)&(LO<34.35))|((LA<31.25)&(LO>=34.35))|((LA<34.6)&(LO>36.7));F=np.where(deserto,0,F)
# delta do Nilo: triângulo fértil e o vale até o sul, com brejo em volta das lagoas
fert=shapely.Polygon([(31.18,30.05),(30.92,30.28),(30.72,30.55),(30.45,30.80),(30.12,31.00),(29.99,31.20),(30.08,31.31),(30.35,31.47),(30.9,31.60),(31.2,31.60),(31.85,31.52),(32.18,31.30),(32.05,31.0),(31.86,30.72),(31.62,30.45),(31.42,30.15)])
G=np.zeros((h,w),np.uint8)
def pinta(g,A,v):
    c=np.array(g.exterior.coords);cv2.fillPoly(A,[np.c_[(mx(c[:,0])*T-x0)*256,(my(c[:,1])*T-y0)*256].round().astype(np.int32)],v)
pinta(fert,G,1)
for p,a in pickle.load(open('grid/nilo.pkl','rb'))[:1]: 
    q=shapely.LineString(np.c_[lon(p[:,0]),lat(p[:,1])]).buffer(.075)
    pinta(q,G,1)
G=np.clip(cv2.GaussianBlur(G.astype(np.float32),(0,0),2.4)+n2*.13,0,1)*(M>0);G=ss(.35,.7,G)
F=np.maximum(F,G*np.clip(.40+.16*n1+.15*n2,0,.54))
# brejos: só onde há lagoa ou foz baixa
lg=cv2.GaussianBlur((L&(D<25)).astype(np.float32),(0,0),7);B=1.9*lg*(1-ss(8,22,D))*(.8+.5*n3)*np.where(G>.2,1.25,1.)
B=np.maximum(B,G*(.27+.36*n3+.18*n2)*(1-ss(7,15,D)))
for lo,la,r in((22.70,36.82,7),(21.97,37.03,3.5),(21.33,38.38,14),(20.95,39.05,15),(22.75,37.53,4)): B=np.maximum(B,perto(lo,la,r*.4,r)*(D<14)*(.78+.25*n2))
B=np.where((LA<31.9)&(LO<34)&(G<.05)&(lg<.02),0,B)
F-=.55*np.clip(B,0,1);ok=(M>0)&~L;F=np.where(ok,np.clip(F,0,1),0);B=np.where(ok,np.clip(B,0,1),0)
con=ss(640,980,D+n2*120+n1*60)+ss(.30,.75,n3-.25+.4*r2)*(D<700)*(LO<30)*.8      # alto: pinheiro-negro e abeto; baixo: manchas de pinheiro-de-alepo
con=np.where(G>.15,0,con);ty=np.where(con>.5,2,1).astype(np.uint8)
# tipo 0: areia nua, sem moita nem capim; só perto do mar e em manchas raras nasce alguma coisa
nu=deserto&(G<.12)&(n1+.5*n2<.42+.5*ss(31.6,30.4,LA));ty=np.where(nu,0,ty)
land=M>0;print('nu',nu[land&deserto].mean());print('mata>.58',(F>.58)[land].mean(),'>.5',(F>.5)[land].mean(),'brejo>.4',(B>.4)[land].mean(),'conífera',(ty[land&(F>.5)]==2).mean())
np.save('grid/eco.npy',np.dstack([(F*255).astype(np.uint8),(ty*60*ok).astype(np.uint8),(B*255).astype(np.uint8)]))
