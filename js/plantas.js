// O que o gerador de cidades precisa saber de cada lugar. Quem não foi mexido usa o padrão do seu tipo.
export const PLANTA = {
  capital: { tipo: 'cidade', raio: 470, muralha: true, castelo: true }, cidade: { tipo: 'cidade', raio: 320, muralha: true, castelo: false }, porto: { tipo: 'cidade', raio: 235, muralha: false, porto: true },
  vila: { tipo: 'vila', raio: 145 }, fortaleza: { tipo: 'cidade', raio: 135, muralha: true, castelo: true }, ruina: { tipo: 'ruina', raio: 250, antiga: true }, mansao: { tipo: 'nada', raio: 90 }, templo: { tipo: 'nada', raio: 90 }, acampamento: { tipo: 'nada', raio: 90 },
};
export const TIPOS_PLANTA = { cidade: 'Cidade', vila: 'Vila', ruina: 'Monólitos', nada: 'Sem planta' };
export const USOS = { centro: ['Centro', '#8a5a2a'], mercado: ['Mercado', '#b0782a'], artesaos: ['Artesãos', '#7a6a3a'], nobres: ['Bairro nobre', '#4a5a78'], pobres: ['Bairro pobre', '#7a6858'], porto: ['Docas', '#3f6f78'], militar: ['Quartéis', '#7c2f0e'], templo: ['Templos', '#a03a24'], jardim: ['Jardins', '#5e7a3e'], castelo: ['Castelo', '#33281c'], ruinas: ['Ruínas', '#6a6a58'], torres: ['Monólitos', '#77736a'] };
export const ESTILOS = { oriental: 'Madeira e telha escura', pedra: 'Pedra e torres', marmore: 'Mármore e cúpulas', areia: 'Barro e terraços', rocha: 'Rocha talhada', feerica: 'Torres feéricas', gigante: 'Pedra de gigantes', tendas: 'Tendas', gelo: 'Gelo', fungos: 'Cogumelos', madeira: 'Toras e palha' };
export const TRACADOS = { organico: 'Cresceu sozinha', radial: 'Em roda', grade: 'Em quadras', estrela: 'Muralha em estrela' };
export const TERRENOS = { plana: 'Aplainado', terracos: 'Em degraus', natural: 'Como é' };
export const MEIOS = { castelo: 'Castelo', templo: 'Grande templo', torre: 'Torre', praca: 'Praça', lago: 'Lago', arvore: 'Árvore', monolito: 'Monólito' };
const cabe = d => PLANTA[d.tipo] || { tipo: 'nada', raio: 90 };
const semente = s => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h >>> 0) % 1e6 + 1; };
// devolve a encomenda completa, ou null quando o lugar não tem planta
export function encomenda(d) {
  const b = cabe(d), p = d.planta || {}, tipo = p.tipo || b.tipo; if (tipo === 'nada' || d.tipo === 'texto') return null;
  const c = { tipo, semente: p.semente || semente(d.id), raio: Math.round((p.tipo && p.tipo !== b.tipo ? { cidade: 320, vila: 145, ruina: 250 }[tipo] : b.raio) * Math.sqrt(d.tam || 1) * (p.tamanho || 1)), dens: p.dens ?? 1, muralha: p.muralha ?? !!b.muralha, castelo: p.castelo ?? !!b.castelo, porto: !!b.porto, campos: p.campos ?? true, antiga: p.antiga ?? !!b.antiga, estilo: p.estilo || 'oriental', tracado: tipo === 'ruina' ? 'organico' : p.tracado || 'organico', terra: p.terra || (tipo === 'ruina' ? 'natural' : 'plana'), arrimo: !!p.arrimo, baixo: !!p.baixo };
  if (p.sobe) c.sobe = p.sobe; if (p.meio && MEIOS[p.meio] && (c.tracado === 'radial' || c.tracado === 'estrela')) c.meio = p.meio; if (c.baixo) c.campos = false;
  if (p.pts?.length > 2) c.pts = p.pts; if (p.distritos?.length) c.distritos = p.distritos.map(({ id, p, uso, nome }) => ({ id, p, uso, nome })); c.chave = JSON.stringify([c, d.p]); return c;
}
export const comPlanta = d => { const t = d.planta?.tipo || cabe(d).tipo; return t !== 'nada'; };
export const podeTer = d => d.tipo in PLANTA;
export const mexer = d => (d.planta ||= {});
export const novaSemente = d => { const s = mexer(d); s.semente = Math.floor(Math.random() * 1e6) + 1; return s; };
