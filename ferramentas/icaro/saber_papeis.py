"""Fichas, notas, estradas, regiões, campos, quadros e laços."""
import math
from saber import M, P, ident, fig, retrato, fio

M['notas'] = ('Caderno do que o [[Ícaro]] sabe do mundo até o meio-dia de 22 de dezembro de 2025, em [[Vathia]].\n\nO que está marcado como visto, ele viveu. O resto é o que se ouve na Gazeta, no kafeneio e nos portos, e nem tudo é verdade.\n\n'
              '**A Mani tem três partes:** a [[Mani de fora]], a [[Mani de dentro]] e a [[Mani de baixo]].\n\n**Para seguir a história:** [[Linha do tempo]], [[Os Trabalhos e as Têmperas]], [[A rachadura]] e [[A viagem]].')

# ------------------------------------------------------------------ fichas
def ficha(nome, tipo, notas, id=None, **k):
    M['fichas'].append(dict(id='ic-' + id if id else ident('f-' + nome), tipo=tipo, nome=nome, jogador=k.get('jogador', ''), papel=k.get('papel', ''), resumo=k.get('resumo', ''),
                            jeito=k.get('jeito', ''), quer=k.get('quer', ''), notas=notas, imgs=k.get('imgs', [])))

ficha('Ícaro', 'personagem', id='icaro', jogador='Fabrício', papel='Aasimar, Guerreiro (Mestre da Batalha), nível 5', resumo='O lanceiro da torre de Atlas, de partida para ver o mundo.',
      quer='Achar quem saiba cuidar da [[A rachadura|rachadura]].',
      imgs=[dict(fig('icaro'), foco=42), dict(fig('icaro-inteira'), foco=22), dict(fig('icaro-asas-inteira'), foco=62, leg='Com as asas abertas. Elas só duram um minuto.')],
      notas='Filho do [[Dédalo]] e da [[Ianthe]], irmão da [[Pírra]] e da [[Íris]]. Faz aniversário em 14 de junho.\n\nLuta com a lança que o pai forjou, refeita em dezembro com o aço das duas espadas dos Sartori. As asas aparecem por um minuto de cada vez, quando ele chama a luz.\n\n'
            '**O que aprendeu no caminho**\n- Quatro Têmperas: veja [[Os Trabalhos e as Têmperas]].\n- A finta da [[Livia]].\n- Prender o ar por dez minutos, com o [[Sevastos]].\n\n'
            '**O que carrega**\n- [[A pena branca]], numa pulseira de treino.\n- O manto de caçador branco e as botas de couro de foca, do [[Ladas]].\n- A luneta de [[Itilo]] e a lanterna de fungo do [[Jardim Pálido]].\n- A cópia da [[A página das sete linhas|página das sete linhas]].\n\n'
            '**Como o conhecem por aí**\n- “O rapaz da lava”, no cais de [[Gythio]].\n- “Passarinho”, para a [[Mena]] e, só para irritar, para o [[Kolias]].\n- “O Titanus de Olhos de Cinza”, na cantiga nova de um bardo.')

ficha('Os Trabalhos e as Têmperas', 'nota',
      '# Os Trabalhos\nTarefas longe de casa, dadas uma de cada vez pelo [[Atlas]]. O Ícaro e o [[Teseu]] saíam juntos, e quem trouxesse a prova primeiro escolhia a bênção.\n\n'
      '- [x] **O Rebanho de Bronze**, no [[Viros]], agosto de 2025. Têmpera: Badalo Interno.\n- [x] **A cisterna dos sinos**, em [[Monemvasia]], setembro. Têmpera na Água.\n- [x] **A taça**, na [[Gruta do Eco]], novembro. Voz Guardada.\n- [x] **A agulha de prata**, na [[Casa da Theodora]], dezembro. Batida de Bigorna.\n\n'
      '# Para que serviam\nAs provas eram peças de um sino. Batido na hora certa, ele fecharia [[A rachadura]], ao preço de sete vidas. Em 21 de dezembro de 2025 a família votou, e por seis a cinco os Trabalhos pararam.\n\n'
      '- A taça foi virada, e as palavras voltaram para a [[Mena]].\n- A agulha está cravada na parede.\n- O sino de 1611 volta inteiro para a [[Agnese]] depois de 21 de dezembro de 2026.')

