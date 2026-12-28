# vinhetas a nanquim: estados vazios e bustos de quem ainda não tem retrato. Transparente, tinta sépia com um toque de ferrugem.
import numpy as np,cairocffi as cairo,math
from PIL import Image
src=open('/home/claude/work/arvores3d.py').read();exec(src[:src.index("V=[((190,188,120)")])
rng=np.random.default_rng(5);PAP=(247,235,204);SOM=(214,184,134);FER=(168,62,26);D='/home/claude/minhacampanha/assets/'
def tela(w,h,k=2.2):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,int(w*k),int(h*k));c=cairo.Context(s);c.scale(k,k);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND);return s,c
def curva(P,n=14,fecha=False):
    q=[np.array(p,float) for p in P];m=len(q);O=[]
    for i in range(m if fecha else m-1):
        g=(lambda j:q[j%m]) if fecha else (lambda j:q[min(max(j,0),m-1)]);a,b,c_,d=g(i-1),g(i),g(i+1),g(i+2)
        for t in np.linspace(0,1,n,endpoint=False): O.append(.5*(2*b+(-a+c_)*t+(2*a-5*b+4*c_-d)*t*t+(-a+3*b-3*c_+d)*t**3))
    O.append(q[0] if fecha else q[-1]);return O
def forma(c,P,cor=PAP,cor2=None,w=2.4,suave=True,luz=None):
    Q=curva(P,10,True) if suave else [np.array(p,float) for p in P]+[np.array(P[0],float)];xs=[p[0] for p in Q];ys=[p[1] for p in Q];pol(c,Q)
    if cor2: g=cairo.LinearGradient(min(xs),min(ys),max(xs),max(ys));g.add_color_stop_rgba(0,*rgb(cor));g.add_color_stop_rgba(1,*rgb(cor2));c.set_source(g)
    else: c.set_source_rgba(*rgb(cor))
    c.fill();tr(c,Q,w,w);return Q
def risca(c,Q,ang=.9,passo=5,lado=.5,al=.6,w=1.1):
    """hachura na metade direita de baixo, presa à forma"""
    xs=[p[0] for p in Q];ys=[p[1] for p in Q];x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys);c.save();pol(c,Q);c.clip()
    for i in range(int((x1-x0+y1-y0)/passo)):
        d=i*passo;x=x0+(x1-x0)*lado+d*.75;y=y1+4
        l=(y1-y0)*rng.uniform(.35,.8);tr(c,[(x,y),(x+l*math.cos(-ang)*.55,y-l)],w,w*.5,al=al)
    c.restore()
