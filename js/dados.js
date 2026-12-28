// Guarda a campanha no navegador (IndexedDB): o mundo num documento, as imagens e músicas à parte.
import { P, doSite as noSite } from './perfil.js';
const BANCO = P.banco, LOJA = 'mundo', ARQ = 'arquivos';
export const novoId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
export const vazio = () => ({ versao: 2, titulo: P.titulo, subtitulo: P.subtitulo, lugares: [], dominios: [], rotas: [], terras: [], nomes: {}, camadas: {}, vista: null, fichas: [], organizacoes: [], quadros: [], ligacoes: [], musicas: {}, acervo: [], monstros: [], feras: {}, grupo: null, tempo: null });
let db = null, relogio = 0, aoFalhar = () => {}, aoSalvar = () => {};
export let mundo = vazio(), edicao = 0;       // edicao muda a cada alteração: quem calcula em cima do mundo sabe quando refazer
const abrir = () => new Promise((ok, erro) => { const r = indexedDB.open(BANCO, 2); r.onupgradeneeded = () => { for (const l of [LOJA, ARQ]) if (!r.result.objectStoreNames.contains(l)) r.result.createObjectStore(l); }; r.onsuccess = () => { r.result.onversionchange = () => r.result.close(); ok(r.result); }; r.onerror = () => erro(r.error); });
const pedir = (loja, modo, f) => new Promise((ok, erro) => { const t = db.transaction(loja, modo), r = f(t.objectStore(loja)); t.oncomplete = () => ok(r?.result); t.onerror = t.onabort = () => erro(t.error); });
export async function carregar(falha) {
  aoFalhar = falha;
  try { db = await abrir(); const m = await pedir(LOJA, 'readonly', s => s.get('atual')); if (m) mundo = Object.assign(vazio(), m); edicao++; navigator.storage?.persist?.(); } catch (e) { db = null; aoFalhar(e); }
  if (mundo.subtitulo === 'Três mil anos depois do fim') { mundo.subtitulo = vazio().subtitulo; mundo.exemploV = Math.min(mundo.exemploV || 1, 5); await gravar(); }
  if (await migrar(mundo)) await gravar(); return mundo;
}
const gravar = async () => { if (!db) return; try { await pedir(LOJA, 'readwrite', s => s.put(structuredClone(mundo), 'atual')); } catch (e) { aoFalhar(e); } };
export const escutar = f => { aoSalvar = f; };
export function salvar(ja, { calado } = {}) { clearTimeout(relogio); edicao++; if (!calado) aoSalvar(); if (ja) return gravar(); relogio = setTimeout(gravar, 350); }
export async function trocar(m, op) { mundo = Object.assign(vazio(), m); edicao++; await migrar(mundo); return salvar(true, op); }
export function validar(m) {
  if (!m || typeof m !== 'object' || !Array.isArray(m.lugares) || !Array.isArray(m.dominios) || !Array.isArray(m.rotas)) return false;
  const pt = p => Array.isArray(p) && p.length === 2 && p.every(Number.isFinite);
  return m.lugares.every(l => l && typeof l.id === 'string' && pt(l.p)) && [...m.dominios, ...m.rotas, ...(m.terras || [])].every(d => d && typeof d.id === 'string' && Array.isArray(d.pts) && d.pts.every(pt));
}

