# símbolos do mapa de longe: as mesmas construções da cena 3D, passadas para tinta sépia. Uma família só.
import re,sys,numpy as np,cv2
from PIL import Image
import os;src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'arvores3d.py')).read();exec(src[:src.index("L=[(k,i,im) for k,l in G.items()")])
S=256
def rgba(im): a=im[...,3:]/255;return np.dstack([np.where(a>.02,im[...,:3]/np.maximum(a,.02),0),im[...,3]])
def cola(tela,im,x,y,t):
    """cola a figura com a base no ponto (x,y), escala t"""
    im=cv2.resize(im,None,fx=t,fy=t,interpolation=cv2.INTER_AREA);h,w=im.shape[:2];x0=int(x-w/2);y0=int(y-h*.94);a,b=max(0,-y0),max(0,-x0);H=min(h-a,tela.shape[0]-max(0,y0));W=min(w-b,tela.shape[1]-max(0,x0));p=im[a:a+H,b:b+W];d=tela[max(0,y0):max(0,y0)+H,max(0,x0):max(0,x0)+W];k=p[...,3:]/255;d[:]=p+d*(1-k)
def cena(L):
    t=np.zeros((300,360,4),np.float32)
    for im,x,y,e in L: cola(t,sem_sombra(im),x,y,e)
    return t
def sem_sombra(im): a=im[...,3]/255;k=np.clip((a-.62)/.3,0,1);r=im.copy();r[...]=im*(k/np.maximum(a,1e-3)*np.minimum(a,1))[...,None] if False else im;q=np.where(a>1e-3,k/np.maximum(a,1e-3),0);return np.clip(im*q[...,None],0,255)
def tinta(im):
    a=im[...,3:]/255;c=np.where(a>.02,im[...,:3]/np.maximum(a,.02),255);l=(c@np.array([.3,.59,.11],np.float32));l=cv2.erode(l.astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)));esc=np.clip((l-70)/150,0,1)[...,None]
    papel=np.array([247,234,200],np.float32);meio=np.array([204,170,118],np.float32);ink=np.array([52,28,12],np.float32);o=np.where(esc>.5,meio+(papel-meio)*(esc-.5)*2,ink+(meio-ink)*np.clip(esc*2,0,1)**.8)
    verm=np.clip(((c[...,0]-c[...,1]*1.25-c[...,2]*.35)/70),0,1)[...,None]*(l[...,None]>60);o=o*(1-verm*.6)+np.array([168,62,26],np.float32)*verm*.6
    return np.dstack([np.clip(o,0,255),a*255])
def salva(nome,im,mx=172):
    al=im[...,3]>40;y,x=np.where(al);m=9;im=np.pad(im,((20,20),(20,20),(0,0)));y0,y1,x0,x1=y.min()+20-m,y.max()+21+m,x.min()+20-m,x.max()+21+m;im=im[y0:y1,x0:x1];o=tinta(im);a=o[...,3]/255
    h=cv2.GaussianBlur(cv2.dilate(a,np.ones((9,9))),(0,0),4)*.82;p=np.array([240,222,172],np.float32);A=a+h*(1-a);rgb=(o[...,:3]*a[...,None]+p*(h*(1-a))[...,None])/np.maximum(A,1e-3)[...,None]
    r=Image.fromarray(np.dstack([rgb,A*255]).astype(np.uint8),'RGBA');k=min(1,mx/max(r.size));r=r.resize((round(r.width*k),round(r.height*k)),Image.LANCZOS);r.save(f'/home/claude/minhacampanha/assets/marcos/{nome}.webp',quality=92,method=6);return r
