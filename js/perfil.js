// Perfis: cada campanha tem a sua região, os seus dados, os seus desenhos e a sua gaveta no navegador. Sem nada no endereço, abre a do Japão, como sempre foi.
// Para criar outra: copie um bloco, gere `data/` com os programas de `ferramentas/` e abra com ?perfil=<id>.
const id = new URLSearchParams(location.search).get('perfil');
export const PERFIS = {
  japao: {
    id: 'japao', nome: 'Minha Campanha', chamada: 'O atlas do mundo conhecido', titulo: 'Minha Campanha', subtitulo: 'Atlas do mundo conhecido',
    raiz: '', banco: 'minha-campanha', nuvem: true, gaveta: 'minhacampanha-tinta-', canal: 'campanha-jogadores', mundo: 'data/exemplo.json', nomes: './nomes.js', batismo: './nomes_mundo.js', inteiro: 'Voltar ao mapa inteiro',
    quadro: [[128.4, 30.6], [146.4, 45.8]], limite: [[119, 20.8], [155.6, 51.2]], zoomMin: 3.6, alto: [52, 21], neve: 2500,
    enfeites: [['junco1', 146.6, 39.2, 122], ['junco2', 133.4, 42.0, 112], ['nau', 138.6, 30.2, 104]], temaMusica: /^Medieval/, desenhos: [], estilo: '', pacotes: true,
  },
  icaro: {
    id: 'icaro', nome: 'Ícaro', chamada: 'Da Mani a Alexandria, no inverno de 2025', titulo: 'Ícaro', subtitulo: 'Da Mani a Alexandria',
    raiz: 'mundos/icaro/', banco: 'campanha-icaro', nuvem: false, gaveta: 'icaro-tinta-', canal: 'icaro-jogadores', mundo: 'mundos/icaro/mundo.json', nomes: '../mundos/icaro/nomes.js', inteiro: 'Ver a viagem inteira',
    quadro: [[20.6, 30.4], [31.6, 38.3]], limite: [[13, 26.4], [39, 43]], zoomMin: 4.9, alto: [33, 23], neve: 1900,
    enfeites: [['navio1', 18.9, 36.1, 118], ['navio2', 27.2, 33.1, 128], ['navio3', 20.4, 33.7, 104]], temaMusica: /^Gr[ée]cia|Mediterr/, jogador: true, estilo: 'grego',
    desenhos: ['arvores', 'marcos', 'bustos', 'vazios', 'terras', 'enfeites', 'cartela'],         // o que tem desenho próprio em mundos/icaro/assets/
  },
};
export const P = PERFIS[id] || PERFIS.japao;
export const deDados = 'mundos/' === P.raiz.slice(0, 7) ? P.raiz : '';
// onde está um desenho: o do perfil, se ele tiver o seu, ou o comum
export const arte = f => `${P.desenhos.includes(f.split(/[/.]/)[0]) ? P.raiz : ''}assets/${f}`;
export const doSite = i => /^(assets|data|mundos)\//.test(i);
const { NOMES: NATURAIS } = await import(P.nomes), novos = P.batismo ? (await import(P.batismo)).default : {};
// os nomes que aparecem no mapa, e os de verdade, que só o Mestre liga
export const NOMES = NATURAIS.map(n => [n[0], novos[n[0]] || n[1], ...n.slice(2)]), REAIS = new Map(P.batismo ? NATURAIS.map(n => [n[0], n[1]]) : []);
export const irPara = q => { const u = new URL(location.href); q === 'japao' ? u.searchParams.delete('perfil') : u.searchParams.set('perfil', q); u.hash = ''; location.href = u.href; };
