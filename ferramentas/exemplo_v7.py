# Versão 7 do mundo de exemplo: monstros fixados, força das organizações, fichas dos personagens e um grupo já na estrada. Roda por cima do exemplo.json, quantas vezes quiser
import json,os
A=os.path.join(os.path.dirname(__file__),'..','data','exemplo.json'); m=json.load(open(A,encoding='utf-8')); O={o['id']:o for k in ('lugares','dominios','terras','organizacoes','fichas') for o in m[k]}
FERAS={'ex-tengu':'harpy griffon swarm-of-ravens','ex-teias':'giant-spider giant-wolf-spider phase-spider ettercap','ex-vidro':'basilisk shadow gibbering-mouther','ex-nevoa':'violet-fungus shrieker-fungus swarm-of-insects','ex-boca-oni':'ogre hill-giant',
'ex-b-gelo':'ice-mephit winter-wolf frost-giant','ex-b-norte':'winter-wolf young-white-dragon','ex-b-fogo':'magma-mephit hell-hound fire-elemental','ex-b-feerico':'dryad sprite satyr green-hag','ex-b-gigantes':'stone-giant hill-giant ogre','ex-b-ilhas':'griffon air-elemental','ex-b-cristal':'medusa earth-elemental','ex-b-sombra':'shadow wraith awakened-tree','ex-b-areia':'giant-scorpion mummy','ex-b-fungos':'violet-fungus gibbering-mouther','ex-b-pico':'roc adult-white-dragon'}
tem={x['id'] for x in json.load(open(os.path.join(os.path.dirname(A),'dnd','monstros.json'),encoding='utf-8'))}
for i,l in FERAS.items(): l=l.split(); assert set(l)<=tem,(i,set(l)-tem); O[i]['feras']=l
for i,f in {'ex-guarda':2,'ex-tenazes':1,'ex-porta':3,'ex-hibana':2}.items(): O[i]['forca']=f
O['ex-aiko']['ficha']={'k':'patrulheiro','n':3}; O['ex-daigo']['ficha']={'k':'mago','n':3,'at':[13,12,15,17,10,8],'per':{'Arcanismo':2,'Investigação':1,'Atletismo':1}}
D=3000*360+6*30; carv,amor=O['ex-kagerou']['p'],O['ex-amoreiras']['p']
m['grupo']={'exemplo':True,'p':carv,'jornada':[{'id':'ex-j1','d0':D-2,'d':D,'h0':8,'de':'Vale das Amoreiras','para':'Carvandar','ref':'lugar:ex-kagerou','p':carv,'pts':[amor,[139.16,36.12],[139.30,35.93],carv],'km':74,'dias':2,'horas':46,'meio':'pe','nota':'[[Vó Tane]] mandou um pacote para o [[Tadeon Hibrand|Protetor]]. Ninguém abriu. Ainda.','etapas':[{'d':D-2,'c':'limpo','i':'sol','t':25},{'d':D-1,'c':'garoa','i':'chuva','t':21,'enc':[['giant-spider',2,'Aranha Gigante']],'diz':'cercam um lugar pequeno'}]}]}
m['versao']=7; json.dump(m,open(A,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print('ok')
