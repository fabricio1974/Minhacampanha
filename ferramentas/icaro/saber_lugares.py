"""Os lugares do caderno do Ícaro, com quem mora em cada um."""
from saber import lugar, gente, canto, fio

# ------------------------------------------------------------------ Vathia e o cabo
lugar('Vathia', 'vila', 'Vathia', 'A aldeia de torres de pedra seca no fim da Mani, sobre o mar. É a casa do Ícaro.',
      'As torres da [[Titanus]] ficam no alto das falésias, e a [[Torre de Atlas]] é a mais alta. Do outro lado da pracinha, virada para o mar, está a torre dos [[Kalogerakos]]. As duas famílias vivem sob uma trégua jurada em 1870.\n\nEmbaixo das torres passa um túnel por onde o mar entra. Quando o vento vem do sul, ele parece cantar.\n\nA notícia chega com uma ou duas semanas de atraso, e já torta. No kafeneio, alguém sempre lê a Gazeta da Lacônia em voz alta.\n\n> “Rixa passa de avô para neto. A trégua também, enquanto alguém assinar.”',
      governo='Ninguém manda na aldeia inteira. As famílias das torres decidem, e os anciãos de [[Areopoli]] guardam as tréguas.',
      povo='Azeite, mel, pesca e sal tirado das pedras.',
      imgs=[('vathia', 'As torres ao pôr do sol'), ('festa-do-telhado', 'A festa do telhado, na colina, em 28 de setembro de 2025')], tam=1.25,
      npcs=[
          gente('Rhea Stavrou', 'Arqueira, serve café no kafeneio do pai', 'Aliado', img='rhea', id='rhea', povo='A melhor arqueira de Vathia', quer='Ser guia da Liga no [[Jardim Pálido]] e conhecer Kalamata e Atenas.',
                notas='Vinte anos, feitos em 15 de outubro de 2025. É a namorada do [[Ícaro]] desde esse dia: ele encheu um quarto de flores de luz em [[Pyrgos]] e pediu ao nascer do sol.\n\nEm setembro ela contou a dívida do pai, o [[Mitsos]], com o [[Lampros]]. O Ícaro pagou tudo em 24 de outubro. Ela anota num caderninho o que deve a ele e quer pagar com dinheiro dela.\n\nEstava com ele em [[Kastania]], em [[Diros]], no [[Kelefa]], na busca da [[Íris]] na [[Gruta do Eco]], na tocaia de [[Porto Kagio]] e na luta do lagarto.\n\nTem uma vaga na turma de guias da [[Liga]], em [[Kalamata]], a partir de 2 de fevereiro. Janeiro inteiro é dos dois.\n\n**Combinados:** ele pergunta antes de falar por ela, os dois dizem “é segredo” e nunca “nada”, e ninguém esconde perigo.'),
          gente('Mitsos Stavrou', 'Dono do único kafeneio de Vathia', 'Amigável', img='mitsos', id='mitsos', foco=4,
                notas='Pai da [[Rhea]], viúvo. Bebe tsipouro no balcão depois de fechar.\n\nDevia 300 po ao [[Lampros]]. A dívida acabou em 24 de outubro de 2025: o Ícaro pagou e trouxe a quitação assinada. Em 15 de outubro o casal contou o namoro a ele, juntos.'),
          gente('Kolias Grigorakos', 'Pescador do porto de baixo, toca bouzouki', 'Aliado', img='kolias', id='kolias',
                jeito='Fala alto, faz tudo correndo, conta vantagem e depois ri de si mesmo.', quer='Entrar na tripulação do [[Trovão]].',
                notas='Dezenove anos, amigo de infância. Foi a primeira pessoa com quem o Ícaro brigou e a primeira que o defendeu. Chama o Ícaro de “Passarinho”, igual à avó, só para irritar.\n\nNa viagem ao leste tocou num casamento de aldeia até o sol nascer. Na feira de [[Gythio]] quase embarcou para Creta com os homens do [[Lazaros]]; o Ícaro o convenceu a ficar e pagou 15 po ao marinheiro. A trupe do teatro mandou que ele voltasse na primavera.'),
          gente('Despina Antonakou', 'Professora e recarregadora de pedras-de-luz', 'Amigável', img='despo', id='despina',
                notas='Foi professora do Ícaro. A aldeia a chama de Kyra Despo.\n\nDeu aula três anos com a licença do pai morto. Na madrugada de 29 de setembro de 2025 decidiu contar tudo à inspetora [[Eirini]], e o Ícaro foi junto. Em 27 de outubro passou no exame da [[Liga]] em [[Kalamata]], com ele de testemunha: licença de um ano e 3 po por mês.'),
          gente('Martis “Manopla”', 'Aprendiz do Dédalo na Bigorna', 'Amigável', img='martis', id='martis', foco=20, jeito='Educado. Fala de metal com os olhos brilhando e pede desculpa quando fala rápido demais.',
                notas='Dezoito anos, órfão de [[Kalamata]]. O [[Dédalo]] o trouxe há dois anos. Perdeu a mão esquerda numa explosão de pedra-de-luz, e a manopla de prata quem fez foi o Dédalo.\n\nMora na [[Bigorna]], come na mesa dos Titanus e chama o pai do Ícaro de “mestre”. Quando o Ícaro entra na forja, ele fica quieto.'),
          gente('Dafni Kalogeraki', 'Filha da torre do lado do mar', 'Neutro', img='dafni', id='dafni',
                notas='Vinte e um anos, filha única do [[Yorgos]]. O Ícaro a conhece de vista desde sempre: na missa, na pracinha, do outro lado. Dizem que tem a língua afiada e que vai casar com um primo de [[Kita]].\n\nEm 24 de setembro de 2025, antes do sol, nas [[Ruínas de Vathia]], contou por que o [[Teseu]] ia à torre dela: cobrar a dívida do tio [[Nikandros]]. Os dois treinaram um duelo sem fio, e o Ícaro venceu por 2 a 1. No dia 30 o [[Atlas]] proibiu que ele ficasse a sós com ela.'),
          gente('Yorgos Kalogerakos', 'Chefe da outra família de Vathia', 'Desconfiado', id='yorgos', busto='nobre',
                notas='Pai da [[Dafni]], da torre do lado do mar. A porta vermelha no kafeneio do [[Mitsos]] foi um aviso dele, segundo a filha.\n\nEntre a casa dele e a [[Titanus]] existe uma rixa de sangue de 1870, adormecida por uma trégua jurada na igreja.'),
          gente('Kyr Vangelis', 'Carroceiro', 'Neutro', id='vangelis', busto='idoso',
                notas='O único da praça de Vathia que tem cavalos: dois, baixos e peludos, acostumados com pedra. Leva azeite até [[Areopoli]]. Alugou os dois ao Ícaro em 1º de novembro de 2025, por 3 po o dia.'),
          gente('Zaya', 'Caçadora de feras', 'Amigável', img='zaya', id='zaya', povo='Do povo pequenino', jeito='Ri antes de bater. Não aceita piada sobre altura.', quer='Estar no túmulo sem nome de Elafonisos em 13 de janeiro, com a aliança no bolso.',
                notas='Vinte e seis anos. Em 17 de dezembro de 2025 caiu do muro em cima da mesa da família, atrás de um lagarto do tamanho de uma carroça. O bicho tinha engolido a bolsa dos 500 e também uma aliança com as letras L.A., que um amigo pediu para ela guardar.\n\nLutou ao lado do Ícaro e da [[Rhea]] no [[Lagar velho]] e assou o lagarto na praça no dia seguinte.'),
          gente('Elpida “Barro-Quente”', 'Foi aprendiz da tia Eleni na olaria', 'Amigável', img='elpida', id='elpida', jeito='Ri fácil e suja todo mundo de barro.',
                notas='Vinte anos. Amassou o barro da plaquinha da avó [[Mena]]. Partiu de Vathia em 1º de outubro de 2025, para Hidra.'),
          gente('Doutor Pavlos', 'Curandeiro de estrada', 'Neutro', img='pavlos', id='pavlos', povo='Médico e herborista, sem magia nenhuma',
                notas='Velho andarilho de cajado cheio de cantis. Foi ele quem desceu ao leito do rio no [[Viros]] e trouxe os corpos do [[Lefteris]] e do [[Manos]]. Chegou a Vathia na noite de 2 de setembro de 2025, com a notícia.'),
      ],
      locais=[
          canto('Torre de Atlas', 'A torre mais alta da aldeia. No pátio ficam a cisterna, o muro baixo sobre o despenhadeiro e a figueira do avô, com uma ferida branca no tronco e uma muda nova no canto do sol: o Ícaro cortou o galho em 28 de agosto de 2025, e a [[Íris]] rega a muda todo dia.'),
          canto('A sala da torre', 'A lareira, a mesa grande, os escudos da família na parede. Na cozinha, a [[Mena]] guarda a plaquinha de barro com a palavra Eleftheria, liberdade.', 'casa-titanus'),
          canto('A Bigorna', 'A forja do [[Dédalo]], na base da [[Torre de Atlas]]. O martelo começa antes do sol. Ao fundo, a porta de bronze que só o avô abria. Desde dezembro de 2025 a Sala atrás dela tem duas fechaduras, e uma das chaves fica com a [[Ianthe]].', 'bigorna'),
          canto('A Sala das Provas', 'Atrás da porta de bronze da [[Bigorna]]. É na parede dela que está [[A rachadura]].'),
          canto('Torre dos Tambores', 'Onde o tio-avô [[Stavros]] toca, descalço, sentindo o ritmo pela pedra.'),
          canto('Torre de Ianthe', 'A torre da linha de escudos. Quem treina ali sai com marca.'),
          canto('Mirante das Esperas', 'A beira do penhasco de onde se olha o mar. O pequeno [[Nikos]] espera o pai ali todo fim de tarde.'),
          canto('Kafeneio do Mitsos', 'O único da aldeia. Café, cartas e boatos, alguns verdadeiros. No pátio dos fundos, em 21 de dezembro de 2025, o Ícaro derrubou o [[Teseu]] quatro vezes seguidas e depois o fez bater até acertar.'),
          canto('A escola', 'A viga cedeu na tempestade de 6 de setembro de 2025. O Ícaro a levantou com a lança, e o [[Petros]] quebrou a perna em dois lugares. A festa de 28 de setembro pagou o telhado.'),
          canto('Porto de baixo', 'O portinho ao pé da falésia, onde o [[Kolias]] pesca no barco do pai.', p=[22.4588, 36.4521]),
      ],
      ganchos=[
          fio('Fechar a [[A rachadura|rachadura]]. Ela abre uma vez por ano, na meia-noite do solstício.'),
          fio('A dívida do [[Nikandros]]: faltam 400 po, até 20 de março de 2026.'),
          fio('O [[Teseu]] quer outra luta em março, com a corda no chão e tudo.'),
          fio('Um lugar só do Ícaro e da [[Rhea]]: a casa do limoeiro em [[Kardamyli]] ou a terra perto da [[Myrsini]].'),
          fio('A dívida do [[Mitsos]] com o [[Lampros]], paga em 24 de outubro.', True),
          fio('A lanterna verde de [[Porto Kagio]]. Era o tio [[Nikandros]], e ele contou tudo à família.', True),
          fio('O estanho do avô. Era a solda do sino, e virou pó no frio da Sala.', True),
          fio('O sino que não vai tocar. Por seis a cinco, a família parou os Trabalhos.', True),
      ])

