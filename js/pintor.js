// Pintor do mapa: roda num Web Worker e desenha cada ladrilho a nanquim sobre pergaminho.
// Os dados vêm do relevo real (data/), os símbolos do atlas de glifos (assets/glifos.webp).
const L = 512;                 // lado do ladrilho em px css
const EXT = 4096;
const TINTA = '#38200f';
let R = null;                  // recursos carregados

const cache = new Map();
function guardar(k, v, max = 260) { cache.set(k, v); if (cache.size > max) cache.delete(cache.keys().next().value); return v; }
function lembrar(k, f) { if (cache.has(k)) { const v = cache.get(k); cache.delete(k); cache.set(k, v); return v; } return guardar(k, f()); }

async function img(u) { const r = await fetch(u); if (!r.ok) throw new Error(u); return createImageBitmap(await r.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); }
async function json(u) { const r = await fetch(u); if (!r.ok) throw new Error(u); return r.json(); }

async function iniciar(base) {
  const [glifos, G, terra, mar, grao, idx, prof, profM] = await Promise.all([
    img(base + 'assets/glifos.webp'), json(base + 'assets/glifos.json'), img(base + 'assets/papel-terra.webp'),
    img(base + 'assets/papel-mar.webp'), img(base + 'assets/grao.webp'), json(base + 'data/indice.json'),
    img(base + 'data/mar.webp'), json(base + 'data/mar.json')]);
  const I = {};
  for (const k in idx) { I[k] = {}; for (const z in idx[k]) I[k][z] = new Set(idx[k][z].split(' ')); }
  R = { base, glifos, G, terra, mar, grao, I, prof, profM };
}

