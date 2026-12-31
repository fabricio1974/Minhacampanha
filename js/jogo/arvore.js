// Esqueletos em árvore, para os bichos que não têm corpo de gente: cada osso gira na sua junta, e a pose diz só o que muda.
import { mul, mover, girar, escalar, un } from './mat4.js';
import { OSSOS } from './ossos.js';
const S = Math.sin, PI = Math.PI;
export const LIMITE = OSSOS.length;                         // quantas matrizes cabem no desenho (tinta.js)
// L: [[nome, pai, x, y, z], ...], os pais antes dos filhos
export function arvore(L) { if (L.length > LIMITE) throw new Error('ossos demais: ' + L.length); const nomes = L.map(l => l[0]), pai = L.map(l => l[1] ? nomes.indexOf(l[1]) : -1), P = L.map(l => l.slice(2)); return { nomes, pai, P, volta: P.map(p => mover(-p[0], -p[1], -p[2])) }; }
// pose: { osso: [rx, ry, rz, dx, dy, dz, escala] }. rx positivo levanta a frente (+y); ry negativo levanta o lado +x; rz gira no chão
export function armarArvore(T, pose, X, saida) { const W = []; for (let i = 0; i < T.nomes.length; i++) { const p = T.P[i], k = T.pai[i], b = k < 0 ? [0, 0, 0] : T.P[k], r = pose[T.nomes[i]]; let m = mover(p[0] - b[0] + (r?.[3] || 0), p[1] - b[1] + (r?.[4] || 0), p[2] - b[2] + (r?.[5] || 0)); if (r) { if (r[0] || r[1] || r[2]) m = mul(m, girar(r)); const e = r[6]; if (e != null && e !== 1) m = mul(m, Array.isArray(e) ? escalar(...e) : escalar(e)); } W[i] = k < 0 ? m : mul(W[k], m); saida.set(mul(X, mul(W[i], T.volta[i])), i * 16); } return saida; }
export const suave = t => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
// o bote: recua, dispara, segura e volta. k de 0 a 1; o golpe chega em .46
export const bote = k => k == null || k < 0 || k > 1 ? 0 : k < .30 ? -.45 * suave(k / .30) : k < .46 ? -.45 + 1.45 * ((k - .30) / .16) ** 2 : k < .60 ? 1 : 1 - suave((k - .60) / .40);
export const susto = k => k == null || k < 0 || k > 1 ? 0 : S(Math.min(1, k * 1.15) * PI) * (1 - k * .4);
