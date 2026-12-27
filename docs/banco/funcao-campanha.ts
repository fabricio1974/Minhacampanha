// Porta única do banco da Minha Campanha. Quem não tem a senha do Mestre não lê nem grava nada.
import 'jsr:@supabase/functions-js/edge-runtime.d.ts';
import { createClient } from 'npm:@supabase/supabase-js@2';

const URL_ = Deno.env.get('SUPABASE_URL')!, db = createClient(URL_, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
const VOLTAS = 210000, DIAS = 90, MUNDO = 'atual', BALDE = 'campanha', LIMITE = 5_000_000;
const CASAS = [/^https:\/\/fabricio1974\.github\.io$/, /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/];
const b64 = (b: Uint8Array) => btoa(String.fromCharCode(...b)), de64 = (s: string) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const hex = (b: ArrayBuffer) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
const sha = async (s: string) => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)));
async function derivar(senha: string, sal: Uint8Array, voltas: number) { const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(senha.normalize('NFC')), 'PBKDF2', false, ['deriveBits']); return new Uint8Array(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: sal, iterations: voltas }, k, 256)); }
function iguais(a: Uint8Array, b: Uint8Array) { let d = a.length ^ b.length; for (let i = 0; i < a.length; i++) d |= a[i] ^ (b[i] ?? 0); return d === 0; }
const cofre = async (senha: string) => { const sal = crypto.getRandomValues(new Uint8Array(16)); return { sal: b64(sal), hash: b64(await derivar(senha, sal, VOLTAS)), voltas: VOLTAS }; };
const valida = (s: unknown): s is string => typeof s === 'string' && s.trim().length >= 6 && s.length <= 200;
class Erro extends Error { constructor(public status: number, msg: string, public mais: Record<string, unknown> = {}) { super(msg); } }
const certo = <T>(r: { data: T; error: unknown }) => { if (r.error) { console.error(r.error); throw new Erro(500, 'O banco não respondeu.'); } return r.data; };
async function abrirSessao() { const f = b64(crypto.getRandomValues(new Uint8Array(32))).replace(/[+/=]/g, (c) => ({ '+': '-', '/': '_', '=': '' }[c]!)); certo(await db.from('campanha_sessoes').insert({ ficha: await sha(f), expira: new Date(Date.now() + DIAS * 864e5).toISOString() })); await db.from('campanha_sessoes').delete().lt('expira', new Date().toISOString()); return f; }
async function conferir(senha: unknown, origem: string) {
  const desde = new Date(Date.now() - 15 * 6e4).toISOString(), o = await sha('campanha:' + origem);
  const a = await db.from('campanha_tentativas').select('id', { count: 'exact', head: true }).eq('origem', o).gt('quando', desde), t = await db.from('campanha_tentativas').select('id', { count: 'exact', head: true }).gt('quando', desde);
  if ((a.count ?? 0) >= 8 || (t.count ?? 0) >= 60) throw new Erro(429, 'Muitas tentativas. Espere quinze minutos.');
  const m = certo(await db.from('campanha_mestre').select('*').maybeSingle()) as { sal: string; hash: string; voltas: number } | null; if (!m) throw new Erro(409, 'A senha do Mestre ainda não foi criada.');
  if (typeof senha !== 'string' || senha.length > 200 || !iguais(await derivar(senha, de64(m.sal), m.voltas), de64(m.hash))) { await db.from('campanha_tentativas').insert({ origem: o }); await db.from('campanha_tentativas').delete().lt('quando', new Date(Date.now() - 864e5).toISOString()); throw new Erro(401, 'Senha errada.'); }
}
async function exigir(req: Request) { const f = req.headers.get('x-sessao'); if (!f || f.length > 100) throw new Erro(401, 'Entre com a senha do Mestre.'); const h = await sha(f), s = certo(await db.from('campanha_sessoes').select('expira,uso').eq('ficha', h).maybeSingle()) as { expira: string; uso: string } | null; if (!s || new Date(s.expira) < new Date()) throw new Erro(401, 'Entre de novo com a senha do Mestre.');
  if (Date.now() - +new Date(s.uso) > 864e5) await db.from('campanha_sessoes').update({ uso: new Date().toISOString(), expira: new Date(Date.now() + DIAS * 864e5).toISOString() }).eq('ficha', h); return h; }
const idBom = (i: unknown): i is string => typeof i === 'string' && /^[\w-]{4,64}$/.test(i);

