import { P } from './perfil.js';
// tipo: [nome, tamanho do símbolo em px, zoom a partir do qual aparece, é povoado?]
export const LUGARES = {
  capital: ['Capital', 64, 3, true], cidade: ['Cidade', 46, 5.6, true], vila: ['Vila', 46, 6.5, true], porto: ['Porto', 48, 6.2, true],
  fortaleza: ['Fortaleza', 48, 6.2, true], mansao: ['Casa de clã', 42, 7, true], templo: ['Templo', 46, 6.4, true], santuario: ['Santuário', 34, 6.5, false],
  torre: ['Torre', 32, 7, false], ponte: ['Ponte', 42, 8, false], acampamento: ['Acampamento', 34, 7, false], arvore: ['Árvore sagrada', 38, 7, false],
  ruina: ['Monólitos', 52, 6, false], masmorra: ['Masmorra', 38, 6, false], covil: ['Covil', 34, 6, false], cratera: ['Cratera', 46, 6, false],
  batalha: ['Batalha', 34, 7, false], cemiterio: ['Cemitério', 38, 7.5, false], marco: ['Marco', 32, 6.2, false], texto: ['Só o nome', 0, 4, false],
};
export const DOMINIOS = {
  reino: { nome: 'Reino', plural: 'Reinos', cor: '#9c3b2e' }, monstro: { nome: 'Território de monstro', plural: 'Territórios de monstros', cor: '#4c5a2e' }, perigo: { nome: 'Zona de perigo', plural: 'Zonas de perigo', cor: '#6b3f63' },
};
// uso da terra: [singular, plural, cor, o que muda no lugar]
export const TERRAS = {
  arrozal: ['Arrozal', 'Arrozais', '#8fa892', 'Tabuleiros alagados. Na encosta viram terraços.'], roca: ['Plantação', 'Plantações', '#b89a45', 'Trigo, painço, nabo. Talhões de cores diferentes.'],
  cha: ['Chá', 'Chá', '#5e7a40', 'Fileiras fechadas que seguem o morro.'], pomar: ['Pomar', 'Pomares', '#c0672e', 'Árvores de fruta em linha.'],
  pasto: ['Pasto', 'Pastos', '#a3ab5f', 'Capim baixo, cercas e bichos.'], bosque: ['Mata plantada', 'Matas plantadas', '#647a3a', 'Floresta fechada onde antes não havia.'],
  corte: ['Mata derrubada', 'Matas derrubadas', '#94764a', 'Terra nua, tocos e toras.'], queimada: ['Terra queimada', 'Terras queimadas', '#4f433a', 'Cinza e troncos pretos.'],
  mina: ['Mina a céu aberto', 'Minas a céu aberto', '#a07a50', 'Um buraco em degraus.'], salina: ['Salina', 'Salinas', '#c9b8a6', 'Tanques rasos de água do mar secando.'],
};
// biomas mágicos: moram na mesma lista da terra, porque também mudam o chão, a mata e o relevo
export const BIOMAS = {
  feerico: ['Bosque feérico', 'Bosques feéricos', '#a884b4', 'Flores do tamanho de gente, árvores claras e cogumelos altos.'], gigantes: ['Terra de gigantes', 'Terras de gigantes', '#a39a62', 'Degraus de pedra que ninguém subiria, árvores enormes e ossos.'],
  fogo: ['Terra em chamas', 'Terras em chamas', '#b04a26', 'Rocha preta rachada, com lava viva nas fendas.'], gelo: ['Inverno eterno', 'Invernos eternos', '#a9c4d0', 'Neve o ano todo, pinheiros brancos e pontas de gelo.'],
  flutuante: ['Pedras flutuantes', 'Pedras flutuantes', '#7f9a88', 'Ilhas soltas no ar, por cima dos buracos de onde saíram.'], pico: ['Montanha imensa', 'Montanhas imensas', '#8a7a68', 'Um pico muito mais alto do que a terra em volta permite.'],
  cristal: ['Campo de cristal', 'Campos de cristal', '#9a7fb8', 'Pontas de cristal furando o chão.'], sombra: ['Terra morta', 'Terras mortas', '#5f5262', 'Árvores secas, cinza e ossos. Nada cresce.'],
  areia: ['Deserto', 'Desertos', '#d0a860', 'Dunas, cactos e uma ou outra palmeira.'], fungos: ['Floresta de cogumelos', 'Florestas de cogumelos', '#9a6a5e', 'Cogumelos da altura de casas.'],
};
export const OBRAS = { plataforma: ['Platô', 'Platôs', '#b09a6c', 'O terreno fica plano, seguro por um muro de pedra em volta.'] };
Object.assign(TERRAS, BIOMAS, OBRAS);
export const grupoDaTerra = k => k in BIOMAS ? BIOMAS : k in OBRAS ? OBRAS : Object.fromEntries(Object.entries(TERRAS).filter(([q]) => !(q in BIOMAS) && !(q in OBRAS)));
export const ROTAS = { estrada: 'Estrada', trilha: 'Trilha', maritima: 'Rota marítima', muralha: 'Grande muralha', tunel: 'Túnel' };
export const CORES = ['#9c3b2e', '#b5742a', '#a8912f', '#5f7038', '#3f6f64', '#3c5f86', '#5a4a86', '#8a4668', '#6a4a35', '#4a4640'];
export const ATITUDES = ['Desconhecida', 'Aliado', 'Amigável', 'Neutro', 'Desconfiado', 'Hostil'];

