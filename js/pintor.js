// Pintor do mapa: roda num Web Worker e desenha cada ladrilho a nanquim sobre pergaminho.
// Os dados vêm do relevo real (data/), os símbolos do atlas de glifos (assets/glifos.webp).
const L = 512;                 // lado do ladrilho em px css
const EXT = 4096;
const TINTA = '#38200f';
let R = null;                  // recursos carregados

// o que já foi lido fica na memória até um teto em bytes: sai primeiro o que não é usado há mais tempo. Leitura que falhou não fica
const cache = new Map(); let peso = 0, TETO = 42e6;
function pesar(x) { if (!x || typeof x !== 'object') return 64; if (x.width) return x.width * x.height * 4; if (x.byteLength) return x.byteLength; let s = 200; for (const k in x) { const v = x[k]; if (!v || typeof v !== 'object') continue; if (v.byteLength) s += v.byteLength; else if (v.width) s += v.width * v.height * 4; else if (Array.isArray(v)) for (const a of v) s += a?.length ? a.length * 8 + 16 : 8; } return s; }
function lembrar(k, f) {
  const e = cache.get(k); if (e) { cache.delete(k); cache.set(k, e); return e.v; }
  const n = { v: f(), b: 64 }; peso += 64; cache.set(k, n); const tira = (k, e) => { if (cache.get(k) === e) { cache.delete(k); peso -= e.b; } };
  if (n.v?.then) n.v.then(x => { if (cache.get(k) !== n) return; const b = pesar(x); peso += b - n.b; n.b = b; for (const [q, o] of cache) { if (peso <= TETO) break; if (o !== n) tira(q, o); } }, () => tira(k, n)); return n.v; }
// a internet falha: tenta de novo duas vezes antes de desistir (arquivo que não existe não se tenta de novo)
let COMUNS = {}; async function buscar(u) { const c = COMUNS[u]; if (c) return new Response(c); for (let i = 0; ; i++) { let r = null; try { r = await fetch(u); } catch (e) { if (i > 1) throw e; } if (r?.ok) return r; if (r && (r.status < 500 && r.status !== 429 && r.status !== 408 || i > 1)) throw new Error(u + ' ' + r.status); await new Promise(ok => setTimeout(ok, 500 * 3 ** i)); } }
async function img(u) { return createImageBitmap(await (await buscar(u)).blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); }
async function json(u) { return (await buscar(u)).json(); }

let PF = { raiz: '', gaveta: 'minhacampanha-tinta-', neve: 2500 };   // o perfil: de onde vêm os dados e onde ficam os ladrilhos prontos
const desenho = f => (PF.arvores ? PF.raiz : '') + 'assets/' + f;
async function iniciar(base) {
  const dados = base + PF.raiz + 'data/';
  const [glifos, G, terra, mar, grao, idx, prof, profM] = await Promise.all([
    img(base + 'assets/glifos.webp'), json(base + 'assets/glifos.json'), img(base + 'assets/papel-terra.webp'),
    img(base + 'assets/papel-mar.webp'), img(base + 'assets/grao.webp'), json(dados + 'indice.json'),
    img(dados + 'mar.webp'), json(dados + 'mar.json')]), longe = PF.pacotes ? (await json(dados + 'pacotes.json').catch(() => ({}))).longe : '';
  const I = {};
  for (const k in idx) { I[k] = {}; for (const z in idx[k]) I[k][z] = new Set(idx[k][z].split(' ')); }
  COMUNS = {}; R = { base, dados, longe, glifos, G, terra, mar, grao, I, prof, profM, prontos: PF.prontos ? await json(dados + 'tinta/exemplo.json').catch(() => ({})) : {} };
}

// acha o ladrilho de dados mais fundo que cobre (z,x,y)
function achar(k, z, x, y) {
  let zz = z, d = 0; const max = Math.max(...Object.keys(R.I[k]).map(Number));
  while (zz > max) { zz--; d++; }
  for (; zz >= 3; zz--, d++) { const X = x >> d, Y = y >> d; if (R.I[k][zz]?.has(X + '_' + Y)) return { z: zz, x: X, y: Y, d }; }
  return null;
}
// o terreno de perto (níveis 8 a 10) chega em pacotes de quatro ladrilhos, que a página baixa e guarda; o que não está em pacote é lido solto
const PAC = new Map(), CHEGA = new Map();
function pacote(n) { let p = PAC.get(n); if (p) { PAC.delete(n); PAC.set(n, p); return p; } p = new Promise(ok => { CHEGA.set(n, ok); postMessage({ pede: n }); }).then(async b => { if (!b) { PAC.delete(n); return null; } const t = new DataView(await b.slice(0, 4).arrayBuffer()).getUint32(0, true); return { b, ini: 4 + t, dir: JSON.parse(await b.slice(4, 4 + t).text()) }; }); PAC.set(n, p); if (PAC.size > 40) PAC.delete(PAC.keys().next().value); return p; }
async function peca(k, t, tipo) { if (!PF.pacotes || t.z < 8 || t.z > 10 || k === 'h' && t.z > 9 || k === 'v' && !self.DecompressionStream) return null; const p = await pacote(`${t.z}/${t.x >> 1}_${t.y >> 1}`), i = p?.dir[`${k}/${t.z}/${t.x}_${t.y}`]; return i ? p.b.slice(p.ini + i[0], p.ini + i[0] + i[1], tipo) : null; }
const lerV = t => lembrar(`v${t.z}/${t.x}_${t.y}`, async () => { const b = await peca('v', t); return b ? new Response(b.stream().pipeThrough(new DecompressionStream('deflate-raw'))).json() : json(`${R.dados}v/${t.z}/${t.x}_${t.y}.json`); });
const lerImg = async (k, t) => { const b = await peca(k, t, 'image/webp'); return b ? createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }) : img(`${R.dados}${k}/${t.z}/${t.x}_${t.y}.webp`); };           // crua e sem guardar: guarda-se só o que sai dela
function pixels(bm) { const c = new OffscreenCanvas(bm.width, bm.height), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(bm, 0, 0); const d = g.getImageData(0, 0, bm.width, bm.height); bm.close(); return d; }

// ruído determinístico
function h2(i, j, s = 0) { let h = (i * 374761393 + j * 668265263 + s * 1274126177) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
function vn(x, y, s) { const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b);
  return (h2(i, j, s) * (1 - u) + h2(i + 1, j, s) * u) * (1 - v) + (h2(i, j + 1, s) * (1 - u) + h2(i + 1, j + 1, s) * u) * v; }

const lutSombra = (() => { const t = new Uint8ClampedArray(1024);
  for (let v = 0; v < 256; v++) { const o = v * 4;
    if (v < 126) { const k = Math.pow((126 - v) / 126, .92); t[o] = 84 + 18 * (1 - k); t[o + 1] = 46 + 16 * (1 - k); t[o + 2] = 18 + 10 * (1 - k); t[o + 3] = 255 * Math.min(.92, k * 1.25); }
    else if (v > 130) { const k = (v - 130) / 125; t[o] = 255; t[o + 1] = 246; t[o + 2] = 214; t[o + 3] = 255 * Math.min(.8, k * 1.5); }
  } return t; })();
async function relevo(t) {
  return lembrar(`H${t.z}/${t.x}_${t.y}`, async () => {
    const d = pixels(await lerImg('h', t)), a = d.data;
    for (let i = 0; i < a.length; i += 4) { const o = a[i] * 4; a[i] = lutSombra[o]; a[i + 1] = lutSombra[o + 1]; a[i + 2] = lutSombra[o + 2]; a[i + 3] = lutSombra[o + 3]; }
    return createImageBitmap(d);
  });
}
const FAIXAS = [[0, 171, 178, 118], [60, 196, 194, 128], [200, 222, 205, 138], [500, 226, 188, 116], [900, 208, 156, 90], [1400, 180, 122, 70], [2000, 150, 96, 60], [2600, 176, 144, 118], [3200, 240, 232, 214]];
async function altitude(t) {
  return lembrar(`A${t.z}/${t.x}_${t.y}`, async () => {
    const d = pixels(await lerImg('d', t)), a = d.data, w = d.width, n = w * d.height, H = new Float32Array(n);
    for (let i = 0; i < n; i++) H[i] = a[i * 4] * 256 + a[i * 4 + 1];
    for (let i = 0; i < n; i++) { let k = 0; while (k < FAIXAS.length - 2 && H[i] >= FAIXAS[k + 1][0]) k++; const p = FAIXAS[k], q = FAIXAS[k + 1], u = Math.min(1, (H[i] - p[0]) / (q[0] - p[0]));
      for (let c = 1; c < 4; c++) a[i * 4 + c - 1] = p[c] + (q[c] - p[c]) * u; a[i * 4 + 3] = 255; }
    const passo = t.z >= 9 ? 200 : t.z >= 7 ? 400 : 800;
    return { cor: await createImageBitmap(d), H, w, passo };
  });
}

// desenha um raster com borda de 2 px alinhado ao ladrilho
function rasterar(g, bm, t, x, y, S) {
  const f = 1 << t.d, sx = (x - t.x * f) / f * 256 + 2, sy = (y - t.y * f) / f * 256 + 2, s = 256 / f, m = Math.min(1.5, 1.5);
  g.drawImage(bm, sx - m, sy - m, s + 2 * m, s + 2 * m, -m * S / s, -m * S / s, S + 2 * m * S / s, S + 2 * m * S / s);
}

function caminho(listas, k, ox, oy, fechar) {
  const p = new Path2D();
  for (const a of listas) { let x = a[0], y = a[1]; p.moveTo(x * k + ox, y * k + oy);
    for (let i = 2; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; p.lineTo(x * k + ox, y * k + oy); }
    if (fechar) p.closePath(); }
  return p;
}
function litoral(listas, k, ox, oy, fechar, u, o) {
  if (!o.a) return caminho(listas, k, ox, oy, fechar); const p = new Path2D(), passo = 4 * u, D = 14 * u, lim = o.S + D;
  let Q = null; const pt = (X, Y, pri) => { if (X > -D * 3 && Y > -D * 3 && X < lim + 2 * D && Y < lim + 2 * D) { const a = o.gx + X / u, b = o.gy + Y / u; X += u * ((vn(a / 25, b / 25, 71) - .5) * 2 * o.a + (vn(a / 7, b / 7, 73) - .5) * o.a * .8); Y += u * ((vn(a / 25, b / 25, 72) - .5) * 2 * o.a + (vn(a / 7, b / 7, 74) - .5) * o.a * .8); } if (fechar) { pri ? Q = [[X, Y]] : Q.push([X, Y]); return; } pri ? p.moveTo(X, Y) : p.lineTo(X, Y); };
  for (const a of listas) { let x = a[0], y = a[1], px = x * k + ox, py = y * k + oy; pt(px, py, true); const x0 = px, y0 = py;
    const liga = (nx, ny) => { const perto = Math.min(px, nx) < lim && Math.max(px, nx) > -D && Math.min(py, ny) < lim && Math.max(py, ny) > -D, n = perto ? Math.ceil(Math.hypot(nx - px, ny - py) / passo) : 1; for (let j = 1; j <= n; j++) pt(px + (nx - px) * j / n, py + (ny - py) * j / n); px = nx; py = ny; };
    for (let i = 2; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; liga(x * k + ox, y * k + oy); } if (fechar) { liga(x0, y0); Q = recorte(Q, -1.2 * o.S, 2.2 * o.S); Q.forEach((v, i) => i ? p.lineTo(v[0], v[1]) : p.moveTo(v[0], v[1])); if (Q.length) p.closePath(); } }
  return p;
}
const NERVO = { 9: 1.6, 10: 3, 11: 4.2, 12: 5 };
// rio como fita de largura variável, com leve tremor de pena
function fitas(rios, k, ox, oy, u, fw, folga, min, onda) {
  const p = new Path2D(), tr = onda.t ?? 2.6;
  for (const a of rios) {
    const X = [], Y = [], W = []; let x = 0, y = 0, algum = false;
    for (let i = 0; i < a.length; i += 3) { x += a[i]; y += a[i + 1]; const nx = x * k + ox, ny = y * k + oy, w = a[i + 2] / 10 * fw * u; if (w >= min) algum = true;
      if (i) { const px = X.at(-1), py = Y.at(-1), pw = W.at(-1), q = Math.ceil(Math.hypot(nx - px, ny - py) / (6 * u)); for (let j = 1; j < q; j++) { const t = j / q; X.push(px + (nx - px) * t); Y.push(py + (ny - py) * t); W.push(pw + (w - pw) * t); } }
      X.push(nx); Y.push(ny); W.push(w); }
    if (!algum) continue; const n = X.length;
    for (let i = 0; i < n; i++) { const wx = onda.gx + X[i] / u, wy = onda.gy + Y[i] / u; X[i] += u * ((vn(wx / 13, wy / 13, 41) - .5) * tr + (vn(wx / 44, wy / 44, 43) - .5) * onda.a); Y[i] += u * ((vn(wx / 13, wy / 13, 42) - .5) * tr + (vn(wx / 44, wy / 44, 44) - .5) * onda.a); }
    const E = [], D = [];
    for (let i = 0; i < n; i++) { const i0 = Math.max(0, i - 1), i1 = Math.min(n - 1, i + 1); let dx = X[i1] - X[i0], dy = Y[i1] - Y[i0]; const m = Math.hypot(dx, dy) || 1; dx /= m; dy /= m;
      const w = Math.max(0, (W[i] - folga)) / 2; E.push([X[i] - dy * w, Y[i] + dx * w]); D.push([X[i] + dy * w, Y[i] - dx * w]); }
    p.moveTo(E[0][0], E[0][1]); for (let i = 1; i < n; i++) p.lineTo(E[i][0], E[i][1]);
    for (let i = n - 1; i >= 0; i--) p.lineTo(D[i][0], D[i][1]); p.closePath();
  }
  return p;
}

// sombra desfocada e contínua de uma forma (sem degraus). A forma fica bem longe do quadro: em z12 ela chega a medir 5 ladrilhos
function penumbra(g, forma, S, desfoque, cor) { g.save(); g.shadowColor = cor; g.shadowBlur = desfoque; g.shadowOffsetX = S * 90; g.translate(-S * 90, 0); g.fillStyle = '#000'; g.fill(forma, 'evenodd'); g.restore(); }
// a moldura vai só um ladrilho além da folha: com uma maior, o navegador leva 700 ms para desfocar a sombra, em vez de 5
// passa costa pela folha, ou perto dela? No meio da terra não há beira de mar para pintar
const temBeira = (listas, k, ox, oy, S, m) => (listas || []).some(a => { let x = a[0], y = a[1], X = x * k + ox, Y = y * k + oy; for (let i = 2; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; const U = x * k + ox, W = y * k + oy; if (Math.min(X, U) < S + m && Math.max(X, U) > -m && Math.min(Y, W) < S + m && Math.max(Y, W) > -m) return true; X = U; Y = W; } return false; });
const avesso = (forma, S) => { const p = new Path2D(); p.rect(-S, -S, 3 * S, 3 * S); p.addPath(forma); return p; };

async function ecoAmostra(z, x, y) {      // devolve função (fx,fy em px css do ladrilho) -> [floresta, tipo, brejo]
  const T = {}, busca = [];
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const t = achar('e', z, x + i, y + j); if (t) busca.push((async () => { T[i + '_' + j] = { t, d: await lembrar(`E${t.z}/${t.x}_${t.y}`, async () => pixels(await lerImg('e', t))) }; })()); }
  await Promise.all(busca);
  const o = [0, 0, 0];
  return (fx, fy) => {
    const i = fx < 0 ? -1 : fx >= L ? 1 : 0, j = fy < 0 ? -1 : fy >= L ? 1 : 0, q = T[i + '_' + j]; if (!q) { o[0] = o[1] = o[2] = 0; return o; }
    const f = 1 << q.t.d, px = ((x + i + (fx - i * L) / L) / f - q.t.x) * 256 + 1.5, py = ((y + j + (fy - j * L) / L) / f - q.t.y) * 256 + 1.5;
    const a = Math.floor(px), b = Math.floor(py), u = px - a, v = py - b, w = q.d.width, D = q.d.data, k = (b * w + a) * 4;
    const l = (c) => (D[k + c] * (1 - u) + D[k + 4 + c] * u) * (1 - v) + (D[k + w * 4 + c] * (1 - u) + D[k + w * 4 + 4 + c] * u) * v;
    o[0] = l(0) / 255; o[1] = Math.round(D[k + 1] / 60); o[2] = l(2) / 255; return o;
  };
}

async function alturaAmostra(z, x, y) {
  const T = {}, busca = [];
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const t = achar('d', z, x + i, y + j); if (t) busca.push((async () => { T[i + '_' + j] = { t, d: await altCrua(t.z, t.x, t.y) }; })()); }
  await Promise.all(busca);
  return (fx, fy) => {
    const i = fx < 0 ? -1 : fx >= L ? 1 : 0, j = fy < 0 ? -1 : fy >= L ? 1 : 0, q = T[i + '_' + j]; if (!q) return 0;
    const f = 1 << q.t.d, px = ((x + i + (fx - i * L) / L) / f - q.t.x) * 256 + 1.5, py = ((y + j + (fy - j * L) / L) / f - q.t.y) * 256 + 1.5, a = Math.floor(px), b = Math.floor(py), u = px - a, v = py - b, { H, w } = q.d, k = b * w + a;
    return (H[k] * (1 - u) + H[k + 1] * u) * (1 - v) + (H[k + w] * (1 - u) + H[k + w + 1] * u) * v;
  };
}
// hachuras de nanquim no sentido da queda, nas encostas em sombra (só de perto)
async function hachuras(g, z, x, y, u, forca = 1) {
  const alt = await alturaAmostra(z, x, y), res = 78271.5 / 2 ** z * Math.cos(Math.atan(Math.sinh(Math.PI * (1 - 2 * (y + .5) / 2 ** z)))), e = Math.max(3, 2 ** (z - 9) * 2.2), gx = x * L, gy = y * L, cx = 6.2, cy = 6.2;
  const N = 5, P = Array.from({ length: N }, () => new Path2D());
  for (let j = Math.floor((gy - 14) / cy); j <= (gy + L + 14) / cy; j++) for (let i = Math.floor((gx - 14) / cx); i <= (gx + L + 14) / cx; i++) {
    const X = (i + (h2(i, j, 31) - .5) * .8) * cx - gx, Y = (j + (h2(i, j, 32) - .5) * .8) * cy - gy;
    const dx = (alt(X + e, Y) - alt(X - e, Y)) / (2 * e * res), dy = (alt(X, Y + e) - alt(X, Y - e)) / (2 * e * res), s = Math.sqrt(dx * dx + dy * dy); if (s < .13) continue;
    const luz = (-dx * -.72 - dy * -.69) / s, k = Math.min(1, (s - .13) / .5) * Math.max(0, .30 - luz * .95); if (k < .10 + h2(i, j, 33) * .16) continue;
    const l = (3.5 + 6.5 * Math.min(1, s / .6)) * (.75 + h2(i, j, 34) * .5), ux = -dx / s, uy = -dy / s, w = Math.min(N - 1, Math.floor(k * N * .95)), p = P[w];
    p.moveTo((X - ux * l / 2) * u, (Y - uy * l / 2) * u); p.quadraticCurveTo((X + uy * .7) * u, (Y - ux * .7) * u, (X + ux * l / 2) * u, (Y + uy * l / 2) * u);
  }
  g.strokeStyle = '#4a2a13'; g.lineCap = 'round'; P.forEach((p, i) => { g.lineWidth = (.5 + i * .19) * u; g.globalAlpha = ((z === 9 ? .4 : .62) + i * .06) * forca; g.stroke(p); }); g.globalAlpha = 1;
}
const VT = { 3: 24, 4: 27, 5: 32, 6: 38, 7: 50, 8: 72, 9: 104, 10: 140, 11: 84, 12: 110 };

// limiar de floresta por zoom: de longe só as grandes matas; de perto, todas
const LIMIAR = { 3: .88, 4: .84, 5: .78, 6: .71, 7: .66, 8: .62, 9: .58, 10: .55, 11: .52, 12: .50 };

// ---------- domínios e rotas criados na campanha
let MUNDO = { dominios: [], rotas: [], lugares: [], terras: [] };
importScripts('./terra.js', './malha.js', './cava.js', './aguada.js');
const merc = ([lo, la]) => { const r = la * Math.PI / 180; return [(lo + 180) / 360, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2]; };
function suave(p, fechado, n = 3) { if (fechado) return catmull(p); for (let k = 0; k < n; k++) { const q = [], m = p.length; if (!fechado) q.push(p[0]);
    for (let i = 0; i < (fechado ? m : m - 1); i++) { const a = p[i], b = p[(i + 1) % m]; q.push([a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25], [a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75]); } if (!fechado) q.push(p[m - 1]); p = q; } return p; }
