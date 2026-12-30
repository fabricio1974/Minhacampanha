// O terreno de perto vem em pacotes: cada um traz quatro ladrilhos vizinhos, com relevo, mata e contorno.
// O pacote baixado fica guardado neste computador. Quando nada mais está pedindo, o resto do país vem em segundo plano, do lugar em que se está para fora.
import { P, deDados } from './perfil.js';
const casa = new URL('../', import.meta.url).href + deDados + 'data/', GAVETA = 'terreno-' + P.gaveta;      // o nome não pode começar como o da gaveta dos desenhos: o pintor joga fora as versões antigas dela
const lista = P.pacotes ? fetch(casa + 'pacotes.json').then(r => r.ok ? r.json() : null).catch(() => null) : Promise.resolve(null);
let I = null, G = null; const tem = new Map(), vindo = new Map(), pedidos = new Map(), falhou = new Map(), guardados = new Set();   // tem: nome → pacote na mão; guardados: os que já estão neste computador
let chamar = () => {}, urgentes = () => [], foco = [.9, .4], fundo = 0, comecou = 0, raio = Infinity, ouvinte = null, bytes = 0, total = 0;
const arq = n => { const [z, q] = n.split('/'); return `${z}-${q}.${I.p[n][0]}.bin`; }, chave = n => 'https://terreno/' + arq(n);
export const pronto = (async () => { I = await lista; if (!I) return; for (const n in I.p) total += I.p[n][1];
  try { G = await caches.open(GAVETA); const nomes = new Map(Object.keys(I.p).map(n => [chave(n), n])); for (const r of await G.keys()) { const n = nomes.get(r.url); if (n) { guardados.add(n); bytes += I.p[n][1]; } else G.delete(r); } } catch { G = null; } })();

// que pacotes um serviço vai querer: o do próprio ladrilho e o do nível de baixo, de onde sai o relevo fino
const nome = (z, x, y) => `${z}/${x >> 1}_${y >> 1}`;
export function precisa({ modo, z, x, y, perto }) {
  if (!I || x == null || modo === 'mapa' && z < 8 || modo === 'mundo' && !perto) return []; const L = [], poe = n => { if (I.p[n] && !L.includes(n)) L.push(n); }, em = (n, fino) => { const d = z - n; poe(fino ? `${n}/${x}_${y}` : nome(n, x >> d, y >> d)); };
  if (z >= 10) em(10); else if (z >= 8) { em(z); if (modo === 'chao' || modo === 'plantas') em(z + 1, true); }
  if (z > 8 && (modo === 'chao' || modo === 'plantas')) em(8); return L; }
export const naMao = n => tem.has(n) || (falhou.get(n) || 0) > 1;

/* ---------- baixar: do servidor mais rápido; se ele demorar ou falhar, a cópia do próprio site entra na corrida, e vale a primeira que chegar inteira */
const vel = { rapido: 0, casa: 0 }; let quebrou = 0, naRede = 0;
async function de(qual, n, corta) { const t0 = performance.now(), r = await fetch((qual === 'rapido' ? I.rapido : casa + 'p/') + arq(n), { signal: corta.signal }); if (!r.ok) throw new Error(r.status); const b = await r.arrayBuffer(); if (b.byteLength !== I.p[n][1]) throw new Error('incompleto');
  if (globalThis.crypto?.subtle) { const h = [...new Uint8Array(await crypto.subtle.digest('SHA-256', b), 0, 4)].map(v => v.toString(16).padStart(2, '0')).join(''); if (h !== I.p[n][0]) throw new Error('trocado'); }
  const v = b.byteLength / (performance.now() - t0); vel[qual] = vel[qual] ? vel[qual] * .8 + v * .2 : v; return new Blob([b]); }
