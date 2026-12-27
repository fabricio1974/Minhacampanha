from common import *
import json
from scipy.ndimage import gaussian_filter1d
R=pickle.load(open('grid/jp_rivers.pkl','rb'));LK=pickle.load(open('grid/lakes.pkl','rb'));VO=pickle.load(open('grid/volc.pkl','rb'))
RI=[('Rio Shinano',138.75,37.2,2),('Rio Tone',139.5,36.12,2),('Rio Ishikari',141.95,43.6,2),('Rio Tenryu',137.85,35.3,2),('Rio Kitakami',141.15,39.1,2),('Rio Mogami',140.2,38.75,2),('Rio Kiso',137.45,35.55,1),('Rio Yoshino',133.9,34.03,2),('Rio Abukuma',140.55,37.75,1),('Rio Tokachi',143.4,42.85,2),('Rio Teshio',142.1,44.6,2),('Rio Agano',139.55,37.62,1),('Rio Yodo',135.75,34.85,0),('Rio Shimanto',132.9,33.1,1),('Rio Kuma',130.7,32.25,1),('Rio Chikugo',130.75,33.33,1),('Rio Gono',132.6,34.85,1),('Rio Oi',138.15,35.1,1),('Rio Fuji',138.5,35.3,1),('Rio Omono',140.45,39.45,1),('Rio Yoneshiro',140.45,40.23,1),('Rio Kinu',139.95,36.45,1),('Rio Kumano',135.8,33.95,1),('Rio Sagami',139.3,35.55,0),('Rio Kushiro',144.4,43.3,0)]
out=[]
for n,lo,la,k in RI:
    x,y=float(mx(lo)),float(my(la));best=None
    for p,a in R:
        if a.max()<700: continue
        d=np.hypot(p[:,0]-x,p[:,1]-y)-np.minimum(a,8000)*6e-9;i=int(d.argmin())
        if best is None or d[i]<best[0]: best=(d[i],p,i)
    _,p,i=best;s=max(0,i-26);e=min(len(p),i+27);q=p[s:e];v=q[-1]-q[0]
    ang=math.degrees(math.atan2(v[1],v[0]));ang=(ang+90)%180-90
    c=q.mean(0);nx,ny=-math.sin(math.radians(ang)),math.cos(math.radians(ang))
    out.append(dict(n=n,t='rio',p=[round(float(lon(p[i][0])),4),round(float(lat(p[i][1])),4)],r=round(ang),k=k))
for n,g in LK.items():
    pt={'Hachiro':'Lagoa Hachiro','Saroma':'Lagoa Saroma','Nakaumi':'Lagoa Nakaumi','Hamana':'Lagoa Hamana'}.get(n,'Lago '+n);b=g.bounds;ar=g.area*1e4
    out.append(dict(n=pt,t='lago',p=[round((b[0]+b[2])/2,4),round(b[1],4)],k=2 if ar>250 else 1 if ar>45 else 0))
PT={'Monte Fuji':'Monte Fuji','Komagatake (Hokkaido)':'Monte Komagatake','Asahi (Daisetsu)':'Monte Asahi','Shiretoko-Io':'Monte Io','Izu-Oshima':'Ilha Oshima','Miyakejima':'Ilha Miyake','Hachijojima':'Ilha Hachijo','Sakurajima':'Sakurajima','Satsuma-Iojima':'Ilha do Enxofre','Kuchinoerabu':'Ilha Kuchinoerabu','Suwanosejima':'Ilha Suwanose','Nishinoshima':'Nishinoshima','Iwo Jima':'Iwo Jima','Aogashima':'Aogashima','Mashu':'Monte Kamui','Osore':'Monte Osore'}
for n,x,y,h,k,_ in VO: out.append(dict(n=PT.get(n,'Monte '+n),t='vulcao',p=[round(float(lon(x)),4),round(float(lat(y)),4)],k=k))
json.dump(out,open('/home/claude/work/names_auto.json','w'),ensure_ascii=False);print(len(out));print([ (o['n'],o['p'],o.get('r')) for o in out[:25]])