lugar('Capela de São Jorge', 'santuario', [22.4718, 36.4498], 'Fora da muralha, onde a aldeia evita passar. É a casa da Myrsini e das abelhas.',
      'O papas velho criou a [[Myrsini]] aqui e morreu no inverno passado. Na madrugada de 8 de setembro de 2025 oito tochas vieram de [[Exochori]], e o [[Giorgos]] jogou a dele no telhado do casebre. O Ícaro entrou na fumaça e derrubou o telhado em chamas com a lança. Mais da metade dos livros do papas queimou; a caixa dele foi salva.\n\nEm 13 de outubro o [[Papas Gerasimos]] registrou a Myrsini como arrendatária da casa, da fonte e dos terraços, com o Ícaro de fiador.',
      npcs=[gente('Myrsini', 'Cuida das abelhas e vende mel', 'Amigável', img='myrsini', id='myrsini',
                  notas='Dezenove anos. Apareceu bebê na porta da capela, numa manhã de São Jorge, com chifres pequenos. A aldeia diz que é filha de um kallikantzaros.\n\nEstava no [[Viros]] quando os sinos pararam e avisou o [[Lefteris]] e o [[Manos]], que subiram mesmo assim. Depois que a guarda prendeu o [[Giorgos]], vive em paz. O Ícaro prometeu protegê-la.\n\nFoi na viagem ao leste em setembro e voltou com uma muda de laranjeira.')],
      ganchos=[fio('O Ícaro é fiador da [[Myrsini]] na paróquia.'), fio('Quem perseguia a Myrsini: o [[Giorgos]] e os primos, de olho na terra e na fonte.', True)], tam=1.1)

lugar('Ruínas de Vathia', 'ruina', [22.4685, 36.4601], 'As torres abandonadas ao norte da aldeia. Lugar de duelo.',
      'Ninguém vai lá de madrugada. Quase ninguém.\n\n- **24 de setembro de 2025:** duelo de treino com a [[Dafni]], vencido por 2 a 1.\n- **17 de dezembro:** a luta contra o lagarto que engoliu a bolsa, no [[Lagar velho]].\n- **19 de dezembro:** a revanche da [[Livia]], ao amanhecer, na geada. Quatro rodadas, vencidas com um contra-ataque perfeito.',
      locais=[canto('Lagar velho', 'Um lagar de azeite largado, com o bagaço que esquenta sozinho. O lagarto da [[Zaya]] dormia em cima dele. Na toca havia 150 moedas velhas.')], tam=.8)

lugar('Porto Kagio', 'porto', 'Porto Kagio', 'O porto da família, onde fica o Trovão.',
      'A enseada mais abrigada do cabo, com uma torre de vigia no alto. É daqui que saem os caíques para [[Kythira]].\n\nNa noite de 9 de dezembro de 2025, do morro acima da torre, o Ícaro e a [[Rhea]] viram quem acendia a lanterna verde: o tio [[Nikandros]]. Três homens de um barco preto vinham trancar a porta e queimar a torre com ele dentro. A Rhea estourou o barril de óleo com uma flecha, e o Ícaro derrubou os três sem matar nenhum.\n\nOs pescadores fizeram um acordo com ele em 11 de outubro: ficam longe das grutas das focas até janeiro e pagam 3 po por mês.',
      imgs=[('porto-kagio', 'O porto da família')], povo='Pescadores e barqueiros.',
      npcs=[
          gente('Kapetan Stelios', 'Capitão de caíque', 'Amigável', img='kapetan-stelios', id='kapetan-stelios',
                notas='O Ícaro pescou de noite no barco dele em outubro de 2025. É por ele que chegam os 3 po por mês dos pescadores, e foi ele quem trouxe o recado do [[Phokion]] em 31 de outubro.\n\nEm 3 de dezembro levou o Ícaro a [[Kythira]]. Enjoa no mar, e jogou pão na água quando uma serpente enorme passou ao longe.\n\nConta que uma estrangeira visita todo dia 13 um túmulo sem nome em [[Elafonisos]] e atira vaso em quem chega perto.'),
          gente('O homem do machado', 'Homem do Savarese', 'Hostil', img='machado', id='homem-do-machado', foco=6,
                notas='Chefiava os três que tentaram trancar o [[Nikandros]] na torre e pôr fogo, em 9 de dezembro de 2025. Derrubado pelo Ícaro, contou quem estava no barco preto: o [[Savarese]], com o livro de dívidas. O Nikandros entregou os três ao guarda do porto.'),
          gente('O náufrago do farol', 'Estrangeiro, sobrevivente do navio', 'Desconhecida', id='naufrago', busto='viajante',
                notas='Uns quarenta anos. Único sobrevivente do navio que bateu na rocha do [[Tainaron]] na tempestade de 31 de outubro de 2025. A [[Lambrini]] o tirou da água, e a [[Rhea]] pôs o braço dele no lugar.\n\nFala uma língua que o Ícaro não conhece e cantarola uma melodia lenta. Desde novembro ajuda a remendar redes no porto.'),
      ],
      locais=[canto('Torre de vigia', 'No alto da enseada. Três piscadas longas da lanterna verde queriam dizer “acabou”.'),],
      ganchos=[fio('Epifania em 6 de janeiro: o padre joga a cruz no mar e os rapazes mergulham para buscá-la.'), fio('Quem acendia a lanterna verde.', True)])

