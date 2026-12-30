# árvores e pedras das xilogravuras de Moronobu (CC0), com aguada, no tamanho das figuras de perto (256 px)
import numpy as np,cv2,glob,os
from scipy import ndimage as nd
from icones import M,I,H,P
G=P('k2/moronobu-gansai-cartography-png-pack'); INK=np.array([54,28,12],float)
def arq(p,i): return sorted(glob.glob(glob.escape(p)+'/*.png'))[i]
def ler(f):
    a=cv2.imread(f,-1).astype(np.float32); t=a[...,3]/255*(1-a[...,:3].mean(-1)/255); ys,xs=np.where(t>.2); return np.pad(t[ys.min():ys.max()+1,xs.min():xs.max()+1],6)
def arvore(f,alto=215,claro=(172,176,114),escuro=(112,122,72),tronco=(150,104,64),r=13,grosso=5,fundo=True,galho=.16,flor=False):
    t=ler(f); e=alto*2/t.shape[0]; t=cv2.resize(t,None,fx=e,fy=e,interpolation=cv2.INTER_CUBIC); t=cv2.GaussianBlur(np.pad(t,30),(0,0),max(2.2,e*.62)); T=(t>.40).astype(np.uint8); h,w=T.shape; Y,X=np.mgrid[:h,:w]; el=lambda a,b=None:cv2.getStructuringElement(2,(a,b or a))
    # o traço do gravador vira a forma: engorda, e o contorno a nanquim fica em volta dela
    v=cv2.morphologyEx(T,cv2.MORPH_OPEN,np.ones((max(5,int(h*galho)),2),np.uint8)); 
    if flor: l,n=nd.label(T); s=nd.sum(T,l,range(1,n+1)); v=(l==1+int(np.argmax(s))).astype(np.uint8)   # galhos: a peça grande; flores: as soltas
    v=cv2.dilate(v,el(5)); F=cv2.dilate(T*(1-(v if flor else v*0)),el(grosso*2+1)); V=cv2.dilate(v,el(3)); R=np.maximum(F,V); borda=cv2.dilate(R,el(7))
    fd=cv2.dilate(cv2.morphologyEx(np.pad(T,60),cv2.MORPH_CLOSE,el(r*2+1,int(r*1.6)|1))[60:-60,60:-60],el(5)) if fundo else R*0
    lb=np.where(T[int(h*.80):int(h*.93)].max(0))[0]; xb=lb.mean() if len(lb) else w/2
    z=lambda m,s=1.1:cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
    ru=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(h,w)).astype(np.float32),(0,0),8); ru/=ru.std(); ys=np.where(R.max(1))[0]; q=np.clip((Y-ys.min())/np.ptp(ys),0,1)
    baixo=z(F*(1-np.roll(np.roll(F,-9,0),-5,1)),2.5); luz=np.clip(.92-q*.25-(X-w/2)/w*.45-baixo*.9,0,1)[...,None]
    cor=np.array(claro,float)*luz+np.array(escuro,float)*(1-luz)+ru[...,None]*4.5; tr=np.array(tronco,float)*(1-.28*np.clip((X-w/2)/w*4+.5,0,1))[...,None]; so_t=z(V*(1-F) if not flor else V*(1-F))
    if not flor: pe=np.clip((q-.60)/.10,0,1)*np.clip((.30-np.abs(X-xb)/w)/.06,0,1); so_t=np.maximum(so_t,z(V)*pe)
    cor=cor*(1-so_t[...,None])+tr*so_t[...,None]; tin=np.clip(z(borda)-z(cv2.erode(R,el(3))),0,1); rg=np.random.default_rng(5); tk=np.zeros((h,w),np.float32); yy,xx=np.where((baixo>.28)&(so_t<.3)&(cv2.erode(R,el(5))>0))
    for i in rg.choice(len(yy),min(len(yy),int(R.sum()/420)),replace=False) if len(yy) else []: x,y=int(xx[i]),int(yy[i]); L=rg.uniform(7,14); cv2.line(tk,(x,y),(int(x+L),int(y-L*.45)),1.,2,cv2.LINE_AA)
    tin=np.maximum(tin,z(tk*cv2.erode(R,el(3)),.8)*.62)
    fc=np.array(escuro,float)*.86; A0=z(fd)*.94; A1=z(borda); K=np.clip(tin*1.15,0,1)[...,None]*.95; top=cor*(1-K)+INK*K
    a=A1+A0*(1-A1); rgb=(top*A1[...,None]+fc*(A0*(1-A1))[...,None])/(a[...,None]+1e-4); return por(np.dstack([rgb,a*255]),.5,sombra=True)