ficha('A rachadura', 'nota',
      'Fica na parede da [[A Sala das Provas|Sala das Provas]], atrás da porta de bronze da [[Bigorna]]. Abre uma vez por ano, na meia-noite do solstício, durante uma hora. O ar puxa para dentro.\n\n'
      '# A medida, no giz do Atlas\n- 2022: 1 cm\n- 2023: 3 cm\n- 2024: 9 cm\n- 2025: 11 cm\n\n'
      '# O que segura\n- **A agulha de prata**, cravada atravessada, como um ponto de costura. Foi ideia do Ícaro. Não pode ser tirada.\n- **O ritmo do [[Stavros]]**: três batidas e uma pausa. O que conta é a pausa.\n\n'
      'Em 2025 bateram no sino de 1611 com os dedos durante a hora inteira. O [[Atlas]] esperava 27 centímetros.\n\n> “Um ponto só não fecha ferida. Segura.” ([[Theodora]])\n\nÉ para achar quem saiba cuidar dela que o Ícaro vai a [[Alexandria]].')

ficha('A página das sete linhas', 'nota',
      'Copiada do livro do [[Savarese]] pelo [[Dario]], em 20 de dezembro de 2025, e decifrada no kafeneio no dia seguinte com um manual de receitas de peixe.\n\n'
      '- Basileia, com vigia\n- Basileia, com vigia\n- Genebra, riscada, com um “?” e um bilhete: “Vi o corpo. Não há mais quem vigiar.”\n- Kobe, com vigia\n- Nova York, com vigia\n- Rio, com dois vigias\n- Barcelona, com vigia\n\n'
      'Diz onde estão os sete que morreriam se o sino tocasse. Os nomes, ninguém sabe.\n\nOutra linha do livro também estava riscada, sem bilhete, e o homem estava vivo: o [[Iordanis]].')

ficha('A pena branca', 'nota',
      'Do tamanho de um dedo. Caiu no ombro do Ícaro no pátio da torre, em 21 de dezembro de 2025. Não havia pássaro nenhum.\n\nPesa dez quilos e não tem nada escrito. A [[Íris]] não conseguiu levantá-la com uma mão só.\n\nEle fez com ela uma pulseira, para treinar o braço.')

ficha('A dívida do Nikandros', 'nota',
      '- [x] 500 po entregues ao [[Savarese]] em [[Gerolimenas]], em 20 de dezembro de 2025\n- [ ] 400 po até 20 de março de 2026, só no nome do [[Nikandros]]\n\n'
      'Começou há sete anos, quando uma tempestade levou a carga do [[Trovão]]. Ele devia 3.000 po a um agiota de [[Kalamata]], e um homem de Nápoles comprou a dívida.\n\nO Savarese queria passá-la para o [[Teseu]]. “Morto, a dívida passa para o filho. O filho sabe cobrar.”')

ficha('A viagem', 'nota',
      'O Ícaro e a [[Rhea]] saem depois do Ano-Novo.\n\n- [ ] **2 de janeiro:** partida de [[Vathia]] para [[Atenas]]\n- [ ] O [[Círculo de Atenas]], com as duas passagens do [[Atlas]]\n- [ ] [[Alexandria]]: achar a [[Academia]] e a [[Haddad]]\n- [ ] Barcelona, que é uma das cidades da [[A página das sete linhas|página]]\n- [ ] **2 de fevereiro:** a Rhea começa em [[Kalamata]]\n\n'
      '# Combinados\n- Ninguém esconde perigo do outro.\n- Uma carta por semana para a [[Ianthe]].\n\n# O que cai no meio\n- 6 de janeiro, a Epifania em [[Porto Kagio]].\n- 13 de janeiro, o [[Túmulo sem nome]] com a [[Zaya]].\n- 19 de janeiro, os 77 anos do Atlas.')

