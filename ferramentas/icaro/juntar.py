# junta o que o Ícaro sabe (saber.py) com o terreno (data/): traça as estradas pelo caminho mais fácil no relevo, os barcos longe da costa e o arco do Círculo.
# rodar depois de saber.py: python3 ferramentas/icaro/juntar.py   (pode repetir: parte sempre do campo `por`)
import json,os,math,numpy as np,cv2
from PIL import Image
from skimage.graph import MCP_Geometric
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..');F=f'{R}/mundos/icaro/mundo.json';D=f'{R}/mundos/icaro/data/d';A=json.load(open(F));C=json.load(open(f'{R}/ferramentas/icaro/coordenadas.json'))
# tiles existentes em cada nivel
def grade(z,b):
    n=2**z*256;s=lambda la:(.5-math.log((1+math.sin(math.radians(la)))/(1-math.sin(math.radians(la))))/(4*math.pi));x0,x1=int((b[0]+180)/360*2**z),int((b[2]+180)/360*2**z);y0,y1=int(s(b[3])*2**z),int(s(b[1])*2**z);W=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            f=f'{D}/{z}/{x}_{y}.webp'
            if os.path.exists(f): a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)[2:258,2:258];W[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a[...,0]*256+a[...,1]
    px=lambda p:((s(p[1])*n-y0*256),((p[0]+180)/360*n-x0*256));ge=lambda r,c:[round((c+x0*256)/n*360-180,5),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*(r+y0*256)/n)))),5)]
    return W,px,ge,40075016/n*.8
def tracar(ps,mar,z,leve):
    lo=[p[0] for p in ps];la=[p[1] for p in ps];f=.12 if z==10 else .5;W,px,ge,cel=grade(z,(min(lo)-f,min(la)-f,max(lo)+f,max(la)+f));terra=W>0
    if mar: d=cv2.distanceTransform((~terra).astype(np.uint8),cv2.DIST_L2,5);C_=(1+18*np.exp(-d*cel/900)).astype(np.float32);C_[terra]=3000
    else:
        H=cv2.GaussianBlur(W,(0,0),.9);gx=cv2.Sobel(H,cv2.CV_32F,1,0,scale=1/8);gy=cv2.Sobel(H,cv2.CV_32F,0,1,scale=1/8);inc=np.hypot(gx,gy)/cel;C_=(1+(inc/(.09 if leve else .06))**1.5+np.clip(H-700,0,None)/600).astype(np.float32);C_[~terra]=400
        b=cv2.erode(terra.astype(np.uint8),np.ones((3,3),np.uint8));C_[(b==0)&terra]+=3
    o=[]
    for a,b in zip(ps,ps[1:]):
        p,q=[tuple(int(v) for v in px(t)) for t in(a,b)];m=MCP_Geometric(C_);m.find_costs([p],[q]);k=np.array([[c+.5,r+.5] for r,c in m.traceback(q)],np.float32)
        if len(k)>4: k=np.stack([cv2.GaussianBlur(k[:,i:i+1],(1,7 if not mar else 21),1.5 if not mar else 5).ravel() for i in(0,1)],1)
        i,j=px(a),px(b);k[0]=(i[1],i[0]);k[-1]=(j[1],j[0]);s=cv2.approxPolyDP(k.reshape(-1,1,2).astype(np.float32),.55 if not mar else 1.2,False).reshape(-1,2);g=[ge(float(y),float(x)) for x,y in s];g[0]=list(a);g[-1]=list(b);o+=g if not o else g[1:]
    return o
P={l['nome']:l['p'] for l in A['lugares']}
# ---- lugares: o que muda no mapa
T={'ic-taygetos':dict(tipo='texto',visivel='medio',tam=1.25,p=[22.352,36.99]),'ic-garganta-do-viros':dict(tipo='texto',visivel='perto',tam=.7),'ic-antikythera':dict(tipo='texto',visivel='medio',tam=.6),'ic-kythira':dict(nome='Chora de Kythira',tam=.8),
 'ic-areopoli':dict(visivel='medio'),
 'ic-vathia':dict(tam=1.2,destaque=True,visivel='longe',planta=dict(tamanho=1.25,estilo='mani')),'ic-gythio':dict(planta=dict(estilo='cidade',tamanho=1.9,porto=True)),'ic-ruinas-de-vathia':dict(planta=dict(antiga=False,tamanho=.32,campos=False)),'ic-mystras':dict(planta=dict(antiga=False,tamanho=.8,campos=False)),'ic-teatro-das-flores':dict(tam=.55,planta=dict(tipo='nada')),
 'ic-alexandria':dict(planta=dict(estilo='egito',tamanho=1.9,porto=True)),'ic-cairo':dict(planta=dict(estilo='egito',tamanho=1.6)),'ic-roseta':dict(planta=dict(estilo='egito')),'ic-atenas':dict(planta=dict(estilo='cidade',tamanho=1.3)),'ic-kalamata':dict(planta=dict(estilo='cidade',porto=True,tamanho=1.15))}
for l in A['lugares']:
    for k,v in T.get(l['id'],{}).items(): l[k]=v
for r in A['rotas']:
    if r['nome']=='Barco de Kythira': r['por']=['Neapoli','Agia Pelagia (Kythira)']
COR={'ic-d-mani-de-dentro':'#b5742a','ic-d-mani-de-fora':'#5f7038','ic-d-mani-de-baixo':'#3c5f86'}
for d in A['dominios']: d['cor']=COR.get(d['id'],d['cor']);d['leve']=.55
onde=lambda n: P[n] if n in P and n not in('Taygetos','Garganta do Viros') else C[n] if n in C else C[{'Chora de Kythira':'Kythira (Chora)','Kythira':'Kythira (Chora)'}[n]]
for r in A['rotas']:
    if not r.get('por'): continue
    ps=[onde(n) for n in r['por']]
    if 'Círculo' in r['nome']:
        r['tipo']='circulo';(a,b),(c,d)=ps;q=[]                     # um arco, para não passar por barco
        for i in range(41): t=i/40;h=math.sin(math.pi*t)*1.15;q.append([round(a+(c-a)*t+h*.75,4),round(b+(d-b)*t+h*.62,4)])
        r['pts']=q;r.pop('circulo',None)
    else: longe=max(math.dist(a,b) for a,b in zip(ps,ps[1:]))>1.2;r['pts']=tracar(ps,r['tipo']=='maritima',9 if r['tipo']=='maritima' and not longe else 10 if r['tipo']!='maritima' else 8,r['tipo']=='trilha')
    print(r['nome'],r['tipo'],len(r['pts']))
T_=json.dumps(A,ensure_ascii=False,separators=(',',':'));T_=T_.replace('[[Kythira]]','[[Casa da Theodora|Kythira]]');open(F,'w').write(T_);print(os.path.getsize(F)//1024,'KB')
