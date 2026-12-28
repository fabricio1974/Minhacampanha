// Conversa com o banco (Supabase) pela função `campanha`. O aparelho trabalha sozinho; o banco acompanha.
import * as D from './dados.js';
import { P } from './perfil.js';
const PORTA = 'https://bfommmrznwqhxnkpfjla.supabase.co/functions/v1/campanha', CH = P.nuvem ? 'campanha-banco' : 'campanha-banco-' + P.id;
const lembrar = () => { try { return JSON.parse(localStorage.getItem(CH)) || {}; } catch { return {}; } }, anotar = () => { try { localStorage.setItem(CH, JSON.stringify({ sessao: B.sessao, rev: B.rev, sujo: B.sujo })); } catch { /* sem memória local */ } };
export const B = { sessao: null, rev: 0, sujo: false, estado: 'fora', temSenha: null, hora: null, erro: '', ...lembrar() };
let ouvir = () => {}, aoReceber = async () => {}, perguntar = async () => 'meu', tGrava = 0, ocupado = false, tentar = 0;
const mudar = (estado, erro = '') => { B.estado = estado; B.erro = erro; anotar(); ouvir(B); };
async function pedir(acao, c = {}, op = {}) { if (!P.nuvem) throw new Error('Este perfil não usa o banco.'); const r = await fetch(PORTA, { method: 'POST', headers: { 'content-type': 'application/json', ...(B.sessao && { 'x-sessao': B.sessao }) }, body: JSON.stringify({ acao, ...c }), ...op }); const j = await r.json().catch(() => ({ erro: 'O banco não respondeu.' })); if (!r.ok) { const e = new Error(j.erro || 'O banco não respondeu.'); e.status = r.status; e.mais = j; if (r.status === 401 && B.sessao && acao !== 'entrar' && acao !== 'mudarSenha') { B.sessao = null; mudar('fora', j.erro); } throw e; } return j; }

// só a campanha do Japão mora no banco. Os outros perfis nunca falam com ele: ficam no navegador e na cópia em arquivo
export async function ligarBanco({ aoMudar, receber, escolher }) {
  if (!P.nuvem) { B.sessao = null; return; }
  ouvir = aoMudar; aoReceber = receber; perguntar = escolher; D.escutar(() => { if (!B.sujo) { B.sujo = true; anotar(); } agendar(); }); D.deFora(baixarArquivo);
  addEventListener('online', () => sincronizar()); addEventListener('focus', () => { if (B.sessao && !B.sujo) sincronizar(); }); addEventListener('pagehide', () => { if (B.sujo && B.sessao) gravar({ keepalive: true }).catch(() => {}); });
  if (B.sessao) return sincronizar(); try { B.temSenha = (await pedir('estado')).temSenha; mudar('fora'); } catch { mudar('sem-rede'); }
}
const agendar = () => { if (!B.sessao) return; clearTimeout(tGrava); tGrava = setTimeout(() => sincronizar(), 2200); };
export async function entrar(senha, nova) { const r = await pedir(nova ? 'criar' : 'entrar', { senha }); B.sessao = r.sessao; B.temSenha = true; B.rev = 0; B.sujo = !D.soExemplo(); anotar(); await sincronizar(); }
export async function sair() { try { await pedir('sair'); } catch { /* a sessão vence sozinha */ } B.sessao = null; B.rev = 0; mudar('fora'); }
export const mudarSenha = async (senha, novaS) => { const r = await pedir('mudarSenha', { senha, nova: novaS }); B.sessao = r.sessao; anotar(); };
export const versoes = async () => (await pedir('versoes')).versoes, versao = async id => (await pedir('versao', { id })).doc;

const doc = () => { const d = structuredClone(D.mundo); delete d.vista; delete d.camadas; delete d.viu3d; delete d.auto3d; delete d.som; delete d.mesa; return d; };   // o que é de cada aparelho não sobe
async function gravar(op) { const d = doc(), r = await pedir('salvar', { rev: B.rev, doc: d }, op); B.rev = r.rev; B.sujo = false; B.hora = new Date(); mudar('dentro'); }
export async function sincronizar() {
  if (!B.sessao || ocupado) { if (ocupado) agendar(); return; } ocupado = true; mudar(B.sujo ? 'gravando' : B.estado === 'dentro' ? 'dentro' : 'lendo');
  try {
    const l = await pedir('ler', { rev: B.rev });
    if (l.rev > 0 && !l.igual && l.rev !== B.rev) { let quem = 'banco'; if (B.sujo && !iguais(l.doc, doc())) quem = await perguntar({ banco: l.doc, hora: l.atualizado }); B.rev = l.rev; if (quem === 'banco') { B.sujo = false; await aoReceber(l.doc); B.hora = new Date(l.atualizado); } else B.sujo = true; }
    else if (l.rev === 0) { B.rev = 0; B.sujo = true; }
    if (B.sujo) await gravar(); await enviarArquivos(); tentar = 0; mudar('dentro');
  } catch (e) { if (e.status === 409) { ocupado = false; return sincronizar(); } if (e.status !== 401) { mudar('sem-rede', e.status ? e.message : 'Sem conexão. Guardado neste aparelho.'); tentar = Math.min(6, tentar + 1); clearTimeout(tGrava); tGrava = setTimeout(() => sincronizar(), 5000 * 2 ** tentar); } }
  ocupado = false;
}
const ordenar = o => Array.isArray(o) ? o.map(ordenar) : o && typeof o === 'object' ? Object.fromEntries(Object.keys(o).sort().map(k => [k, ordenar(o[k])])) : o, iguais = (a, b) => JSON.stringify(ordenar(a)) === JSON.stringify(ordenar(b));
async function enviarArquivos() { for (const id of D.usados()) { const a = await D.arquivo(id); if (!a || a.enviado) continue; const { url } = await pedir('subir', { id, tipo: a.tipo, mime: a.mime, nome: a.nome, bytes: a.blob.size }); const r = await fetch(url, { method: 'PUT', headers: { 'content-type': a.mime, 'x-upsert': 'true' }, body: a.blob }); if (!r.ok) { const e = new Error(r.status === 413 ? 'Um arquivo passa de 50 MB e ficou só neste aparelho.' : 'Um arquivo não subiu.'); e.status = r.status; if (r.status === 413 || r.status === 400) { await D.guardarArquivo(id, { ...a, enviado: 'grande' }); B.erro = e.message; continue; } throw e; } await D.guardarArquivo(id, { ...a, enviado: true }); } }
let lote = null; const links = id => { if (!lote) { const l = lote = { ids: [], p: null }; l.p = new Promise((ok, erro) => setTimeout(() => { lote = null; pedir('links', { ids: l.ids }).then(r => ok(r.links), erro); }, 30)); } lote.ids.push(id); return lote.p; };
async function baixarArquivo(id) { if (!B.sessao) return null; const l = (await links(id))[id]; if (!l) return null; const r = await fetch(l.url); if (!r.ok) return null; const b = await r.blob(); return { blob: b.type ? b : new Blob([b], { type: l.mime }), mime: l.mime, nome: l.nome, tipo: l.tipo, enviado: true }; }
