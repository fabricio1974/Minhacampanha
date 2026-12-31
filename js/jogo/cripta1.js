// A primeira cripta: a planta 514 do gerador, com o que o jogo põe por cima. Aventura à parte, sem ligação com a campanha.
export const CRIPTA = { id: 'cripta', nome: 'A Cripta do Rei sem Dia', resumo: 'Mortos que não ficam deitados, um enigma e um tesouro trancado com a chave do rei.', entrar: 'A escada desce para o escuro. Toque no chão para andar.', chegada: 'A escada desce para o escuro.',
  salaFala: { templo: ['Um santuário. As lajes furadas cospem fogo, ora umas, ora outras.', 6], fosso: ['Um fosso de estacas toma quase a sala inteira.', 5], sepulcro: ['O salão do rei.', 4] }, acendeFala: { aurora: 'O sol nascendo se acende.', dia: 'O sol a pino se acende.', noite: 'A lua se acende.' }, faseFala: 'O rei cai. E se levanta.', chaveFala: 'Entre os ossos do rei está uma chave em forma de coroa.', caiuFala: 'Os mortos voltam para as lajes. Você pode voltar ao começo desta luta, já refeito dos piores ferimentos.', fimTitulo: 'O tesouro é seu', fimFala: 'Ícaro sai com a coroa do rei debaixo do braço.',
  semente: 514, tema: 'cripta', planta: { L: 23, A: 19, n: 6 },
  comeco: [17, 16], olha: 0,
  salas: { entrada: 1, sepulcro: 2, cripta: 3, templo: 4, fosso: 5, tesouro: 6 },
  livres: [[16, 9], [14, 10], [16, 10], [3, 11], [5, 11], [3, 12], [5, 12], [3, 13], [4, 13], [5, 13], [2, 11], [6, 11], [4, 12], [12, 10], [17, 15], [17, 16], [20, 16]],
  fosso: [[16, 2], [17, 2], [18, 2], [16, 3], [17, 3], [18, 3]], ocupadas: [[4, 10], [18, 14], [19, 14], [18, 15], [19, 15]],
  // p: número da passagem na planta. folha: porta comum; nobre: a do tesouro; grade: a do rei
  portas: [{ id: 'cripta', p: 2, tipo: 'folha' }, { id: 'fosso', p: 5, tipo: 'folha' }, { id: 'templo', p: 7, tipo: 'folha' }, { id: 'rei', p: 9, tipo: 'grade', trancada: true }, { id: 'tesouro', p: 0, tipo: 'nobre', trancada: true }],
  respiros: [[6, 10, 0], [6, 11, 1], [6, 12, 0], [6, 13, 1]],
  braseiros: [{ id: 'noite', x: 5, y: 13, nome: 'braseiro da lua e das estrelas' }, { id: 'dia', x: 1, y: 11, nome: 'braseiro do sol a pino' }, { id: 'aurora', x: 3, y: 13, nome: 'braseiro do sol nascendo' }], ordem: ['aurora', 'dia', 'noite'],
  altar: { x: 4, y: 10, texto: 'O rei viveu um dia só. Acende o dia dele na ordem em que passou, e a grade se abre. Quem errar o dia acorda a noite.' },
  baus: [{ id: 'fosso', x: 19, y: 1, giro: 0, da: { pocao: 2 }, texto: 'Duas poções de cura e um bilhete: "Ele cai uma vez e se levanta. Guarde fôlego para a segunda."' }, { id: 'tesouro', x: 11, y: 16, giro: Math.PI / 2, da: { fim: true } }],
  lutas: {
    cripta: { sala: 3, gatilho: 'dentro', fala: 'As lajes se arrastam. Os mortos se levantam.', quem: [['esqueleto', 13, 9, 'levantar'], ['esqueleto', 15, 8, 'levantar'], ['esqueleto', 13, 10, 'levantar'], ['esqueleto', 17, 9, 'levantar'], ['arqueiro', 18, 10, 'levantar']], onda: { rodada: 3, fala: 'A última laje se parte por dentro.', quem: [['carnical', 13, 9, 'levantar'], ['arqueiro', 15, 8, 'levantar']] } },
    fosso: { sala: 5, gatilho: 'dentro', fala: 'Do outro lado do fosso, alguém larga o que estava comendo.', quem: [['carnical', 17, 1], ['carnical', 18, 4], ['arqueiro', 19, 2], ['arqueiro', 15, 1]] },
    sombras: { fogo: 1, sala: 4, gatilho: 'erro', fala: 'A chama apaga. O escuro toma forma.', quem: [['sombra', 2, 12], ['sombra', 7, 13], ['sombra', 4, 11]] },
    rei: { sala: 2, gatilho: 'dentro', fala: 'O rei se senta no sepulcro e estende a mão para a espada.', quem: [['rei', 4, 5, 'levantar'], ['esqueleto', 2, 2], ['esqueleto', 7, 2]] } } };