def linha(c,P,w=2.2,w2=None,col=INK,al=.95,n=12): tr(c,curva(P,n),w,w2 or w*.6,col=col,al=al)
def poe(s,nome,w,h):
    a=np.frombuffer(s.get_data(),np.uint8).reshape(s.get_height(),s.get_stride()//4,4)[:,:s.get_width()].astype(np.float32);al=np.maximum(a[...,3:],1);im=np.dstack([np.clip(a[...,[2,1,0]]/al*255,0,255),a[...,3]]).astype(np.uint8);Image.fromarray(im,'RGBA').resize((w,h),Image.LANCZOS).save(D+nome,quality=90,method=6)
def chao(c,x,y,rx):
    for i in range(7): dx=rng.uniform(-.9,.5)*rx;l=rng.uniform(.2,.6)*rx;tr(c,[(x+dx,y+rng.uniform(-1,7)),(x+dx+l,y+rng.uniform(-1,7))],1.4,.7,al=.5)
def chaleira():
    s,c=tela(240,180);chao(c,120,160,80)
    for a in(-1,0,1): forma(c,[(120+a*30-20,158),(120+a*34+16,146),(120+a*34+20,152),(120+a*30-14,165)],(150,100,60),(92,56,32),2.2,False)
    for x,h in((96,26),(112,36),(130,32),(146,22)): forma(c,[(x-8,152),(x-5,152-h*.5),(x,152-h),(x+7,152-h*.45),(x+8,152)],(232,150,70),FER,1.8)
    Q=forma(c,[(74,112),(78,88),(100,76),(140,76),(162,88),(166,112),(150,130),(120,134),(90,130)],(120,96,76),(58,40,28),2.8)
    for y in(94,102,110,118): 
        for x in range(84,160,9): c.arc(x+(y%4),y,1.4,0,7);c.set_source_rgba(*rgb(PAP,.55));c.fill()
    forma(c,[(162,96),(182,84),(192,74),(196,80),(184,98),(165,110)],(120,96,76),(70,48,34),2.4);forma(c,[(98,78),(104,70),(136,70),(142,78)],(140,112,88),(80,58,42),2.2,False);c.arc(120,66,4.5,0,7);c.set_source_rgba(*rgb((80,58,42)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2);c.stroke()
    linha(c,[(88,82),(84,44),(120,26),(156,44),(152,82)],3.4,3.4);linha(c,[(120,26),(120,4)],2.2,2.2);linha(c,[(196,72),(204,58),(196,46),(206,32),(200,20)],2.2,1,al=.7);poe(s,'vazios/chaleira.webp',360,270)
def porta():
    s,c=tela(240,180);chao(c,120,166,78);forma(c,[(54,26),(186,26),(200,40),(40,40)],(150,104,64),(96,60,34),2.6,False);[tr(c,[(56+i*13,28),(48+i*14.5,39)],1.3,1,al=.7) for i in range(11)]
    for x in(58,172): forma(c,[(x,40),(x+11,40),(x+11,164),(x,164)],(176,126,80),(110,70,40),2.6,False)
    forma(c,[(69,46),(172,46),(172,164),(69,164)],(64,38,22),(36,20,10),2.2,False);forma(c,[(106,164),(116,130),(130,118),(172,112),(172,164)],(240,190,96),(214,140,60),0.1,False)
    forma(c,[(69,46),(112,50),(112,160),(69,164)],PAP,SOM,2.4,False)
    for k in(.25,.5,.75): tr(c,[(69,46+118*k),(112,50+110*k)],2,2)
    for k in(.33,.67): x=69+43*k;tr(c,[(x,46+4*k),(x,164-4*k)],2,2)
    forma(c,[(118,60),(126,58),(130,64),(130,88),(126,94),(118,94),(114,88),(114,64)],(236,150,80),FER,2);tr(c,[(122,46),(122,58)],1.8,1.8);[tr(c,[(115,y),(129,y)],1.2,1.2,al=.7) for y in(68,76,84)]
    linha(c,[(168,112),(176,140),(170,164)],1.4,.8,al=.5);poe(s,'vazios/porta.webp',360,270)
def cartaz():
    s,c=tela(240,180);chao(c,120,170,60)
    for x in(66,164): forma(c,[(x,20),(x+10,18),(x+10,172),(x,172)],(170,122,78),(104,66,38),2.6,False)
    forma(c,[(46,22),(120,8),(194,22),(190,32),(120,19),(50,32)],(150,104,64),(96,60,34),2.6,False);forma(c,[(60,46),(180,46),(180,138),(60,138)],(196,148,96),(140,94,56),2.4,False);[tr(c,[(62,y),(178,y+1)],1.3,1.1,al=.55) for y in(66,88,112)]
    Q=forma(c,[(78,54),(132,52),(134,128),(124,124),(112,131),(98,125),(80,130)],PAP,(226,200,150),2.4,False);[tr(c,[(86,y),(126-rng.uniform(0,14),y)],1.8,1.2,al=.8) for y in(94,102,110,117)];forma(c,[(94,70),(98,62),(106,60),(114,62),(118,70),(115,80),(106,86),(97,80)],(206,120,82),(150,66,40),1.9)
    for k in(-1,1): forma(c,[(106+k*7,62),(106+k*11,55),(106+k*10,64)],PAP,SOM,1.4,False);tr(c,[(106+k*3,69),(106+k*9,66)],2.1,1.4);c.arc(106+k*5.5,72,1.4,0,7);c.set_source_rgba(*rgb(INK));c.fill();tr(c,[(106+k*3.5,81),(106+k*3.5,77)],1.9,1)
    linha(c,[(100,80),(106,79),(112,80)],1.6,1.4)
    forma(c,[(142,60),(170,62),(168,98),(144,96)],(236,214,170),SOM,2,False);[tr(c,[(147,y),(164,y+1)],1.5,1.1,al=.75) for y in(70,77,84)];c.arc(157,91,4,0,7);c.set_source_rgba(*rgb(FER));c.fill()
    for x,y in((106,56),(156,64)): c.arc(x,y,2.6,0,7);c.set_source_rgba(*rgb(FER));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.3);c.stroke()
    linha(c,[(134,128),(140,120),(137,112)],1.8,1.2);poe(s,'vazios/cartaz.webp',360,270)
def shamisen():
    s,c=tela(240,180);chao(c,110,168,80);c.save();c.translate(108,96);c.scale(.88,.88);c.rotate(math.pi-.95)
    forma(c,[(-96,-6),(40,-5),(40,5),(-96,6)],(120,76,44),(74,44,24),2.4,False);forma(c,[(-118,-5),(-96,-8),(-96,8),(-114,10),(-122,4)],(120,76,44),(74,44,24),2.4);[(tr(c,[(-108+i*7,-6),(-111+i*7,-19)],5,4,col=INK),tr(c,[(-108+i*7,-6),(-111+i*7,-18)],2.4,2,col=PAP)) for i in(0,1)];tr(c,[(-105,7),(-107,20)],5,4,col=INK);tr(c,[(-105,7),(-107,19)],2.4,2,col=PAP)
    Q=forma(c,[(36,-30),(58,-36),(84,-34),(92,-20),(94,0),(92,20),(84,34),(58,36),(36,30),(30,0)],(250,240,214),(222,194,144),3);forma(c,[(40,-31),(46,-34),(46,34),(40,31)],(150,104,64),(96,60,34),1.6,False);[tr(c,[(-100,y*.7),(82,y)],1.1,1.1,al=.85) for y in(-4,0,4)];tr(c,[(70,-10),(70,10)],4,4);c.restore()
    forma(c,[(146,128),(184,112),(190,124),(172,138),(160,160),(148,156)],(244,226,184),SOM,2.4,False);linha(c,[(46,48),(46,24),(60,20),(60,44)],2.4,2.4);[c.save() or c.translate(x,y) or c.rotate(-.4) or c.scale(1,.72) or c.arc(0,0,6,0,7) or c.restore() or c.set_source_rgba(*rgb(FER)) or c.fill() for x,y in((41,49),(55,45))];linha(c,[(90,40),(90,20)],2.2,2.2);c.save();c.translate(85.500,41);c.rotate(-.4);c.scale(1,.72);c.arc(0,0,5.5,0,7);c.restore();c.set_source_rgba(*rgb(INK));c.fill();poe(s,'vazios/shamisen.webp',360,270)
def corda(c,P,w=11):
    Q=curva(P,26);
    tr(c,Q,w+4.4,w+4.4,col=INK,al=1);tr(c,Q,w,w,col=(222,188,132),al=1)
    q=np.array(Q);d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    for u in np.arange(4,d[-1]-3,7.5):
        i=min(np.searchsorted(d,u),len(q)-2);t=q[min(i+1,len(q)-1)]-q[max(i-1,0)];t=t/np.hypot(*t);n=np.array([-t[1],t[0]]);p=q[i];tr(c,[p+n*w*.46-t*2.6,p-n*w*.46+t*2.6],1.5,1.2,al=.8)
def no():
    s,c=tela(240,180);corda(c,[(14,60),(60,58),(104,74),(136,104),(160,112),(172,92),(158,70),(132,78)]);corda(c,[(226,122),(180,124),(136,106),(104,76),(80,68),(68,88),(82,110),(108,102)]);corda(c,[(132,78),(116,88),(108,102)]);corda(c,[(96,70),(120,88),(144,108)])
    for x,y,k in((12,60,-1),(228,122,1)): [tr(c,[(x,y+i*2.4),(x+k*11,y+i*5)],1.7,1) for i in(-2,-1,0,1,2)]
    tr(c,[(120,64),(117,36)],2,2,col=FER);forma(c,[(98,14),(136,10),(139,34),(101,38)],PAP,SOM,2.2,False);[tr(c,[(105,y),(131,y-2.6)],1.4,1,al=.75) for y in(22,29)];poe(s,'vazios/no.webp',360,270)
def corvo():
    s,c=tela(240,180);linha(c,[(20,150),(80,146),(150,152),(224,142)],7,5);linha(c,[(20,150),(80,146),(150,152),(224,142)],3.4,2.4,col=(150,104,64));linha(c,[(186,148),(206,128),(214,112)],4,2)
    tr(c,[(112,146),(114,126)],3.2,3);tr(c,[(126,147),(126,126)],3.2,3);[tr(c,[(x,147),(x+k,151)],2.4,1.4) for x in(112,126) for k in(-7,0,7)]
    forma(c,[(60,126),(24,140),(16,134),(40,118),(66,104)],(64,46,38),(34,22,16),2.4);Q=forma(c,[(62,122),(66,92),(92,70),(118,58),(136,48),(152,56),(150,84),(140,112),(118,130),(88,134)],(84,62,52),(34,22,16),2.8);Q=forma(c,[(138,58),(136,40),(150,28),(168,30),(176,44),(168,58),(152,66)],(84,62,52),(40,26,18),2.6)
    forma(c,[(172,38),(198,42),(206,48),(196,51),(172,52)],(120,96,70),(66,46,30),2.2);c.arc(162,41,3.6,0,7);c.set_source_rgba(*rgb((240,190,96)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.4);c.stroke();c.arc(162.500,41,1.500,0,7);c.set_source_rgba(*rgb(INK));c.fill()
    for y,x0,x1 in((92,80,126),(100,74,128),(108,72,122),(116,74,114)): linha(c,[(x0,y),((x0+x1)/2,y+7),(x1,y+3)],1.5,1,col=(170,140,116),al=.75)
    forma(c,[(190,50),(218,56),(222,94),(210,90),(200,96),(186,88)],PAP,SOM,2.2,False);linha(c,[(196,64),(204,72),(212,66),(214,80)],1.7,1.2,col=FER);tr(c,[(198,80),(204,86)],2,1.6,col=FER);tr(c,[(204,80),(198,86)],2,1.6,col=FER);poe(s,'vazios/corvo.webp',360,270)
# ---- bustos anônimos, 200x200, vistos num círculo
def fundo(c): g=cairo.RadialGradient(80,70,10,100,100,120);g.add_color_stop_rgba(0,*rgb((248,236,204)));g.add_color_stop_rgba(1,*rgb((216,186,136)));c.set_source(g);c.rectangle(0,0,200,200);c.fill();[tr(c,[(x,206),(x+70,136)],1.2,.6,al=.22) for x in range(-40,210,9)]
def rosto(c,cor=(236,206,160),y=0,queixo=0,olho=0,sobr=0,ruga=False,labio=False):
    """queixo: + largo, - fino; olho: 0 amendoado, 1 aberto, 2 fechado; sobr: + bravo, - doce"""
    q=queixo;forma(c,[(84,112+y),(86,140+y),(114,140+y),(116,112+y)],cor,(190,150,104),2.2,False);Q=forma(c,[(68,78+y),(72,54+y),(100,42+y),(128,54+y),(132,78+y),(126+q*.6,102+y),(112+q,119+y),(100,125+y-q*.2),(88-q,119+y),(74-q*.6,102+y)],cor,(196,154,108),2.6);risca(c,Q,.9,5,.55,.28)
    for k in(-1,1):
        linha(c,[(100+k*10,75+y+sobr),(100+k*17,73+y),(100+k*24,76+y-sobr*.6)],3.2 if not labio else 2,1.8)
        if olho==2: linha(c,[(100+k*11,82+y),(100+k*17,85+y),(100+k*24,82+y)],2.2,1.6)
        else:
            h=3.4 if olho==1 else 2.4;pol(c,curva([(100+k*10,84+y),(100+k*17,84+y-h),(100+k*24,83+y),(100+k*17,84+y+h*.8)],8,True));c.set_source_rgba(*rgb((252,244,222)));c.fill();c.arc(100+k*17,84+y,2.5,0,7);c.set_source_rgba(*rgb(INK));c.fill();linha(c,[(100+k*9.5,84+y),(100+k*17,83.4+y-h),(100+k*25,82+y)],2.3,1.7)
            if labio: tr(c,[(100+k*24,82+y),(100+k*28,79+y)],1.7,.8)
        if ruga: linha(c,[(100+k*12,91+y),(100+k*19,93+y),(100+k*25,90+y)],1.3,.8,al=.7);linha(c,[(100+k*11,100+y),(100+k*15,107+y),(100+k*14,113+y)],1.4,.8,al=.7);tr(c,[(100+k*27,80+y),(100+k*31,77+y)],1.2,.7,al=.7)
    if ruga: [linha(c,[(86,59+i*5+y),(100,57+i*5+y),(114,59+i*5+y)],1.2,.8,al=.55) for i in(0,1)]
    linha(c,[(101,85+y),(104.500,97+y),(98,99+y)],1.8,1.3)
    if labio: forma(c,[(92,109+y),(97,106.500+y),(100,107.500+y),(103,106.500+y),(108,109+y),(100,113+y)],(188,72,50),(150,48,32),1.1)
    else: linha(c,[(89,109+y),(100,110.500+y),(111,108.500+y)],2.4,1.6)
    for k in(-1,1): forma(c,[(100+k*31,78+y),(100+k*37,76+y),(100+k*37,92+y),(100+k*30,94+y)],cor,(190,150,104),1.8)
def manto(c,cor,cor2,y=0,gola=PAP):
    Q=forma(c,[(18,210),(26,168+y),(56,146+y),(86,134+y),(114,134+y),(144,146+y),(174,168+y),(182,210)],cor,cor2,2.8);risca(c,Q,.9,7,.4,.4);forma(c,[(82,132+y),(92,130+y),(112,176),(104,208),(92,208)],gola,SOM,2.2,False);forma(c,[(118,132+y),(108,130+y),(78,190),(84,208),(96,208)],gola,SOM,2.2,False);return Q
def nobre(c):
    manto(c,(122,58,44),(74,30,22));rosto(c,queixo=-3,olho=0,sobr=2);forma(c,[(68,74),(70,48),(100,34),(130,48),(132,74),(122,60),(100,54),(78,60)],(70,46,34),(40,24,16),2.4);forma(c,[(84,40),(82,18),(96,4),(116,2),(118,14),(110,40)],(70,46,34),(36,22,14),2.6);linha(c,[(76,46),(100,38),(124,46)],3,3,col=(226,178,84));linha(c,[(94,114),(100,122),(106,114)],2.6,1.6);tr(c,[(100,119),(100,130)],4,1.6)
def guerreiro(c):
    manto(c,(96,74,58),(54,38,28));[forma(c,[(100+k*44,150),(100+k*84,162),(100+k*88,206),(100+k*48,206)],(168,62,26),(104,34,14),2.6,False) for k in(-1,1)];[tr(c,[(100+k*46,y),(100+k*87,y+8)],2.2,2.2) for k in(-1,1) for y in(166,180,194)];rosto(c,(222,184,134),y=4,queixo=7,sobr=4)
    forma(c,[(54,84),(48,110),(36,116),(40,78),(60,60)],(110,84,64),(58,40,28),2.4);forma(c,[(146,84),(152,110),(164,116),(160,78),(140,60)],(110,84,64),(58,40,28),2.4);Q=forma(c,[(58,70),(62,34),(100,18),(138,34),(142,70),(120,62),(100,60),(80,62)],(130,104,80),(62,44,32),2.8);[linha(c,[(100+x*.3,20),(100+x,62)],1.6,1.4,al=.7) for x in(-32,-16,0,16,32)];linha(c,[(92,50),(70,34),(62,6)],7,3,col=INK);linha(c,[(92,50),(71,34),(63,9)],3.6,1.4,col=(232,184,90));linha(c,[(108,50),(130,34),(138,6)],7,3,col=INK);linha(c,[(108,50),(129,34),(137,9)],3.6,1.4,col=(232,184,90));c.arc(100,50,8,0,7);c.set_source_rgba(*rgb((232,184,90)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2);c.stroke()
def artesa(c):
    manto(c,(96,112,104),(52,64,60));rosto(c,(226,190,142),queixo=2,olho=1,sobr=-1,labio=True);forma(c,[(66,86),(62,54),(100,34),(138,54),(134,86),(124,64),(100,60),(76,64)],(70,46,34),(40,24,16),2.4);forma(c,[(62,62),(66,42),(100,28),(134,42),(138,62),(100,50)],(236,222,184),(190,156,106),2.4);forma(c,[(134,56),(156,52),(160,64),(144,66),(156,78),(146,82),(134,66)],(236,222,184),(190,156,106),2.2);[linha(c,[(72+i*14,45-abs(2-i)*-1.500),(76+i*13,53)],1.3,1,al=.6) for i in range(5)]
    tr(c,[(30,200),(58,150)],9,8,col=INK);tr(c,[(30,200),(58,150)],5,4.500,col=(170,122,76));forma(c,[(44,138),(74,152),(68,166),(38,152)],(150,150,146),(84,82,80),2.6,False)
def monge(c):
    manto(c,(196,134,60),(132,78,30));rosto(c,queixo=4,olho=2,sobr=-2);linha(c,[(72,58),(100,42),(128,58)],1.4,1.2,al=.4);[c.arc(100+x,52,1.6,0,7) or c.set_source_rgba(*rgb(INK,.6)) or c.fill() for x in(-10,0,10)]
    for i in range(13): a=math.pi*(.08+i/12*.84);x=100+44*math.cos(a);y=140+48*math.sin(a);c.arc(x,y,5.4,0,7);c.set_source_rgba(*rgb((130,64,34)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.7);c.stroke()
def criatura(c):
    manto(c,(84,70,60),(44,32,26));cor=(188,98,66);forma(c,[(82,112),(84,140),(116,140),(118,112)],cor,(120,50,30),2.2,False);Q=forma(c,[(62,78),(68,50),(100,38),(132,50),(138,78),(130,106),(114,122),(100,126),(86,122),(70,106)],cor,(118,48,28),2.8);risca(c,Q,.9,5,.45,.4)
    for k in(-1,1): forma(c,[(100+k*18,46),(100+k*30,26),(100+k*28,2),(100+k*44,24),(100+k*36,54)],(244,228,186),(190,150,96),2.4);linha(c,[(100+k*8,72),(100+k*20,66),(100+k*30,72)],5,2.6);c.arc(100+k*18,82,5,0,7);c.set_source_rgba(*rgb((248,206,96)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(2);c.stroke();c.arc(100+k*18,82,1.8,0,7);c.set_source_rgba(*rgb(INK));c.fill();forma(c,[(100+k*36,80),(100+k*56,66),(100+k*50,92),(100+k*34,98)],cor,(118,48,28),2.2)
    forma(c,[(92,92),(100,88),(108,92),(110,100),(90,100)],(150,66,42),(110,44,26),2);linha(c,[(78,108),(100,104),(122,108)],3,2.4);[pol(c,[(100+k*15-4,107),(100+k*15+4,107),(100+k*15,92)]) or c.set_source_rgba(*rgb(PAP)) or c.fill_preserve() or c.set_source_rgba(*rgb(INK)) or c.set_line_width(1.6) or c.stroke() for k in(-1,1)]
def viajante(c):
    manto(c,(112,122,132),(60,68,78));rosto(c,(214,176,128),y=6,queixo=3,olho=0);forma(c,[(100,8),(130,32),(184,66),(150,76),(100,80),(50,76),(16,66),(70,32)],(226,190,120),(164,118,62),2.8);[linha(c,[(100,10),(100+x*.55,42),(100+x,74-abs(x)*.08)],1.4,1.1,al=.65) for x in(-70,-48,-26,-6,14,34,56,76)];linha(c,[(40,71),(100,64),(160,71)],1.6,1.6,al=.6);linha(c,[(72,80),(82,118),(100,134),(118,118),(128,80)],2,1.6,col=FER)
def dama(c):
    forma(c,[(58,150),(56,96),(60,56),(100,30),(140,56),(144,96),(142,150),(122,160),(78,160)],(58,38,30),(30,18,12),2.6);manto(c,(140,72,86),(88,38,52));rosto(c,(242,216,176),queixo=-5,olho=1,sobr=-2,labio=True);forma(c,[(68,84),(70,56),(98,42),(96,58),(80,68)],(64,42,34),(34,20,14),2.2);forma(c,[(132,84),(130,56),(98,42),(104,58),(120,68)],(64,42,34),(34,20,14),2.2);[linha(c,[(62+i*3,80),(60+i*3,146)],1.2,.8,col=(150,112,88),al=.5) for i in(0,2)]
    for a in range(5): c.arc(134+7*math.cos(a*1.2566),50+7*math.sin(a*1.2566),5,0,7);c.set_source_rgba(*rgb((236,196,186)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.4);c.stroke()
    c.arc(134,50,3,0,7);c.set_source_rgba(*rgb((214,150,60)));c.fill()
def idosa(c):
    manto(c,(108,96,120),(62,52,74));rosto(c,(230,198,154),queixo=1,olho=0,sobr=-3,ruga=True);forma(c,[(66,86),(60,56),(100,30),(140,56),(134,86),(124,62),(100,54),(76,62)],(236,230,214),(178,168,150),2.4);forma(c,[(84,38),(80,20),(100,10),(120,20),(116,38)],(236,230,214),(178,168,150),2.4);[linha(c,[(72+i*9,62-abs(3-i)*-1.6),(86+i*4.6,36)],1.2,.9,al=.5) for i in range(7)];tr(c,[(70,18),(130,30)],4.6,3.6,col=INK);tr(c,[(70,18),(130,30)],2.2,1.6,col=(200,80,44));c.arc(69,18,4.6,0,7);c.set_source_rgba(*rgb((214,150,60)));c.fill_preserve();c.set_source_rgba(*rgb(INK));c.set_line_width(1.5);c.stroke()
def idoso(c):
    manto(c,(120,108,82),(74,62,44));rosto(c,(226,190,144),queixo=2,olho=0,sobr=1,ruga=True);[forma(c,[(100+k*30,84),(100+k*40,66),(100+k*34,54),(100+k*27,62)],(238,232,216),(186,176,158),2) for k in(-1,1)];Q=forma(c,[(80,106),(90,104),(100,108),(110,104),(120,106),(116,134),(100,172),(84,134)],(240,234,220),(188,178,160),2.4);[linha(c,[(88+i*6,112),(94+i*3,158)],1.2,.8,al=.5) for i in range(5)];linha(c,[(92,111),(100,113),(108,111)],2,1.6);[linha(c,[(100+k*9,73),(100+k*18,69),(100+k*28,75)],4.6,2.4,col=(214,206,188)) for k in(-1,1)]
def fera(c):
    """raposa, gato, kenku: gente de pelo e bigode"""
    manto(c,(92,84,66),(54,46,34));cor=(222,142,78);e=(160,88,42)
    for k in(-1,1): forma(c,[(100+k*18,56),(100+k*36,16),(100+k*46,60),(100+k*40,76)],cor,e,2.6,False);forma(c,[(100+k*25,56),(100+k*35,30),(100+k*40,60)],(244,214,180),(206,150,110),1.6,False)
    Q=forma(c,[(60,82),(68,56),(100,46),(132,56),(140,82),(126,104),(110,122),(100,126),(90,122),(74,104)],cor,e,2.8);forma(c,[(74,100),(92,92),(100,96),(108,92),(126,100),(110,121),(100,125),(90,121)],(250,238,212),(220,190,146),1.6);risca(c,Q,.9,5,.6,.3)
    for k in(-1,1): forma(c,[(100+k*11,84),(100+k*20,75),(100+k*32,75),(100+k*22,86)],(246,206,92),(214,150,50),2);tr(c,[(100+k*21,76),(100+k*21,85)],3,2.4);[linha(c,[(100+k*16,104+i*4),(100+k*34,102+i*6),(100+k*50,100+i*9)],1.3,.7,al=.75) for i in range(3)];linha(c,[(100,107),(100+k*6,112),(100+k*12,109)],2,1.4)
    forma(c,[(94,98),(100,96),(106,98),(100,105)],(70,40,30),(40,20,14),1.4);[tr(c,[(100+i*7,52),(100+i*5,62)],2.6,1.2,col=e,al=.8) for i in(-1,0,1)]
if __name__=='__main__':
    import os;[os.makedirs(D+x,exist_ok=True) for x in('vazios','bustos')];chaleira();porta();cartaz();shamisen();no();corvo()
    for f in(nobre,dama,guerreiro,artesa,monge,idosa,idoso,criatura,fera,viajante): s,c=tela(200,200,2);fundo(c);f(c);poe(s,f'bustos/{f.__name__}.webp',220,220)
    o=Image.new('RGB',(6*250,700),(236,217,168))
    for i,n in enumerate('chaleira porta cartaz shamisen no corvo'.split()): q=Image.open(D+f'vazios/{n}.webp').resize((240,180));o.paste(q,(i*250,10),q)
    for i,n in enumerate('nobre dama guerreiro artesa monge idosa idoso criatura fera viajante'.split()): q=Image.open(D+f'bustos/{n}.webp').convert('RGB');o.paste(q,(i%6*250+10,220+i//6*230))
    o.save('vin.png')