/* ---------- imagens e músicas: cada arquivo tem um id; o documento só guarda o id ---------- */
const urls = new Map(), pedidos = new Map(); let buscarFora = null;
export const deFora = f => { buscarFora = f; };          // de onde vem um arquivo que este aparelho não tem
export const arquivo = async id => db ? pedir(ARQ, 'readonly', s => s.get(id)) : null;
export const guardarArquivo = (id, a) => db ? pedir(ARQ, 'readwrite', s => s.put(a, id)) : Promise.resolve();
export const idsGuardados = async () => db ? pedir(ARQ, 'readonly', s => s.getAllKeys()) : [];
export async function novoArquivo(blob, { nome = '', tipo = 'imagem' } = {}) { const id = novoId(); await guardarArquivo(id, { blob, mime: blob.type, nome, tipo, enviado: false }); urls.set(id, URL.createObjectURL(blob)); return id; }
export function urlDe(id) { if (urls.has(id)) return Promise.resolve(urls.get(id)); if (noSite(id)) return Promise.resolve(id); if (!pedidos.has(id)) pedidos.set(id, (async () => { let a = await arquivo(id).catch(() => null); if (!a && buscarFora) { a = await buscarFora(id).catch(() => null); if (a) await guardarArquivo(id, a).catch(() => {}); } pedidos.delete(id); if (!a) return null; const u = URL.createObjectURL(a.blob); urls.set(id, u); return u; })()); return pedidos.get(id); }
const todos = m => [...m.lugares, ...m.dominios, ...m.rotas, ...(m.terras || []), ...(m.fichas || []), ...(m.organizacoes || []), ...(m.monstros || []), ...Object.values(m.feras || {}), m].flatMap(o => [o, ...(o.npcs || []), ...(o.locais || []), ...(o.figurantes || [])]);
export const usados = (m = mundo) => { const s = new Set(); for (const f of m.acervo || []) if (f.arq) s.add(f.arq); for (const q of m.quadros || []) for (const c of q.cartas) if (c.img && !noSite(c.img)) s.add(c.img); for (const o of todos(m)) { for (const i of o.imgs || []) if (!noSite(i.id)) s.add(i.id); for (const k of ['calma', 'combate']) for (const f of o.trilha?.[k] || []) if (f.arq) s.add(f.arq); } return s; };
// da versão antiga: a imagem morava dentro do documento
async function migrar(m) { let mudou = false; for (const o of todos(m)) if (typeof o.img === 'string') { try { const b = await (await fetch(o.img)).blob(), id = await novoArquivo(b, { nome: o.nome }); (o.imgs ||= []).unshift({ id }); } catch { continue; } delete o.img; mudou = true; } m.versao = 2; return mudou; }
// reduz a imagem antes de guardar
export async function imagem(arq, lado = 1600) {
  const b = await createImageBitmap(arq), k = Math.min(1, lado / Math.max(b.width, b.height)), c = document.createElement('canvas'); c.width = Math.round(b.width * k); c.height = Math.round(b.height * k); c.getContext('2d').drawImage(b, 0, 0, c.width, c.height);
  return novoArquivo(await new Promise((ok, erro) => c.toBlob(x => x ? ok(x) : erro(new Error('imagem')), 'image/webp', .85)), { nome: arq.name || '' });
}

/* ---------- cópia para baixar, com tudo dentro ---------- */
const em64 = b => new Promise((ok, erro) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = () => erro(r.error); r.readAsDataURL(b); });
export async function copia() { const c = structuredClone(mundo), arqs = {}; for (const id of usados()) { await urlDe(id); const a = await arquivo(id); if (a) arqs[id] = { nome: a.nome, tipo: a.tipo, dados: await em64(a.blob) }; } return { ...c, arquivos: arqs }; }
export async function abrirCopia(m) { const { arquivos, ...doc } = m; for (const id in arquivos || {}) if (!await arquivo(id)) { const a = arquivos[id], blob = await (await fetch(a.dados)).blob(); await guardarArquivo(id, { blob, mime: blob.type, nome: a.nome, tipo: a.tipo, enviado: false }); } await trocar(doc); }

/* ---------- mundo de exemplo: entra sozinho quando a campanha está vazia, e sai inteiro com um clique ---------- */
const GRUPOS = ['lugares', 'dominios', 'rotas', 'terras', 'fichas', 'organizacoes', 'quadros', 'ligacoes'];
export const temExemplo = () => GRUPOS.some(k => mundo[k].some(o => o.exemplo));
export const soExemplo = () => !GRUPOS.some(k => mundo[k].some(o => !o.exemplo)) && !mundo.notas && !mundo.segredos && !mundo.npcs?.length && !mundo.acervo.length && !mundo.monstros?.length && (!mundo.grupo || mundo.grupo.exemplo) && !Object.keys(mundo.feras || {}).length;
const VERSAO_EX = 8, doSite = l => l.every(m => m.id.startsWith('data/exemplo/'));
export async function porExemplo(url, op) { const e = await (await fetch(url)).json(); for (const k of GRUPOS) { const tem = new Set(mundo[k].map(o => o.id)); mundo[k].push(...(e[k] || []).filter(o => !tem.has(o.id))); } if (!mundo.grupo && e.grupo) mundo.grupo = e.grupo; mundo.semExemplo = false; mundo.exemploV = VERSAO_EX; salvar(false, op); }
// quem já tinha os exemplos antigos recebe as ligações novas, sem perder o que mudou neles
const solto = s => s.replace(/\[\[([^\[\]|\n]+)(?:\|([^\[\]\n]+))?\]\]/g, (_, a, b) => b || a);
const cifra = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return (h >>> 0).toString(36); };
export async function renovarExemplo(url) { const de = mundo.exemploV || 1; if (!temExemplo() || (mundo.exemploV || 1) >= VERSAO_EX) return false; const e = await (await fetch(url)).json(), antes = new Set(e.antes || []), eraDeles = (c, v) => typeof v === 'string' && antes.has(cifra(`${c}/${v}`)), casa = (a, n, c) => { for (const k of ['planta', 'feras', 'forca', 'ficha']) if (n[k] != null && a[k] == null) a[k] = n[k]; for (const k in n) if (typeof n[k] === 'string' && (a[k] === solto(n[k]) || k !== 'id' && eraDeles(`${c}/${k}`, a[k]))) a[k] = n[k]; else if (k === 'trilha' && n.trilha && a.trilha) casa(a.trilha, n.trilha, `${c}/trilha`); else if (k === 'imgs') { if (!a.imgs?.length || doSite(a.imgs)) a.imgs = n.imgs; } else if (k === 'era' && Array.isArray(n.era)) { if (['x', 'y', 'w', 'h'].every((c, i) => a[c] === n.era[i])) for (const c of 'xywh') a[c] = n[c]; } else if (Array.isArray(n[k]) && Array.isArray(a[k]) && n[k][0] && typeof n[k][0] === 'object') n[k].forEach((x, i) => { const y = x.id ? a[k].find(z => z.id === x.id) : a[k][i]; if (y) casa(y, x, `${c}/${k}/${x.id || i}`); }); }; for (const k of GRUPOS) for (const n of e[k] || []) { const a = mundo[k].find(o => o.id === n.id); if (a) { casa(a, n, `${k}/${n.id}`); if (n.era && a.pts && Math.abs(a.pts.reduce((s, p) => s + p[0] + p[1], 0) - n.era) < .02) a.pts = n.pts; } else if (n.nasceu > de || de < 3 && k === 'terras' || de < 5 && (k === 'organizacoes' || k === 'ligacoes' && /^ex-lo/.test(n.id)) || de < 2 && (k === 'fichas' || k === 'quadros' || k === 'ligacoes')) mundo[k].push(n); } if (de < 7 && !mundo.grupo && e.grupo) mundo.grupo = e.grupo; mundo.exemploV = VERSAO_EX; salvar(false, { calado: true }); return true; }
export function tirarExemplo() { for (const k of GRUPOS) mundo[k] = mundo[k].filter(o => !o.exemplo); if (mundo.grupo?.exemplo) mundo.grupo = null; mundo.semExemplo = true; salvar(); }

