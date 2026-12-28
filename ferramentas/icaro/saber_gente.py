"""Famílias, guildas e bandos: quem é de quem, pelo que o Ícaro sabe."""
from saber import M, gente, fig, ident

def org(nome, tipo, sede, resumo, notas, membros, npcs=(), lema='', figurantes=(), visto=True, imgs=()):
    """membros: [(chave, 'npc:id'|'personagem:id', cargo, {sup, pais, par, morto})]"""
    s = ident('o-' + nome); L = []
    for x in membros:
        k, ref, cargo, *r = x; m = dict(id=f'{s}-{k}', ref=ref, cargo=cargo)
        for a, b in (r[0] if r else {}).items(): m[a] = [f'{s}-{y}' for y in b] if isinstance(b, list) else (b if b is True else f'{s}-{b}')
        L.append(m)
    M['organizacoes'].append(dict(id=s, tipo=tipo, nome=nome, sede='lugar:' + sede, lema=lema, resumo=resumo, notas=notas, npcs=list(npcs), membros=L,
                                  figurantes=[dict(id=f'{s}-f{i}', nome=n, notas=t, imgs=[]) for i, (n, t) in enumerate(figurantes)], imgs=[fig(i) for i in imgs], visto=visto))

T = 'Da família Titanus'
n = lambda x: 'npc:ic-n-' + x