lugar('O Trovão', 'navio', [22.4915, 36.4302], 'O navio de proa de bronze da família, ancorado em Porto Kagio.',
      'Navio do tio [[Nikandros]]. O vidro verde da lanterna ficava escondido no baú da cabine dele; foi a [[Íris]] quem achou.\n\nEm 8 de dezembro de 2025 o Ícaro e a [[Rhea]] viram o Trovão escondido na [[Enseada de Marmari]], de vela arriada e sem luz, enquanto o tio dizia estar em [[Kalamata]].',
      imgs=[('trovao', 'O Trovão no mar aberto')])

lugar('Enseada de Marmari', 'marco', [22.4745, 36.4214], 'Uma enseada de areia no caminho do cabo.',
      'Fica entre [[Porto Kagio]] e o [[Tainaron]]. Foi aqui que o [[Trovão]] estava escondido ao anoitecer de 8 de dezembro de 2025, com quatro homens a bordo. O tio [[Nikandros]] saiu a remo, sozinho.', tam=.9)

lugar('Cabo Tainaron', 'farol', 'Farol do Tainaron', 'A ponta sul da Mani e da Grécia continental, com o farol de 1882.',
      'Uma trilha leva até o farol, passando por um mosaico romano. É a única luz por quilômetros.\n\nEm 31 de outubro de 2025 o vidro da lanterna estourou na tempestade, e um navio estrangeiro bateu na rocha. Em 8 de dezembro o Ícaro e a [[Rhea]] dormiram aqui antes da tocaia de [[Porto Kagio]].',
      imgs=[('tainaron', 'O cabo e o mar do sul'), ('farol', 'O farol em noite de tempestade')], tam=1.15,
      npcs=[
          gente('Lambrini', 'Faroleira do cabo', 'Amigável', img='lambrini', id='lambrini',
                notas='Cuida do farol há trinta anos. O Ícaro a conheceu em 1º de novembro de 2025. Ela viu a [[Íris]] e o [[Teseu]] entrarem na gruta que canta.\n\nTirou da água o único sobrevivente do naufrágio e ficou com ele até ele melhorar.'),
          gente('Phokion', 'Guardião das grutas das focas', 'Amigável', img='phokion', id='phokion', povo='Homem-foca, monge', jeito='Fala pouco e termina as frases com “o mar escuta”.',
                notas='Guarda as grutas onde as focas-monge têm os filhotes no outono. Em 10 de outubro de 2025 jogou a dinamite para longe da ninhada, com o Ícaro ao lado. Deu a ele uma pérola negra e passagem livre nas grutas do mar.\n\nEm 31 de outubro pagou o aviso que devia: “Hoje à noite o mar vem com tudo. O cabo fica sozinho.”'),
      ],
      locais=[canto('Grutas das focas', 'As grutas do mar ao pé do cabo. O Ícaro tem passagem livre, dada pelo [[Phokion]].', p=[22.4868, 36.3905]),
              canto('Mosaico romano', 'No meio da trilha do farol, a céu aberto.')],
      ganchos=[fio('O Ícaro deve à [[Lambrini]] uma noite acendendo o farol com ela, em noite de tempestade.'), fio('O acordo dos pescadores com as grutas das focas vale até janeiro.')])

lugar('Gruta do Eco', 'gruta', [22.4844, 36.3862], 'Debaixo do farol do Tainaron. Cantava com o vento até 1º de novembro de 2025.',
      'A boca fica no meio da escada cortada na pedra, ao lado do farol. Por dentro: uma rampa úmida cheia de furos, uma sala redonda com três passagens (a esquerda desce para a água, a do meio vai ao salão, a direita sobe até uma saliência) e um salão fundo com uma piscina de água do mar.\n\nFoi o Terceiro Trabalho. O Ícaro achou a [[Íris]] escondida, com o joelho ralado, e a levou no colo até a [[Rhea]]. Depois prendeu [[Eco]] na taça de bronze, e a gruta parou de cantar.\n\nNa parede do fundo há riscos numa letra que ninguém conhece.',
      npcs=[gente('O Eco', 'Criatura do salão fundo', 'Desconhecida', id='eco', povo='Fumaça cinza e água', busto='criatura', visto=True,
                  notas='Da altura de dois homens. Repetia vozes e devolvia o que faziam contra ele. Quando o Ícaro guardou a lança e dançou, ele só dançou junto.\n\nTinha no peito fagulhas com palavras que a avó [[Mena]] perdeu. O Ícaro o prendeu na taça em 1º de novembro de 2025. Em 21 de dezembro virou a taça, e as palavras voltaram para ela.')],
      ganchos=[fio('Os riscos no salão da gruta. Ninguém leu, e a passagem da esquerda também ficou para trás.'), fio('O Terceiro Trabalho: a taça com as palavras da [[Mena]].', True)], tam=1.05)

# ------------------------------------------------------------------ Mani de dentro
lugar('Gerolimenas', 'porto', 'Gerolimenas', 'Portinho no fim da estrada oeste da Mani.',
      'Tem um khan onde se fecha negócio e se arruma briga. Em 24 de outubro de 2025 o Ícaro pagou aqui a dívida do [[Mitsos]], e o [[Lampros]] cobrou 90 po de juros.\n\nEm 20 de dezembro, noite de lua nova, o [[Savarese]] recebeu os devedores no barco dele. O Ícaro ficou em casa. O [[Dario]] sentou na cadeira nº 7, decorou a página das sete linhas, foi desmascarado e fugiu a nado. A [[Pírra]] segurou a guarda na prancha e voltou com o ombro fora do lugar.\n\nA tempestade do fim de setembro afundou três caíques.',
      imgs=[('gerolimenas', 'As casas do porto, debaixo do paredão')], povo='Pescadores.',
      npcs=[
          gente('Nyx “Sete-Vidas”', 'Espadachim de aluguel do khan', 'Amigável', img='nyx', id='nyx', povo='Do povo-gato',
                notas='Mercenária. Dorme no estábulo com um gatinho branco e entra em qualquer briga que pague. O Ícaro a conhece desde setembro de 2025.\n\nO espadão dela rachou no [[Kelefa]], e o [[Dédalo]] consertou. Em 28 de outubro lutou lá ao lado do Ícaro e da [[Rhea]], levou dois cortes no braço e deu o golpe que derrubou o [[Darzanos]]. Ficou com a espada longa dele.'),
          gente('Kostis “Rede-Firme”', 'O melhor pescador de Gerolimenas', 'Neutro', img='kostis', id='kostis', jeito='Calmo, de humor seco.',
                notas='Vinte e quatro anos, às vezes tripulante do [[Trovão]]. O [[Kolias]] não gosta dele: os dois querem a mesma vaga no barco.'),
          gente('Kyr Lampros', 'Agiota', 'Desconfiado', id='lampros', busto='nobre',
                notas='Emprestou 300 po ao [[Mitsos]] e queria o kafeneio, ou a [[Rhea]], se ele não pagasse até 1º de dezembro. O Ícaro pagou em 24 de outubro de 2025, no khan, e ele assinou a quitação.'),
          gente('Ettore Savarese', 'Cobrador do Salomão, de Nápoles', 'Hostil', img='savarese', id='savarese', visto=False, foco=14,
                notas='O Ícaro ainda não falou com ele. Dizem que usa luvas brancas e nunca pisa em terra. Compra dívidas e cobra em favores. Tem um livro com os devedores por cidade: na página de [[Vathia]] estão “Titanus, N. — 900” e, mais antigo, “Titanus, A. — estanho”.\n\nEm 20 de dezembro de 2025 ficou com os 500 do [[Nikandros]]. Faltam 400, até 20 de março. Queria a dívida no nome do [[Teseu]]: “O filho sabe cobrar.”\n\nPaga gente para vigiar os sete da [[A página das sete linhas|página das sete linhas]].'),
          gente('Viola', 'Guarda do barco do Savarese', 'Hostil', id='viola', busto='guerreiro', visto=False,
                notas='Só pelo que a [[Pírra]] e o [[Dario]] contaram: guarda a prancha do barco. Torceu o braço da Pírra em 20 de dezembro de 2025 e perguntou pelo Ícaro.'),
          gente('Iordanis', 'O homem da cadeira nº 7', 'Desconhecida', id='iordanis', busto='viajante', visto=False,
                notas='O Ícaro só ouviu falar. Apareceu em 20 de dezembro de 2025 gritando “Essa cadeira é minha” e derrubou o disfarce do [[Dario]]. A linha dele no livro do [[Savarese]] estava riscada, e ele estava vivo.'),
      ],
      locais=[canto('Khan de Gerolimenas', 'Estalagem, estábulo e mesa de negócio. A [[Nyx]] mora aqui.')],
      ganchos=[fio('Os 400 po que faltam ao [[Savarese]], até 20 de março de 2026.'), fio('A mesa de 20 de dezembro, com a ficha de chumbo nº 7.', True)])

