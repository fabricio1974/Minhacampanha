// O que cabe na mochila do Ícaro: de quem cai, o que faz e quanto custa usar. Só dados; quem aplica é regras.js, quem desenha é tralhas.js.
// uso: 'ataque' troca um dos golpes do turno, 'bonus' gasta a ação bônus. alvo: precisa apontar num inimigo. Sem uso é amuleto: um por vez, sempre valendo.
export const ITENS = {
  brasa: { nome: 'Brasa engarrafada', uso: 'ataque', alvo: 8, curto: 'Fogo em volta do alvo', diz: 'Enxofre e guano de morcego: quem estudou magia conhece a receita. Estoura no alvo, 3d6 de fogo, e chamusca quem estiver colado nele.' },
  acido: { nome: 'Gosma no frasco', uso: 'ataque', alvo: 8, curto: 'Ácido, e a couraça cede', diz: 'Ainda borbulha. 2d6 de ácido, e o alvo fica com 2 a menos de CA até o fim da luta.' },
  teia: { nome: 'Teia enrolada', uso: 'ataque', alvo: 8, curto: 'Prende por um turno', diz: 'Um novelo que gruda no que toca. O alvo perde o próximo turno. Os grandes só se atrapalham.' },
  sopro: { nome: 'Sopro engarrafado', uso: 'ataque', curto: 'Joga todos para longe', diz: 'Um resto de vento num fole de couro. Empurra duas casas todo mundo que estiver encostado em Ícaro.' },
  veneno: { nome: 'Ferrão de veneno', uso: 'bonus', curto: 'Três golpes envenenados', diz: 'Passe na ponta da lança: os três próximos acertos levam mais 2d4 de veneno. Osso, pedra e sombra não sentem.' },
  po: { nome: 'Pó de osso', uso: 'bonus', curto: 'Uma nuvem que esconde', diz: 'Fino como farinha. Até o próximo turno, os ataques contra Ícaro têm desvantagem.' },
  pocao: { nome: 'Poção de cura', curto: 'Cura 2d4 e mais 2', diz: 'Vermelha e quente.' },
  broquel: { nome: 'Broquel amassado', curto: 'Mais 1 de CA', diz: 'O escudinho de uma armadura vazia, preso no antebraço. Mais 1 de CA.' },
  dente: { nome: 'Dente do cão', curto: 'Cada queda cura 4', diz: 'Ainda morno. Cada inimigo que cai devolve 4 de vida a Ícaro.' },
  anel: { nome: 'Anel da sombra', curto: 'O primeiro acerto passa', diz: 'Por um instante ele não está ali. O primeiro acerto de cada luta atravessa Ícaro sem ferir.' },
  pena: { nome: 'Pena de pedra', curto: 'Mais 2 casas por turno', diz: 'Caiu de uma gárgula e não pesa nada. Mais duas casas de deslocamento por turno.' },
  chifre: { nome: 'Lasca de chifre', curto: 'Empurrão de 2 casas', diz: 'Do minotauro de ossos. Empurrar joga o alvo duas casas em vez de uma.' },
  olho: { nome: 'Olho da estalagmite', curto: 'Crítico com 19 ou 20', diz: 'Pisca quando a guarda de alguém se abre. A lança acerta em cheio com 19 ou 20.' },
  lente: { nome: 'Lente da lanterna', curto: 'A lança voa acesa', diz: 'Junta a luz na ponta da lança. O arremesso leva mais 1d6 de luz.' },
  moeda: { nome: 'Moeda do mímico', curto: 'Mais coisas caem', diz: 'De perto, tem dentes. Os inimigos largam coisas com o dobro da frequência.' },
  medalha: { nome: 'Medalha dos vigias', curto: 'Duas reações por rodada', diz: 'Quatro rostos, um para cada lado. Ícaro pode reagir duas vezes por rodada.', enigma: 1 },
  estrela: { nome: 'Estrela de bronze', curto: 'Um dado de volta por luta', diz: 'A décima, que não cabia no céu do rei. Cada luta começa devolvendo um dado de superioridade.', enigma: 1 },
  caroco: { nome: 'Caroço de sol', curto: 'Luz em todo turno', diz: 'Um caroço de pêssego que guardou o verão. O primeiro acerto de cada turno leva mais 3 de luz.', enigma: 1 } };
export const AMULETOS = Object.keys(ITENS).filter(k => !ITENS[k].uso && k !== 'pocao'), USAVEIS = Object.keys(ITENS).filter(k => ITENS[k].uso), CABE = 3;
// o que cada inimigo pode largar: [de usar, amuleto]
export const LARGA = { esqueleto: ['po'], arqueiro: ['po'], carnical: ['pocao'], sombra: ['po', 'anel'], armadura: ['pocao', 'broquel'], cao: ['pocao', 'dente'], aranha: ['teia'], escorpiao: ['veneno'], cubo: ['acido'], geleia: ['acido'], morcegos: ['brasa'], gargula: ['po', 'pena'], cranio: ['brasa'], lanterna: ['brasa', 'lente'], mimico: ['pocao', 'moeda'], verme: ['acido'], estalagmite: ['acido', 'olho'], minotauro: ['pocao', 'chifre'], soprador: ['sopro'], rei: ['pocao'] };