org('Casa Titanus', 'familia', 'ic-vathia', 'A família do Ícaro: ferreiros e portadores de escudo, na torre mais alta de Vathia.',
    'Os Titanus são o ramo grego dos Bellacord. A família inteira compôs, ao longo de gerações, uma música enorme, e os Titanus guardam o ritmo: são os tambores, “os Tímpanos”. Do resto da família o Ícaro só conhece nomes distantes.\n\nPara ganhar lugar na linha de escudos, todo jovem Titanus cumpria os [[Os Trabalhos e as Têmperas|Trabalhos]]. Em 21 de dezembro de 2025, por seis votos a cinco, a família parou com eles.\n\n**Pararam:** [[Mena]], [[Stavros]], [[Zoe]], [[Ianthe]], [[Theodora]] e o Ícaro.\n**Queriam continuar:** [[Atlas]], [[Pírra]], [[Dédalo]], [[Nikandros]] e [[Eleni]].\n\nDesde 1870 há trégua com os [[Kalogerakos]].',
    [('atlas', n('atlas'), 'Avô, patriarca', dict(par=['mena'])), ('mena', n('mena'), 'Avó'), ('stavros', n('stavros'), 'Tio-avô, mestre dos tambores'),
     ('nikandros', n('nikandros'), 'Tio, capitão do Trovão', dict(pais=['atlas', 'mena'], par=['eleni'])), ('eleni', n('eleni'), 'Tia, ceramista'),
     ('dedalo', n('dedalo'), 'Pai, ferreiro', dict(pais=['atlas', 'mena'], par=['ianthe'])), ('ianthe', n('ianthe'), 'Mãe, comanda a linha de escudos'),
     ('zoe', n('zoe'), 'Tia, veleira', dict(pais=['atlas', 'mena'], par=['estevao'])), ('estevao', n('estevao'), 'Marido da Zoe'),
     ('theodora', n('theodora'), 'Tia, curandeira', dict(pais=['atlas', 'mena'])), ('sevastos', n('sevastos'), 'Pai da Myrto'),
     ('teseu', n('teseu'), 'Primo', dict(pais=['nikandros', 'eleni'])), ('andreas', n('andreas'), 'Primo, gêmeo', dict(pais=['nikandros', 'eleni'])), ('petros', n('petros'), 'Primo, gêmeo', dict(pais=['nikandros', 'eleni'])),
     ('pirra', n('pirra'), 'Irmã mais velha', dict(pais=['dedalo', 'ianthe'])), ('icaro', 'personagem:ic-icaro', 'Filho do meio', dict(pais=['dedalo', 'ianthe'])), ('iris', n('iris'), 'Irmã caçula', dict(pais=['dedalo', 'ianthe'])),
     ('yannis', n('yannis'), 'Primo', dict(pais=['zoe'])), ('nikos', n('nikos'), 'Primo', dict(pais=['zoe', 'estevao'])),
     ('myrto', n('myrto'), 'Prima', dict(pais=['theodora', 'sevastos']))],
    npcs=[
        gente('Atlas', 'Avô do Ícaro, patriarca', 'Aliado', img='atlas', id='atlas', povo=T, jeito='Voz mansa. Batuca quatro por quatro em qualquer mesa.',
              notas='Setenta e seis anos, surdo do ouvido esquerdo. Era ele quem dava os Trabalhos.\n\nEm 1º de novembro de 2025 chorou com a taça na mão. Em 21 de dezembro mostrou [[A rachadura]] à família. Perguntado sobre quem eram os sete do sino, só tinha uma resposta: “Eu não perguntei.”\n\nDeu ao Ícaro as duas passagens do [[Círculo de Atenas]]. Faz 77 anos em 19 de janeiro.'),
        gente('Mena', 'Avó do Ícaro', 'Aliado', img='mena', id='mena', povo=T,
              notas='Setenta e três anos. Sabe de cor a parte dos Titanus na música da família. Chama o Ícaro de passarinho.\n\nVinha perdendo palavras. Em 21 de dezembro de 2025 o Ícaro virou a taça, e as que estavam nela voltaram: figo, mar, os nomes dos netos. Na mesma noite ela ainda perdeu duas.\n\n> “Liberdade não se paga com gente, Atlas.”'),
        gente('Stavros', 'Tio-avô, mestre dos tambores', 'Aliado', img='stavros', id='stavros', povo=T, jeito='Figos e piadas.',
              notas='Setenta e um anos, irmão do [[Atlas]]. Surdo: sente o ritmo pelos pés descalços. O batuque dele, três batidas e uma pausa, faz a rachadura parar de puxar.\n\n> “Você pulou no três. Tudo nessa família cai no quatro.”'),
        gente('Dédalo', 'Pai do Ícaro, mestre ferreiro', 'Aliado', img='dedalo', id='dedalo', povo=T, jeito='Fala pouco, cobra muito.',
              notas='Quarenta e nove anos, feitos em 11 de novembro. Forjou a lança do Ícaro e, em dezembro de 2025, refez a ponta com o aço das duas espadas dos Sartori. Foi ele quem lembrou da [[Academia]] quando se perguntou quem investiga uma coisa como a rachadura.'),
        gente('Ianthe', 'Mãe do Ícaro, comanda a linha de escudos', 'Aliado', img='ianthe', id='ianthe', povo=T, jeito='Calorosa, direta, xinga como marinheiro.',
              notas='Quarenta e cinco anos. Guarda uma das duas chaves da Sala. Foi com o [[Nikandros]] à mesa do [[Savarese]] e trouxe de volta o prazo de 20 de março. Prometeu à [[Agnese]] devolver o sino de 1611 depois de 21 de dezembro de 2026.\n\nQuer uma carta do Ícaro toda semana durante a viagem.'),
        gente('Pírra', 'Irmã mais velha do Ícaro', 'Aliado', img='pirra', id='pirra', povo=T,
              notas='Vinte e cinco anos. Cumpriu os Trabalhos aos vinte e carrega um escudo-torre de bronze. Votou para continuar os Trabalhos.\n\nEm 20 de dezembro de 2025 segurou a [[Viola]] na prancha do barco para o [[Dario]] fugir, e voltou com o ombro fora do lugar.'),
        gente('Íris', 'Irmã caçula do Ícaro', 'Aliado', img='iris', id='iris', povo=T, quer='Aprender a lutar de lança, como o irmão.',
              notas='Dez anos, feitos em 3 de outubro. Sempre com arco e aljava. Na feira de [[Gythio]] ganhou uma fita azul de menção honrosa.\n\nEm 1º de novembro de 2025 foi escondida atrás do [[Teseu]] até a [[Gruta do Eco]]. Achou o vidro verde no baú do [[Trovão]]. Fez amizade com a [[Myrto]].'),
        gente('Nikandros', 'Tio do Ícaro, capitão do Trovão', 'Aliado', img='nikandros', id='nikandros', povo=T,
              notas='Cinquenta e um anos. Uma tempestade levou a carga do navio há sete anos, e a dívida foi parar nas mãos de um homem de Nápoles. Pagava com recados, pela lanterna verde de [[Porto Kagio]].\n\nEm 9 de dezembro de 2025 o Ícaro o salvou de ser trancado e queimado na torre. Na madrugada seguinte, contou tudo à família.\n\nVeja [[A dívida do Nikandros]].'),
        gente('Eleni', 'Tia do Ícaro, ceramista', 'Aliado', img='eleni', id='eleni', povo=T, notas='Quarenta e sete anos. Faz uma estatueta de barro de cada criança da casa. Gravou no barro a palavra da avó [[Mena]].'),
        gente('Zoe', 'Tia do Ícaro, veleira', 'Aliado', img='zoe', id='zoe', povo=T, notas='Quarenta e quatro anos. Costura as velas da família. O marido, [[Estêvão]], sumiu no mar. Votou contra o sino: “Algum dos sete tem filho?”'),
        gente('Estêvão', 'Marido da Zoe', 'Desconhecida', id='estevao', busto='viajante', visto=True, notas='Sumiu no mar há quatro anos. O [[Nikos]] ainda espera por ele no [[Mirante das Esperas]].'),
        gente('Teseu', 'Primo do Ícaro, aventureiro', 'Amigável', img='teseu', id='teseu', povo=T,
              notas='Vinte e um anos, filho do [[Nikandros]]. Fazia os Trabalhos ao mesmo tempo que o Ícaro, em corrida. Ficou com a Têmpera Eco do Golpe.\n\nEm 22 de dezembro de 2025, às quatro da manhã, partiu de [[Porto Kagio]] no Evdokia, com o próprio nome, para virar aventureiro. Volta em março e quer revanche.'),
        gente('Andreas', 'Primo do Ícaro, gêmeo', 'Amigável', img='gemeos', id='andreas', povo=T, notas='Onze anos. Marca o placar dos Trabalhos a giz na parede da torre. O dia do santo dele é 30 de novembro.'),
        gente('Petros', 'Primo do Ícaro, gêmeo', 'Amigável', img='gemeos', id='petros', povo=T, notas='Onze anos. Espada de pau o dia todo. Quebrou a perna quando a viga da escola caiu, em 6 de setembro de 2025.'),
        gente('Yannis', 'Primo do Ícaro, o da lira', 'Amigável', img='yannis', id='yannis', povo=T, notas='Vinte e dois anos, filho da [[Zoe]]. O único Titanus que toca melodia, o que o avô nunca aceitou. Foi embora para o norte.'),
        gente('Nikos', 'Primo pequeno do Ícaro', 'Amigável', img='nikos', id='nikos', povo=T, notas='Cinco anos, filho da [[Zoe]]. Espera o pai no [[Mirante das Esperas]] todo fim de tarde.'),
    ], imgs=['casa-titanus'])