ficha('Linha do tempo', 'nota', '# Agosto de 2025\n- **28:** a figueira do avô perde um galho em [[Vathia]].\n- **29 e 30:** o Rebanho de Bronze, no [[Viros]].\n\n'
      '# Setembro\n- **6:** a viga da [[A escola|escola]] cai na tempestade.\n- **7 e 8:** os sinos devolvidos e o fogo na [[Capela de São Jorge]].\n- **12 e 13:** a cisterna de [[Monemvasia]].\n- **18 a 23:** a viagem ao leste: [[Areopoli]], [[Limeni]], [[Fonte das Rãs]], [[Gythio]], [[Esparta]] e [[Mystras]].\n- **24:** o duelo com a [[Dafni]].\n- **28 e 29:** a festa do telhado e a confissão da [[Despina]].\n\n'
      '# Outubro\n- **4:** o [[javali branco]], em [[Kastania]].\n- **10:** as focas do [[Tainaron]] e o [[Phokion]].\n- **13:** o Ícaro vira fiador da [[Myrsini]].\n- **14:** o [[Jardim Pálido]].\n- **15:** começa o namoro com a [[Rhea]], em [[Pyrgos]].\n- **18 a 20:** a feira de [[Gythio]].\n- **24:** a dívida do [[Mitsos]] é paga em [[Gerolimenas]].\n- **27:** o exame da Despina em [[Kalamata]].\n- **28:** o [[Kelefa]].\n\n'
      '# Novembro\n- **1º:** a [[Gruta do Eco]].\n- **8:** a festa dos Taxiarcas, em Areopoli.\n- **11:** o manto branco e os 49 anos do [[Dédalo]].\n\n'
      '# Dezembro\n- **3 a 5:** a [[Casa da Theodora]] e os Sartori.\n- **9:** a tocaia de [[Porto Kagio]].\n- **13 a 15:** o [[Sevastos]] sai do poço de [[Elafonisos]].\n- **16:** o pau de sebo, em Gythio.\n- **17:** o lagarto e a [[Zaya]].\n- **19:** a revanche da [[Livia]], nas [[Ruínas de Vathia]].\n- **20:** a mesa do [[Savarese]].\n- **21:** a noite mais longa e [[A rachadura]].\n- **22:** o [[Teseu]] vai embora.')

# ------------------------------------------------------------------ estradas e mar
def rota(nome, tipo, por, notas, visto=True, pts=None, **k):
    M['rotas'].append(dict(id=ident('r-' + nome), tipo=tipo, nome=nome, notas=notas, visto=visto, por=[x for x in por], pts=pts or [P[x] for x in por], **k))

rota('Estrada da Mani de dentro', 'estrada', ['Vathia', 'Alika', 'Gerolimenas', 'Kita', 'Pyrgos Dirou', 'Areopoli'], 'De [[Vathia]] a [[Areopoli]], por [[Gerolimenas]], [[Kita]] e [[Pyrgos Dirou]]. Pedra o caminho todo. A carroça do [[Vangelis]] leva o azeite por aqui.')
rota('Descida de Itilo', 'estrada', ['Areopoli', 'Limeni', 'Neo Itilo (praia)', 'Itilo'], 'De [[Areopoli]] desce até [[Limeni]], contorna a baía e sobe a [[Itilo]]. Em 29 de outubro de 2025 o Ícaro e a [[Rhea]] voltaram a pé.')
rota('Subida de Kelefa', 'trilha', ['Itilo', 'Kelefa (vila)', 'Kelefa (castelo)'], 'Contorna a ravina entre [[Itilo]] e o [[Kelefa]].')
rota('Estrada de Kardamyli', 'estrada', ['Itilo', 'Langada', 'Thalames', 'Platsa', 'Agios Nikolaos (Mani de fora)', 'Stoupa', 'Kardamyli'], 'A estrada que liga a [[Mani de dentro]] à [[Mani de fora]], pela encosta do [[Taygetos]].')
rota('Caminho das vinhas', 'trilha', ['Stoupa', 'Kastania (Mani de fora)'], 'Sobe da estrada até as vinhas de [[Kastania]].')
rota('Estrada de Kalamata', 'estrada', ['Kardamyli', 'Kampos', 'Kalamata'], 'De [[Kardamyli]] a [[Kalamata]]. O Ícaro fez este caminho em outubro de 2025, para o exame da [[Despina]].')
rota('Trilha do Viros', 'trilha', ['Kardamyli', 'Boca da garganta do Viros', 'Exochori'], 'Entra pela boca da [[Garganta do Viros]] e sai nos pastos de [[Exochori]].', pts=[P['Kardamyli'], P['Boca da garganta do Viros'], [22.2555, 36.9035], [22.2742, 36.9088], P['Exochori']])
rota('Estrada de Gythio', 'estrada', ['Areopoli', 'Khan de Passava', 'Gythio'], 'Atravessa a península, de [[Areopoli]] a [[Gythio]], e passa pelo [[Khan de Passava]].', pts=[P['Areopoli'], [22.44, 36.69], [22.5085, 36.7228], P['Gythio']])
rota('Caminho de Skoutari', 'trilha', ['Khan de Passava', 'Skoutari'], 'Desce até a [[Fonte das Rãs]].', pts=[[22.5085, 36.7228], P['Skoutari']])
rota('Estrada dos laranjais', 'estrada', ['Gythio', 'Esparta', 'Mystras'], 'De [[Gythio]] sobe até [[Esparta]] e [[Mystras]], entre laranjais. Foi o caminho da viagem ao leste, em setembro de 2025.')
rota('Trilha do cabo', 'trilha', ['Vathia', 'Porto Kagio', 'Enseada de Marmari', 'Farol do Tainaron'], 'De [[Vathia]] ao [[Tainaron]], por [[Porto Kagio]]. O Ícaro já fez a pé, a cavalo e de noite.', pts=[P['Vathia'], P['Porto Kagio'], [22.4745, 36.4214], P['Farol do Tainaron']])
rota('Caíque de Kythira', 'maritima', ['Porto Kagio', 'Casa da Theodora'], 'O caminho do [[Stelios]] em 3 de dezembro de 2025, de [[Porto Kagio]] à enseada da [[Casa da Theodora]]. Uma serpente enorme passou ao longe, e o capitão jogou pão na água.',
     pts=[[22.4875, 36.4287], [22.53, 36.42], [22.66, 36.395], [22.82, 36.385], [22.92, 36.40], [22.965, 36.385], [22.9685, 36.3575]])
