# Mundo de exemplo, versão 6: nomes inventados, monólitos no lugar das ruínas, arquiteturas e biomas misturados.
# Lê o exemplo da versão 5 e grava data/exemplo.json, com a impressão dos textos antigos para atualizar quem já usa o site.
import json,math,sys,copy
V5=sys.argv[1] if len(sys.argv)>1 else '/home/claude/work/exemplo_v5.json'; OUT='/home/claude/minhacampanha/data/exemplo.json'
m=json.load(open(V5,encoding='utf-8')); velho=copy.deepcopy(m)
TROCA=[('Xogunato','Protetorado'),('xogunato','protetorado'),('Primeiro xogum','Primeiro protetor'),('Xogum','Protetor'),('xogum','protetor'),
('Kagerou','Carvandar'),('As Torres Mortas','Os Monólitos Mortos'),('das Torres Mortas','dos Monólitos Mortos'),('Torres Mortas','Monólitos Mortos'),('Shirogane','Alvaneve'),('Kurogane','Ferrenha'),('Mizukagami','Miralago'),('Naniwa','Narém'),('Kumoyama','Cimanuvem'),('Akashima','Vela Rubra'),('Matsuba','Fonte Brava'),('Enkyo','Igniara'),('Numazawa','Sete Barcos'),
('Conselho dos Sete Barcos','Conselho das Sete Quilhas'),('Boca do Oni','Boca do Ogro'),('O oni ','O ogro '),('Oni','Ogro'),('oni ','ogro '),('Ligas do Mar Interior','Ligas do Mar de Dentro'),('Mar Interior','Mar de Dentro'),
('Ninhos dos Tengu','Ninhos dos Corvos-Homens'),('Tengu','Corvos-homens'),('tengu','corvos-homens'),('Mata das Jorougumo','Mata das Fiandeiras'),('Aranhas que cantam','Aranhas do tamanho de cavalos, que cantam'),('yuki-onna','dama da neve'),('Yuki-onna','Dama da neve'),
('Barcos para Ezo','Barcos para o Norte Livre'),('Entrada de Ezo','Entrada do Norte Livre'),('que Ezo existe','que o Norte Livre existe'),('Chá da Encosta do Fuji','Chá da Encosta Branca'),
('saquê quente','vinho quente'),('deixam saquê','deixam vinho'),('quimono','manto'),('Kitsune','Povo-raposa'),('do arquipélago','do mundo conhecido'),('sobre o lago Ashi','sobre o Lago do Passo'),('cratera de Aso','cratera'),
('Tadaoki Hibana','Tadeon Hibrand'),('Masakage Hibana','Mascard Hibrand'),('Fumi Hibana','Fiama Hibrand'),('Orie Hibana','Orla Hibrand'),('Tadahiro','Tadric'),('Chiyo','Ciane'),('Masanori','Marsen'),('Reiko','Renna'),('Hibana','Hibrand'),('Oto Kanbe','Otta Canbar'),('Pai de Oto','Pai de Otta'),('Isao Kanbe','Isaro Canbar'),
('Suzu das Tenazes','Suza das Tenazes'),('Renji Sem Sombra','Renzo Sem Sombra'),('Ume Tsubaki','Uma Tessabar'),('Irmã Koharu','Irmã Corália'),('Munetora Date','Munthor Dagan'),('Shizuka','Sizela'),('Kaoru Nanbu','Caora Nambar'),('Gorozaemon','Gorrozão'),('Aoi Biwa','Aoife Bivar'),('Mestre Karasu','Mestre Carasso'),('Botan Dois Pesos','Bóris Dois Pesos'),('Hayate','Haiden'),('Sayo Murakami','Saya Morcant'),('Gen Aso','Genasar'),('General Mikan','General Laranja'),
('Aiko Tanuma','Aila Tanomar'),('Daigo Pé de Ferro','Dagor Pé de Ferro'),('Kiyomi Arai','Kíria Arald'),('Goro Sasaki','Górum Sassac'),('Tetsuo Caolho','Teodo Caolho'),('Nao Furukawa','Nara Furcal'),('Kaname','Canael'),('Kuro Meia-Luva','Curro Meia-Luva'),
('metal das torres','metal das pedras'),('shamisen','alaúde'),('koto e','cordas e')]
FORA={'id','p','pts','imgs','ref','yt','alt','arq','cat','tipo','cor','busto','de','para','a','b'}
def anda(o,k=None):
    if isinstance(o,dict):
        for c,v in o.items():
            if c in FORA or c=='trilha' and False: continue
            if c in ('calma','combate'): continue
            if isinstance(v,str):
                for a,b in TROCA: v=v.replace(a,b)
                o[c]=v
            else: anda(v,c)
    elif isinstance(o,list):
        for x in o: anda(x,k)
