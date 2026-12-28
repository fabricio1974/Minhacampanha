// O lado de D&D 5.5 do site: carrega o bestiário quando precisa, sabe o que ronda em cada ponto do mapa e sorteia encontros.
import * as D from './dados.js';
import { base, tarefa, altitudeEm } from './oficina.js';
import { BIOMAS } from './tipos.js';
import { dentro, semAcento } from './util.js';

/* ---------- dados do SRD 5.2, lidos uma vez só ---------- */
let pronto = null; const M = new Map(); let SRD = [], G = null;
export const carregar = () => pronto ||= Promise.all(['monstros', 'magias'].map(n => fetch(`${base}data/dnd/${n}.json`).then(r => { if (!r.ok) throw new Error('O bestiário não abriu.'); return r.json(); }))).then(([m, g]) => { SRD = m; G = g; for (const x of m) M.set(x.id, x); }).catch(e => { pronto = null; throw e; });
export const magias = () => G, temDados = () => !!G;
// os monstros criados na campanha vêm antes dos do livro
export const lista = () => [...(D.mundo.monstros || []), ...SRD];
export const monstro = id => (D.mundo.monstros || []).find(m => m.id === id) || M.get(id);
// imagens e notas que o Mestre põe num monstro do livro moram na campanha, à parte
export const anexo = (m, cria) => m.meu ? m : (D.mundo.feras ||= {})[m.id] || (cria ? D.mundo.feras[m.id] = {} : {});
export const imagens = m => anexo(m).imgs || [];

export const XP = { 0: 10, .125: 25, .25: 50, .5: 100, 1: 200, 2: 450, 3: 700, 4: 1100, 5: 1800, 6: 2300, 7: 2900, 8: 3900, 9: 5000, 10: 5900, 11: 7200, 12: 8400, 13: 10000, 14: 11500, 15: 13000, 16: 15000, 17: 18000, 18: 20000, 19: 22000, 20: 25000, 21: 33000, 22: 41000, 23: 50000, 24: 62000, 25: 75000, 26: 90000, 27: 105000, 28: 120000, 29: 135000, 30: 155000 };
export const NDS = Object.keys(XP).map(Number).sort((a, b) => a - b);
export const nd = v => v === .125 ? '1/8' : v === .25 ? '1/4' : v === .5 ? '1/2' : String(v);
export const TIPOS_M = { Aberração: 'aberracao', Celestial: 'celestial', Constructo: 'constructo', Dragão: 'dragao', Elemental: 'elemental', Feérico: 'feerico', Fera: 'fera', Gigante: 'gigante', Gosma: 'gosma', Humanoide: 'humanoide', Ínfero: 'infero', Monstruosidade: 'monstruosidade', 'Morto-vivo': 'morto', Planta: 'planta' };
export const HABITATS = { f: 'Floresta', m: 'Montanha', p: 'Planície', s: 'Pântano', c: 'Costa', w: 'Mar', u: 'Cidade', r: 'Monólitos', b: 'Subterrâneo', g: 'Gelo', h: 'Fogo', a: 'Deserto', e: 'Feérico', d: 'Terra morta', n: 'Gigantes', v: 'Ilhas no ar', k: 'Cristal', o: 'Cogumelos' };
const DO_BIOMA = { feerico: 'e', gigantes: 'n', fogo: 'h', gelo: 'g', flutuante: 'v', pico: 'm', cristal: 'k', sombra: 'd', areia: 'a', fungos: 'o' }, DO_LUGAR = { ruina: 'r', masmorra: 'b', covil: 'b', cemiterio: 'd', cratera: 'r', batalha: 'd' }, POVOADO = new Set(['capital', 'cidade', 'vila', 'porto', 'fortaleza', 'mansao', 'templo']);

