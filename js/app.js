import { NOMES } from './nomes.js';
import { LUGARES, DOMINIOS, ROTAS, CORES, ATITUDES } from './tipos.js';
import * as D from './dados.js';

const $ = s => document.querySelector(s), corpo = document.body;
const el = (t, a = {}, ...f) => { const e = document.createElement(t); for (const k in a) { const v = a[k]; if (v == null || v === false) continue; if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'classe') e.className = v; else if (k === 'valor') e.value = v; else if (k === 'marcado') e.checked = v; else e.setAttribute(k, v === true ? '' : v); } e.append(...f.flat().filter(x => x != null && x !== false)); return e; };
const icone = n => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), u = document.createElementNS('http://www.w3.org/2000/svg', 'use'); u.setAttribute('href', '#i-' + n); s.append(u); return s; };
const simbolo = t => `assets/marcos/${t}.webp`;
const semAcento = s => (s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const nf = (v, d = 0) => v.toLocaleString('pt-BR', { maximumFractionDigits: d });
const JAPAO = [[128.4, 30.6], [146.4, 45.8]];

/* ================= dados ================= */
await D.carregar(() => avisar('Este navegador não deixou guardar a campanha. Baixe uma cópia no menu Arquivo antes de fechar.'));
const M = () => D.mundo;
const CAMADAS = [
  ['Natureza', [['relevo', 'Relevo sombreado', 1], ['montanhas', 'Montanhas', 1], ['vulcoes', 'Vulcões', 1], ['rios', 'Rios e lagos', 1], ['florestas', 'Florestas', 1], ['campos', 'Campos e brejos', 1], ['altitude', 'Altitude em cores', 0, 'Faixas de cor e curvas de nível'], ['nomes', 'Nomes naturais', 1]]],
  ['Mundo', [['lugares', 'Cidades e lugares', 1], ['reinos', 'Reinos', 1], ['monstros', 'Territórios de monstros', 1], ['perigos', 'Zonas de perigo', 1], ['rotas', 'Estradas e rotas', 1], ['enfeites', 'Navios e enfeites', 1]]],
];
const cam = {}; for (const [, l] of CAMADAS) for (const [k, , v] of l) cam[k] = M().camadas[k] ?? v;

/* ================= pintores ================= */
const base = new URL('../', import.meta.url).href, dpr = window.devicePixelRatio || 1;
const nitidez = dpr >= 1.75 ? Math.min(2, dpr) : 1.35;
const nTrab = Math.max(2, Math.min(4, (navigator.hardwareConcurrency || 4) - 1));
const fila = [], espera = new Map(); let seq = 0, versao = 0;
const trab = Array.from({ length: nTrab }, () => { const w = new Worker(new URL('./pintor.js', import.meta.url)); w.livre = true; w.postMessage({ tipo: 'iniciar', base });
  w.onmessage = ({ data: m }) => { if (m.id == null) { console.error(m.erro); return; } w.livre = true; const p = espera.get(m.id); espera.delete(m.id); if (p) m.erro ? p.erro(new Error(m.erro)) : p.ok(m.bm); else m.bm?.close(); girar(); }; return w; });
function girar() { for (const w of trab) { if (!w.livre) continue; let j; do j = fila.pop(); while (j && j.cancelado); if (!j) return; w.livre = false; espera.set(j.id, j); w.postMessage({ id: j.id, z: j.z, x: j.x, y: j.y, u: nitidez, cam }); } }
const enviarMundo = () => { const m = { tipo: 'mundo', dominios: M().dominios.map(({ id, tipo, cor, mar, pts }) => ({ id, tipo, cor, mar, pts })), rotas: M().rotas.map(({ id, tipo, pts }) => ({ id, tipo, pts })), lugares: M().rotas.length ? [...lugares.values()].map(l => ({ p: l.d.p, lado: l.texto ? 0 : l.lado, z: l.zmin })) : [] }; trab.forEach(w => w.postMessage(m)); };
maplibregl.addProtocol('nanquim', (p, ab) => new Promise((ok, erro) => { const [z, x, y] = p.url.split('://')[1].split('/').map(Number), j = { id: ++seq, z, x, y, ok: bm => ok({ data: bm }), erro }; ab.signal.addEventListener('abort', () => { j.cancelado = true; erro(new DOMException('', 'AbortError')); }); fila.push(j); girar(); }));

// altitude: serve ao relevo 3D e à leitura sob o cursor
const indice = fetch(base + 'data/indice.json').then(r => r.json()).then(i => Object.fromEntries(Object.entries(i.d).map(([z, s]) => [z, new Set(s.split(' '))])));
const cAlt = new Map();
async function ladrilhoAlt(z, x, y) { const k = `${z}/${x}_${y}`; if (cAlt.has(k)) return cAlt.get(k); const p = (async () => { if (!(await indice)[z]?.has(`${x}_${y}`)) return null; const b = await createImageBitmap(await (await fetch(`${base}data/d/${k}.webp`)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), c = new OffscreenCanvas(260, 260), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(b, 0, 0); return g.getImageData(0, 0, 260, 260); })(); cAlt.set(k, p); if (cAlt.size > 90) cAlt.delete(cAlt.keys().next().value); return p; }
maplibregl.addProtocol('altura', async p => { const [z, x, y] = p.url.split('://')[1].split('/').map(Number), d = await ladrilhoAlt(z, x, y), c = new OffscreenCanvas(256, 256), g = c.getContext('2d'), o = g.createImageData(256, 256);
  for (let j = 0; j < 256; j++) for (let i = 0; i < 256; i++) { const q = (j * 256 + i) * 4, k = ((j + 2) * 260 + i + 2) * 4; o.data[q] = 128 + (d ? d.data[k] : 0); o.data[q + 1] = d ? d.data[k + 1] : 0; o.data[q + 3] = 255; } g.putImageData(o, 0, 0); return { data: await (await c.convertToBlob({ type: 'image/png' })).arrayBuffer() }; });
async function altitudeEm({ lng, lat }) { const s = Math.sin(lat * Math.PI / 180), X = (lng + 180) / 360, Y = .5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI); for (const z of [9, 8]) { const n = 2 ** z, x = Math.floor(X * n), y = Math.floor(Y * n), d = await ladrilhoAlt(z, x, y); if (d) { const k = ((Math.floor((Y * n - y) * 256) + 2) * 260 + Math.floor((X * n - x) * 256) + 2) * 4; return d.data[k] * 256 + d.data[k + 1]; } } return 0; }

/* ================= mapa ================= */
const mapa = new maplibregl.Map({
  container: 'mapa', attributionControl: false, dragRotate: false, pitchWithRotate: false, touchPitch: false, renderWorldCopies: false, fadeDuration: 0, minZoom: 3.6, maxZoom: 12.6, maxPitch: 66,
  maxBounds: [[119, 20.8], [155.6, 51.2]], bounds: JAPAO, fitBoundsOptions: { padding: 30 }, clickTolerance: 5, doubleClickZoom: true, canvasContextAttributes: { antialias: true },
  style: { version: 8, sources: { mapa: { type: 'raster', tiles: ['nanquim://{z}/{x}/{y}/0'], tileSize: 512, minzoom: 3, maxzoom: 12 }, altura: { type: 'raster-dem', tiles: ['altura://{z}/{x}/{y}'], tileSize: 512, minzoom: 3, maxzoom: 9, encoding: 'terrarium' }, traco: { type: 'geojson', data: { type: 'FeatureCollection', features: [] } } },
    layers: [{ id: 'fundo', type: 'background', paint: { 'background-color': '#8a7049' } }, { id: 'mapa', type: 'raster', source: 'mapa', paint: { 'raster-fade-duration': 240 } },
      { id: 'traco-area', type: 'fill', source: 'traco', filter: ['==', '$type', 'Polygon'], paint: { 'fill-color': '#93300f', 'fill-opacity': .16 } },
      { id: 'traco-luz', type: 'line', source: 'traco', layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: { 'line-color': '#f6e9c6', 'line-width': 6, 'line-opacity': .7 } },
      { id: 'traco', type: 'line', source: 'traco', layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: { 'line-color': '#93300f', 'line-width': 2.6, 'line-dasharray': [2, 1.6] } }] },
});
mapa.touchZoomRotate.disableRotation(); mapa.keyboard.disableRotation();
if (M().vista) mapa.jumpTo(M().vista);
let tRep = 0; function repintar() { clearTimeout(tRep); tRep = setTimeout(() => { if (!mapa.getSource('mapa')) return; mapa.setPaintProperty('mapa', 'raster-fade-duration', 0); mapa.getSource('mapa').setTiles([`nanquim://{z}/{x}/{y}/${++versao}`]); mapa.once('idle', () => mapa.setPaintProperty('mapa', 'raster-fade-duration', 240)); }, 30); }
mapa.once('idle', () => { const c = $('#carregando'); c.classList.add('fim'); setTimeout(() => c.remove(), 600); });
setTimeout(() => $('#carregando')?.classList.add('fim'), 9000);
mapa.on('moveend', () => { const c = mapa.getCenter(); M().vista = { center: [c.lng, c.lat], zoom: mapa.getZoom() }; D.salvar(); });
mapa.on('error', e => { if (e.error?.name !== 'AbortError') console.error(e.error); });

/* ================= nomes naturais ================= */
const NS = 'http://www.w3.org/2000/svg', regua = document.createElement('canvas').getContext('2d');
await document.fonts.load('30px Uncial').catch(() => {});
function letreiro(texto, tam, rot, curva, esp = .02) {
  const linhas = texto.split('\n'); if (linhas.length > 1) return letreiro2(linhas, tam, rot, esp);
  regua.font = `${tam}px Uncial`; const larg = regua.measureText(texto).width + texto.length * tam * esp + 8, s = document.createElementNS(NS, 'svg'), h = tam * 1.5 + Math.abs(curva) * 2;
  s.setAttribute('class', 'nome-mapa'); s.setAttribute('width', larg); s.setAttribute('height', h); s.setAttribute('viewBox', `${-larg / 2} ${-h / 2} ${larg} ${h}`); s.style.transform = `rotate(${rot}deg)`;
  const id = 'c' + (++seq), d = document.createElementNS(NS, 'path'), y = tam * .32 + curva * .5; d.setAttribute('id', id); d.setAttribute('d', `M${-larg / 2} ${y}Q0 ${y - curva * 2} ${larg / 2} ${y}`); const df = document.createElementNS(NS, 'defs'); df.append(d); s.append(df);
  for (const cl of ['halo nevoa', 'halo', 'tx']) { const t = document.createElementNS(NS, 'text'); t.setAttribute('class', cl); t.setAttribute('font-size', tam); t.setAttribute('letter-spacing', tam * esp); t.setAttribute('text-anchor', 'middle');
    const alvo = curva ? document.createElementNS(NS, 'textPath') : t; if (curva) { alvo.setAttribute('href', '#' + id); alvo.setAttribute('startOffset', '50%'); t.append(alvo); } else t.setAttribute('y', tam * .32);
    texto.split(/(\s+)/).forEach(p => { if (!p.trim()) { alvo.append(document.createTextNode(' ')); return; } const maius = /^[A-ZÀ-Ý]/.test(p); if (!maius || cl !== 'tx') { const a = document.createElementNS(NS, 'tspan'); if (maius && cl !== 'tx') { const c = document.createElementNS(NS, 'tspan'); c.setAttribute('font-size', tam * 1.22); c.textContent = p[0]; alvo.append(c); a.textContent = p.slice(1); } else a.textContent = p; alvo.append(a); return; }
      const c = document.createElementNS(NS, 'tspan'); c.setAttribute('class', 'cap'); c.setAttribute('font-size', tam * 1.22); c.textContent = p[0]; const r = document.createElementNS(NS, 'tspan'); r.textContent = p.slice(1); alvo.append(c, r); });
    s.append(t); }
  s.larg = larg; return s;
}
function letreiro2(linhas, tam, rot, esp) {
  const partes = linhas.map(l => letreiro(l, tam, 0, 0, esp)), larg = Math.max(...partes.map(p => p.larg)), h = tam * 1.15, s = document.createElementNS(NS, 'svg'), H = h * linhas.length + tam * .4;
  s.setAttribute('class', 'nome-mapa'); s.setAttribute('width', larg); s.setAttribute('height', H); s.setAttribute('viewBox', `${-larg / 2} ${-H / 2} ${larg} ${H}`); s.style.transform = `rotate(${rot}deg)`;
  for (const cl of ['.nevoa', '.halo:not(.nevoa)', '.tx']) partes.forEach((p, i) => { const t = p.querySelector(cl); t.setAttribute('y', tam * .32 + (i - (linhas.length - 1) / 2) * h); s.append(t); });
  s.larg = larg; s.linhas = linhas.length; return s;
}
const nomes = new Map(), AGUA = new Set(['mar', 'ilha']), SECO = /^(hokkaido|honshu|shikoku|kyushu)-/;   // nomes que ficam sobre a água pedem clarão mais escuro
function montarNome(n) {
  const [id, orig, tipo, lng, lat, rot, tam, z0, z1, curva] = n, m = M().nomes[id]; nomes.get(id)?.marca?.remove(); if (m?.oculto) { nomes.set(id, { id, oculto: true }); return; }
  const texto = m?.texto || orig, e = el('div', { classe: `nm ${tipo}${AGUA.has(tipo) && !SECO.test(id) ? ' agua' : ''} oculto` }), s = letreiro(texto, tam, rot, curva, tipo === 'mar' || tipo === 'ilha' || tipo === 'terra' ? .09 : tipo === 'serra' ? .05 : .02); e.append(s);
  const pin = tipo === 'vulcao' || tipo === 'lago'; s.querySelector('.tx').addEventListener('click', ev => { ev.stopPropagation(); editarNome(n, ev); });
  const off = tipo === 'vulcao' ? [0, 14] : tipo === 'lago' ? [0, 12] : tipo === 'rio' ? [Math.sin(rot * Math.PI / 180) * 13, -Math.cos(rot * Math.PI / 180) * 13] : [0, 0];
  nomes.set(id, { id, n, texto, el: e, svg: s, z0, z1, tam, rot, tipo, larg: s.larg, p: [lng, lat], off, pin, prio: { terra: 9, mar: 8, ilha: 8, serra: 6, campo: 4, peninsula: 4, vulcao: tam >= 16 ? 7 : 3, lago: 3, rio: 3, mata: 3 }[tipo] * 100 + tam, marca: new maplibregl.Marker({ element: e, anchor: 'center', offset: off, opacityWhenCovered: .3 }).setLngLat([lng, lat]) });
}
NOMES.forEach(montarNome);
function editarNome(n, ev) {
  fecharCriar(); const [id, orig] = n, atual = M().nomes[id]?.texto || orig, campo = el('input', { type: 'text', valor: atual, maxlength: 60, 'aria-label': 'Novo nome' });
  const ok = () => { const t = campo.value.trim(); if (!t) return; if (t === orig) delete M().nomes[id]; else M().nomes[id] = { texto: t }; D.salvar(); montarNome(n); fecharCriar(); arrumar(); };
  const c = el('div', { classe: 'criar', id: 'criar' }, el('header', {}, el('div', {}, el('h2', {}, 'Nome no mapa'), atual !== orig && el('small', {}, `Hoje: ${orig}`)), el('button', { classe: 'fechar', 'aria-label': 'Fechar', onclick: fecharCriar }, icone('x'))),
    el('form', { onsubmit: e => { e.preventDefault(); ok(); } }, el('label', { classe: 'campo' }, campo), el('div', { classe: 'linha' }, el('button', { classe: 'bt cheio' }, 'Renomear'), el('button', { type: 'button', classe: 'bt', onclick: () => { M().nomes[id] = { oculto: true }; D.salvar(); montarNome(n); fecharCriar(); arrumar(); avisar('Nome ocultado.', 'Desfazer', () => { delete M().nomes[id]; D.salvar(); montarNome(n); arrumar(); }); } }, 'Ocultar'), M().nomes[id] && el('button', { type: 'button', classe: 'bt fraco', onclick: () => { campo.value = orig; ok(); } }, 'Voltar ao original'), el('button', { type: 'button', classe: 'bt fraco', onclick: () => { fecharCriar(); const r = mapa.getContainer().getBoundingClientRect(); criarAqui({ lngLat: mapa.unproject([ev.clientX - r.left, ev.clientY - r.top]), originalEvent: ev }); } }, 'Criar um lugar aqui'))));
  posicionar(c, ev.clientX, ev.clientY); campo.focus(); campo.select();
}
const VT = { 3: 24, 4: 27, 5: 32, 6: 38, 7: 50, 8: 72, 9: 104, 10: 140, 11: 84, 12: 110 };   // igual ao pintor: largura do vulcão por zoom
const peVulcao = (tam, z) => { const r = Math.max(3, Math.min(12, Math.round(z))), w = VT[r] * (.62 + .19 * (tam >= 16 ? 3 : tam >= 13 ? 2 : 1)) * 2 ** (z - r); return w * (r >= 11 ? .30 : w >= 66 ? .42 : .34) + 12; };
/* mostra só os nomes que cabem, do mais importante ao menos: símbolos, nomes dos lugares, domínios, nomes naturais */
function arrumar() {
  const z = mapa.getZoom(), W = mapa.getContainer().clientWidth, H = mapa.getContainer().clientHeight, postos = [], F = 3;
  const bate = cs => cs.some(c => postos.some(p => Math.abs(c[0] - p[0]) < c[2] + p[2] + F && Math.abs(c[1] - p[1]) < c[3] + p[3] + F));
  for (const q of ['.cartela', '.ferramentas', '.topo-dir', '.rodape-dir', '#painel', '#escala', '.busca', '#p-camadas', '#p-indice', '#p-arquivo']) { const r = $(q)?.getBoundingClientRect(); if (r?.width) postos.push([r.left + r.width / 2, r.top + r.height / 2, r.width / 2, r.height / 2]); }
  const ui = postos.length, vis = [];
  for (const l of lugares.values()) { const v = cam.lugares && z >= l.zmin; l.el.hidden = !v; if (!v) continue; const q = mapa.project(l.d.p); if (q.x < -120 || q.y < -120 || q.x > W + 120 || q.y > H + 120) continue; vis.push([l, q]); if (!l.texto) postos.push([q.x, q.y - l.lado * .12, l.lado * .40, l.lado * .42]); }
  vis.sort((a, b) => (b[0].d.id === aberto?.id) - (a[0].d.id === aberto?.id) || b[0].peso - a[0].peso);
  for (const [l, q] of vis) { const h = l.fs * .56, w = l.larg / 2 + 1, s = l.lado / 2, y = q.y - l.lado * .12; if (l.texto) { const c = [q.x, q.y, w, h], ok = !bate([c]); l.el.hidden = !ok; if (ok) postos.push(c); continue; }
    const P = { baixo: [q.x, y + s + h - 1, w, h], cima: [q.x, y - s - h + 2, w, h], dir: [q.x + s + w + 3, y, w, h], esq: [q.x - s - w - 3, y, w, h] }; let pos = 'nada'; for (const k in P) if (!bate([P[k]])) { pos = k; postos.push(P[k]); break; } if (pos === 'nada' && aberto?.id === l.d.id) pos = 'baixo'; l.el.dataset.pos = pos; }
  for (const n of rotulosD.values()) {
    let feito = null; if (z >= n.z0 && cam[{ reino: 'reinos', monstro: 'monstros', perigo: 'perigos' }[n.dom]]) { const a = n.rot * Math.PI / 180, cx = Math.cos(a), sx = Math.sin(a), pts = n.cand.map(p => [p, mapa.project(p)]).filter(([, q]) => q.x > 0 && q.y > 0 && q.x < W && q.y < H);
      busca: for (const esc of [1, .8]) for (const f of n.formas) { const L = f.larg * esc / 2, hh = n.tam * esc * (f.linhas > 1 ? 1.15 : .58), k = Math.max(1, Math.ceil(L / 14)); for (const [p, q] of pts) { const cs = []; for (let i = 0; i <= k; i++) { const t = -L + 2 * L * i / k; cs.push([q.x + cx * t, q.y + sx * t, Math.min(16, L), hh]); } if (cs.some(c => c[0] < 4 || c[0] > W - 4) || bate(cs)) continue; postos.push(...cs); feito = { p, f, esc }; break busca; } } }
    n.el.classList.toggle('oculto', !feito); if (feito) { n.marca.setLngLat(feito.p); for (const f of n.formas) f.svg.style.display = f === feito.f ? '' : 'none'; feito.f.svg.style.transform = `translate(0,0) rotate(${n.rot}deg) scale(${feito.esc})`; }
  }
  for (const n of [...nomes.values()].filter(n => n.el).sort((a, b) => b.prio - a.prio)) {
    let v = cam.nomes && z >= n.z0 && z < n.z1, esc = 1;
    if (v && n.tipo === 'vulcao') { n.off = [0, peVulcao(n.tam, z)]; n.marca.setOffset(n.off); }
    if (v) { const q = mapa.project(n.p), X = q.x + n.off[0], Y = q.y + n.off[1]; esc = 1 + .32 * Math.min(1, Math.max(0, (z - n.z0) / 3)); if (X < -300 || Y < -200 || X > W + 300 || Y > H + 200) v = false;
      else { const a = n.rot * Math.PI / 180, L = n.larg * esc / 2, k = Math.max(1, Math.ceil(n.larg * esc / 22)), cs = []; for (let i = 0; i <= k; i++) { const t = -L + 2 * L * i / k; cs.push([X + Math.cos(a) * t, Y + Math.sin(a) * t, 8 * esc, n.tam * esc * .5]); } if (bate(cs)) v = false; else postos.push(...cs); } }
    n.el.classList.toggle('oculto', !v); if (v) { if (!n.posto) { n.marca.addTo(mapa); n.posto = true; } n.svg.style.transform = `rotate(${n.rot}deg) scale(${esc.toFixed(3)})`; }
  }
  for (const e of enfeites) e.style.opacity = cam.enfeites && z < 7.4 ? .85 : 0;
  escala();
}
let qA = 0; const arrumarJa = () => { if (!qA) qA = requestAnimationFrame(() => { qA = 0; arrumar(); }); };
mapa.on('zoom', arrumarJa); mapa.on('moveend', arrumarJa);
const enfeites = [['junco1', 146.6, 39.2, 122], ['junco2', 133.4, 42.0, 112], ['nau', 138.6, 30.2, 104]].map(([i, x, y, w]) => { const e = el('img', { src: `assets/${i}.webp`, alt: '', style: `width:${w}px;pointer-events:none;transition:opacity .3s` }), c = el('div', { style: 'pointer-events:none;z-index:1' }, e); new maplibregl.Marker({ element: c }).setLngLat([x, y]).addTo(mapa); return e; });

/* ================= lugares ================= */
const lugares = new Map(), rotulosD = new Map(); let aberto = null;
const nomeRico = t => { const f = document.createDocumentFragment(); t.split(/(\s+)/).forEach(p => { if (/^[A-ZÀ-Ý]/.test(p)) f.append(el('i', {}, p[0]), p.slice(1)); else f.append(p); }); return f; };
function montarLugar(d) {
  lugares.get(d.id)?.marca.remove(); const T = LUGARES[d.tipo] || LUGARES.marco, lado = Math.round(T[1] * (d.tam || 1)), fs = Math.round((d.tipo === 'capital' ? 20 : d.tipo === 'cidade' ? 17 : d.tipo === 'texto' ? 22 : 15) * (.75 + .25 * (d.tam || 1)));
  const rot = el('span', { classe: 'rot', style: `font-size:${fs}px` }, nomeRico(d.nome || T[0])), e = el('div', { classe: 'marco', role: 'button', tabindex: 0, 'aria-label': d.nome || T[0] }, lado ? el('img', { src: simbolo(d.tipo), alt: '', style: `width:${lado}px;height:${lado}px` }) : null, rot);
  const abrir = ev => { ev.stopPropagation(); if (desenho) return; abrirLugar(d.id); }; e.addEventListener('click', abrir); e.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); abrir(ev); } }); e.addEventListener('dblclick', ev => ev.stopPropagation());
  const marca = new maplibregl.Marker({ element: e, anchor: 'center', offset: [0, lado ? -lado * .12 : 0], opacityWhenCovered: .35 }).setLngLat(d.p).addTo(mapa);
  marca.on('dragend', () => { const q = marca.getLngLat(); d.p = [q.lng, q.lat]; D.salvar(); arrumar(); if (aberto?.id === d.id) desenharPainel(); });
  regua.font = `${fs}px Uncial`; const v = { longe: 3, medio: 7, perto: 9 }[d.visivel]; if (aberto?.id === d.id) e.classList.add('aberto');
  e.dataset.pos = lado ? 'baixo' : 'so';
  lugares.set(d.id, { d, el: e, marca, lado: lado || fs, texto: !lado, fs, peso: (d.tipo === 'capital' ? 90 : d.tipo === 'texto' ? 80 : d.tipo === 'cidade' ? 70 : T[3] ? 50 : 30) + (d.tam || 1) * 5, larg: regua.measureText(d.nome || T[0]).width, zmin: v ?? T[2] });
}
const centro = pts => { let a = 0, x = 0, y = 0; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length], c = p[0] * q[1] - q[0] * p[1]; a += c; x += (p[0] + q[0]) * c; y += (p[1] + q[1]) * c; } return Math.abs(a) < 1e-9 ? pts[0] : [x / (3 * a), y / (3 * a)]; };
const dentro = ([x, y], pts) => { let r = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [c, d] = pts[j]; if ((b > y) !== (d > y) && x < (c - a) * (y - b) / (d - b) + a) r = !r; } return r; };
function montarRotuloD(d) {
  rotulosD.get(d.id)?.marca.remove(); const xs = d.pts.map(p => p[0]), ys = d.pts.map(p => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys), larg = x1 - x0, tam = Math.max(16, Math.min(30, 14 + larg * 3.2)), nome = d.nome || DOMINIOS[d.tipo].nome, rot = d.rot || 0;
  const e = el('div', { classe: 'nm reino' }), abre = v => { v.querySelectorAll('.tx').forEach(t => t.addEventListener('click', ev => { ev.stopPropagation(); if (!desenho) abrirDominio(d.id); })); return v; }, v1 = abre(letreiro(nome, tam, rot, 0, .07)), pal = nome.split(' '), formas = [{ svg: v1, larg: v1.larg, linhas: 1 }];
  if (pal.length > 1) { let m = 1, dif = 1e9; for (let i = 1; i < pal.length; i++) { if (/^(da|de|do|das|dos|e)$/i.test(pal[i - 1])) continue; const q = Math.abs(pal.slice(0, i).join(' ').length - pal.slice(i).join(' ').length); if (q < dif) { dif = q; m = i; } } const v2 = abre(letreiro(pal.slice(0, m).join(' ') + '\n' + pal.slice(m).join(' '), tam, rot, 0, .07)); formas.push({ svg: v2, larg: v2.larg, linhas: 2 }); }
  formas.forEach(f => e.append(f.svg)); const c = centro(d.pts), cand = [c]; for (let i = 1; i < 12; i++) for (let j = 1; j < 12; j++) { const p = [x0 + (x1 - x0) * i / 12, y0 + (y1 - y0) * j / 12]; if (dentro(p, d.pts)) cand.push(p); }
  cand.sort((a, b) => Math.hypot(a[0] - c[0], (a[1] - c[1]) * 1.6) - Math.hypot(b[0] - c[0], (b[1] - c[1]) * 1.6));
  const marca = new maplibregl.Marker({ element: e }).setLngLat(c).addTo(mapa); rotulosD.set(d.id, { el: e, formas, marca, cand, tam, rot, dom: d.tipo, z0: Math.max(3, Math.min(8, 6.2 - Math.log2(Math.max(.15, larg) / 2))) });
}
M().lugares.forEach(montarLugar); M().dominios.forEach(montarRotuloD); enviarMundo();