rota('A volta no barco azul', 'maritima', ['Elafonisos', 'Neapoli', 'Gythio'], 'De [[Elafonisos]] a [[Neapoli]] e [[Gythio]], no barco do [[Sevastos]], em 15 e 16 de dezembro de 2025.',
     pts=[[22.9840, 36.4775], [22.995, 36.462], [23.02, 36.475], [23.052, 36.506], [23.02, 36.475], [22.975, 36.448], [22.90, 36.465], [22.78, 36.58], [22.64, 36.70], [22.575, 36.757]])
rota('Barco de Kythira', 'maritima', ['Neapoli', 'Kythira'], 'O barco principal da ilha sai de [[Neapoli]]. O Ícaro nunca pegou.', visto=False, pts=[[23.053, 36.506], [23.04, 36.45], [23.02, 36.36], [23.095, 36.30], [23.0790, 36.2640]])
rota('Barcos da costa', 'maritima', ['Limeni', 'Gerolimenas', 'Porto Kagio', 'Gythio'], 'Os barcos costeiros ligam [[Limeni]], [[Gerolimenas]], [[Porto Kagio]] e [[Gythio]], e de lá [[Neapoli]], [[Monemvasia]] e [[Kythira]]. Joga-se pão no mar antes de dobrar um cabo.', visto=False,
     pts=[[22.374, 36.683], [22.335, 36.64], [22.325, 36.54], [22.37, 36.487], [22.399, 36.479], [22.405, 36.43], [22.462, 36.374], [22.495, 36.372], [22.508, 36.405], [22.490, 36.430], [22.525, 36.445], [22.575, 36.60], [22.60, 36.70], [22.573, 36.753]])
rota('A viagem a Alexandria', 'estrada', ['Areopoli', 'Gythio', 'Esparta', 'Tripoli', 'Argos', 'Corinto', 'Atenas'], 'O caminho até [[Atenas]], que o Ícaro e a [[Rhea]] ainda não fizeram. Lá, o [[Círculo de Atenas]] os leva num passo a [[Alexandria]], com as duas passagens do [[Atlas]]. O caminho por terra é o mais provável; eles ainda não escolheram.', visto=False)
rota('O salto do Círculo', 'maritima', ['Atenas', 'Alexandria'], 'Não é viagem de barco: entra-se no [[Círculo de Atenas]] e sai-se em [[Alexandria]]. O traço só mostra o tamanho do salto.', visto=False, circulo=True)