lugar('Kita', 'vila', 'Kita', 'Vila de torres da Mani de dentro, partida por uma rixa antiga.',
      'O Ícaro só ouviu falar. Os [[Kouris]] e os [[Darzanos de Kita]] brigam há gerações, e em março de 2025 mataram um homem na briga das oliveiras.\n\nA [[Kyra Morfo]] já cantou onze vezes por essa rixa e não quer cantar a décima segunda. Na despedida em [[Itilo]] ela disse: “A gente se vê em Kita.”', visto=False,
      npcs=[gente('Kyra Morfo', 'Carpideira', 'Neutro', img='kyra-morfo', id='kyra-morfo', jeito='Fala devagar, às vezes quase cantando.',
                  notas='Canta os lamentos nos velórios de Kita. Cantou com a avó [[Mena]] quando moças. O Ícaro a conheceu em 28 de outubro de 2025, em [[Itilo]].\n\nEm 8 de novembro, na festa dos Taxiarcas em [[Areopoli]], contou como começou a rixa e falou da placa de bronze no poço do [[Kelefa]].')],
      ganchos=[fio('A rixa dos Kouris e dos Darzanos. O Ícaro disse que já tinha feito a parte dele.')])

lugar('Pyrgos Dirou', 'vila', 'Pyrgos Dirou', 'A vila dos barqueiros das cavernas.',
      'Fica acima da baía de [[Diros]]. Na madrugada de 15 de outubro de 2025, num quarto daqui, o Ícaro fez a surpresa de vinte anos da [[Rhea]] e a pediu em namoro.\n\nA [[Liga]] combinou contratar os barqueiros da vila como guias, por condição da Rhea. Ilias Koutsouris é um deles.',
      npcs=[gente('Nektarios', 'O homem que sumiu no Jardim Pálido', 'Amigável', id='nektarios', busto='viajante',
                  notas='Sumiu por 25 dias. O Ícaro e a [[Rhea]] o acharam vivo no [[Jardim Pálido]] em 14 de outubro de 2025. Não lembrava o próprio nome.'),
            gente('Kyra Vasiliki', 'Procurava o Nektarios', 'Amigável', id='vasiliki', busto='idosa',
                  notas='Pagou 20 po quando o [[Nektarios]] voltou, em 15 de outubro de 2025.')],
      ganchos=[fio('O sumiço do [[Nektarios]].', True)])

lugar('Cavernas de Diros', 'gruta', 'Cavernas de Diros (entrada, na baía)', 'Uma boca de pedra na baía de Pyrgos, com um lago dentro.',
      'Um lago subterrâneo de água transparente, entre colunas que pingam do teto. Os barqueiros levam até uma fenda estreita, e dali para dentro ninguém vai.\n\nO Ícaro e a [[Rhea]] foram, em 14 de outubro de 2025. Tiraram flores de pedra e subiram até o [[Jardim Pálido]].',
      imgs=[('diros-lago', 'O lago de dentro'), ('diros-entrada', 'A boca, vista da praia')])

lugar('Jardim Pálido', 'gruta', [22.3925, 36.6412], 'Uma câmara do tamanho de uma catedral, cheia de cogumelos que brilham.',
      'Fica acima da fenda do lago, nas [[Diros]]. Os cogumelos têm a altura de árvores e pingam luz. O ar cheira doce e faz esquecer.\n\nDe lá vieram a lanterna de fungo, um anel, moedas antigas, flores de luz e um saco de pó de luz, vendido depois ao [[Foteinos]] por 80 po.\n\nA [[Rhea]] quer ser guia aqui na primavera.',
      imgs=[('jardim-palido', 'O jardim, com um homem no fundo para dar a medida')])

lugar('Areopoli', 'cidade', 'Areopoli', 'A pequena capital da Mani de dentro.',
      'Aqui Petrobey Mavromichalis declarou a revolução em 17 de março de 1821. Os doze anciãos se reúnem na escadaria da igreja dos Taxiarcas e decidem rixas, tréguas, pastos e casamentos entre clãs. Todo 17 de março o Livro das Tréguas é aberto na igreja, e os clãs assinam.\n\n- **18 de setembro de 2025:** o Ícaro conheceu o [[Barba-Juhan]].\n- **13 de outubro:** convenceu o [[Kanellos]] a proteger a capela da [[Myrsini]].\n- **8 de novembro:** dançou com a [[Rhea]] na festa dos Taxiarcas.\n\nA Gazeta da Lacônia chega às quintas, com uma semana de atraso. Vangelis Dritsakos é o tabaqueiro.',
      governo='Os [[Anciãos de Areopoli]], um por torre grande. Atenas finge que eles não existem, e eles fingem que Atenas não existe.', imgs=[('areopoli', 'A praça e a torre da igreja')], tam=1.05,
      npcs=[
          gente('Papas Gerasimos', 'Padre e notário das tréguas', 'Amigável', id='gerasimos', busto='monge',
                notas='Guarda o Livro das Tréguas. Em 13 de outubro de 2025 registrou a [[Myrsini]] como arrendatária da capela, com o Ícaro de fiador, por 10 po.'),
          gente('Barba-Juhan', 'Mascate das lanternas', 'Amigável', img='barba-juhan', id='barba-juhan',
                notas='De algum lugar do norte. Não aceita dinheiro: troca histórias e objetos por coisas e notícias de longe. Em 18 de setembro de 2025 trocou o mapa da Lacônia pela história do touro.'),
          gente('Lefteris Kouris', 'Dos Kouris de Kita', 'Desconfiado', id='lefteris-kouris', busto='guerreiro',
                notas='Dezenove anos, de luto pelo tio, morto em março de 2025 na briga das oliveiras. Acha que, com o [[Darzanos]] preso, a casa dele ficou sem vingança. Em 8 de novembro olhou o Ícaro com raiva e foi embora sem falar.'),
      ],
      locais=[canto('Igreja dos Taxiarcas', 'Onde se guardam o Livro das Tréguas e a trégua de 1870 entre os [[Titanus]] e os [[Kalogerakos]].'), canto('Posto da guarda', 'Quatro guardas e o [[Kanellos]]. Na Mani, chamar a guarda é visto como vergonha.')],
      ganchos=[fio('17 de março: o Livro das Tréguas é aberto e os clãs assinam.')])

lugar('Limeni', 'porto', 'Limeni', 'O porto de água turquesa abaixo de Areopoli.',
      'A torre dos Mavromichalis fica à beira-mar. O Ícaro, a [[Rhea]], a [[Myrsini]] e o [[Kolias]] tomaram banho aqui em setembro de 2025, na viagem ao leste.',
      imgs=[('limeni', 'A baía'), ('limeni-enseada', 'Uma enseada entre as pedras')],
      npcs=[gente('Kyra Eleftheria Mavromichali', 'A Senhora de Limeni', 'Desconhecida', img='eleftheria', id='mavromichali', visto=False,
                  notas='Sessenta e seis anos, viúva, cabeça da família mais famosa da Mani, a do Petrobey. Guarda a chave do baú do Livro das Tréguas. Quando Atenas quer falar com a Mani, escreve para ela.\n\nDizem que não sorri desde 1998, que paga o enterro de quem não tem dinheiro e que ninguém casa entre clãs sem ela saber.')],
      locais=[canto('Torre dos Mavromichalis', 'A casa da [[Kyra Eleftheria Mavromichali|Senhora de Limeni]], junto ao mar.')])

