// Elos: enxerga tudo da campanha como coisas que se ligam (lugares, reinos, NPCs, músicas, notas, quadros) e sabe quem cita quem.
import * as D from './dados.js';
import { NOMES } from './nomes.js';
import { LUGARES, DOMINIOS, ROTAS, TERRAS } from './tipos.js';
import { semAcento, dentro, centro } from './util.js';
// tipo: [singular, plural, ícone, cor]
export const TIPOS = { lugar: ['Lugar', 'Lugares', 'ponto', '#a23a14'], dominio: ['Domínio', 'Domínios', 'area', '#5f4a8f'], rota: ['Rota', 'Rotas', 'rota', '#96742b'], terra: ['Uso da terra', 'Usos da terra', 'terra', '#7d8a3a'], npc: ['NPC', 'NPCs', 'pessoa', '#3b7568'], personagem: ['Personagem', 'Personagens', 'espada', '#2f6192'], local: ['Local', 'Locais', 'porta', '#bd7a2c'], nota: ['Nota', 'Notas', 'pena', '#6d5138'], musica: ['Música', 'Músicas', 'nota', '#97456f'], quadro: ['Quadro', 'Quadros', 'quadro', '#3d3a36'], natureza: ['Natureza', 'Natureza', 'relevo', '#647a3a'], mundo: ['Mundo', 'Mundo', 'livro', '#38200f'] };
const BASE = [['resumo', 'Em uma frase'], ['notas', 'Notas'], ['governo', 'Governo'], ['povo', 'Povo'], ['segredos', 'Segredos']];
const CAMPOS = { lugar: BASE, dominio: BASE, terra: [['resumo', 'Em uma frase'], ['notas', 'Notas']], rota: [['notas', 'Notas']], mundo: [['notas', 'Notas'], ['segredos', 'Segredos']], npc: [['papel', 'Papel'], ['povo', 'Povo e classe'], ['jeito', 'Aparência e jeito'], ['quer', 'O que quer'], ['segredo', 'Segredo'], ['notas', 'Notas']], personagem: [['papel', 'Povo e classe'], ['resumo', 'Em uma frase'], ['jeito', 'Aparência e jeito'], ['quer', 'O que quer'], ['notas', 'História'], ['segredos', 'Segredos']], local: [['texto', 'Descrição']], nota: [['notas', 'Nota']], musica: [['notas', 'Notas']] };
const PRIORIDADE = ['lugar', 'dominio', 'personagem', 'npc', 'nota', 'local', 'rota', 'terra', 'quadro', 'musica', 'natureza', 'mundo'];
export const norma = s => semAcento(s).replace(/\s+/g, ' ').trim();
export const ELO = /\[\[([^\[\]|\n]+)(?:\|([^\[\]\n]+))?\]\]/g;
const limpo = s => (s || '').replace(/[\[\]|\n]+/g, ' ').replace(/\s+/g, ' ').trim();
export const chaveFaixa = f => 'musica:' + (f.yt ? 'yt-' + f.yt : 'arq-' + f.arq);

