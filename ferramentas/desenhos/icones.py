# gravuras antigas (K. M. Alexander, CC0) viram os ícones de lugar: tinta marrom, papel claro por dentro e um clarão em volta
import numpy as np,cv2,glob,os,sys
from scipy import ndimage as nd
def P(*c): 
    g=[d for d in glob.glob(c[0]+'/*/') if 'MACOSX' not in d][0]; return g
M=P('k2/moronobu-mokuhanga-cartography-png-pack'); I=P('k2/ishikawa-cartography-brushes-2.0-png-pack'); L=P('k2/lisle-battlefield-brushes-2.1-png-pack'); H='kma/hogenburg-urban-cartography-png-pack/Hogenburg Urban Cartography PNG Pack/'; V='kma/vischer-cartography-brushes-2.0-png-pack/Vischer Cartography Brushes 2.0 PNG Pack/'
UB=H+'Buildings/Unique Buildings'
T={'capital':(M+'Settlements/Fortresses/Fortress Towers',1),'cidade':(M+'Settlements/Fortresses/Fortress',2),'fortaleza':(M+'Settlements/Fortresses/Fortress Towers',2),'vila':(M+'Settlements/Unique Settlements',1),'porto':(I+'Cartouches/Boats/Larger Boats',14),'templo':(UB,32),'santuario':(UB,31),'mansao':(M+'Settlements/Unique Settlements',8),'torre':(H+'Buildings/Walls & Gates/Gates',5),'ponte':(I+'Settlements/Unique Settlement Brushes',4),'acampamento':(UB,29),'tendas-g':(UB,9),'tendas-p':(L+'Camp/Medium Tents',8),'arvore':(H+'Flora/Unique Trees',1),'cemiterio':(H+'Buildings/Shrines and Monuments/Sepulchres',2),'batalha':(L+'Action/Fights',5),'covil':(H+'Landforms/Caves',3),'masmorra':(V+'Settlements/Points of Interest/Ruins and Monuments',1,.78),'subterranea':(H+'Landforms/Caves',0),
 'pedra-g':(H+'Buildings/Castles',6),'pedra-p':(UB,28),'marmore-g':(UB,25),'marmore-p':(UB,40),'areia-g':(H+'Buildings/Castles',1),'areia-p':(UB,34),'rocha-g':(H+'Buildings/Castles',4),'rocha-p':(H+'Buildings/Shrines and Monuments/Shrines',1),'madeira-g':(M+'Settlements/Building Clusters',3),'madeira-p':(M+'Settlements/Shrines/Unique Shrines',0)}
IB=M+'Settlements/Individual Buildings'; FT=M+'Settlements/Fortresses/Fortress Towers'; TE=L+'Camp/Medium Tents'; II=I+'Settlements/Individual Buildings'; HB=H+'Buildings/Individual Buildings'
# composições: de trás para a frente, (pasta, número, altura em px do ícone, centro x, pé y, espelha)
C={'cidade':[(FT,1,140,86,140,0),(IB,17,48,34,152,0),(IB,10,56,140,150,1),(IB,0,52,88,168,0)],
 'vila':[(IB,25,58,52,72,0),(IB,17,60,124,82,0),(IB,0,62,74,112,0)],
 'mansao':[(M+'Settlements/Unique Settlements',1,86,86,86,0)],
 'ponte':[(UB,4,62,86,62,0)],
 'madeira-g':[(M+'Settlements/Unique Settlements',16,84,96,88,0),(IB,25,52,34,112,0),(IB,7,46,130,116,0)],
 'tendas-g':[(TE,8,60,38,84,0),(TE,8,60,136,84,1),(TE,4,112,86,116,0)],
 'pedra-p':[(UB,28,150,86,150,0)]}
INK=np.array([56,30,14],float)
def tinta(f):
    a=cv2.imread(f,-1).astype(np.float32); t=a[...,3]/255*(1-a[...,:3].mean(-1)/255); ys,xs=np.where(t>.25); t=t[ys.min():ys.max()+1,xs.min():xs.max()+1]; return t