org('Kalogerakos', 'familia', 'ic-vathia', 'A outra torre alta de Vathia, do lado do mar.',
    'Em 1870 um irmão morreu de cada lado, e as duas casas juraram na igreja a trégua que ainda vale. Não se visitam, não casam entre si e não fazem negócio.\n\nO [[Teseu]] foi lá cobrar dinheiro para a dívida do pai dele, em 2025.',
    [('yorgos', n('yorgos'), 'Chefe da casa'), ('dafni', n('dafni'), 'Filha única', dict(pais=['yorgos']))])

org('Stavrou', 'familia', 'ic-vathia', 'Pai e filha, donos do kafeneio.', 'O [[Mitsos]] é viúvo. No dia do aniversário da [[Rhea]] sempre tem bolo de laranja.',
    [('mitsos', n('mitsos'), 'Dono do kafeneio'), ('rhea', n('rhea'), 'Filha', dict(pais=['mitsos']))])

org('Mavrakis', 'familia', 'ic-exochori', 'Família de Exochori que queria a terra da capela.', 'O pai arrendava da paróquia a terra e a fonte de [[Capela de São Jorge|São Jorge]].',
    [('yannis', n('yannis-mavrakis'), 'Pai'), ('giorgos', n('giorgos'), 'Filho, preso', dict(pais=['yannis'])), ('michalios', n('michalios'), 'Primo'), ('stamos', n('stamos'), 'Primo'), ('nikitas', n('nikitas'), 'Primo')],
    npcs=[gente('Stamos', 'Primo do Giorgos', 'Hostil', id='stamos', busto='viajante', notas='Perseguia a [[Myrsini]] com o [[Giorgos]].'), gente('Nikitas', 'Primo do Giorgos', 'Hostil', id='nikitas', busto='viajante', notas='Perseguia a [[Myrsini]] com o [[Giorgos]].')])