let cache = null, vez = -1;
export function indice() {
  if (cache && vez === D.edicao) return cache; vez = D.edicao; const m = D.mundo, N = new Map(), nomes = new Map(), E = [], V = new Map();
  const por = (tipo, id, nome, o, mais = {}) => { const chave = `${tipo}:${id}`; if (N.has(chave)) return N.get(chave); const n = { chave, tipo, id, nome: limpo(nome) || `${TIPOS[tipo][0]} sem nome`, anonimo: !limpo(nome), o, textos: [], ...mais }; for (const [k, r] of CAMPOS[tipo] || []) if (o?.[k]) n.textos.push({ o, k, r }); for (const g of o?.ganchos || []) if (g.texto) n.textos.push({ o: g, k: 'texto', r: 'Gancho' }); if (o?.trilha?.clima) n.textos.push({ o: o.trilha, k: 'clima', r: 'Trilha' }); N.set(chave, n); return n; };
  const gente = (l, pai, chPai) => { for (const x of l.npcs || []) por('npc', x.id, x.nome, x, { pai: chPai, lista: l.npcs, sub: x.papel }); for (const x of l.locais || []) por('local', x.id, x.nome, x, { pai: chPai, lista: l.locais }); };
  for (const o of m.lugares) { const n = por('lugar', o.id, o.nome, o, { lista: m.lugares, sub: LUGARES[o.tipo]?.[0], p: o.p }); gente(o, o, n.chave); }
  for (const o of m.dominios) { const n = por('dominio', o.id, o.nome, o, { lista: m.dominios, sub: DOMINIOS[o.tipo]?.nome }); gente(o, o, n.chave); }
  for (const o of m.rotas) por('rota', o.id, o.nome, o, { lista: m.rotas, sub: ROTAS[o.tipo] });
  for (const o of m.terras) por('terra', o.id, o.nome || TERRAS[o.tipo]?.[0], o, { lista: m.terras, sub: TERRAS[o.tipo]?.[0] });
  gente(m, m, 'mundo:mundo'); for (const o of m.fichas) por(o.tipo, o.id, o.nome, o, { lista: m.fichas, sub: o.papel });
  for (const q of m.quadros) { const n = por('quadro', q.id, q.nome, q, { lista: m.quadros }); for (const c of q.cartas) if (c.tipo === 'texto' && c.texto) n.textos.push({ o: c, k: 'texto', r: 'Carta' }); }
  if (m.notas || m.segredos || m.npcs?.length || m.ganchos?.length || m.trilha) por('mundo', 'mundo', m.titulo, m);
  const faixa = (f, dono, modo) => { const ch = chaveFaixa(f), id = ch.slice(7), n = por('musica', id, f.nome, m.musicas[id], { faixa: f, donos: [] }); if (dono) n.donos.push({ chave: dono.chave, modo, f }); return n; };
  for (const n of [...N.values()]) for (const k of ['calma', 'combate']) for (const f of n.o?.trilha?.[k] || []) faixa(f, n, k); for (const f of m.acervo) faixa(f);
  for (const n of NOMES) { const x = m.nomes[n[0]]; if (!x?.oculto) por('natureza', n[0], (x?.texto || n[1]).replace(/\n/g, ' '), null, { p: [n[3], n[4]], nat: n, sub: { mar: 'Mar', ilha: 'Ilha', serra: 'Montanhas', campo: 'Planície', rio: 'Rio', lago: 'Lago', vulcao: 'Vulcão', peninsula: 'Península', mata: 'Floresta', terra: 'Terra distante' }[n[2]] }); }
  for (const n of N.values()) if (!n.anonimo) { const k = norma(n.nome); (nomes.get(k) || nomes.set(k, []).get(k)).push(n.chave); } for (const l of nomes.values()) if (l.length > 1) l.sort((a, b) => PRIORIDADE.indexOf(N.get(a).tipo) - PRIORIDADE.indexOf(N.get(b).tipo));
  const I = cache = { N, nomes, E, V }, visto = new Set(), liga = (a, b, tipo, mais = {}) => { if (a === b || !N.has(a) || !N.has(b)) return; const k = `${a}>${b}>${tipo}>${mais.id || ''}`; if (visto.has(k)) return; visto.add(k); const e = { a, b, tipo, ...mais }; E.push(e); for (const c of [a, b]) (V.get(c) || V.set(c, []).get(c)).push(e); };
  for (const n of N.values()) { if (n.pai) liga(n.chave, n.pai, 'dentro'); if (n.donos) for (const d of n.donos) liga(n.chave, d.chave, 'som'); if (n.tipo === 'lugar') for (const d of m.dominios) if (d.pts.length > 2 && dentro(n.p, d.pts)) liga(n.chave, 'dominio:' + d.id, 'dentro'); if (n.tipo === 'terra') { const c = centro(n.o.pts), dom = m.dominios.find(d => d.pts.length > 2 && dentro(c, d.pts)); if (dom) liga(n.chave, 'dominio:' + dom.id, 'dentro'); let v = null, dv = .22; for (const l of m.lugares) { const k = dentro(l.p, n.o.pts) ? 0 : Math.min(...n.o.pts.map(p => Math.hypot((p[0] - l.p[0]) * .82, p[1] - l.p[1]))); if (k < dv) { dv = k; v = l; } } if (v) liga(n.chave, 'lugar:' + v.id, 'dentro'); } if (n.tipo === 'rota') for (const l of m.lugares) if (n.o.pts.some(p => Math.hypot((p[0] - l.p[0]) * .82, p[1] - l.p[1]) < .045)) liga(n.chave, 'lugar:' + l.id, 'passa');
    for (const t of n.textos) for (const r of t.o[t.k].matchAll(ELO)) { const b = achar(r[1], n.chave, I); if (b) liga(n.chave, b, 'cita', { de: t }); } }
  for (const l of m.ligacoes) liga(l.a, l.b, 'laco', { id: l.id, nome: l.nome, l });
  for (const q of m.quadros) { const C = new Map(q.cartas.filter(c => c.tipo === 'no').map(c => [c.id, c.ref])); for (const r of C.values()) liga('quadro:' + q.id, r, 'tem'); for (const s of q.setas) { const a = C.get(s.de), b = C.get(s.para); if (a && b) liga(a, b, 'seta', { id: s.id, nome: s.nome, q: q.id }); } }
  return I;
}
export const no = ch => indice().N.get(ch);
// acha a coisa pelo nome escrito entre colchetes. “Nome @ Lugar” separa dois nomes iguais
export function achar(ref, de, I = indice()) { const [n, p] = ref.split(/\s+@\s+/), l = I.nomes.get(norma(n)); if (!l) return null; if (p) { const q = l.find(k => { const x = I.N.get(k).pai; return x && norma(I.N.get(x)?.nome) === norma(p); }); if (q) return q; } if (l.length > 1 && de) { const d = I.N.get(de), perto = l.find(k => k !== de && I.N.get(k).pai && (I.N.get(k).pai === de || I.N.get(k).pai === d?.pai)); if (perto) return perto; } return l.find(k => k !== de) || l[0]; }
// como escrever o nome para não haver dúvida
export function escreve(ch) { const I = indice(), n = I.N.get(ch), l = I.nomes.get(norma(n.nome)) || []; return l.length > 1 && l[0] !== ch && n.pai && I.N.get(n.pai) ? `${n.nome} @ ${I.N.get(n.pai).nome}` : n.nome; }
export const parte = n => [n.sub || TIPOS[n.tipo][0], n.pai && no(n.pai)?.nome].filter(Boolean).join(', ');
export function sugerir(q, { max = 8, tipos, fora } = {}) { const t = norma(q), L = []; for (const n of indice().N.values()) { if (n.anonimo || n.chave === fora || tipos && !tipos.has(n.tipo)) continue; const s = norma(n.nome); let p = t ? s === t ? 100 : s.startsWith(t) ? 70 : new RegExp(`(^|[^a-z0-9])${t.replace(/[^\w ]/g, '\\$&')}`).test(s) ? 50 : s.includes(t) ? 25 : -1 : 10; if (p < 0) continue; p -= PRIORIDADE.indexOf(n.tipo) * (t ? 1.2 : 2) + s.length * .02; const r = recentes.indexOf(n.chave); if (r >= 0) p += 14 - r; L.push([p, n]); } return L.sort((a, b) => b[0] - a[0]).slice(0, max).map(x => x[1]); }
const recentes = []; export const lembrar = ch => { const i = recentes.indexOf(ch); if (i >= 0) recentes.splice(i, 1); recentes.unshift(ch); recentes.length = Math.min(12, recentes.length); };