function baixar(n) { return new Promise((ok, erro) => { const ordem = I.rapido && quebrou < 4 ? vel.casa > vel.rapido * 1.3 && vel.rapido ? ['casa', 'rapido'] : ['rapido', 'casa'] : ['casa'], C = []; let fora = 0, feito = false, t = 0;
  const larga = i => { if (feito || i >= ordem.length || C[i]) return; const c = C[i] = new AbortController(); clearTimeout(t); const previsto = vel[ordem[i]] ? I.p[n][1] / vel[ordem[i]] * 3 : 0; t = setTimeout(() => larga(i + 1), Math.max(1400, Math.min(9000, previsto)));
    de(ordem[i], n, c).then(b => { if (ordem[i] === 'rapido') quebrou = 0; if (feito) return; feito = true; clearTimeout(t); C.forEach((o, k) => k !== i && o?.abort()); ok(b); }, e => { if (feito) return; if (ordem[i] === 'rapido') quebrou++; if (++fora >= ordem.length) { feito = true; clearTimeout(t); erro(e); } else larga(i + 1); }); };
  larga(0); }); }
/* ---------- pegar: da mão, da gaveta ou da internet */
async function pegar(n) { if (guardados.has(n) && G) { const r = await G.match(chave(n)).catch(() => null); if (r) return r.blob(); guardados.delete(n); bytes -= I.p[n][1]; }
  naRede++; let b; try { b = await baixar(n); } finally { naRede--; } if (G && !guardados.has(n)) { guardados.add(n); bytes += I.p[n][1]; G.put(chave(n), new Response(b)).then(() => ouvinte?.(), () => { guardados.delete(n); bytes -= I.p[n][1]; raio = 0; }); } return b; }      // não coube no disco: para de trazer o que ninguém pediu
function buscar(n, deFundo) { const p = pegar(n).then(b => { tem.set(n, b); falhou.delete(n); if (tem.size > 120) tem.delete(tem.keys().next().value); return b; }, () => { falhou.set(n, (falhou.get(n) || 0) + 1); if (falhou.get(n) > 1) setTimeout(() => falhou.delete(n), 20000); return null; }).then(b => { vindo.delete(n); if (deFundo) fundo--; for (const f of pedidos.get(n) || []) if (b || naMao(n)) f(b); if (b || naMao(n)) pedidos.delete(n); chamar(); girar(); return b; }); vindo.set(n, p); return p; }
// um trabalhador pede um pacote que ninguém previu (a borda do ladrilho vizinho, por exemplo)
export async function pacote(n) { await pronto; if (!I?.p[n]) return null; const b = tem.get(n); if (b) { tem.delete(n); tem.set(n, b); return b; } if (naMao(n)) return null; return new Promise(ok => { pedidos.set(n, [...pedidos.get(n) || [], ok]); girar(); }); }
const meio = n => { const [z, q] = n.split('/'), [x, y] = q.split('_'), k = 2 ** (z - 1); return [(+x + .5) / k, (+y + .5) / k]; };
export function girar() { if (!I) return;
  for (const n of [...pedidos.keys(), ...urgentes()]) if (!vindo.has(n) && !naMao(n) && (guardados.has(n) ? vindo.size < 30 : naRede < 8)) buscar(n);
  if (vindo.size > fundo || !comecou || !navigator.onLine) return;
  while (fundo < 3) { let m = null, d = raio; for (const n in I.p) if (!guardados.has(n) && !vindo.has(n) && !falhou.has(n)) { const [a, b] = meio(n), e = Math.hypot(a - foco[0], b - foco[1]) * (n[0] === '1' ? 1.25 : 1); if (e < d) { d = e; m = n; } } if (!m) return; fundo++; buscar(m, true); } }
export const ligar = o => { chamar = o.chamar; urgentes = o.urgentes; pronto.then(() => { chamar(); girar(); }); };
export const olhar = f => { foco = f; };
// o resto do país só começa a vir depois que a primeira tela ficou pronta. No celular e em rede com economia de dados, só o que está em volta
export function comecar({ celular } = {}) { if (comecou) return; comecou = 1; const c = navigator.connection; if (c?.saveData || !G) raio = 0; else if (celular || /2g|3g/.test(c?.effectiveType || '') && c?.type === 'cellular') raio = .006; pronto.then(girar); addEventListener('online', girar); }
export const guardado = () => I && G ? { bytes, total, parte: total ? bytes / total : 0, parado: raio === 0 } : null;
export const aoGuardar = f => { ouvinte = f; };
export const estado = () => ({ vindo: vindo.size, fundo, naMao: tem.size, guardados: guardados.size, falhou: falhou.size, vel });