/* ---------- distância e direção ---------- */
const R = 6371, rad = Math.PI / 180;
export const km = ([a, b], [c, d]) => { const p = Math.sin((d - b) * rad / 2) ** 2 + Math.cos(b * rad) * Math.cos(d * rad) * Math.sin((c - a) * rad / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(p)); };
export const rumo = ([a, b], [c, d]) => { const t = Math.atan2((c - a) * Math.cos((b + d) / 2 * rad), d - b) / rad; return ['norte', 'nordeste', 'leste', 'sudeste', 'sul', 'sudoeste', 'oeste', 'noroeste'][Math.round(((t + 360) % 360) / 45) % 8]; };

/* ---------- o que ronda num ponto: o bioma e o domínio marcados, os lugares em volta e o próprio terreno ---------- */
const sondas = new Map();
export async function terreno(p) { const k = p.map(v => v.toFixed(2)).join(); if (!sondas.has(k)) { sondas.set(k, tarefa({ modo: 'sonda', p }).then(r => r.v).catch(() => { sondas.delete(k); return null; })); if (sondas.size > 200) sondas.delete(sondas.keys().next().value); } return sondas.get(k); }
export async function habitats(p) {
  const H = new Map(), por = (c, peso, diz) => { const x = H.get(c); if (!x) H.set(c, { peso, diz }); else if (peso > x.peso) Object.assign(x, { peso, diz }); }, m = D.mundo, t = await terreno(p) || {}, alt = t.alt ?? await altitudeEm({ lng: p[0], lat: p[1] });
  for (const b of m.terras) if (b.tipo in BIOMAS && dentro(p, b.pts)) { por(DO_BIOMA[b.tipo], 4, b.nome || BIOMAS[b.tipo][0]); if (b.tipo === 'pico') por('g', 2, b.nome || BIOMAS.pico[0]); }
  for (const l of m.lugares) { const d = km(p, l.p); if (d > 12) continue; if (DO_LUGAR[l.tipo]) por(DO_LUGAR[l.tipo], 3, l.nome); else if (l.planta?.nivel === 'baixo' || l.planta?.baixo) por('b', 3, l.nome); if (POVOADO.has(l.tipo) && d < 5) por('u', 3, l.nome); }
  if (t.agua > .98) por('w', 4, 'Mar aberto'); else { const morro = t.inc > 3 && alt > 90 && alt < 1700 && !H.has('a') && !H.has('h'); if (t.agua > .12) por('c', 2.4, 'Perto do mar'); if (alt > 750 || t.inc > 14) por('m', 2.2 + Math.min(1.4, alt / 2000), `${Math.round(alt / 10) * 10} m de altitude`); if (alt > 2300) por('g', 2, 'Neve no alto'); if (t.mata > .3) por('f', 1.6 + t.mata * 1.6, 'Mata fechada'); else if (morro) por('f', 2.2, 'Encosta com mata'); if (t.brejo > .3) por('s', 2.4, 'Terra encharcada'); if (!H.size || t.mata < .45 && alt < 700 && t.inc < 5) por('p', 1.6, 'Campo aberto'); if (![...'fmspcw'].some(k => H.has(k))) por(alt > 500 || t.inc > 8 ? 'm' : 'p', .9, 'O terreno em volta'); }
  return H;
}
export const dominiosEm = p => D.mundo.dominios.filter(d => d.pts.length > 2 && dentro(p, d.pts));
export const biomasEm = p => D.mundo.terras.filter(t => t.tipo in BIOMAS && dentro(p, t.pts));
// quem foi fixado à mão pelo Mestre nos domínios, terras e lugares em volta
export const fixados = p => { const S = new Map(); for (const o of [...dominiosEm(p), ...D.mundo.terras.filter(t => dentro(p, t.pts)), ...D.mundo.lugares.filter(l => km(p, l.p) < 15)]) for (const id of o.feras || []) if (!S.has(id)) S.set(id, o.nome || 'Sem nome'); return S; };
export const combina = (m, H) => { let v = 0; for (const c of m.h || '') v = Math.max(v, H.get(c)?.peso || 0); return v; };
export async function rondam(p) { await carregar(); const [H, F] = [await habitats(p), fixados(p)]; return { H, F, L: lista().map(m => [m, F.has(m.id) ? 9 : combina(m, H)]).filter(x => x[1] > 0).sort((a, b) => b[1] - a[1] || a[0].nd - b[0].nd) }; }