// acha o ladrilho de dados mais fundo que cobre (z,x,y)
function achar(k, z, x, y) {
  let zz = z, d = 0; const max = Math.max(...Object.keys(R.I[k]).map(Number));
  while (zz > max) { zz--; d++; }
  for (; zz >= 3; zz--, d++) { const X = x >> d, Y = y >> d; if (R.I[k][zz]?.has(X + '_' + Y)) return { z: zz, x: X, y: Y, d }; }
  return null;
}
const lerV = t => lembrar(`v${t.z}/${t.x}_${t.y}`, () => json(`${R.base}data/v/${t.z}/${t.x}_${t.y}.json`));
const lerImg = (k, t) => lembrar(`${k}${t.z}/${t.x}_${t.y}`, () => img(`${R.base}data/${k}/${t.z}/${t.x}_${t.y}.webp`));
function pixels(bm) { const c = new OffscreenCanvas(bm.width, bm.height), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(bm, 0, 0); return g.getImageData(0, 0, bm.width, bm.height); }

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
  const pt = (X, Y, pri) => { if (X > -D * 3 && Y > -D * 3 && X < lim + 2 * D && Y < lim + 2 * D) { const a = o.gx + X / u, b = o.gy + Y / u; X += u * ((vn(a / 25, b / 25, 71) - .5) * 2 * o.a + (vn(a / 7, b / 7, 73) - .5) * o.a * .8); Y += u * ((vn(a / 25, b / 25, 72) - .5) * 2 * o.a + (vn(a / 7, b / 7, 74) - .5) * o.a * .8); } pri ? p.moveTo(X, Y) : p.lineTo(X, Y); };
  for (const a of listas) { let x = a[0], y = a[1], px = x * k + ox, py = y * k + oy; pt(px, py, true); const x0 = px, y0 = py;
    const liga = (nx, ny) => { const perto = Math.min(px, nx) < lim && Math.max(px, nx) > -D && Math.min(py, ny) < lim && Math.max(py, ny) > -D, n = perto ? Math.ceil(Math.hypot(nx - px, ny - py) / passo) : 1; for (let j = 1; j <= n; j++) pt(px + (nx - px) * j / n, py + (ny - py) * j / n); px = nx; py = ny; };
    for (let i = 2; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; liga(x * k + ox, y * k + oy); } if (fechar) { liga(x0, y0); p.closePath(); } }
  return p;
}
const NERVO = { 9: 1.6, 10: 3, 11: 4.2, 12: 5 };
// rio como fita de largura variável, com leve tremor de pena
function fitas(rios, k, ox, oy, u, fw, folga, min, onda) {
  const p = new Path2D();
  for (const a of rios) {
    const X = [], Y = [], W = []; let x = 0, y = 0, algum = false;
    for (let i = 0; i < a.length; i += 3) { x += a[i]; y += a[i + 1]; const nx = x * k + ox, ny = y * k + oy, w = a[i + 2] / 10 * fw * u; if (w >= min) algum = true;
      if (i) { const px = X.at(-1), py = Y.at(-1), pw = W.at(-1), q = Math.ceil(Math.hypot(nx - px, ny - py) / (6 * u)); for (let j = 1; j < q; j++) { const t = j / q; X.push(px + (nx - px) * t); Y.push(py + (ny - py) * t); W.push(pw + (w - pw) * t); } }
      X.push(nx); Y.push(ny); W.push(w); }
    if (!algum) continue; const n = X.length;
    for (let i = 0; i < n; i++) { const wx = onda.gx + X[i] / u, wy = onda.gy + Y[i] / u; X[i] += u * ((vn(wx / 13, wy / 13, 41) - .5) * 2.6 + (vn(wx / 44, wy / 44, 43) - .5) * onda.a); Y[i] += u * ((vn(wx / 13, wy / 13, 42) - .5) * 2.6 + (vn(wx / 44, wy / 44, 44) - .5) * onda.a); }
    const E = [], D = [];
    for (let i = 0; i < n; i++) { const i0 = Math.max(0, i - 1), i1 = Math.min(n - 1, i + 1); let dx = X[i1] - X[i0], dy = Y[i1] - Y[i0]; const m = Math.hypot(dx, dy) || 1; dx /= m; dy /= m;
      const w = Math.max(0, (W[i] - folga)) / 2; E.push([X[i] - dy * w, Y[i] + dx * w]); D.push([X[i] + dy * w, Y[i] - dx * w]); }
    p.moveTo(E[0][0], E[0][1]); for (let i = 1; i < n; i++) p.lineTo(E[i][0], E[i][1]);
    for (let i = n - 1; i >= 0; i--) p.lineTo(D[i][0], D[i][1]); p.closePath();
  }
  return p;
}

