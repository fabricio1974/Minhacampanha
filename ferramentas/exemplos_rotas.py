# estradas de exemplo: o caminho mais fácil no relevo real, e rotas de navio longe da costa
import numpy as np,cv2,os,json,sys
from PIL import Image
from skimage.graph import MCP_Geometric
B='/home/claude/minhacampanha/data/d/8/';X0,X1,Y0,Y1=218,234,90,107
W=np.zeros(((Y1-Y0)*256,(X1-X0)*256),np.float32)
for x in range(X0,X1):
    for y in range(Y0,Y1):
        f=f'{B}{x}_{y}.webp'
        if os.path.exists(f): a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)[2:258,2:258];W[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]
terra=W>0;H=cv2.GaussianBlur(W,(0,0),1.0);gx=cv2.Sobel(H,cv2.CV_32F,1,0,scale=1/8);gy=cv2.Sobel(H,cv2.CV_32F,0,1,scale=1/8);inc=np.hypot(gx,gy)/500
cr=(1+(inc/.045)**1.6+np.clip(H-500,0,None)/500).astype(np.float32);cr[~terra]=90
def px(lo,la): s=np.sin(np.radians(la));return ((.5-np.log((1+s)/(1-s))/(4*np.pi))*65536-Y0*256,(lo+180)/360*65536-X0*256)
def ge(r,c): X=(c+.5+X0*256)/65536;Y=(r+.5+Y0*256)/65536;return [round(float(X*360-180),4),round(float(np.degrees(np.arctan(np.sinh(np.pi*(1-2*Y))))),4)]
import pickle;leito=np.zeros(W.shape,np.uint8)
for q,w,f in pickle.load(open('grid/r1.pkl','rb')):
    q=np.asarray(q);w=np.asarray(w)
    if w.max()<1.6: continue
    p=np.c_[q[:,0]*65536-X0*256,q[:,1]*65536-Y0*256];k=w>1.4
    if k.sum()>1: cv2.polylines(leito,[np.round(p[k]*16).astype(np.int32)],False,1,1,shift=4)
for n,gl in pickle.load(open('grid/lakes.pkl','rb')).items():
    for p in getattr(gl,'geoms',[gl]): cv2.fillPoly(cr,[np.round(np.array([[px(*q)[1],px(*q)[0]] for q in p.exterior.coords])*16).astype(np.int32)],160.,shift=4)
cr[leito>0]+=7;dr=cv2.distanceTransform((leito==0).astype(np.uint8),cv2.DIST_L2,5)
d=cv2.distanceTransform((~terra).astype(np.uint8),cv2.DIST_L2,5);cm=(1+14*np.exp(-d/5)).astype(np.float32);cm[terra]=4000
def rota(ps,mar=False):
    C=cm if mar else cr;out=[]
    for a,b in zip(ps,ps[1:]):
        p,q=[tuple(int(round(v)) for v in px(*t)) for t in(a,b)];r0,r1=min(p[0],q[0])-160,max(p[0],q[0])+160;c0,c1=min(p[1],q[1])-160,max(p[1],q[1])+160;r0,c0=max(0,r0),max(0,c0);m=MCP_Geometric(C[r0:r1,c0:c1]);m.find_costs([(p[0]-r0,p[1]-c0)],[(q[0]-r0,q[1]-c0)]);t=[(i+r0,j+c0) for i,j in m.traceback((q[0]-r0,q[1]-c0))]
        k=np.array([[c,r] for r,c in t],np.float32);k=np.stack([cv2.GaussianBlur(k[:,i:i+1],(1,9),2).ravel() for i in(0,1)],1);k[0]=(p[1],p[0]);k[-1]=(q[1],q[0]);s=cv2.approxPolyDP(k.reshape(-1,1,2),1.6 if not mar else 2.5,False).reshape(-1,2);g=[ge(y,x) for x,y in s];g[0]=list(a);g[-1]=list(b);out+=g if not out else g[1:]
    return out
if __name__=='__main__':
    ex=json.load(open('exemplo_base.json'))
    LIVRE=dict(capital=5,cidade=4,porto=3,vila=3,fortaleza=3,templo=3)
    for l in ex['lugares']:
        r,c=map(int,px(*l['p']));f=LIVRE.get(l['tipo'],0)
        if f:
            best=None
            for dy in range(-16,17):
                for dx in range(-16,17):
                    a,b=r+dy,c+dx;e=(dx*dx+dy*dy)**.5
                    if e>16 or W[a,b]<1: continue
                    mar=float(d[a,b]);v=min(dr[a,b],f)*3-e*.55-min(inc[a,b],.3)*30-(0 if l['tipo']=='porto' or W[max(0,a-3):a+4,max(0,b-3):b+4].min()>0 else 8)-(0 if l['tipo']!='porto' else 0 if (W[max(0,a-3):a+4,max(0,b-3):b+4]<=0).any() else 9)
                    if best is None or v>best[0]: best=(v,a,b)
            l['p']=ge(best[1],best[2])
        r,c=px(*l['p']);print(l['nome'],l['p'],round(float(dr[int(r),int(c)]),1),round(float(W[int(r),int(c)])),'m',round(float(inc[int(r),int(c)]),2))
    P={l['id']:l['p'] for l in ex['lugares']}
    for r in ex['rotas']: r['pts']=rota([P[i] if isinstance(i,str) else i for i in r.pop('por')],r['tipo']=='maritima');print(r['nome'],len(r['pts']))
    for l in ex['lugares']:
        f=l['id'][3:]+'.webp'
        if os.path.exists('/home/claude/minhacampanha/data/exemplo/'+f): l['imgs']=[dict(id='data/exemplo/'+f)]
    # depois deste: exemplo_terras.py, reinos.py e capas.py
    json.dump(ex,open('/home/claude/minhacampanha/data/exemplo.json','w'),ensure_ascii=False,separators=(',',':'));print(os.path.getsize('/home/claude/minhacampanha/data/exemplo.json')//1024,'KB')