org('Família do Panagiotis', 'familia', 'ic-exochori', 'Os pastores que perderam dois filhos na garganta.', 'O [[Lefteris]] e o [[Manos]] morreram no [[Viros]], em agosto de 2025.',
    [('panagiotis', n('panagiotis'), 'Pai'), ('aris', n('aris'), 'Filha', dict(pais=['panagiotis'])), ('lefteris', n('lefteris'), 'Filho', dict(pais=['panagiotis'], morto=True)), ('manos', n('manos'), 'Filho', dict(pais=['panagiotis'], morto=True))])

org('Kouris', 'familia', 'ic-kita', 'Um dos lados da rixa de Kita.', 'Perderam um homem em março de 2025, na briga das oliveiras. Do outro lado estão os [[Darzanos de Kita]].',
    [('lefteris', n('lefteris-kouris'), 'Sobrinho do morto')])

org('Darzanos de Kita', 'familia', 'ic-kita', 'O outro lado da rixa de Kita.', 'Um deles, o [[Darzanos]], virou bandoleiro no [[Kelefa]] e cobrava [[Itilo]]. Está preso em [[Areopoli]] desde o fim de outubro de 2025. Do outro lado estão os [[Kouris]].',
    [('giorgos', n('darzanos'), 'Chefe dos bandoleiros'), ('kostas', n('kostas'), 'Bandoleiro', dict(sup='giorgos'))],
    npcs=[gente('Giorgos Darzanos', 'Chefe dos bandoleiros de Kelefa', 'Hostil', img='darzanos', id='darzanos',
                notas='Usava o castelo para cobrar proteção de [[Itilo]]. Preso vivo pelo Ícaro, pela [[Nyx]] e pela [[Rhea]] em 28 de outubro de 2025, e levado ao [[Kanellos]] com o [[Kostas]] e o sentinela.'),
          gente('Kostas', 'Homem do Darzanos', 'Hostil', id='kostas', busto='guerreiro', notas='Preso no [[Kelefa]] em 28 de outubro de 2025.')])

org('Tripulação do Trovão', 'outra', 'ic-o-trovao', 'Os homens do tio Nikandros.', 'Cinco no mar: o capitão e quatro. O [[Kostis]] embarca às vezes. O [[Kolias]] sonha com uma vaga, mas o tio diz que ele não sabe calar a boca.',
    [('nikandros', n('nikandros'), 'Capitão'), ('kostis', n('kostis'), 'Às vezes embarca', dict(sup='nikandros'))])