/* ================= criar lugar ================= */
function posicionar(c, x, y) { document.body.append(c); const r = c.getBoundingClientRect(); c.style.left = Math.max(12, Math.min(innerWidth - r.width - 12, x + 18)) + 'px'; c.style.top = Math.max(12, Math.min(innerHeight - r.height - 12, y - r.height / 2)) + 'px'; }
let alvo = null; function fecharCriar() { $('#criar')?.remove(); alvo?.remove(); alvo = null; }
const coord = ({ lng, lat }) => `${nf(Math.abs(lat), 2)}° ${lat >= 0 ? 'N' : 'S'}, ${nf(Math.abs(lng), 2)}° ${lng >= 0 ? 'L' : 'O'}`;
async function criarAqui(ev) {
  if (!$('#criar') && fecharMenus()) return; if ($('#criar')) { fecharCriar(); return; }
  const p = ev.lngLat; const a = el('div', { classe: 'alvo' }, icone('x')); alvo = new maplibregl.Marker({ element: a }).setLngLat(p).addTo(mapa);
  const dom = M().dominios.filter(d => dentro([p.lng, p.lat], d.pts)), info = el('small', {}, coord(p));
  const c = el('div', { classe: 'criar', id: 'criar', role: 'dialog', 'aria-label': 'Criar lugar' }, el('header', {}, el('div', {}, el('h2', {}, 'O que existe aqui?'), info), el('button', { classe: 'fechar', 'aria-label': 'Fechar', onclick: fecharCriar }, icone('x'))),
    el('div', { classe: 'tipos' }, Object.entries(LUGARES).map(([k, t]) => el('button', { onclick: () => novoLugar(k, p) }, k === 'texto' ? el('b', { style: 'font:26px/38px Uncial;color:var(--ferrugem)' }, 'A') : el('img', { src: simbolo(k), alt: '' }), t[0]))),
    dom.length ? el('div', { classe: 'linha' }, dom.map(d => el('button', { classe: 'bt fraco', onclick: () => { fecharCriar(); abrirDominio(d.id); } }, `Abrir ${d.nome || DOMINIOS[d.tipo].nome}`))) : null);
  posicionar(c, ev.originalEvent.clientX, ev.originalEvent.clientY); const h = await altitudeEm(p); info.textContent = `${coord(p)}${h > 0 ? `, ${nf(h)} m de altitude` : ', no mar'}`;
}
function novoLugar(tipo, p) { const d = { id: D.novoId(), tipo, nome: '', p: [p.lng, p.lat], resumo: '', notas: '', segredos: '', npcs: [], locais: [], ganchos: [] }; M().lugares.push(d); D.salvar(); fecharCriar(); montarLugar(d); if (!cam.lugares) ligar('lugares', true); abrirLugar(d.id, true); arrumar(); }
mapa.on('click', ev => { if (desenho) { desenho.clique(ev.lngLat); return; } criarAqui(ev); });
mapa.on('dragstart', fecharCriar); mapa.on('zoomstart', fecharCriar);