for k in ['lugares','dominios','rotas','terras','fichas','organizacoes','quadros','ligacoes']: anda(m[k])
L={o['id']:o for k in ['lugares','dominios','rotas','terras','fichas','organizacoes'] for o in m[k]}
def pon(i,**q): L[i].update(q)
pon('ex-kagerou',notas='Capital do [[Protetorado das Cinzas]]. Vive do metal arrancado dos Monólitos Mortos: cada família nobre é dona de uma pedra e guarda o direito de escavar. À noite, o vento traz um pó cinza que os moradores varrem antes do amanhecer.',planta={'estilo':'pedra','tracado':'radial','muralha':True,'meio':'castelo'})
pon('ex-torres',nome='Os Monólitos Mortos',resumo='Pedras altas demais, saindo da água, cobertas de mato.',notas='Ninguém sabe quem as ergueu. A maré passa no meio delas duas vezes por dia. Por dentro há metal, e quem escava paga um quinto do que achar ao protetorado.',segredos='Não são pedras. São os prédios da maior cidade de antes do fim. No alto do monólito inclinado mora alguém que se lembra do dia em que tudo acabou.')
pon('ex-galerias',resumo='Túneis retos demais para serem cavernas.',notas='Corredores lisos, com duas fitas de ferro no chão que não acabam nunca. Nas paredes há linhas coloridas e sinais que ninguém lê. Um vento quente passa de vez em quando, como se algo grande ainda andasse por ali.',segredos='Era o metrô da cidade antiga. Algo grande ainda anda por ali, e tem hora certa para passar.')
pon('ex-portal-branco',resumo='Um arco de pedra de frente para a Montanha Branca.')
pon('ex-mil-portoes',notas='Foi capital de um povo de quem só sobrou o traçado das ruas. Os moradores andam com tabelas de horário no bolso.',planta={'estilo':'pedra','tracado':'grade','muralha':True})
pon('ex-cedro-avo',resumo='Já era velho quando puseram a primeira pedra do mundo.')
pon('ex-grande-sino',notas='Templo do sino que marca os anos. Tocou 2.987 vezes desde que alguém começou a contar.')
pon('ex-olho-vidro',segredos='As estrelas não estão erradas. São as do dia em que o mundo antigo acabou.')
pon('ex-vidro',notas='Dizem que uma estrela caiu aqui. Nada cresce, e a bússola aponta para o centro.',segredos='Aqui caiu a última bomba. Quem passa mais de três dias sonha com a mesma rua, cheia de gente.')
pon('ex-hibana',notas='A casa subiu quando [[Mascard Hibrand]] abriu o primeiro monólito. Hoje a dúvida é quem herda: o filho do protetor ou a filha do irmão morto.')
pon('ex-tenazes',notas='Quarenta forjas, uma só tabela de preços. A mestra decide quem compra o metal dos monólitos e em que dia.')
pon('ex-aiko',resumo='Escavadora que conhece cada fenda dos Monólitos Mortos.')
pon('ex-nevoa',notas='Quem respira esquece uma palavra. Quem respira a noite inteira esquece o próprio nome. Os cogumelos daqui passam da altura das casas.')
for n in L['ex-torres']['npcs']: n['papel']='Moradora do monólito inclinado'; n['jeito']='Varre o mesmo corredor desde sempre. Pergunta em que andar o visitante mora.'; n['segredo']='É uma máquina de antes do fim. Tem a chave das [[Galerias Fundas]].'
for g in L['ex-kagerou']['ganchos']:
    g['texto']=g['texto'].replace('voltaram das torres','voltaram dos monólitos')