/* ---------- perfil de quem joga: o arquivo do site é a base e cresce com a campanha. Três versões se comparam (a base antiga, a nova e a daqui): o que não foi mexido aqui acompanha a nova; o que foi mexido, criado ou apagado aqui fica como está ---------- */
const igual = (a, b) => JSON.stringify(a) === JSON.stringify(b), porId = l => Array.isArray(l) && l.length > 0 && l.every(x => x && typeof x === 'object' && x.id);
function fundir(meu, antes, novo) {
  for (const k of new Set([...Object.keys(novo), ...Object.keys(antes || {})])) { const a = antes?.[k], n = novo[k], m = meu[k];
    if (igual(m, a)) { if (n === undefined) delete meu[k]; else meu[k] = structuredClone(n); }
    else if ((porId(n) || porId(a)) && (porId(m) || Array.isArray(m) && !m.length)) meu[k] = fundirLista(m, a || [], n || []);
    else if (m === undefined && a === undefined) meu[k] = structuredClone(n); }
}
function fundirLista(meu, antes, novo) { const A = new Map(antes.map(o => [o.id, o])), N = new Map(novo.map(o => [o.id, o])), tem = new Set(meu.map(o => o.id)), L = meu.filter(o => N.has(o.id) || !A.has(o.id) || !igual(o, A.get(o.id))); for (const o of L) if (N.has(o.id)) fundir(o, A.get(o.id), N.get(o.id)); for (const o of novo) if (!tem.has(o.id) && !A.has(o.id)) L.push(structuredClone(o)); return L; }
const lerBase = async url => { const r = await fetch(url, { cache: 'no-cache' }); if (!r.ok) throw new Error('O mundo deste perfil não abriu.'); return r.json(); };
export async function acompanhar(url) {
  const nova = await lerBase(url), antiga = db ? await pedir(LOJA, 'readonly', s => s.get('base')).catch(() => null) : null; if (antiga && antiga.v === nova.v) return false;
  const { v, ...n } = nova, { v: _, ...a } = antiga || {}, limpo = !antiga && !GRUPOS.some(k => mundo[k].length); if (limpo) Object.assign(mundo, structuredClone(n)); else fundir(mundo, a, n);
  if (db) await pedir(LOJA, 'readwrite', s => s.put(nova, 'base')); await salvar(true, { calado: true }); return true;
}
export async function voltarABase(url) { const { v, ...n } = await lerBase(url), { vista, camadas, auto3d, viu3d, som, mesa, acervo } = mundo; await trocar({ ...n, vista, camadas, auto3d, viu3d, som, mesa, acervo }); if (db) await pedir(LOJA, 'readwrite', s => s.put({ v, ...n }, 'base')); }