// sombra desfocada e contínua de uma forma (sem degraus). A forma fica bem longe do quadro: em z12 ela chega a medir 5 ladrilhos
function penumbra(g, forma, S, desfoque, cor) { g.save(); g.shadowColor = cor; g.shadowBlur = desfoque; g.shadowOffsetX = S * 16; g.translate(-S * 16, 0); g.fillStyle = '#000'; g.fill(forma, 'evenodd'); g.restore(); }
const avesso = (forma, S) => { const p = new Path2D(); p.rect(-6 * S, -6 * S, 13 * S, 13 * S); p.addPath(forma); return p; };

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
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const t = achar('d', z, x + i, y + j); if (t) busca.push((async () => { T[i + '_' + j] = { t, d: await lembrar(`F${t.z}/${t.x}_${t.y}`, async () => { const p = pixels(await lerImg('d', t)), a = p.data, H = new Float32Array(a.length / 4); for (let q = 0; q < H.length; q++) H[q] = a[q * 4] * 256 + a[q * 4 + 1]; return { H, w: p.width }; }) }; })()); }
  await Promise.all(busca);
  return (fx, fy) => {
    const i = fx < 0 ? -1 : fx >= L ? 1 : 0, j = fy < 0 ? -1 : fy >= L ? 1 : 0, q = T[i + '_' + j]; if (!q) return 0;
    const f = 1 << q.t.d, px = ((x + i + (fx - i * L) / L) / f - q.t.x) * 256 + 1.5, py = ((y + j + (fy - j * L) / L) / f - q.t.y) * 256 + 1.5, a = Math.floor(px), b = Math.floor(py), u = px - a, v = py - b, { H, w } = q.d, k = b * w + a;
    return (H[k] * (1 - u) + H[k + 1] * u) * (1 - v) + (H[k + w] * (1 - u) + H[k + w + 1] * u) * v;
  };
}
// hachuras de nanquim no sentido da queda, nas encostas em sombra (só de perto)
async function hachuras(g, z, x, y, u) {
  const alt = await alturaAmostra(z, x, y), res = 78271.5 / 2 ** z * Math.cos(Math.atan(Math.sinh(Math.PI * (1 - 2 * (y + .5) / 2 ** z)))), e = Math.max(3, 2 ** (z - 9) * 2.2), gx = x * L, gy = y * L, cx = 6.2, cy = 6.2;
  const N = 5, P = Array.from({ length: N }, () => new Path2D());
  for (let j = Math.floor((gy - 14) / cy); j <= (gy + L + 14) / cy; j++) for (let i = Math.floor((gx - 14) / cx); i <= (gx + L + 14) / cx; i++) {
    const X = (i + (h2(i, j, 31) - .5) * .8) * cx - gx, Y = (j + (h2(i, j, 32) - .5) * .8) * cy - gy;
    const dx = (alt(X + e, Y) - alt(X - e, Y)) / (2 * e * res), dy = (alt(X, Y + e) - alt(X, Y - e)) / (2 * e * res), s = Math.hypot(dx, dy); if (s < .13) continue;
    const luz = (-dx * -.72 - dy * -.69) / s, k = Math.min(1, (s - .13) / .5) * Math.max(0, .30 - luz * .95); if (k < .10 + h2(i, j, 33) * .16) continue;
    const l = (3.5 + 6.5 * Math.min(1, s / .6)) * (.75 + h2(i, j, 34) * .5), ux = -dx / s, uy = -dy / s, w = Math.min(N - 1, Math.floor(k * N * .95)), p = P[w];
    p.moveTo((X - ux * l / 2) * u, (Y - uy * l / 2) * u); p.quadraticCurveTo((X + uy * .7) * u, (Y - ux * .7) * u, (X + ux * l / 2) * u, (Y + uy * l / 2) * u);
  }
  g.strokeStyle = '#4a2a13'; g.lineCap = 'round'; P.forEach((p, i) => { g.lineWidth = (.5 + i * .19) * u; g.globalAlpha = (z === 9 ? .4 : .62) + i * .06; g.stroke(p); }); g.globalAlpha = 1;
}
const VT = { 3: 24, 4: 27, 5: 32, 6: 38, 7: 50, 8: 72, 9: 104, 10: 140, 11: 84, 12: 110 };

// limiar de floresta por zoom: de longe só as grandes matas; de perto, todas
const LIMIAR = { 3: .88, 4: .84, 5: .78, 6: .71, 7: .66, 8: .62, 9: .58, 10: .55, 11: .52, 12: .50 };

// ---------- domínios e rotas criados na campanha
let MUNDO = { dominios: [], rotas: [], lugares: [] };
const merc = ([lo, la]) => { const r = la * Math.PI / 180; return [(lo + 180) / 360, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2]; };
function suave(p, fechado, n = 3) { for (let k = 0; k < n; k++) { const q = [], m = p.length; if (!fechado) q.push(p[0]);
    for (let i = 0; i < (fechado ? m : m - 1); i++) { const a = p[i], b = p[(i + 1) % m]; q.push([a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25], [a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75]); } if (!fechado) q.push(p[m - 1]); p = q; } return p; }