P=lambda **q:q
for i,q in {'ex-porto-cinza':P(estilo='madeira'),'ex-fortaleza-passo':P(estilo='pedra',tracado='estrela',muralha=True,arrimo=True,meio='castelo'),'ex-numazawa':P(estilo='madeira'),'ex-amoreiras':P(estilo='madeira'),'ex-shirogane':P(estilo='gelo',tracado='radial',muralha=True,meio='castelo'),'ex-kurogane':P(estilo='madeira',muralha=True),'ex-corvos':P(estilo='gelo'),
 'ex-mizukagami':P(estilo='marmore',tracado='radial',muralha=True,meio='castelo'),'ex-naniwa':P(estilo='areia'),'ex-kumoyama':P(estilo='feerica',tracado='estrela',muralha=True,arrimo=True,sobe=60,meio='torre'),'ex-neve-salgada':P(estilo='pedra'),'ex-akashima':P(estilo='marmore',tracado='estrela',muralha=True,meio='castelo'),'ex-cem-velas':P(estilo='tendas'),'ex-matsuba':P(estilo='oriental'),
 'ex-enkyo':P(estilo='rocha',tracado='radial',muralha=True,meio='castelo'),'ex-caldeira':P(estilo='rocha'),'ex-cinza-quente':P(estilo='rocha'),'ex-sete-lanternas':P(estilo='areia',tracado='grade'),'ex-ultima-lanterna':P(estilo='madeira'),'ex-grande-fogueira':P(estilo='tendas',tracado='radial',muralha=False,meio='praca')}.items(): L[i]['planta']=q
def bola(c,r,n=15,s=1.,k=1.2): return [[round(c[0]+math.cos(i/n*2*math.pi)*r*k*(1+.16*math.sin(i*2.4+s)+.08*math.sin(i*4.1+s*3)),4),round(c[1]+math.sin(i/n*2*math.pi)*r*(1+.16*math.cos(i*1.7+s)),4)] for i in range(n)]
novo=lambda k,o: m[k].append({**o,'exemplo':True,'nasceu':6})
lug=lambda i,t,n,p,r,no='',**q: novo('lugares',{'id':i,'tipo':t,'nome':n,'p':p,'resumo':r,'notas':no,'segredos':q.pop('segredos',''),'npcs':[],'locais':[],'ganchos':[],**q})
lug('ex-sob-monte','cidade','Sob-o-Monte',[138.12,35.72],'Uma cidade inteira onde nunca bateu sol.','Anões, lampiões e cogumelos assados. Quem chega pela primeira vez paga a entrada em histórias da superfície. O túnel do leste sai perto da [[Guarda do Passo]].',segredos='A rocha em que a cidade foi talhada está quente há um mês.',governo='Mestra das Lâmpadas',povo='Cerca de 14 mil',planta=P(estilo='rocha',tracado='radial',muralha=True,meio='torre',baixo=True))
lug('ex-lume','vila','Lume',[136.18,34.40],'As casas nascem, ninguém constrói.','Vila do povo feérico. O tempo aqui anda de lado: uma noite pode custar uma estação.',segredos='Quem aceita comida esquece o caminho de volta por um ano e um dia.',povo='Entre 200 e 900, depende de quem conta',planta=P(estilo='feerica',tracado='radial',meio='arvore',tamanho=1.25))
lug('ex-degrau','cidade','O Degrau',[140.18,38.83],'Feita por gigantes, alugada a quem cabe.','As portas têm doze metros, e os inquilinos moram nas gavetas dos móveis. O aluguel se paga em sal.',segredos='Os donos não foram embora. Estão dormindo mais ao norte.',povo='Cerca de 4 mil',planta=P(estilo='gigante',muralha=True))
lug('ex-chapeu','vila','Chapéu-de-Sete',[136.80,35.20],'Moram dentro dos cogumelos, e falam baixo para não acordá-los.','Os moradores andam de pano no rosto e com o próprio nome escrito no braço.',povo='Cerca de 300',planta=P(estilo='fungos'))
ter=lambda i,t,n,c,r,re='',no='',s=1.,**q: novo('terras',{'id':i,'tipo':t,'nome':n,'pts':bola(c,r,s=s),'resumo':re,'notas':no,'ganchos':[],**q})
ter('ex-b-pico','pico','A Montanha Branca',[138.73,35.37],.20,'Ninguém voltou do alto para dizer a altura.','Dá para ver de quatro reinos. Os peregrinos param no [[Portal da Montanha Branca]].',2.,alt=9500)
ter('ex-b-gelo','gelo','O Inverno que Ficou',[140.62,38.42],.40,'Aqui neva em agosto.','Começou no ano em que [[Munthor Dagan]] fez uma promessa.',3.)
ter('ex-b-norte','gelo','Fim do Mapa',[142.55,44.15],.62,'Os gansos passam sem pousar.','',1.5)
ter('ex-b-fogo','fogo','O Chão Aberto',[131.42,32.88],.24,'A terra rachou e ainda não fechou.','As caravanas passam de noite, quando dá para ver onde pisar.',2.4)
ter('ex-b-feerico','feerico','A Mata que Escuta',[136.08,34.36],.20,'As flores se viram para quem passa.','[[Lume]] fica no meio dela, na maior parte dos dias.',1.)
ter('ex-b-gigantes','gigantes','A Escada',[140.12,38.92],.30,'Degraus altos demais para qualquer perna.','Há rostos de pedra entre as árvores. Ninguém lembra de tê-los visto na mesma posição.',2.)
ter('ex-b-ilhas','flutuante','As Terras Soltas',[137.62,36.42],.24,'Pedaços de morro boiando no ar, com árvore e tudo.','Os [[Ninhos dos Corvos-Homens]] começam aqui.',.4)
ter('ex-b-cristal','cristal','O Jardim de Vidro',[140.13,36.03],.15,'Pontas de cristal do tamanho de torres.','Cresceram em volta do [[O Olho de Vidro]].',1.)
ter('ex-b-sombra','sombra','A Mata Calada',[141.12,41.28],.16,'Nem vento faz barulho aqui.','',2.)
ter('ex-b-areia','areia','O Mar Seco',[134.28,35.42],.16,'Dunas até onde a água começa.','Guias cobram metade adiantado, e a outra metade também.',3.,)
ter('ex-b-fungos','fungos','O Chapeleiro',[136.80,35.19],.15,'Cogumelos com sombra de árvore.','',1.)
ter('ex-b-plato','plataforma','Terraço do Sino',[135.83,34.69],.028,'O monte foi cortado para o templo caber.','Os muros são mais velhos do que a [[Casa do Grande Sino]].',1.,alt=30)
novo('rotas',{'id':'ex-muralha','tipo':'muralha','nome':'A Trégua','estilo':'pedra','alt':1.5,'pts':[[138.72,37.18],[139.02,37.12],[139.36,37.05],[139.60,36.90],[139.66,36.68],[139.86,36.60],[140.14,36.66],[140.38,36.56],[140.60,36.44]],'notas':'Muralha entre o [[Domínio da Geada]] e o [[Protetorado das Cinzas]]. Cada lado jura que foi o outro que construiu.'})
novo('rotas',{'id':'ex-tunel','tipo':'tunel','nome':'Estrada de Baixo','pts':[[138.12,35.72],[138.36,35.62],[138.55,35.42],[138.78,35.28],[138.95,35.25]],'notas':'Três dias sem céu, de [[Sob-o-Monte]] até a [[Guarda do Passo]]. Leve luz para quatro.'})
m['versao']=6
# impressão dos textos antigos: caminho e valor
def cifra(s):
    h=2166136261; b=s.encode('utf-16-le')
    for i in range(0,len(b),2): h=((h^(b[i]|b[i+1]<<8))*16777619)&0xffffffff
    d='';n=h
    while n: d='0123456789abcdefghijklmnopqrstuvwxyz'[n%36]+d;n//=36
    return d or '0'
