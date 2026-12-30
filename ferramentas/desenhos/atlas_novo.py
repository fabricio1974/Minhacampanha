# troca no atlas de perto (assets/arvores.webp) as figuras que ganharam desenho novo, e aproveita as células vazias
from PIL import Image; import numpy as np,json,sys,cv2
sys.argv=sys.argv; from icones import T,H,tinta,icone; import icones,glob
VELHO,SAI,JS=sys.argv[1:4]; A=Image.open(VELHO).convert('RGBA'); N=A.copy(); R='rend/pronto/'
def suave(i):                                   # os prédios do KayKit no tom claro e quente do mapa
    a=np.array(i).astype(np.float32); c=a[...,:3]; g=c.mean(-1,keepdims=True); esc=np.clip((g-45)/60,0,1); d=255*(c/255)**.80; m=d.mean(-1,keepdims=True); d=m+(d-m)*.74; d=d*.83+np.array([226,202,156])*.17; a[...,:3]=c*(1-esc)+d*esc; return Image.fromarray(a.clip(0,255).astype(np.uint8))
def alto_de(k): x,y=(k%8)*256,(k//8)*256; a=np.array(A.crop((x,y,x+256,y+256)))[...,3]>150; ys=np.where(a.any(1))[0]; return (np.ptp(ys),ys.max()) if len(ys) else (0,0)
def curto(i,f=.5): b=np.array(i)[...,3]>200; l=b.sum(1); y=max(k for k in range(len(l)) if l[k]>l.max()*.42); c=i.crop((0,0,i.width,y)); t=i.crop((0,y,i.width,i.height)); t=t.resize((i.width,int(t.height*f)),Image.LANCZOS); r=Image.new('RGBA',(i.width,c.height+t.height)); r.paste(c,(0,0)); r.paste(t,(0,c.height)); return r
def poe(k,i,alto,pe):
    b=np.array(i)[...,3]>200; Y,X=np.where(b); e=min(alto/np.ptp(Y),248/np.ptp(X),(pe-2)/max(1,Y.max())); i=i.resize((int(i.width*e),int(i.height*e)),Image.LANCZOS); c=Image.new('RGBA',(256,256)); c.paste(i,(int(128-(X.min()+X.max())/2*e),int(pe-Y.max()*e))); N.paste(c,((k%8)*256,(k//8)*256))
def do3d(k,n,esc=1.): h,p=alto_de(k); i=Image.open(R+n+'.png').convert('RGBA'); i=suave(i) if n[0]=='k' else i; i=curto(i) if 'CommonTree' in n or 'Twisted' in n else i; poe(k,i,h*esc,p)
for k,n in [(1,'q_CommonTree_1'),(3,'q_CommonTree_5'),(5,'q_CommonTree_1'),(6,'q_CommonTree_3')]: do3d(k,n,1.12)
do3d(9,'q_TwistedTree_3',1.05)
for k,n in zip(range(14,20),['q_Pine_1','q_Pine_5','q_Pine_3','q_Pine_5','q_Pine_1','q_Pine_5']): do3d(k,n)
do3d(64,'q_DeadTree_1'); do3d(65,'q_DeadTree_4'); do3d(51,'k_building_tower_B_red',1.02); do3d(103,'k_building_castle_blue',1.12)
# vila de pedra: igreja, sobrado e casa
def junto(L,W=700,Hh=560):
    c=Image.new('RGBA',(W,Hh)); 
    for n,h,x,y in L: i=suave(Image.open(R+n+'.png').convert('RGBA')); b=np.array(i)[...,3]>200; Y=np.where(b.any(1))[0]; e=h/np.ptp(Y); i=i.resize((int(i.width*e),int(i.height*e)),Image.LANCZOS); c.alpha_composite(i,(int(x-i.width/2),int(y-Y.max()*e)))
    return c
h,p=alto_de(104); poe(104,junto([('k_building_church_red',400,360,440),('k_building_home_B_red',260,170,500),('k_building_home_A_red',215,540,520)]),h*1.12,p)
# xilogravuras de Moronobu: pinheiros-negros e salgueiros
for k,n in [(10,'mo0'),(11,'mo35'),(12,'mo88'),(13,'ga22'),(125,'sal0'),(126,'sal2')]: N.paste(Image.open(f'xilo/{n}.png'),((k%8)*256,(k//8)*256))
# rochas das gravuras de Hogenburg
for k,i in [(31,1),(32,3),(33,5)]: T['_r']=(H+'Landforms/Rocks',i); r=Image.fromarray(icone('_r',cx=240,cy=200)); h,p=alto_de(k); poe(k,r,h*1.5,p+4)
poe(127,suave(Image.open(R+'k_building_windmill_red.png').convert('RGBA')),205,238)
N.save(SAI,quality=88,method=6); j=json.load(open(JS)); j['q']['salg']=[125,126]; j['q']['moin']=[127]; json.dump(j,open(SAI.replace('.webp','.json'),'w'),separators=(',',':'))
W=Image.new('RGB',(16*115,8*118),'#d9c594')
for k in range(128): i=N.crop(((k%8)*256,(k//8)*256,(k%8)*256+256,(k//8)*256+256)); i.thumbnail((112,112)); W.paste(i,((k%16)*115,(k//16)*118+4),i)
W.save('atlas_novo.jpg',quality=88)