org('Guarda de Areopoli', 'guarda', 'ic-areopoli', 'Quatro guardas e um sargento.', 'Prenderam o [[Giorgos]] em outubro de 2025 e receberam os presos do [[Kelefa]].',
    [('kanellos', n('kanellos'), 'Sargento')],
    npcs=[gente('Sargento Kanellos', 'Guarda de Areopoli', 'Amigável', id='kanellos', busto='guerreiro',
                notas='Comanda os quatro guardas. Em 13 de outubro de 2025 aceitou patrulhar a capela da [[Myrsini]] e receber a denúncia do incêndio. Em 8 de novembro, na festa dos Taxiarcas, acenou para o Ícaro com a cabeça.')])

org('Anciãos de Areopoli', 'corte', 'ic-areopoli', 'Doze velhos, um por torre grande da Mani de dentro.', 'Reúnem-se na escadaria da igreja dos Taxiarcas. O [[Papas Gerasimos]] é o notário deles, e a [[Kyra Eleftheria Mavromichali|Senhora de Limeni]] guarda a chave do baú.',
    [('gerasimos', n('gerasimos'), 'Notário das tréguas')], lema='A Mani nunca teve dono.')

org('Os do Salomão', 'outra', 'ic-monemvasia', 'Gente que compra sinos, dívidas e serviços, e que trabalha para um nome só.',
    'O Ícaro conhece dois ramos. A [[Agnese]] cuida do sino e queria quebrar a agulha para que ele nunca tocasse. O [[Savarese]] cobra dívidas e paga vigias.\n\nO próprio Salomão é só um nome.\n\nO [[Dario]] e a [[Livia]] deviam doze serviços à Agnese. Ficaram livres em 21 de dezembro de 2025.',
    [('agnese', n('agnese'), 'Enviada em Monemvasia'), ('savarese', n('savarese'), 'Cobrador, de Nápoles'), ('viola', n('viola'), 'Guarda do barco', dict(sup='savarese')), ('machado', n('homem-do-machado'), 'Preso', dict(sup='savarese')),
     ('livia', n('livia'), 'Já livre', dict(sup='agnese')), ('dario', n('dario'), 'Já livre', dict(sup='agnese'))],
    npcs=[
        gente('Agnese Corvo', 'Enviada do Salomão em Monemvasia', 'Neutro', img='agnese', id='agnese',
              notas='Quarenta e um anos, italiana. Em 13 de setembro de 2025 a carta dela contou ao Ícaro para que serve o sino. Mandou os irmãos Sartori quebrarem a agulha em Kythira.\n\nVeio a [[Vathia]] em 18 de dezembro e levou a ficha de chumbo nº 7. Admitiu: “Mandei gente armada a uma casa com criança. Isso é meu.” Vai receber o sino de 1611 inteiro depois de 21 de dezembro de 2026.'),
        gente('Livia Sartori', 'Espadachim, 41 duelos vencidos', 'Neutro', img='livia-sartori', id='livia', foco=30,
              notas='Irmã do [[Dario]], de um teatro ambulante de Bérgamo. Perdeu para o Ícaro em 3 de dezembro de 2025, na [[Casa da Theodora]], e de novo na revanche de 19 de dezembro, nas [[Ruínas de Vathia]], por muito pouco. São as duas únicas derrotas dela.\n\nEnsinou a ele a finta dela.'),
        gente('Dario Sartori', 'Espadachim, irmão da Livia', 'Amigável', img='dario-sartori', id='dario',
              notas='Cresceu no palco e completa as frases da irmã. Perdeu para o Ícaro em 3 de dezembro de 2025 e achou graça até da sopa. Guarda uma coroa de latão que o pai fez; o Ícaro devolveu.\n\nEm 20 de dezembro sentou disfarçado na mesa do [[Savarese]], decorou a página e fugiu a nado.'),
    ])