function prepararMundo(m) {
  const cx = (pts) => pts.reduce((c, p) => [Math.min(c[0], p[0]), Math.min(c[1], p[1]), Math.max(c[2], p[0]), Math.max(c[3], p[1])], [9, 9, -9, -9]);
  MUNDO = { lugares: (m.lugares || []).map(l => ({ ...l, q: merc(l.p), pl: l.cid && regiao(l) })), dominios: m.dominios.filter(d => d.pts.length > 2).map(d => { const q = suave(d.pts.map(merc), true); return { ...d, q, cx: cx(q) }; }), subsolo: !!m.subsolo, rotas: m.rotas.filter(r => r.pts.length > 1).map(r => { const q = suave(r.pts.map(merc), false, 4); return { ...r, q, cx: cx(q) }; }), terras: [] }; MUNDO.terras = prepararTerras({ terras: m.terras, lugares: MUNDO.lugares }); prepararMoldes(MUNDO);
  // a marca de cada coisa entra no nome do ladrilho que ela toca: mudou a coisa, muda o ladrilho, e só ele
  const marca = (g, o, pts) => ({ g, cx: cx(pts), s: cifra(JSON.stringify([g, o])) }), roda = (q, r) => [q[0] - r, q[1] - r, q[0] + r, q[1] + r];
  const marcaDoLugar = l => { const { q, pl: p, cid: c } = l; if (!p) return { g: 'l', cx: roda(q, l.raio * 84 / W11), s: cifra(JSON.stringify(['l', l.p, l.lado, l.z, l.raio, l.lavoura])), m: cifra(JSON.stringify([l.p, l.raio, l.lavoura])) };
    const jeito = [p.chao, l.lavoura, c.campos === false, c.tipo === 'ruina', !!c.baixo, c.estilo === 'tendas', c.estilo === 'oriental'], T = MUNDO.fases[1].find(t => t.id === l.id);
    return { g: 'l', cx: roda(p.q, p.alcance * p.e * (l.lavoura === 2 ? 2.7 : 2)), s: cifra(JSON.stringify(['c', p.chave, l.lavoura, rotasPerto(l), moldesDe(l), l.lado, l.z])), longe: cifra(JSON.stringify([jeito, l.lado, l.z])), m: cifra(JSON.stringify(jeito)), chao: T && T.s, cxc: T && T.m.map(v => v / W11) }; };
  MUNDO.marcas = [...m.dominios.map(d => marca('d', d.leve ? [d.tipo, d.cor, d.mar, d.pts, d.leve] : [d.tipo, d.cor, d.mar, d.pts], d.pts.map(merc))), ...m.rotas.map(r => marca('r', r.ouvi ? [r.tipo, r.pts, 1] : [r.tipo, r.pts, r.estilo, r.alt], r.pts.map(merc))), ...(m.terras || []).map(t => { const f = MUNDO.fases.flat().find(f => f.id === t.id); return { ...marca('t', t.tipo === 'flutuante' && f ? [t.tipo, t.pts, t.alt, f.s] : [t.tipo, t.pts, t.alt], t.pts.map(merc)), chao: f && f.s, cxc: f && f.m.map(v => v / W11) }; }), ...MUNDO.lugares.map(marcaDoLugar)];
}
const naVista = (o, z, x, y) => { const n = 2 ** z, f = .2; return o.cx[0] * n < x + 1 + f && o.cx[2] * n > x - f && o.cx[1] * n < y + 1 + f && o.cx[3] * n > y - f; };
// recorta o contorno numa caixa em volta do ladrilho: a sombra da aguada é pintada fora da folha, e um reino muito maior que o ladrilho apareceria preto por cima
function recorte(P, a, b) { for (const [e, v, s] of [[0, a, 1], [0, b, -1], [1, a, 1], [1, b, -1]]) { const Q = []; for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length], dp = (p[e] - v) * s, dq = (q[e] - v) * s; if (dp >= 0) Q.push(p); if (dp >= 0 !== dq >= 0) { const k = dp / (dp - dq); Q.push([p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k]); } } P = Q; if (!P.length) break; } return P; }
function areaMundo(o, z, x, y, S) { const n = 2 ** z, p = new Path2D(); recorte(o.q.map(v => [(v[0] * n - x) * S, (v[1] * n - y) * S]), -1.2 * S, 2.2 * S).forEach((v, i) => i ? p.lineTo(v[0], v[1]) : p.moveTo(v[0], v[1])); p.closePath(); return p; }
function tracoMundo(o, z, x, y, S, fechado) { const n = 2 ** z, p = new Path2D(); o.q.forEach((v, i) => { const X = (v[0] * n - x) * S, Y = (v[1] * n - y) * S; i ? p.lineTo(X, Y) : p.moveTo(X, Y); }); if (fechado) p.closePath(); return p; }
function aguada(g, d, z, x, y, u, S, perto) {
  const p = areaMundo(d, z, x, y, S); g.save(); g.clip(p); g.fillStyle = d.cor; g.globalAlpha = (perto ? .06 : .12); g.fill(p);
  g.globalAlpha = (perto ? .55 : 1) * (d.leve || 1); penumbra(g, avesso(p, S), S, perto ? 26 * u : 46 * u * Math.min(1.3, .55 + (z - 4) * .14), d.cor);
  if (d.tipo !== 'reino' && !(perto && z >= 10)) { const gx = x * L, gy = y * L; g.globalAlpha = .55; g.beginPath();
    if (d.tipo === 'monstro') { g.lineWidth = .9 * u; const P = 11; for (let c = Math.floor((gx + gy) / P) * P; c < gx + gy + 2 * L + P; c += P) { const o = c - gx - gy; g.moveTo(o * u, 0); g.lineTo((o - L) * u, L * u); } g.stroke(); }
    else { const P = 9; g.fillStyle = d.cor; for (let j = Math.floor(gy / P) - 1; j <= (gy + L) / P + 1; j++) for (let i = Math.floor(gx / P) - 1; i <= (gx + L) / P + 1; i++) { const X = ((i + (j & 1) * .5 + (h2(i, j, 61) - .5) * .5) * P - gx) * u, Y = ((j + (h2(i, j, 62) - .5) * .5) * P - gy) * u, r = (.7 + h2(i, j, 63) * .8) * u; g.moveTo(X + r, Y); g.arc(X, Y, r, 0, 7); } g.fill(); } }
  g.restore();
}
function fronteira(g, d, z, x, y, u, S, perto) { const p = tracoMundo(d, z, x, y, S, true); g.save(); if (perto) { u *= 1.35 + .12 * (z - 9); } g.lineJoin = 'round'; g.lineCap = 'round'; g.globalAlpha = .55; g.strokeStyle = '#f1dfae'; g.lineWidth = 4.6 * u; g.stroke(p);
  g.globalAlpha = .95; g.strokeStyle = d.cor; g.lineWidth = 2.3 * u; g.setLineDash(d.tipo === 'reino' ? [10 * u, 6 * u] : d.tipo === 'monstro' ? [1 * u, 6.5 * u] : [9 * u, 6 * u, .5 * u, 6 * u]); if (d.tipo === 'monstro') g.lineWidth = 3.4 * u; g.stroke(p); g.restore(); }
function rota(g, r, z, x, y, u, S, cam) {
  if (r.tipo === 'muralha') return muro2d(g, r, z, x, y, u, S);
  if (r.tipo === 'circulo') return arcoDeEstrelas(g, r, z, x, y, u, S, cam.perto3 ? Math.min(3, Math.max(.6, noMundo(z) * 1.3)) : 1); const some = r.ouvi ? .55 : 1;   // de ouvir falar: mais clara e mais rala
  const n = 2 ** z, perto = cam.lugares ? MUNDO.lugares.filter(l => z >= l.z - .5).map(l => [(l.q[0] * n - x) * S, (l.q[1] * n - y) * S, l.lado]).filter(l => l[0] > -S / 3 && l[1] > -S / 3 && l[0] < S * 1.4 && l[1] < S * 1.4) : [], tapa = (X, Y) => perto.some(([a, b, h]) => (Math.abs(X - a) < (h / 2 + 5) * u && Y - b > -(h * .62 + 4) * u && Y - b < (h * .38 + 2) * u)), mm = cam.perto3 ? Math.min(3.4, Math.max(.5, noMundo(z) * 1.3)) : 1, esp = (r.tipo === 'maritima' ? 11 * mm : r.tipo === 'trilha' ? 9 : 7.2) * u * (r.ouvi ? 1.35 : 1), R = (r.tipo === 'trilha' ? 1.35 : 1.9) * u, q = r.q; let falta = 0; const A = [];
  for (let i = 1; i < q.length; i++) { let ax = (q[i - 1][0] * n - x) * S, ay = (q[i - 1][1] * n - y) * S; const bx = (q[i][0] * n - x) * S, by = (q[i][1] * n - y) * S, l = Math.hypot(bx - ax, by - ay); let t = falta;
    for (; t < l; t += esp) { const X = ax + (bx - ax) * t / l, Y = ay + (by - ay) * t / l; if (X > -9 * u && Y > -9 * u && X < S + 9 * u && Y < S + 9 * u && !tapa(X, Y)) A.push([X, Y, (bx - ax) / l, (by - ay) / l]); } falta = t - l; }
  g.save(); g.lineCap = 'round'; const passe = (c, k) => { g.fillStyle = g.strokeStyle = c; g.beginPath(); if (r.tipo === 'maritima') { g.lineWidth = 1.7 * u * Math.sqrt(mm) + k; for (const [X, Y, dx, dy] of A) { g.moveTo(X - dx * 2.6 * mm * u, Y - dy * 2.6 * mm * u); g.lineTo(X + dx * 2.6 * mm * u, Y + dy * 2.6 * mm * u); } g.stroke(); } else { for (const [X, Y] of A) { g.moveTo(X + R + k / 2, Y); g.arc(X, Y, R + k / 2, 0, 7); } g.fill(); } };
  g.globalAlpha = .5; passe('#f1dfae', 2.4 * u); g.globalAlpha = .95 * some; passe(r.tipo === 'maritima' ? '#4b2411' : '#7f2f10', 0); g.restore();
}
// muralha vista de cima: faixa clara com dentes e uma torre de tanto em tanto
function muro2d(g, r, z, x, y, u, S) { const p = tracoMundo(r, z, x, y, S, false), n = 2 ** z, k = Math.max(.6, Math.min(1.5, .5 + (z - 4) * .16)), T = [], esp = 58 * k * u; let falta = 0; for (let i = 1; i < r.q.length; i++) { const ax = (r.q[i - 1][0] * n - x) * S, ay = (r.q[i - 1][1] * n - y) * S, bx = (r.q[i][0] * n - x) * S, by = (r.q[i][1] * n - y) * S, l = Math.hypot(bx - ax, by - ay); let t = falta; for (; t < l; t += esp) T.push([ax + (bx - ax) * t / l, ay + (by - ay) * t / l, Math.atan2(by - ay, bx - ax)]); falta = t - l; }
  g.save(); g.lineJoin = 'round'; g.lineCap = 'butt'; for (const [c, w, a, d] of [['#f1dfae', 10, .5], [TINTA, 5.6, .95], ['#dccaa0', 3.6, 1], [TINTA, 5.6, .85, [1.1, 3.4]], ['#dccaa0', 2, 1]]) { g.strokeStyle = c; g.lineWidth = w * k * u; g.globalAlpha = a; g.setLineDash((d || []).map(v => v * k * u)); g.stroke(p); } g.setLineDash([]); g.globalAlpha = 1; for (const [X, Y, a] of T) { if (X < -20 * u || Y < -20 * u || X > S + 20 * u || Y > S + 20 * u) continue; g.save(); g.translate(X, Y); g.rotate(a); const q = 4.4 * k * u; g.fillStyle = '#e8d8ae'; g.strokeStyle = TINTA; g.lineWidth = 1.3 * k * u; g.fillRect(-q, -q, 2 * q, 2 * q); g.strokeRect(-q, -q, 2 * q, 2 * q); g.strokeRect(-q * .45, -q * .45, q * .9, q * .9); g.restore(); } g.restore(); }
// rota que não encosta no chão, e a do Círculo: um arco de estrelas
const SOLTA = new Set(['maritima', 'circulo']);
function arcoDeEstrelas(g, r, z, x, y, u, S, mm) { const n = 2 ** z, q = r.q, passo = 17 * u * mm; let falta = 0, i0 = 0; const A = []; for (let i = 1; i < q.length; i++) { const ax = (q[i - 1][0] * n - x) * S, ay = (q[i - 1][1] * n - y) * S, bx = (q[i][0] * n - x) * S, by = (q[i][1] * n - y) * S, l = Math.hypot(bx - ax, by - ay); let t = falta; for (; t < l; t += passo) { i0++; const X = ax + (bx - ax) * t / l, Y = ay + (by - ay) * t / l; if (X > -12 * u && Y > -12 * u && X < S + 12 * u && Y < S + 12 * u) A.push([X, Y, i0 % 4 === 0]); } falta = t - l; }
  g.save(); g.globalAlpha = .5; g.fillStyle = '#f3e6bd'; for (const [X, Y, e] of A) { g.beginPath(); g.arc(X, Y, (e ? 6.2 : 3.1) * u, 0, 7); g.fill(); } g.globalAlpha = .95; g.fillStyle = '#4d3f86'; for (const [X, Y, e] of A) { g.beginPath(); if (!e) g.arc(X, Y, 1.35 * u, 0, 7); else for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4, d = (k & 1 ? 1.5 : 5) * u; k ? g.lineTo(X + Math.sin(a) * d, Y - Math.cos(a) * d) : g.moveTo(X, Y - d); } g.fill(); } g.restore(); }
const LIGA = { reino: 'reinos', monstro: 'monstros', perigo: 'perigos' };

// tela de pintura na memória comum: assim a placa de vídeo fica livre para animar o mapa
function tela(u) { const S = Math.round(L * u), c = new OffscreenCanvas(S, S), g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; return { S, c, g }; }
function papelaria(g, x, y, u, S, esc = 1) { const per = 2048 * esc, tx = ((x * L) % per) * u, ty = ((y * L) % per) * u; return (bm, dx = 0, dy = 0) => { const P = per * u, a = (tx + dx * u) % P, b = (ty + dy * u) % P; for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { const X = i * P - a, Y = j * P - b; if (X < S && Y < S && X + P > 0 && Y + P > 0) g.drawImage(bm, X, Y, P, P); } }; }
function granular(g, x, y, u, f = .5) { g.globalCompositeOperation = 'multiply'; g.globalAlpha = f; const P = 1024 * u; g.drawImage(R.grao, -(x * L % 1024) * u, -(y * L % 1024) * u, P, P); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; }

async function pintar({ z, x, y, u, cam }) {      // devolve a tela pintada; quem chama tira dela a imagem
  const { S, c, g } = tela(u);
  // ---------- mar
  const papel = papelaria(g, x, y, u, S);
  papel(R.mar);
  const t = achar('v', z, x, y); if (!t) { await pintarMar(g, { z, x, y, u, S, longe: true }); return c; }
  const V0 = await lerV(t), f = 1 << t.d, k = S * f / EXT, ox = -(x - t.x * f) * S, oy = -(y - t.y * f) * S, sobe = z - t.z, V = !PF.estilo && cam.terras && V0.k ? semLagos(V0, z, x, y, k, ox, oy, u) : V0;
  const nervo = { a: NERVO[z] || 0, gx: x * L, gy: y * L, S }, terra = litoral(V.f, k, ox, oy, true, u, nervo), costa = litoral(V.c || [], k, ox, oy, false, u, nervo);
  g.lineJoin = g.lineCap = 'round';
  // o mesmo mar do chão visto de perto, para a cor não pular na troca; rente à praia, a espuma
  const lim = Math.min(1, .55 + (z - 4) * .12), esp = Math.min(1, .45 + (z - 5) * .14);
  await pintarMar(g, { z, x, y, u, S, t, longe: true });
  g.strokeStyle = '#f3ecd2'; g.globalAlpha = .30; g.lineWidth = 6.3 * esp * u; g.stroke(costa); g.globalAlpha = .55; g.lineWidth = 3 * esp * u; g.stroke(costa); g.globalAlpha = 1;
  // ---------- terra
  g.save(); g.clip(terra, 'evenodd'); papel(R.terra);
  if (cam.altitude) { const q = achar('d', z, x, y); if (q) { const A = await altitude(q); g.globalAlpha = .5; g.globalCompositeOperation = 'multiply'; rasterar(g, A.cor, q, x, y, S); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; } }
  if (cam.relevo) { const q = achar('h', z, x, y); if (q) { const forca = cam.montanhas ? Math.min(.9, .40 + (z - 5) * .09) : Math.min(1, .75 + (z - 5) * .06); g.globalAlpha = forca; rasterar(g, await relevo(q), q, x, y, S); g.globalAlpha = 1; } }
  if (cam.altitude) { const q = achar('d', z, x, y); if (q) curvas(g, await altitude(q), q, x, y, S, u); }
  if (cam.relevo && z >= 9) await hachuras(g, z, x, y, u);
  { const mar = avesso(terra, S); penumbra(g, mar, S, 24 * u * lim, 'rgba(146,86,34,.52)'); penumbra(g, mar, S, 6 * u, 'rgba(110,60,22,.34)'); }
  // ---------- rios e lagos
  if (cam.rios) {
    const onda = { gx: x * L, gy: y * L, a: z >= 10 ? 12 : z >= 8 ? 5 : 2 };
    let rios = V.r || [], fw = 1; if (z >= 11 && V.r1) { rios = V.r1; fw = z === 11 ? 1 : 1.5; } else if (sobe > 0) fw = Math.min(2.4, 1 + .35 * sobe);
    g.fillStyle = TINTA; g.globalAlpha = .93; g.fill(fitas(rios, k, ox, oy, u, fw, 0, 0, onda)); g.globalAlpha = 1;
    g.fillStyle = AGUA; g.fill(fitas(rios, k, ox, oy, u, fw, 1.75 * u, 2.1 * u, onda));
    if (V.k) { const lg = litoral(V.k, k, ox, oy, true, u, nervo), bl = litoral(V.kl || [], k, ox, oy, false, u, nervo), raso = Math.max(...V.k.map(a => { let x = a[0], y = a[1], x0 = x, x1 = x, y0 = y, y1 = y; for (let i = 2; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } return Math.min(x1 - x0, y1 - y0) * k; })); g.save(); g.clip(lg, 'evenodd'); papel(R.mar, 700, 300); g.fillStyle = 'rgba(112,146,146,.72)'; g.fillRect(0, 0, S, S);   // a mesma água do mar raso
      penumbra(g, avesso(lg, S), S, Math.min(12 * u * lim, raso * .3), raso > 18 * u ? 'rgba(200,216,200,.55)' : 'rgba(200,216,200,.12)'); g.restore();
      g.strokeStyle = TINTA; g.lineWidth = 1.25 * u; g.stroke(bl); }
  }
  g.restore();
  // ---------- linha da costa
  g.strokeStyle = TINTA; g.lineWidth = 1.45 * u; g.globalAlpha = .95; g.stroke(costa);
  g.lineWidth = .8 * u; g.globalAlpha = .55; g.save(); g.translate(.7 * u, .8 * u); g.stroke(costa); g.restore(); g.globalAlpha = 1;
  // ---------- glifos
  await glifos(g, V, { z, x, y, u, S, k, ox, oy, sobe, cam, t, terra });
  if (cam.altitude) { const q = achar('d', z, x, y); if (q) { const A = await altitude(q); g.save(); g.clip(terra, 'evenodd'); g.globalAlpha = .5; g.globalCompositeOperation = 'multiply'; rasterar(g, A.cor, q, x, y, S); g.restore(); } }
  granular(g, x, y, u);
  return c;
}

