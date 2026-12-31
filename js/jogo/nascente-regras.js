// As regras próprias da masmorra "nascente", por cima das de regras.js. Nada aqui conta a história: nomes, falas, textos e imagens chegam cifrados quando a aventura abre (cripta.textos).
// Condições dos textos: "marca", "!marca", "marca=valor", "@coisa" (na mochila), "#pista", "%luta" (já feita), "~X" (está na sala X), "|" separa alternativas e "&" junta.
// Efeitos: "marca", "marca=valor", "item:coisa", "tira:coisa", "pista:id", "nota:chave", "porta:id", "luta:id", "leva", "gasta:recurso", "quadros:chave".
import { Jogo, HEROI, MORTOS } from './regras.js';
import { BICHOS } from './corpos.js';
import { NV, cor } from './massa.js';
const SALAS = 'ABCDEFGHIJ', dist = (a, b) => Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y));
export const SALA = Object.fromEntries([...SALAS].map((s, i) => [s, i + 1]));
// dois bandos com o corpo do enxame de morcegos, em outra cor
const tinge = (de, c, k = 1.5) => ({ ...de, faz: () => { const m = de.faz(), [r, g, b] = cor(c); for (let i = 0; i < m.V.length; i += NV) { const l = (m.V[i + 6] + m.V[i + 7] + m.V[i + 8]) / 3 * k; m.V[i + 6] = r * l; m.V[i + 7] = g * l; m.V[i + 8] = b * l; } return m; } });
BICHOS.na_traca = tinge(BICHOS.morcegos, '#b9c7a2', 1.9); BICHOS.na_enxame = tinge(BICHOS.morcegos, '#e2a531', 2.2);
Object.assign(MORTOS, {
  na_traca: { nome: '', ca: 12, pv: 13, desl: 6, ini: 2, voa: 1, salva: { for: -3, des: 2, con: 0, sab: 0 }, moral: { cd: 10, ferido: .5, sozinho: 1 }, golpes: [{ nome: 'mordidas', ataque: 4, dano: [2, 4, 0] }], diz: '' },
  na_enxame: { nome: '', ca: 13, pv: 62, desl: 6, ini: 3, voa: 1, chefe: true, salva: { for: -4, des: 3, con: 0, sab: 0 }, resiste: { perfurante: .5, cortante: .5 }, golpes: [{ nome: 'ferroadas', ataque: 6, dano: [3, 6, 0] }, { nome: 'ferroadas', ataque: 6, dano: [2, 6, 0] }], diz: '' } });