lugar('Itilo', 'vila', 'Itilo', 'Vila de pedra sobre a baía, com o castelo de Kelefa do outro lado da ravina.',
      'Tem a fonte da praça, a taverna e o lagar de azeite. Os bandoleiros do [[Darzanos]] cobravam proteção da vila até 28 de outubro de 2025.\n\nDepois da briga no castelo, Itilo pagou 40 po (20 para a [[Nyx]], 10 para o Ícaro e 10 para a [[Rhea]]) e deu ao Ícaro uma luneta e o Pouso de Itilo.',
      npcs=[
          gente('Andreas Mourtzinos', 'Presidente da vila', 'Amigável', id='mourtzinos', busto='idoso',
                notas='Pagou aos três pelo castelo, deu ao Ícaro o Pouso de Itilo e mandou levar os presos a [[Areopoli]], dizendo que quem pegou os bandidos foi o Ícaro de Vathia. Outubro de 2025.'),
          gente('Kyra Theoni', 'Viúva', 'Amigável', id='theoni', busto='idosa',
                notas='Chorou na fonte de Itilo na manhã de 28 de outubro de 2025. Hospedou o Ícaro, a [[Rhea]] e a [[Nyx]] na casa dela depois da luta e deu café de pão, mel e leite de cabra.'),
          gente('Velho Prokopis', 'Levou os presos a Areopoli', 'Amigável', id='prokopis', busto='idoso',
                notas='Foi com o filho do ferreiro entregar o [[Darzanos]] ao [[Kanellos]], em 29 de outubro de 2025.'),
      ],
      locais=[canto('Fonte de Itilo', 'Na praça. A [[Nyx]] esperava aqui ao nascer do sol de 28 de outubro.'), canto('Taverna de Itilo', 'Onde a vila pagou o jantar na noite da vitória.'),
              canto('Pouso de Itilo', 'Cama e comida de graça para o Ícaro.'), canto('Lagar de Itilo', 'O lagar de azeite da vila. Os três bandidos passaram a noite trancados nele.')],
      ganchos=[fio('Os bandoleiros que cobravam a vila.', True)])

lugar('Castelo de Kelefa', 'fortaleza', 'Kelefa (castelo)', 'Muralhas antigas no alto, a nordeste de Itilo.',
      'Era o esconderijo dos bandoleiros do [[Darzanos]]. Em 28 de outubro de 2025 a [[Rhea]] atirou do outro lado da ravina e acertou o sentinela e o chefe, o Ícaro abriu as asas pela primeira vez, e a [[Nyx]] deu o golpe final. Os três foram presos vivos.\n\nNo poço do castelo ficou uma placa de bronze que ninguém leu.',
      imgs=[('kelefa', 'O castelo no alto do paredão')], ganchos=[fio('A placa de bronze no fundo do poço, que ninguém leu.')])

lugar('Fonte das Rãs', 'arvore', 'Skoutari', 'Uma figueira enorme sobre uma fonte azul, em Skoutari, com rãs que coaxam em coro.',
      'O Ícaro passou aqui em 19 de setembro de 2025, na viagem ao leste. A água está um palmo abaixo da marca nas pedras.',
      imgs=[('fonte-das-ras', 'A figueira e a fonte')],
      npcs=[gente('Batrachos', 'Monge da fonte', 'Neutro', img='batrachos', id='batrachos', povo='Homem-rã',
                  notas='Vive na figueira, equilibrado numa perna só, rezando com contas. Perguntou ao Ícaro pelo “tamborileiro descalço que ficou a hora inteira sentado, há cinquenta verões”.\n\nDisse que alguém anda roubando a água da fonte para os olivais de cima, e que não é problema de rã nenhuma resolver.')],
      ganchos=[fio('Alguém rouba a água da fonte para os olivais de cima.'), fio('O “tamborileiro descalço” de cinquenta verões atrás.')])

lugar('Khan de Passava', 'mansao', [22.5085, 36.7228], 'Estalagem com lanterna branca na porta, na estrada de Gythio.',
      'Lanterna branca na porta quer dizer uma noite de graça, sem perguntas. É da [[Irmandade da Lanterna Branca]]. O dono é o Barba-Giorgis.', visto=False, tam=.85)

# ------------------------------------------------------------------ Mani de fora e Messênia
lugar('Kastania', 'vila', 'Kastania (Mani de fora)', 'Aldeia de vinhas em terraços na encosta do Taygetos.',
      'Casas de telhado de barro, ciprestes e um lagar comunitário onde a aldeia inteira pisa a uva na vindima.\n\nEm 4 de outubro de 2025 o Ícaro caçou aqui o [[javali branco]], a mando do [[Pagonis]].',
      imgs=[('kastania', 'As vinhas e a aldeia'), ('javali-branco', 'O javali branco')],
      npcs=[gente('Javali branco', 'O bicho da serra de Kastania', 'Neutro', id='javali-branco', povo='Fera', busto='fera',
                  notas='O [[Pagonis]] tinha ferido o bicho com flecha envenenada e pagou o Ícaro para acabar o serviço. A [[Aris]] pediu que ele não matasse; ele recusou e matou com a lança, em 4 de outubro de 2025.\n\nGanhou 15 po e o couro branco. O [[Ladas]] fez dele um manto, entregue em 11 de novembro.')],
      ganchos=[fio('A caça ao javali branco.', True)])

lugar('Exochori', 'vila', 'Exochori', 'Aldeia de pastores acima da garganta do Viros.',
      'De onde eram o [[Lefteris]] e o [[Manos]], que morreram na garganta. O Ícaro subiu até aqui na noite de 7 de setembro de 2025 para procurar a [[Aris]]. Na madrugada seguinte, oito tochas saíram daqui para a [[Capela de São Jorge]].',
      npcs=[
          gente('Aris', 'Pastora e arqueira', 'Desconfiado', img='aris', id='aris',
                notas='Filha do [[Panagiotis]], irmã do [[Lefteris]] e do [[Manos]]. Atira melhor que os dois juntos; o pai não deixou que ela subisse no lugar deles.\n\nEm 4 de setembro de 2025 achou, entre os sinos do Ícaro, o sino da cabra do Manos, com o Λ torto que o Lefteris riscava em tudo. Em 4 de outubro pediu que ele não matasse o [[javali branco]].'),
          gente('Panagiotis', 'Pastor', 'Neutro', id='panagiotis', busto='viajante',
                notas='Pai da [[Aris]], do [[Lefteris]] e do [[Manos]]. Veio a [[Vathia]] pedir o badalo da fera, e o Ícaro abriu a porta de bronze e o entregou. Em 8 de setembro de 2025 apagou a tocha na terra e se ajoelhou diante da [[Myrsini]].'),
          gente('Lefteris', 'Irmão da Aris, quinze anos', 'Neutro', id='lefteris', busto='viajante', visto=False,
                notas='Morreu no [[Viros]] em agosto de 2025, com o [[Manos]], antes de o Ícaro subir. Riscava um Λ torto em tudo.'),
          gente('Manos', 'Irmão da Aris, doze anos', 'Neutro', id='manos', busto='viajante', visto=False,
                notas='Morreu com o irmão [[Lefteris]]. A cabra dele usava um dos sinos que a fera engoliu.'),
          gente('Giorgos Mavrakis', 'Preso em Areopoli', 'Hostil', id='giorgos', busto='guerreiro',
                notas='Queria a terra e a fonte da capela, que o pai dele arrendava da paróquia. Em 8 de setembro de 2025 jogou a tocha no telhado da [[Myrsini]] e fugiu. A guarda o tirou do khan de [[Areopoli]] em 18 de outubro.'),
          gente('Yannis Mavrakis', 'Pai do Giorgos', 'Hostil', id='yannis-mavrakis', busto='nobre',
                notas='Em 24 de outubro de 2025 veio à [[Bigorna]] exigir que o Ícaro retirasse o testemunho contra o filho. Foi embora calado.'),
          gente('Michalios Mavrakis', 'Vendedor de queijo', 'Neutro', img='michalios', id='michalios', jeito='Esquentado e orgulhoso.',
                notas='Vinte e três anos, primo do [[Giorgos]], mas não estava na capela naquela madrugada. Na festa do telhado, em 28 de setembro de 2025, apanhou de três rapazes de Vathia quando a caixa sumiu. O Ícaro achou o dinheiro e fechou o caso sem culpado.'),
      ])