/* ================= desenho: domínio, rota, medida ================= */
let desenho = null, contorno = null;
const linhaGeo = (pts, area) => ({ type: 'FeatureCollection', features: pts.length < 2 ? [] : [area && pts.length > 2 ? { type: 'Feature', properties: {}, geometry: { type: 'Polygon', coordinates: [[...pts, pts[0]]] } } : { type: 'Feature', properties: {}, geometry: { type: 'LineString', coordinates: pts } }] });
const mostrarTraco = (pts, area) => mapa.getSource('traco')?.setData(linhaGeo(pts, area));
const compr = pts => { let s = 0; for (let i = 1; i < pts.length; i++) s += new maplibregl.LngLat(...pts[i - 1]).distanceTo(new maplibregl.LngLat(...pts[i])); return s / 1000; };
const viagem = (km, mar) => { const d = v => { const n = km / v; return n < 1 ? 'menos de 1 dia' : `${nf(n, 1)} dias`; }; return mar ? `${nf(km)} km, ${d(77)} de navio` : `${nf(km)} km, ${d(38)} a pé`; };
function ferramenta(f) {
  fimContorno(); encerrarDesenho(); fecharCriar(); document.querySelectorAll('.ferramentas button').forEach(b => b.classList.toggle('ativo', b.dataset.ferr === f)); if (f === 'ponto') return; fecharMenus(); fecharPainel();
  const pts = [], area = f === 'area', texto = el('span', {}), fx = $('#faixa'); corpo.classList.add('desenhando'); mapa.doubleClickZoom.disable();
  const min = area ? 3 : 2, dizer = () => { texto.textContent = f === 'medir' ? (pts.length > 1 ? `${viagem(compr(pts))} (${nf(compr(pts) / 77, 1)} de navio)` : 'Clique nos pontos do caminho para medir.') : pts.length < min ? (area ? 'Clique em volta do território para marcar a fronteira.' : 'Clique ao longo do caminho.') : `${pts.length} pontos${area ? '' : ', ' + viagem(compr(pts))}`; ok.hidden = f === 'medir' || pts.length < min; volta.hidden = !pts.length; };
  const ok = el('button', { classe: 'bt cheio', onclick: () => fim() }, 'Concluir'), volta = el('button', { classe: 'bt', onclick: () => { pts.pop(); mostrarTraco(pts, area); dizer(); } }, 'Voltar um ponto'), sair = el('button', { classe: 'bt fraco', onclick: () => ferramenta('ponto') }, f === 'medir' ? 'Fechar' : 'Cancelar');
  const fim = () => { if (pts.length < min) return; if (f === 'medir') return; const p2 = pts.slice(); ferramenta('ponto'); area ? novoDominio(p2) : novaRota(p2); };
  const mover = ev => { if (pts.length) mostrarTraco([...pts, [ev.lngLat.lng, ev.lngLat.lat]], area); }; mapa.on('mousemove', mover);
  desenho = { clique: q => { const u = pts.at(-1); if (u) { const a = mapa.project(u), b = mapa.project(q); if (Math.hypot(a.x - b.x, a.y - b.y) < 6) { fim(); return; } } pts.push([q.lng, q.lat]); mostrarTraco(pts, area); dizer(); }, fim, volta: () => volta.click(), sair: () => mapa.off('mousemove', mover) };
  fx.replaceChildren(texto, volta, ok, sair); fx.hidden = false; dizer();
}
function encerrarDesenho() { if (!desenho) return; desenho.sair(); desenho = null; corpo.classList.remove('desenhando'); $('#faixa').hidden = true; mostrarTraco([]); mapa.doubleClickZoom.enable(); }
document.querySelectorAll('.ferramentas button').forEach(b => b.addEventListener('click', () => ferramenta(b.dataset.ferr)));
const mudouMundo = () => { D.salvar(); enviarMundo(); repintar(); };
function novoDominio(pts) { const usados = M().dominios.length, d = { id: D.novoId(), tipo: 'reino', nome: '', cor: CORES[usados % CORES.length], pts, notas: '', segredos: '', npcs: [], ganchos: [] }; M().dominios.push(d); if (!cam.reinos) ligar('reinos', true); montarRotuloD(d); mudouMundo(); abrirDominio(d.id, true); arrumar(); }
function novaRota(pts) { const r = { id: D.novoId(), tipo: 'estrada', nome: '', pts, notas: '' }; M().rotas.push(r); if (!cam.rotas) ligar('rotas', true); mudouMundo(); abrirRota(r.id, true); }
function editarContorno(o, area) {
  fimContorno(); const marcas = [], fx = $('#faixa'); const refaz = () => { marcas.splice(0).forEach(m => m.remove()); mostrarTraco(o.pts, area); o.pts.forEach((p, i) => { const e = el('div', { classe: 'vert', title: 'Arraste para mover. Clique duplo remove.' }), m = new maplibregl.Marker({ element: e, draggable: true }).setLngLat(p).addTo(mapa); m.on('drag', () => { const q = m.getLngLat(); o.pts[i] = [q.lng, q.lat]; mostrarTraco(o.pts, area); }); m.on('dragend', refaz); e.addEventListener('click', ev => ev.stopPropagation()); e.addEventListener('dblclick', ev => { ev.stopPropagation(); if (o.pts.length > (area ? 3 : 2)) { o.pts.splice(i, 1); refaz(); } }); marcas.push(m);
    if (area || i < o.pts.length - 1) { const q = o.pts[(i + 1) % o.pts.length], h = el('div', { classe: 'vert meio', title: 'Arraste para criar um ponto' }), n = new maplibregl.Marker({ element: h, draggable: true }).setLngLat([(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]).addTo(mapa); let novo = false; h.addEventListener('click', ev => ev.stopPropagation()); n.on('drag', () => { const k = n.getLngLat(); if (!novo) { o.pts.splice(i + 1, 0, [k.lng, k.lat]); novo = true; } else o.pts[i + 1] = [k.lng, k.lat]; mostrarTraco(o.pts, area); }); n.on('dragend', refaz); marcas.push(n); } }); };
  contorno = { fim: () => { marcas.forEach(m => m.remove()); mostrarTraco([]); fx.hidden = true; if (area) montarRotuloD(o); mudouMundo(); arrumar(); } }; desenho = { clique() {}, fim: fimContorno, volta() {}, sair() {} };
  fx.replaceChildren(el('span', {}, 'Arraste os pontos. Clique duplo num ponto remove.'), el('button', { classe: 'bt cheio', onclick: fimContorno }, 'Pronto')); fx.hidden = false; refaz();
}
function fimContorno() { if (!contorno) return; const c = contorno; contorno = null; desenho = null; c.fim(); }
addEventListener('keydown', e => { const digita = /INPUT|TEXTAREA|SELECT/.test(e.target.tagName); if (e.key === 'Escape') { if (desenho) ferramenta('ponto'); else if ($('#criar')) fecharCriar(); else if (!fecharMenus()) fecharPainel(); } else if (desenho && !digita && e.key === 'Enter') desenho.fim(); else if (desenho && !digita && e.key === 'Backspace') desenho.volta(); });

/* ================= caderno ================= */
const painel = $('#painel'); let aba = 'notas';
const POVO = new Set(Object.keys(LUGARES).filter(k => LUGARES[k][3]));
const cresce = t => t;
const campo = (rot, o, k, { area, grande, ph, muda } = {}) => { const i = el(area ? 'textarea' : 'input', { type: area ? null : 'text', classe: grande ? 'grande' : null, placeholder: ph, valor: o[k] || '', oninput: e => { o[k] = e.target.value; D.salvar(); muda?.(); } }); return el('label', { classe: 'campo' }, el('span', {}, rot), i); };
function fecharPainel() { if (aberto) { lugares.get(aberto.id)?.el.classList.remove('aberto'); lugares.get(aberto.id)?.marca.setDraggable(false); } aberto = null; painel.hidden = true; corpo.classList.remove('com-painel'); arrumarJa(); }
function abrir(tipo, id, foco) { fecharCriar(); fecharMenus(); if (contorno) fimContorno(); if (aberto?.id !== id) { fecharPainel(); aba = 'notas'; } aberto = { tipo, id }; lugares.get(id)?.el.classList.add('aberto'); painel.hidden = false; corpo.classList.add('com-painel'); desenharPainel(); arrumarJa(); if (foco) painel.querySelector('.nome')?.focus(); }
const abrirLugar = (id, f) => abrir('lugar', id, f), abrirDominio = (id, f) => abrir('dominio', id, f), abrirRota = (id, f) => abrir('rota', id, f);
const acha = () => M()[{ lugar: 'lugares', dominio: 'dominios', rota: 'rotas' }[aberto.tipo]].find(x => x.id === aberto.id);
function apagar(o) { const { tipo } = aberto, l = M()[{ lugar: 'lugares', dominio: 'dominios', rota: 'rotas' }[tipo]], i = l.indexOf(o); l.splice(i, 1); const nome = o.nome || 'Sem nome'; fecharPainel(); if (tipo === 'lugar') { lugares.get(o.id).marca.remove(); lugares.delete(o.id); D.salvar(); } else { if (tipo === 'dominio') { rotulosD.get(o.id).marca.remove(); rotulosD.delete(o.id); } mudouMundo(); } arrumar();
  avisar(`${nome} foi apagado.`, 'Desfazer', () => { l.splice(i, 0, o); if (tipo === 'lugar') { montarLugar(o); D.salvar(); } else { if (tipo === 'dominio') montarRotuloD(o); mudouMundo(); } arrumar(); }); }
function escolherImagem(o, k, lado, feito) { const i = el('input', { type: 'file', accept: 'image/*', onchange: async () => { try { o[k] = await D.imagem(i.files[0], lado); D.salvar(); feito(); } catch { avisar('Não consegui abrir essa imagem. Tente um arquivo JPG, PNG ou WebP.'); } } }); i.click(); }

function desenharPainel() {
  const o = acha(); if (!o) { fecharPainel(); return; } const t = aberto.tipo, topo = painel.querySelector('.corpo')?.scrollTop || 0;
  const nome = el('textarea', { classe: 'nome', rows: 1, maxlength: 70, placeholder: 'Dê um nome', 'aria-label': 'Nome', oninput: e => { o.nome = e.target.value.replace(/\n/g, ''); D.salvar(); if (t === 'lugar') montarLugar(o); if (t === 'dominio') montarRotuloD(o); arrumarJa(); }, onkeydown: e => { if (e.key === 'Enter') { e.preventDefault(); e.target.blur(); } } }); nome.value = o.nome || '';
  const sub = el('div', { classe: 'sub' }); let ic;
  if (t === 'lugar') { ic = el('button', { classe: 'icone', title: 'Trocar o símbolo', onclick: () => { aba = 'mapa'; desenharPainel(); } }, o.tipo === 'texto' ? el('b', { style: 'font:34px Uncial;color:var(--ferrugem)' }, 'A') : el('img', { src: simbolo(o.tipo), alt: '' })); const dom = M().dominios.filter(d => dentro(o.p, d.pts)); sub.append(el('span', {}, LUGARES[o.tipo][0]), ...dom.map(d => el('button', { classe: 'elo', style: 'text-decoration:underline;text-underline-offset:3px', onclick: () => abrirDominio(d.id) }, d.nome || DOMINIOS[d.tipo].nome))); altitudeEm({ lng: o.p[0], lat: o.p[1] }).then(h => h > 0 && sub.append(el('span', {}, `${nf(h)} m`))); }
  if (t === 'dominio') { ic = el('div', { classe: 'icone' }, el('span', { style: `width:44px;height:44px;border-radius:50%;border:2px solid var(--tinta);background:${o.cor}` })); sub.append(DOMINIOS[o.tipo].nome); }
  if (t === 'rota') { ic = el('div', { classe: 'icone' }, icone('rota')); sub.append(`${ROTAS[o.tipo]}, ${viagem(compr(o.pts), o.tipo === 'maritima')}`); }
  const conta = l => l?.length ? el('sup', {}, l.length) : null, abas = t === 'rota' ? [['notas', 'Notas'], ['mapa', 'No mapa']] : [['notas', 'Notas'], ['npcs', 'NPCs', o.npcs], ...(t === 'lugar' ? [['locais', 'Locais', o.locais]] : []), ['ganchos', 'Ganchos', o.ganchos?.filter(g => !g.feito)], ['segredos', 'Segredos'], ['mapa', 'No mapa']];
  if (!abas.some(a => a[0] === aba)) aba = 'notas';
  const c = el('div', { classe: 'corpo', role: 'tabpanel' }, ({ notas: abaNotas, npcs: abaNpcs, locais: abaLocais, ganchos: abaGanchos, segredos: abaSegredos, mapa: abaMapa })[aba](o, t));
  painel.replaceChildren(el('div', { classe: 'painel-topo' }, ic, el('div', {}, nome, sub), el('button', { classe: 'fechar', 'aria-label': 'Fechar', onclick: fecharPainel }, icone('x'))), el('div', { classe: 'abas', role: 'tablist' }, abas.map(([k, r, l]) => el('button', { role: 'tab', 'aria-selected': String(k === aba), onclick: () => { aba = k; desenharPainel(); } }, r, conta(l)))), c); c.scrollTop = topo;
}
const abaNotas = (o, t) => [o.img && el('img', { classe: 'gravura', src: o.img, alt: `Imagem de ${o.nome || 'lugar'}` }), t === 'lugar' && POVO.has(o.tipo) || t === 'dominio' ? el('div', { classe: 'duplo' }, campo(t === 'dominio' && o.tipo === 'monstro' ? 'Quem manda aqui' : 'Quem governa', o, 'governo'), campo(t === 'dominio' ? 'Povo' : 'População', o, 'povo')) : null, t !== 'rota' && campo('Em uma frase', o, 'resumo', { ph: 'O que os jogadores notam primeiro' }), campo('Notas', o, 'notas', { area: true, grande: true, ph: t === 'rota' ? 'Perigos, pousos, pedágios' : 'História, clima, costumes, o que está acontecendo agora' }),
  t !== 'rota' && el('div', { classe: 'linha' }, el('button', { classe: 'bt', onclick: () => escolherImagem(o, 'img', 1100, desenharPainel) }, o.img ? 'Trocar imagem' : 'Pôr uma imagem'), o.img && el('button', { classe: 'bt fraco', onclick: () => { delete o.img; D.salvar(); desenharPainel(); } }, 'Tirar imagem')),
  t === 'dominio' && (() => { const l = M().lugares.filter(p => dentro(p.p, o.pts)); return l.length ? [el('h3', {}, 'Lugares neste domínio'), listaLugares(l)] : null; })()].flat();
function abaNpcs(o) { o.npcs ||= []; const novo = () => { const n = { id: D.novoId(), nome: '', papel: '', atitude: ATITUDES[0] }; o.npcs.push(n); D.salvar(); desenharPainel(); const f = painel.querySelector('.ficha:last-of-type'); f.open = true; f.querySelector('input').focus(); f.scrollIntoView({ block: 'nearest' }); };
  return [!o.npcs.length && el('p', { classe: 'vazio' }, 'Ninguém mora aqui ainda.'), ...o.npcs.map(n => { const b = el('b', {}, n.nome || 'Sem nome'), s = el('small', {}), rt = () => { b.textContent = n.nome || 'Sem nome'; s.textContent = [n.papel, n.povo, n.atitude !== ATITUDES[0] && n.atitude].filter(Boolean).join(', ') || 'Sem descrição'; if (!n.img) r.textContent = (n.nome || '?')[0]; }, r = n.img ? el('img', { classe: 'retrato', src: n.img, alt: '' }) : el('span', { classe: 'retrato' }); rt();
    return el('details', { classe: 'ficha', 'data-id': n.id }, el('summary', {}, r, el('span', {}, b, s)), el('div', { classe: 'ficha-corpo' }, n.img && el('img', { classe: 'gravura', src: n.img, alt: '' }), el('div', { classe: 'duplo' }, campo('Nome', n, 'nome', { muda: rt }), campo('Papel', n, 'papel', { muda: rt, ph: 'Ferreira, daimyo, ladrão' }), campo('Povo e classe', n, 'povo', { muda: rt }), el('label', { classe: 'campo' }, el('span', {}, 'Atitude'), el('select', { onchange: e => { n.atitude = e.target.value; D.salvar(); rt(); } }, ATITUDES.map(a => el('option', { selected: a === n.atitude }, a))))), campo('Aparência e jeito', n, 'jeito', { area: true }), campo('O que quer', n, 'quer', { area: true }), campo('Segredo', n, 'segredo', { area: true }),
      el('div', { classe: 'linha' }, el('button', { classe: 'bt', onclick: () => escolherImagem(n, 'img', 700, () => { desenharPainel(); painel.querySelector(`[data-id="${n.id}"]`).open = true; }) }, n.img ? 'Trocar retrato' : 'Pôr retrato'), el('button', { classe: 'bt fraco perigo', onclick: () => tirar(o.npcs, n) }, 'Apagar NPC')))); }), el('div', { classe: 'linha' }, el('button', { classe: 'bt cheio', onclick: novo }, 'Novo NPC'))]; }
function tirar(l, x) { const i = l.indexOf(x); l.splice(i, 1); D.salvar(); desenharPainel(); avisar(`${x.nome || x.texto || 'Item'} foi apagado.`, 'Desfazer', () => { l.splice(i, 0, x); D.salvar(); if (aberto) desenharPainel(); }); }
function abaLocais(o) { o.locais ||= []; return [!o.locais.length && el('p', { classe: 'vazio' }, 'Tavernas, lojas, templos, becos: o que há dentro deste lugar.'), ...o.locais.map(n => { const b = el('b', {}, n.nome || 'Sem nome'), s = el('small', {}, (n.texto || '').slice(0, 60)); return el('details', { classe: 'ficha', 'data-id': n.id }, el('summary', {}, el('span', { classe: 'retrato' }, (n.nome || '?')[0]), el('span', {}, b, s)), el('div', { classe: 'ficha-corpo' }, campo('Nome', n, 'nome', { muda: () => { b.textContent = n.nome || 'Sem nome'; } }), campo('Descrição', n, 'texto', { area: true, muda: () => { s.textContent = n.texto.slice(0, 60); } }), el('div', { classe: 'linha' }, el('button', { classe: 'bt fraco perigo', onclick: () => tirar(o.locais, n) }, 'Apagar local')))); }), el('div', { classe: 'linha' }, el('button', { classe: 'bt cheio', onclick: () => { o.locais.push({ id: D.novoId(), nome: '', texto: '' }); D.salvar(); desenharPainel(); const f = painel.querySelector('.ficha:last-of-type'); f.open = true; f.querySelector('input').focus(); } }, 'Novo local'))]; }
function abaGanchos(o) { o.ganchos ||= []; return [!o.ganchos.length && el('p', { classe: 'vazio' }, 'Boatos, missões e problemas que puxam os jogadores para cá.'), ...o.ganchos.map(g => { const l = el('div', { classe: 'gancho' + (g.feito ? ' feito' : '') }); const tx = el('textarea', { rows: 1, 'aria-label': 'Gancho', oninput: e => { g.texto = e.target.value; D.salvar(); } }); tx.value = g.texto || ''; l.append(el('label', { classe: 'camada', title: 'Resolvido' }, el('input', { type: 'checkbox', marcado: g.feito, 'aria-label': 'Resolvido', onchange: e => { g.feito = e.target.checked; D.salvar(); l.classList.toggle('feito', g.feito); } })), tx, el('button', { classe: 'fechar', 'aria-label': 'Apagar gancho', onclick: () => tirar(o.ganchos, g) }, icone('x'))); return l; }), el('div', { classe: 'linha' }, el('button', { classe: 'bt cheio', onclick: () => { o.ganchos.push({ texto: '', feito: false }); D.salvar(); desenharPainel(); [...painel.querySelectorAll('.gancho textarea')].at(-1).focus(); } }, 'Novo gancho'))]; }
const abaSegredos = o => [campo('Só o Mestre sabe', o, 'segredos', { area: true, grande: true, ph: 'O que está por trás de tudo' })];
function abaMapa(o, t) {
  const fim = el('div', { classe: 'linha' }, el('button', { classe: 'bt fraco perigo', onclick: () => apagar(o) }, t === 'lugar' ? 'Apagar lugar' : t === 'dominio' ? 'Apagar domínio' : 'Apagar rota'));
  const radio = (rot, k, ops, f) => el('label', { classe: 'campo' }, el('span', {}, rot), el('select', { onchange: e => { o[k] = e.target.value; f(); } }, ops.map(([v, r]) => el('option', { value: v, selected: v === o[k] }, r))));
  if (t === 'lugar') { const mk = lugares.get(o.id), refaz = () => { D.salvar(); montarLugar(o); arrumar(); }; return [el('div', { classe: 'campo' }, el('span', {}, 'Símbolo'), el('div', { classe: 'tipos' }, Object.entries(LUGARES).map(([k, T]) => el('button', { classe: k === o.tipo ? 'ativo' : null, onclick: () => { o.tipo = k; refaz(); desenharPainel(); } }, k === 'texto' ? el('b', { style: 'font:26px/38px Uncial;color:var(--ferrugem)' }, 'A') : el('img', { src: simbolo(k), alt: '' }), T[0])))),
    el('label', { classe: 'campo' }, el('span', {}, 'Tamanho'), el('input', { type: 'range', min: .6, max: 2, step: .1, valor: o.tam || 1, oninput: e => { o.tam = +e.target.value; refaz(); } })), radio('Aparece no mapa', 'visivel', [['', 'Conforme o tipo'], ['longe', 'Sempre'], ['medio', 'Da distância média em diante'], ['perto', 'Só de perto']], refaz),
    el('div', { classe: 'linha' }, el('button', { classe: 'bt', onclick: e => { const m = lugares.get(o.id).marca, l = !m.isDraggable(); m.setDraggable(l); e.target.textContent = l ? 'Fixar aqui' : 'Mover no mapa'; if (l) avisar('Arraste o símbolo até o lugar certo.'); } }, mk.marca.isDraggable() ? 'Fixar aqui' : 'Mover no mapa')), fim]; }
  if (t === 'dominio') { const refaz = () => { montarRotuloD(o); mudouMundo(); arrumar(); desenharPainel(); }; return [radio('Tipo', 'tipo', Object.entries(DOMINIOS).map(([k, v]) => [k, v.nome]), refaz), el('div', { classe: 'campo' }, el('span', {}, 'Cor'), el('div', { classe: 'cores' }, CORES.map(c => el('button', { classe: c === o.cor ? 'ativo' : null, style: `background:${c}`, 'aria-label': `Cor ${c}`, onclick: () => { o.cor = c; refaz(); } })))), el('label', { classe: 'camada' }, el('input', { type: 'checkbox', marcado: o.mar, onchange: e => { o.mar = e.target.checked; refaz(); } }), el('span', {}, 'Avança sobre o mar', el('small', {}, 'Desligado, o domínio para na costa'))), el('label', { classe: 'campo', style: 'margin-top:12px' }, el('span', {}, 'Inclinação do nome'), el('input', { type: 'range', min: -80, max: 80, step: 5, valor: o.rot || 0, oninput: e => { o.rot = +e.target.value; D.salvar(); montarRotuloD(o); arrumar(); } })), el('div', { classe: 'linha' }, el('button', { classe: 'bt', onclick: () => editarContorno(o, true) }, 'Ajustar a fronteira')), fim]; }
  return [radio('Tipo', 'tipo', Object.entries(ROTAS), () => { mudouMundo(); desenharPainel(); }), el('div', { classe: 'linha' }, el('button', { classe: 'bt', onclick: () => editarContorno(o, false) }, 'Ajustar o caminho')), fim];
}

/* ================= menus ================= */
const menus = { camadas: desenharCamadas, indice: desenharIndice, arquivo: desenharArquivo };
function fecharMenus() { let f = false; for (const k in menus) { if (!$('#p-' + k).hidden) { $('#p-' + k).hidden = true; $('#bt-' + k).setAttribute('aria-expanded', 'false'); f = true; } } $('#resultados').hidden = true; if (f) arrumarJa(); return f; }
for (const k in menus) $('#bt-' + k).addEventListener('click', () => { const ab = $('#p-' + k).hidden; fecharMenus(); fecharCriar(); if (ab) { fecharPainel(); menus[k](); $('#p-' + k).hidden = false; $('#bt-' + k).setAttribute('aria-expanded', 'true'); arrumarJa(); } });
const PINTADAS = new Set(['relevo', 'montanhas', 'vulcoes', 'rios', 'florestas', 'campos', 'altitude', 'reinos', 'monstros', 'perigos', 'rotas']);
function ligar(k, v) { cam[k] = v ? 1 : 0; M().camadas[k] = cam[k]; D.salvar(); if (PINTADAS.has(k)) repintar(); arrumar(); if (!$('#p-camadas').hidden) desenharCamadas(); }
function desenharCamadas() { $('#p-camadas').replaceChildren(el('h2', {}, 'Camadas'), ...CAMADAS.flatMap(([g, l]) => [el('h3', {}, g), ...l.map(([k, r, , s]) => el('label', { classe: 'camada' }, el('input', { type: 'checkbox', marcado: !!cam[k], onchange: e => ligar(k, e.target.checked) }), el('span', {}, r, s && el('small', {}, s))))])); }
const irPara = p => mapa.flyTo({ center: p, zoom: Math.max(mapa.getZoom(), 8.2), duration: 1400, padding: innerWidth > 900 ? { right: 440 } : { bottom: innerHeight * .5 } });
const listaLugares = l => el('div', { classe: 'lista' }, l.map(o => el('button', { onclick: () => { irPara(o.p); abrirLugar(o.id); } }, o.tipo === 'texto' ? el('b', { style: 'width:34px;text-align:center;font:22px Uncial;color:var(--ferrugem)' }, 'A') : el('img', { src: simbolo(o.tipo), alt: '' }), el('span', {}, o.nome || 'Sem nome', el('small', {}, o.resumo || LUGARES[o.tipo][0])))));
function desenharIndice() { const p = $('#p-indice'), m = M(), ord = l => [...l].sort((a, b) => (a.nome || '~').localeCompare(b.nome || '~', 'pt')); const f = [el('h2', {}, 'Índice')];
  if (!m.lugares.length && !m.dominios.length && !m.rotas.length) f.push(el('p', { classe: 'vazio' }, 'O mundo ainda está vazio. Clique em qualquer ponto do mapa para criar o primeiro lugar.'));
  if (m.lugares.length) f.push(el('h3', {}, `Lugares (${m.lugares.length})`), listaLugares(ord(m.lugares)));
  for (const k in DOMINIOS) { const l = ord(m.dominios.filter(d => d.tipo === k)); if (l.length) f.push(el('h3', {}, DOMINIOS[k].plural), el('div', { classe: 'lista' }, l.map(d => el('button', { onclick: () => { verTraco(d.pts); abrirDominio(d.id); } }, el('span', { classe: 'cor', style: `background:${d.cor}` }), el('span', {}, d.nome || 'Sem nome', d.resumo && el('small', {}, d.resumo)))))); }
  if (m.rotas.length) f.push(el('h3', {}, 'Rotas'), el('div', { classe: 'lista' }, ord(m.rotas).map(r => el('button', { onclick: () => { verTraco(r.pts); abrirRota(r.id); } }, el('span', {}, r.nome || 'Sem nome', el('small', {}, `${ROTAS[r.tipo]}, ${viagem(compr(r.pts), r.tipo === 'maritima')}`))))));
  const np = [...m.lugares, ...m.dominios].flatMap(o => (o.npcs || []).map(n => [n, o])); if (np.length) f.push(el('h3', {}, `NPCs (${np.length})`), el('div', { classe: 'lista' }, np.sort((a, b) => (a[0].nome || '~').localeCompare(b[0].nome || '~', 'pt')).map(([n, o]) => el('button', { onclick: () => abrirNpc(n, o) }, n.img ? el('img', { classe: 'retrato', src: n.img, alt: '', style: 'width:34px;height:34px;object-fit:cover' }) : el('span', { classe: 'retrato', style: 'width:34px;height:34px;font-size:16px' }, (n.nome || '?')[0]), el('span', {}, n.nome || 'Sem nome', el('small', {}, [n.papel, o.nome].filter(Boolean).join(', ')))))));
  p.replaceChildren(...f); }
const verTraco = pts => { const b = pts.reduce((b, p) => b.extend(p), new maplibregl.LngLatBounds(pts[0], pts[0])); mapa.fitBounds(b, { padding: { top: 90, left: 110, bottom: 60, right: innerWidth > 900 ? 500 : 60 }, maxZoom: 9 }); };
function abrirNpc(n, o) { const lug = M().lugares.includes(o); if (lug) irPara(o.p); else verTraco(o.pts); (lug ? abrirLugar : abrirDominio)(o.id); aba = 'npcs'; desenharPainel(); const f = painel.querySelector(`[data-id="${n.id}"]`); f.open = true; f.scrollIntoView({ block: 'nearest' }); }
function desenharArquivo() {
  const ocultos = Object.values(M().nomes).filter(n => n.oculto).length, abrirArq = el('input', { type: 'file', accept: '.json,application/json', hidden: true, onchange: async () => { let m; try { m = JSON.parse(await abrirArq.files[0].text()); } catch { m = null; } if (!D.validar(m)) { avisar('Esse arquivo não é uma cópia da campanha.'); return; } const antes = structuredClone(M()); await D.trocar(m); remontar(); avisar('Campanha aberta.', 'Voltar à anterior', async () => { await D.trocar(antes); remontar(); }); } });
  $('#p-arquivo').replaceChildren(...[el('h2', {}, 'Arquivo'), el('p', { classe: 'vazio' }, 'A campanha fica guardada neste navegador. Baixe uma cópia para levar a outro aparelho ou para ter segurança.'), el('div', { classe: 'linha' }, el('button', { classe: 'bt cheio', onclick: baixar }, 'Baixar cópia'), el('button', { classe: 'bt', onclick: () => abrirArq.click() }, 'Abrir cópia'), abrirArq),
    ocultos ? el('div', { classe: 'linha' }, el('button', { classe: 'bt', onclick: () => { for (const k in M().nomes) if (M().nomes[k].oculto) delete M().nomes[k]; D.salvar(); NOMES.forEach(montarNome); arrumar(); desenharArquivo(); } }, `Mostrar ${ocultos} ${ocultos === 1 ? 'nome oculto' : 'nomes ocultos'}`)) : null,
    el('h3', {}, 'De onde vem o mapa'), el('p', { classe: 'vazio', style: 'font-size:15px' }, 'Relevo: Terrain Tiles (Mapzen, com dados da SRTM, GMTED2010 e ETOPO1). Costa: colaboradores do OpenStreetMap. Símbolos: K. M. Alexander, de mapas dos séculos XVII e XVIII, em domínio público. Papel: ambientCG. Rios calculados a partir do relevo; florestas e brejos são uma estimativa da vegetação natural, sem gente.')].filter(Boolean)); }
function baixar() { const a = el('a', { href: URL.createObjectURL(new Blob([JSON.stringify(M())], { type: 'application/json' })), download: `${semAcento(M().titulo).replace(/[^a-z0-9]+/g, '-') || 'campanha'}-${new Date().toISOString().slice(0, 10)}.json` }); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); }
function remontar() { fecharPainel(); fecharMenus(); lugares.forEach(l => l.marca.remove()); lugares.clear(); rotulosD.forEach(r => r.marca.remove()); rotulosD.clear(); for (const [, l] of CAMADAS) for (const [k, , v] of l) cam[k] = M().camadas[k] ?? v; M().lugares.forEach(montarLugar); M().dominios.forEach(montarRotuloD); NOMES.forEach(montarNome); cartela(); enviarMundo(); repintar(); if (M().vista) mapa.jumpTo(M().vista); arrumar(); }

