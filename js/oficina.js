// Trabalhadores que pintam em segundo plano, e a altitude do terreno para a câmera, os nomes e o cursor.
import { P, deDados } from './perfil.js';
import * as T from './terreno.js';
export const base = new URL('../', import.meta.url).href, dpr = window.devicePixelRatio || 1;
export const nitidez = 1.5;                                 // a mesma em toda parte, para os ladrilhos guardados servirem sempre
export const cam = {};                                    // camadas ligadas
const nucleos = navigator.hardwareConcurrency || 4, celular = matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 700, aperto = celular && (navigator.deviceMemory || 4) <= 4;      // celular tem muitos núcleos e pouca memória: menos trabalhadores, com menos coisa guardada
let raras = 0; const tempos = {};                                       // quanto cada tipo de serviço demora, para medir
const nTrab = celular ? (aperto ? 2 : 3) : nucleos <= 4 ? 2 : nucleos < 8 ? 3 : nucleos < 12 ? 4 : 5, fila = [], leves = [], ralas = [], espera = new Map(); let seq = 0, andando = false;
// o que todos usam é baixado uma vez só, aqui, e entregue a cada um
const comuns = Promise.all([...['glifos.webp', 'glifos.json', 'papel-terra.webp', 'papel-mar.webp', 'grao.webp'].map(f => base + 'assets/' + f), ...['indice.json', 'mar.webp', 'mar.json', ...(P.pacotes ? ['pacotes.json'] : [])].map(f => base + deDados + 'data/' + f)].map(u => fetch(u).then(r => r.ok ? r.blob() : null).then(b => [u, b]).catch(() => null))).then(l => Object.fromEntries(l.filter(e => e?.[1])));
const trab = Array.from({ length: nTrab }, () => { const w = new Worker(new URL('./pintor.js', import.meta.url)); w.n = 0; const manda = w.postMessage.bind(w), antes = []; w.postMessage = m => antes.push(m); comuns.then(comuns => { manda({ tipo: 'iniciar', base, comuns, teto: aperto ? 20e6 : celular ? 28e6 : 42e6, perfil: { raiz: deDados, gaveta: P.gaveta, neve: P.neve, arvores: P.desenhos.includes('arvores'), estilo: P.estilo, prontos: !P.jogador, pacotes: !!P.pacotes } }); w.postMessage = manda; antes.forEach(m => manda(m)); });
  w.onmessage = ({ data: m }) => { if (m.pede) { T.pacote(m.pede).then(b => w.postMessage({ tipo: 'pacote', n: m.pede, b })); return; } if (m.id == null) { console.error(m.erro); return; } w.n--; const p = espera.get(m.id), q = performance.now(); espera.delete(m.id); if (p) { const e = tempos[p.t.modo + (p.t.z ?? '')] ||= [0, 0]; e[0]++; e[1] += q - Math.max(p.t1, w.livre || 0); } w.livre = q; if (p?.rara) raras--; if (p) m.erro ? p.erro(new Error(m.erro)) : m.bm && !m.h ? entregar(p, m) : p.ok(m); else m.bm?.close(); girar(); }; return w; });
