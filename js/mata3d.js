// De perto, a mata deixa de ser figura plana: cada árvore da lista do trabalhador vira um modelo de arvores3d.js, no mesmo lugar, no mesmo porte e na cor da mesma figura. Capim, pedra e flor continuam a pena.
import { ESPECIES, FEITIOS } from './arvores3d.js';
// altura de cada espécie em passos, para o modelo ocupar o que o desenho ocupava
const PORTE = { pinheiro: 17, cedro: 24, matsu: 12.5, carvalho: 15.5, faia: 17, cerejeira: 11.5, salgueiro: 14, seca: 13, bambu: 17, palmeira: 14, cipreste: 16 };
// grupo de figura do atlas: [espécie, cor da copa, tamanho] para cada desenho do grupo
const VESTE = {
  f: [['carvalho', 34, .82], ['faia', 35, .92], ['carvalho', 47, .82], ['faia', 45, .92], ['carvalho', 34, .78], ['faia', 35, .92], ['bambu', 35, .86], ['carvalho', 45, .80]], o: [['carvalho', 38, .82], ['faia', 40, .84]],
  m: [['matsu', 45, .80], ['matsu', 34, .80], ['matsu', 45, .80], ['matsu', 34, .80]], c: [['pinheiro', 32, .92], ['pinheiro', 32, .92], ['cedro', 32, .94], ['pinheiro', 33, .92], ['cedro', 33, .92], ['pinheiro', 32, .92]], b: [['bambu', 35, .78], ['bambu', 34, .78]],
  y: [['carvalho', 34, .80], ['cerejeira', 37, .80]], ama: [['carvalho', 39, .84]], bro: [['cerejeira', 46, .80]], salg: [['salgueiro', 36, .82], ['salgueiro', 35, .80]], morta: [['seca', 43, .88], ['seca', 43, .88]], palm: [['palmeira', 45, .86]],
  nevf: [['seca', 42, .82], ['seca', 42, .82]], nevc: [['pinheiro', 42, .92], ['pinheiro', 42, .92]], fada: [['cerejeira', 41, .88], ['cerejeira', 44, .88]], escuta: [['faia', 44, .92], ['carvalho', 44, .82], ['faia', 44, .92], ['faia', 44, .92], ['faia', 45, .92], ['faia', 41, .92], ['faia', 41, .92]],
};
const NOMES = ESPECIES.flatMap(e => Array.from({ length: FEITIOS }, (_, i) => `arv_${e}_${i}`)), PASSO = 5.7e-7;       // PASSO: um passo da mata em larguras do mundo, só para as contas ficarem na casa dos passos
export function montarMata(predios, FIG, trocas) {
  const Q = new Map(); for (const g in VESTE) (FIG[g] || []).forEach((id, i) => Q.set(id, VESTE[g][i % VESTE[g].length]));
  // v: [x, y, altura do chão, figura, porte, afundamento, sorte] por árvore, x e y em ladrilhos de lado f; esc: quantos passos vale um ladrilho
  const montar = (v, m, est, neve, esc, unidade = 1) => { const R = [], T = []; for (let i = 0; i < m; i++) { const o = i * 7; let q = Q.get(v[o + 3]); if (!q || v[o + 5] || v[o + 6] >= 10) { for (let k = 0; k < 7; k++) R.push(v[o + k]); continue; } const s = v[o + 6], h = v[o + 2]; if (trocas && est >= 0) { const g = trocas.D[(est * trocas.n + v[o + 3]) * 4 + (h + ((s * 13 % 1) - .5) * 160 > neve ? 1 : 0)]; q = Q.get(g); if (!q) { for (let k = 0; k < 7; k++) R.push(v[o + k]); continue; } }
      const [esp, cor, tam] = q, j = ESPECIES.indexOf(esp) * FEITIOS + Math.floor(s * 97 % 1 * FEITIOS), e = v[o + 4] * tam * 15.6 / PORTE[esp] * unidade; T.push(v[o] * esc, v[o + 1] * esc, h, s * 53 % 1 * 6.283, 26 * e, 26 * e, 10, 10, e, cor, 1, s * 31 % 1, 0, 40 + j); }
    return { p: T.length ? predios.novo(new Float32Array(T), new Float32Array(0), NOMES) : null, R: new Float32Array(R), n: T.length / 14 }; };
  return { montar, PASSO };
}