/* busca */
const busca = $('#busca'), res = $('#resultados');
function buscar() { const q = semAcento(busca.value.trim()); if (!q) { res.hidden = true; return; } const m = M(), l = [], tem = (...t) => t.some(x => semAcento(x).includes(q));
  for (const o of m.lugares) { if (tem(o.nome, o.resumo, o.notas)) l.push([el('img', { src: simbolo(o.tipo === 'texto' ? 'marco' : o.tipo), alt: '' }), o.nome || 'Sem nome', LUGARES[o.tipo][0], () => { irPara(o.p); abrirLugar(o.id); }]); for (const n of o.npcs || []) if (tem(n.nome, n.papel, n.povo)) l.push([null, n.nome || 'Sem nome', ['NPC', o.nome].filter(Boolean).join(' em '), () => abrirNpc(n, o)]); for (const n of o.locais || []) if (tem(n.nome)) l.push([null, n.nome, `Local em ${o.nome || 'lugar sem nome'}`, () => { irPara(o.p); abrirLugar(o.id); aba = 'locais'; desenharPainel(); }]); }
  for (const o of m.dominios) { if (tem(o.nome, o.resumo, o.notas)) l.push([null, o.nome || 'Sem nome', DOMINIOS[o.tipo].nome, () => { verTraco(o.pts); abrirDominio(o.id); }]); for (const n of o.npcs || []) if (tem(n.nome, n.papel, n.povo)) l.push([null, n.nome || 'Sem nome', ['NPC', o.nome].filter(Boolean).join(' em '), () => abrirNpc(n, o)]); }
  for (const o of m.rotas) if (tem(o.nome, o.notas)) l.push([null, o.nome || 'Sem nome', ROTAS[o.tipo], () => { verTraco(o.pts); abrirRota(o.id); }]);
  for (const n of nomes.values()) if (n.texto && tem(n.texto)) l.push([null, n.texto, { mar: 'Mar', ilha: 'Ilha', serra: 'Montanhas', campo: 'Planície', rio: 'Rio', lago: 'Lago', vulcao: 'Vulcão', peninsula: 'Península', mata: 'Floresta', terra: 'Terra distante' }[n.tipo], () => mapa.flyTo({ center: n.p, zoom: Math.min(n.z1 - .4, Math.max(n.z0 + .5, 5)), duration: 1400 })]);
  res.replaceChildren(...(l.length ? l.slice(0, 14).map(([i, t, s, f]) => el('button', { onclick: () => { res.hidden = true; busca.value = ''; f(); } }, i, el('span', {}, t, el('small', {}, s)))) : [el('p', {}, 'Nada com esse nome.')])); res.hidden = false; }
