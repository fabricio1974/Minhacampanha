# escreve mundos/icaro/nomes.js. Rios: lugar e inclinação saem do próprio curso
import pyarrow.parquet as pq,shapely,math,re,unicodedata,collections,numpy as np
from shapely import wkb
from shapely.ops import linemerge
N=[]
def n(nome,tipo,x,y,rot=0,tam=13,z0=8,z1=11,c=0): N.append([nome,tipo,x,y,rot,tam,z0,z1,c])
# mares
n('Mar Jônico','mar',18.7,37.6,-62,32,4,7.8,14);n('Mar Egeu','mar',25.05,38.75,-58,26,4.6,7.6,-10);n('Mar de Creta','mar',24.7,36.02,-4,21,5.6,8.2,6);n('Mar da Líbia','mar',24.3,33.75,-6,30,4.6,7.8,12)
n('Mar Mediterrâneo','mar',28.4,33.0,20,34,4,6.9,-14);n('Mar Tirreno','mar',13.4,39.6,40,22,4.6,7.5,0);n('Mar Adriático','mar',17.6,42.2,42,20,4.8,7.5,0);n('Mar de Mármara','mar',28.15,40.68,-8,13,6.6,9.5,0);n('Mar Negro','mar',30.6,42.3,0,24,4.6,8,0)
n('Mar de Mirtos','mar',23.62,36.82,-52,17,6.6,9.2,5);n('Mar de Ícaro','mar',26.55,37.32,-8,15,7,9.6,4);n('Mar dos Cárpatos','mar',26.7,35.95,24,17,6.4,9,0);n('Mar do Levante','mar',32.6,33.4,-24,22,5,8,0);n('Mar da Trácia','mar',24.95,40.32,0,17,6,9,0)
# golfos, baías e estreitos
n('Golfo da Messênia','mar',22.03,36.80,-74,17,7.2,10.4,4);n('Golfo da Lacônia','mar',22.74,36.56,-52,18,7,10.4,5);n('Golfo da Argólida','mar',22.96,37.27,48,15,7.4,10.4,0);n('Golfo Sarônico','mar',23.43,37.78,-32,15,7.2,10.2,0);n('Golfo de Corinto','mar',22.42,38.17,14,15,7,10,4);n('Golfo de Patras','mar',21.42,38.22,0,13,7.8,10.5,0);n('Golfo de Ciparíssia','mar',21.46,37.27,66,14,7.6,10.5,0)
n('Baía de Itilo','mar',22.366,36.692,0,13,10.4,13,0);n('Baía de Diros','mar',22.366,36.641,0,12,10.8,13,0);n('Baía de Mezapos','mar',22.374,36.546,0,12,10.8,13,0);n('Baía de Gerolimenas','mar',22.392,36.468,0,12,10.8,13,0);n('Porto das Codornas','mar',22.4975,36.4305,0,12,11.2,13,0)
n('Baía de Kolokythia','mar',22.505,36.592,-60,12,10,12.8,0);n('Baía de Skoutari','mar',22.521,36.652,-28,12,10.2,12.8,0);n('Baía de Vatika','mar',23.02,36.485,0,13,9,12,0);n('Baía de Navarino','mar',21.675,36.938,0,12,9.8,12.5,0);n('Baía de Kapsali','mar',22.999,36.131,0,12,10.8,13,0);n('Baía de Monemvasia','mar',23.066,36.712,0,12,10.2,12.8,0)
n('Estreito de Elafonisos','mar',23.02,36.402,-22,13,8.4,11.5,0);n('Estreito de Kythira','mar',23.17,36.02,-46,14,7.6,10.8,0);n('Estreito de Antikythera','mar',23.45,35.70,-42,13,7.8,10.8,0)
n('Baía de Kissamos','mar',23.67,35.545,0,12,9.7,12,0);n('Baía de Chania','mar',23.94,35.57,0,12,9,12,0);n('Baía de Souda','mar',24.145,35.487,0,12,9.8,12.5,0);n('Baía de Mirabelo','mar',25.8,35.27,-30,12,8.6,11.5,0);n('Baía de Messara','mar',24.71,34.98,0,12,8.8,11.5,0)
n('Golfo dos Árabes','mar',29.28,31.02,-20,14,7.4,10.5,0);n('Baía de Abu Qir','mar',30.23,31.37,-32,13,8.6,11.5,0);n('Golfo de Kanayis','mar',27.95,31.12,14,13,8,11,0);n('Golfo de Sirte','mar',18.5,31.4,0,20,5,8.5,6);n('Golfo de Suez','mar',32.95,29.05,56,15,6.4,9.5,0);n('Porto do Leste','mar',29.8955,31.2078,0,11,11.8,13,0);n('Porto do Oeste','mar',29.857,31.178,-42,11,11.4,13,0)
# terras grandes
n('Peloponeso','terra',22.18,37.62,-14,24,5.2,7.6,6);n('Creta','terra',24.85,35.23,4,22,5.4,7.8,4);n('Ática','terra',23.80,38.0,30,14,7.4,9.6,0);n('Eubeia','terra',23.9,38.58,42,16,6.4,9.4,0);n('Tessália','terra',22.2,39.45,0,18,6.2,8.8,0);n('Epiro','terra',20.75,39.6,58,17,6.2,8.8,0);n('Macedônia','terra',22.4,40.75,0,19,5.6,8.6,0);n('Trácia','terra',26.2,41.4,0,18,5.8,8.6,0)
n('Anatólia','terra',30.6,38.7,-8,30,4.4,7.8,8);n('Sicília','terra',14.2,37.5,-8,20,5.2,8.4,0);n('Calábria','terra',16.35,38.85,62,14,6.4,9,0);n('Apúlia','terra',17.1,40.75,34,15,6,9,0);n('Chipre','terra',33.2,35.0,-20,18,5.4,8.6,0);n('Cirenaica','terra',21.7,32.2,0,20,5.2,8.6,4);n('Egito','terra',30.55,29.2,0,26,4.6,7.6,0);n('Sinai','terra',33.7,29.7,0,18,5.6,8.6,0);n('Marmárica','terra',25.6,31.25,6,17,6,9,0)
n('Lacônia','terra',22.68,36.98,-50,16,7.6,9.3,0);n('Messênia','terra',21.86,37.13,-60,15,7.6,9.3,0);n('Arcádia','terra',22.24,37.50,-22,16,7.2,9.4,0);n('Argólida','terra',22.98,37.56,28,14,7.8,10,0);n('Élida','terra',21.5,37.78,46,14,7.6,10,0);n('Acaia','terra',21.95,38.08,16,14,7.6,10,0)
# ilhas
I=[('Kythira',22.985,36.245,60,15,6.6,9.2),('Antikythera',23.31,35.838,0,13,7.4,12.5),('Elafonisos',22.952,36.474,0,12,9.2,12.5),('Marathonisi',22.5745,36.7515,0,11,11.6,13),('Zakynthos',20.8,37.78,40,14,6.6,10),('Cefalônia',20.56,38.24,52,15,6.2,10),('Ítaca',20.76,38.40,0,12,7.8,11),('Lêucade',20.64,38.72,-70,13,7.2,10.5),('Corfu',19.85,39.56,48,15,6.2,10),('Sapientza',21.70,36.745,0,12,9,12),('Schiza',21.80,36.722,0,12,9,12),
('Egina',23.49,37.73,0,13,8,11),('Salamina',23.47,37.93,0,12,8.4,11),('Hidra',23.46,37.33,-24,12,8,11.5),('Spetses',23.13,37.255,0,12,8.4,11.5),('Citnos',24.42,37.40,0,12,7.6,11),('Kea',24.33,37.62,0,12,7.6,11),('Andros',24.87,37.86,30,13,7,10.5),('Tinos',25.13,37.60,30,12,7.4,11),('Míconos',25.38,37.45,0,12,7.6,11),('Delos',25.265,37.385,0,11,9.4,12.5),('Siros',24.92,37.42,0,12,7.6,11),('Sérifos',24.49,37.155,0,12,7.6,11),('Sifnos',24.70,36.965,0,12,7.6,11),('Milos',24.43,36.66,0,13,7,11),('Paros',25.18,37.07,0,13,7.2,11),('Naxos',25.50,37.05,0,14,6.8,10.5),('Ios',25.31,36.72,0,12,7.6,11),('Santorini',25.43,36.36,0,14,6.6,11),('Amorgos',25.92,36.83,-34,12,7.4,11),('Folegandros',24.92,36.615,0,12,8,11),('Anafi',25.78,36.345,0,12,7.8,11),('Astipaleia',26.36,36.545,0,13,7.2,11),
('Icária',26.14,37.60,-14,14,6.8,10.5),('Samos',26.82,37.75,0,14,6.6,10.5),('Patmos',26.56,37.31,0,12,7.8,11.5),('Leros',26.86,37.14,0,12,8.2,11.5),('Kalymnos',26.96,37.02,0,13,7.4,11),('Cós',27.10,36.80,-22,14,6.8,10.5),('Nisyros',27.17,36.555,0,12,8,11.5),('Tilos',27.37,36.42,0,12,8,11.5),('Rodes',27.95,36.19,-50,17,5.8,9.8),('Karpathos',27.15,35.58,-78,14,6.6,10.5),('Kasos',26.92,35.385,0,12,7.8,11.5),('Quios',26.05,38.37,68,14,6.4,10.2),('Lesbos',26.28,39.20,0,16,6,10),('Lemnos',25.22,39.90,0,14,6.4,10.2),('Tasos',24.70,40.69,0,13,7,10.5),('Samotrácia',25.6,40.455,0,13,7,10.5),('Imbros',25.85,40.16,0,12,7.4,10.5),('Skiros',24.56,38.87,0,13,7,10.5),('Skopelos',23.68,39.12,0,12,7.8,11),('Alônissos',23.90,39.20,0,12,8,11),
('Gavdos',24.09,34.83,0,12,7.6,11.5),('Gramvousa',23.575,35.615,0,11,9.6,12.5),('Dia',25.22,35.445,0,12,8.8,11.5),('Malta',14.42,35.93,0,14,6,10),('Cícladas',25.05,37.22,-24,20,5.4,6.8),('Dodecaneso',27.0,36.75,-62,18,5.6,6.9),('Ilhas Jônicas',20.35,38.25,60,17,5.6,6.8),('Espórades',24.0,39.05,0,14,6.4,7.8)]
for a in I: n(a[0],'ilha',*a[1:],6 if a[0]=='Cícladas' else 0)
# penínsulas e cabos
n('Mani','peninsula',22.44,36.60,72,22,7.0,9.1,0);n('Península de Maleas','peninsula',23.03,36.60,58,15,8,10.4,0);n('Epidauro Limira','peninsula',22.965,36.78,64,14,8.8,11,0);n('Península da Messênia','peninsula',21.78,36.93,66,14,8.4,10.8,0)
n('Península de Tainaron','peninsula',22.486,36.412,-80,12,11,13,0);n('Tigani','peninsula',22.365,36.5385,0,12,11,13,0)
n('Akrotiri','peninsula',24.12,35.555,0,12,9.2,12,0);n('Rodopou','peninsula',23.745,35.63,-78,12,9.2,12,0);n('Calcídica','peninsula',23.5,40.36,0,15,6.8,9.6,0);n('Península de Methana','peninsula',23.37,37.60,0,12,9.4,12,0)
C=[('Cabo Tainaron',22.483,36.373,8.2,13),('Cabo Grosso',22.352,36.476,9.8,13),('Cabo Maleas',23.215,36.425,8.2,13),('Cabo Spathi',22.952,36.393,9.4,13),('Cabo Trachilas',22.985,36.120,10,13),('Cabo Kapela',23.075,36.142,9.8,13),('Cabo Xyli',22.814,36.640,9.6,13),('Cabo Kremidi',23.105,36.733,9.8,13),('Cabo Akritas',21.875,36.712,8.8,12.5),('Cabo Stavri',22.332,36.522,10.4,13),('Cabo Sounion',24.03,37.642,8.2,12),('Cabo Drepano',23.13,38.3,20,20),('Cabo Spatha',23.735,35.70,9.2,12.5),('Cabo Krios',23.53,35.225,9.2,12.5),('Cabo Lithino',24.735,34.915,9,12.5),('Cabo Sideros',26.31,35.325,8.8,12.5),('Ponta de Pharos',29.878,31.2225,11.2,13),('Cabo Apolitara',23.33,35.812,10,13),('Cabo Ras el-Hekma',27.87,31.255,9,12),('Ponta de Borollos',31.08,31.625,8.8,12)]
for a,x,y,z0,z1 in C:
    if z0<15: n(a,'ilha',x,y,0,12,z0,z1)