lugar('Kardamyli', 'vila', 'Kardamyli', 'Vila de oliveiras na Mani de fora, na boca da garganta do Viros.',
      'Em 26 de outubro tem a festa de São Demétrio, com a competição de força das pedreiras.\n\nO Ícaro e a [[Rhea]] pensam na casa do limoeiro, daqui, para morar um dia.',
      governo='No papel, o prefeito da Messênia, em [[Kalamata]].', imgs=[('kardamyli', 'O olival da vila')],
      locais=[canto('Casa do limoeiro', 'Pode ser o lugar só deles. A decisão é do Ícaro e da [[Rhea]].')],
      ganchos=[fio('A casa do limoeiro: ficar com ela ou com a terra perto da [[Myrsini]].')])

lugar('Garganta do Viros', 'marco', [22.2742, 36.9088], 'Paredes de rocha até onde a vista alcança, e o rio lá embaixo. O Primeiro Trabalho.',
      'No alto há uma prateleira de pedra na beira do abismo, com três metros de largura. Ali o Ícaro venceu [[A fera de bronze]], em 30 de agosto de 2025, e ganhou a primeira Têmpera.\n\nEle, a [[Rhea]] e o [[Kolias]] devolveram os sinos aos pastores em 7 de setembro. Juntos com a [[Myrsini]], concluíram que ninguém chamou o touro: alguma coisa que come som passou por ali.',
      imgs=[('viros', 'O fundo da garganta'), ('fera-de-bronze', 'A fera de bronze')], tam=1.25,
      npcs=[
          gente('Kyra Fotini', 'Pastora da boca do Viros', 'Amigável', img='kyra-fotini', id='kyra-fotini',
                notas='Quarenta anos no curral da boca da garganta. Em 29 de agosto de 2025 recebeu o Ícaro com a espingarda velha na cara e depois com queijo, pão e leite quente. Contou dos sinos mudos.\n\nChorou abraçada ao [[Mavros]] quando o Ícaro o trouxe de volta, com o sino que o [[Atlas]] gravou há trinta anos.\n\n> “Dois. Sempre vêm em dois.”'),
          gente('Mavros', 'O bode preto da Kyra Fotini', 'Amigável', id='mavros', povo='Bode de chifre quebrado', busto='fera',
                notas='O último bicho que o marido da [[Kyra Fotini]] criou. O Ícaro o achou caído na névoa, ao lado da fera de bronze, e o curou com as mãos. Ele agradeceu bufando na cara dele. 30 de agosto de 2025.'),
          gente('A fera de bronze', 'Derrotada no Primeiro Trabalho', 'Hostil', id='fera-de-bronze', povo='Sinos de pastor derretidos', busto='fera',
                notas='Do tamanho de um touro, feita de sinos soldados uns nos outros, com luz de forja escorrendo pelas costuras. Engolia o som da garganta inteira e batia num ritmo de quatro tempos.\n\nCaiu em 30 de agosto de 2025, quando a flecha do Ícaro acertou o badalo do meio. Desfez-se em centenas de sinos, que voltaram a tocar.'),
      ],
      locais=[canto('Curral da Kyra Fotini', 'Na boca da garganta. Queijo, leite quente e uma espingarda velha.', p='Boca da garganta do Viros'),
              canto('Prateleira da fera', 'Três metros de pedra, outra prateleira seis metros abaixo e depois trinta metros de nada.')],
      ganchos=[fio('Alguma coisa que come som passou pela garganta, e ninguém sabe o que foi.'), fio('O Primeiro Trabalho: O Rebanho de Bronze.', True)])

lugar('Taygetos', 'marco', 'Profitis Ilias, cume do Taygetos', 'A serra que é a espinha da península. O cume, o Profitis Ilias, tem 2.404 metros.',
      'Gargantas fundas, pastores e neve nas passagens no inverno. Em 20 de julho sobe-se de noite ao Profitis Ilias. No verão há incêndios.',
      imgs=[('taygetos', 'A trilha, ao entardecer'), ('taygetos-noite', 'Uma fogueira na serra')], tam=1.2)

lugar('Kalamata', 'cidade', 'Kalamata', 'A cidade grande do golfo da Messênia.',
      'Navios de três mastros, cais de pedra com lanternas e ruas que sobem até o castelo velho. Foi a primeira cidade grande da [[Rhea]].\n\nEm 27 de outubro de 2025 a [[Despina]] passou no exame da [[Liga]], com o Ícaro de testemunha. No mesmo dia ele vendeu o pó de luz ao [[Foteinos]] e encomendou o manto ao [[Ladas]].\n\nA Gazeta da Lacônia é impressa aqui toda semana, e as notícias de Atenas chegam em um a três dias.',
      governo='O prefeito Vasilis Kremmydas, velho e cansado. Dizem que quem manda são os Benakis e a [[Liga]].', imgs=[('kalamata', 'O porto ao anoitecer')], tam=1.15,
      npcs=[
          gente('Kyr Thrasyvoulos Pagonis', 'Dono de olivais', 'Neutro', img='pagonis', id='pagonis', jeito='Frio, não sorri, chama todo mundo de “você aí”.',
                notas='Cinquenta e seis anos. Encomendou uma faca de caça com cabo de presa de [[javali branco]] e contou a meia cidade. Feriu o bicho com flecha envenenada e pagou o Ícaro para acabar o serviço, em outubro de 2025.'),
          gente('Kyr Sotiris Ladas', 'Curtidor e mercador', 'Neutro', img='ladas', id='ladas',
                notas='Vende nas feiras. Em outubro de 2025 vendeu ao Ícaro as botas de couro de foca e fez o manto de caçador branco com o couro do javali, entregue em 11 de novembro pelo mascate.'),
          gente('Kyr Fotis Benakis', 'O homem mais rico da cidade', 'Desconhecida', img='benakis', id='benakis', visto=False, foco=6,
                notas='Chamam de “o Azeite”. Prensas, seda e a Caixa Benakis, que empresta a olivicultores de toda a região. “Empresta fácil e cobra no dia.” O filho, Andreas Benakis, chegou à final do torneio de arco de [[Gythio]].'),
      ],
      locais=[canto('Sede da Liga', 'Onde se fazem os exames de licença. Na porta há um cartaz de procurado: Argyros, “o Martelo”, 2.000 po. A turma de guias da [[Rhea]] começa em 2 de fevereiro.')],
      ganchos=[fio('2 de fevereiro: a [[Rhea]] começa na turma de guias da Liga.'), fio('O exame da [[Despina]].', True)])

# ------------------------------------------------------------------ Lacônia e o leste
lugar('Esparta', 'cidade', 'Esparta', 'Terra de laranja, e a sede do prefeito da Lacônia.',
      'O Ícaro passou pelos laranjais em setembro de 2025, na viagem ao leste: uma muda para a [[Myrsini]] e uma laranja para a [[Íris]].\n\nO cobrador da [[Concórdia da Colheita]] sai daqui todo mês de junho.',
      governo='O prefeito Aristotelis Gounaris, nomeado por Atenas. Na prática, ele manda até Gythio.',
      npcs=[gente('Nomarca Aristotelis Gounaris', 'Prefeito da Lacônia', 'Desconhecida', img='gounaris', id='gounaris', visto=False,
                  notas='Cinquenta e nove anos. Chamam de “o Laranja”. Gosta de banquete e de caça. Diz que a Mani é “terra de pedra e de gente de pedra”. No papel, a Mani de dentro está debaixo dele.')])

lugar('Mystras', 'ruina', 'Mystras (ruinas)', 'Cidade bizantina em ruínas sobre Esparta.',
      'As freiras do convento da Pantanassa ainda vivem lá. A Irmã Theoktisti cuida da horta. O Ícaro, a [[Rhea]], a [[Myrsini]] e o [[Kolias]] passaram por aqui em setembro de 2025.',
      imgs=[('mystras', 'As muralhas no alto do morro')])