// deno-lint-ignore no-explicit-any
const ACOES: Record<string, (c: any, req: Request, origem: string) => Promise<unknown>> = {
  estado: async () => ({ temSenha: !!certo(await db.from('campanha_mestre').select('id').maybeSingle()) }),
  criar: async (c) => { if (!valida(c.senha)) throw new Erro(400, 'A senha precisa de pelo menos 6 letras.'); const r = await db.from('campanha_mestre').insert({ id: 1, ...(await cofre(c.senha)) }); if (r.error) throw new Erro(409, 'A senha do Mestre já existe.'); return { sessao: await abrirSessao() }; },
  entrar: async (c, _r, o) => { await conferir(c.senha, o); return { sessao: await abrirSessao() }; },
  mudarSenha: async (c, req, o) => { await exigir(req); await conferir(c.senha, o); if (!valida(c.nova)) throw new Erro(400, 'A senha nova precisa de pelo menos 6 letras.'); certo(await db.from('campanha_mestre').update({ ...(await cofre(c.nova)), mudado: new Date().toISOString() }).eq('id', 1)); certo(await db.from('campanha_sessoes').delete().neq('ficha', '')); return { sessao: await abrirSessao() }; },
  sair: async (_c, req) => { const h = await exigir(req); certo(await db.from('campanha_sessoes').delete().eq('ficha', h)); return {}; },
  ler: async (c, req) => { await exigir(req); const m = certo(await db.from('campanha_mundo').select('rev').eq('id', MUNDO).maybeSingle()) as { rev: number } | null; if (!m) return { rev: 0 }; if (c.rev === m.rev) return { rev: m.rev, igual: true }; return certo(await db.from('campanha_mundo').select('rev,doc,atualizado').eq('id', MUNDO).single()); },
  salvar: async (c, req) => { await exigir(req); const d = c.doc; if (!d || typeof d !== 'object' || !Array.isArray(d.lugares) || !Array.isArray(d.dominios) || !Array.isArray(d.rotas)) throw new Erro(400, 'Isso não é uma campanha.'); const r = (certo(await db.rpc('campanha_gravar', { p_id: MUNDO, p_rev: Number(c.rev) || 0, p_doc: d })) as { ok: boolean; rev: number }[])[0]; if (!r.ok) throw new Erro(409, 'Outro aparelho gravou antes.', { rev: r.rev }); return { rev: r.rev }; },
  versoes: async (_c, req) => { await exigir(req); return { versoes: certo(await db.from('campanha_versoes').select('id,rev,criada').eq('mundo', MUNDO).order('criada', { ascending: false }).limit(60)) }; },
  versao: async (c, req) => { await exigir(req); return certo(await db.from('campanha_versoes').select('id,rev,doc,criada').eq('mundo', MUNDO).eq('id', Number(c.id)).single()) as object; },
  subir: async (c, req) => { await exigir(req); if (!idBom(c.id) || !['imagem', 'audio'].includes(c.tipo) || typeof c.mime !== 'string') throw new Erro(400, 'Arquivo inválido.'); const caminho = `${c.tipo}/${c.id}`; const r = await db.storage.from(BALDE).createSignedUploadUrl(caminho, { upsert: true }); if (r.error) throw new Erro(500, 'Não consegui preparar o envio.'); certo(await db.from('campanha_arquivos').upsert({ id: c.id, tipo: c.tipo, nome: String(c.nome ?? '').slice(0, 200), mime: c.mime.slice(0, 80), bytes: Number(c.bytes) || 0, caminho })); return { url: r.data.signedUrl }; },
  links: async (c, req) => { await exigir(req); const ids = (Array.isArray(c.ids) ? c.ids : []).filter(idBom).slice(0, 200); if (!ids.length) return { links: {} }; const a = certo(await db.from('campanha_arquivos').select('id,caminho,mime,nome,tipo').in('id', ids)) as { id: string; caminho: string; mime: string; nome: string; tipo: string }[]; if (!a.length) return { links: {} }; const s = await db.storage.from(BALDE).createSignedUrls(a.map((x) => x.caminho), 43200); if (s.error) throw new Erro(500, 'Não consegui abrir os arquivos.'); return { links: Object.fromEntries(a.map((x, i) => [x.id, { url: s.data[i].signedUrl, mime: x.mime, nome: x.nome, tipo: x.tipo }])) }; },
  apagar: async (c, req) => { await exigir(req); const ids = (Array.isArray(c.ids) ? c.ids : []).filter(idBom).slice(0, 200); if (!ids.length) return {}; const a = certo(await db.from('campanha_arquivos').select('id,caminho').in('id', ids)) as { id: string; caminho: string }[]; if (a.length) { await db.storage.from(BALDE).remove(a.map((x) => x.caminho)); certo(await db.from('campanha_arquivos').delete().in('id', a.map((x) => x.id))); } return { apagados: a.length }; },
};

Deno.serve(async (req) => {
  const casa = req.headers.get('origin') ?? '', cors: Record<string, string> = CASAS.some((r) => r.test(casa)) ? { 'Access-Control-Allow-Origin': casa, 'Access-Control-Allow-Headers': 'content-type,x-sessao', 'Access-Control-Allow-Methods': 'POST,OPTIONS', 'Access-Control-Max-Age': '86400', Vary: 'Origin' } : {};
  const manda = (s: number, o: unknown) => new Response(JSON.stringify(o), { status: s, headers: { ...cors, 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
  try {
    if (req.method !== 'POST') throw new Erro(405, 'Só aceito POST.');
    const t = await req.text(); if (t.length > LIMITE) throw new Erro(413, 'A campanha ficou grande demais para uma gravação só.');
    let c; try { c = JSON.parse(t || '{}'); } catch { throw new Erro(400, 'Pedido malformado.'); }
    const f = Object.hasOwn(ACOES, c.acao) ? ACOES[c.acao] : null; if (!f) throw new Erro(400, 'Ação desconhecida.');
    const origem = (req.headers.get('x-forwarded-for') ?? 'sem-ip').split(',')[0].trim();
    return manda(200, await f(c, req, origem));
  } catch (e) { if (e instanceof Erro) return manda(e.status, { erro: e.message, ...e.mais }); console.error(e); return manda(500, { erro: 'Algo falhou no banco.' }); }
});