org('Liga dos Licenciados', 'oficio', 'ic-kalamata', 'Dá licença de magia e fiscaliza runas e recarregadores.',
    'Nasceu em Paris em 1791. A chefe é a arquimaga Seraphine Vautrin, que dizem ter parado sozinha uma enchente do Sena.\n\nA sede da região é em [[Kalamata]]. Por condição da [[Rhea]], a Liga contrata os barqueiros de [[Pyrgos]] como guias.',
    [('foteinos', n('foteinos'), 'Mestre da sede'), ('eirini', n('eirini'), 'Inspetora', dict(sup='foteinos')), ('despina', n('despina'), 'Licenciada', dict(sup='eirini')), ('rhea', n('rhea'), 'Turma de guias, em fevereiro', dict(sup='foteinos'))],
    npcs=[
        gente('Mestre Kyriakos Foteinos', 'Chefe da sede em Kalamata', 'Neutro', id='foteinos', busto='nobre', notas='Comprou do Ícaro o pó de luz do [[Jardim Pálido]] por 80 po, em 27 de outubro de 2025.'),
        gente('Eirini Vlassi', 'Inspetora da Liga', 'Amigável', img='eirini', id='eirini', foco=14,
              notas='Uns cinquenta anos, livro de registros sempre à mão. Na festa do telhado, em 28 de setembro de 2025, viu a mão que levou a caixa e deixou o Ícaro decidir. No dia seguinte ouviu a confissão da [[Despina]] e deixou a escola aberta até o exame.\n\nEscreveu o nome do Ícaro duas vezes no livro: “justo” e “mente mal”.'),
    ])

org('Academia do Farol', 'ordem', 'ic-alexandria', 'Estudiosos que leem inscrições antigas, medem o céu e mandam expedições a ruínas.',
    'O Ícaro só a conhece pela Gazeta. Pagam bem por objetos antigos inteiros e por guias. Montaram de novo as engrenagens achadas em [[Antikythera]].\n\nEle vai atrás dela porque o [[Dédalo]] lembrou que é gente que investiga coisas como [[A rachadura]]. Em que ponto de [[Alexandria]] fica, ele ainda não sabe.',
    [('haddad', n('haddad'), 'Exploradora')], visto=False,
    npcs=[gente('Dra. Samira Haddad', 'Exploradora da Academia do Farol', 'Desconhecida', img='haddad', id='haddad', visto=False,
                notas='“A moça que entrou na miragem.” A Gazeta contou que, em agosto de 2025, ela entrou numa miragem do lago de sal de Tozeur amarrada a uma corda e voltou três horas depois com uma tâmara fresca de uma palmeira que não existe mais.\n\nÉ o nome que o Ícaro leva para [[Alexandria]].')])

org('Guilda dos Círculos', 'comercio', 'ic-atenas', 'A dona do teleporte.', 'Tem círculos nas grandes cidades; na Grécia, em [[Atenas]] e em Tessalônica. Custa de 120 a 240 po por pessoa, e o nome de todo viajante fica anotado. O chefe é Casimir Oldenhove, em Bruxelas: “o homem que sabe onde você esteve”.\n\nO [[Atlas]] já tinha comprado duas passagens. A Guilda troca data e destino.', [], visto=False)
org('Concórdia da Colheita', 'ordem', 'ic-esparta', 'Padres e druidas de muitas fés que abençoam os campos por contrato.', 'Sem bênção, a terra rende pouco. O cobrador vem todo mês de junho.\n\n> “Quem não paga a Concórdia come pouco no ano seguinte.”', [], visto=False)
org('Irmandade da Lanterna Branca', 'ordem', 'ic-khan-de-passava', 'Mantém khans de caridade e casas de resgate nos portos.', 'Lanterna branca na porta: uma noite de graça, sem perguntas. Os irmãos saem de barco nas tempestades para buscar náufragos. A chefe é a Madre Agathi, de Patmos.', [], visto=False)