// ---------- camada do mundo: reinos, monstros, perigos e rotas num véu transparente, para o resto não ser repintado
async function pintarMundo({ z, x, y, u, cam, perto }) {
  const embaixo = perto && MUNDO.subsolo, D = embaixo ? [] : MUNDO.dominios.filter(d => cam[LIGA[d.tipo]] && naVista(d, z, x, y)), Rt = cam.rotas ? MUNDO.rotas.filter(r => naVista(r, z, x, y)) : [];
  const campo = perto && z >= 10 && cam.lugares && cam.campos, roca = !embaixo && cam.terras && perto && z >= 9 && !!quadrasEm(z, x, y), cava = !embaixo && cam.terras && !PF.estilo && perto && z >= 9 && MUNDO.terras.some(t => t.tipo === 'mina' && naVista({ cx: t.cx.map(v => v / W11) }, z, x, y)), lavra = !embaixo && cam.terras && z >= 5 && usoDaTerra(z, x, y, 24, 8, campo);
  const cid = z >= 9 && cam.lugares && MUNDO.lugares.some(l => l.pl && l.pl.cx[0] * 2 ** z < x + 1 && l.pl.cx[2] * 2 ** z > x && l.pl.cx[1] * 2 ** z < y + 1 && l.pl.cx[3] * 2 ** z > y);
  if (!D.length && !Rt.length && !lavra && !roca && !cava && !cid) { const v = new OffscreenCanvas(1, 1); v.getContext('2d'); return v; }
  const { S, c, g } = tela(u);
  g.lineJoin = g.lineCap = 'round'; const p3 = perto && z >= 9; if (p3 && !embaixo && cam.terras && !PF.estilo) await pintarCava(g, z, x, y, u, S); if (roca) await pintarCampo(g, z, x, y, u, S, campo, cam); if (lavra) { if (p3) { await lavrar(g, z, x, y, u, S, campo, cam); if (cam.rios) await correntes(g, z, x, y, u, S); } else { const t = achar('v', z, x, y); if (t) { const V = await lerV(t), f = 1 << t.d; g.save(); g.clip(caminho(V.f, S * f / EXT, -(x - t.x * f) * S, -(y - t.y * f) * S, true), 'evenodd'); lavrarPena(g, z, x, y, u); g.restore(); } } }
  for (const d of D) if (d.mar) aguada(g, d, z, x, y, u, S, p3);
  const t = achar('v', z, x, y), T = D.filter(d => !d.mar);
  if (t && T.length) { const V = await lerV(t), f = 1 << t.d, k = S * f / EXT, ox = -(x - t.x * f) * S, oy = -(y - t.y * f) * S; g.save(); g.clip(caminho(V.f, k, ox, oy, true), 'evenodd'); for (const d of T) aguada(g, d, z, x, y, u, S, p3); for (const d of T) fronteira(g, d, z, x, y, u, S, p3); g.restore(); }
  for (const d of D) if (d.mar) fronteira(g, d, z, x, y, u, S, p3);
  const perto10 = p3 && z >= 10 && t, V1 = perto10 && await lerV(t), f1 = t && 1 << t.d, lago = perto10 && V1.k && caminho(V1.k, S * f1 / EXT, -(x - t.x * f1) * S, -(y - t.y * f1) * S, true), terra1 = perto10 && caminho(V1.f, S * f1 / EXT, -(x - t.x * f1) * S, -(y - t.y * f1) * S, true), agua = perto10 && ((X, Y) => (lago && g.isPointInPath(lago, X, Y, 'evenodd')) || (X > 0 && Y > 0 && X < S && Y < S && !g.isPointInPath(terra1, X, Y, 'evenodd')));
  const feitas = []; let gelos = null; if (perto10 && !PF.estilo && cam.terras) for (const t of MUNDO.terras) if (t.tipo === 'gelo' && naVista({ cx: t.cx.map(v => v / W11) }, z, x, y)) { const e = 2 ** (11 - z); gelos ||= new Path2D(); t.q.forEach(([a, b], i) => gelos[i ? 'lineTo' : 'moveTo']((a / e - x * L) * u, (b / e - y * L) * u)); gelos.closePath(); }   // na terra do gelo a estrada é neve pisada
  for (const r of Rt) if (r.tipo === 'tunel') { if (!p3 || MUNDO.subsolo) tunel(g, r, z, x, y, u, S, p3); } else if (MUNDO.subsolo && p3) continue; else if (r.tipo === 'muralha' && p3 && z >= 11) leitoDoMuro(g, r, z, x, y, S); else if (perto10 && !SOLTA.has(r.tipo) && r.tipo !== 'muralha') { estrada(g, r, z, x, y, u, S, agua, cam.est); if (gelos) { g.save(); g.clip(gelos); estrada(g, r, z, x, y, u, S, agua, 'gelo'); g.restore(); } if (cam.rios && V1.r1) { const fw = larguraDoRio(z); for (const c of cruzamentos(V1.r1, r, z, x, y, L * f1 / EXT, -(x - t.x * f1) * L, -(y - t.y * f1) * L, fw)) if (!agua(c[0] * u, c[1] * u) && (PF.estilo || !feitas.some(o => Math.hypot(o[0] - c[0], o[1] - c[1]) < 26 * noMundo(z) + 4) && feitas.push(c))) naCidade((x + c[0] / L) / 2 ** z, (y + c[1] / L) / 2 ** z) ? pinguela(g, c, z, u) : ponte(g, c, z, u, r.tipo === 'trilha'); } } else rota(g, r, z, x, y, u, S, p3 ? { ...cam, lugares: z >= 10 ? 0 : cam.lugares, perto3: 1 } : cam);
  if (lavra && !p3 && !PF.estilo && t) { const V = await lerV(t), f = 1 << t.d; g.save(); g.clip(caminho(V.f, S * f / EXT, -(x - t.x * f) * S, -(y - t.y * f) * S, true), 'evenodd'); erguerPicos(g, z, x, y, u); g.restore(); }   // o grande pico esconde a rota que passa por trás dele
  if (z >= 9 && cam.lugares) await assentar(g, z, x, y, u, S, perto, cam);
  return c;
}
// chão batido ao pé da muralha; ela mesma se ergue em 3D
function leitoDoMuro(g, r, z, x, y, S) { const e = 2 ** z * S / CIRC / .81 * 8 * Math.max(1, 2 ** (12 - z) * .8), p = tracoMundo(r, z, x, y, S, false); g.save(); g.lineJoin = g.lineCap = 'round'; for (const [c, w, a] of [['#8a6a40', 26, .22], ['#c9ae7c', 18, .55], ['rgba(50,30,14,1)', 11, .35]]) { g.strokeStyle = c; g.globalAlpha = a; g.lineWidth = w * e; g.stroke(p); } g.restore(); }
// túnel: tracejado escuro no mapa de longe; embaixo da terra, um corredor claro
function tunel(g, r, z, x, y, u, S, perto) { const p = tracoMundo(r, z, x, y, S, false); g.save(); g.lineJoin = g.lineCap = 'round'; if (perto) { const m = noMundo(z) * u; for (const [c, w, a] of [['#1c1510', 16, .55], ['#4a3d30', 11, .95], ['#8a765c', 7.4, .95], ['#a8927a', 3, .5]]) { g.strokeStyle = c; g.lineWidth = w * m; g.globalAlpha = a; g.stroke(p); } } else for (const [c, w, a, d] of [['#f1dfae', 5, .5], ['#3d2412', 2.6, .9, [7, 6]]]) { g.strokeStyle = c; g.lineWidth = w * u; g.globalAlpha = a; g.setLineDash((d || []).map(v => v * u)); g.stroke(p); } g.restore(); }
// estrada vista de perto: leito de terra batida, irregular, com dois sulcos de roda. As larguras são do mundo, para casar entre ladrilhos de níveis diferentes
const noMundo = z => 2 ** (z - 11);
function pontosMundo(o, z, x, y, S, passo) { const n = 2 ** z, P = []; for (let i = 1; i < o.q.length; i++) { const ax = (o.q[i - 1][0] * n - x) * S, ay = (o.q[i - 1][1] * n - y) * S, bx = (o.q[i][0] * n - x) * S, by = (o.q[i][1] * n - y) * S; if (Math.max(ax, bx) < -S * .2 || Math.min(ax, bx) > S * 1.2 || Math.max(ay, by) < -S * .2 || Math.min(ay, by) > S * 1.2) { if (P.length && P.at(-1)) P.push(null); continue; } const k = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) / passo)); for (let j = P.length && P.at(-1) ? 1 : 0; j <= k; j++) P.push([ax + (bx - ax) * j / k, ay + (by - ay) * j / k]); } return P; }
function estrada(g, r, z, x, y, u, S, agua, est) {
  const LEITO = est === 'gelo' ? '#c9d5da' : est === 'inverno' ? '#d6cdb9' : '#dcc08a', SULCO = est === 'gelo' ? '#93a6b0' : est === 'inverno' ? '#9c8f7c' : '#a98350', MEIO = est === 'gelo' ? '#eef3f3' : est === 'inverno' ? '#ece6d8' : '#c9b67c', BORDA = est === 'gelo' ? '#7d909b' : '';
  const m = noMundo(z), gx = x * L, gy = y * L, tri = r.tipo === 'trilha', P = pontosMundo(r, z, x, y, S, 5 * u), T = []; let a = []; const barca = []; let b = null; for (const p of P) { if (!p) { if (a.length) T.push(a); a = []; b = null; continue; } if (agua?.(p[0], p[1])) { if (a.length) { T.push(a); b = [a.at(-1)]; a = []; barca.push(b); } else if (!b) barca.push(b = []); b.push(p); } else { if (b) { b.push(p); b = null; } a.push(p); } } if (a.length) T.push(a);
  g.save(); g.lineJoin = g.lineCap = 'round'; g.setLineDash([6 * m * u + 2 * u, 7 * m * u + 3 * u]); for (const [c, w, al] of [['#f1dfae', 3.4, .5], ['#4b2411', 1.5, .9]]) { g.strokeStyle = c; g.lineWidth = w * u * Math.sqrt(m); g.globalAlpha = al; for (const l of barca) { g.beginPath(); l.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); } } g.setLineDash([]);
  for (const l of T) { if (l.length < 2) continue; const N = l.map((p, i) => { const q = l[Math.max(0, i - 1)], w = l[Math.min(l.length - 1, i + 1)], d = Math.hypot(w[0] - q[0], w[1] - q[1]) || 1, X = (gx + p[0] / u) / m, Y = (gy + p[1] / u) / m; return [-(w[1] - q[1]) / d, (w[0] - q[0]) / d, .84 + .34 * vn(X / 16, Y / 16, 81), (vn(X / 24, Y / 24, 82) - .5) * 2.2 * m * u]; }), eixo = l.map((p, i) => [p[0] + N[i][0] * N[i][3], p[1] + N[i][1] * N[i][3]]);
    const linha = (e, w, cor, al) => { g.beginPath(); eixo.forEach((p, i) => { const X = p[0] + N[i][0] * e, Y = p[1] + N[i][1] * e; i ? g.lineTo(X, Y) : g.moveTo(X, Y); }); g.lineWidth = w; g.strokeStyle = cor; g.globalAlpha = al; g.stroke(); };
    if (tri && z >= 13) { linha(0, 1.75 * m * u * (z > 13 ? .72 : 1), '#6a4120', .38); linha(0, 1.3 * m * u * (z > 13 ? .72 : 1), '#d9c596', .95); continue; }
    if (tri) { g.setLineDash([4.4 * m * u + 2 * u, 4.2 * m * u + 3 * u]); linha(0, (2.1 * m + 1.6) * u, '#f0dca8', .55); linha(0, (1.3 * m + .7) * u, '#6b3b19', .85); g.setLineDash([]); continue; }
    const w = 3.1 * m * u * (z < 11 ? 1.5 : z < 12 ? 1.2 : z < 13 ? 1 : [.8, .62, .5][Math.min(2, z - 13)]), falhado = (e, lw, cor, al, s, lim) => { g.beginPath(); let on = false; eixo.forEach((p, i) => { const X = p[0] + N[i][0] * e(i), Y = p[1] + N[i][1] * e(i), ok = vn((gx + p[0] / u) / 13, (gy + p[1] / u) / 13, s) < lim; ok && on ? g.lineTo(X, Y) : ok && g.moveTo(X, Y); on = ok; }); g.lineWidth = lw; g.strokeStyle = cor; g.globalAlpha = al; g.stroke(); }, fita = (k, cor, al) => { g.beginPath(); eixo.forEach((p, i) => { const h = w * N[i][2] / 2 + k; i ? g.lineTo(p[0] + N[i][0] * h, p[1] + N[i][1] * h) : g.moveTo(p[0] + N[i][0] * h, p[1] + N[i][1] * h); }); for (let i = eixo.length - 1; i >= 0; i--) { const p = eixo[i], h = w * N[i][2] / 2 + k; g.lineTo(p[0] - N[i][0] * h, p[1] - N[i][1] * h); } g.closePath(); g.fillStyle = cor; g.globalAlpha = al; g.fill(); };
    fita(1.1 * u, LEITO, .5); fita(0, LEITO, .96); if (z < 11) { fita(.8 * u, BORDA || '#6a4120', PF.estilo === 'grego' ? .78 : .6); fita(0, LEITO, 1); continue; }
    for (const e of [-1, 1]) { falhado(i => e * w * N[i][2] / 2, (PF.estilo === 'grego' ? 1.25 : 1.05) * u, PF.estilo === 'grego' ? '#4a2f18' : BORDA || '#5f4123', PF.estilo === 'grego' ? .88 : .78, 83 + e, PF.estilo === 'grego' ? .78 : .68); falhado(i => e * w * .18, Math.max(.8 * u, .34 * m * u), SULCO, .6, 87 + e, .62); } if (z >= 12) falhado(() => 0, Math.max(.7 * u, .3 * m * u), MEIO, .7, 90, .52); }
  g.restore(); }

// ---------- chão para a vista de perto: relevo pintado sem símbolos de montanha nem de árvore
// relevo como veio, e o mesmo depois de refeito pela magia (fase 0) e aplainado para construir (fase 1). Abaixo do nível 10 ele é alisado e refeito com mais detalhe
const temAlt = (z, x, y) => z <= 10 ? R.I.d[z]?.has(x + '_' + y) : R.I.d[10].has((x >> z - 10) + '_' + (y >> z - 10));
const lerFase = (z, x, y, fase) => { if (!temAlt(z, x, y)) return null; const base = z <= 10 ? altCrua(z, x, y) : null; if (z <= 10 && !moldaAqui(z, x, y)) return base; return lembrar(`M${selosEm(z, x, y, fase)}/${z}/${x}_${y}`, async () => { let t = base ? await base : await afinar(z, x, y); if (!moldaAqui(z, x, y)) return t; t = await moldar(z, x, y, t, 0); return fase ? moldar(z, x, y, t, 1) : t; }); };
const lerAlt = (z, x, y) => lerFase(z, x, y, 1);
async function afinar(z, x, y) { const f = 2 ** (z - 10), t = await altCrua(10, x >> z - 10, y >> z - 10), H = new Float32Array(260 * 260), h = t.H, ax = (x & f - 1) * 256 / f, ay = (y & f - 1) * 256 / f, W = [], peso = v => { const i = Math.floor(v), u = v - i, a = 1 - u; return [Math.max(0, Math.min(256, i - 1)), a * a * a / 6, (4 - 6 * u * u + 3 * u * u * u) / 6, (4 - 6 * a * a + 3 * a * a * a) / 6, u * u * u / 6]; }; for (let i = 0; i < 260; i++) W.push([peso(ax + (i - 1.5) / f + 1.5), peso(ay + (i - 1.5) / f + 1.5)]); for (let j = 0; j < 260; j++) { const b = W[j][1]; for (let i = 0; i < 260; i++) { const a = W[i][0]; let v = 0; for (let r = 0; r < 4; r++) { const o = (b[0] + r) * 260 + a[0]; v += (h[o] * a[1] + h[o + 1] * a[2] + h[o + 2] * a[3] + h[o + 3] * a[4]) * b[1 + r]; } H[j * 260 + i] = v; } } return { H, w: 260 }; }
const altCrua = (z, x, y) => R.I.d[z]?.has(x + '_' + y) ? lembrar(`F${z}/${x}_${y}`, async () => { const p = pixels(await lerImg('d', { z, x, y })), a = p.data, H = new Float32Array(a.length / 4); for (let q = 0; q < H.length; q++) H[q] = a[q * 4] * 256 + a[q * 4 + 1]; return { H, w: p.width }; }) : null;
async function relevoFino(z, x, y) {
  const fino = moldaAqui(z, x, y) ? 12 : 10, zd = Math.min(fino, z + 1);
  if (zd > z) { const T = await Promise.all([[0, 0], [1, 0], [0, 1], [1, 1]].map(([i, j]) => lerAlt(zd, 2 * x + i, 2 * y + j)));
    if (T.some(Boolean)) { const w = 516, H = new Float32Array(w * w); T.forEach((t, q) => { if (!t) return; const i = q & 1, j = q >> 1, r0 = j ? 0 : -2, r1 = j ? 258 : 256; for (let r = r0; r < r1; r++) { const a = i ? 2 : 0, b = i ? 260 : 258; H.set(t.H.subarray((r + 2) * 260 + a, (r + 2) * 260 + b), (j * 256 + r + 2) * w + i * 256 + a); } }); return { H, w, k: 512, ox: 1.5, oy: 1.5, zd }; } }
  let t = achar('d', z, x, y); if (!t) return null; if (fino > 10 && z >= 11) { const zt = Math.min(z, 12), d = z - zt; t = { z: zt, x: x >> d, y: y >> d, d }; } const f = 1 << t.d, q = await lerAlt(t.z, t.x, t.y); return { H: q.H, w: q.w, k: 256 / f, ox: (x / f - t.x) * 256 + 1.5, oy: (y / f - t.y) * 256 + 1.5, zd: t.z };
}
const altDe = q => (a, b) => { const X = a * q.k + q.ox, Y = b * q.k + q.oy, i = Math.max(0, Math.min(q.w - 2, Math.floor(X))), j = Math.max(0, Math.min(q.w - 2, Math.floor(Y))), u = X - i, v = Y - j, o = j * q.w + i, H = q.H; return (H[o] * (1 - u) + H[o + 1] * u) * (1 - v) + (H[o + q.w] * (1 - u) + H[o + q.w + 1] * u) * v; };
// mata fixa no mundo: a mesma mancha da vista de longe (z9), com clareiras miúdas
const mata = (e0, X9, Y9) => e0 > .05 ? e0 + (vn(X9 / 42, Y9 / 32, 3) - .5) * .30 + (vn(X9 / 15, Y9 / 12, 4) - .5) * .16 + (vn(X9 / 3.6, Y9 / 3.1, 12) - .5) * .20 - .57 : -1;
const liso = (a, b, x) => { x = (x - a) / (b - a); x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); };
const GN = [0, 0];   // derivada de um ruído suave
function gn(x, y, s) { const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, u = a * a * a * (a * (a * 6 - 15) + 10), v = b * b * b * (b * (b * 6 - 15) + 10), du = 30 * a * a * (a * (a - 2) + 1), dv = 30 * b * b * (b * (b - 2) + 1), p = h2(i, j, s), q = h2(i + 1, j, s), r = h2(i, j + 1, s), t = h2(i + 1, j + 1, s), k = p - q - r + t; GN[0] = du * (q - p + k * v); GN[1] = dv * (r - p + k * u); }
async function sombreado(z, x, y, cam) {
  const q = await relevoFino(z, x, y); if (!q) return null; const N = z >= 11 ? 448 : 384, eco = await ecoAmostra(z, x, y), mul = new ImageData(N, N), luz = new ImageData(N, N), A = mul.data, B = luz.data, H = q.H, w = q.w, esc9 = 2 ** (9 - z), gx = x * L, gy = y * L;
  const cel = 40075016.7 * Math.cos(Math.atan(Math.sinh(Math.PI * (1 - 2 * (y + .5) / 2 ** z)))) / 2 ** q.zd / 256, K = 1.75 / cel;
  const M = N / 88 | 0, n = Math.ceil(N / M) + 2, E = [new Float32Array(n * n), new Float32Array(n * n), new Float32Array(n * n)];       // vegetação em grade larga
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const X = (i * M + .5) * L / N, Y = (j * M + .5) * L / N, e = eco(Math.min(X, 511.9), Math.min(Y, 511.9)), o = j * n + i; E[0][o] = cam.florestas ? liso(-.10, .10, mata(e[0], (gx + X) * esc9, (gy + Y) * esc9)) : 0; E[1][o] = cam.campos ? liso(.3, .6, e[2]) : 0; E[2][o] = e[1] === 2 ? 1 : 0; }
  const wx = [], base = v => { const i = Math.floor(v), t = v - i, a = 1 - t; return [i - 1, a * a * a / 6, (4 - 6 * t * t + 3 * t * t * t) / 6, (4 - 6 * a * a + 3 * a * a * a) / 6, t * t * t / 6, -a * a / 2, (3 * t * t - 4 * t) / 2, -(3 * a * a - 4 * a) / 2, t * t / 2]; };
  for (let i = 0; i < N; i++) { const b = base((i + .5) / N * q.k + q.ox); b[0] = Math.max(0, Math.min(w - 4, b[0])); wx.push(b); }
  const fr = [0, 0, 0], est = cam.est || '', latM = Math.atan(Math.sinh(Math.PI * (1 - 2 * (y + .5) / 2 ** z))) * 180 / Math.PI, linhaNeve = est === 'inverno' ? Math.max(-300, Math.min(3000, (37.4 - latM) * 230 + 260)) : est === 'primavera' || est === 'outono' ? Math.min(PF.neve, 1750 + (36 - latM) * 130) : PF.neve, macia = est === 'inverno' ? 190 : 80, solta = est === 'inverno' ? .38 : 1;
  for (let j = 0; j < N; j++) { const wy = base((j + .5) / N * q.k + q.oy); wy[0] = Math.max(0, Math.min(w - 4, wy[0]));
    for (let i = 0; i < N; i++) { const a = wx[i]; let h = 0, dx = 0, dy = 0; for (let r = 0; r < 4; r++) { const o = (wy[0] + r) * w + a[0], c0 = H[o], c1 = H[o + 1], c2 = H[o + 2], c3 = H[o + 3], s = c0 * a[1] + c1 * a[2] + c2 * a[3] + c3 * a[4]; h += s * wy[1 + r]; dy += s * wy[5 + r]; dx += (c0 * a[5] + c1 * a[6] + c2 * a[7] + c3 * a[8]) * wy[1 + r]; }
      let sx = dx * K, sy = dy * K; const inc = Math.sqrt(sx * sx + sy * sy), X9 = (gx + (i + .5) * L / N) * esc9, Y9 = (gy + (j + .5) * L / N) * esc9;
      if (z >= 11 && inc > .10) { const f = Math.min(1, inc) * (z === 11 ? .45 : .55), cx = X9 * .8 + Y9 * .6, cy = Y9 * .8 - X9 * .6; gn(cx / 2.3, cy / 2.3, 51); let gx1 = GN[0], gy1 = GN[1]; if (z >= 12) { gn(cx / 1.05 + 7, cy / 1.05, 52); gx1 += GN[0] * .5; gy1 += GN[1] * .5; } sx += (gx1 * .8 - gy1 * .6) * f; sy += (gx1 * .6 + gy1 * .8) * f; }
      const nl = (sx * .56 + sy * .60 + .57) / Math.sqrt(1 + sx * sx + sy * sy) - .57, o = (j * N + i) * 4;
      const ex = i / M, ey = j / M, i0 = ex | 0, j0 = ey | 0, uu = ex - i0, vv = ey - j0, b0 = j0 * n + i0; for (let c = 0; c < 3; c++) { const t = E[c]; fr[c] = (t[b0] * (1 - uu) + t[b0 + 1] * uu) * (1 - vv) + (t[b0 + n] * (1 - uu) + t[b0 + n + 1] * uu) * vv; }
      const fl = fr[0], br = fr[1], al = liso(1500, 2700, h), pe = liso(.55, 1.5, inc) * .8; let cr = 1, cg = 1, cb = 1;
      cr *= 1 - fl * .235; cg *= 1 - fl * .165; cb *= 1 - fl * (.30 + .06 * fr[2]); cr *= 1 - br * .17; cg *= 1 - br * .07; cb *= 1 - br * .06;
      if (est === 'outono') { cr *= 1.01 + fl * .05; cg *= .975 - fl * .055; cb *= .92 - fl * .11; } else if (est === 'inverno') { cr *= .975; cg *= .965 - fl * .035; cb *= .985 + fl * .05; } else if (est === 'primavera') { cr *= .965; cg *= 1.0; cb *= .94; }
      const roc = Math.max(al * .55, pe * .5); cr *= 1 - roc * .16; cg *= 1 - roc * .15; cb *= 1 - roc * .04;
      if (cam.relevo) { const k = -nl * 1.75; if (z <= 9) { if (k > 0) { const q = Math.min(1, k) * .84; cr *= 1 - q * .56; cg *= 1 - q * .70; cb *= 1 - q * .80; } } else if (k > .07) { /* abaixo disso não há degrau a pintar */ aguadaDaEncosta(k, z === 10 ? 0 : (vn(X9 * 2.1, Y9 * 2.1, 55) - .5) * .13 + (vn(X9 * 9, Y9 * 9, 56) - .5) * .05); cr *= TOM[0]; cg *= TOM[1]; cb *= TOM[2]; } else if (k > 0) { const m = 1 - k * .06; cr *= m; cg *= m; cb *= m; }
        const v = nl > 0 ? Math.min(z <= 9 ? .62 : .5, nl * 1.6) : 0; B[o] = 255; B[o + 1] = 247; B[o + 2] = 218; B[o + 3] = v * 255; }
      const nv = cam.relevo && h - linhaNeve > -562 ? liso(0, macia, h - linhaNeve - (vn(X9 * .9, Y9 * .9, 53) - .5) * 620 * solta - (vn(X9 * 3, Y9 * 3, 54) - .5) * 260 * solta + (sy > 0 ? 120 : -120) * Math.min(1, inc)) * (1 - pe * .35) : 0;       // neve nos cumes
      if (nv > .01) { const s = nl < 0 ? Math.max(.62, 1 + nl * .75) : 1; cr = cr * (1 - nv) + nv * s; cg = cg * (1 - nv) + nv * (s * .985); cb = cb * (1 - nv) + nv * Math.min(1, s * 1.05); B[o] = 253; B[o + 1] = 250; B[o + 2] = 242; B[o + 3] = Math.max(B[o + 3], nv * (nl < 0 ? .52 : .90) * 255); }
      A[o] = cr * 255; A[o + 1] = cg * 255; A[o + 2] = cb * 255; A[o + 3] = 255; } }
  return Promise.all([createImageBitmap(mul), createImageBitmap(luz)]);
}
// contorno arredondado, para as margens dos lagos vistas de perto
function redondo(listas, k, ox, oy, fechar) { const p = new Path2D(); for (const a of listas) { const q = []; let x = 0, y = 0; for (let i = 0; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; q.push([x * k + ox, y * k + oy]); } if (q.length < 3) continue; const r = suave(q, fechar, 3); r.forEach((v, i) => i ? p.lineTo(v[0], v[1]) : p.moveTo(v[0], v[1])); if (fechar) p.closePath(); } return p; }
// ondinhas curtas espalhadas no leito, nunca no meio em fila
function ondinhas(g, rios, k, ox, oy, u, fw, gx, gy, S) { const A = new Path2D(), B = new Path2D(); for (const a of rios) { let x = 0, y = 0, px = 0, py = 0, falta = 0; for (let i = 0; i < a.length; i += 3) { x += a[i]; y += a[i + 1]; const w = a[i + 2] / 10 * fw * u, X = x * k + ox, Y = y * k + oy, l = Math.hypot(X - px, Y - py); if (i && l > .01 && w > 4.4 * u) { const dx = (X - px) / l, dy = (Y - py) / l; let t = falta; for (; t < l; ) { const cx = px + dx * t, cy = py + dy * t; if (cx > -20 && cy > -20 && cx < S + 20 && cy < S + 20) { const q = Math.round(gx + cx / u), r = Math.round(gy + cy / u), e = (h2(q, r, 95) - .5) * w * .62, c = (2.2 + 4.2 * h2(q, r, 96)) * u, P = h2(q, r, 97) < .6 ? A : B, mx = cx - dy * e, my = cy + dx * e; P.moveTo(mx - dx * c, my - dy * c); P.quadraticCurveTo(mx - dy * .9 * u, my + dx * .9 * u, mx + dx * c, my + dy * c); } t += (7 + 15 * h2(Math.round(t * 7), i, 98)) * u; } falta = t - l; } px = X; py = Y; } } g.lineCap = 'round'; g.lineWidth = .95 * u; g.strokeStyle = '#eef0dc'; g.globalAlpha = .72; g.stroke(A); g.strokeStyle = '#4f6a68'; g.globalAlpha = .55; g.stroke(B); g.globalAlpha = 1; }
const AGUA = '#869c98';
// nas terras em chamas correm rios de lava; no inverno eterno, de gelo; na terra morta, de água preta
const CORRE = { fogo: ['#5a1a08', '#d8541a', '#ffc45a'], gelo: ['#8fb0c0', '#dcecf2', '#ffffff'], sombra: ['#181216', '#3a3040', '#574a5e'], fungos: ['#3c3a4a', '#7f8fa0', '#b9a7c4'] };
async function correntes(g, z, x, y, u, S) { const n = 2 ** z * L / W11, X0 = x * L / n, Y0 = y * L / n, l = L / n, T = MUNDO.terras.filter(t => CORRE[t.tipo] && t.cx[0] < X0 + l && t.cx[2] > X0 && t.cx[1] < Y0 + l && t.cx[3] > Y0); if (!T.length) return; const t = achar('v', z, x, y); if (!t) return; const V = await lerV(t), f = 1 << t.d, k = S * f / EXT, ox = -(x - t.x * f) * S, oy = -(y - t.y * f) * S, rios = z >= 10 && V.r1 ? V.r1 : V.r || [], fw = z >= 10 && V.r1 ? larguraDoRio(z) : 1, onda = { gx: x * L, gy: y * L, a: 0, t: .5 }, firme = caminho(V.f, k, ox, oy, true);
  for (const q of T) { const p = new Path2D(); q.q.forEach((v, i) => { const a = (v[0] - X0) * n * u, b = (v[1] - Y0) * n * u; i ? p.lineTo(a, b) : p.moveTo(a, b); }); p.closePath(); g.save(); g.clip(p); g.clip(firme, 'evenodd'); const [c0, c1, c2] = CORRE[q.tipo]; if (q.tipo === 'fogo') { g.shadowColor = 'rgba(255,120,30,.8)'; g.shadowBlur = 7 * u; } g.fillStyle = c0; g.fill(fitas(rios, k, ox, oy, u, fw, -.6 * u, 0, onda)); g.shadowBlur = 0; g.fillStyle = c1; g.fill(fitas(rios, k, ox, oy, u, fw, 1.1 * u, 1.4 * u, onda)); g.fillStyle = c2; g.globalAlpha = .75; g.fill(fitas(rios, k, ox, oy, u, fw * .4, 1.2 * u, 2.2 * u, onda)); g.globalAlpha = 1; if (V.k) { g.fillStyle = c1; g.fill(caminho(V.k, k, ox, oy, true), 'evenodd'); } g.restore(); } }
