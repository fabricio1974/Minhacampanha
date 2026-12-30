// Mede cada modelo grande e grava js/alturas.js: uma grade de alturas por modelo, para pintar no chão a sombra certa de cada um.
// Rode de novo quando mudar ou criar uma torre, um templo ou um castelo em js/modelos.js: node ferramentas/alturas.mjs
import fs from 'node:fs'; import { MODELOS } from '../js/modelos.js'; import '../js/castelos.js';
const N = 14, PASSO = {}, D = { w: 40, d: 40, a: 10, t: 10 }, O = {};
for (const n in MODELOS) { const L = MODELOS[n]().longe; if (L.some(v => v[0] || v[1])) continue; const G = new Float32Array(N * N), CEL = Math.max(...L.map(v => Math.max(Math.abs(v[4]), Math.abs(v[5])))) * 2.02 / N; PASSO[n] = +CEL.toFixed(2);
  for (let i = 0; i < L.length; i += 3) { const T = [0, 1, 2].map(k => { const v = L[i + k]; return [v[4], v[5], v[2] * D.a + v[3] * D.t + v[6]]; });
    for (let a = 0; a <= 6; a++) for (let b = 0; b <= 6 - a; b++) { const c = 6 - a - b, p = [0, 1, 2].map(q => (T[0][q] * a + T[1][q] * b + T[2][q] * c) / 6), x = Math.floor(p[0] / CEL + N / 2), y = Math.floor(p[1] / CEL + N / 2); if (x >= 0 && y >= 0 && x < N && y < N) G[y * N + x] = Math.max(G[y * N + x], p[2]); } }
  O[n] = [...G].map(h => Math.min(35, h > .3 ? Math.max(1, Math.round(h / 2)) : 0).toString(36)).join('').replace(/0+$/, ''); }
fs.writeFileSync(new URL('../js/alturas.js', import.meta.url), `// Gerado por ferramentas/alturas.mjs: a altura de cada pedaço dos modelos grandes, em grade de ${N} por ${N} (PASSO: o lado de cada casa da grade, em passos), para as sombras no chão.\nconst ALTURAS = { N: ${N}, PASSO: ${JSON.stringify(PASSO).replace(/"/g, '')}, ${Object.entries(O).map(([k, v]) => `${k}: '${v}'`).join(', ')} };\n`);
console.log(Object.keys(O).length, 'modelos');
