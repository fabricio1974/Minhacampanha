# fronteiras do mundo de exemplo: cada reino cresce a partir das suas cidades e para nas serras, nos rios largos e no vizinho
import numpy as np,cv2,json,heapq,math,random
from PIL import Image
A='/home/claude/minhacampanha/data/exemplo.json';Hm=np.array(Image.open('/home/claude/minhacampanha/data/alto.webp').convert('RGB'))[...,0].astype(np.float32)*12;H,W=Hm.shape;GX,GY,GN=52/64,21/64,1/8192
def px(lo,la): r=math.radians(la);return ((lo+180)/360-GX)/GN-.5,((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2-GY)/GN-.5
def ge(x,y): X=GX+(x+.5)*GN;Y=GY+(y+.5)*GN;return [round(X*360-180,4),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*Y)))),4)]
def crescer(ex):
    L={l['id'][3:]:l['p'] for l in ex['lugares']};S={'cinzas':['kagerou','amoreiras','fortaleza-passo','porto-cinza'],'geada':['shirogane','kurogane','corvos'],'espelho':['mizukagami','mil-portoes'],'ligas':['akashima','cem-velas','matsuba'],'brasa':['enkyo','caldeira','cinza-quente','sete-lanternas']}
    alvo={'cinzas':1.15,'geada':1.35,'espelho':1.0,'ligas':1.05,'brasa':1.25};gy,gx=np.gradient(cv2.GaussianBlur(Hm,(0,0),1.1));inc=np.hypot(gx,gy);mar=Hm<=0;r=np.random.default_rng(4);ru=cv2.GaussianBlur(r.normal(size=(H,W)).astype(np.float32),(0,0),5);ru/=ru.std()
    custo=1+inc/55+np.maximum(0,Hm-700)/260+mar*3.2+np.clip(ru,-1,2)*.35;custo=np.maximum(custo,.35);D=np.full((H,W),1e9,np.float32);dono=np.zeros((H,W),np.uint8);fila=[];area={};lim={}
    for k,(n,c) in enumerate(S.items(),1):
        d=next(x for x in ex['dominios'] if x['id']=='ex-'+n);p=np.array([px(*q) for q in d['pts']],np.float32);lim[k]=cv2.contourArea(p)*alvo[n];area[k]=0
        for q in c: x,y=map(int,map(round,px(*L[q])));heapq.heappush(fila,(0.,y,x,k))
    while fila:
        d,y,x,k=heapq.heappop(fila)
        if dono[y,x] or area[k]>lim[k]: continue
        dono[y,x]=k;area[k]+=.35 if mar[y,x] else 1
        for a,b,e in((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.41),(1,-1,1.41),(-1,1,1.41),(-1,-1,1.41)):
            i,j=y+a,x+b
            if 0<=i<H and 0<=j<W and not dono[i,j]: heapq.heappush(fila,(d+e*float(custo[i,j]),i,j,k))
    for k,n in enumerate(S,1):
        m=(dono==k).astype(np.float32);m=cv2.GaussianBlur(cv2.resize(m,None,fx=4,fy=4,interpolation=cv2.INTER_LINEAR),(0,0),5.5);cs,_=cv2.findContours((m>.42).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(cs,key=cv2.contourArea);e=2.
        while True:
            q=cv2.approxPolyDP(c,e,True)[:,0]
            if len(q)<=34: break
            e*=1.12
        d=next(x for x in ex['dominios'] if x['id']=='ex-'+n);d['pts']=[ge(a/4-.375,b/4-.375) for a,b in q.tolist()];print(n,len(q),round(area[k]))
    for d in ex['dominios']:
        if d['id'][3:] in S: continue
        P=np.array(d['pts']);c=P.mean(0);rr=random.Random(d['id']);n=17;ang=np.arctan2(P[:,1]-c[1],P[:,0]-c[0]);R=np.hypot(P[:,0]-c[0],P[:,1]-c[1]);o=np.argsort(ang);f=[rr.uniform(0,6.28) for _ in range(3)];Q=[]
        for i in range(n):
            a=-math.pi+6.2832*i/n;b=np.interp(a,ang[o],R[o],period=2*math.pi);b*=1+.13*math.sin(2*a+f[0])+.11*math.sin(3*a+f[1])+.10*math.sin(5*a+f[2])+rr.uniform(-.06,.06);Q.append([round(float(c[0]+b*math.cos(a)),4),round(float(c[1]+b*math.sin(a)),4)])
        d['pts']=Q
if __name__=='__main__':
    ex=json.load(open(A));velho={d['id']:d['pts'] for d in json.load(open('/home/claude/work/exemplo_v1.json'))['dominios']};soma=lambda p:round(sum(a+b for a,b in p),2)
    for d in ex['dominios']: d['pts']=velho[d['id']]
    crescer(ex)
    for d in ex['dominios']: d['era']=soma(velho[d['id']])
    json.dump(ex,open(A,'w'),ensure_ascii=False,separators=(',',':'))