function prepararMundo(m) {
  const cx = (pts) => pts.reduce((c, p) => [Math.min(c[0], p[0]), Math.min(c[1], p[1]), Math.max(c[2], p[0]), Math.max(c[3], p[1])], [9, 9, -9, -9]);
  MUNDO = { lugares: (m.lugares || []).map(l => ({ ...l, q: merc(l.p) })), dominios: m.dominios.filter(d => d.pts.length > 2).map(d => { const q = suave(d.pts.map(merc), true); return { ...d, q, cx: cx(q) }; }), rotas: m.rotas.filter(r => r.pts.length > 1).map(r => { const q = suave(r.pts.map(merc), false, 4); return { ...r, q, cx: cx(q) }; }) };
}
const naVista = (o, z, x, y) => { const n = 2 ** z, f = .2; return o.cx[0] * n < x + 1 + f && o.cx[2] * n > x - f && o.cx[1] * n < y + 1 + f && o.cx[3] * n > y - f; };
function tracoMundo(o, z, x, y, S, fechado) { const n = 2 ** z, p = new Path2D(); o.q.forEach((v, i) => { const X = (v[0] * n - x) * S, Y = (v[1] * n - y) * S; i ? p.lineTo(X, Y) : p.moveTo(X, Y); }); if (fechado) p.closePath(); return p; }
function aguada(g, d, z, x, y, u, S) {
  const p = tracoMundo(d, z, x, y, S, true); g.save(); g.clip(p); g.globalCompositeOperation = 'multiply'; g.fillStyle = d.cor; g.globalAlpha = .13; g.fill(p);
  g.globalAlpha = 1; penumbra(g, avesso(p, S), S, 46 * u * Math.min(1.3, .55 + (z - 4) * .14), d.cor);
  if (d.tipo !== 'reino') { const gx = x * L, gy = y * L; g.globalAlpha = .55; g.beginPath();
    if (d.tipo === 'monstro') { g.lineWidth = .9 * u; const P = 11; for (let c = Math.floor((gx + gy) / P) * P; c < gx + gy + 2 * L + P; c += P) { const o = c - gx - gy; g.moveTo(o * u, 0); g.lineTo((o - L) * u, L * u); } g.stroke(); }
    else { const P = 9; g.fillStyle = d.cor; for (let j = Math.floor(gy / P) - 1; j <= (gy + L) / P + 1; j++) for (let i = Math.floor(gx / P) - 1; i <= (gx + L) / P + 1; i++) { const X = ((i + (j & 1) * .5 + (h2(i, j, 61) - .5) * .5) * P - gx) * u, Y = ((j + (h2(i, j, 62) - .5) * .5) * P - gy) * u, r = (.7 + h2(i, j, 63) * .8) * u; g.moveTo(X + r, Y); g.arc(X, Y, r, 0, 7); } g.fill(); } }
  g.restore();
}
function fronteira(g, d, z, x, y, u, S) { const p = tracoMundo(d, z, x, y, S, true); g.save(); g.lineJoin = 'round'; g.lineCap = 'round'; g.globalAlpha = .55; g.strokeStyle = '#f1dfae'; g.lineWidth = 4.6 * u; g.stroke(p);
  g.globalAlpha = .95; g.strokeStyle = d.cor; g.lineWidth = 2.3 * u; g.setLineDash(d.tipo === 'reino' ? [10 * u, 6 * u] : d.tipo === 'monstro' ? [1 * u, 6.5 * u] : [9 * u, 6 * u, .5 * u, 6 * u]); if (d.tipo === 'monstro') g.lineWidth = 3.4 * u; g.stroke(p); g.restore(); }
