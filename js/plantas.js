import { P } from './perfil.js';
const GREGO = P.estilo === 'grego';
// O que o gerador de cidades precisa saber de cada lugar. Quem não foi mexido usa o padrão do seu tipo.
export const PLANTA = {
  capital: { tipo: 'cidade', raio: 470, muralha: true, castelo: true }, cidade: { tipo: 'cidade', raio: 320, muralha: true, castelo: false }, porto: { tipo: 'cidade', raio: 235, muralha: false, porto: true },
  vila: { tipo: 'vila', raio: 145 }, fortaleza: { tipo: 'cidade', raio: 135, muralha: true, castelo: true }, ruina: { tipo: 'ruina', raio: 250, antiga: true }, mansao: { tipo: 'nada', raio: 90 }, templo: { tipo: 'nada', raio: 90 }, acampamento: { tipo: 'nada', raio: 90 },
};
// na Grécia as aldeias são pequenas e apertadas, e o porto é uma aldeia na beira da água
if (GREGO) Object.assign(PLANTA, { capital: { tipo: 'cidade', raio: 400, muralha: true, castelo: true }, cidade: { tipo: 'cidade', raio: 200, muralha: false, castelo: false }, porto: { tipo: 'vila', raio: 78, porto: true }, vila: { tipo: 'vila', raio: 64 }, fortaleza: { tipo: 'cidade', raio: 112, muralha: false, castelo: true }, ruina: { tipo: 'ruina', raio: 84, antiga: true } });
// como se constrói em cada canto. Quem não diz o seu (`planta.estilo`) segue o lugar onde está
const DE_LA = { mani: 'Pedra e torres', ilha: 'Casas caiadas', egito: 'Barro e terraços', cidade: 'Telha e reboco' };
export const estiloDe = d => { const [x, y] = d.p; return y < 32.6 ? 'egito' : y < 36.42 && x > 22.8 || y < 36.53 && x > 22.94 || x > 24.2 && y < 38.6 ? 'ilha' : (d.tipo === 'capital' || d.tipo === 'cidade') && !(x > 22.2 && x < 22.62 && y < 36.95) ? 'cidade' : 'mani'; };
const PADRAO = GREGO ? { cidade: 200, vila: 64, ruina: 84 } : { cidade: 320, vila: 145, ruina: 250 };
export const TIPOS_PLANTA = { cidade: 'Cidade', vila: 'Vila', ruina: 'Monólitos', nada: 'Sem planta' };
export const USOS = { centro: ['Centro', '#8a5a2a'], mercado: ['Mercado', '#b0782a'], artesaos: ['Artesãos', '#7a6a3a'], nobres: ['Bairro nobre', '#4a5a78'], pobres: ['Bairro pobre', '#7a6858'], porto: ['Docas', '#3f6f78'], militar: ['Quartéis', '#7c2f0e'], templo: ['Templos', '#a03a24'], jardim: ['Jardins', '#5e7a3e'], castelo: ['Castelo', '#33281c'], ruinas: ['Ruínas', '#6a6a58'], torres: ['Monólitos', '#77736a'] };
export const ESTILOS = GREGO ? DE_LA : { oriental: 'Madeira e telha escura', pedra: 'Pedra e torres', marmore: 'Mármore e cúpulas', areia: 'Barro e terraços', rocha: 'Rocha talhada', feerica: 'Torres feéricas', gigante: 'Pedra de gigantes', tendas: 'Tendas', gelo: 'Gelo', fungos: 'Cogumelos', madeira: 'Toras e palha' };
export const TRACADOS = { organico: 'Cresceu sozinha', radial: 'Em roda', grade: 'Em quadras', estrela: 'Muralha em estrela' };
export const TERRENOS = { plana: 'Aplainado', terracos: 'Em degraus', natural: 'Como é' };
export const MEIOS = { castelo: 'Castelo', templo: 'Grande templo', torre: 'Torre', praca: 'Praça', lago: 'Lago', arvore: 'Árvore', monolito: 'Monólito' };
if (GREGO) TIPOS_PLANTA.ruina = 'Ruína'; if (GREGO) for (const [k, n] of [['mercado', 'Ágora'], ['porto', 'Porto'], ['militar', 'Quartel'], ['templo', 'Mosteiro'], ['castelo', 'Fortaleza'], ['torres', 'Ruínas clássicas']]) USOS[k][0] = n;
const cabe = d => PLANTA[d.tipo] || { tipo: 'nada', raio: 90 };
const semente = s => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h >>> 0) % 1e6 + 1; };
// devolve a encomenda completa, ou null quando o lugar não tem planta
export function encomenda(d) {
  const b = cabe(d), p = d.planta || {}, tipo = p.tipo || b.tipo; if (tipo === 'nada' || d.tipo === 'texto') return null;
  const c = { tipo, semente: p.semente || semente(d.id), raio: Math.round((p.tipo && p.tipo !== b.tipo ? PADRAO[tipo] : b.raio) * Math.sqrt(d.tam || 1) * (p.tamanho || 1)), dens: p.dens ?? 1, muralha: p.muralha ?? !!b.muralha, castelo: p.castelo ?? !!b.castelo, porto: !!b.porto, campos: p.campos ?? true, antiga: p.antiga ?? !!b.antiga, estilo: p.estilo || 'oriental', tracado: tipo === 'ruina' ? 'organico' : p.tracado || 'organico', terra: p.terra || (GREGO || tipo === 'ruina' ? 'natural' : 'plana'), arrimo: !!p.arrimo, baixo: !!p.baixo };
  if (p.sobe) c.sobe = p.sobe; if (p.meio && MEIOS[p.meio] && (c.tracado === 'radial' || c.tracado === 'estrela')) c.meio = p.meio; if (c.baixo) c.campos = false;
  if (GREGO) { c.tracado = 'organico'; c.baixo = false; c.estilo = ESTILOS[p.estilo] ? p.estilo : estiloDe(d); if (d.tipo === 'cidade' && (c.estilo === 'mani' || c.estilo === 'ilha')) c.raio = Math.round(c.raio * .62); c.porto = p.porto ?? c.porto; if (p.torres != null) c.torres = p.torres; }
  if (p.pts?.length > 2) c.pts = p.pts; if (p.distritos?.length) c.distritos = p.distritos.map(({ id, p, uso, nome }) => ({ id, p, uso, nome })); c.chave = JSON.stringify([c, d.p]); return c;
}
export const comPlanta = d => { const t = d.planta?.tipo || cabe(d).tipo; return t !== 'nada'; };
export const podeTer = d => d.tipo in PLANTA;
export const mexer = d => (d.planta ||= {});
export const novaSemente = d => { const s = mexer(d); s.semente = Math.floor(Math.random() * 1e6) + 1; return s; };