// embaixo da terra: rocha escura rachada, com a claridade que sai das cidades
function escurecer(g, z, x, y, u, S) {
  const m = noMundo(z), gx = x * L / m, gy = y * L / m, l = L / m, P = Math.max(26, 18 / m); g.save(); g.globalCompositeOperation = 'multiply'; g.fillStyle = '#6e6055'; g.fillRect(0, 0, S, S); g.globalCompositeOperation = 'source-over'; g.lineCap = g.lineJoin = 'round'; g.strokeStyle = '#1d1510';
  for (let j = Math.floor(gy / P) - 1; j <= (gy + l) / P + 1; j++) for (let i = Math.floor(gx / P) - 1; i <= (gx + l) / P + 1; i++) { let X = (i + h2(i, j, 121)) * P, Y = (j + h2(i, j, 122)) * P, a = h2(i, j, 123) * 6.28; g.globalAlpha = .16 + h2(i, j, 124) * .3; g.lineWidth = (.6 + h2(i, j, 125) * 1.2) * Math.sqrt(m) * u; g.beginPath(); g.moveTo((X - gx) * m * u, (Y - gy) * m * u); for (let k = 0; k < 4; k++) { a += (h2(i * 5 + k, j, 126) - .5) * 1.8; X += Math.cos(a) * P * .22; Y += Math.sin(a) * P * .22; g.lineTo((X - gx) * m * u, (Y - gy) * m * u); } g.stroke(); }
  g.globalAlpha = 1; const n = 2 ** z; for (const c of MUNDO.lugares) { if (!c.pl || !c.cid.baixo) continue; const X = (c.pl.q[0] * n - x) * S, Y = (c.pl.q[1] * n - y) * S, r = c.pl.alcance * c.pl.e * n * S * 1.55; if (X < -r || Y < -r || X > S + r || Y > S + r) continue; const q = g.createRadialGradient(X, Y, r * .2, X, Y, r); q.addColorStop(0, 'rgba(255,196,110,.42)'); q.addColorStop(.6, 'rgba(240,160,80,.20)'); q.addColorStop(1, 'rgba(240,150,70,0)'); g.fillStyle = q; g.fillRect(0, 0, S, S); }
  g.restore(); }
// o papel cresce com o chão, para um ladrilho emendar no vizinho de outro nível
async function pintarChao({ z, x, y, u, cam }) {
  const { S, c, g } = tela(u), papel = papelaria(g, x, y, u, S, Math.max(.5, PF.estilo ? Math.min(2.6, noMundo(z)) : noMundo(z))), tinge = () => { g.fillStyle = 'rgba(96,126,126,.50)'; g.fillRect(0, 0, S, S); };
  papel(R.mar); const t = achar('v', z, x, y); if (!t) { await pintarMar(g, { z, x, y, u, S }); granular(g, x, y, u, .42); return c; }
  const V = await lerV(t), f = 1 << t.d, k = S * f / EXT, ox = -(x - t.x * f) * S, oy = -(y - t.y * f) * S, nervo = { a: Math.max(0, z - 9) * .9, gx: x * L, gy: y * L, S }, terra = litoral(V.f, k, ox, oy, true, u, nervo), costa = litoral(V.c || [], k, ox, oy, false, u, nervo);
  g.lineJoin = g.lineCap = 'round';
  // mar: fundo, raso, espuma e ondas (a largura é do mundo, para casar entre ladrilhos de níveis vizinhos)
  const beira = temBeira(V.c, k, ox, oy, S, Math.min(S, 280 * noMundo(z) * u)); await pintarMar(g, { z, x, y, u, S, t });
  // espuma rente à praia
  if (beira) { g.save(); g.clip(avesso(terra, S), 'evenodd'); const w = Math.max(.7, Math.min(2.4, noMundo(z))); g.strokeStyle = '#f3ecd2'; g.globalAlpha = .34; g.lineWidth = 9 * w * u; g.stroke(costa); g.globalAlpha = .62; g.lineWidth = 4.2 * w * u; g.stroke(costa); g.restore(); }
  g.save(); g.clip(terra, 'evenodd'); papel(R.terra);
  const [mul, luz] = await sombreado(z, x, y, cam) || [];
  if (mul) { g.globalCompositeOperation = 'multiply'; g.drawImage(mul, 0, 0, S, S); g.globalCompositeOperation = 'source-over'; }
  if (cam.altitude) { const q = achar('d', z, x, y); if (q) { g.globalAlpha = .6; g.globalCompositeOperation = 'multiply'; rasterar(g, (await altitude(q)).cor, q, x, y, S); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; } }
  if (luz && cam.relevo) g.drawImage(luz, 0, 0, S, S);
  if (cam.altitude) { const q = achar('d', z, x, y); if (q) curvas(g, await altitude(q), q, x, y, S, u); }
  if (cam.relevo) await penas(g, z, x, y, u, { seco: PF.estilo === 'grego' });
  if (beira) penumbra(g, avesso(terra, S), S, 12 * u, 'rgba(250,236,196,.75)');
  // logo depois da troca, a mata do mapa em 2D ainda se adivinha no chão, e some quando as árvores crescem
  if (z <= 11 && !PF.estilo && cam.florestas && !MUNDO.subsolo) { const c2 = new OffscreenCanvas(S, S), h = c2.getContext('2d'), sobe = z - t.z; await glifos(h, V, { z, x, y, u, S, k, ox, oy, sobe, cam: { ...cam, montanhas: 0, vulcoes: 0, campos: 0 }, t, terra }); h.globalCompositeOperation = 'source-atop'; h.fillStyle = 'rgba(150,160,88,.55)'; h.fillRect(0, 0, S, S); g.globalAlpha = z === 11 ? .20 : z === 10 ? .40 : .50; g.drawImage(c2, 0, 0); g.globalAlpha = 1; }
  if (cam.vulcoes && V.v) for (const v of V.v) { if (apagado(v, t)) continue; const X = v[0] * k + ox, Y = v[1] * k + oy, r = (v[2] === 3 ? 6 : 4.2) * u * 2 ** ((z - 10) * .86); if (X < -r * 5 || Y < -r * 5 || X > S + r * 5 || Y > S + r * 5) continue; const q = g.createRadialGradient(X, Y, 0, X, Y, r * 4); q.addColorStop(0, 'rgba(48,28,18,.78)'); q.addColorStop(.3, 'rgba(62,38,24,.55)'); q.addColorStop(1, 'rgba(62,38,24,0)'); g.fillStyle = q; g.fillRect(X - r * 4, Y - r * 4, r * 8, r * 8);
    if (!v[3]) { g.save(); g.translate(X, Y); g.lineCap = 'round'; const e = Math.max(2.6 * u, r * .62), P = new Path2D(); for (let i = 0; i <= 16; i++) { const a = i / 16 * 6.2832, q = e * (.84 + .3 * h2(i % 16, 5, 71)); i ? P.lineTo(Math.cos(a) * q, Math.sin(a) * q) : P.moveTo(Math.cos(a) * q, Math.sin(a) * q); } g.fillStyle = 'rgba(92,72,58,.75)'; g.fill(P); g.strokeStyle = '#2f1a0d'; g.lineWidth = Math.max(.9 * u, e * .13); g.stroke(P); g.lineWidth = Math.max(.7 * u, e * .07); g.globalAlpha = .75; g.beginPath(); for (let i = 0; i < 30; i++) { const a = i / 30 * 6.2832 + h2(i, 6, 71) * .16, q = e * (1.5 + 2.2 * h2(i, 7, 71)); g.moveTo(Math.cos(a) * e * 1.18, Math.sin(a) * e * 1.18); g.lineTo(Math.cos(a) * q, Math.sin(a) * q); } g.stroke(); g.restore(); }
    if (v[3]) { g.save(); g.translate(X, Y); const P = new Path2D(); for (let i = 0; i <= 14; i++) { const a = i / 14 * 6.2832, e = r * (.78 + .34 * h2(i % 14, v[3], 71)); i ? P.lineTo(Math.cos(a) * e, Math.sin(a) * e) : P.moveTo(Math.cos(a) * e, Math.sin(a) * e); } const b = g.createRadialGradient(0, 0, 0, 0, 0, r); b.addColorStop(0, '#f2a13c'); b.addColorStop(.45, '#cf4a14'); b.addColorStop(1, '#6e1f0a'); g.fillStyle = b; g.fill(P); g.strokeStyle = '#2f150a'; g.lineWidth = Math.max(1, r * .16); g.stroke(P); if (z >= 10) for (let i = 0; i < 4; i++) { const a = h2(i, v[3], 72) * 6.28; g.beginPath(); g.moveTo(Math.cos(a) * r * .8, Math.sin(a) * r * .8); for (let j = 1; j < 7; j++) { const e = a + (h2(i * 7 + j, v[3], 73) - .5) * .7; g.lineTo(Math.cos(e) * r * (.8 + j * .42), Math.sin(e) * r * (.8 + j * .42)); } g.strokeStyle = 'rgba(190,64,18,.75)'; g.lineWidth = Math.max(.8, r * .11); g.stroke(); } g.restore(); } }
  if (cam.rios) {
    const onda = { gx: x * L, gy: y * L, a: 0, t: .5 }; let rios, fw; if (z >= 10 && V.r1) { rios = V.r1; fw = larguraDoRio(z); if (z === 10) rios = rios.filter(a => { for (let i = 2; i < a.length; i += 3) if (a[i] > 12) return true; return false; }); } else { rios = V.r || []; fw = z === 9 ? 1.05 : 1; }
    g.strokeStyle = 'rgba(58,34,14,.20)'; g.fillStyle = 'rgba(58,34,14,.20)'; g.fill(fitas(rios, k, ox, oy, u, fw, -4.5 * u, 1.6 * u, onda));                          // margem úmida
    g.fillStyle = '#3d2412'; g.globalAlpha = .92; g.fill(fitas(rios, k, ox, oy, u, fw, 0, 0, onda)); g.globalAlpha = 1; g.fillStyle = AGUA; g.fill(fitas(rios, k, ox, oy, u, fw, 1.5 * u, 1.9 * u, onda));
    g.fillStyle = '#b4c3b8'; g.globalAlpha = .8; g.fill(fitas(rios, k, ox, oy, u, fw * .5, 1.5 * u, 2.4 * u, onda)); g.globalAlpha = 1;
    if (z >= 11) ondinhas(g, rios, k, ox, oy, u, fw, x * L, y * L, S);
    if (V.k) { const lg = redondo(V.k, k, ox, oy, true), bl = redondo(V.kl || [], k, ox, oy, false); g.save(); g.clip(lg, 'evenodd'); papel(R.mar, 700, 300); tinge(); g.fillStyle = 'rgba(150,170,164,.30)'; g.fillRect(0, 0, S, S); penumbra(g, avesso(lg, S), S, 14 * u, 'rgba(236,230,200,.6)'); penumbra(g, avesso(lg, S), S, 4 * u, 'rgba(50,30,14,.5)'); g.restore(); g.strokeStyle = TINTA; g.lineWidth = 1.5 * u; g.stroke(bl); }
  }
  g.restore();
  g.strokeStyle = TINTA; g.lineWidth = 1.7 * u; g.globalAlpha = .95; g.stroke(costa); g.globalAlpha = 1; granular(g, x, y, u, .42); if (MUNDO.subsolo) escurecer(g, z, x, y, u, S);
  return c;
}

// ---------- plantas, pedras e fumaça para a cena 3D: [x, y (0 a 1 no ladrilho), altura em m, figura, tamanho, subida, acaso]
let FIG = null; const CEL = 14;
// a vegetação do Mediterrâneo: pinheiro e abeto na serra, azinheira e oliveira brava na encosta, moita seca no resto; no Egito, tamareira só onde há água
function matoGrego({ poe, som, r1, r2, r3, r4, X9, Y9, h, inc, q0, brejo, z, uso, X, Y, tp, lav }) {
  const F = FIG, C = F.c.slice(0, 4), porte = .84 + r4 * .34, sul = Y9 > 105600; let bosque = false;                                    // y de z9 em px: abaixo da latitude 33 é Egito
  if (uso) { const T = uso(X, Y); if (T) { if (T.tipo === 'bosque') bosque = r2 < .97; else if (uso.d > 2) return false; } }
  if (sul) { if (brejo > .40 + (r3 - .5) * .2) { if (r2 < .55) poe(som(r1)(F.j), .72 + r4 * .2); else if (r2 > .93) poe(som(r1)(F.d), porte); return true; } if (q0 > 0 || bosque) { poe(r3 < .8 ? som(r1)(F.d) : som(r1)(F.y.slice(0, 1)), porte); return true; } if (z >= 10 && r3 > .985) poe(som(r1)(r2 < .5 ? F.p : F.a), .55 + r4 * .3); return true; }
  if (q0 > (inc > .95 ? .16 : 0) && h < 1980 || bosque) { if (h > 1150) poe(som(r3)(F.n), 1.0 * porte); else if (h > 620) poe(r3 < .62 ? som(r1)(F.n) : r3 < .82 ? som(r1)(F.m) : som(r1)(F.f), porte); else poe(r3 < .34 ? som(r1)(F.m) : r3 < .42 ? som(r1)(C) : r3 < .58 ? F.y[0] : som(r1)(F.f), porte * .95); return true; }
  if (h > 1980) { if (r3 < .12) poe(som(r1)(F.p), .5 + r4 * .4); return true; }
  if (brejo > .5 + (r3 - .5) * .2) { if (r2 < .6) poe(som(r1)(F.j), .72 + r4 * .2); return true; }
  if (lav && lav(X, Y)?.campo && inc < .075) return false;
  const tufo = vn(X9 / 7, Y9 / 6, 19), brava = vn(X9 / 21, Y9 / 18, 27) * .7 + vn(X9 / 6, Y9 / 5, 28) * .3;
  if (h > 900 && inc > .16 && brava > .56 && r3 < .5) { poe(som(r1)(F.n), .8 + r4 * .3); return true; }
  if (brava > .62 && r3 < .34 && inc < .7) { poe(r1 < .6 ? F.y[0] : r1 < .86 ? som(r2)(F.f) : som(r2)(C), .72 + r4 * .2); return true; }
  if (r3 < .035 + .50 * liso(.48, .78, tufo)) poe(som(r1)(F.a), .5 + r4 * .32); else if (z >= 10 && (inc > .5 ? r3 < .62 && r3 > .5 : r3 > .955)) poe(som(r1)(F.p), .42 + r4 * .4);
  else if (z >= 10 && r3 > .90) poe(som(r2)(h < 700 && tufo > .5 ? F.l : F.g), .58 + r4 * .24); else if (r3 > .885 && r3 < .892) poe(som(r2)(C), .86);
  return true; }