/* ---------- vizinhança ---------- */
const VERBO = { dentro: { npc: ['mora em', 'mora aqui'], local: ['fica em', 'fica aqui'], lugar: ['faz parte de', 'faz parte daqui'] }, som: ['toca em', 'toca aqui'], passa: ['passa por', 'passa aqui'], cita: ['cita', 'cita isto'], tem: ['mostra', 'está no quadro'] };
export function verbo(e, de) { const i = e.a === de ? 0 : 1; if (e.tipo === 'laco' || e.tipo === 'seta') return e.nome || 'ligado a'; const v = e.tipo === 'dentro' ? VERBO.dentro[indice().N.get(e.a).tipo] || VERBO.dentro.lugar : VERBO[e.tipo]; return v[i]; }
export const vizinhos = ch => (indice().V.get(ch) || []).map(e => ({ e, n: no(e.a === ch ? e.b : e.a), sai: e.a === ch }));
export function emVolta(ch, passos) { const S = new Map([[ch, 0]]); let l = [ch]; for (let i = 1; i <= passos; i++) { const p = []; for (const c of l) for (const { n } of vizinhos(c)) if (n && !S.has(n.chave)) { S.set(n.chave, i); p.push(n.chave); } l = p; } return S; }
export function recorte(t, i, tam, f = 46) { const a = Math.max(0, i - f), b = Math.min(t.length, i + tam + f); return [(a ? '…' : '') + t.slice(a, i).replace(/\[\[|\]\]/g, ''), t.slice(i, i + tam).replace(/\[\[|\]\]/g, ''), t.slice(i + tam, b).replace(/\[\[|\]\]/g, '') + (b < t.length ? '…' : '')].map(x => x.replace(/\s+/g, ' ')); }
const letra = '\\p{L}\\p{N}', fuga = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
// lugares onde o nome aparece escrito, mas sem ligação
export function mencoes(ch) { const n = no(ch); if (!n || n.anonimo || n.nome.length < 4) return []; const re = new RegExp(`(?<![${letra}])${fuga(n.nome)}(?![${letra}])`, 'giu'), L = []; for (const x of indice().N.values()) { if (x.chave === ch) continue; for (const t of x.textos) { const s = t.o[t.k], cego = s.replace(ELO, a => '\u0001'.repeat(a.length)); for (const r of cego.matchAll(re)) L.push({ n: x, t, i: r.index, tam: r[0].length }); } } return L; }
export function ligarMencao({ t, i, tam }, ch) { const s = t.o[t.k], como = s.slice(i, i + tam), nome = escreve(ch); t.o[t.k] = s.slice(0, i) + (como === nome ? `[[${nome}]]` : `[[${nome}|${como}]]`) + s.slice(i + tam); }
// quando algo muda de nome, os colchetes de todo o caderno acompanham
export function renomear(antigo, novo) { antigo = limpo(antigo); novo = limpo(novo); if (!antigo || !novo || antigo === novo) return 0; const I = indice(); if (I.nomes.get(norma(antigo))?.length) return 0; let q = 0; const a = norma(antigo); for (const n of I.N.values()) for (const t of n.textos) { const s = t.o[t.k], r = s.replace(ELO, (x, ref, como) => { const p = ref.split(/\s+@\s+/); let m = false; if (norma(p[0]) === a) { p[0] = novo; m = true; } if (p[1] && norma(p[1]) === a) { p[1] = novo; m = true; } return m ? (q++, `[[${p.join(' @ ')}${como ? '|' + como : ''}]]`) : x; }); if (r !== s) t.o[t.k] = r; } return q; }
export const criarLaco = (a, b, nome = '') => { const l = { id: D.novoId(), a, b, nome }; D.mundo.ligacoes.push(l); D.salvar(); return l; };
