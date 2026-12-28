// Trilha sonora: cada lugar, domínio e o próprio mundo têm faixas de calma e de combate. Toca YouTube e arquivos.
import * as D from './dados.js';
const CATALOGO = 'https://fabricio1974.github.io/OneShotPandora/musicrpg/catalogo/musicas.json';
export const T = { fonte: null, modo: 'calma', i: 0, tocando: false, aberto: false, faixa: null, erro: '', ytPronto: false };
export const som = () => (D.mundo.som ||= { vol: 60, seguir: false });
let ouvir = () => {}, yt = null, ytPronto = null, audio = null, alvo = 60, sobe = 0, falhas = 0; export const aoTocar = f => { ouvir = f; };
const muda = () => ouvir(T);
export const temFaixas = o => !!(o?.trilha?.calma?.length || o?.trilha?.combate?.length);
export const lista = (o, modo) => o?.trilha?.[modo]?.length ? o.trilha[modo] : o?.trilha?.[modo === 'calma' ? 'combate' : 'calma'] || [];
export const idYoutube = t => { t = (t || '').trim(); const m = t.match(/(?:youtu\.be\/|[?&]v=|\/embed\/|\/shorts\/|\/live\/)([\w-]{11})/) || t.match(/^([\w-]{11})$/); return m ? m[1] : null; };
export async function nomeYoutube(id) { try { const r = await fetch(`https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v=${id}`); return r.ok ? (await r.json()).title : ''; } catch { return ''; } }

// o player usa o endereço comum do YouTube: só ele enxerga a conta (e o Premium) de quem está usando o navegador
function carregarYT() { return ytPronto ||= new Promise((ok, erro) => { const s = document.createElement('script'); s.src = 'https://www.youtube.com/iframe_api'; s.onerror = () => { ytPronto = null; erro(new Error('O YouTube não carregou.')); }; window.onYouTubeIframeAPIReady = () => { const d = document.createElement('div'); document.querySelector('#video').replaceChildren(d); yt = new YT.Player(d, { width: 200, height: 200, playerVars: { playsinline: 1, rel: 0, controls: 1, origin: location.origin }, events: { onReady: () => { T.ytPronto = true; ok(yt); }, onStateChange: e => { if (e.data === 0) proxima(1); if (e.data === 1 || e.data === 2) { T.tocando = e.data === 1; if (e.data === 1) falhas = 0; muda(); } }, onError: () => falhou() } }); }; document.head.append(s); }); }
function falhou() { const f = T.faixa, a = f?.alt?.[f._a = (f._a ?? -1) + 1]; if (a) { yt.loadVideoById(a); return; } T.erro = `“${f?.nome || 'Faixa'}” não pôde tocar.`; muda(); if (++falhas < 5 && lista(T.fonte, T.modo).length > 1) setTimeout(() => proxima(1), 600); else { T.tocando = false; muda(); } }
const volume = v => { if (audio) audio.volume = Math.max(0, Math.min(1, v / 100)); if (yt?.setVolume) yt.setVolume(v); };
function rampa(ate, ms) { cancelAnimationFrame(sobe); const de = rampa.v ?? 0, t0 = performance.now(); return new Promise(ok => { const f = () => { const k = Math.min(1, (performance.now() - t0) / ms); rampa.v = de + (ate - de) * k; volume(rampa.v); k < 1 ? sobe = requestAnimationFrame(f) : ok(); }; f(); }); }
const calar = () => { audio?.pause(); if (yt?.pauseVideo) yt.pauseVideo(); };
export async function tocar(fonte, modo = T.modo, i = 0) {
  const l = lista(fonte, modo); if (!l.length) return; if (T.tocando) await rampa(0, 700); calar(); Object.assign(T, { fonte, modo, i: ((i % l.length) + l.length) % l.length, erro: '', aberto: true }); const f = T.faixa = l[T.i]; f._a = -1; alvo = som().vol; muda();
  try { if (f.arq) { const u = await D.urlDe(f.arq); if (!u) throw new Error('Este arquivo está no banco. Entre com a senha para tocar.'); audio ||= Object.assign(new Audio(), { onended: () => proxima(1), onplay: () => { T.tocando = true; muda(); }, onpause: () => { if (T.faixa?.arq) { T.tocando = false; muda(); } } }); audio.src = u; rampa.v = 0; volume(0); await audio.play(); falhas = 0; } else { const y = await carregarYT(); if (T.faixa !== f) return; rampa.v = 0; volume(0); y.loadVideoById({ videoId: f.yt, startSeconds: f.ini || 0 }); } rampa(alvo, 1100); } catch (e) { T.erro = e.name === 'NotAllowedError' ? 'Aperte tocar para ouvir.' : e.message; T.tocando = false; muda(); }
}
export const listaNoYoutube = () => { const l = lista(T.fonte, T.modo).filter(f => f.yt).map(f => f.yt); return l.length ? `https://www.youtube.com/watch_videos?video_ids=${[...l.slice(T.i), ...l.slice(0, T.i)].slice(0, 50).join(',')}` : null; };
export const quanto = () => { if (T.faixa?.arq) return audio?.duration ? audio.currentTime / audio.duration : 0; const d = yt?.getDuration?.(); return T.faixa && d ? yt.getCurrentTime() / d : 0; };
export const irPara = k => { if (T.faixa?.arq) { if (audio?.duration) audio.currentTime = k * audio.duration; } else if (yt?.seekTo) yt.seekTo(k * yt.getDuration(), true); };
export const proxima = n => { if (T.fonte) tocar(T.fonte, T.modo, T.i + n); };
export function pausar() { if (!T.faixa) return; if (T.tocando) { rampa(0, 350).then(() => { calar(); T.tocando = false; muda(); }); } else if (T.faixa.arq) { audio?.play(); rampa(som().vol, 500); } else if (yt?.playVideo) { yt.playVideo(); rampa(som().vol, 500); } else tocar(T.fonte, T.modo, T.i); }
export function parar() { rampa(0, 400).then(calar); Object.assign(T, { tocando: false, aberto: false, fonte: null, faixa: null }); muda(); }
export function mudarVolume(v) { som().vol = v; rampa.v = v; cancelAnimationFrame(sobe); volume(v); D.salvar(false, { calado: true }); }

/* catálogo do Music RPG, lido na hora do site dele */
let cat = null;
export async function catalogo() { if (cat) return cat; const r = await fetch(CATALOGO); if (!r.ok) throw new Error('O catálogo do Music RPG não abriu.'); const m = await r.json(), F = new Map(m.faixas.map(f => [f.k, f])); cat = { faixas: m.faixas, porId: F, temas: (m.vistas.tema || []).map(g => ({ nome: g.nome, grupos: g.grupos.filter(q => q.keys.length).map(q => ({ id: q.id, nome: q.nome, keys: q.keys })) })).filter(g => g.grupos.length) }; return cat; }
export const EMOCOES = { tensao: 'Tensão', solenidade: 'Solenidade', saudade: 'Saudade', alegria: 'Alegria', calma: 'Calma', maravilha: 'Maravilha', tristeza: 'Tristeza', esperanca: 'Esperança' };
export const doCatalogo = f => ({ id: D.novoId(), yt: f.videos?.[0] || f.k, alt: (f.videos || []).slice(1, 4), nome: f.nome, cat: 1 });