export class JogoNascente extends Jogo {
  constructor(o) { const real = o.mostra || (async () => {}); super({ ...o, mostra: e => this.passar(e, real) }); }
  get T() { return this.cripta.textos; } get ui() { return this.cripta.ui; } get f() { return this.a.f; }
  novo() { super.novo(); this.a = { f: {}, itens: [], salas: ['A'], lutas: {}, quedas: [], notas: [], visitas: {}, aqui: SALA.A, inicio: new Date().toISOString() }; this.a.h0 = { pv: this.h.pv, ...HEROI.recursos }; this.arruma(); }
  arruma() { this.achados = this.a.itens.map(k => 'na_' + k); }
  guardar() { super.guardar(); const m = JSON.parse(this.marco); m.a = this.a; this.marco = JSON.stringify(m); }
  async voltar() { const q = this.a.quedas; await super.voltar(); this.a = structuredClone(this.a); this.a.quedas = q; this.arruma(); }
  tem_(k) { return this.a.itens.includes(k); }
  ganha(k) { if (!this.tem_(k)) this.a.itens.push(k); this.arruma(); }
  perde(k) { this.a.itens = this.a.itens.filter(i => i !== k); this.arruma(); }
  sala() { const r = this.regiao(this.heroi.x, this.heroi.y); return SALAS[r - 1] || null; }
  nota_(k) { const t = this.T.notas[k]; return t ? this.diz(t) : null; }
  /* ---------- tudo o que acontece passa por aqui antes de ir para a tela ---------- */
  async passar(e, real) {
    if (e.t === 'nota' && e.som === 'tranca') { const p = this.portas.filter(p => !p.aberta && p.trancada).sort((a, b) => dist(a, this.h) - dist(b, this.h))[0]; if (p?.id === 'escada' && this.tem_('chaveEscada')) { await real({ t: 'nota', som: 'chave', texto: this.T.notas.escadaAbre }); return this.abrirPorta(p); } e = { ...e, texto: this.T.trancas[p?.id] || e.texto }; }
    if (e.t === 'cai' && e.quem?.heroi) this.a.quedas.push(this.luta || '');
    const r = await real(e); if (e.t === 'pista' && e.nova && e.pista.faz) await this.aplica(e.pista.faz); return r; }
  // os quadros que valem agora, com as opções no último
  qs(Q, ops) { const L = Q.filter(q => !q.se || this.vale(q.se)); if (L.length) L[L.length - 1] = { ...L.at(-1), opcoes: (L.at(-1).opcoes || ops || []).filter(o => this.vale(o.se)) }; return L; }
  /* ---------- o que os textos pedem ---------- */
  vale(c) { if (!c) return true; return c.split('|').some(o => o.split('&').every(k => { k = k.trim(); const n = k[0] === '!'; if (n) k = k.slice(1); let r; if (k[0] === '@') r = this.tem_(k.slice(1)); else if (k[0] === '#') r = this.pistas.includes(k.slice(1)); else if (k[0] === '%') r = this.feitas.has(k.slice(1)); else if (k[0] === '~') r = this.sala() === k[1]; else if (k[0] === '$') r = (this.h[k.slice(1)] || 0) > 0; else if (k.includes('=')) { const [a, b] = k.split('='); r = String(this.f[a] ?? '') === b; } else r = !!this.f[k]; return n ? !r : r; })); }
  async aplica(L) { for (const e of [].concat(L || [])) { const [k, ...r] = e.split(':'), v = r.join(':');
    if (k === 'item') { this.ganha(v); await this.ui.ganhou(v); }
    else if (k === 'tira') this.perde(v);
    else if (k === 'pista') { if (!this.pistas.includes(v)) { this.pistas.push(v); await this.mostra({ t: 'nota', texto: this.T.notas.anotou }); } }
    else if (k === 'nota') await this.nota_(v);
    else if (k === 'porta') { const p = this.portas.find(p => p.id === v); if (p && !p.aberta) { p.trancada = false; await this.abrirPorta(p); } }
    else if (k === 'luta') { this.ocupado = false; this.lutaPedida = v; }
    else if (k === 'gasta') this.h[v] = Math.max(0, (this.h[v] || 0) - 1);
    else if (k === 'quadros') await this.ui.contar(this.T.quadros[v]);
    else if (k === 'leva') this.levaFerido = 1;
    else if (k === 'some') { const q = this.pessoa(v); if (q && !q.some) { q.some = true; q.grupo = false; await this.mostra({ t: 'some', quem: q }); } }
    else { const [a, b] = e.split('='); this.f[a] = b ?? '1'; } } }
  // depois que uma conversa fecha, o que ela pediu acontece
  async fimDaConversa(n) { await super.fimDaConversa(n); if (this.levaFerido) { this.levaFerido = 0; this.f.ferido = 'carregado'; for (const id of ['p8', 'p6']) { const q = this.pessoa(id); if (q && !q.some) { q.some = true; q.grupo = false; q.papel = 'neutro'; await this.mostra({ t: 'some', quem: q }); } } await this.nota_('levou'); this.guardar(); }
    if (n.id === 'p6' && this.f.ferido === 'aliado' && n.papel !== 'aliado') { n.pose = null; await this.mostra({ t: 'surge', quem: n }); await this.virar('p6', 'aliado'); } if (n.id === 'p6' && !this.f.panela && this.modo === 'explora') { this.f.panela = '1'; await this.nota_('panelas'); }
    if (n.id === 'p11' && !this.f.turba && (this.f.vik || this.tem_('chave')) && this.modo === 'explora') return this.meiaNoite();
    const L = this.lutaPedida; if (L) { this.lutaPedida = null; if (!this.feitas.has(L)) await this.comecarLuta(L); } }
  /* ---------- andar ---------- */
  // tocar numa porta trancada leva até ela pelo lado de cá, nunca pela volta do morro
  async andar(x, y) { if (this.modo !== 'explora') return super.andar(x, y); const r = this.regiao(this.h.x, this.h.y), P = this.portas.find(p => !p.aberta && p.trancada && (p.x === x && p.y === y || p.x + p.dx === x && p.y + p.dy === y));
    if (!P) return super.andar(x, y); const dentro = this.regiao(P.x, P.y) === r, lado = dentro ? [P.x, P.y] : [P.x + P.dx, P.y + P.dy]; if (!dentro && this.regiao(...lado) !== r) return super.andar(x, y);
    if (this.h.x !== lado[0] || this.h.y !== lado[1]) await super.andar(...lado); if (this.modo !== 'explora' || this.h.x !== lado[0] || this.h.y !== lado[1]) return;
    if (P.id === 'escada' && this.tem_('chaveEscada')) { await this.mostra({ t: 'nota', som: 'chave', texto: this.T.notas.escadaAbre }); P.trancada = false; return this.abrirPorta(P); }
    return this.mostra({ t: 'nota', som: 'tranca', texto: this.T.trancas[P.id] || '' }); }
  async chegou() { const h = this.h, r = this.regiao(h.x, h.y), S = SALAS[r - 1], soleira = this.mapa.passagens.some(d => d.x === h.x && d.y === h.y && d.sala === r), a = this.a;
    if (S && a.aqui !== r) { a.aqui = r; a.visitas[S] = (a.visitas[S] || 0) + 1; if (!a.salas.includes(S)) { a.salas.push(S); this.cripta.salvar?.(this); } }
    if (!S || soleira || this.modo !== 'explora') return super.chegou(); const f = this.f;
    if (S === 'E' && !f.viuFerido) { f.viuFerido = '1'; this.parar = true; this.guardar(); await this.conversar(this.pessoa('p6')); return true; }
    if (S === 'F' && !this.feitas.has('enxame') && f.enxame !== 'manso') { this.parar = true; if (this.tem_('lanterna') && this.tem_('salvia')) { f.enxame = 'manso'; this.perde('salvia'); await this.ui.contar(this.T.quadros.fumaca); this.guardar(); return true; } if (this.tem_('lanterna')) await this.nota_('semSalvia'); await this.comecarLuta('enxame'); return true; }
    if (S === 'J' && !f.turba && (f.vik || a.visitas.J >= 2 || this.tem_('chave')) && (this.pessoa('p11')?.ditas.length || a.visitas.J >= 3)) { this.parar = true; await this.meiaNoite(); return true; }
    return super.chegou(); }
  async comecarLuta(id, marco) { this.a.lutas[id] = { vezes: (this.a.lutas[id]?.vezes || 0) + 1, sala: SALAS[this.cripta.lutas[id].sala - 1] }; return super.comecarLuta(id, marco); }
  async venceu() { const luta = this.luta; if (!await super.venceu()) return false; const f = this.f; this.a.lutas[luta] = { ...this.a.lutas[luta], fim: 'venceu', pv: this.h.pv, rodadas: this.rodada };
    if (luta === 'cais') { f.cais = '1'; for (const id of ['p7', 'p8']) { const q = this.pessoa(id); if (q && q.papel !== 'aliado' && q.papel !== 'fugiu') f[id] = q.papel || 'caiu'; } await this.ui.contar(this.T.quadros.carta); this.ganha('carta'); this.ganha('chaveEscada'); if (!this.pistas.includes('carta')) this.pistas.push('carta'); await this.nota_('carta'); }
    if (luta === 'turba') { f.segurou = 'luta'; this.guardar(); await this.final('fechada'); return true; }
    if (luta === 'enxame') { f.enxame = 'luta'; await this.nota_('enxameCai'); } if (luta === 'tracas') await this.nota_('tracasCaem');
    this.guardar(); return true; }
  /* ---------- a meia-noite ---------- */
  async meiaNoite() { const f = this.f, T = this.T.turba; f.turba = '1'; this.guardar();
    for (const id of ['p5', 'p12', 'p13']) { const n = this.pessoa(id), [x, y] = T.onde[id]; if (!n) continue; const v = this.vaga(x, y) || [x, y]; Object.assign(n, { x: v[0], y: v[1], some: false }); await this.mostra({ t: 'surge', quem: n }); }
    let o = await this.ui.contar(this.qs(T.chega, T.escolhas));
    for (let n = 0; n < 12 && o; n++) { if (o.faz) await this.aplica(o.faz);
      if (o.vai === 'teste') { const ok = await this.testar(null, { pericia: o.teste.pericia, cd: o.teste.cd, vantagem: o.teste.vantagem && this.vale(o.teste.vantagem) ? o.teste.porque : 0 }); const R = this.ultimoTeste; if (R) await this.diz(`${R.acao}: ${R.total} contra ${R.contra[1]}. ${ok ? 'Passou.' : 'Não passou.'}`); o = { ...o, vai: ok ? o.teste.certo : o.teste.errado }; }
      if (o.vai === 'luta') { this.ocupado = false; return this.comecarLuta('turba'); }
      if (o.vai?.startsWith('fim:')) return this.final(o.vai.slice(4));
      const q = T.nos[o.vai]; if (!q) break; o = await this.ui.contar(this.qs(q, T.escolhas)); } }
  // o fim: a verdade sobre a comporta, se ainda não foi dita, e o desfecho
  async final(fim) { const f = this.f, T = this.T.turba; f.fim = fim; if (fim !== 'fogo' && !f.verdade) { const o = await this.ui.contar(this.qs(T.verdade)); if (o?.faz) await this.aplica(o.faz); }
    this.a.fim = fim; this.modo = 'fim'; this.guardar(); await this.mostra({ t: 'fim', venceu: true }); }
  // uma linha por coisa que mudou, a mais forte primeiro
  epilogo() { return (this.T.epilogo || []).map(L => L.find(([c]) => this.vale(c))?.[1]).filter(Boolean).slice(0, 3); } }