busca.addEventListener('input', buscar); busca.addEventListener('focus', buscar); busca.addEventListener('keydown', e => { if (e.key === 'Enter') res.querySelector('button')?.click(); if (e.key === 'ArrowDown') { e.preventDefault(); res.querySelector('button')?.focus(); } });
addEventListener('pointerdown', e => { if (!e.target.closest('.busca')) res.hidden = true; });

/* ================= cartela, rosa, escala, avisos ================= */
function caberTitulo() { const t = $('#titulo'), max = innerWidth <= 820 ? 21 : 29; regua.font = '20px Uncial'; const w = regua.measureText(t.value || 'M').width / 20; t.style.fontSize = Math.max(12, Math.min(max, (t.clientWidth - 6) / w)) + 'px'; }
function cartela() { $('#titulo').value = M().titulo; $('#subtitulo').value = M().subtitulo; document.title = M().titulo || 'Minha Campanha'; caberTitulo(); }
addEventListener('resize', caberTitulo);
for (const k of ['titulo', 'subtitulo']) $('#' + k).addEventListener('input', e => { M()[k] = e.target.value; document.title = M().titulo || 'Minha Campanha'; caberTitulo(); D.salvar(); }); cartela();
$('#rosa').innerHTML = (() => { const T = '#2c170a', C = '#e6cf98'; let s = ''; const p = (a, r) => `${(r * Math.sin(a)).toFixed(2)} ${(-r * Math.cos(a)).toFixed(2)}`; const ponta = (a, R, r, da) => `<path d="M0 0L${p(a - da, r)}L${p(a, R)}z" fill="${T}"/><path d="M0 0L${p(a + da, r)}L${p(a, R)}z" fill="${C}" stroke="${T}" stroke-width=".7" stroke-linejoin="round"/>`;
  const t = Math.PI / 8; for (let i = 0; i < 72; i++) s += `<path d="M${p(i * Math.PI / 36, i % 2 ? 35.5 : 34)}L${p(i * Math.PI / 36, 37.5)}" stroke="${T}" stroke-width="${i % 6 ? .5 : 1.1}"/>`; for (let i = 0; i < 8; i++) s += ponta((i * 2 + 1) * t, 30, 9, t * .5); for (let i = 0; i < 4; i++) s += ponta((i * 4 + 2) * t, 34, 10.5, t * .85); for (let i = 0; i < 4; i++) s += ponta(i * 4 * t, 45, 11, t * 1.2);
  return `<svg viewBox="-64 -66 128 130"><circle r="38" fill="${C}" fill-opacity=".34" stroke="${T}" stroke-width="1.5"/><circle r="33" fill="none" stroke="${T}" stroke-width=".7"/><circle r="22" fill="none" stroke="${T}" stroke-width=".7"/>${s}<circle r="3.2" fill="${C}" stroke="${T}"/><path d="M0-63c3 4 3.5 7 1.2 11 3-2 6.5-1.5 6.5 1.5 0 2.5-3 3-4 1.2M0-63c-3 4-3.5 7-1.2 11-3-2-6.5-1.5-6.5 1.5 0 2.5 3 3 4 1.2M-5-47H5" fill="none" stroke="${T}" stroke-width="1.5" stroke-linecap="round"/><g font-family="Uncial" font-size="12" fill="${T}" text-anchor="middle"><text x="54" y="4">L</text><text x="-54" y="4">O</text><text y="60">S</text></g></svg>`; })();