function rota(g, r, z, x, y, u, S, cam) {
  const n = 2 ** z, perto = cam.lugares ? MUNDO.lugares.filter(l => z >= l.z - .5).map(l => [(l.q[0] * n - x) * S, (l.q[1] * n - y) * S, l.lado]).filter(l => l[0] > -S / 3 && l[1] > -S / 3 && l[0] < S * 1.4 && l[1] < S * 1.4) : [], tapa = (X, Y) => perto.some(([a, b, h]) => (Math.abs(X - a) < (h / 2 + 5) * u && Y - b > -(h * .62 + 4) * u && Y - b < (h * .38 + 2) * u)), esp = (r.tipo === 'maritima' ? 11 : r.tipo === 'trilha' ? 9 : 7.2) * u, R = (r.tipo === 'trilha' ? 1.35 : 1.9) * u, q = r.q; let falta = 0; const A = [];
  for (let i = 1; i < q.length; i++) { let ax = (q[i - 1][0] * n - x) * S, ay = (q[i - 1][1] * n - y) * S; const bx = (q[i][0] * n - x) * S, by = (q[i][1] * n - y) * S, l = Math.hypot(bx - ax, by - ay); let t = falta;
    for (; t < l; t += esp) { const X = ax + (bx - ax) * t / l, Y = ay + (by - ay) * t / l; if (X > -9 * u && Y > -9 * u && X < S + 9 * u && Y < S + 9 * u && !tapa(X, Y)) A.push([X, Y, (bx - ax) / l, (by - ay) / l]); } falta = t - l; }
  g.save(); g.lineCap = 'round'; const passe = (c, k) => { g.fillStyle = g.strokeStyle = c; g.beginPath(); if (r.tipo === 'maritima') { g.lineWidth = 1.7 * u + k; for (const [X, Y, dx, dy] of A) { g.moveTo(X - dx * 2.6 * u, Y - dy * 2.6 * u); g.lineTo(X + dx * 2.6 * u, Y + dy * 2.6 * u); } g.stroke(); } else { for (const [X, Y] of A) { g.moveTo(X + R + k / 2, Y); g.arc(X, Y, R + k / 2, 0, 7); } g.fill(); } };
  g.globalAlpha = .5; passe('#f1dfae', 2.4 * u); g.globalAlpha = .95; passe(r.tipo === 'maritima' ? '#4b2411' : '#7f2f10', 0); g.restore();
}
const LIGA = { reino: 'reinos', monstro: 'monstros', perigo: 'perigos' };