async function semear({ z, x, y, cam }) {
  FIG ||= (await json(R.base + desenho('arvores.json'))).q; const O = [], t = achar('v', z, x, y); if (!t) return { v: new Float32Array(0) };
  const [V, eco, q] = await Promise.all([lerV(t), ecoAmostra(z, x, y), relevoFino(z, x, y)]); if (!q) return { v: new Float32Array(0) }; const alt = altDe(q), n = 256, m = new OffscreenCanvas(n, n), g = m.getContext('2d', { willReadFrequently: true }), f = 1 << t.d, k = n * f / EXT, ox = -(x - t.x * f) * n, oy = -(y - t.y * f) * n, u = n / L;
  const tam = 22 * 1.22 ** (z - 9 + .3), px = v => v * u;        // tamanho da árvore em px quando este nível entra em cena
  g.fillStyle = '#fff'; g.fill(caminho(V.f, k, ox, oy, true), 'evenodd'); g.fillStyle = g.strokeStyle = '#000'; g.lineJoin = g.lineCap = 'round'; g.lineWidth = px(tam * .5); g.stroke(caminho(V.c || [], k, ox, oy, false));
  if (cam.rios) { const r = z >= 10 && V.r1 ? V.r1 : V.r || [], fw = z >= 10 && V.r1 ? larguraDoRio(z) : 1; g.fill(fitas(r, k, ox, oy, u, fw, -px(tam * .42), 1.6 * u, { gx: x * L, gy: y * L, a: 0, t: 0 })); if (V.k) { const l = caminho(V.k, k, ox, oy, true); g.fill(l, 'evenodd'); g.lineWidth = px(tam * .6); g.stroke(l); } }
  if (cam.rotas) for (const r of MUNDO.rotas) if ( !SOLTA.has(r.tipo) && (r.tipo === 'tunel') === !!MUNDO.subsolo && naVista(r, z, x, y)) { g.lineWidth = px(tam * .62); g.stroke(tracoMundo(r, z, x, y, n, false)); }
  if (cam.lugares) for (const l of MUNDO.lugares) { if (l.pl) { if (!!l.cid.baixo !== !!MUNDO.subsolo || !naVista(l.pl, z, x, y)) continue; const e = l.pl.e * 2 ** z * n, a = (l.pl.q[0] * 2 ** z - x) * n, b = (l.pl.q[1] * 2 ** z - y) * n; g.beginPath(); l.pl.P.forEach((p, i) => i ? g.lineTo(a + p[0] * e, b + p[1] * e) : g.moveTo(a + p[0] * e, b + p[1] * e)); g.closePath(); g.fill(); g.lineWidth = Math.max(px(tam * .5), e * l.pl.alcance * (PF.estilo === 'grego' ? .5 : l.cid.campos === false || l.cid.tipo === 'ruina' ? .4 : .1)); g.stroke(); continue; } const X = (l.q[0] * 2 ** z - x) * n, Y = (l.q[1] * 2 ** z - y) * n, r = px(tam * l.raio); if (X > -r && Y > -r && X < n + r && Y < n + r) { g.beginPath(); g.arc(X, Y, r, 0, 7); g.fill(); } }
  for (const v of V.v || []) { if (apagado(v, t)) continue; g.beginPath(); g.arc((v[0] * f / EXT - (x - t.x * f)) * n, (v[1] * f / EXT - (y - t.y * f)) * n, px((v[2] === 3 ? 15 : 11) * 2 ** (z - 10)), 0, 7); g.fill(); }
  const D = g.getImageData(0, 0, n, n).data, livre = (X, Y) => D[((Y * u | 0) * n + (X * u | 0)) * 4] > 127, e9 = 2 ** (9 - z), gx = x * L, gy = y * L, som = r => l => l[Math.floor(r * l.length) % l.length], cm = 40075016.7 * Math.cos(Math.atan(Math.sinh(Math.PI * (1 - 2 * (y + .5) / 2 ** z)))) / 2 ** z;
  const grego = PF.estilo === 'grego' && cam.florestas && cam.campos;
  const uso = cam.terras && usoDaTerra(z, x, y, 24, 8, false, true), lav = z >= 10 && cam.campos && cam.lugares && cam.terras && usoDaTerra(z, x, y, 24, 8, true, true), e11 = 2 ** (11 - z), aberto = z < 10 && cam.terras && !MUNDO.subsolo && !PF.estilo && abertoEm(z, x, y), Qd = z >= 10 && cam.terras && !MUNDO.subsolo ? await quadrasDe(gx * e11 - 18, gy * e11 - 18, (gx + L) * e11 + 18, (gy + L) * e11 + 18) : [], minas = cam.terras && !MUNDO.subsolo && !PF.estilo ? await Promise.all(MUNDO.terras.filter(t => t.tipo === 'mina' && t.fim > 6 && naVista({ cx: t.cx.map(v => v / W11) }, z, x, y)).map(planoDaCava)) : [], A = [], ARV = new Set([...FIG.f, ...FIG.o, ...FIG.m, ...FIG.c, ...FIG.b, ...FIG.salg || []]);
  for (let j = Math.ceil((gy - CEL) / CEL); j <= (gy + L + CEL) / CEL; j++) for (let i = Math.ceil((gx - CEL) / CEL); i <= (gx + L + CEL) / CEL; i++) {
    if (z > 8 && !(i & 1) && !(j & 1)) continue;                          // já plantado no nível de cima
    const r1 = h2(i, j, 101 + z), r2 = h2(i, j, 202 + z), r3 = h2(i, j, 303 + z), r4 = h2(i, j, 404 + z), X = (i + (r1 - .5) * .84) * CEL - gx, Y = (j + (r2 - .5) * .84) * CEL - gy; if (X < 0 || Y < 0 || X >= L || Y >= L || !livre(X, Y)) continue;
    const e = eco(X, Y), brejo = e[2], tp = e[1], X9 = (gx + X) * e9, Y9 = (gy + Y) * e9, q0 = mata(e[0], X9, Y9), a = X / L, b = Y / L, h = alt(a, b), d = .012, inc = Math.hypot(alt(Math.min(1, a + d), b) - alt(Math.max(0, a - d), b), alt(a, Math.min(1, b + d)) - alt(a, Math.max(0, b - d))) / (2 * d * cm), S = som(r3); if (h < .5) continue; if (MUNDO.subsolo) { if (r3 < .13) O.push(a, b, h, r2 < .5 ? som(r1)(FIG.cogu) : r2 < .74 ? som(r1)(FIG.cris) : som(r1)(FIG.p), .7 + r4 * .7, 0, r4); continue; }
    const poe = (fig, tm, sb = 0) => ARV.has(fig) ? A.push([h2(i, j, 505 + z), a, b, h, fig, tm, sb, r4]) : O.push(a, b, h, fig, tm, sb, r4);
    if (grego) { if (matoGrego({ poe, som, r1, r2, r3, r4, X9, Y9, h, inc, q0, brejo, z, uso, X, Y, tp, lav })) continue; }
    if (Qd.length) { const wx = (gx + X) * e11, wy = (gy + Y) * e11; let p = null; for (const q of Qd) if (wx > q.x0 - 18 && wx < q.x0 + 530 && wy > q.y0 - 18 && wy < q.y0 + 530 && (p = talhaoEm(q.G, wx, wy))) break; if (p && (!p.campo || cam.campos && cam.lugares)) { if (p.tipo === 'pasto' && z >= 11 && r3 > .88) poe(som(r1)(FIG.g), .44 + r4 * .15); continue; } }
    if (aberto && aberto((gx + X) * e11, (gy + Y) * e11)) continue;
    if (minas.length) { const wx = (gx + X) * e11, wy = (gy + Y) * e11; if (minas.some(C => distCava(C, wx, wy) > 0)) continue; }
    let bosque = false; if (uso) { const T = uso(X, Y); if (T) { if (T.tipo === 'bosque') bosque = r2 < .97; else { const dd = uso.d; if (dd > 2) { if (plantarUso(T, dd, { z, r1, r2, r3, r4, X9, Y9, h, som, inc, F: FIG, poe: (fig, tm, sb = 0, w = r4) => O.push(a, b, h, fig, tm, sb, w) }) !== 0) continue; } } } }
    if (cam.florestas && h < 2550 && (bosque || q0 > (inc > .95 ? .16 : 0))) {
      const porte = .84 + r4 * .36, man = vn(X9 / 26, Y9 / 22, 9), rub = vn(X9 / 34, Y9 / 30, 15);
      if (h > 2380) { if (r3 < .4) poe(som(r1)(FIG.a), .8 * porte); }
      else if (h > 1500) poe(S(FIG.c), .95 * porte);
      else if (tp === 2) poe(r2 < .1 && h < 900 ? S(FIG.m) : S(FIG.c), 1.12 * porte);
      else if (tp === 3) { const bam = vn(X9 / 9, Y9 / 8, 17); if (bam > .74 && h < 500) poe(S(FIG.b), porte * 1.02); else if (h < 90 && r2 < .34 || r2 < .08) poe(S(FIG.m), porte * 1.02); else if (r2 > .9) poe(S(FIG.c), porte * 1.05); else poe(FIG.f[(r3 < .55 ? 3 : 7) - (man > .62 ? 2 : 0)], porte); }
      else if (rub > .73 && r2 < .62) poe(S(FIG.o), porte); else if (r2 > .84 || h > 1250 && r2 > .4) poe(S(FIG.c), porte * 1.08); else poe(FIG.f[(Math.floor(man * 4) + (r3 < .35 ? 4 : 0) + (r3 > .8 ? 1 : 0)) % 8], porte);
      continue; }
    if (cam.florestas && q0 > -.10 && r3 < .16 && h < 2200) { poe(tp === 2 || h > 1300 ? som(r1)(FIG.c) : r1 < .3 ? som(r2)(FIG.a) : som(r2)(FIG.f), .92 + r4 * .2); continue; }
    // bosques ralos de cedro nas encostas, que no mapa de longe ficam escondidos pelos desenhos de montanha
    if (cam.florestas && inc > .13 && inc < 1 && h > 120 && h < 2350 && vn(X9 / 24, Y9 / 21, 27) * .75 + vn(X9 / 7, Y9 / 6, 28) * .25 > .50 && r3 < .62) { poe(tp === 3 && h < 700 && r1 > .45 ? som(r2)(FIG.f) : som(r1)(FIG.c), .84 + r4 * .3); continue; }
    if (!cam.campos) continue;
    if (lav) { const T = lav(X, Y); if (T?.campo && inc < .075 && q0 < -.02 && vn(X9 / 9, Y9 / 8, 61) + (1 - Math.hypot(lav.x0 + X * lav.e - T.c[0], lav.y0 + Y * lav.e - T.c[1]) / T.c[2]) * .6 > .55) { if (z === 10 && r3 < .02) poe(FIG.moin && r2 < .16 ? FIG.moin[0] : som(r1)(FIG.h), FIG.moin && r2 < .16 ? 1.9 : 1.5); else if (z === 11 && r3 < .012) poe(FIG.e[0], .74); continue; } }
    if (brejo > .40 + (r3 - .5) * .2) { if (FIG.salg && r2 > .90 && r1 < .5) poe(som(r3)(FIG.salg), .95 + r4 * .25); else if (r2 < .7) poe(som(r1)(FIG.j), .72 + r4 * .2); }
    else if ((inc > .75 || h > 2300) && r3 < .20 && z >= 10) poe(som(r1)(FIG.p), .62 + r4 * .4);
        else if (z >= 10 && h < 2300) { const pr = vn(X9 / 7, Y9 / 6, 19), su = vn(X9 / 4.4, Y9 / 3.9, 21), fl = vn(X9 / 2.6, Y9 / 2.3, 23); if (su > .74 && h < 1100 && r3 < .72) poe(som(r1)(FIG.u), .86 + r4 * .3); else if (fl > .83 && h < 700 && r3 < .6) poe(som(r1)(FIG.l), .62 + r4 * .22); else if (r3 < .025 + .46 * liso(.50, .78, pr)) poe(som(r1)(FIG.g), .66 + r4 * .24); else if (r3 > .968) poe(som(r2)(FIG.a), .7); else if (r3 > .958) poe(som(r2)(FIG.p), .5 + r4 * .3); else if (r3 > .949) poe(som(r2)(h > 1300 ? FIG.c : FIG.f), 1.02); }
  }
  for (const C of minas) Qd.push({ O: C.figuras });
  for (const q of Qd) for (const [n, [f, i], wx, wy, tm] of q.O) { if (n !== z) continue; const a = (wx / e11 - gx) / L, b = (wy / e11 - gy) / L; if (a < 0 || b < 0 || a >= 1 || b >= 1) continue; const F = FIG[f]; if (F) O.push(a, b, alt(a, b), F[i % F.length], tm, 0, h2(Math.round(wx), Math.round(wy), 174)); }
  // pomar: árvores em fila
  if (uso && z === 10 && uso.T.some(T => T.tipo === 'pomar')) { const ps = 9.5; for (let j = Math.ceil(gy / ps); j < (gy + L) / ps; j++) for (let i = Math.ceil(gx / ps); i < (gx + L) / ps; i++) { const X = i * ps - gx, Y = j * ps - gy; if (!livre(X, Y)) continue; const T = uso(X, Y); if (!T || T.tipo !== 'pomar' || uso.d < 8 || h2(i, j, 95) < .06) continue; const h = alt(X / L, Y / L); if (h > .5) O.push(X / L, Y / L, h, FIG.y[vn((gx + X) / 60, (gy + Y) / 60, 96) > .52 ? 1 : 0], .74 + h2(i, j, 97) * .14, 0, h2(i, j, 98)); } }
  const fu = []; if (cam.vulcoes && V.v && z === 9) for (const v of V.v) { const a = v[0] * f / EXT - (x - t.x * f), b = v[1] * f / EXT - (y - t.y * f); if (!v[3] || a < 0 || b < 0 || a >= 1 || b >= 1 || apagado(v, t)) continue; const h = alt(a, b), g_ = v[2] >= 2 ? 1.15 : .85; for (let i = 0; i < 7; i++) fu.push(a, b, h, FIG.s[(i + v[3]) % 2], g_ * (.85 + i * .30), (.02 + i * .175) * g_, 10 + i + h2(v[3], i, 9) * .9); }
  const baixas = O.length / 7; A.sort((p, q) => p[0] - q[0]); for (const p of A) for (let i = 1; i < 8; i++) O.push(p[i]);
  return { v: new Float32Array(O), f: new Float32Array(fu), baixas };
}
// onde a estrada cruza um rio de verdade: [x, y, rumo, largura do rio] em px css do ladrilho (com folga para não cortar na emenda)
function cruzamentos(rios, r, z, x, y, k, ox, oy, fw) {
  const G = new Map(), cel = 10, F = 40, n = 2 ** z, O = []; for (const a of rios) { let X = 0, Y = 0, px, py; for (let i = 0; i < a.length; i += 3) { X += a[i]; Y += a[i + 1]; const w = a[i + 2] / 10, cx = X * k + ox, cy = Y * k + oy; if (i && w > 2.5 && cx > -F && cy > -F && cx < L + F && cy < L + F) { const m = Math.max(1, Math.ceil(Math.hypot(cx - px, cy - py) / cel)); for (let j = 0; j <= m; j++) { const key = `${Math.floor((px + (cx - px) * j / m) / cel)}_${Math.floor((py + (cy - py) * j / m) / cel)}`, g = G.get(key) || G.set(key, []).get(key); if (!g.length || g.at(-1)[2] !== cx || g.at(-1)[3] !== cy) g.push([px, py, cx, cy, w * fw]); } } px = cx; py = cy; } }
  if (!G.size) return O; for (let i = 1; i < r.q.length; i++) { const ax = (r.q[i - 1][0] * n - x) * L, ay = (r.q[i - 1][1] * n - y) * L, bx = (r.q[i][0] * n - x) * L, by = (r.q[i][1] * n - y) * L; if (Math.max(ax, bx) < -F || Math.max(ay, by) < -F || Math.min(ax, bx) > L + F || Math.min(ay, by) > L + F) continue; const l = Math.hypot(bx - ax, by - ay), m = Math.max(1, Math.ceil(l / 5)), vistos = new Set();
    for (let j = 0; j <= m; j++) { const cX = Math.floor((ax + (bx - ax) * j / m) / cel), cY = Math.floor((ay + (by - ay) * j / m) / cel); for (let p = -1; p <= 1; p++) for (let q = -1; q <= 1; q++) for (const e of G.get(`${cX + p}_${cY + q}`) || []) { if (vistos.has(e)) continue; vistos.add(e); const [x1, y1, x2, y2, w] = e, den = (bx - ax) * (y2 - y1) - (by - ay) * (x2 - x1); if (Math.abs(den) < 1e-6) continue; const t = ((x1 - ax) * (y2 - y1) - (y1 - ay) * (x2 - x1)) / den, v = ((x1 - ax) * (by - ay) - (y1 - ay) * (bx - ax)) / den; if (t < 0 || t > 1 || v < 0 || v > 1) continue; const X = ax + (bx - ax) * t, Y = ay + (by - ay) * t, sen = Math.abs(den) / (l * Math.hypot(x2 - x1, y2 - y1) || 1); if (O.some(o => Math.hypot(o[0] - X, o[1] - Y) < (PF.estilo ? 14 : 34) * noMundo(z) + 6)) continue; O.push([X, Y, Math.atan2(by - ay, bx - ax), w / Math.max(.45, sen)]); } } }
  return O; }