// poucas imagens por quadro sobem para a placa de vídeo, para o movimento não engasgar
const prontas = []; let ent = 0; function entregar(p, m) { prontas.push([p, m]); marcar(); }
// normalmente a cada quadro; se o navegador segura os quadros (janela coberta, painel escondido), um relógio garante a entrega
function marcar() { if (ent) return; const f = () => { if (ent !== v) return; clearTimeout(v.t); soltarPar(); }, v = ent = { t: setTimeout(f, document.hidden ? 20 : 90) }; if (!document.hidden) requestAnimationFrame(f); }
function soltarPar() { ent = 0; for (const [p, m] of prontas.splice(0, andando ? 1 : 6)) p.ok(m); if (prontas.length) marcar(); }
// primeiro o que está no meio da tela e cobre mais chão; o chão antes do que vai por cima dele
let foco = [.9, .4]; export const olhar = (X, Y) => { foco = [X, Y]; T.olhar(foco); };
const demora = ({ t }) => { const n = 2 ** t.z, fora = (c, a) => Math.max(0, Math.abs(c * n - a - .5) - .5); return Math.hypot(fora(foco[0], t.x), fora(foco[1], t.y)) + (t.modo === 'mundo' ? .6 : t.modo === 'luz' ? .8 : t.modo === 'plantas' ? .7 : t.modo === 'chao' && t.z <= 9 ? -.45 : 0) + (andando && t.z === 9 && !t.perto && (t.modo === 'mapa' || t.modo === 'mundo') ? 2.5 : 0) - t.z * .001; };   // primeiro o chão largo dos níveis 8 e 9, que já cobre a tela; as árvores por último. O desenho em 2D do nível 9 só dura um instante na descida: espera a câmera parar
// serviço cujo terreno ainda está vindo da internet espera na fila, sem ocupar ninguém
const pode = j => j.q.every(T.naMao);
const urgentes = () => { const L = new Map(), poe = (j, d) => { for (const n of j.q) if (!T.naMao(n) && !(L.get(n) <= d)) L.set(n, d); }; for (const j of leves) if (!j.cancelado) poe(j, j.t.x == null || j.t.z == null ? -1 : demora(j) * .5 - .2); for (const j of fila) if (!j.cancelado && j.q.length) poe(j, demora(j)); return [...L].sort((a, b) => a[1] - b[1]).map(e => e[0]); };
const DEPOIS = { planta: .55, obra: .65 };                   // cidades e muralhas se erguem quando o chão em volta delas já está pronto
function proximo(w) { let m = -1, d = 1e9; for (let i = fila.length - 1; i >= 0; i--) { const j = fila[i]; if (j.cancelado) { fila.splice(i, 1); if (m > i) m--; continue; } if (!pode(j)) continue; const e = (j.t.x == null ? DEPOIS[j.t.modo] ?? -1 : demora(j)) - (w.leu && j.q.some(n => w.leu.has(n)) ? .4 : 0); /* de preferência, quem já abriu aquele pedaço do terreno */ if (e < d) { d = e; m = i; } } return m < 0 ? null : fila.splice(m, 1)[0]; }
// durante o movimento um trabalhador fica de fora, para sobrar processador; no descanso, guardam o que pintaram e adiantam os vizinhos
let emFolga = false, tF = 0; const folgar = s => { if (s !== emFolga) { emFolga = s; avisarTodos({ tipo: 'folga', sim: s }); } };
// cada trabalhador tem sempre o próximo serviço em mãos: assim não fica parado esperando a tela terminar o quadro
const menos = (max, L = trab) => { let m = null; for (const w of L) if (w.n < max && (!m || w.n < m.n)) m = w; return m; };
function girar() { const dar = (w, j) => { w.n++; j.t1 = performance.now(); if (j.q.length) { w.leu ||= new Set(); for (const n of j.q) { w.leu.delete(n); w.leu.add(n); } while (w.leu.size > 14) w.leu.delete(w.leu.values().next().value); } espera.set(j.id, j); w.postMessage({ id: j.id, u: nitidez, cam, ...j.t }); };
  for (let i = 0; i < leves.length;) { const j = leves[i]; if (j.cancelado) { leves.splice(i, 1); continue; } if (!pode(j)) { i++; continue; } const w = menos(6); if (!w) break; leves.splice(i, 1); dar(w, j); }      // altitude, água e cidades são rápidas e passam na frente
  const quem = andando && nTrab > 1 ? trab.slice(1) : trab, cabe = 2; for (;;) { const w = menos(cabe, quem); if (!w) break; let j = proximo(w); if (!j && !andando && !w.n && raras < 2) { do j = ralas.shift(); while (j && j.cancelado); if (j) { raras++; j.rara = true; } } if (!j) break; dar(w, j); }
  T.girar(); clearTimeout(tF); if (fila.length || leves.length || andando) folgar(false); else if (!emFolga) tF = setTimeout(() => folgar(true), 500); }