# ------------------------------------------------------------------ as três Manis
def dominio(nome, cor, pts, resumo, notas, governo='', povo=''):
    M['dominios'].append(dict(id=ident('d-' + nome), tipo='reino', nome=nome, cor=cor, pts=pts, resumo=resumo, notas=notas, npcs=[], ganchos=[], governo=governo, povo=povo, imgs=[], visto=True))

DIV = [[22.425, 36.722], [22.437, 36.690], [22.442, 36.650], [22.436, 36.605], [22.437, 36.560], [22.440, 36.520], [22.449, 36.485], [22.476, 36.467], [22.516, 36.459]]   # a serra, do norte ao mar
dominio('Mani de dentro', '#9c3b2e', DIV + [[22.518, 36.430], [22.506, 36.385], [22.483, 36.372], [22.462, 36.388], [22.445, 36.425], [22.405, 36.452], [22.375, 36.480], [22.338, 36.505], [22.336, 36.535], [22.372, 36.560], [22.355, 36.610], [22.348, 36.660], [22.350, 36.700], [22.362, 36.738]],
        'A Mesa Mani, de Areopoli para o sul. Terra de torres, pedra e tréguas.', 'Tem [[Areopoli]], [[Limeni]], [[Diros]], [[Gerolimenas]] e [[Vathia]]. Nunca foi dominada de fato: pagava tributo e se governava sozinha.\n\n> “A Mani se governa sozinha. Atenas manda carta; os anciãos decidem.”',
        'Os [[Anciãos de Areopoli]].', 'Azeite, mel, sal, pesca e contrabando.')
dominio('Mani de fora', '#5f7038', [[22.362, 36.738], [22.318, 36.752], [22.290, 36.790], [22.268, 36.822], [22.240, 36.845], [22.212, 36.885], [22.180, 36.912], [22.140, 36.950], [22.128, 36.996], [22.185, 37.018], [22.262, 37.000], [22.330, 36.965], [22.372, 36.905], [22.398, 36.840], [22.412, 36.780], [22.425, 36.722]],
        'A Exo Mani, entre o golfo da Messênia e o Taygetos.', 'Tem [[Kardamyli]], [[Kastania]], [[Exochori]] e a [[Garganta do Viros]]. Mais verde que a de dentro, com oliveiras e vinhas.', 'No papel, o prefeito da Messênia, em [[Kalamata]].', 'Pastores, vinhateiros e gente de pedreira.')
dominio('Mani de baixo', '#3f6f64', [[22.425, 36.722], [22.480, 36.742], [22.545, 36.748], [22.580, 36.735], [22.566, 36.690], [22.545, 36.655], [22.552, 36.615], [22.520, 36.585], [22.500, 36.540], [22.518, 36.500]] + DIV[::-1][0:-1],
        'A Kato Mani, o lado leste da península.', 'O Ícaro conhece [[Fonte das Rãs|Skoutari]] e a estrada de [[Gythio]]. Em Lagia vive a Kyra Stamatoula, cantora de lamentos.', '', 'Pescadores e azeite.')

# ------------------------------------------------------------------ campos
def terra(nome, tipo, c, rx, ry, resumo, giro=0, n=12, notas=''):
    """Um campo de contorno macio em volta de c (raios em graus)."""
    s = sum(map(ord, nome)); g = math.radians(giro); L = []
    for i in range(n):
        a = 2 * math.pi * i / n; k = 1 + .16 * math.sin(2 * a + s) + .10 * math.sin(3 * a + s * 1.7)
        x, y = rx * k * math.cos(a), ry * k * math.sin(a)
        L.append([round(c[0] + x * math.cos(g) - y * math.sin(g) / .8, 4), round(c[1] + (x * math.sin(g) * .8 + y * math.cos(g)), 4)])
    M['terras'].append(dict(id=ident('t-' + nome), tipo=tipo, nome=nome, pts=L, resumo=resumo, notas=notas, ganchos=[], imgs=[]))