lugar('Gythio', 'porto', 'Gythio', 'O porto da Lacônia, com a ilhota de Marathonisi logo em frente.',
      'O Ícaro já esteve aqui três vezes.\n\n- **Setembro de 2025:** na viagem ao leste.\n- **18 a 20 de outubro:** a feira. Vendeu as flores de luz, a pérola, as flores de pedra, o anel e as moedas por 148 po. No torneio de arco, ele e a [[Rhea]] caíram nas eliminatórias, e a [[Íris]] ganhou a fita azul de menção honrosa.\n- **16 de dezembro:** atravessou dançando o pau de sebo do cais e ganhou um presunto e uma pipa de peixe. O cais o conhece como “o rapaz da lava”.\n\nOs barcos de Creta ficam sete dias de quarentena, por causa da febre cinzenta.',
      imgs=[('gythio', 'A descida até o porto'), ('gythio-cais', 'O cais'), ('gythio-feira', 'A feira de outubro')], tam=1.05,
      npcs=[
          gente('Kyr Markos Tzanetakis', 'O Armador', 'Desconhecida', img='tzanetakis', id='tzanetakis', visto=False,
                notas='Quarenta e nove anos, dono de 14 caíques e da torre de [[Marathonisi]]. Generoso em festa, duro em dívida. Dizem no cais: “Tudo o que entra em Gythio paga ao Markos primeiro.”'),
          gente('Vassos', 'Dono do pau de sebo do cais', 'Amigável', id='vassos', busto='viajante', notas='Cobra uma moeda de prata por tentativa. O Ícaro ganhou dele o presunto em 16 de dezembro de 2025.'),
      ],
      locais=[canto('Casa de resgate', 'No cais, com lanterna branca na porta. É da [[Irmandade da Lanterna Branca]].'), canto('Pau de sebo', 'Seis metros de tronco ensebado sobre a água.')],
      ganchos=[fio('A trupe do teatro mandou o [[Kolias]] voltar na primavera.')])

lugar('Marathonisi', 'torre', 'Ilhota de Marathonisi (Gythio)', 'A ilhota de Gythio, com uma torre e um farol.',
      'A torre é do [[Kyr Markos Tzanetakis|Armador]], que mantém o farol para o governo. O farol falhou na noite da tempestade do fim de setembro.', tam=.85)

lugar('Teatro das Flores', 'ruina', [22.5628, 36.7655], 'O teatro antigo de Gythio, tomado por flores enormes.',
      'Na feira de outubro o teatro de sombras se apresenta aqui.', imgs=[('teatro-das-flores', 'As arquibancadas cobertas de flores')], tam=.75)

lugar('Monemvasia', 'fortaleza', 'Monemvasia (cidade baixa)', 'Cidade-rochedo do outro lado do golfo, mercado de notícias.',
      'O Segundo Trabalho, em 12 e 13 de setembro de 2025. O Ícaro leu a carta da [[Agnese]] e soube para que serve o sino. Chegou tarde: o [[Teseu]], pago pelo tio [[Nikandros]], abriu a comporta e levou o sino de 1611.\n\nNa cisterna, ele lutou contra o [[Lazaros]] e os capangas. A pequena [[Katerina]] se afogou. O [[Michalis]] e o [[Yannakis]] foram salvos. Com o [[Stamatis]], fechou a comporta.',
      imgs=[('monemvasia', 'A cidade baixa, sobre o mar')], tam=1.1,
      npcs=[
          gente('Ermioni', 'Vendedora de poções', 'Amigável', img='ermioni', id='ermioni', foco=5,
                notas='Faz poção, unguento e xarope no mercado da cidade baixa. Deve muito dinheiro ao homem que compra sinos. Falou baixo, com medo, depois que o Ícaro comprou uma poção, em 13 de setembro de 2025.'),
          gente('Lazaros', 'Chefe dos capangas da cisterna', 'Hostil', id='lazaros', busto='guerreiro', notas='O Ícaro lutou contra ele na cisterna em 13 de setembro de 2025. Em outubro, homens dele quase levaram o [[Kolias]] para Creta, na feira de [[Gythio]].'),
          gente('Stamatis', 'Ajudou a fechar a comporta', 'Amigável', id='stamatis', busto='viajante', notas='Fechou a comporta da cisterna junto com o Ícaro, em 13 de setembro de 2025.'),
          gente('Katerina', 'A menina da cisterna', 'Neutro', id='katerina', busto='dama', notas='Afogou-se em 13 de setembro de 2025. O [[Teseu]] só soube em 22 de dezembro. Ele quer que o primeiro dinheiro que ganhar vá para a família dela.'),
          gente('Michalis', 'Salvo da cisterna', 'Amigável', id='michalis', busto='viajante', notas='O Ícaro o tirou da água em 13 de setembro de 2025.'),
          gente('Yannakis', 'Salvo da cisterna', 'Amigável', id='yannakis', busto='viajante', notas='O Ícaro o tirou da água em 13 de setembro de 2025.'),
      ],
      locais=[canto('Mercado da cidade baixa', 'Poções, xaropes e notícias. É onde fica a [[Ermioni]].'), canto('Cisterna dos sinos', 'Debaixo da cidade. Foi ali a luta do Segundo Trabalho.')],
      ganchos=[fio('O [[Teseu]] vai passar aqui em março para falar com a família da [[Katerina]].'), fio('O Segundo Trabalho: a cisterna dos sinos.', True)])

lugar('Neapoli', 'porto', 'Neapoli', 'De onde sai o barco principal para Kythira.',
      'Em 15 de dezembro de 2025, no barco azul do [[Sevastos]], o Ícaro trouxe a [[Íris]] e a [[Myrto]] para comprar roupa: um casaco vermelho com botões de âncora e uma calça de seis bolsos.',
      npcs=[gente('Evanthia', 'Dona da loja de roupas', 'Amigável', id='evanthia', busto='artesa', notas='Vestiu a [[Íris]] e a [[Myrto]] em 15 de dezembro de 2025.')])

lugar('Elafonisos', 'porto', 'Elafonisos', 'A ilha de areia clara onde a Íris e a Myrto se conheceram.',
      'De 13 a 15 de dezembro de 2025. O Ícaro, a [[Theodora]] e as meninas acharam o barco azul do [[Sevastos]] meio enterrado na areia, com uma corda entrando no mar.\n\nEle amarrou uma corda na lança, acertou a fenda ao lado da mão do mergulhador e fez alavanca a noite inteira. O Sevastos saiu no domingo à tarde, certo de que ainda era a mesma manhã. Tinham passado 62 dias.\n\nDepois, na praia, o Sevastos ensinou o Ícaro a prender o ar por dez minutos.',
      npcs=[gente('Mimis', 'Taverneiro', 'Amigável', id='mimis', busto='viajante', notas='Vendeu o jantar da noite da alavanca, em 13 de dezembro de 2025.'),
            gente('A estrangeira do dia 13', 'Visita um túmulo sem nome', 'Desconhecida', id='estrangeira', busto='dama', visto=False, notas='O Ícaro só ouviu falar, pelo [[Stelios]]. Vem todo dia 13 e atira vaso em quem chega perto.')],
      locais=[canto('Praia de Simos', 'Onde o barco azul estava enterrado e onde as meninas fizeram castelos. A princesa resgatada foi o Ícaro.', p=[22.9873, 36.4778]),
              canto('Poço no fundo do mar', 'Redondo, a 25 metros, com a borda assentada por gente. Quanto mais fundo, mais lento passa o tempo: dez minutos lá são 62 dias aqui. O Ícaro parou na borda. O [[Sevastos]] nunca viu o fundo.', p=[22.9905, 36.4655]),
              canto('Túmulo sem nome', 'O Ícaro ainda não viu. A [[Zaya]] quer ir em 13 de janeiro, com a aliança L.A. no bolso.', visto=False)],
      ganchos=[fio('13 de janeiro: a [[Zaya]] quer estar no túmulo quando a estrangeira chegar.'), fio('O que há no fundo do poço.'), fio('O [[Sevastos]] preso no poço.', True)])