// organizações: [nome, ícone, cor, como se chama quem manda]. As famílias abrem pela árvore genealógica; as outras, pela de comando
export const ORGS = {
  familia: ['Família', 'arvore', '#8a5a2b', 'Chefe da casa'], guarda: ['Guarda ou exército', 'escudo', '#3c5f86', 'Comandante'], assassinos: ['Assassinos', 'punhal', '#6d2434', 'Quem dá as ordens'], ladroes: ['Ladrões e contrabando', 'chave', '#4f4a5c', 'Chefe'],
  oficio: ['Guilda de ofício', 'martelo', '#b5742a', 'Mestre da guilda'], comercio: ['Companhia de comércio', 'moeda', '#96802c', 'Sócio maior'], ordem: ['Ordem ou templo', 'portal', '#3f6f64', 'Abade'], culto: ['Culto', 'olho', '#5f4a8f', 'Voz do culto'], corte: ['Corte ou conselho', 'coroa', '#93300f', 'Quem preside'], outra: ['Outra', 'org', '#6b4a2c', 'Chefe'],
};

/* ---------- os nomes de lá: perfis de estilo 'grego' ---------- */
if (P.estilo === 'grego') {
  const nomes = (O, N) => { for (const [k, n] of Object.entries(N)) Object.assign(O[k], n); };
  nomes(LUGARES, { mansao: ['Casa-torre'], templo: ['Mosteiro ou igreja'], santuario: ['Capela'], torre: ['Torre'], arvore: ['Árvore antiga'], ruina: ['Ruína'], masmorra: ['Tumba ou subterrâneo'], marco: ['Oratório ou marco'], cemiterio: ['Cemitério'] });
  const { texto } = LUGARES; delete LUGARES.texto; Object.assign(LUGARES, { farol: ['Farol', 42, 6.6, false], gruta: ['Gruta', 38, 6.4, false], navio: ['Navio', 46, 5.6, false], texto });
  nomes(TERRAS, {
    arrozal: ['Várzea irrigada', 'Várzeas irrigadas', '#8fa892', 'Tabuleiros que o rio alaga: arroz, linho, papiro.'], roca: ['Lavoura', 'Lavouras', '#c6a24c', 'Trigo, cevada e fava. Talhões de cores diferentes.'],
    cha: ['Vinha', 'Vinhas', '#7d7f3e', 'Fileiras de parreira que seguem o morro.'], pomar: ['Olival', 'Olivais', '#8d9468', 'Oliveiras em linha, com laranjeiras no meio.'], pasto: ['Pasto de cabras', 'Pastos de cabras', '#b3ab6b', 'Mato baixo, cercas e bichos.'],
    bosque: ['Mata', 'Matas', '#647a3a', 'Floresta fechada onde antes não havia.'], mina: ['Pedreira', 'Pedreiras', '#b39a74', 'Um buraco em degraus: mármore e pedra de construção.'], salina: ['Salina', 'Salinas', '#c9b8a6', 'Tanques rasos de água do mar secando.'],
  });
  ROTAS.circulo = 'Círculo de teleporte';
  nomes(ORGS, { ordem: ['Ordem ou mosteiro'] });
}