export function mover(v) { andando = v; if (v) { ralas.length = 0; clearTimeout(tF); folgar(false); } else girar(); }
export const avisarTodos = m => trab.forEach(w => w.postMessage(m));
const RAPIDAS = new Set(['agua', 'altura', 'desnivel', 'sonda']);
export const tarefa = (t, sinal) => new Promise((ok, erro) => { const j = { id: ++seq, t, ok, erro, q: T.precisa(t) }; sinal?.addEventListener('abort', () => { j.cancelado = true; erro(new DOMException('', 'AbortError')); }); (RAPIDAS.has(t.modo) || t.modo === 'mapa' && t.z <= 7 ? leves : fila).push(j); girar(); });
export const adiantar = L => { ralas.length = 0; for (const t of L) ralas.push({ id: ++seq, t: { ...t, seco: true }, q: [], ok() {}, erro() {} }); girar(); };
export const ocupacao = () => ({ fila: fila.length + leves.length, esp: espera.size, ralas: ralas.length, terreno: T.estado(), tempos });
T.ligar({ chamar: () => girar(), urgentes });
export const terreno = T;

const nums = u => u.split('://')[1].split('/').map(Number);
export function protocolos(ml) {
  for (const [nome, modo] of [['nanquim', 'mapa'], ['chao', 'chao'], ['mundo', 'mundo'], ['veu', 'mundo'], ['candeia', 'luz']]) ml.addProtocol(nome, async (p, ab) => { const [z, x, y] = nums(p.url); if (modo === 'chao' && z <= 9) return { data: await largo(z, x, y) }; return { data: (await tarefa({ modo, z, x, y, perto: nome === 'veu' }, ab.signal)).bm }; });
  ml.addProtocol('altura', async (p, ab) => { const [z, x, y] = nums(p.url), r = await tarefa({ modo: 'altura', z, x, y }, ab.signal); if (r.h) guardar(`${z}/${x}_${y}`, r.h); return { data: r.bm }; });
}

/* o chão largo (níveis 8 e 9) serve a duas camadas, a de baixo e a nítida: pinta-se uma vez só, e ele não é largado no meio da descida */
const largos = new Map(); export function largo(z, x, y) { const k = `${z}/${x}_${y}`; let p = largos.get(k); if (p) { largos.delete(k); largos.set(k, p); return p; } p = tarefa({ modo: 'chao', z, x, y }).then(r => r.bm); p.catch(() => largos.get(k) === p && largos.delete(k)); largos.set(k, p); if (largos.size > (celular ? 8 : 16)) largos.delete(largos.keys().next().value); return p; }
export const esquecerLargos = () => largos.clear();

/* ---------- altitude ---------- */
export const merc = ([lo, la]) => { const s = Math.sin(la * Math.PI / 180); return [(lo + 180) / 360, .5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)]; };
export const geo = (X, Y) => [X * 360 - 180, Math.atan(Math.sinh(Math.PI * (1 - 2 * Y))) * 180 / Math.PI];
const indice = (async () => { const u = base + deDados + 'data/indice.json'; const c = await comuns; return c[u] ? JSON.parse(await c[u].text()) : (await fetch(u)).json(); })().then(i => Object.fromEntries(Object.entries(i.d).map(([z, s]) => [z, new Set(s.split(' '))])));
export const esquecerAltura = () => { prontos.clear(); pedidos.clear(); };
const prontos = new Map(), pedidos = new Map();           // ladrilhos de altitude na memória
function guardar(k, h) { prontos.delete(k); prontos.set(k, h); if (prontos.size > 160) prontos.delete(prontos.keys().next().value); }
async function ladrilho(z, x, y) { const k = `${z}/${x}_${y}`; if (prontos.has(k)) return prontos.get(k); { const I = await indice, d = Math.max(0, z - 10); if (!I[z - d]?.has(`${x >> d}_${y >> d}`)) return null; } if (!pedidos.has(k)) pedidos.set(k, tarefa({ modo: 'altura', z, x, y }).then(r => { r.bm.close(); pedidos.delete(k); if (r.h) guardar(k, r.h); return r.h; })); return pedidos.get(k); }
const ler = (H, a, b) => { const X = a * 256 + 1.5, Y = b * 256 + 1.5, i = Math.floor(X), j = Math.floor(Y), u = X - i, v = Y - j, o = j * 260 + i; return (H[o] * (1 - u) + H[o + 1] * u) * (1 - v) + (H[o + 260] * (1 - u) + H[o + 261] * u) * v; };
export async function altitudeEm({ lng, lat }) { const [X, Y] = merc([lng, lat]); for (const z of D && desnivel(X, Y) != null ? [12, 10, 9, 8] : [10, 9, 8]) { const n = 2 ** z, x = Math.floor(X * n), y = Math.floor(Y * n), h = await ladrilho(z, x, y); if (h) return ler(h, X * n - x, Y * n - y); } return 0; }
// a melhor altitude que já está na memória, sem esperar
export function altJa(X, Y) { for (let z = 12; z >= 8; z--) { const n = 2 ** z, x = Math.floor(X * n), y = Math.floor(Y * n), h = prontos.get(`${z}/${x}_${y}`); if (h) return ler(h, X * n - x, Y * n - y); } return alto(X, Y); }