mapa.on('rotate', () => { $('#rosa svg').style.transform = `rotate(${-mapa.getBearing()}deg)`; });
$('#rosa').addEventListener('click', () => { fecharPainel(); mapa.fitBounds(JAPAO, { padding: 30, bearing: 0, pitch: em3d ? 50 : 0, duration: 1200 }); });
$('#bt-mais').addEventListener('click', () => mapa.zoomIn()); $('#bt-menos').addEventListener('click', () => mapa.zoomOut());
let em3d = false; $('#bt-3d').addEventListener('click', e => { em3d = !em3d; e.currentTarget.setAttribute('aria-pressed', em3d); cam.inclinado = em3d ? 1 : 0; if (em3d) repintar(); if (em3d) { mapa.setSky({ 'sky-color': '#a98c5c', 'horizon-color': '#d8bf8a', 'fog-color': '#c9ad78', 'sky-horizon-blend': .8, 'horizon-fog-blend': .8, 'fog-ground-blend': .7 }); mapa.setTerrain({ source: 'altura', exaggeration: 1.7 }); mapa.dragRotate.enable(); mapa.touchZoomRotate.enableRotation(); mapa.touchPitch.enable(); mapa.easeTo({ pitch: 58, zoom: Math.max(mapa.getZoom(), 7.4), duration: 1100 }); avisar('Arraste com o botão direito para girar e inclinar.'); } else { mapa.dragRotate.disable(); mapa.touchZoomRotate.disableRotation(); mapa.touchPitch.disable(); mapa.easeTo({ pitch: 0, bearing: 0, duration: 800 }); mapa.once('moveend', () => { if (!em3d) { mapa.setTerrain(null); repintar(); } }); } });
function escala() { const c = mapa.getContainer(), y = c.clientHeight - 60, a = mapa.unproject([0, y]), b = mapa.unproject([150, y]), m = a.distanceTo(b); let p = 10 ** Math.floor(Math.log10(m)); p *= m / p >= 5 ? 5 : m / p >= 2 ? 2 : 1; const e = $('#escala'); e.style.width = 150 * p / m + 'px'; e.querySelector('b').textContent = p >= 1000 ? `${nf(p / 1000)} km` : `${nf(p)} m`; }
let tL = 0; mapa.on('mousemove', ev => { clearTimeout(tL); tL = setTimeout(async () => { const h = await altitudeEm(ev.lngLat); $('#leitura').textContent = `${h > 0 ? `${nf(h)} m de altitude` : 'Nível do mar'}, ${coord(ev.lngLat)}`; }, 60); });
let tA = 0; function avisar(t, acao, f) { const a = $('#aviso'); a.replaceChildren(el('span', {}, t), ...(acao ? [el('button', { onclick: () => { a.hidden = true; f(); } }, acao)] : [])); a.hidden = false; clearTimeout(tA); tA = setTimeout(() => { a.hidden = true; }, acao ? 9000 : 4500); }
addEventListener('pagehide', () => D.salvar(true)); document.addEventListener('visibilitychange', () => { if (document.hidden) D.salvar(true); });
arrumar(); mapa.on('load', arrumar);
window.campanha = { dbg: () => ({ fila: fila.length, esp: espera.size }), mapa, get mundo() { return D.mundo; }, trocar: async m => { await D.trocar(m); remontar(); } };