S=set()
def junta(o,c):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,str): S.add(cifra(c+'/'+k+'/'+v)); 
            else: junta(v,c+'/'+k)
    elif isinstance(o,list):
        for i,x in enumerate(o): junta(x,c+'/'+str(x.get('id',i) if isinstance(x,dict) else i))
SO={'nome','resumo','notas','segredos','governo','povo','papel','jeito','quer','segredo','texto','lema','jogador','cargo','clima','trama'}
for k in ['lugares','dominios','rotas','terras','fichas','organizacoes','quadros','ligacoes']: junta(velho[k],k)
m['antes']=''.join(sorted(S)) and sorted(S)
json.dump(m,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
import re
t=json.dumps({k:v for k,v in m.items() if k!='antes'},ensure_ascii=False)
print(len(S),len(t),{w:len(re.findall(w,t)) for w in ['ogum','engu','Ezo','Fuji','torii','oni\\b','saqu','torre inclin','concreto','Jap','amura']})
N={o['nome'] for k in ['lugares','dominios','rotas','terras','fichas','organizacoes'] for o in m[k]}|{x.get('nome') for k in ['lugares','dominios','organizacoes'] for o in m[k] for q in ['npcs','locais'] for x in o.get(q) or []}
print('elos sem dono',{r for r in re.findall(r'\[\[([^\]|]+)',t) if r not in N})