// até que nível o terreno de um ponto já chegou: a cidade só se ergue quando há chão para ela
export const altAte = (X, Y) => { for (let z = 12; z >= 8; z--) { const n = 2 ** z; if (prontos.has(`${z}/${Math.floor(X * n)}_${Math.floor(Y * n)}`)) return z; } return 0; };

// terreno do perfil bem suavizado, sempre na memória: é ele que a câmera acompanha
let G = null; const GX = P.alto[0] / 64, GY = P.alto[1] / 64, GN = 1 / 64 / 256 * 2;
export const altoPronto = (async () => { const b = await createImageBitmap(await (await fetch(base + deDados + 'data/alto.webp')).blob(), { colorSpaceConversion: 'none' }), c = new OffscreenCanvas(b.width, b.height), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(b, 0, 0); const d = g.getImageData(0, 0, b.width, b.height).data, H = new Float32Array(b.width * b.height); for (let i = 0; i < H.length; i++) H[i] = d[i * 4] * 12; G = { H, w: b.width, h: b.height }; })().catch(e => console.error(e));
// o que a magia e as obras mudaram no terreno, para a câmera acompanhar também
let D = null; export const nivelar = async tem => { D = tem ? (await tarefa({ modo: 'desnivel' })).v : null; if (D && !D.length) D = null; return D; };
function desnivel(X, Y) { if (!D) return null; let s = null; for (const { cx: [a, b, c, d], n, G } of D) { if (X < a || Y < b || X > c || Y > d) continue; const u = (X - a) / (c - a) * (n - 1), v = (Y - b) / (d - b) * (n - 1), i = Math.min(n - 2, u | 0), j = Math.min(n - 2, v | 0), p = u - i, q = v - j, o = j * n + i; s = (s || 0) + (G[o] * (1 - p) + G[o + 1] * p) * (1 - q) + (G[o + n] * (1 - p) + G[o + n + 1] * p) * q; } return s; }
export function alto(X, Y) { return natural(X, Y) + (D ? desnivel(X, Y) || 0 : 0); }
function natural(X, Y) { if (!G) return 0; const a = (X - GX) / GN - .5, b = (Y - GY) / GN - .5, i = Math.floor(a), j = Math.floor(b); if (i < 1 || j < 1 || i > G.w - 3 || j > G.h - 3) return 0; const p = t => { const a = 1 - t; return [a * a * a / 6, (4 - 6 * t * t + 3 * t * t * t) / 6, (4 - 6 * a * a + 3 * a * a * a) / 6, t * t * t / 6]; }, u = p(a - i), v = p(b - j); let s = 0; for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) s += G.H[(j - 1 + r) * G.w + i - 1 + c] * u[c] * v[r]; return s; }