# ------------------------------------------------------------------ Ilhas
lugar('Casa da Theodora', 'mansao', [22.9592, 36.3542], 'A casa da tia, no alto de uma enseada de Kythira.',
      'O Quarto Trabalho, de 3 a 5 de dezembro de 2025. A [[Myrto]] esperava nas pedras com uma concha: “Escuta.” Na concha estava a voz da avó [[Mena]].\n\nNa mesma noite o [[Dario]] e a [[Livia]] vieram quebrar a agulha de prata, a mando da [[Agnese]]. O Ícaro venceu os dois sem se ferir e sem matar, e a tia confiou a agulha a ele.\n\nO ponto no mapa é aproximado.',
      imgs=[('kythira', 'Kythira ao pôr do sol')],
      npcs=[
          gente('Theodora', 'Tia do Ícaro, curandeira', 'Aliado', img='theodora', id='theodora', povo='Da família Titanus',
                notas='Trinta e nove anos, filha do [[Atlas]] e da [[Mena]]. Saiu de casa há dois anos, depois de uma briga com o pai. Voltou a passar pelo portão de [[Vathia]] em 21 de dezembro de 2025, e votou para parar os Trabalhos.\n\nFoi com a agulha de prata dela que a pele da Mena foi costurada.\n\n> “Um ponto só não fecha ferida. Segura.”'),
          gente('Myrto', 'Prima do Ícaro, sete anos', 'Aliado', img='myrto', id='myrto', povo='Da família Titanus',
                notas='Filha da [[Theodora]] e do [[Sevastos]]. Encontrou o Ícaro nas pedras da enseada em 3 de dezembro de 2025, com uma concha furada na orelha. Conheceu a [[Íris]] dez dias depois e virou amiga dela.'),
      ],
      ganchos=[fio('A carta de selo escuro do [[Atlas]]. A tia leu e guardou.', True), fio('O Quarto Trabalho: a agulha de prata.', True)], tam=.95)

lugar('Kythira', 'cidade', 'Kythira (Chora)', 'A vila principal da ilha, do lado sul.',
      'O Ícaro só conhece a enseada da [[Casa da Theodora]], no norte. No verão o meltemi deixa a ilha isolada por dias. Maria Stavrianou cria abelhas aqui.', visto=False, tam=.85)
lugar('Antikythera', 'marco', 'Potamos (Antikythera)', 'A ilhota onde acharam as engrenagens de bronze.',
      'A Gazeta de outubro de 2025 contou: a [[Academia]] montou de novo um mecanismo antigo achado no mar daqui. Dizem que ele prevê eclipses, e que vai haver um eclipse total do sol sobre a Espanha em 12 de agosto de 2026.', visto=False, tam=.9)
lugar('Santorini', 'porto', 'Santorini (Fira)', 'A ilha dos mortos inquietos.',
      'Na Mani se diz: “Os nossos a gente manda para lá.” O vulcão ronca desde agosto de 2025, com fumaça de dia e brilho vermelho à noite.\n\nDizem que um conde de Oia faz o melhor vinho do Egeu e nunca aparece de dia.', visto=False,
      npcs=[gente('Stelios Karas', 'O Caçador de Santorini', 'Desconhecida', img='karas', id='karas', visto=False, foco=8,
                  notas='Quarenta anos. O herói de quem mais se canta nos khans: “Stelios da lâmina acesa”. Dizem que matou 40 vrykolakes em 15 anos. Todo inverno desce pelos portos do Peloponeso contando a caçada do ano.')])
lugar('Chania', 'porto', 'Chania', 'O porto do oeste de Creta.',
      'Creta é montanhosa e orgulhosa como a Mani. Os clãs de Sfakiá se recusaram a pagar a taxa da colheita, e o governo mandou dois navios a Chania “para mostrar a bandeira”. No kafeneio todo mundo torce por Creta.\n\nTambém corre por lá a febre cinzenta, que mata um em vinte.', visto=False)
lugar('Kalymnos', 'porto', 'Kalymnos (Pothia)', 'A ilha dos mergulhadores de esponja.',
      'Terra do [[Sevastos]]. A [[Myrto]] nasceu e viveu aqui com a avó paterna até dois anos atrás.', visto=False,
      npcs=[gente('Sevastos Halkitis', 'Mergulhador de esponjas', 'Amigável', img='sevastos', id='sevastos',
                  notas='Pai da [[Myrto]]. Visita a filha em abril e outubro e ensina a menina a prender a respiração. As conchas que falam eram presente dele.\n\nFicou preso 62 dias no poço de [[Elafonisos]], que para ele foram dez minutos. O Ícaro o tirou de lá em 14 de dezembro de 2025. Ensinou o fôlego de dez minutos e ainda deve um favor de mergulhador.')],
      ganchos=[fio('O [[Sevastos]] deve ao Ícaro um favor de mergulhador.')])

# ------------------------------------------------------------------ O caminho para fora
lugar('Atenas', 'capital', 'Atenas', 'A capital, com o círculo de teleporte aos pés da Acrópole.',
      'O Ícaro nunca foi. É daqui que ele e a [[Rhea]] saltam para [[Alexandria]], em janeiro. Na Mani, “o governo” é o imposto, o selo, a guarda e a Gazeta.\n\nFala-se das feiras de Plaka e Monastiraki, com pergaminhos, runas usadas e relíquias falsas, e do Pireu, onde chegam as notícias de verdade.',
      governo='República, com um Parlamento de 300 deputados. A Mani elege dois, que quase nunca aparecem.', visto=False,
      npcs=[
          gente('Presidente Evangelos Doukas', 'Chefe de Estado', 'Desconhecida', img='doukas', id='doukas', visto=False,
                notas='Setenta e oito anos, velho juiz. Quando moço foi juiz em [[Gythio]] e “julgava rixa sem mandar prender ninguém”. Dizem que é o único em Atenas que não rouba.'),
          gente('Primeira-Ministra Kalliopi Rallis', 'Quem manda de verdade', 'Desconhecida', img='rallis', id='rallis', visto=False,
                notas='Cinquenta e sete anos, de uma família de armadores de Hidra. “A Dama das Pérolas.” Na Mani dizem que ela quer pôr estrada e pedágio “até na nossa cama”.'),
          gente('Almirante Ioanna Sarantou', 'Comandante da Frota do Egeu', 'Desconhecida', img='sarantou', id='sarantou', visto=False,
                notas='Sessenta e três anos, no Pireu. “A Velha de Ferro”: afundou três navios piratas na Batalha de Kythnos, em 2019. Os marinheiros de [[Gythio]] cantam a canção dela.'),
          gente('Arcebispo Chrysanthos', 'Chefe da Igreja na Grécia', 'Desconhecida', id='chrysanthos', busto='monge', visto=False,
                notas='Oitenta e um anos. Defende que milagre de padre não precisa de licença da [[Liga]]. Dizem que em 2023 apagou um incêndio rezando na chuva.'),
      ],
      locais=[canto('Círculo de Atenas', 'Num pátio guardado aos pés da Acrópole. É da [[Guilda dos Círculos]]: nome registrado e preço de meses de salário. O [[Atlas]] já deu as duas passagens.', visto=False),
              canto('Pireu', 'O porto de Atenas, cheio de quilhas com runa.', p='Pireu', visto=False)],
      ganchos=[fio('Trocar na Guilda a data e o destino das duas passagens.')])

lugar('Alexandria', 'cidade', 'Alexandria', 'O primeiro destino do Ícaro e da Rhea. É lá que fica a Academia do Farol.',
      'O que ele tem é o que se lê e o que se ouve nos portos. A cidade fica numa língua de terra entre o mar e um lago. Tem dois portos, um a leste e um a oeste, e entre eles a ponta de Pharos, onde ficava o farol dos antigos.\n\nA leste está [[Roseta]], numa das bocas do Nilo. Subindo o rio chega-se ao [[Cairo]].\n\nEle vai procurar quem saiba cuidar da [[A rachadura|rachadura]].', visto=False, tam=1.3,
      locais=[canto('Ponta de Pharos', 'Onde ficava o farol dos antigos, entre os dois portos.', p='Farol de Pharos / Qaitbay', visto=False),
              canto('Porto do leste', 'O porto redondo, virado para a cidade.', p='Alexandria: porto do leste', visto=False),
              canto('Porto do oeste', 'O porto maior, dos navios de carga.', p='Alexandria: porto do oeste', visto=False),
              canto('Lago Mareotis', 'A água rasa atrás da cidade.', p=[29.90, 31.135], visto=False)],
      ganchos=[fio('Achar a [[Academia]] e saber quem recebe visita.'), fio('Descobrir se alguém lá já viu uma rachadura como a da Sala.')])
lugar('Roseta', 'cidade', 'Roseta', 'Cidade a leste de Alexandria, numa boca do Nilo.', 'O Ícaro só conhece de nome, pelos mapas.', visto=False, tam=.8)
lugar('Cairo', 'cidade', 'Cairo', 'O grande mercado de papiros, rio acima.', 'É o que se conta nos portos: quem quer papel velho e livro raro acaba no Cairo.', visto=False)