/* ---------- busca ---------- */
export function filtrar({ q = '', tipo = '', de = 0, ate = 30, H = null, F = null, meus = false } = {}) { const t = semAcento(q.trim()); return lista().filter(m => (!tipo || m.t === tipo) && m.nd >= de && m.nd <= ate && (!meus || m.meu || anexo(m).imgs?.length) && (!H || F?.has(m.id) || combina(m, H) > 0) && (!t || semAcento(`${m.n} ${m.en || ''} ${m.t}`).includes(t))); }

/* ---------- encontros: o orçamento de XP por personagem do D&D 5.5 ---------- */
export const ORC = [null, [50, 75, 100], [100, 150, 200], [150, 225, 400], [250, 375, 500], [500, 750, 1100], [600, 1000, 1400], [750, 1300, 1700], [1000, 1700, 2100], [1300, 2000, 2600], [1600, 2300, 3100], [1900, 2900, 4100], [2200, 3700, 4700], [2600, 4200, 5400], [2900, 4900, 6200], [3300, 5400, 7800], [3800, 6100, 9800], [4500, 7200, 11700], [5000, 8700, 14200], [5500, 10700, 17200], [6400, 13200, 22000]];
export const DIFICULDADES = ['Baixa', 'Moderada', 'Alta'];
export const orcamento = (niveis, d) => niveis.reduce((s, n) => s + ORC[Math.max(1, Math.min(20, n))][d], 0);
// de volta: quão difícil é um tanto de XP para esse grupo
export const dureza = (xp, niveis) => { if (!niveis.length) return ''; const [a, b, c] = [0, 1, 2].map(d => orcamento(niveis, d)); return xp < a * .6 ? 'Trivial' : xp <= a ? 'Baixa' : xp <= b ? 'Moderada' : xp <= c ? 'Alta' : xp <= c * 1.5 ? 'Muito alta' : 'Mortal'; };
const sorte = (L, peso) => { let s = 0; for (const x of L) s += peso(x); let r = Math.random() * s; for (const x of L) if ((r -= peso(x)) <= 0) return x; return L.at(-1); };
export const rolar = (n, f) => { let s = 0; for (let i = 0; i < n; i++) s += 1 + Math.floor(Math.random() * f); return s; };
export const umDe = l => l[Math.floor(Math.random() * l.length)];
// quem anda com quem: gente com gente, mortos com mortos; bicho só com bicho da mesma família
const ADJ = new Set('gigante adulto adulta jovem anciao guerreiro capitao enxame filhote maior menor atroz grande pequeno chefe veterano'.split(' ')), raiz = m => new Set(semAcento(m.n).split(/[^a-z]+/).filter(w => w.length > 3 && !ADJ.has(w))), BICHO = new Set(['Fera', 'Monstruosidade', 'Planta', 'Gosma', 'Dragão', 'Aberração']), MISTO = { Ínfero: ['Humanoide'], Gigante: ['Fera'], Constructo: ['Humanoide'], 'Morto-vivo': [], Feérico: ['Fera'] };
export const combinam = (a, b) => { if (a.t === b.t && !BICHO.has(a.t)) return true; const r = raiz(a); if ([...raiz(b)].some(w => r.has(w))) return true; if (MISTO[a.t]?.includes(b.t)) return b.t !== 'Fera' || /lobo|urso|javali|corvo|gato|leão|tigre|alce/i.test(b.n); return false; };
/* `cand`: pares [monstro, peso]. Devolve grupos [monstro, quantos] dentro do orçamento */
export function sortear(cand, niveis, dif, feitio = 'qualquer', fora = new Set()) {
  const NUNCA = new Set(['troll-limb', 'commoner', 'noble', 'homunculus', 'seahorse', 'shrieker-fungus', 'lemure', 'vampire-familiar']), teto = orcamento(niveis, dif), piso = dif ? orcamento(niveis, dif - 1) : teto * .45, n = niveis.length || 1, alto = Math.max(...niveis, 1), pode = cand.filter(([m]) => m.xp > 0 && !NUNCA.has(m.id) && m.xp <= teto && m.nd <= alto + 2 && (!fora.has(m.id) || cand.length - fora.size < 5)); if (!pode.length) return [];
  let melhor = [], nota = -1; for (let k = 0; k < 60; k++) {
    const f = feitio === 'qualquer' ? umDe(['chefe', 'bando', 'misto', 'misto', 'bando']) : feitio, G = []; let resta = teto;
    const cabe = (min, max) => pode.filter(([m]) => m.xp >= min && m.xp <= max && !G.some(g => g[0] === m)), poe = (m, q) => { q = Math.max(1, Math.min(q, Math.floor(resta / m.xp))); if (resta < m.xp) return; G.push([m, q]); resta -= m.xp * q; }, par = m => x => x[1] * (x[0].t === m.t ? 5 : 1);
    if (f === 'chefe') { const l = cabe(teto * .5, teto); if (!l.length) continue; const c = sorte(l, x => x[1])[0]; poe(c, 1); const s = cabe(1, resta / 2).filter(([m]) => m.nd < c.nd && combinam(c, m)); if (s.length && resta > teto * .12) { const a = sorte(s, par(c))[0]; poe(a, Math.min(n + 1, Math.floor(resta / a.xp))); } }
    else if (f === 'bando') { const l = cabe(teto / (n * 2 + 2), teto / 2); if (!l.length) continue; const a = sorte(l, x => x[1])[0]; poe(a, Math.min(n * 2 + 2, Math.floor(teto / a.xp))); }
    else { const l = cabe(teto * .18, teto * .6); if (!l.length) continue; const a = sorte(l, x => x[1])[0]; poe(a, 1 + Math.floor(Math.random() * 2)); const l2 = cabe(1, resta).filter(([m]) => combinam(a, m)); if (l2.length) { const b = sorte(l2, par(a))[0]; poe(b, Math.min(n + 2, Math.floor(resta / b.xp))); } }
    const xp = G.reduce((s, [m, q]) => s + m.xp * q, 0), v = xp >= piso ? 1 : xp / piso * .8; if (G.length && v > nota) { nota = v; melhor = G; } if (nota >= 1) break; }
  return melhor.sort((a, b) => b[0].xp - a[0].xp);
}
export const xpDe = G => G.reduce((s, [m, q]) => s + m.xp * q, 0);