terra('Olivais de Kalamata', 'pomar', [22.045, 37.075], .060, .026, 'Azeitona até onde se vê.', notas='Muitos são do [[Pagonis]] ou devem à Caixa Benakis.')
terra('Olivais de Kardamyli', 'pomar', [22.238, 36.872], .013, .012, 'Oliveiras velhas até a beira do mar.', 30, notas='Em volta de [[Kardamyli]].')
terra('Vinhas de Kastania', 'cha', [22.303, 36.868], .013, .009, 'Fileiras em terraços na encosta.', 20, notas='A uva de [[Kastania]] é pisada pela aldeia inteira, no lagar comunitário.')
terra('Pastos do Viros', 'pasto', [22.287, 36.893], .014, .008, 'Cabras, sinos e pedra.', -20, notas='Dos pastores de [[Exochori]].')
terra('Olivais de Areopoli', 'pomar', [22.392, 36.652], .012, .010, 'Azeite da Mani de dentro.')
terra('Olivais de Itilo', 'pomar', [22.392, 36.716], .011, .007, 'O azeite que vai para o lagar da vila.', 10, notas='Do povo de [[Itilo]].')
terra('Oliveiras de Kita', 'pomar', [22.407, 36.523], .009, .008, 'Foi por elas que se matou um homem em março de 2025.', notas='Entre os [[Kouris]] e os [[Darzanos de Kita]].')
terra('Terraços de Vathia', 'pomar', [22.4600, 36.4612], .006, .005, 'Oliveiras baixas, muro de pedra seca.', 20, notas='Das famílias de [[Vathia]].')
terra('Olivais de cima', 'pomar', [22.478, 36.682], .010, .008, 'Acima da Fonte das Rãs. É para cá que levam a água da fonte.', notas='Pelo que contou o [[Batrachos]].')
terra('Laranjais de Esparta', 'pomar', [22.455, 37.050], .032, .022, 'Laranja no inverno inteiro.', 40, notas='A muda da [[Myrsini]] veio daqui.')
terra('Roças do Eurotas', 'roca', [22.600, 36.885], .034, .020, 'Trigo e horta no caminho de Esparta.', 60)

# ------------------------------------------------------------------ quadros
def quadro(nome, cartas, setas):
    q = ident('q-' + nome); C = []
    for c in cartas:
        k, x, y, w, h, *r = c; o = dict(id=f'{q}-{k}', x=x, y=y, w=w, h=h, **(r[0]))
        C.append(o)
    C.sort(key=lambda c: c['tipo'] != 'grupo')
    M['quadros'].append(dict(id=q, nome=nome, autos=False, cartas=C, setas=[dict(id=f'{q}-s{i}', de=f'{q}-{a}', para=f'{q}-{b}', la=la, lb=lb, nome=n, **({'cor': cor} if cor else {})) for i, (a, b, la, lb, n, cor) in enumerate(setas)]))

no = lambda ref: dict(tipo='no', ref=ref)
tx = lambda t, cor: dict(tipo='texto', texto=t, cor=cor)
gr = lambda n, cor: dict(tipo='grupo', nome=n, cor=cor)
OURO, FERRO, MAR, ROXO, TERRA = '#a8912f', '#9c3b2e', '#3c5f86', '#5a4a86', '#6a4a35'
W, H, DX, XD = 270, 240, 390, 1620