// dentro da cidade a estrada passa numa ponte de tábuas igual às das ruas
function pinguela(g, [X, Y, rumo, larg], z, u) { const m = noMundo(z), c = (larg * 1.15 + 1.6 * m) * u, w = Math.min(c * .5, 2.1 * m * u); g.save(); g.translate(X * u, Y * u); g.rotate(rumo); g.fillStyle = 'rgba(44,26,12,.3)'; g.fillRect(-c / 2, -w / 2 + .4 * m * u, c, w); g.fillStyle = '#4a2c16'; g.fillRect(-c / 2 - .1 * m * u, -w / 2 - .1 * m * u, c + .2 * m * u, w + .2 * m * u); g.fillStyle = '#b48552'; g.fillRect(-c / 2, -w / 2, c, w); g.strokeStyle = 'rgba(70,42,20,.5)'; g.lineWidth = Math.max(.4, .1 * m) * u; g.beginPath(); for (let i = -c / 2 + .6 * m * u; i < c / 2; i += Math.max(1.6, .6 * m) * u) { g.moveTo(i, -w / 2); g.lineTo(i, w / 2); } g.stroke(); g.restore(); }
const naCidade = (X, Y) => !PF.estilo && MUNDO.lugares.some(({ pl, cid }) => { if (!pl || cid.tipo !== 'cidade' || cid.baixo || X < pl.cx[0] || X > pl.cx[2] || Y < pl.cx[1] || Y > pl.cx[3]) return false; const a = (X - pl.q[0]) / pl.e, b = (Y - pl.q[1]) / pl.e, P = pl.P; let d = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if (P[i][1] > b !== P[j][1] > b && a < (P[j][0] - P[i][0]) * (b - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) d = !d; return d; });
function ponte(g, [X, Y, rumo, larg], z, u, tri) { const m = noMundo(z), c = (larg * 1.25 + 5 * m) * u; let w = (tri ? 3.6 : 7) * m * u; const t = Math.max(.8, 1.15 * m) * u; if (!PF.estilo) w = Math.min(w, c * .5); if (PF.estilo === 'grego') return pontePedra(g, X * u, Y * u, rumo, c, w, t, m, u); g.save(); g.translate(X * u, Y * u); g.rotate(rumo); g.fillStyle = 'rgba(44,26,12,.35)'; g.fillRect(-c / 2, -w / 2 + 1.4 * m * u, c, w); g.fillStyle = '#b07a45'; g.fillRect(-c / 2, -w / 2, c, w); g.strokeStyle = 'rgba(74,42,18,.7)'; g.lineWidth = Math.max(.5, .5 * m) * u; g.beginPath(); for (let i = -c / 2 + 2 * m * u; i < c / 2; i += Math.max(2, 2.3 * m) * u) { g.moveTo(i, -w / 2); g.lineTo(i, w / 2); } g.stroke(); for (const e of [-1, 1]) { g.strokeStyle = '#3a1a0c'; g.lineWidth = t * 1.9; g.lineCap = 'round'; g.beginPath(); g.moveTo(-c / 2, e * w / 2); g.lineTo(c / 2, e * w / 2); g.stroke(); g.strokeStyle = '#b4452a'; g.lineWidth = t; g.stroke(); g.fillStyle = '#7c2a14'; for (const p of [-c / 2, 0, c / 2]) { g.beginPath(); g.arc(p, e * w / 2, t * 1.05, 0, 7); g.fill(); } } g.restore(); }
// ponte de pedra: tabuleiro claro de lajes, parapeito grosso e a sombra do arco na água
function pontePedra(g, x, y, rumo, c, w, t, m, u) { g.save(); g.translate(x, y); g.rotate(rumo); g.fillStyle = 'rgba(44,26,12,.38)'; g.fillRect(-c / 2, -w / 2 + 1.7 * m * u, c, w); g.fillStyle = '#d3c39e'; g.fillRect(-c / 2, -w / 2, c, w); g.strokeStyle = 'rgba(92,66,38,.5)'; g.lineWidth = Math.max(.4, .42 * m) * u; g.beginPath(); const p = Math.max(2.6, 3.1 * m) * u; for (let i = -c / 2 + p, k = 0; i < c / 2; i += p, k++) { g.moveTo(i, -w / 2); g.lineTo(i, w / 2); g.moveTo(i - p, k % 2 ? -w / 6 : w / 6); g.lineTo(i, k % 2 ? -w / 6 : w / 6); } g.stroke(); g.lineCap = 'butt'; for (const e of [-1, 1]) for (const [cor, l] of [['#3f2a18', t * 2.2], ['#a8977a', t * 1.2]]) { g.strokeStyle = cor; g.lineWidth = l; g.beginPath(); g.moveTo(-c / 2 - (l > t * 2 ? t * .5 : 0), e * w / 2); g.lineTo(c / 2 + (l > t * 2 ? t * .5 : 0), e * w / 2); g.stroke(); } g.restore(); }
// onde há água, para casas, torres e navios: 0 terra, 1 mar ou lago, 2 rio
async function molhado({ z, x, y }) { const n = 256, O = new Uint8Array(n * n), t = achar('v', z, x, y); if (!t) return O.fill(1); const V = await lerV(t), f = 1 << t.d, k = n * f / EXT, ox = -(x - t.x * f) * n, oy = -(y - t.y * f) * n, c = new OffscreenCanvas(n, n), g = c.getContext('2d', { willReadFrequently: true }); g.fillStyle = '#f00'; g.fillRect(0, 0, n, n); g.fillStyle = '#000'; g.fill(caminho(V.f, k, ox, oy, true), 'evenodd'); g.fillStyle = '#0f0'; if (V.r1) g.fill(fitas(V.r1, k, ox, oy, .5, 1.1, -5, .8, { gx: 0, gy: 0, a: 0, t: 0 })); g.fillStyle = '#f00'; if (V.k) g.fill(caminho(V.k, k, ox, oy, true), 'evenodd'); const D = g.getImageData(0, 0, n, n).data; for (let i = 0; i < O.length; i++) O[i] = D[i * 4] > 127 ? 1 : D[i * 4 + 1] > 127 ? 2 : 0; return O; }

// o que há em volta de um ponto: altitude, inclinação, mata, brejo e água num raio de uns 6 km. O bestiário e o clima perguntam isto
async function sonda({ p: [lo, la] }) {
  const s = Math.sin(la * Math.PI / 180), X = (lo + 180) / 360, Y = .5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI), em = z => { const n = 2 ** z, x = Math.floor(X * n), y = Math.floor(Y * n); return [z, x, y, X * n - x, Y * n - y]; };
  const [z, x, y, a, b] = em(8), eco = await ecoAmostra(z, x, y), e9 = 2 ** (9 - z), kmPx = 40075 * Math.cos(la * Math.PI / 180) / 2 ** z / L, r = 6 / kmPx; let mt = 0, br = 0, n = 0;
  for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) { if (i * i + j * j > 10) continue; const u = a * L + i * r / 3, v = b * L + j * r / 3, e = eco(u, v); n++; if (mata(e[0], (x * L + u) * e9, (y * L + v) * e9) > 0) mt++; if (e[2] > .4) br++; }
  const w = em(9), A = await molhado({ z: 9, x: w[1], y: w[2] }), k = 40075 * Math.cos(la * Math.PI / 180) / 512 / 256, R6 = 5.5 / k, cx = w[3] * 256, cy = w[4] * 256; let ag = 0, rio = 0, m = 0; for (let i = -8; i <= 8; i++) for (let j = -8; j <= 8; j++) { if (i * i + j * j > 64) continue; const u = Math.round(cx + i * R6 / 8), v = Math.round(cy + j * R6 / 8); if (u < 0 || v < 0 || u > 255 || v > 255) continue; const q = A[v * 256 + u]; m++; if (q === 1) ag++; if (q === 2) rio++; }
  const q = await relevoFino(10, em(10)[1], em(10)[2]), h = q && altDe(q), c10 = em(10), d = 1.2 / (kmPx * L / 4), al = h ? h(c10[3], c10[4]) : 0, lim = v => Math.max(0, Math.min(1, v)), inc = h ? Math.atan(Math.hypot(h(lim(c10[3] + d), c10[4]) - h(lim(c10[3] - d), c10[4]), h(c10[3], lim(c10[4] + d)) - h(c10[3], lim(c10[4] - d))) / 2400) * 180 / Math.PI : 0;
  return { alt: Math.max(0, al), inc, mata: mt / n, brejo: br / n, agua: m ? ag / m : 1, rio: rio > 2 };
}

// quanto cada terreno refeito subiu ou desceu, numa grade larga: é o que a câmera precisa saber para passar por cima
const desnivel = async () => (await Promise.all([...MUNDO.fases[0].filter(t => t.tipo !== 'mina' || !PF.estilo), ...MUNDO.fases[1].filter(t => Math.abs(t.sobe) > 30)].map(T => lembrar('desnivel' + MUNDO.fases.flat().filter(t => t.m[0] < T.m[2] && t.m[2] > T.m[0] && t.m[1] < T.m[3] && t.m[3] > T.m[1]).map(t => t.s).join() + T.s, () => desnivelDe(T)))));
async function desnivelDe(T) { const n = 26, m = 14, [a, b, c, d] = [T.m[0] - m, T.m[1] - m, T.m[2] + m, T.m[3] + m], G = new Float32Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const X = (a + (c - a) * i / (n - 1)) / 1024, Y = (b + (d - b) * j / (n - 1)) / 1024, x = Math.floor(X), y = Math.floor(Y), t = await lerAlt(10, x, y), r = await altCrua(10, x, y); if (!t || !r) continue; const o = ((Y - y) * 256 + 2 | 0) * 260 + ((X - x) * 256 + 2 | 0); G[j * n + i] = t.H[o] - r.H[o]; } return { cx: [a / W11, b / W11, c / W11, d / W11], n, G }; }

// altitude para o relevo 3D: pontos nos cantos (como o MapLibre lê), com fração de metro
async function erguer({ z, x, y }) {
  const c = new OffscreenCanvas(256, 256), g = c.getContext('2d', { willReadFrequently: true }), o = g.createImageData(256, 256), d = o.data, t = await lerAlt(z, x, y), h = t && new Int16Array(t.H);
  for (let j = 0; j < 256; j++) for (let i = 0; i < 256; i++) { const q = (j * 256 + i) * 4; let v = 32768; if (t) { const k = (j + 2) * 260 + i + 2, H = t.H; v += (H[k] + H[k - 1] + H[k - 260] + H[k - 261]) / 4; } d[q] = v >> 8; d[q + 1] = v & 255; d[q + 2] = (v % 1) * 256; d[q + 3] = 255; }
  g.putImageData(o, 0, 0); return { bm: c.transferToImageBitmap(), h };
}

function curvas(g, A, t, x, y, S, u) {
  const f = 1 << t.d, n = 256 / f, i0 = Math.floor((x - t.x * f) * n) + 2, j0 = Math.floor((y - t.y * f) * n) + 2, s = S / n, { H, w, passo } = A, p = new Path2D(), pm = new Path2D();
  for (let j = -1; j <= n; j++) for (let i = -1; i <= n; i++) {
    const o = (j0 + j) * w + i0 + i, a = H[o], b = H[o + 1], c = H[o + w + 1], d = H[o + w]; if (a === undefined || c === undefined) continue;
    const mi = Math.min(a, b, c, d), ma = Math.max(a, b, c, d);
    for (let l = Math.ceil((mi + .01) / passo) * passo; l <= ma && l > 0; l += passo) {
      const q = [], X = (i + .5) * s, Y = (j + .5) * s; const e = (p1, p2, x1, y1, x2, y2) => { if ((p1 < l) !== (p2 < l)) { const v = (l - p1) / (p2 - p1); q.push(X + (x1 + (x2 - x1) * v) * s, Y + (y1 + (y2 - y1) * v) * s); } };
      e(a, b, 0, 0, 1, 0); e(b, c, 1, 0, 1, 1); e(c, d, 1, 1, 0, 1); e(d, a, 0, 1, 0, 0);
      const T = l % (passo * 5) === 0 ? pm : p; for (let r = 0; r + 3 < q.length; r += 4) { T.moveTo(q[r], q[r + 1]); T.lineTo(q[r + 2], q[r + 3]); } } }
  g.strokeStyle = 'rgba(92,48,18,.38)'; g.lineWidth = .7 * u; g.stroke(p); g.strokeStyle = 'rgba(92,48,18,.6)'; g.lineWidth = 1.2 * u; g.stroke(pm);
}

// vulcão que ficou dentro de uma terra de chão manso some: sem o cone, sobravam só a brasa e a fumaça
const apagado = (v, t) => { if (PF.estilo) return false; const e = 2 ** (11 - t.z) * 512, x = (t.x + v[0] / EXT) * e, y = (t.y + v[1] / EXT) * e; return MUNDO.terras.some(T => T.tipo in CALMO && x > T.cx[0] && x < T.cx[2] && y > T.cx[1] && y < T.cx[3] && fundo(T, x, y) > 20); };
// lago encostado no cume do grande pico parece bandeira: no mapa de longe ele fica de fora
function semLagos(V, z, x, y, k, ox, oy, u) { const P = z > 9 ? [] : MUNDO.terras.filter(t => t.tipo === 'pico' && naVista({ cx: [t.cx[0] / W11 - .3 / 2 ** z, t.cx[1] / W11 - .5 / 2 ** z, t.cx[2] / W11 + .3 / 2 ** z, t.cx[3] / W11 + .3 / 2 ** z] }, z, x, y)).map(t => medidaDoPico(t, z)); if (!P.length) return V;
  const fora = a => { let X = a[0], Y = a[1], x0 = X, x1 = X, y0 = Y, y1 = Y; for (let i = 2; i < a.length; i += 2) { X += a[i]; Y += a[i + 1]; x0 = Math.min(x0, X); x1 = Math.max(x1, X); y0 = Math.min(y0, Y); y1 = Math.max(y1, Y); } const cx = ((x0 + x1) / 2 * k + ox) / u + x * L, cy = ((y0 + y1) / 2 * k + oy) / u + y * L; return P.some(p => Math.abs(cx - p.X) < p.W * .62 && cy > p.B - p.H * 1.25 && cy < p.B - p.H * .55); };
  return { ...V, k: V.k.filter(a => !fora(a)), kl: (V.kl || []).filter(a => !fora(a)) }; }
async function glifos(g, V, { z, x, y, u, S, k, ox, oy, sobe, cam, t, terra }) {
  const fila = [], G = R.G, A = R.glifos; let verde = null;
  const OC = 4, ON = Math.ceil((L + 160) / OC), oc = new Uint8Array(ON * ON);      // ocupação das montanhas
  const uso = cam.terras && usoDaTerra(z, x, y, 24, z < 8 ? 4 : 8), daTerra = (X, Y) => uso && X > -23 && Y > -23 && X < L + 22 && Y < L + 22 ? uso(X, Y) : null;
  const marca = (X, Y, w) => { const rx = w * .46, ry = w * .30, cy = Y - w * .10; for (let j = Math.floor((cy - ry + 80) / OC); j <= (cy + ry + 80) / OC; j++) for (let i = Math.floor((X - rx + 80) / OC); i <= (X + rx + 80) / OC; i++) { if (i < 0 || j < 0 || i >= ON || j >= ON) continue; const ex = (i * OC - 80 - X) / rx, ey = (j * OC - 80 - cy) / ry; if (ex * ex + ey * ey < 1) oc[j * ON + i] = 1; } };
  // máscara: só terra firme, longe de rios, lagos e da linha da costa
  { const m = new OffscreenCanvas(ON, ON), q = m.getContext('2d', { willReadFrequently: true }), e = 1 / (OC * u); q.setTransform(e, 0, 0, e, 80 / OC, 80 / OC);
    q.fillStyle = '#fff'; q.fill(caminho(V.f, k, ox, oy, true), 'evenodd'); q.strokeStyle = q.fillStyle = '#000'; q.lineJoin = 'round'; q.lineWidth = 7 * u; q.stroke(caminho(V.c || [], k, ox, oy, false));
    if (cam.rios) { const r = z >= 11 && V.r1 ? V.r1 : V.r || []; q.fill(fitas(r, k, ox, oy, u, 1 + .3 * sobe, -7 * u, 0, { gx: x * L, gy: y * L, a: z >= 10 ? 12 : z >= 8 ? 5 : 2 })); if (V.k) { const l = caminho(V.k, k, ox, oy, true); q.fill(l, 'evenodd'); q.lineWidth = 8 * u; q.stroke(l); } }
    const d = q.getImageData(0, 0, ON, ON).data; for (let i = 0; i < oc.length; i++) if (d[i * 4] < 128) oc[i] = 1; }
  const vul = [], chao = terra;
  if (V.v && cam.vulcoes) for (const v of V.v) { if (apagado(v, t)) continue; const X = (v[0] * k + ox) / u, Y = (v[1] * k + oy) / u;
    if ((z <= 5 && v[2] < 3) || (z === 6 && v[2] < 2)) continue;
    const cheio = VT[Math.min(12, z)] * (.62 + .19 * v[2]), cabe = (v[4] ?? 4e7) / 4e7 * 2 ** z * L, w = z >= 11 ? cheio : Math.min(cheio, cabe), so = z < 11 && w < 24 && w < cheio; if (w < 9) continue; if (X < -w || Y < -w || X > L + w || Y > L + w * 1.2) continue;
    vul.push([X, Y, w]); marca(X, Y + w * .1, w * (z >= 11 ? 2.4 : 1.15)); const F = v[3] === 0;
    if (z >= 11 || so) { const wk = so ? w * 1.7 : w; fila.push([Y + wk * .30, 'K', F ? 0 : 1 + v[3] % 3, X, wk]); continue; }
    { const r = w * .78, q = g.createRadialGradient(X * u, (Y + w * .16) * u, 0, X * u, (Y + w * .16) * u, r * u); q.addColorStop(0, 'rgba(236,211,160,.95)'); q.addColorStop(.6, 'rgba(236,211,160,.7)'); q.addColorStop(1, 'rgba(236,211,160,0)'); g.save(); g.clip(chao, 'evenodd'); g.fillStyle = q; g.fillRect((X - r) * u, (Y + w * .16 - r) * u, 2 * r * u, 2 * r * u); g.restore(); }
    if (w >= 66) fila.push([Y + w * .40, 'W', F ? 0 : v[2] >= 2 ? 1 + v[3] % 3 : 4 + v[3] % 3, X, w * 1.1]); else fila.push([Y + w * .34, 'V', F ? 0 : v[2] >= 2 ? 1 + v[3] % 3 : 4 + v[3] % 3, X, w * 1.05]); }
  if (V.m && cam.montanhas) {
    // até z9 cada nível tem a sua lista; daí em diante são os mesmos picos de z9, maiores e mais raros
    const f = z - 9, esc = z <= 9 ? 1 : [1, 1.4, 1.8, 2.15][Math.min(3, f)], corte = [0, 0, 20, 25][Math.max(0, Math.min(3, f))], geo = [1, 1.45, 1.75, 2.05][Math.max(0, Math.min(3, f))];
    for (let i = 0; i < V.m.length; i += 5) {
      const X = (V.m[i] * k + ox) / u, Y = (V.m[i + 1] * k + oy) / u, w0 = V.m[i + 2], w = w0 * esc; if (X < -70 - w * geo || Y < -70 - w * geo || X > L + 70 + w * geo || Y > L + 80 + w * geo) continue;
      const alt = V.m[i + 3] * 15, mi = V.m[i + 4] * 25; let fora = false;
      for (const v of vul) { const ex = (X - v[0]) / (v[2] * .56 + w * .34), ey = (Y - v[1] - v[2] * .06) / (v[2] * .44 + w * .16); if (ex * ex + ey * ey < 1) { fora = true; break; } } if (fora) continue; { const T = daTerra(X, Y); if (T && T.tipo !== 'bosque' && T.tipo !== 'corte' && T.tipo !== 'queimada' && w < 40) continue; }
      marca(X, Y, z <= 9 ? w : w0 * geo); if (w0 < corte) continue;
      const wx = Math.round((V.m[i] / EXT + t.x) * 2048), wy = Math.round((V.m[i + 1] / EXT + t.y) * 2048), r = h2(wx, wy, 7);
      const tipo = w < 28 && alt < 480 && mi < 450 ? 'H' : w < 27 ? 'S' : w < 39 ? 'M' : w < 56 ? 'L' : 'X';
      fila.push([Y + w * .24, tipo, Math.floor(r * G[tipo].length), X, w]);
    }
  }
  if (cam.florestas || cam.campos) {
    const eco = await ecoAmostra(z, x, y), th = LIMIAR[Math.min(12, z)] ?? .42;
    const livre = (X, Y) => { const i = (X + 80) / OC | 0, j = (Y + 80) / OC | 0; return i < 0 || j < 0 || i >= ON || j >= ON || !oc[j * ON + i]; };
    const esc = z >= 11 ? 1.25 : z === 10 ? 1.1 : 1;
    if (cam.florestas) {
      const mi = [1, 1.12, 1.3, 1.55, 1.85, 2.15][Math.max(0, Math.min(5, z - 7))], cx = 5.3 * mi, cy = 3.6 * mi, gx = x * L, gy = y * L, F = (X, Y) => { const T = daTerra(X, Y); if (T) return T.tipo === 'bosque' ? .3 : -1; const e = eco(X, Y), n = (vn((gx + X) / 42, (gy + Y) / 32, 3) - .5) * (z >= 10 ? .46 : .30) + (z >= 10 ? (vn((gx + X) / 120, (gy + Y) / 95, 8) - .5) * .5 : 0) + (vn((gx + X) / 15, (gy + Y) / 12, 4) - .5) * .16; return e[0] > .05 ? e[0] + n - th : -1; };
      // no mapa principal a mata ganha uma aguada verde, que cresce com o zoom até encontrar o verde do chão em 3D
      const vz = PF.estilo ? 0 : [0, 0, 0, 0, .14, .19, .27, .36, .45, .52][z] || 0; if (vz) { const N = 128, im = new ImageData(N, N), D = im.data; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const X = (i + .5) * L / N, Y = (j + .5) * L / N, q = F(X, Y), a = liso(-.10, .05, q + (vn((gx + X) / 7, (gy + Y) / 6, 195) - .5) * .06); if (a <= 0) continue; const s = eco(X, Y)[1], m = vn((gx + X) / 40, (gy + Y) / 34, 196) * .6 + vn((gx + X) / 12, (gy + Y) / 10, 197) * .4, o = (j * N + i) * 4; D[o] = (s === 2 ? 150 : 184) - m * 22; D[o + 1] = (s === 2 ? 178 : 202) - m * 12; D[o + 2] = (s === 2 ? 118 : 112) - m * 14; D[o + 3] = a * vz * (.82 + .3 * m) * 255; } verde = new OffscreenCanvas(N, N); verde.getContext('2d').putImageData(im, 0, 0); }
      for (let j = Math.floor((gy - 20) / cy); j <= (gy + L + 24) / cy; j++) for (let i = Math.floor((gx - 18) / cx); i <= (gx + L + 18) / cx; i++) {
        const r1 = h2(i, j, 1), r2 = h2(i, j, 2), r4 = h2(i, j, 6), X = (i + (j & 1) * .5 + (r1 - .5) * .95) * cx - gx, Y = (j + (r2 - .5) * 1.1) * cy - gy;
        const q = F(X, Y); if (q < -.07 || !livre(X, Y - 1)) continue;
        const tp = eco(X, Y)[1], r3 = h2(i, j, 5);
        if (q < 0) { if (r3 < .10) fila.push([Y, tp === 2 ? 'p' : 'a', Math.floor(r1 * 18), X, (tp === 2 ? 6.6 : 8) * mi]); continue; }   // árvores soltas na orla
        if (tp === 2) { if (r3 < .55) continue; fila.push([Y, 'p', Math.floor(r1 * 18), X, (6.8 + r4 * 2.8) * mi]); }
        else { const beira = (F(X, Y + cy * 1.6) < 0 || !livre(X, Y + cy * 1.8)) && F(X, Y - cy * 2.5) > 0 && F(X - cx, Y) > 0 && F(X + cx, Y) > 0, m = vn((gx + X) / 150, (gy + Y) / 130, 9) * .7 + r4 * .3, tom = tp === 3 ? (m > .52 ? 'd' : 'g') : (m > .72 ? 'w' : m > .36 ? 'n' : 'g'), w = (6.1 + r4 * r4 * (z >= 10 ? 4.2 : 2.8)) * mi;
          if (beira) fila.push([Y + 1, 't', Math.floor(r1 * 8) + (tp === 3 ? 8 : 0), X, w]); else fila.push([Y, tom, Math.floor(r1 * G[tom].length), X, w]); }
      }
    }
    if (cam.campos) {
      const cx = 23, cy = 15, gx = x * L, gy = y * L;
      for (let j = Math.floor((gy - 12) / cy); j <= (gy + L + 14) / cy; j++) for (let i = Math.floor((gx - 20) / cx); i <= (gx + L + 20) / cx; i++) {
        const r1 = h2(i, j, 21), r2 = h2(i, j, 22), r3 = h2(i, j, 23), X = (i + (j & 1) * .5 + (r1 - .5) * .7) * cx - gx, Y = (j + (r2 - .5) * .8) * cy - gy, e = eco(X, Y);
        if (!livre(X, Y) || daTerra(X, Y)) continue;
        if (e[2] > .42 + (r3 - .5) * .2) { fila.push([Y, 'r', Math.floor(r1 * 12), X, 15]); continue; }
        if (e[1] > 0 && e[0] < th - .10 && z >= 5) { if (r3 < .20) fila.push([Y, 'i', Math.floor(r1 * 10), X, 11]); else if (r3 < .34) fila.push([Y, 'b', Math.floor(r1 * 10), X, 8]); else if (r3 < .39) fila.push([Y, 'a', Math.floor(r1 * 18), X, 9.5]); }
      }
    }
  }
  fila.sort((a, b) => a[0] - b[0]);
  for (const [by, tp, n, X, w] of fila) { const q = G[tp][n % G[tp].length], W = w * u, H = W * q[3] / q[2]; g.drawImage(A, q[0], q[1], q[2], q[3], X * u - W / 2, by * u - H, W, H); }
  if (verde) { g.save(); g.clip(terra, 'evenodd'); g.globalCompositeOperation = 'multiply'; g.imageSmoothingQuality = 'high'; g.drawImage(verde, 0, 0, S, S); g.restore(); }
}