/* ---------- a cena do encontro ---------- */
const FAZ = {
  Fera: ['caçam e já sentiram o cheiro do grupo', 'defendem o ninho com filhotes', 'comem uma carcaça e não querem dividir', 'fogem de alguma coisa maior', 'bebem água no único lugar raso', 'estão feridas e acuadas'],
  Humanoide: ['cobram passagem, com um papel que parece oficial', 'discutem sobre a partilha de um saque', 'procuram uma pessoa e mostram o retrato', 'enterram alguém às pressas', 'armam uma emboscada malfeita', 'pedem ajuda com uma roda quebrada, e talvez seja verdade'],
  'Morto-vivo': ['repetem o último dia de vida', 'guardam uma porta que já não existe', 'seguem um sino que só eles ouvem', 'cavam o mesmo buraco há anos', 'marcham para um lugar que está no mapa'],
  Dragão: ['dorme com um olho aberto', 'negocia: quer uma notícia ou um tesouro', 'persegue quem roubou uma escama', 'mostra o território aos filhotes'],
  Feérico: ['propõem um jogo com regra escondida', 'trocam um nome por um favor', 'dançam em volta de um viajante perdido', 'cobram por uma flor que alguém colheu'],
  Ínfero: ['oferecem um contrato curto demais', 'procuram uma alma que fugiu', 'fingem ser gente, e quase conseguem', 'abrem uma passagem e precisam de mais uma hora'],
  Gigante: ['jogam pedras num alvo, por diversão', 'procuram uma ovelha perdida', 'pedem pedágio em comida', 'discutem de quem é a montanha'],
  Elemental: ['escaparam de um círculo quebrado', 'crescem perto da fonte do elemento', 'atacam quem carrega o elemento contrário', 'giram em volta de um objeto enterrado'],
  Constructo: ['cumprem uma ordem antiga à letra', 'consertam uma parede com o que acham', 'esperam uma senha', 'juntam peças para fazer mais um'],
  outro: ['descansam onde o caminho estreita', 'esperam a noite', 'acabaram de lutar e há sangue no chão', 'arrastam alguém que ainda respira', 'cercam um lugar pequeno', 'seguem o rastro do grupo há horas'],
};
const PERTO = { f: [18, 60], u: [6, 30], b: [9, 36], r: [18, 60], s: [18, 60], m: [60, 300], p: [60, 360], a: [90, 360], c: [45, 240], w: [90, 600], g: [45, 240] };
export function cena(Gs, H) { const m = Gs[0]?.[0]; if (!m) return null; const c = [...H.keys()].find(k => PERTO[k]) || 'p', [a, b] = PERTO[c], d = Math.round((a + Math.random() * (b - a)) / 3) * 3, r = rolar(2, 6), bicho = ['Fera', 'Gosma', 'Planta'].includes(m.t), mau = /mau/.test(m.al) ? -1 : /bom/.test(m.al) ? 2 : 0, v = r + mau, plural = Gs.reduce((s, g) => s + g[1], 0) > 1; let faz = umDe(FAZ[m.t] || FAZ.outro); if (!plural) faz = singular(faz); return { faz, dist: d, reacao: v <= 3 ? 'Ataca na hora' : v <= 6 ? 'Hostil, espera uma brecha' : v <= 8 ? bicho ? 'Desconfiado, rosna e observa' : 'Desconfiado, pergunta primeiro' : v <= 10 ? bicho ? 'Indiferente, se ninguém chegar perto' : 'Aceita conversar' : bicho ? 'Curioso, chega perto sem atacar' : 'Prestativo, e quer algo em troca', surpresa: umDe(['O grupo percebe primeiro', 'O grupo percebe primeiro', 'Os dois se veem juntos', 'Os dois se veem juntos', 'Eles percebem o grupo primeiro']) }; }
const SING = { caçam: 'caça', sentiram: 'sentiu', defendem: 'defende', comem: 'come', querem: 'quer', fogem: 'foge', bebem: 'bebe', estão: 'está', feridas: 'ferida', acuadas: 'acuada', cobram: 'cobra', discutem: 'discute sozinho', procuram: 'procura', mostram: 'mostra', enterram: 'enterra', armam: 'arma', pedem: 'pede', repetem: 'repete', guardam: 'guarda', seguem: 'segue', eles: 'ele', ouvem: 'ouve', cavam: 'cava', marcham: 'marcha', propõem: 'propõe', trocam: 'troca', dançam: 'dança', oferecem: 'oferece', fingem: 'finge', conseguem: 'consegue', abrem: 'abre', precisam: 'precisa', jogam: 'joga', escaparam: 'escapou', crescem: 'cresce', atacam: 'ataca', giram: 'gira', cumprem: 'cumpre', consertam: 'conserta', acham: 'acha', esperam: 'espera', juntam: 'junta', descansam: 'descansa', acabaram: 'acabou', arrastam: 'arrasta', cercam: 'cerca' };
const singular = s => s.replace(/[\p{L}]+/gu, w => SING[w] || w);
