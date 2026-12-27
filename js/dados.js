// Guarda a campanha no navegador (IndexedDB) e permite baixar e abrir cópias.
const BANCO = 'minha-campanha', LOJA = 'mundo';
export const novoId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
export const vazio = () => ({ versao: 1, titulo: 'Minha Campanha', subtitulo: 'Três mil anos depois do fim', lugares: [], dominios: [], rotas: [], nomes: {}, camadas: {}, vista: null });
let db = null, relogio = 0, aoFalhar = () => {};
export let mundo = vazio();
const abrir = () => new Promise((ok, erro) => { const r = indexedDB.open(BANCO, 1); r.onupgradeneeded = () => r.result.createObjectStore(LOJA); r.onsuccess = () => ok(r.result); r.onerror = () => erro(r.error); });
const pedir = (modo, f) => new Promise((ok, erro) => { const t = db.transaction(LOJA, modo), r = f(t.objectStore(LOJA)); t.oncomplete = () => ok(r.result); t.onerror = t.onabort = () => erro(t.error); });
export async function carregar(falha) {
  aoFalhar = falha;
  try { db = await abrir(); const m = await pedir('readonly', s => s.get('atual')); if (m) mundo = Object.assign(vazio(), m); navigator.storage?.persist?.(); } catch (e) { db = null; aoFalhar(e); }
  return mundo;
}
export function salvar(ja) { clearTimeout(relogio); const f = async () => { if (!db) return; try { await pedir('readwrite', s => s.put(structuredClone(mundo), 'atual')); } catch (e) { aoFalhar(e); } }; if (ja) return f(); relogio = setTimeout(f, 350); }
export function trocar(m) { mundo = Object.assign(vazio(), m); return salvar(true); }
export function validar(m) {
  if (!m || typeof m !== 'object' || !Array.isArray(m.lugares) || !Array.isArray(m.dominios) || !Array.isArray(m.rotas)) return false;
  const pt = p => Array.isArray(p) && p.length === 2 && p.every(Number.isFinite);
  return m.lugares.every(l => l && typeof l.id === 'string' && pt(l.p)) && [...m.dominios, ...m.rotas].every(d => d && typeof d.id === 'string' && Array.isArray(d.pts) && d.pts.every(pt));
}
// reduz a imagem antes de guardar
export async function imagem(arq, lado = 900) {
  const b = await createImageBitmap(arq), k = Math.min(1, lado / Math.max(b.width, b.height)), c = document.createElement('canvas');
  c.width = Math.round(b.width * k); c.height = Math.round(b.height * k); c.getContext('2d').drawImage(b, 0, 0, c.width, c.height); return c.toDataURL('image/webp', .84);
}
