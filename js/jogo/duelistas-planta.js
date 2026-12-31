// A planta: sete salas em volta de um salão. O 3D aqui é só chão, parede e alguns móveis; quem dá a cara de cada sala é a imagem na parede do fundo (duelistas-cena.js).
import { MAT } from '../modelar.js';
import { maquete, pilar, fogareu, clarao } from './pedreiro.js';
const { viga, tronco, pano, copaVerde, folha } = MAT;
const L = 38, A = 38, G = Array.from({ length: A }, () => Array(L).fill(' ')), enche = (c, x0, y0, x1, y1) => { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) G[y - 1][x - 1] = c; };
enche('A', 2, 2, 10, 9); enche('B', 14, 2, 24, 9); enche('C', 28, 2, 36, 9); enche('D', 2, 15, 10, 22); enche('E', 15, 15, 23, 22); enche('F', 28, 15, 36, 22); enche('G', 12, 28, 25, 37);
for (const q of [[11, 6, 13, 6], [25, 6, 27, 6], [14, 10, 14, 12], [12, 12, 13, 12], [12, 13, 12, 18], [11, 18, 11, 18], [13, 18, 14, 18], [24, 10, 24, 12], [25, 12, 26, 12], [26, 13, 26, 18], [24, 18, 25, 18], [27, 18, 27, 18], [15, 23, 15, 25], [10, 25, 14, 25], [10, 26, 10, 31], [11, 31, 11, 31]]) enche('+', ...q);
export const linhas = G.map(l => l.join(''));
const mesa = (m, x, y, w, h) => { m.caixa(tronco, x - w, x + w, y - h, y + h, 1.7, 2.0); for (const a of [-1, 1]) for (const b of [-1, 1]) m.caixa(viga, x + a * (w - .3) - .15, x + a * (w - .3) + .15, y + b * (h - .3) - .15, y + b * (h - .3) + .15, 0, 1.7); };
const barril = (m, x, y, r = 1.2, h = 2.8) => { m.torno(x, y, [[r * .84, 0, tronco, 1], [r, h * .5, tronco], [r * .86, h, tronco, 1], [r * .78, h, viga], [0, h - .1, viga]], 12); for (const k of [.18, .8]) m.torno(x, y, [[r * .98, h * k, viga, 1], [r * .98, h * k + .24, viga, 1]], 12); };
const caixote = (m, x, y, r = 1.2, h = 2) => { m.caixa(tronco, x - r, x + r, y - r, y + r, 0, h, { topo: tronco }); for (const s of [-1, 1]) m.caixa(viga, x + s * (r - .15) - .16, x + s * (r - .15) + .16, y - r - .05, y + r + .05, 0, h + .05); };
const vaso = (m, x, y) => { m.torno(x, y, [[.6, 0, pano, 1], [.95, .9, pano], [.7, 1.5, pano, 1], [.9, 1.7, pano, 1], [0, 1.6, viga]], 10); m.bola(copaVerde, x, y, 2.6, 1.1, { n: 8, k: 5, semente: 3 }); m.bola(folha, x + .5, y + .3, 3.2, .7, { n: 7, k: 4, semente: 5 }); };
const em = (casa, f) => L => { for (const [x, y] of L) f(...casa(x, y)); };
const recheio = {
  A: (m, { casa }) => { em(casa, (x, y) => fogareu(m, x, y, .9))([[2, 9], [10, 9]]); em(casa, (x, y) => clarao(m, x, y, 3))([[2, 9], [10, 9]]); },
  B: (m, { casa }) => { const [x, y] = casa(19, 5); mesa(m, x, y, 3.6, 1.5); em(casa, (x, y) => barril(m, x, y))([[24, 2], [23, 2], [14, 2]]); },
  C: (m, { casa }) => { em(casa, (x, y) => barril(m, x, y, 1.1, 2.4))([[28, 2], [36, 9]]); const [x, y] = casa(35, 3); m.caixa(tronco, x - 1, x + 1, y - .9, y + .9, 0, 1.4); m.caixa(viga, x - .7, x + .7, y - .5, y + .5, 1.4, 1.9); m.caixa(viga, x - 1.6, x + 1.3, y - .6, y + .6, 1.9, 2.6); },
  D: (m, { casa }) => { em(casa, (x, y) => pilar(m, x, y, 6.5, .8))([[3, 19], [9, 19]]); },
  E: (m, { casa }) => { em(casa, (x, y) => pilar(m, x, y, 8, .8))([[17, 17], [21, 17], [17, 20], [21, 20]]); },
  F: (m, { casa }) => { em(casa, (x, y) => vaso(m, x, y))([[28, 15], [36, 15], [28, 22], [36, 22]]); },
  G: (m, { casa }) => { em(casa, (x, y) => caixote(m, x, y))([[13, 29], [25, 36], [24, 36]]); em(casa, (x, y) => barril(m, x, y))([[25, 28]]); em(casa, (x, y) => fogareu(m, x, y, 1))([[13, 36], [25, 33]]); em(casa, (x, y) => clarao(m, x, y, 3.6))([[13, 36], [25, 33]]); } };
export const planta = { pronta: () => maquete({ linhas, recheio, alto: 6.4 }) };