def por(R,e,sombra=False,lado=256,pe=236):
    R=R.astype(np.float32); al=R[...,3:]/255; q=cv2.resize(np.dstack([R[...,:3]*al,al]),None,fx=e,fy=e,interpolation=cv2.INTER_AREA); C=q[...,:3]/(q[...,3:]+1e-4); a=q[...,3]; ys,xs=np.where(a>.2); C=C[ys.min():ys.max()+1]; a=a[ys.min():ys.max()+1]; O=np.zeros((lado,lado,4),np.float32); h,w=a.shape
    if w>lado: x=(w-lado)//2; C,a=C[:,x:x+lado],a[:,x:x+lado]; w=lado
    # o pé fica no meio: centra pelo tronco
    base=np.where(a[int(h*.93):].max(0)>.5)[0]; cx=int(base.mean()) if len(base) else w//2; x0=max(0,min(lado-w,lado//2-cx)); y0=max(0,pe-h); a=a[:lado]; C=C[:lado]
    sw=np.zeros((lado,lado),np.float32); cv2.ellipse(sw,(x0+cx+5,pe-3),(int(max(16,min(w*.30,60))),int(max(5,min(w*.07,12)))),0,0,360,1.,-1); sw=cv2.GaussianBlur(sw,(0,0),4)*.42 if sombra else sw*0
    O[...,:3]=np.array([70,38,16]); O[...,3]=sw; s=(slice(y0,y0+a.shape[0]),slice(x0,x0+w)); b=O[s][...,3]; na=a+b*(1-a); O[s][...,:3]=(C*a[...,None]+O[s][...,:3]*(b*(1-a))[...,None])/(na[...,None]+1e-4); O[s][...,3]=na; O[...,3]*=255; return O.clip(0,255).astype(np.uint8)
if __name__=='__main__':
    from PIL import Image
    E=M+'Flora/Evergreen Trees'; GE=G+'Flora/Evergreen Trees/Individual Evergreen Trees'; os.makedirs('xilo',exist_ok=True); L=[]
    for i in (0,35,53,141,194,88): L.append(('mo%d'%i,arvore(arq(E,i))))
    for i in (0,2,7,15,17,22,25,27,32): L.append(('ga%d'%i,arvore(arq(GE,i))))
    for i in (0,2,9,8): L.append(('sal%d'%i,arvore(arq(M+'Flora/Willow Trees',i),claro=(180,184,118),escuro=(128,138,82),grosso=3)))
    for i in (0,19,23,27): L.append(('cer%d'%i,arvore(arq(M+'Flora/Cherry Trees',i),claro=(238,196,186),escuro=(212,150,146),alto=190,flor=True,fundo=False,grosso=6)))
    for i in (20,28,37,11): L.append(('fan%d'%i,arvore(arq(M+'Flora/Fancy Trees',i),alto=190)))
    for i in (16,18): L.append(('pc%d'%i,arvore(arq(G+'Flora/Cherry Trees',i),claro=(238,196,186),escuro=(212,150,146),alto=190,flor=True,fundo=False,grosso=6)))
    W=Image.new('RGB',(10*200,-(-len(L)//10)*215),'#cdb980')
    for k,(n,R) in enumerate(L): g=Image.fromarray(R); g.save(f'xilo/{n}.png'); g=g.resize((200,200)); W.paste(g,((k%10)*200,(k//10)*215+10),g)
    W.save('xilo.jpg',quality=90); print([n for n,_ in L])
