// A planta da masmorra "nascente": dez lugares ligados por corredores. O 3D aqui é só chão, parede e alguns objetos; quem dá a cara de cada lugar é a imagem grande que aparece ao chegar (palco.js).
import { MAT, P } from '../modelar.js';
import { maquete, pilar, fogareu, clarao } from './pedreiro.js';
const { viga, tronco, pedra, palha, agua, laje, telha, copaRosa, copaVerde } = MAT;
const L = 48, A = 28, G = Array.from({ length: A }, () => Array(L).fill(' ')), enche = (c, x0, y0, x1, y1) => { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) G[y - 1][x - 1] = c; };
enche('A', 2, 2, 13, 9); enche('B', 17, 2, 23, 6); enche('C', 2, 13, 11, 20); enche('D', 15, 15, 27, 18); enche('E', 31, 13, 36, 19); enche('F', 31, 3, 36, 8); enche('G', 29, 22, 37, 27); enche('H', 40, 22, 47, 27); enche('I', 40, 13, 47, 18); enche('J', 40, 2, 47, 9);
for (const q of [[14, 4, 16, 4], [6, 10, 6, 12], [12, 16, 14, 16], [28, 16, 30, 16], [33, 9, 33, 12], [37, 5, 39, 5], [44, 10, 44, 12], [44, 19, 44, 21], [33, 20, 33, 21], [38, 24, 39, 24]]) enche('+', ...q);
export const linhas = G.map(l => l.join(''));
const em = (casa, f) => L => { for (const [x, y] of L) f(...casa(x, y)); };
const balde = (m, x, y) => m.torno(x, y, [[.7, 0, tronco, 1], [.8, 1.2, tronco, 1], [.72, 1.2, viga], [0, 1.1, viga]], 10);
const poco = (m, x, y, r = 2) => { m.torno(x, y, [[r, 0, pedra, 1], [r, 1.6, pedra, 1], [r * .8, 1.6, laje], [r * .8, .3, agua], [0, .3, agua]], 14); for (const s of [-1, 1]) m.caixa(viga, x + s * r - .2, x + s * r + .2, y - .2, y + .2, 1.6, 5); m.caixa(viga, x - r - .3, x + r + .3, y - .25, y + .25, 5, 5.4); };
const tampa = (m, x, y) => m.torno(x, y, [[1.9, 0, pedra, 1], [1.9, .25, pedra, 1], [0, .3, pedra]], 16);
const colmeia = (m, x, y) => { m.torno(x, y, [[1.1, 0, palha, 1], [1.25, .8, palha], [1.1, 1.7, palha], [.6, 2.4, palha], [0, 2.6, palha]], 12); m.caixa(telha, x - 1.6, x + 1.6, y - 1.6, y + 1.6, 2.9, 3.2); for (const a of [-1, 1]) for (const b of [-1, 1]) m.caixa(viga, x + a * 1.35 - .12, x + a * 1.35 + .12, y + b * 1.35 - .12, y + b * 1.35 + .12, 0, 2.9); };
const roseira = (m, x, y) => { m.bola(copaVerde, x, y, 1.3, 1.1, { n: 8, k: 5, semente: 7 }); m.bola(copaRosa, x + .3, y - .2, 1.9, .55, { n: 7, k: 4, semente: 9 }); };
const caldeirao = (m, x, y) => { fogareu(m, x, y, .9); m.torno(x, y, [[.9, 2.4, pedra, 1], [1.4, 3.1, pedra], [1.3, 3.9, pedra, 1], [1.15, 3.9, agua], [0, 3.8, agua]], 12); };
const prateleira = (m, x0, x1, y) => { for (const z of [0, 1.6, 3.2]) m.caixa(tronco, x0, x1, y - .5, y + .5, z + 1.4, z + 1.6); for (const x of [x0, x1]) m.caixa(viga, x - .15, x + .15, y - .5, y + .5, 0, 5); };
const recheio = {
  A: (m, { casa }) => { em(casa, (x, y) => poco(m, x, y, 1.6))([[11, 3]]); em(casa, (x, y) => tampa(m, x, y))([[6, 8]]); em(casa, (x, y) => balde(m, x, y))([[12, 5], [3, 3]]); em(casa, (x, y) => fogareu(m, x, y, .8))([[2, 9]]); em(casa, (x, y) => clarao(m, x, y, 3))([[2, 9]]); },
  B: (m, { casa }) => { em(casa, (x, y) => fogareu(m, x, y, 1.1))([[22, 3]]); em(casa, (x, y) => clarao(m, x, y, 4))([[22, 3]]); em(casa, (x, y) => balde(m, x, y))([[19, 3]]); const [x, y] = casa(20, 5); m.caixa(pedra, x - 1, x + 1, y - .6, y + .6, 0, 1.6); m.caixa(pedra, x - 1.5, x + 1.5, y - .8, y + .8, 1.6, 2.1); },
  C: (m, { casa }) => { em(casa, (x, y) => pilar(m, x, y, 7, .8))([[4, 15], [8, 15], [4, 18], [8, 18]]); const [x0, y0] = casa(2, 13), [x1, y1] = casa(11, 20), r = 1.8; m.quad(agua, P(x0 - r, y0 - r, .06), P(x1 + r, y0 - r, .06), P(x1 + r, y1 + r, .06), P(x0 - r, y1 + r, .06)); },
  D: (m, { casa }) => { em(casa, (x, y) => pilar(m, x, y, 6.5, .7))([[17, 15], [21, 15], [25, 15], [17, 18], [21, 18], [25, 18]]); },
  E: (m, { casa }) => { em(casa, (x, y) => clarao(m, x, y, 3.2))([[33, 15]]); },
  F: (m, { casa }) => { em(casa, (x, y) => pilar(m, x, y, 7, .9))([[31, 3], [36, 3], [31, 8], [36, 8]]); },
  G: (m, { casa }) => { em(casa, (x, y) => fogareu(m, x, y, .9))([[32, 25]]); em(casa, (x, y) => clarao(m, x, y, 3.4))([[32, 25]]); em(casa, (x, y) => pilar(m, x, y, 7, .8))([[29, 22], [37, 27]]); },
  H: (m, { casa }) => { const [x0, y0] = casa(41, 23), [x1, y1] = casa(46, 26); const r = 1.4; m.quad(agua, P(x0 - r, y0 - r, .08), P(x1 + r, y0 - r, .08), P(x1 + r, y1 + r, .08), P(x0 - r, y1 + r, .08)); },
  I: (m, { casa }) => { em(casa, (x, y) => caldeirao(m, x, y))([[43, 15]]); em(casa, (x, y) => clarao(m, x, y, 3.6))([[43, 15]]); const [a] = casa(40, 13), [b, y] = casa(47, 13); prateleira(m, a - 1, b + 1, y - 1.2); },
  J: (m, { casa }) => { em(casa, (x, y) => colmeia(m, x, y))([[42, 3], [45, 3], [47, 6]]); em(casa, (x, y) => roseira(m, x, y))([[40, 9], [47, 9], [40, 2]]); em(casa, (x, y) => poco(m, x, y, 1.4))([[41, 6]]); } };
export const planta = { pronta: () => maquete({ linhas, recheio, alto: 6.6 }) };