// ---------- cidades: a planta nasce da água, da altitude e das estradas do lugar (o gerador está em cidade.js)
const CIRC = 40075016.68557849;
// a região em passos, em volta do centro, e quanto vale um passo em unidades do mapa
function regiao(l) {
  const c = l.cid; let P, F = 8, q = merc(l.p); const mp = Math.cos(l.p[1] * Math.PI / 180) * CIRC, max = c.tipo === 'vila' ? 420 : 640, min = 42;
  if (c.pts?.length > 2) { const M = c.pts.map(merc), k = M.map(p => [(p[0] - q[0]) * mp, (p[1] - q[1]) * mp]), o = cidadeDe.centro(k), r = Math.sqrt(Math.abs(cidadeDe.area(k)) / Math.PI); q = [q[0] + o[0] / mp, q[1] + o[1] / mp]; F = r / 8 > max ? r / max : r / 8 < min ? r / min : 8; P = suave(k.map(p => [(p[0] - o[0]) / F, (p[1] - o[1]) / F]), true); if (P.length > 60) P = P.filter((_, i) => i % Math.ceil(P.length / 60) === 0); }
  else P = (cidadeDe.contorno || (k => cidadeDe.redondo(k.raio, k.semente)))(c);
  const e = F / mp, a = Math.max(...P.map(p => Math.hypot(p[0], p[1]))); return { q, e, F, P, alcance: a, cx: [q[0] - a * 1.62 * e, q[1] - a * 1.62 * e, q[0] + a * 1.62 * e, q[1] + a * 1.62 * e], chao: cifra(JSON.stringify([l.p, F, P.map(p => [Math.round(p[0] * 4), Math.round(p[1] * 4)])])), chave: cifra(JSON.stringify([{ ...c, chave: 0, distritos: c.distritos?.map(d => [d.id, d.p, d.uso]) }, l.p])) };
}
// o que o terreno tem em volta: água ponto a ponto, altitude e as estradas que chegam
async function ambiente(l) {
  const { q: [X0, Y0], e, F, alcance } = l.pl, H = alcance * 1.62 * e, N = 700, q = N / (2 * H), c = new OffscreenCanvas(N, N), g = c.getContext('2d', { willReadFrequently: true }), A = new Map(); g.fillStyle = '#f00'; g.fillRect(0, 0, N, N);
  for (let x = Math.floor((X0 - H) * 1024); x <= Math.floor((X0 + H) * 1024); x++) for (let y = Math.floor((Y0 - H) * 1024); y <= Math.floor((Y0 + H) * 1024); y++) {
    const t = achar('v', 10, x, y); if (!t) continue; const V = await lerV(t), k = q / 2 ** t.z / EXT, ox = (t.x / 2 ** t.z - X0 + H) * q, oy = (t.y / 2 ** t.z - Y0 + H) * q, u = q / (L * 4096);
    g.save(); g.beginPath(); g.rect((x / 1024 - X0 + H) * q, (y / 1024 - Y0 + H) * q, q / 1024 + .5, q / 1024 + .5); g.clip(); g.fillStyle = '#000'; g.fill(caminho(V.f, k, ox, oy, true), 'evenodd'); g.fillStyle = '#0f0'; g.fill(fitas(V.r1 || V.r || [], k, ox, oy, u, 2.3, -2.2 * u, 0, { gx: 0, gy: 0, a: 0, t: 0 })); g.fillStyle = '#f00'; if (V.k) g.fill(caminho(V.k, k, ox, oy, true), 'evenodd'); g.restore(); }
  const D = g.getImageData(0, 0, N, N).data, onde = (x, y) => { const i = (x * e + H) * q | 0, j = (y * e + H) * q | 0; if (i < 0 || j < 0 || i >= N || j >= N) return 0; const o = (j * N + i) * 4; return D[o] > 127 ? 1 : D[o + 1] > 127 ? 2 : 0; };
  const ZA = H * 2 * 4096 > 9 ? 11 : 12, NA = 2 ** ZA; for (let x = Math.floor((X0 - H) * NA); x <= Math.floor((X0 + H) * NA); x++) for (let y = Math.floor((Y0 - H) * NA); y <= Math.floor((Y0 + H) * NA); y++) { const h = await lerAlt(ZA, x, y); if (h) A.set(x + '_' + y, h); }
  const alt = (x, y) => { const X = (X0 + x * e) * NA, Y = (Y0 + y * e) * NA, t = A.get(Math.floor(X) + '_' + Math.floor(Y)); if (!t) return 0; const a = (X % 1) * 256 + 1.5, b = (Y % 1) * 256 + 1.5, i = a | 0, j = b | 0, u = a - i, v = b - j, o = j * 260 + i, h = t.H; return Math.max(0, (h[o] * (1 - u) + h[o + 1] * u) * (1 - v) + (h[o + 260] * (1 - u) + h[o + 261] * u) * v); };
  const B = l.pl.cx, estradas = MUNDO.rotas.filter(r => !SOLTA.has(r.tipo) && r.tipo !== 'muralha' && (r.tipo === 'tunel') === !!l.cid.baixo && r.cx[0] < B[2] && r.cx[2] > B[0] && r.cx[1] < B[3] && r.cx[3] > B[1]).map(r => ({ t: r.tipo, pts: r.q.map(p => [(p[0] - X0) / e, (p[1] - Y0) / e]) }));
  return { agua: onde, alt, estradas };
}
const rotasPerto = l => MUNDO.rotas.filter(r => !SOLTA.has(r.tipo) && r.cx[0] < l.pl.cx[2] && r.cx[2] > l.pl.cx[0] && r.cx[1] < l.pl.cx[3] && r.cx[3] > l.pl.cx[1]).map(r => cifra(r.tipo + r.pts.join())).join('');
const moldesDe = l => { const c = l.pl.cx.map(v => v * W11); return MUNDO.fases.flat().filter(t => t.m[0] < c[2] && t.m[2] > c[0] && t.m[1] < c[3] && t.m[3] > c[1]).map(t => t.s).join(''); };
const planta = l => lembrar(`planta/${l.pl.chave}/${rotasPerto(l)}/${moldesDe(l)}`, async () => { const env = await ambiente(l), c = l.cid; env.semente = c.semente; const ds = c.distritos?.map(d => { const q = merc(d.p); return { ...d, x: (q[0] - l.pl.q[0]) / l.pl.e, y: (q[1] - l.pl.q[1]) / l.pl.e }; }); const S = cidadeDe.gerar({ ...c, P: l.pl.P, F: l.pl.F, distritos: ds }, env); S.alt = env.alt; return S; });
// desenha no ladrilho as cidades que passam por ele
async function assentar(g, z, x, y, u, S, em3d, cam) {
  const n = 2 ** z; for (const l of MUNDO.lugares) { if (!l.pl || !!l.cid.baixo !== !!MUNDO.subsolo || !(l.pl.cx[0] * n < x + 1 && l.pl.cx[2] * n > x && l.pl.cx[1] * n < y + 1 && l.pl.cx[3] * n > y)) continue; const p = await planta(l), e = l.pl.e * n * S, ox = (l.pl.q[0] * n - x) * S, oy = (l.pl.q[1] * n - y) * S, vis = [-ox / e, -oy / e, (S - ox) / e, (S - oy) / e], c = new OffscreenCanvas(S, S), k = c.getContext('2d', { willReadFrequently: true }), t = achar('v', z, x, y); if (!t) continue; const V = await lerV(t);
    k.setTransform(e, 0, 0, e, ox, oy); cidadeDe.solo(k, p, e, vis, { molhar() { const f = 1 << t.d, kk = S * f / EXT, a = -(x - t.x * f) * S, b = -(y - t.y * f) * S; k.save(); k.resetTransform(); k.globalCompositeOperation = 'destination-out'; k.fill(avesso(caminho(V.f, kk, a, b, true), S), 'evenodd'); if (cam.rios) { k.fill(fitas(V.r1 || V.r || [], kk, a, b, u, larguraDoRio(z), 0, 0, { gx: x * L, gy: y * L, a: 0, t: .5 })); if (V.k) k.fill(caminho(V.k, kk, a, b, true), 'evenodd'); } k.restore(); } });
    if (e > .12) { if (em3d && p.vestidos) vestir.sombras(k, p, vis, .5); else cidadeDe.sombras(k, p, e, vis, em3d ? .5 : .62); if (!em3d || z < 12) { cidadeDe.telhados(k, p, e, vis); cidadeDe.redondos?.(k, p, e, vis); } if (!em3d) cidadeDe.copas(k, p, e, vis); } if (em3d) await estacionar(c, z, x, y, cam, .8); g.drawImage(c, 0, 0); }
}
// à noite: o mesmo chão das cidades, dourado, só onde bate a luz dos lampiões
async function pintarLuz({ z, x, y, u, cam }) {
  const n = 2 ** z, vazio = () => { const v = new OffscreenCanvas(1, 1); v.getContext('2d'); return v; }, Q = z < 10 || !cam.lugares ? [] : MUNDO.lugares.filter(l => l.pl && !!l.cid.baixo === !!MUNDO.subsolo && !l.cid.baixo && l.pl.cx[0] * n < x + 1 && l.pl.cx[2] * n > x && l.pl.cx[1] * n < y + 1 && l.pl.cx[3] * n > y); if (!Q.length) return vazio();
  const { S, c, g } = tela(u); await assentar(g, z, x, y, u, S, true, { ...cam, est: '' }); g.globalCompositeOperation = 'source-atop'; g.fillStyle = 'rgba(255,214,140,.38)'; g.fillRect(0, 0, S, S); g.globalCompositeOperation = 'multiply'; g.fillStyle = '#ffc57c'; const m = new OffscreenCanvas(S, S), k = m.getContext('2d'); 
  { const b = new OffscreenCanvas(S, S), h = b.getContext('2d'); h.drawImage(c, 0, 0); g.fillRect(0, 0, S, S); g.globalCompositeOperation = 'destination-in'; g.drawImage(b, 0, 0); }
  for (const l of Q) { const p = await planta(l), e = l.pl.e * n * S, ox = (l.pl.q[0] * n - x) * S, oy = (l.pl.q[1] * n - y) * S; k.setTransform(e, 0, 0, e, ox, oy); lampioes(k, p, e, [-ox / e, -oy / e, (S - ox) / e, (S - oy) / e]); k.globalCompositeOperation = 'destination-out'; k.strokeStyle = k.fillStyle = '#000'; for (const q of p.fossos) { const v = new Path2D(); q.pts.forEach((a, i) => i ? v.lineTo(a[0], a[1]) : v.moveTo(a[0], a[1])); v.closePath(); if (q.lago) k.fill(v); else { k.lineWidth = q.w; k.stroke(v); } } k.globalCompositeOperation = 'source-over'; }
  g.globalCompositeOperation = 'destination-in'; g.drawImage(m, 0, 0); g.globalCompositeOperation = 'source-over'; return c; }
// altitude ao longo de um caminho ou em volta de uma área, lendo só os ladrilhos por onde ele passa
async function altEm(pts) { let Z = 12; const tiles = z => { const n = 2 ** z, s = new Set(); for (const [X, Y] of pts) s.add(Math.floor(X * n) + '_' + Math.floor(Y * n)); return s; }; let s = tiles(Z); while (s.size > 46 && Z > 9) s = tiles(--Z); const n = 2 ** Z, A = new Map(); for (const k of s) { const [x, y] = k.split('_').map(Number), h = await lerAlt(Z, x, y); if (h) A.set(k, h.H); }
  return (X, Y) => { X *= n; Y *= n; const h = A.get(Math.floor(X) + '_' + Math.floor(Y)); if (!h) return 0; const a = (X % 1) * 256 + 1.5, b = (Y % 1) * 256 + 1.5, i = a | 0, j = b | 0, u = a - i, v = b - j, o = j * 260 + i; return Math.max(0, (h[o] * (1 - u) + h[o + 1] * u) * (1 - v) + (h[o + 260] * (1 - u) + h[o + 261] * u) * v); }; }
// torre de muralha em cada jeito de construir: linhas de caixa em V, de torno em R
const PAR = { oriental: 2, pedra: 6, marmore: 5, areia: 7, rocha: 8, feerica: 12, gigante: 13, tendas: 1, gelo: 9, fungos: 10, madeira: 11 }, TET = { oriental: 5, pedra: 8, marmore: 18, areia: 18, rocha: 17, feerica: 12, gigante: 17, tendas: 21, gelo: 10, fungos: 14, madeira: 19 };
function torreDeMuro(E, x, y, h, an, l, H, V, R, ac) { const cx = (w, p, hp, ht, cu, ct, cp, b = 0, f = 0) => V.push(x, y, h, an, w, p, hp, ht, cu, ct, cp, ac, b, f), to = (r, hc, ht, pf, ct, cp, z = 0) => R.push(x, y, h, an, r, hc, ht, z, pf, ct, cp, ac, 1, 0);
  ({ oriental() { cx(l, l, H, 0, 1, 5, 2, 0, 3); cx(l * .86, l * .86, H * .3, l * .3, .5, 4, 0, H); }, pedra() { to(l * .56, H * 1.25, l * .95, 0, 8, 6); }, marmore() { to(l * .5, H * 1.2, l * .55, 1, 20, 5); }, areia() { to(l * .54, H * 1.2, 2, 7, 18, 7); to(l * .4, 1, l * .5, 1, 11, 7, H * 1.24); }, rocha() { cx(l * 1.1, l * 1.1, H * 1.15, 0, 1, 17, 8, 0, 9); cx(l * .7, l * .7, 3, l * .5, 0, 16, 8, H * 1.15); }, feerica() { to(l * .46, H * 1.3, l * 1.7, 5, 12 + (ac > .5), 12); }, gigante() { cx(l * 1.3, l * 1.05, H * 1.7, 0, 1, 5, 13, 0, 1); }, tendas() { cx(l * .7, l * .7, H * 1.2, l * .6, 0, 22, 1); }, gelo() { to(l * .55, 0, H * 2, 6, 10, 9); }, fungos() { to(l * .9, H * 1.1, l * .7, 4, 14 + (ac > .5), 10); }, madeira() { cx(l * .75, l * .75, H * 1.2, l * .7, 0, 19, 11); } })[E]?.(); }