quadro('Pistas', [
    ('ga', -40, -70, 3 * DX + W + 80, 350, gr('A mesa do cobrador', OURO)),
    ('g01', 0, 0, W, H, tx('**A ficha de chumbo nº 7**\nEntregue à [[Agnese]] em 18 de dezembro. O [[Dario]] se sentou no lugar dela.', OURO)),
    ('g02', DX, 0, W, H, no('npc:ic-n-savarese')),
    ('g03', 2 * DX, 0, W, H, tx('**A página de Vathia**\nDois nomes no livro: “Titanus, N. — 900” e, mais antigo, “Titanus, A. — estanho”.', OURO)),
    ('g04', 3 * DX, 0, W, H, tx('**Para que tanto estanho?**\nPara a solda que prendia as peças do sino. Virou pó no frio.', OURO)),
    ('gb', -40, 370, 2 * DX + W + 80, 350, gr('Os sete', FERRO)),
    ('g09', 0, 440, W, H, tx('**Quem são os sete?**\nNinguém sabe os nomes. A página do [[Savarese]] diz onde estão.', FERRO)),
    ('g10', DX, 440, W, H, no('nota:ic-f-a-pagina-das-sete-linhas')),
    ('g11', 2 * DX, 440, W, H, tx('**“Vi o corpo”**\nA linha de Genebra está riscada, com um “?” e um bilhete. Outra linha do livro também estava riscada, sem bilhete, e o homem estava vivo.', FERRO)),
    ('gc', -40, 810, 2 * DX + W + 80, 350, gr('A concha e o poço', MAR)),
    ('g05', 0, 880, W, H, tx('**A concha que canta**\nO que se canta perto dela chega à avó [[Mena]], uma vez. E o que ela canta chega à concha.', MAR)),
    ('g06', DX, 880, W, H, no('npc:ic-n-sevastos')),
    ('g07', 2 * DX, 880, W, H, tx('**[[Poço no fundo do mar|O poço no fundo do mar]]**\nRedondo, a 25 m. Quanto mais fundo, mais lento: dez minutos lá são 62 dias aqui.', MAR)),
    ('gd', XD - 40, 220, 2 * DX + W + 80, 690, gr('A parede da Sala', ROXO)),
    ('g13', XD, 290, W, H, tx('**Três batidas e uma pausa**\nO batuque do [[Stavros]] faz o ar parar de puxar. O que conta é a pausa, o quarto tempo.', ROXO)),
    ('g12', XD + DX, 290, W, H, no('nota:ic-f-a-rachadura')),
    ('g14', XD + 2 * DX, 290, W, H, tx('**A agulha de prata**\nCosturou a pele da [[Mena]] e agora costura a pedra. Quando o Ícaro a cravou, a Mena sentiu puxar.', ROXO)),
    ('g15', XD + DX, 630, W, H, tx('**O que os sete têm a ver com a parede?**\nO sino está aqui, a pedra está aqui, e quem morreria está do outro lado do mundo. A [[Theodora]] perguntou por quê.', ROXO)),
    ('ge', 3 * DX - 40, 370, W + 80, 790, gr('Soltas', TERRA)),
    ('g08', 3 * DX, 440, W, H, tx('**Riscos na [[Gruta do Eco]]**\nLetras que ninguém leu, no salão. A passagem da esquerda também ficou para trás.', TERRA)),
    ('g16', 3 * DX, 880, W, H, no('nota:ic-f-a-pena-branca')),
], [
    ('g01', 'g02', 'l', 'o', 'entrada', OURO), ('g02', 'g03', 'l', 'o', 'o livro', OURO), ('g03', 'g04', 'l', 'o', '', OURO), ('g02', 'g10', 's', 'n', 'paga os vigias', FERRO),
    ('g10', 'g09', 'o', 'l', 'onde estão', FERRO), ('g11', 'g10', 'o', 'l', 'terceira linha', FERRO), ('g05', 'g06', 'l', 'o', 'vinha dele', MAR), ('g06', 'g07', 'l', 'o', 'ficou preso', MAR),
    ('g13', 'g12', 'l', 'o', 'faz parar', ROXO), ('g14', 'g12', 'o', 'l', 'segura', ROXO), ('g15', 'g12', 'n', 's', 'por quê?', ROXO),
])