K_=4
def traco(f,e,esp=False):                        # tinta e corpo de uma gravura já no tamanho do ícone, em 4x
    t=tinta(f); t=cv2.resize(np.pad(t,3),None,fx=e*K_,fy=e*K_,interpolation=cv2.INTER_CUBIC if e*K_>1 else cv2.INTER_AREA); t=cv2.GaussianBlur(t,(0,0),1.6); T2=np.clip((t-.30)/.25,0,1)
    if e<.75: T2=cv2.dilate(T2,cv2.getStructuringElement(2,(3,3)))
    B=(T2>.4).astype(np.uint8); r=53; B=cv2.morphologyEx(np.pad(B,60),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(r,r)))[60:-60,60:-60]; B=nd.binary_fill_holes(B); l,q=nd.label(B); s=nd.sum(B,l,range(1,q+1)); B=np.isin(l,[j+1 for j in range(q) if s[j]>s.max()*.02]).astype(np.float32); return T2,cv2.GaussianBlur(B,(0,0),3)
ORI={'capital','cidade','fortaleza','vila','mansao','madeira-g','madeira-p'}      # xilogravura japonesa: traço ralo, telhado precisa de mais aguada
def icone(n,cx=172,cy=172,m=9):
    corta=1
    arq=lambda p,i:sorted(glob.glob(glob.escape(p)+'/*.png'))[i]; W=(cx+160)*K_; T2=np.zeros((W,W),np.float32); B=T2.copy()
    if n in C: L_=[(arq(p,i),h/tinta(arq(p,i)).shape[0],x,y,v) for p,i,h,x,y,v in C[n]]
    else: f=arq(*T[n][:2]); corta=T[n][2] if len(T[n])>2 else 1; h,w=tinta(f)[:int(tinta(f).shape[0]*corta)].shape; L_=[(f,min((cx-2*m)/w,(cy-2*m)/h),cx/2,cy-m,0)]
    for f,e,x,y,v in L_:
        t,b=traco(f,e); t,b=(t[:int(t.shape[0]*corta)],b[:int(b.shape[0]*corta)]) if corta<1 else (t,b); t,b=(t[:,::-1],b[:,::-1]) if v else (t,b); h,w=t.shape; X=int((x+80)*K_-w/2); Y=int((y+80)*K_-h); X=max(0,min(W-w,X)); Y=max(0,min(W-h,Y)); s=(slice(Y,Y+h),slice(X,X+w)); T2[s]=np.maximum(T2[s]*(1-b),t); B[s]=np.maximum(B[s],b)
    ys=np.where(B.max(1)>.1)[0]; Y=np.clip((np.mgrid[:W,:W][0]-ys.min())/np.ptp(ys),0,1); g_=n in ORI; d=np.clip((cv2.GaussianBlur(T2,(0,0),11 if g_ else 16)-(.16 if g_ else 0))/(.30 if g_ else .6),0,1)[...,None]; cor=np.array([242,226,186.])*(1-d)+np.array([140,100,66.] if g_ else [186,150,102.])*d; cor=cor*(1.03-.10*Y[...,None])
    a=B[...,None]; K=T2[...,None]*.96; rgb=cor*(1-K)+INK*K; al=np.maximum(a,K); q=lambda x:cv2.resize(x,(W//K_,W//K_),interpolation=cv2.INTER_AREA); D=q(rgb*al); A=q(al[...,0]); D=D/(A[...,None]+1e-4)
    hl=cv2.GaussianBlur(cv2.dilate(A,cv2.getStructuringElement(2,(9,9))),(0,0),4.2)*.86; o=A+hl*(1-A); D=(D*A[...,None]+np.array([246,232,194.])*(hl*(1-A))[...,None])/(o[...,None]+1e-4); R=np.dstack([D,o*255]).clip(0,255).astype(np.uint8)
    ys,xs=np.where(o>.03); R=R[ys.min():ys.max()+1,xs.min():xs.max()+1]; e=172/max(R.shape[:2]); return cv2.resize(R,None,fx=e,fy=e,interpolation=cv2.INTER_AREA) if e<1 else R
if __name__=='__main__':
    from PIL import Image
    os.makedirs('marcos',exist_ok=True); A='/home/claude/fusao/assets/marcos/'; W=Image.new('RGB',(10*180,6*180+3*70),'#d9c594')
    for n in C: T.setdefault(n,None)
    for j,n in enumerate(T):
        R=icone(n); g=Image.fromarray(R); g.save(f'marcos/{n}.webp',quality=92,method=6); o=Image.open(A+n+'.webp').convert('RGBA'); x,y=(j%10)*180,(j//10)*430
        W.paste(o,(x+4,y),o); W.paste(g,(x+4,y+180),g); s=g.copy(); s.thumbnail((62,62),Image.LANCZOS); W.paste(s,(x+100,y+364),s); s=o.copy(); s.thumbnail((58,58),Image.LANCZOS); W.paste(s,(x+20,y+364),s)
    W.save('icones.jpg',quality=90)