# serras e cumes
n;n('Montes Parnon','serra',22.655,37.20,-62,19,7.3,10.2,5);n('Montes Sangias','serra',22.445,36.605,80,14,9.2,12,0);n('Montes Zarax','serra',22.955,36.90,-70,14,8.6,11.2,0);n('Monte Mainalo','serra',22.27,37.66,-56,15,7.8,10.5,0);n('Monte Liceu','serra',21.98,37.45,0,13,8.8,11.5,0);n('Monte Helmos','serra',22.20,37.97,0,14,7.8,10.8,0);n('Monte Cilene','serra',22.40,37.93,0,13,8.2,11,0);n('Monte Erimanto','serra',21.84,37.94,0,13,8,11,0);n('Monte Panachaiko','serra',21.88,38.20,0,12,8.8,11.5,0);n('Montes Artemísio','serra',22.51,37.62,0,12,8.8,11.5,0);n('Montes Aracneu','serra',22.97,37.65,0,12,8.8,11.5,0)
n('Montanhas Brancas','serra',24.05,35.30,-4,17,7,10.4,4);n('Monte Ida','serra',24.80,35.225,-14,16,7,10.4,0);n('Montes Dikti','serra',25.50,35.12,8,15,7.4,10.4,0);n('Montes Asterousia','serra',24.98,34.985,0,13,8.6,11.5,0);n('Montes de Sitia','serra',26.02,35.12,0,12,8.8,11.5,0)
n('Montes Pindo','serra',21.3,39.7,60,24,5.6,8.6,6);n('Monte Olimpo','serra',22.36,40.08,0,16,6.4,10.5,0);n('Monte Parnaso','serra',22.62,38.53,0,14,7.2,10.8,0);n('Monte Hélicon','serra',22.88,38.32,0,12,8.4,11,0);n('Monte Citéron','serra',23.25,38.185,0,12,8.6,11,0);n('Monte Parnes','serra',23.72,38.17,0,12,8.4,11,0);n('Monte Himeto','serra',23.82,37.94,68,12,9.2,12,0);n('Montes Ródope','serra',24.6,41.6,-6,20,5.8,9,0);n('Montes Tauro','serra',32.4,36.95,-16,24,5.2,8.6,8);n('Monte Athos','serra',24.32,40.17,0,13,7.8,11,0);n('Apeninos','serra',16.0,40.35,36,18,5.6,8.8,0);n('Etna','serra',14.99,37.74,0,14,6.6,10.5,0);n('Monte Verde','serra',21.9,32.72,0,14,6.4,9.6,0)
P=[('Profitis Ilias',22.3503,36.9531,8.8,14),('Halasmeno',22.3219,36.9569,10.6,12),('Xerovouna',22.2992,37.1108,10,12),('Monte Agios Nikon',22.355,36.7526,10,12),('Pico Sangias',22.43,36.6139,10.4,12),('Halopyrgos',22.4632,36.5363,11,12),('Skourka',22.4807,36.4184,11.2,11),('Grande Tourla',22.6128,37.2781,9.2,13),('Monte Psari',22.6533,37.1414,10,12),('Kalogerovouni',22.9662,36.8434,9.8,12),('Monte Krithina',23.12,36.505,9.8,12),('Monte Mermigaris',22.94,36.2286,10,12),('Pachnes',24.034,35.293,9.4,12),('Psiloritis',24.77,35.2264,9.4,12)]
for a,x,y,z0,t in P: n(a,'serra',x,y,0,t,z0,13)
# vulcões adormecidos
n('Monte Methana','vulcao',23.336,37.615,0,12,9.6,12.5);n('Cratera de Nisyros','vulcao',27.166,36.586,0,12,9.8,12.5);n('Caldeira de Santorini','vulcao',25.396,36.404,0,12,9,12.5)
# planícies, vales, gargantas, desertos
n('Vale do Eurotas','campo',22.475,36.97,58,14,8.6,11.4,0);n('Planície de Helos','campo',22.70,36.835,0,12,9.4,12.5);n('Planície da Messênia','campo',22.02,37.09,-76,13,8.8,11.8);n('Planície de Esparta','campo',22.445,37.055,62,12,10,12.8);n('Planície de Argos','campo',22.74,37.60,0,12,9.2,12);n('Planície da Messara','campo',24.93,35.05,0,13,8.8,12);n('Planalto de Omalos','campo',23.90,35.33,0,11,10.2,12.8);n('Planície de Vatika','campo',23.045,36.535,0,11,10.4,12.8)
n('Garganta do Viros','campo',22.292,36.921,-28,13,9.4,13);n('Garganta de Samaria','campo',23.965,35.27,78,12,9.6,12.8);n('Deserto da Líbia','campo',26.2,29.3,0,30,4.6,8.2,8);n('Deserto Oriental','campo',32.1,29.2,-58,17,5.6,8.6);n('Delta do Nilo','campo',31.02,30.92,0,22,5.6,8.4,0);n('Terras do Delta','campo',30.62,31.22,-20,13,8.8,11.4);n('Oásis de Siwa','campo',25.5,29.2,0,14,6.4,10);n('Depressão de Qattara','campo',27.3,29.75,-28,18,5.8,9)
# lagos
for a,x,y,t,z0 in (('Lago Mareotis',29.95,31.065,14,8),('Lago Idku',30.21,31.255,12,9),('Lago Burullus',30.84,31.48,13,7.6),('Lago Manzala',32.02,31.28,14,7.2),('Lagos Amargos',32.42,30.31,12,8.2),('Lago Qarun',30.63,29.47,12,8),('Lagoa de Messolonghi',21.34,38.33,12,8.4),('Lago Trichonida',21.56,38.56,12,8.4),('Lago Estínfalo',22.46,37.853,11,10.4),('Lago de Joanina',20.89,39.66,12,8.4),('Lago Ohrid',20.71,41.04,13,7.6)): n(a,'lago',x,y,0,t,z0,12.5)
# rios
W=pq.read_table('ov/agua.parquet',filters=[('class','=','river')]).to_pylist();L=collections.defaultdict(list)
for r in W:
    k=(r['names'] or {}).get('primary');g=wkb.loads(r['geometry'])
    if k and 'Line' in g.geom_type: L[k]+=list(getattr(g,'geoms',[g]))
