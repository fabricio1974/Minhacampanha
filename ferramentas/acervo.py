# leva as imagens escolhidas do Drive para o mundo de exemplo: busto quadrado (rosto) + figura inteira para gente; imagem única para lugares
import json,os,sys
import numpy as np, cv2
from PIL import Image, ImageOps
D='/home/claude/minhacampanha/data/';ex=json.load(open(D+'exemplo.json'))
# id: (arquivo, x, y, lado do busto, tingir fundo branco, guardar figura inteira)
GENTE={
'ex-aiko':('exp-par-06',150,170,480,0,1),'ex-daigo':('pin-npc-18',360,110,600,0,1),
'ex-kagerou-n0':('npc-anciao__opcao2',190,125,380,1,1),'ex-kagerou-n1':('mnd-cot-07',160,28,410,1,1),'ex-kagerou-n2':('pin-npc-12',140,60,370,0,1),
'ex-torres-n0':('cri-autômato__opcao1',178,34,360,0,1),'ex-porto-cinza-n0':('exp-npc-22',150,24,310,0,1),'ex-fortaleza-passo-n0':('mnd-cot-03',215,310,350,1,1),
'ex-portal-branco-n0':('mnd-exo-01',165,12,390,0,1),'ex-amoreiras-n0':('pin-mani-07',230,0,640,2,1),
'ex-shirogane-n0':('exp-npc-15',110,30,370,0,1),'ex-shirogane-n1':('exp-par-16',130,20,490,0,1),'ex-kurogane-n0':('npc-crianca-vila__opcao2',205,152,308,0,0),
'ex-sem-voz-n0':('mnd-cot-13',300,14,430,2,1),'ex-boca-oni-n0':('add-02__opcao1',130,20,580,0,1),
'ex-mizukagami-n0':('exp-par-17',270,390,560,0,1),'ex-mizukagami-n1':('exp-npc-20',180,110,570,0,1),'ex-mil-portoes-n0':('exp-par-19',100,190,640,0,1),
'ex-naniwa-n0':('add-19__opcao1',212,52,420,0,1),'ex-kumoyama-n0':('mnd-cot-14',340,105,390,1,1),'ex-akashima-n0':('exp-par-02',180,30,370,0,1),
'ex-grande-fogueira-n0':('npc-anciã__opcao2',90,14,400,0,1)}
# id: (arquivo, foco vertical em % para os recortes)
LUGAR={
'ex-galerias':('pin-lugar-27',62),'ex-porto-cinza':('loc-farol__opcao2',18),'ex-fortaleza-passo':('exp-reg-18',50),'ex-numazawa':('pin-cena-20',52),
'ex-shirogane':('exp-cid-13',50),'ex-shirogane-l0':('exp-cid-11',60),'ex-ultima-lanterna':('exp-cid-14',50),'ex-corvos':('exp-reg-14',28),
'ex-sem-voz':('exp-reg-03',20),'ex-boca-oni':('exp-ave-06',50),'ex-mizukagami-l0':('loc-festa__opcao1',34),'ex-mil-portoes':('pin-lugar-05',46),
'ex-naniwa':('loc-ilha__opcao2',60),'ex-cedro-avo':('exp-cri-09',45),'ex-kumoyama':('exp-ave-09',45),'ex-dragao-cego':('exp-ave-16',70),
'ex-akashima':('loc-rochedo__opcao2',34),'ex-akashima-l0':('pin-lugar-08',50),'ex-cem-velas':('pin-cena-15',45),'ex-enkyo':('loc-ruinas__opcao1',38),
'ex-cinza-quente':('exp-reg-02',50),'ex-sete-lanternas':('loc-porto__opcao2',45),'ex-kagerou-l0':('loc-forja__opcao2',55),
'ex-geada':('exp-reg-10',35),'ex-espelho':('exp-reg-07',50),'ex-ligas':('loc-navio__opcao1',45),'ex-brasa':('exp-cri-10',45),'ex-tengu':('cri-aves__opcao1',25),
'ex-nevoa':('pin-cri-13',45),'ex-cinzas':('pin-lugar-45',50)}
def abrir(a): return ImageOps.exif_transpose(Image.open(f'drive/{a}.jpg')).convert('RGB')
PAPEL=np.array([233,214,176],np.float32)/255
def tingir(im,forte=False):
    "o branco do fundo vira papel; a figura fica como está"
    a=np.array(im);h,w=a.shape[:2];m=np.zeros((h+2,w+2),np.uint8);b=a.copy()
    for x in range(0,w,6):
        for y in (0,h-1):
            if b[y,x].min()>222 and not m[y+1,x+1]: cv2.floodFill(b,m,(x,y),0,(3,)*3,(3,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY)
    for y in range(0,h,6):
        for x in (0,w-1):
            if b[y,x].min()>222 and not m[y+1,x+1]: cv2.floodFill(b,m,(x,y),0,(3,)*3,(3,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY)
    # bolsões de fundo presos entre fios de cabelo e dobras: branco puro, liso, a poucos pixels do fundo já achado
    F=m[1:-1,1:-1];br=((a.min(2)>247)&(F==0)).astype(np.uint8);nc,rot,est,_=cv2.connectedComponentsWithStats(br,connectivity=4);perto=cv2.dilate(F,np.ones((25,25),np.uint8))
    for c in range(1,nc):
        if est[c,4]>(350 if forte else 1e9) or est[c,4]>12 and (perto[rot==c]>0).mean()>.25: F[rot==c]=255
    k=cv2.GaussianBlur(cv2.dilate(m[1:-1,1:-1],np.ones((3,3),np.uint8)),(0,0),1.2).astype(np.float32)[...,None]/255
    # nas bordas, onde ainda há branco misturado, multiplica também
    return Image.fromarray((a*(1-k)+a*PAPEL*k).clip(0,255).astype(np.uint8))
def gravar(im,nome,q): im.save(D+'exemplo/'+nome,quality=q,method=6);return 'data/exemplo/'+nome
def achar(i):
    for g in('lugares','dominios','fichas'):
        for o in ex[g]:
            if o['id']==i: return o
            for s in o.get('npcs',[])+o.get('locais',[]):
                if s['id']==i: return s
    raise SystemExit('não achei '+i)
tot=0
for i,(a,x,y,s,t,inteira) in GENTE.items():
    im=abrir(a);im=tingir(im,t==2) if t else im;W,H=im.size;s=min(s,W-x,H-y);r=im.crop((x,y,x+s,y+s));L=min(640,max(s,480));r=r.resize((L,L),Image.LANCZOS)
    o=achar(i);n=i[3:];o['imgs']=[dict(id=gravar(r,f'g-{n}.webp',84))]
    if inteira: im.thumbnail((1100,1400),Image.LANCZOS);o['imgs'].append(dict(id=gravar(im,f'g-{n}-inteira.webp',80)))
for i,(a,f) in LUGAR.items():
    im=abrir(a);im.thumbnail((1400,1500),Image.LANCZOS);o=achar(i);n=i[3:];d=dict(id=gravar(im,f'l-{n}.webp',80))
    if f!=50: d['foco']=f
    o['imgs']=[d]+[m for m in o.get('imgs',[]) if '/l-' not in m['id'] and '/g-' not in m['id']]
json.dump(ex,open(D+'exemplo.json','w'),ensure_ascii=False,separators=(',',':'))
fs=[f for f in os.listdir(D+'exemplo') if f[:2] in('g-','l-')];print(len(fs),sum(os.path.getsize(D+'exemplo/'+f) for f in fs)//1024,'KB; exemplo todo',sum(os.path.getsize(D+'exemplo/'+f) for f in os.listdir(D+'exemplo'))//1024,'KB')