def engrossa(im): return cv2.dilate(im,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))*np.array([.9,.88,.84,1],np.float32)
def jinmaku():
    """cortinado de acampamento, com estandarte"""
    s,c=surf();b=172
    for x in(30,72,120,162): tr(c,[(x,b+2),(x,b-62)],5,4,col=INK);tr(c,[(x,b+2),(x,b-62)],2.4,2,col=(170,122,76))
    P=[(24,b-58)]+[(24+i*12,b-58+(3 if i%2 else 0)) for i in range(13)]+[(168,b-58),(168,b-8)]+[(168-i*12,b-8+(4 if i%2 else 0)) for i in range(13)]+[(24,b-8)];face(c,P,(246,236,208),(206,182,134),3)
    for y in(b-46,b-20): tr(c,[(24,y),(168,y)],4,4,col=(120,60,34))
    for x in(60,96,132): c.arc(x,b-33,8,0,7);c.set_source_rgba(*rgb((120,60,34)));c.fill()
    tr(c,[(96,b-60),(96,b-140)],5,4,col=INK);tr(c,[(96,b-60),(96,b-140)],2.4,2,col=(170,122,76));face(c,[(99,b-138),(126,b-134),(124,b-84),(99,b-82)],(214,92,60),(150,52,26),2.6);c.arc(112,b-111,8,0,7);c.set_source_rgba(*rgb((246,236,208)));c.fill()
    return arr(s)
def cratera():
    s,c=surf();b=150
    for i in range(26):
        a=i/26*6.283;r0=60;r1=60+rng.uniform(12,24);tr(c,[(96+r0*math.cos(a),b+r0*.42*math.sin(a)),(96+r1*math.cos(a),b+r1*.44*math.sin(a))],3.2,1.4)
    P=[(96+(62+rng.uniform(-4,5))*math.cos(a),b+(27+rng.uniform(-2,2))*math.sin(a)) for a in np.linspace(0,6.283,26)[:-1]];pol(c,P);c.set_source_rgba(*rgb((226,196,142)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(4);c.stroke()
    P=[(96+(42+rng.uniform(-3,3))*math.cos(a),b+4+(16+rng.uniform(-1,1))*math.sin(a)) for a in np.linspace(0,6.283,22)[:-1]];pol(c,P);c.set_source_rgba(*rgb((70,40,20)));c.fill()
    for x,h in((80,54),(98,76),(114,48)): tr(c,[(x,b-6),(x-6,b-6-h*.35),(x+5,b-6-h*.7),(x-2,b-6-h)],3.6,1.6)
    return arr(s)
h=G['h'];M={'capital':[(G['K'][0],180,270,1.05)],'cidade':[(h[0],110,262,.78),(h[2],248,262,.8),(G['P'][0],180,258,1.0),(h[3],140,282,.76),(h[1],224,284,.74)],'vila':[(h[2],184,236,.92),(h[0],128,266,.98),(h[1],228,274,1.02)],'porto':[(G['N'][0],180,270,1.1)],'fortaleza':[(G['F'][0],180,270,1.05)],'mansao':[(h[3],106,262,.74),(h[3],254,262,.74),(h[2],180,272,1.12)],'templo':[(G['T'][0],180,270,1.1)],'santuario':[(G['I'][0],180,270,1.05)],'torre':[(G['W'][0],180,270,1.05)],'ponte':[(G['B'][0],180,250,1.15)],
 'acampamento':[(jinmaku(),180,270,1.05)],'arvore':[(G['S'][0],180,270,1.1)],'ruina':[(G['R'][1],98,266,.72),(G['R'][0],182,268,1.02),(G['R'][1],262,274,.66),(G['a'][0],134,284,.4),(G['a'][1],228,286,.38)],'masmorra':[(G['M'][0],180,270,1.1)],'covil':[(G['O'][0],180,270,1.1)],'cratera':[(cratera(),180,250,1.1)],'batalha':[(engrossa(G['E'][0]),180,270,1.1)],'cemiterio':[(G['G'][0],180,270,1.1)],'marco':[(G['L'][0],180,270,1.05)]}
for e in('pedra','marmore','areia','rocha','feerica','gigante','tendas','gelo','fungos','madeira'): M[e+'-g']=[(G['cid_'+e][0],180,270,1.05)];M[e+'-p']=[(G['cid_'+e][1],180,270,1.12)]
M['subterranea']=[(G['M'][0],180,270,1.12),(G['cogu'][1],92,282,.5),(G['cogu'][0],270,284,.46)]
W=9;o=Image.new('RGB',(W*170,6*190),(228,205,155))
for i,(k,v) in enumerate(sorted(M.items())):
    r=salva(k,cena(v));q=r.copy();q.thumbnail((150,150));o.paste(q,(i%W*170+10,i//W*190+5),q);q=r.copy();q.thumbnail((44,44),Image.LANCZOS);o.paste(q,(i%W*170+120,i//W*190+140),q)
o.save('marcos.png')