/* obras grandes: a muralha que corta o mapa e o muro que segura um platô */
async function obra(m) {
  const r = MUNDO.rotas.find(r => r.id === m.lugar), T = !r && MUNDO.fases[1].find(t => t.id === m.lugar), Q = r ? r.q : T?.q.map(p => [p[0] / W11, p[1] / W11]); if (!Q) return null; const x0 = Math.min(...Q.map(p => p[0])), x1 = Math.max(...Q.map(p => p[0])), y0 = Math.min(...Q.map(p => p[1])), y1 = Math.max(...Q.map(p => p[1])), q = [(x0 + x1) / 2, (y0 + y1) / 2], mp = CIRC / Math.cosh(Math.PI * (1 - 2 * q[1])), F = 8, e = F / mp, L = Q.map(p => [(p[0] - q[0]) / e, (p[1] - q[1]) / e]), V = [], R = [], KIT = PF.estilo !== 'grego' && typeof vestir === 'function', nomes = [], forma = n => { let i = nomes.indexOf(n); if (i < 0) i = nomes.push(n) - 1; return 40 + i; }, fim = () => ({ formas: nomes, v: new Float32Array(V), r: new Float32Array(R), a: new Float32Array(0), q, e, F, alcance: 0, distritos: [] }), mapa = p => [q[0] + p[0] * e, q[1] + p[1] * e];
  if (T) { const c = cidadeDe.centro(L), pts = []; for (let i = 0; i < L.length; i++) { const a = L[i], b = L[(i + 1) % L.length], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 60)); for (let j = 0; j < n; j++) for (const f of [-22, 5, 32]) { const x = a[0] + (b[0] - a[0]) * j / n, y = a[1] + (b[1] - a[1]) * j / n, d = Math.hypot(x - c[0], y - c[1]) || 1; pts.push(mapa([x + (x - c[0]) / d * f, y + (y - c[1]) / d * f])); } } const A = await altEm(pts); V.push(...arrimo(L, (x, y) => A(...mapa([x, y])))); return fim(); }
  const E = r.estilo || 'pedra', H = 17 * (r.alt || 1), esp = 10 * (r.alt || 1) ** .5, passo = 22, P = []; let falta = 0; for (let i = 1; i < L.length; i++) { const [ax, ay] = L[i - 1], [bx, by] = L[i], l = Math.hypot(bx - ax, by - ay); let t = falta; for (; t < l; t += passo) P.push([ax + (bx - ax) * t / l, ay + (by - ay) * t / l]); falta = t - l; } if (P.length < 2) return null; const A = await altEm(P.map(mapa)), alt = P.map(p => A(...mapa(p)));
  // portões: onde uma estrada atravessa
  const G = new Set(); for (const s of MUNDO.rotas) if (s.tipo === 'estrada' || s.tipo === 'trilha') { if (s.cx[2] < r.cx[0] || s.cx[0] > r.cx[2] || s.cx[3] < r.cx[1] || s.cx[1] > r.cx[3]) continue; const B = s.q.map(p => [(p[0] - q[0]) / e, (p[1] - q[1]) / e]); for (let i = 1; i < B.length; i++) { const [ux, uy] = B[i - 1], [vx, vy] = B[i]; for (let j = 1; j < P.length; j++) { const [ax, ay] = P[j - 1], [bx, by] = P[j]; if (Math.max(ax, bx) < Math.min(ux, vx) || Math.min(ax, bx) > Math.max(ux, vx) || Math.max(ay, by) < Math.min(uy, vy) || Math.min(ay, by) > Math.max(uy, vy)) continue; const d = (bx - ax) * (vy - uy) - (by - ay) * (vx - ux); if (!d) continue; const t = ((ux - ax) * (vy - uy) - (uy - ay) * (vx - ux)) / d, k = ((ux - ax) * (by - ay) - (uy - ay) * (bx - ax)) / d; if (t >= 0 && t <= 1 && k >= 0 && k <= 1) G.add(j); } } }
  const est = E === 'tendas' || E === 'madeira' || E === 'fungos'; for (let j = 1; j < P.length; j++) { const [ax, ay] = P[j - 1], [bx, by] = P[j], h0 = alt[j - 1], h1 = alt[j]; if (h0 <= .4 || h1 <= .4) continue; const an = Math.atan2(by - ay, bx - ax), l = Math.hypot(bx - ax, by - ay), x = (ax + bx) / 2, y = (ay + by) / 2, hi = Math.max(h0, h1), ac = h2(j, 7, 41); const torre = (x, y, l, H) => { if (!KIT || !vestir.TORRE[E]) return torreDeMuro(E, x, y, Math.min(h0, h1), an, l, H, V, R, ac); const [n, w] = vestir.TORRE[E], k = Math.max(l / w, H / 12); V.push(x, y, Math.min(h0, h1), an, l, l, 10, 10, k, ...vestir.COR[E], ac, 0, forma(n)); }; if (G.has(j)) { for (const s of [-1, 1]) torre(x + Math.cos(an) * s * l * .52, y + Math.sin(an) * s * l * .52, esp * 1.5, H * 1.15); if (KIT) { V.push(x, y, hi, an, l * .8, esp * .9, H * .42, 0, 1.4, ...vestir.COR[E], ac, H * .66, forma(est ? 'palicada' : 'muro_longo')); continue; } for (const s of []) torreDeMuro(E, x + Math.cos(an) * s * l * .52, y + Math.sin(an) * s * l * .52, Math.min(h0, h1), an, esp * 1.5, H * 1.15, V, R, ac); V.push(x, y, hi, an, l * .7, esp * .9, H * .36, 0, 1, TET[E], PAR[E], ac, H * .72, 3); continue; }
    if (KIT) { const fundo = hi - Math.min(h0, h1) + 8; V.push(x, y, hi, an, l + .5, est ? esp * .5 : esp, H * (est ? .8 : 1) + fundo, 0, 1.4, ...(est ? [19, 1] : vestir.COR[E]), ac, -fundo, forma(est ? 'palicada' : 'muro_longo')); } else V.push(x, y, hi, an, l + 1.4, est ? esp * .5 : esp, H * (est ? .8 : 1), 0, 1, TET[E], PAR[E], ac, hi - Math.min(h0, h1) + 14, 11); if (j % 9 === 4) torre(x, y, esp * 1.45, H); }
  return fim();
}
const larguraDoRio = z => z < 10 ? 1 : z < 12 ? [.66, 1.2][z - 10] : 2.3 * 2 ** (z - 12);
// a mesma planta, para a cena 3D: construções, árvores e os distritos com os seus nomes
const juntar = (a, b) => { const c = new Float32Array(a.length + b.length); c.set(a); c.set(b, a.length); return c; };
// muro que segura um terreno aplainado: por fora dele o chão pode ser mais baixo ou mais alto
function arrimo(P, alt, folga = 0) {
  const O = [], n = P.length, s = cidadeDe.area(P) > 0 ? 1 : -1, nor = P.map((p, i) => { const q = P[(i + 1) % n], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return [(q[1] - p[1]) / l * s, -(q[0] - p[0]) / l * s]; });
  const fora = (i, d) => { const a = nor[(i + n - 1) % n], b = nor[i], x = a[0] + b[0], y = a[1] + b[1], l = Math.hypot(x, y) || 1, k = d / Math.max(.6, l / 2); return [P[i][0] + x / l * k, P[i][1] + y / l * k]; }, quina = i => { const a = nor[(i + n - 1) % n], b = nor[i]; return a[0] * b[0] + a[1] * b[1] < .93; };
  for (let i = 0; i < n; i++) { const a = fora(i, folga), b = fora((i + 1) % n, folga), [nx, ny] = nor[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.max(1, Math.round(l / 12)), an = Math.atan2(b[1] - a[1], b[0] - a[0]);
    for (let j = 0; j < m; j++) { const u = (j + .5) / m, x = a[0] + (b[0] - a[0]) * u, y = a[1] + (b[1] - a[1]) * u, em = d => alt(x + nx * d, y + ny * d), alto = em(-12), cima = Math.max(em(9), em(14)), baixo = Math.min(em(9), em(14), em(24)), pilar = !j && quina(i), larg = l / m + 1.6;
      // o chão de fora é mais alto: o muro encosta na beira do corte e sobe até ele. Mais baixo: fica do lado de fora e desce até o pé
      const poe = (d, topo, pe, esp) => { O.push(x + nx * d, y + ny * d, topo, an, larg, esp, 1.2, 0, 1, 5, 2, h2(i, j, 5), topo - pe + 6, 7); if (pilar) { const [px, py] = fora(i, folga + d); O.push(px, py, topo, an + .785, esp * 1.7, esp * 1.7, 3, 0, 1, 5, 2, h2(i, 9, 5), topo - pe + 6, 7); } };
      if (cima - alto > 2.5) poe(1.5, cima, alto, 4.5); else if (alto - baixo > 2 && (baixo > .3 || alto > 3)) poe(5, alto, baixo, 8); } }
  return new Float32Array(O); }
async function erigir(m) {
  const l = MUNDO.lugares.find(l => l.id === m.lugar); if (!l?.pl) return null; const p = await planta(l), e = l.pl.e, F = l.pl.F; FIG ||= (await json(R.base + desenho('arvores.json'))).q; const VE = p.vestidos || p, O = new Float32Array(VE.predios.length * 14); VE.predios.forEach((b, i) => { const [x, y, an, w, d] = b, c = Math.cos(an), s = Math.sin(an); let h = 1e9, H = -1e9; const kit = b[12] >= 40; for (const [q, r] of [[0, 0], [-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]]) { const v = p.alt(x + q * w * c - r * d * s, y + q * w * s + r * d * c); h = Math.min(h, v); H = Math.max(H, v); } h = kit ? h + Math.min((H - h) * .62, 6.5 * F) : Math.max(h, p.alt(x, y) - 6); O.set([x, y, h, ...b.slice(2)], i * 14); }); const RD = VE.redondos || [], Q = new Float32Array(RD.length * 14); RD.forEach(([x, y, an, r, hc, ht, z, pf, ct, cp, ac, ach], i) => Q.set([x, y, Math.min(p.alt(x, y), p.alt(x + r, y), p.alt(x - r, y), p.alt(x, y + r), p.alt(x, y - r)), an, r, hc, ht, z, pf, ct, cp, ac, ach, 0], i * 14)); const MU = l.cid.arrimo && l.cid.terra !== 'natural' ? arrimo(l.pl.P, p.alt, FOLGA) : null;
  if (MU && p.vestidos) { VE.nomes.includes('arrimo') || VE.nomes.push('arrimo'); const k = 40 + VE.nomes.indexOf('arrimo'), [ct, cp] = vestir.COR[l.cid.estilo] || vestir.COR.pedra; for (let i = 0; i < MU.length; i += 14) { const fundo = MU[i + 12]; MU[i + 6] += fundo; MU[i + 12] = -fundo; MU[i + 7] = 0; MU[i + 8] = 1; MU[i + 9] = ct; MU[i + 10] = cp; MU[i + 13] = k; } }
  const V = [], fig = PF.estilo === 'grego' ? [FIG.f, FIG.c.slice(0, 4), FIG.c.slice(0, 4), FIG.m, FIG.y.slice(0, 1), FIG.d] : [FIG.f, FIG.c, FIG.c, [FIG.y[1]], FIG.S, FIG.cogu, FIG.cris, FIG.nevf, FIG.nevc, FIG.escuta || FIG.fada, [...FIG.palm, FIG.palm[0], ...FIG.cact]]; for (const [x, y, t, k] of p.arvores) { const a = h2(Math.round(x * 3), Math.round(y * 3), 77), f = k === 9 && h2(Math.round(y * 3), Math.round(x * 3), 31) < .66 ? FIG.f : fig[k] || FIG.f; V.push(x * e, y * e, p.alt(x, y), f[Math.floor(a * f.length) % f.length], t, 0, a); } for (const [x, y, t] of p.barcos) { const a = PF.estilo ? .5 : h2(Math.round(x * 3), Math.round(y * 3), 78); V.push(x * e, y * e, 0, FIG.N[0], t * (PF.estilo ? .62 : .44 + a * .30), 0, PF.estilo || a < .5 ? .3 : .22); }
  const geo = ([x, y]) => { const X = l.pl.q[0] + x * e, Y = l.pl.q[1] + y * e; return [X * 360 - 180, Math.atan(Math.sinh(Math.PI * (1 - 2 * Y))) * 180 / Math.PI]; };
  return { v: MU ? juntar(O, MU) : O, r: Q, a: new Float32Array(V), q: l.pl.q, e, F, alcance: l.pl.alcance, formas: VE.nomes || null, gente: p.gente, contorno: l.pl.P.map(geo), distritos: p.distritos.map(d => ({ i: d.i, id: d.id, uso: d.uso, nome: l.cid.distritos?.find(q => q.id === d.id)?.nome || '', padrao: d.padrao, p: geo([d.x, d.y]), c: geo(d.c), pts: d.pts.map(geo) })) };
}
// a planta inteira numa folha, vista de cima, para guardar ou mostrar na mesa
async function folhaDaCidade(m) {
  const l = MUNDO.lugares.find(l => l.id === m.lugar); if (!l?.pl) return null; const A = m.lado || 2000, B = Math.round(A * .75), z = 12, r = l.pl.alcance * 1.28, e = B / 2 / r, px = l.pl.e * 2 ** z * L * nitidezFolha, esc = e / px, c = new OffscreenCanvas(A, B), g = c.getContext('2d'); g.imageSmoothingQuality = 'high';
  const cx = l.pl.q[0] * 2 ** z, cy = l.pl.q[1] * 2 ** z, T = L * nitidezFolha * esc, zz = Math.max(10, Math.min(14, Math.round(z + Math.log2(esc)))), n = 2 ** (zz - z), t = T / n, X0 = cx * n - A / 2 / t, Y0 = cy * n - B / 2 / t;
  for (let x = Math.floor(X0); x * t < X0 * t + A; x++) for (let y = Math.floor(Y0); y * t < Y0 * t + B; y++) { const b = await ladrilho({ modo: 'chao', z: zz, x, y, u: 1.5, cam: { ...m.cam, altitude: 0 } }); g.drawImage(b, (x - X0) * t, (y - Y0) * t, t + 1, t + 1); }
  const p = await planta(l), vis = [-A / 2 / e, -B / 2 / e, A / 2 / e, B / 2 / e], k = new OffscreenCanvas(A, B), h = k.getContext('2d'); h.setTransform(e, 0, 0, e, A / 2, B / 2); const env = await ambiente(l); cidadeDe.solo(h, p, e, vis, { molhar() { h.save(); h.globalCompositeOperation = 'destination-out'; const s = 1.6 / e; for (let x = vis[0]; x < vis[2]; x += s) for (let y = vis[1]; y < vis[3]; y += s) if (env.agua(x, y)) h.fillRect(x, y, s * 1.15, s * 1.15); h.restore(); } }); cidadeDe.sombras(h, p, e, vis); cidadeDe.telhados(h, p, e, vis); cidadeDe.redondos?.(h, p, e, vis); cidadeDe.copas(h, p, e, vis); g.drawImage(k, 0, 0);
  if (m.nomes !== false) { g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; for (const d of p.distritos) { const X = A / 2 + d.c[0] * e, Y = B / 2 + d.c[1] * e, s = l.cid.distritos?.find(q => q.id === d.id)?.nome || d.padrao; g.font = `${Math.round(A / 74)}px Georgia, serif`; g.strokeStyle = 'rgba(243,227,184,.92)'; g.lineWidth = A / 230; g.strokeText(s, X, Y); g.fillStyle = '#4a1d0b'; g.fillText(s, X, Y); } }
  return c.transferToImageBitmap();
}
const nitidezFolha = 1.5;
// ---------- gaveta: ladrilho já pintado fica guardado no navegador e, na vez seguinte, só é lido
const TINTA_V = 1, RASO = 7, FEITIO = { mapa: 6, chao: 18, mundo: 16, luz: 2 };                                // mude TINTA_V sempre que o desenho mudar, e asse de novo data/tinta (ferramentas/assar.js)
let gaveta = null; const abrirGaveta = () => gaveta ??= (async () => { try { const g = await caches.open(PF.gaveta + TINTA_V); for (const k of await caches.keys()) if (k.startsWith(PF.gaveta) && k !== PF.gaveta + TINTA_V) caches.delete(k); return g; } catch { return null; } })();
const cifra = t => { let a = 0xdeadbeef, b = 0x41c6ce57; for (let i = 0; i < t.length; i++) { const c = t.charCodeAt(i); a = Math.imul(a ^ c, 2654435761); b = Math.imul(b ^ c, 1597334677); } a = Math.imul(a ^ (a >>> 16), 2246822507) ^ Math.imul(b ^ (b >>> 13), 3266489909); b = Math.imul(b ^ (b >>> 16), 2246822507) ^ Math.imul(a ^ (a >>> 13), 3266489909); return (4294967296 * (2097151 & b) + (a >>> 0)).toString(36); };
const DA_BASE = ['altitude', 'relevo', 'montanhas', 'vulcoes', 'rios', 'florestas', 'campos', 'terras'], DO_MUNDO = ['reinos', 'monstros', 'perigos', 'rotas', 'terras', 'lugares', 'campos', 'rios'], PADRAO = [0, 1, 1, 1, 1, 1, 1, 1].join('');
function etiqueta({ modo, z, x, y, u, cam, perto }) {
  const c = (modo !== 'mundo' && modo !== 'luz' ? DA_BASE : DO_MUNDO).map(k => +!!cam[k]).join(''), n = 2 ** z, f = modo === 'chao' ? .02 : .3;
  // o chão só depende do que muda o relevo; o mapa de longe, do uso da terra; a camada do mundo, de tudo
  const de = modo === 'chao' ? o => o.chao : modo === 'mapa' ? o => cam.terras && (o.g === 't' ? o.s : o.g === 'l' && z >= 8 && o.m) : o => z < 9 && o.longe || o.s;
  const e = (modo === 'chao' || modo === 'mundo' && perto) && cam.est || '', q = (MUNDO.marcas || []).filter(o => { const b = modo === 'chao' ? o.cxc : o.cx; return de(o) && b[0] * n < x + 1 + f && b[2] * n > x - f && b[1] * n < y + 1 + f && b[3] * n > y - f; }).map(de).join('');
  return { nome: `${modo}${FEITIO[modo]}${perto ? 'P' : ''}${MUNDO.subsolo && (perto || modo === 'chao') ? 'S' : ''}/${z}/${x}_${y}/${u}/${c}${e}/${q ? cifra(q) : 0}${modo === 'mundo' && perto && z >= 9 && cam.terras ? cifra(quadrasEm(z, x, y)) : ''}`, padrao: modo === 'mapa' && z <= RASO && c === PADRAO && (!q ? 'tinta' : R.prontos[`${z}/${x}_${y}`] === cifra(q) && 'tinta/exemplo') };
}
const semEspera = b => createImageBitmap(b, { premultiplyAlpha: 'default', colorSpaceConversion: 'none' });
// o mapa de longe já vem pintado: primeiro do servidor rápido; se ele demorar ou falhar, a cópia do próprio site entra na corrida
const pronta = c => new Promise(ok => { const U = [R.longe && R.longe + c.replace(/^tinta\//, ''), R.dados + c + '?v=' + FEITIO.mapa].filter(Boolean); let i = 0, n = 0, t = 0; const vai = () => { clearTimeout(t); if (i >= U.length) return; const u = U[i++]; if (i < U.length) t = setTimeout(vai, 1500); fetch(u).then(r => r.ok ? r.blob() : null).catch(() => null).then(b => { if (b) { clearTimeout(t); return ok(b); } if (++n === U.length) ok(null); else vai(); }); }; vai(); });
const pend = []; let folga = false;
async function ladrilho(m, seco) {
  const e = etiqueta(m), G = await abrirGaveta(), url = 'https://gaveta/' + e.nome;
  if (G) { const r = await G.match(url).catch(() => null); if (r) return seco ? null : semEspera(await r.blob()); }
  if (e.padrao && !m.cru && R.I.v[m.z]?.has(m.x + '_' + m.y)) { try { const b = await pronta(`${e.padrao}/${m.z}/${m.x}_${m.y}.webp`); if (b) { G?.put(url, new Response(b)).catch(() => {}); return seco ? null : semEspera(b); } } catch { /* pinta aqui mesmo */ } }
  const c = await (m.modo === 'chao' ? pintarChao : m.modo === 'luz' ? pintarLuz : m.modo === 'mundo' ? pintarMundo : pintar)(m);
  if (c.width < 9 || !G || m.cru) return seco ? null : c.transferToImageBitmap();
  const bm = seco ? null : await createImageBitmap(c); pend.push([url, c]); if (pend.length > 24) pend.shift(); if (folga) arquivar(); return bm;
}
let arquivando = false; async function arquivar() { if (arquivando) return; arquivando = true; try { const G = await abrirGaveta(); while (folga && pend.length && G) { const [url, c] = pend.pop(); await G.put(url, new Response(await c.convertToBlob({ type: 'image/webp', quality: .88 }))); if (++postos % 200 === 0) await varrer(); } } catch (e) { pend.length = 0; if (e?.name === 'QuotaExceededError') await varrer(500).catch(() => {}); } arquivando = false; }
// joga fora os desenhos de feitio antigo e, passando da conta, os mais velhos
let postos = 0; async function varrer(max = 1600) { const G = await abrirGaveta(); if (!G) return; const k = [], velho = u => { const m = u.match(/gaveta\/(mapa|chao|mundo|luz)(\d+)/); return !m || +m[2] !== FEITIO[m[1]]; }; for (const q of await G.keys()) velho(q.url) ? await G.delete(q) : k.push(q); for (const q of k.slice(0, Math.max(0, k.length - max))) await G.delete(q); }

// as ilhas das Terras Soltas, para a cena em 3D: posição e largura no mundo, contorno, e a altura do chão em volta
async function ilhasDoCeu() { const L_ = []; if (PF.estilo) return L_; for (const T of MUNDO.terras) if (T.tipo === 'flutuante') for (const o of lascasDe(T)) { const H = []; for (let k = 0; k < (o.cova ? 12 : 1); k++) { const a = k * .5236, X = (o.x + (o.cova ? Math.cos(a) * o.l * .6 : 0)) / 1024, Y = (o.y + (o.cova ? Math.sin(a) * o.l * .46 : 0)) / 1024, t = await lerAlt(10, Math.floor(X), Math.floor(Y)); if (t) H.push(t.H[((Y % 1) * 256 + 1.5 | 0) * 260 + ((X % 1) * 256 + 1.5 | 0)]); } const hb = H.length ? H.reduce((a, b) => a + b, 0) / H.length : 0; let pf = 0; if (comRio(o) && o.cova) { const X = (o.x + QUEDA[0] * o.l) / 1024, Y = (o.y + QUEDA[1] * .9 * o.l) / 1024, t = await lerAlt(10, Math.floor(X), Math.floor(Y)); if (t) pf = Math.max(0, hb - t.H[((Y % 1) * 256 + 1.5 | 0) * 260 + ((X % 1) * 256 + 1.5 | 0)]); } L_.push({ pf, x: o.x / W11, y: o.y / W11, l: o.l / W11, tm: o.tm, n: o.n, f: o.f, s: o.s, bo: o.bo, cova: o.cova, h: hb }); } return L_; }

let pronto = null;
onmessage = async ({ data: m }) => {
  if (m.tipo === 'iniciar') { if (m.perfil) PF = m.perfil; if (m.teto) TETO = m.teto; COMUNS = m.comuns || {}; importScripts(PF.estilo === 'grego' ? './cidade-grego.js' : './cidade.js', './alturas.js', './vestir.js'); pronto = iniciar(m.base); pronto.catch(e => postMessage({ erro: String(e) })); return; }
  if (m.tipo === 'mundo') { prepararMundo(m); return; }
  if (m.tipo === 'folga') { folga = m.sim; if (folga) arquivar(); return; }
  if (m.tipo === 'varrer') { varrer(); return; }
  if (m.tipo === 'pacote') { CHEGA.get(m.n)?.(m.b); CHEGA.delete(m.n); return; }
  try { await pronto;
    if (m.modo === 'plantas') { const r = await semear(m); postMessage({ id: m.id, ...r }, [r.v.buffer, ...(r.f ? [r.f.buffer] : [])]); return; }
    if (m.modo === 'planta') { const r = await erigir(m); postMessage({ id: m.id, r }, r ? [r.v.buffer, r.r.buffer, r.a.buffer] : []); return; }
    if (m.modo === 'obra') { const r = await obra(m); postMessage({ id: m.id, r }, r ? [r.v.buffer, r.r.buffer, r.a.buffer] : []); return; }
    if (m.modo === 'etiqueta') { postMessage({ id: m.id, v: etiqueta({ ...m, modo: m.de }).nome }); return; }
    if (m.modo === 'sonda') { postMessage({ id: m.id, v: await sonda(m) }); return; }
    if (m.modo === 'lascas') { postMessage({ id: m.id, v: await ilhasDoCeu() }); return; }
    if (m.modo === 'desnivel') { postMessage({ id: m.id, v: await desnivel() }); return; }
    if (m.modo === 'folha') { const bm = await folhaDaCidade(m); postMessage({ id: m.id, bm }, bm ? [bm] : []); return; }
    if (m.modo === 'agua') { const v = await molhado(m); postMessage({ id: m.id, v }, [v.buffer]); return; }
    if (m.modo === 'altura') { const r = await erguer(m); postMessage({ id: m.id, ...r }, r.h ? [r.bm, r.h.buffer] : [r.bm]); return; }
    const bm = await ladrilho(m, m.seco); postMessage({ id: m.id, bm }, bm ? [bm] : []); }
  catch (e) { postMessage({ id: m.id, erro: String(e && e.stack || e) }); }
};
