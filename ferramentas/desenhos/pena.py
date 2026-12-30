# do modelo 3D ao desenho a pena e aguada do mapa: contorno de tinta, luz em degraus, hachura na sombra
import numpy as np,cv2,sys,json,glob,os
INK=np.array([54,28,12],float); rng=np.random.default_rng(4)
def ler(f): 
    a=cv2.imread(f,-1).astype(np.float32); return a[...,[2,1,0,3]]
def nu(s,h=1000,w=1000,sd=1): 
    r=np.random.default_rng(sd).normal(0,1,(h,w)).astype(np.float32); r=cv2.GaussianBlur(r,(0,0),s); return r/r.std()
def torto(a,k=1.6,s=9): 
    h,w=a.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); return cv2.remap(a,X+nu(s,h,w,2)*k,Y+nu(s,h,w,3)*k,cv2.INTER_LINEAR)
def desenha(n,folha=False,tom=None,sat=.72,cachos=False):
    c,l,no,p=[ler(f'cru/{n}_{k}.png') for k in('cor','luz','nor','pro')]; A=(c[...,3]>127).astype(np.float32)
    luz=l[...,0]/255; z=p[...,0]/255+p[...,1]/255/255; z=np.where(A>0,z,1)
    if cachos:
        w=cv2.GaussianBlur(A,(0,0),5)+1e-4; luz=.55*cv2.GaussianBlur(luz*A,(0,0),5)/w+.45*cv2.GaussianBlur(luz*A,(0,0),16)/(cv2.GaussianBlur(A,(0,0),16)+1e-4); cc=cv2.bilateralFilter(c[...,:3],9,40,7); gg=cc.mean(-1); M=(cv2.GaussianBlur(cv2.morphologyEx(A,cv2.MORPH_CLOSE,np.ones((5,5))),(0,0),2)>.45).astype(np.float32); c=np.dstack([np.where((A>0)[...,None],cc,cv2.dilate(cc,np.ones((9,9)))),c[...,3]]); z=cv2.GaussianBlur(np.where(A>0,z,0),(0,0),3)/(cv2.GaussianBlur(A,(0,0),3)+1e-4); A=M
    if folha and not cachos:             # copa: massas grandes de luz, sem o ruído de cada folha
        w=cv2.GaussianBlur(A,(0,0),13)+1e-4; luz=cv2.GaussianBlur(luz*A,(0,0),13)/w; zz=cv2.GaussianBlur(np.where(A>0,z,0),(0,0),5)/(cv2.GaussianBlur(A,(0,0),5)+1e-4)
        cc=cv2.GaussianBlur(c[...,:3]*A[...,None],(0,0),7)/(cv2.GaussianBlur(A,(0,0),7)+1e-4)[...,None]; c=np.dstack([cc,c[...,3]]); M=cv2.morphologyEx(A,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(17,17))); M=cv2.morphologyEx(M,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(9,9))); M=(cv2.GaussianBlur(M,(0,0),4)>.5).astype(np.float32)
        c[...,:3]=np.where((A>0)[...,None],c[...,:3],cv2.dilate(c[...,:3],np.ones((15,15)))) ; z=zz; A=M
    luz=(luz-luz[A>0].min())/(np.ptp(luz[A>0])+1e-4)
    # cor: aquecida e puxada para a paleta do papel
    rgb=c[...,:3]; g=rgb.mean(-1,keepdims=True); rgb=g+(rgb-g)*sat; rgb=rgb*np.array([1.03,.97,.82]); 
    if tom is not None: rgb=rgb*(1-tom[1])+np.array(tom[0],float)*(g/ (g[A>0].mean()+1e-4))*tom[1]
    lj=luz+nu(6)*.03; d=.62+.20*(1/(1+np.exp(-(lj-.36)*26)))+.24*(1/(1+np.exp(-(lj-.68)*26))); d=d if not folha else .74+(d-.62)*.70; rgb=rgb*d[...,None]+np.array([26,18,4])*(d[...,None]-.6)
    rgb=np.clip(rgb+nu(14)[...,None]*4+nu(1.2)[...,None]*3,0,255)
    if folha:
        ys_=np.where(A>0)[0]; lar=(A>0).sum(1); mx=lar.max(); y0_=ys_.min(); yt=max(y for y in range(1000) if lar[y]>mx*.42); t_=1/(1+np.exp(-(np.mgrid[:1000,:1000][0]-yt-6)/3.))[...,None]; rgb=rgb*(1-t_)+t_*(np.array([140,98,62.])*d[...,None]*1.05)
    # contornos
    sil=cv2.morphologyEx(A,cv2.MORPH_GRADIENT,cv2.getStructuringElement(2,(11,11)))
    dz=cv2.dilate(z,np.ones((3,3)))-cv2.erode(z,np.ones((3,3))); dz=np.where(cv2.erode(A,np.ones((5,5)))>0,dz,0); e1=(dz>(.010 if folha else .012)).astype(np.float32); e1=cv2.dilate(e1,cv2.getStructuringElement(2,(5,5) if folha else (5,5)))
    if folha: e1=cv2.morphologyEx(e1,cv2.MORPH_OPEN,np.ones((3,3)))*.85; e2=np.zeros_like(e1)
    else:
        nn=no[...,:3]/127.5-1; dn=sum(np.abs(cv2.Sobel(nn[...,i],cv2.CV_32F,1,0,ksize=1))+np.abs(cv2.Sobel(nn[...,i],cv2.CV_32F,0,1,ksize=1)) for i in range(3)); e2=((dn>.7)&(cv2.erode(A,np.ones((5,5)))>0)).astype(np.float32); e2=cv2.dilate(e2,cv2.getStructuringElement(2,(4,4)))*.8
        ga=cv2.cvtColor(np.clip(c[...,:3],0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32); dc=cv2.morphologyEx(ga,cv2.MORPH_GRADIENT,np.ones((3,3))); e2=np.maximum(e2,cv2.dilate(((dc>38)&(cv2.erode(A,np.ones((5,5)))>0)).astype(np.float32),np.ones((3,3)))*.6)
    # hachura
    X,Y=np.meshgrid(np.arange(1000),np.arange(1000)); t=(X*.55+Y+nu(20)*5)%15; ha=((t<3.6)&(lj<.30)&(nu(9,sd=8)>-.5)).astype(np.float32)*A*.55
    if folha: ha=ha*0; r=np.random.default_rng(7); q=np.zeros((1000,1000),np.float32); ys,xs=np.where((A>0)&(lj<.55)); k=r.choice(len(ys),min(len(ys),int(A.sum()/900))); 
    if folha:
        for i in k: x,y=int(xs[i]),int(ys[i]); L=int(r.uniform(9,17)); cv2.ellipse(q,(x,y),(L,int(L*.55)),r.uniform(-20,20),20,160,1.,2 if lj[y,x]>.3 else 3,cv2.LINE_AA)
        ha=q*A*.6
    tinta=np.clip(np.maximum.reduce([torto(sil),torto(e1)*.92,torto(e2),ha]),0,1); tinta=cv2.GaussianBlur(tinta,(0,0),.9)
    al=np.maximum(cv2.GaussianBlur(torto(A),(0,0),.8),torto(sil)); out=rgb*(1-tinta[...,None]*.95)+INK*tinta[...,None]*.95
    # sombra no chão
    ys,xs=np.where(A>0); x0,x1,y1=xs.min(),xs.max(),ys.max(); base=np.where(A[max(0,y1-50):y1].max(0)>0)[0]; bx0,bx1=(base.min(),base.max()) if len(base) else (x0,x1); sw=np.zeros((1000,1000),np.float32); r_=max((bx1-bx0)*.62,(x1-x0)*.30); cv2.ellipse(sw,(int((bx0+bx1)/2+r_*.18),int(y1-6)),(int(r_),int(r_*.20)),0,0,360,1.,-1); sw=cv2.GaussianBlur(sw,(0,0),10)*.42
    a=al+sw*(1-al); o=(out*al[...,None]+np.array([70,38,16])*(sw*(1-al))[...,None])/(a[...,None]+1e-5); R=np.dstack([o,a*255]).clip(0,255).astype(np.uint8)
    ys,xs=np.where(a>.03); R=R[ys.min():ys.max()+1,xs.min():xs.max()+1]; cv2.imwrite(f'pronto/{n}.png',R[...,[2,1,0,3]]); return R
if __name__=='__main__':
    os.makedirs('pronto',exist_ok=True); from PIL import Image
    for f in glob.glob('pronto/*.png'): os.remove(f)
    V=((166,168,112),.90); O=((212,150,92),.86); R_=((196,150,140),.55)
    for n,*_ in json.load(open('lista.json')):
        if n.startswith('k_'): desenha(n,sat=.50 if 'tree' not in n else .4, tom=((142,148,104),.72) if 'tree' in n else None)
        elif 'CommonTree' in n or 'Twisted' in n or 'Bush' in n: desenha(n,folha=True,cachos=True,tom=O if 'Twisted' in n or n=='q_Bush_Common' else V)
        elif 'Pine' in n: desenha(n,folha=True,tom=((142,146,104),.86))
        else: desenha(n,sat=.55)
    L=sorted(glob.glob('pronto/*.png')); W=Image.new('RGB',(8*230,(-(-len(L)//8))*230),'#d9c594')
    for k,f in enumerate(L): i=Image.open(f); i.thumbnail((215,215)); W.paste(i,((k%8)*230+(230-i.width)//2,(k//8)*230+222-i.height),i)
    W.save('folha.jpg',quality=88)