VERDE = '#3f6f64'
quadro('Os planos da viagem', [
    ('ga', -40, -70, DX + W + 80, 690, gr('Quem vai', FERRO)),
    ('icaro', 0, 0, W, 250, no('personagem:ic-icaro')), ('rhea', DX, 0, W, 250, no('npc:ic-n-rhea')),
    ('porque', 0, 340, W, 230, no('nota:ic-f-a-rachadura')),
    ('tem', DX, 340, W, 250, tx('**O que eles têm**\n- [x] duas passagens do Círculo, do [[Atlas]]\n- [x] a cópia da página\n- [x] janeiro inteiro dos dois\n- [ ] data e destino trocados na Guilda', FERRO)),
    ('gb', 880, -70, 3 * DX + W + 80, 350, gr('O caminho', MAR)),
    ('vathia', 920, 0, W, 240, no('lugar:ic-vathia')), ('atenas', 920 + DX, 0, W, 240, no('lugar:ic-atenas')), ('alex', 920 + 2 * DX, 0, W, 240, no('lugar:ic-alexandria')),
    ('barca', 920 + 3 * DX, 0, W, 240, tx('**Barcelona**\nDepois de Alexandria. É a cidade mais perto das que estão na [[A página das sete linhas|página]], e há um vigia pago lá.', MAR)),
    ('gc', 920 + DX - 40, 370, 2 * DX + W + 80, 350, gr('Quem procurar', VERDE)),
    ('acad', 920 + DX, 440, W, 240, no('org:ic-o-academia-do-farol')), ('haddad', 920 + 2 * DX, 440, W, 240, no('npc:ic-n-haddad')),
    ('perg', 920 + 3 * DX, 440, W, 240, tx('**O que perguntar**\n- Alguém já viu uma parede que puxa o ar?\n- O que mais segura, além da agulha?\n- Por que sete?', VERDE)),
    ('gd', -40, 740, 2 * DX + W + 80, 330, gr('O que fica em aberto', OURO)),
    ('casa', 0, 810, W, 220, tx('**Em casa**\n- [ ] a [[Rhea]] contar ao [[Mitsos]] da vaga em [[Kalamata]]\n- [ ] uma carta por semana para a [[Ianthe]]', OURO)),
    ('datas', DX, 810, W, 220, tx('**Datas que apertam**\n- 13 de janeiro, o túmulo com a [[Zaya]]\n- 2 de fevereiro, a turma da [[Rhea]]\n- 20 de março, os 400 do [[Savarese]]', OURO)),
    ('teseu', 2 * DX, 810, W, 220, tx('**Março**\nO [[Teseu]] volta e quer revanche. Antes passa por [[Monemvasia]], pela [[Katerina]].', OURO)),
], [
    ('icaro', 'rhea', 'l', 'o', 'namoram', '#8a4668'), ('icaro', 'porque', 's', 'n', 'por causa dela', ROXO), ('rhea', 'vathia', 'l', 'o', '2 de janeiro', MAR), ('vathia', 'atenas', 'l', 'o', 'por terra', MAR),
    ('atenas', 'alex', 'l', 'o', 'o Círculo', MAR), ('alex', 'barca', 'l', 'o', 'depois', MAR), ('alex', 'haddad', 's', 'n', '', VERDE), ('acad', 'haddad', 'l', 'o', 'trabalha lá', VERDE), ('haddad', 'perg', 'l', 'o', '', VERDE),
])

# ------------------------------------------------------------------ laços
I = 'personagem:ic-icaro'; n = lambda x: 'npc:ic-n-' + x
for a, b, nome in [
    (I, n('rhea'), 'namorados'), (I, n('kolias'), 'melhores amigos'), (I, n('teseu'), 'primo e rival'), (I, n('myrsini'), 'fiador dela'), (I, n('livia'), 'duas vitórias num duelo'), (I, n('dario'), 'devolveu a coroa dele'),
    (I, n('nyx'), 'lutaram juntos em Kelefa'), (I, n('phokion'), 'passagem livre nas grutas'), (I, n('lambrini'), 'deve a ela uma noite no farol'), (n('sevastos'), I, 'deve um favor'), (I, n('despina'), 'testemunha dela'),
    (I, n('aris'), 'não atendeu ao pedido dela'), (I, n('eco'), 'prendeu na taça'), (I, n('fera-de-bronze'), 'venceu'), (I, n('javali-branco'), 'caçou'), (I, n('haddad'), 'vai procurar'), (I, n('zaya'), 'lutaram juntos no lagar'),
    (n('nikandros'), n('savarese'), 'deve 400 até 20 de março'), (n('mitsos'), n('lampros'), 'dívida paga'), (n('despina'), n('eirini'), 'confessou a ela'), (n('mena'), n('kyra-morfo'), 'cantaram juntas quando moças'),
    (n('kolias'), n('kostis'), 'querem a mesma vaga'), (n('iris'), n('myrto'), 'primas e amigas'), (n('pirra'), n('viola'), 'segurou na prancha'), (n('dedalo'), n('martis'), 'mestre e aprendiz'), (n('kyra-fotini'), n('mavros'), 'dona do bode'),
    (n('teseu'), n('katerina'), 'quer ajudar a família dela'), (n('eleni'), n('elpida'), 'mestra e aprendiz'), (n('zaya'), n('estrangeira'), 'quer conhecer'), (n('pagonis'), n('javali-branco'), 'mandou caçar'), (n('iordanis'), n('dario'), 'derrubou o disfarce dele'),
]: M['ligacoes'].append(dict(id=f"ic-l{len(M['ligacoes'])}", a=a, b=b, nome=nome))