def rio(nome,x,y,t,z0,z1=12.5,chaves=None,raio=.05):
    if chaves is None: G=[l for v in L.values() for l in v if l.distance(shapely.Point(x,y))<raio]
    else: G=[l for k in chaves for l in L.get(k,[]) if l.distance(shapely.Point(x,y))<.3]
    p=shapely.Point(x,y);l=min(G,key=lambda l:l.distance(p));m=linemerge(shapely.unary_union(G)) if len(G)>1 else l;m=min(getattr(m,'geoms',[m]),key=lambda g:g.distance(p));s=m.project(p);w=.035;a,b=m.interpolate(max(0,s-w)),m.interpolate(s+w);q=m.interpolate(s);c=math.cos(math.radians(y))
    if a.x>b.x: a,b=b,a
    rot=-math.degrees(math.atan2(b.y-a.y,(b.x-a.x)*c));n(nome,'rio',round(q.x,4),round(q.y,4),round(rot),t,z0,z1)
R=[('Rio Eurotas',22.50,36.98,14,8.2,['Ευρώτας']),('Rio Pamisos',22.0,37.12,13,8.8,['Πάμισος']),('Rio Alfeu',21.85,37.61,14,8,['Αλφειός']),('Rio Neda',21.78,37.39,12,9.2,['Νέδα']),('Rio Viros',22.262,36.905,11,10.8,['Βυρός']),('Rio Ladon',21.9,37.75,12,9,['Λάδωνας']),('Rio Peneu',21.4,37.86,12,9,['Πηνειός']),('Rio Ínaco',22.62,37.68,12,9.4,['Ίναχος']),('Rio Smynous',22.49,36.80,11,10,['Άρνας- Σμήνος-Μπαρδουνοπόταμος-Μακρύ ποτάμι']),
('Rio Aqueloo',21.32,38.62,13,8,['Αχελώος']),('Braço de Roseta',30.72,30.80,14,7.6,None),('Braço de Damieta',31.37,31.10,14,7.6,None)]
for a,x,y,t,z0,k in R:
    try: rio(a,x,y,t,z0,12.5,k,.06)
    except Exception as e: print('falta',a,e)