async function pintar({ z, x, y, u, cam }) {
  const S = Math.round(L * u), c = new OffscreenCanvas(S, S), g = c.getContext('2d');
  g.imageSmoothingQuality = 'high';
  // ---------- mar
  const per = 2048, tx = ((x * L) % per) * u, ty = ((y * L) % per) * u;
  const papel = (bm, dx = 0, dy = 0) => { const P = per * u, a = (tx + dx * u) % P, b = (ty + dy * u) % P; for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { const X = i * P - a, Y = j * P - b; if (X < S && Y < S && X + P > 0 && Y + P > 0) g.drawImage(bm, X, Y, P, P); } };
  papel(R.mar);
  const D = MUNDO.dominios.filter(d => cam[LIGA[d.tipo]] && naVista(d, z, x, y)), Rt = cam.rotas ? MUNDO.rotas.filter(r => naVista(r, z, x, y)) : [];
  for (const d of D) if (d.mar) aguada(g, d, z, x, y, u, S);
  const t = achar('v', z, x, y);
  if (!t) { for (const d of D) if (d.mar) fronteira(g, d, z, x, y, u, S); for (const r of Rt) rota(g, r, z, x, y, u, S, cam); return c.transferToImageBitmap(); }
  const V = await lerV(t), f = 1 << t.d, k = S * f / EXT, ox = -(x - t.x * f) * S, oy = -(y - t.y * f) * S, sobe = z - t.z;
  const nervo = { a: NERVO[z] || 0, gx: x * L, gy: y * L, S }, terra = litoral(V.f, k, ox, oy, true, u, nervo), costa = litoral(V.c || [], k, ox, oy, false, u, nervo);
  g.lineJoin = g.lineCap = 'round';
  // sombra do mar junto à costa
  const lim = Math.min(1, .55 + (z - 4) * .12);
  penumbra(g, terra, S, 40 * u * lim, 'rgba(58,36,18,.80)'); penumbra(g, terra, S, 10 * u, 'rgba(50,30,14,.38)');
  // ---------- terra
  g.save(); g.clip(terra, 'evenodd'); papel(R.terra);
  for (const d of D) aguada(g, d, z, x, y, u, S);
  if (cam.altitude) { const q = achar('d', z, x, y); if (q) { const A = await altitude(q); g.globalAlpha = .5; g.globalCompositeOperation = 'multiply'; rasterar(g, A.cor, q, x, y, S); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; } }
  if (cam.relevo) { const q = achar('h', z, x, y); if (q) { const forca = cam.montanhas && !(cam.inclinado && z >= 9) ? Math.min(.9, .40 + (z - 5) * .09) : Math.min(1, .75 + (z - 5) * .06); g.globalAlpha = forca; rasterar(g, await relevo(q), q, x, y, S); g.globalAlpha = 1; } }
  if (cam.altitude) { const q = achar('d', z, x, y); if (q) curvas(g, await altitude(q), q, x, y, S, u); }
  if (cam.relevo && z >= 9) await hachuras(g, z, x, y, u);
  { const mar = avesso(terra, S); penumbra(g, mar, S, 24 * u * lim, 'rgba(146,86,34,.52)'); penumbra(g, mar, S, 6 * u, 'rgba(110,60,22,.34)'); }
  // ---------- rios e lagos
  if (cam.rios) {
    const onda = { gx: x * L, gy: y * L, a: z >= 10 ? 12 : z >= 8 ? 5 : 2 };
    let rios = V.r || [], fw = 1; if (z >= 11 && V.r1) { rios = V.r1; fw = z === 11 ? 1 : 1.5; } else if (sobe > 0) fw = Math.min(2.4, 1 + .35 * sobe);
    g.fillStyle = TINTA; g.globalAlpha = .93; g.fill(fitas(rios, k, ox, oy, u, fw, 0, 0, onda)); g.globalAlpha = 1;
    g.fillStyle = '#86694a'; g.fill(fitas(rios, k, ox, oy, u, fw, 1.75 * u, 2.1 * u, onda));
    if (V.k) { const lg = litoral(V.k, k, ox, oy, true, u, nervo), bl = litoral(V.kl || [], k, ox, oy, false, u, nervo), raso = Math.max(...V.k.map(a => { let x = a[0], y = a[1], x0 = x, x1 = x, y0 = y, y1 = y; for (let i = 2; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } return Math.min(x1 - x0, y1 - y0) * k; })); g.save(); g.clip(lg, 'evenodd'); papel(R.mar, 700, 300);
      penumbra(g, avesso(lg, S), S, Math.min(14 * u * lim, raso * .3), raso > 18 * u ? 'rgba(50,30,14,.55)' : 'rgba(50,30,14,.12)'); g.restore();
      g.strokeStyle = TINTA; g.lineWidth = 1.25 * u; g.stroke(bl); }
  }
  g.restore();
  // ---------- linha da costa
  g.strokeStyle = TINTA; g.lineWidth = 1.45 * u; g.globalAlpha = .95; g.stroke(costa);
  g.lineWidth = .8 * u; g.globalAlpha = .55; g.save(); g.translate(.7 * u, .8 * u); g.stroke(costa); g.restore(); g.globalAlpha = 1;
  // ---------- glifos
  await glifos(g, V, { z, x, y, u, S, k, ox, oy, sobe, cam, t, terra });
  if (cam.altitude) { const q = achar('d', z, x, y); if (q) { const A = await altitude(q); g.save(); g.clip(terra, 'evenodd'); g.globalAlpha = .5; g.globalCompositeOperation = 'multiply'; rasterar(g, A.cor, q, x, y, S); g.restore(); } }
  g.save(); g.clip(terra, 'evenodd'); for (const d of D) if (!d.mar) fronteira(g, d, z, x, y, u, S); g.restore();
  for (const d of D) if (d.mar) fronteira(g, d, z, x, y, u, S);
  for (const r of Rt) rota(g, r, z, x, y, u, S, cam);
  g.globalCompositeOperation = 'multiply'; g.globalAlpha = .5; const P = 1024 * u, a = (x * L % 1024) * u, b = (y * L % 1024) * u; g.drawImage(R.grao, -a, -b, P, P); g.globalAlpha = 1;
  return c.transferToImageBitmap();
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

async function glifos(g, V, { z, x, y, u, S, k, ox, oy, sobe, cam, t, terra }) {
  const fila = [], G = R.G, A = R.glifos, deitado = cam.inclinado && z >= 9;
  const OC = 4, ON = Math.ceil((L + 160) / OC), oc = new Uint8Array(ON * ON);      // ocupação das montanhas
  const marca = (X, Y, w) => { const rx = w * .46, ry = w * .30, cy = Y - w * .10; for (let j = Math.floor((cy - ry + 80) / OC); j <= (cy + ry + 80) / OC; j++) for (let i = Math.floor((X - rx + 80) / OC); i <= (X + rx + 80) / OC; i++) { if (i < 0 || j < 0 || i >= ON || j >= ON) continue; const ex = (i * OC - 80 - X) / rx, ey = (j * OC - 80 - cy) / ry; if (ex * ex + ey * ey < 1) oc[j * ON + i] = 1; } };
  // máscara: só terra firme, longe de rios, lagos e da linha da costa
  { const m = new OffscreenCanvas(ON, ON), q = m.getContext('2d', { willReadFrequently: true }), e = 1 / (OC * u); q.setTransform(e, 0, 0, e, 80 / OC, 80 / OC);
    q.fillStyle = '#fff'; q.fill(caminho(V.f, k, ox, oy, true), 'evenodd'); q.strokeStyle = q.fillStyle = '#000'; q.lineJoin = 'round'; q.lineWidth = 7 * u; q.stroke(caminho(V.c || [], k, ox, oy, false));
    if (cam.rios) { const r = z >= 11 && V.r1 ? V.r1 : V.r || []; q.fill(fitas(r, k, ox, oy, u, 1 + .3 * sobe, -7 * u, 0, { gx: x * L, gy: y * L, a: z >= 10 ? 12 : z >= 8 ? 5 : 2 })); if (V.k) { const l = caminho(V.k, k, ox, oy, true); q.fill(l, 'evenodd'); q.lineWidth = 8 * u; q.stroke(l); } }
    const d = q.getImageData(0, 0, ON, ON).data; for (let i = 0; i < oc.length; i++) if (d[i * 4] < 128) oc[i] = 1; }
  const vul = [], chao = terra;
  if (V.v && cam.vulcoes && !deitado) for (const v of V.v) { const X = (v[0] * k + ox) / u, Y = (v[1] * k + oy) / u;
    if ((z <= 5 && v[2] < 3) || (z === 6 && v[2] < 2)) continue;
    const cheio = VT[Math.min(12, z)] * (.62 + .19 * v[2]), cabe = (v[4] ?? 4e7) / 4e7 * 2 ** z * L, w = z >= 11 ? cheio : Math.min(cheio, cabe), so = z < 11 && w < 24 && w < cheio; if (w < 9) continue; if (X < -w || Y < -w || X > L + w || Y > L + w * 1.2) continue;
    vul.push([X, Y, w]); marca(X, Y + w * .1, w * (z >= 11 ? 2.4 : 1.15)); const F = v[3] === 0;
    if (z >= 11 || so) { const wk = so ? w * 1.7 : w; fila.push([Y + wk * .30, 'K', F ? 0 : 1 + v[3] % 3, X, wk]); continue; }
    { const r = w * .78, q = g.createRadialGradient(X * u, (Y + w * .16) * u, 0, X * u, (Y + w * .16) * u, r * u); q.addColorStop(0, 'rgba(236,211,160,.95)'); q.addColorStop(.6, 'rgba(236,211,160,.7)'); q.addColorStop(1, 'rgba(236,211,160,0)'); g.save(); g.clip(chao, 'evenodd'); g.fillStyle = q; g.fillRect((X - r) * u, (Y + w * .16 - r) * u, 2 * r * u, 2 * r * u); g.restore(); }
    if (w >= 66) fila.push([Y + w * .40, 'W', F ? 0 : v[2] >= 2 ? 1 + v[3] % 3 : 4 + v[3] % 3, X, w * 1.1]); else fila.push([Y + w * .34, 'V', F ? 0 : v[2] >= 2 ? 1 + v[3] % 3 : 4 + v[3] % 3, X, w * 1.05]); }
  if (V.m && cam.montanhas && !deitado) {
    // até z9 cada nível tem a sua lista; daí em diante são os mesmos picos de z9, maiores e mais raros
    const f = z - 9, esc = z <= 9 ? 1 : [1, 1.4, 1.8, 2.15][Math.min(3, f)], corte = [0, 0, 20, 25][Math.max(0, Math.min(3, f))], geo = [1, 1.45, 1.75, 2.05][Math.max(0, Math.min(3, f))];
    for (let i = 0; i < V.m.length; i += 5) {
      const X = (V.m[i] * k + ox) / u, Y = (V.m[i + 1] * k + oy) / u, w0 = V.m[i + 2], w = w0 * esc; if (X < -70 - w * geo || Y < -70 - w * geo || X > L + 70 + w * geo || Y > L + 80 + w * geo) continue;
      const alt = V.m[i + 3] * 15, mi = V.m[i + 4] * 25; let fora = false;
      for (const v of vul) { const ex = (X - v[0]) / (v[2] * .56 + w * .34), ey = (Y - v[1] - v[2] * .06) / (v[2] * .44 + w * .16); if (ex * ex + ey * ey < 1) { fora = true; break; } } if (fora) continue;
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
      const mi = [1, 1.12, 1.3, 1.55, 1.85, 2.15][Math.max(0, Math.min(5, z - 7))], cx = 5.3 * mi, cy = 3.6 * mi, gx = x * L, gy = y * L, F = (X, Y) => { const e = eco(X, Y), n = (vn((gx + X) / 42, (gy + Y) / 32, 3) - .5) * (z >= 10 ? .46 : .30) + (z >= 10 ? (vn((gx + X) / 120, (gy + Y) / 95, 8) - .5) * .5 : 0) + (vn((gx + X) / 15, (gy + Y) / 12, 4) - .5) * .16; return e[0] > .05 ? e[0] + n - th : -1; };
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
        if (!livre(X, Y)) continue;
        if (e[2] > .42 + (r3 - .5) * .2) { fila.push([Y, 'r', Math.floor(r1 * 12), X, 15]); continue; }
        if (e[1] > 0 && e[0] < th - .10 && z >= 5) { if (r3 < .20) fila.push([Y, 'i', Math.floor(r1 * 10), X, 11]); else if (r3 < .34) fila.push([Y, 'b', Math.floor(r1 * 10), X, 8]); else if (r3 < .39) fila.push([Y, 'a', Math.floor(r1 * 18), X, 9.5]); }
      }
    }
  }
  fila.sort((a, b) => a[0] - b[0]);
  for (const [by, tp, n, X, w] of fila) { const q = G[tp][n % G[tp].length], W = w * u, H = W * q[3] / q[2]; g.drawImage(A, q[0], q[1], q[2], q[3], X * u - W / 2, by * u - H, W, H); }
}

let pronto = null;
onmessage = async ({ data: m }) => {
  if (m.tipo === 'iniciar') { pronto = iniciar(m.base); pronto.catch(e => postMessage({ erro: String(e) })); return; }
  if (m.tipo === 'mundo') { prepararMundo(m); return; }
  try { await pronto; const bm = await pintar(m); postMessage({ id: m.id, bm }, [bm]); }
  catch (e) { postMessage({ id: m.id, erro: String(e && e.stack || e) }); }
};