import pickle
p=pickle.load(open('grid/nilo.pkl','rb'))[0][0];lo=p[:,0]*360-180;la=np.degrees(np.arctan(np.sinh(np.pi*(1-2*p[:,1]))))
for y0,y1,z0,z1 in ((28.35,28.95,5.9,12.5),):
    i,j=np.argmin(abs(la-y0)),np.argmin(abs(la-y1));m=(i+j)//2;a,b=sorted(((lo[i],la[i]),(lo[j],la[j])));n('Rio Nilo','rio',round(lo[m],4),round(la[m],4),round(-math.degrees(math.atan2(b[1]-a[1],(b[0]-a[0])*.87))),16,z0,z1)
n('Canal de Alexandria','rio',30.22,31.153,8,11,9.4,12.5)
S=lambda s:re.sub(r'[^a-z0-9]+','-',''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c)).lower()).strip('-')
ids=set();o=[]
# o que já é lugar no mundo.json não se repete aqui
import json,os
j='/home/user/mc/mundos/icaro/mundo.json';W=json.load(open(j)) if os.path.exists(j) else {}
ja={'Porto do Leste','Porto do Oeste','Santorini','Ponta de Pharos','Lago Mareotis'}|{x.get('nome') for k in ('lugares','cidades','territorios','dominios') for x in (W.get(k) or [] ) if isinstance(x,dict)}-{'Kythira'};print('repetidos',[a[0] for a in N if a[0] in ja]);N=[a for a in N if a[0] not in ja]
for a in N:
    i=S(a[0])+{'vulcao':'-v','rio':'-r','lago':'-l'}.get(a[1],'')
    assert i not in ids,i
    ids.add(i);o.append('  ["%s", "%s", "%s", %s, %s, %s, %s, %s, %s, %s],'%(i,a[0],a[1],*[round(float(v),4) if float(v)%1 else int(v) for v in a[2:]]))
open('/home/user/mc/mundos/icaro/nomes.js','w').write('// Nomes naturais da Grécia ao Egito (sem cidades). Cada um pode ser renomeado ou ocultado no próprio mapa. Gerado por ferramentas/icaro/nomes.py\n// [id, nome, tipo, longitude, latitude, rotação, tamanho, zoom mínimo, zoom máximo, curvatura]\nexport const NOMES = [\n'+'\n'.join(o)+'\n];\n');print(len(N),collections.Counter(a[1] for a in N))
