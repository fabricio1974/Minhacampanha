// Uso da terra: lavoura, pasto, mata derrubada, mina... Roda junto do pintor, no mesmo trabalhador.
// Tudo é desenhado em coordenadas fixas no mundo (px do nível 11), para casar entre ladrilhos e níveis.
/* global h2, vn, L, EXT, MUNDO, merc, achar, lerV, caminho, fitas, relevoFino, altDe, liso, TINTA */
const W11 = 2 ** 11 * 512, PENA = '#4a2a13';
const catmull = (p, n = 6) => { const m = p.length, q = []; for (let i = 0; i < m; i++) { const a = p[(i - 1 + m) % m], b = p[i], c = p[(i + 1) % m], d = p[(i + 2) % m]; for (let k = 0; k < n; k++) { const t = k / n, u = t * t, v = u * t; q.push([0, 1].map(e => .5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * u + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * v))); } } return q; };
const semente = s => { let h = 7; for (const c of String(s)) h = Math.imul(h, 31) + c.charCodeAt(0) | 0; return Math.abs(h) % 9973; };
function prepararTerras(m) {
  if (PF.estilo === 'grego') terraSeca();
  const T = (m.terras || []).filter(t => t.pts.length > 2).map(t => ({ tipo: t.tipo, s: semente(t.id), q: catmull(t.pts.map(merc).map(p => [p[0] * W11, p[1] * W11]), 4) }));
  // cidade que abriu a mata em volta: uma roda irregular de lavoura
  for (const l of m.lugares || []) if (l.lavoura !== 0 && l.raio >= 2.3) { const abre = l.lavoura === 2; const [x, y] = merc(l.p), s = semente(l.p.join()), r = abre ? 30 + 26 * l.raio : 64 * l.raio; T.unshift({ tipo: 'misto', auto: true, campo: !abre, c: [x * W11, y * W11, r], s, q: catmull(Array.from({ length: 11 }, (_, i) => { const a = i / 11 * 6.2832, d = r * (.72 + .56 * h2(i, s, 5)); return [x * W11 + Math.cos(a) * d, y * W11 + Math.sin(a) * d]; }), 4) }); }
  for (const t of T) { t.cx = [1e12, 1e12, -1e12, -1e12]; for (const [a, b] of t.q) { t.cx[0] = Math.min(t.cx[0], a); t.cx[1] = Math.min(t.cx[1], b); t.cx[2] = Math.max(t.cx[2], a); t.cx[3] = Math.max(t.cx[3], b); } t.giro = h2(t.s, 3, 9) * 3.14; t.fim = 0; if (t.tipo === 'mina') for (let i = 1; i < 16; i++) for (let j = 1; j < 16; j++) { const a = t.cx[0] + (t.cx[2] - t.cx[0]) * i / 16, b = t.cx[1] + (t.cx[3] - t.cx[1]) * j / 16, d = fundo(t, a, b); if (d > t.fim) { t.fim = d; t.meio = [a, b]; } } }
  return T;
}
// distância até a borda, positiva por dentro
function fundo(t, x, y) { let d = 1e18, c = false; const q = t.q; for (let i = 0, j = q.length - 1; i < q.length; j = i++) { const ax = q[j][0], ay = q[j][1], bx = q[i][0] - ax, by = q[i][1] - ay, k = Math.max(0, Math.min(1, ((x - ax) * bx + (y - ay) * by) / (bx * bx + by * by || 1))), ex = x - ax - bx * k, ey = y - ay - by * k; d = Math.min(d, ex * ex + ey * ey); if ((q[i][1] > y) !== (ay > y) && x < (ax - q[i][0]) * (y - q[i][1]) / (ay - q[i][1]) + q[i][0]) c = !c; } return (c ? 1 : -1) * Math.sqrt(d); }
/* quem ocupa cada ponto do ladrilho. Devolve null onde não há nada, ou (X, Y) em px css → o uso, com `campo.d` = distância da borda em px do nível 11 */
function usoDaTerra(z, x, y, M = 24, passo = 8, campo = false) {
  const e = 2 ** (11 - z), x0 = x * L * e, y0 = y * L * e, m = M * e, T = MUNDO.terras.filter(t => (campo || !t.campo) && t.cx[0] < x0 + L * e + m && t.cx[2] > x0 - m && t.cx[1] < y0 + L * e + m && t.cx[3] > y0 - m); if (!T.length) return null;
  const n = Math.ceil((L + 2 * M) / passo) + 2, G = T.map(t => { const g = new Float32Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const X = x0 + (i * passo - M) * e, Y = y0 + (j * passo - M) * e; g[j * n + i] = fundo(t, X, Y) + (vn(X / 11, Y / 11, 36) - .5) * 9; } return g; });
  const f = (X, Y) => { const a = (X + M) / passo, b = (Y + M) / passo, i = Math.max(0, Math.min(n - 2, a | 0)), j = Math.max(0, Math.min(n - 2, b | 0)), u = a - i, v = b - j, o = j * n + i; for (let k = T.length - 1; k >= 0; k--) { const g = G[k], d = (g[o] * (1 - u) + g[o + 1] * u) * (1 - v) + (g[o + n] * (1 - u) + g[o + n + 1] * u) * v; if (d > 0) { f.d = d; return T[k]; } } return null; };
  f.T = T; f.d = 0; f.e = e; f.x0 = x0; f.y0 = y0; return f;
}

/* a mina desce de verdade: o terreno dentro dela vira degraus, até um fundo plano */
async function cavar(z, x, y, t) {
  const e = 2 ** (11 - z) * 2, x0 = x * 256 * e, y0 = y * 256 * e, n = t.w, M = MUNDO.terras.filter(T => T.tipo === 'mina' && T.fim > 6 && T.cx[0] < x0 + 260 * e && T.cx[2] > x0 - 4 * e && T.cx[1] < y0 + 260 * e && T.cx[3] > y0 - 4 * e); if (!M.length) return t;
  const H = new Float32Array(t.H);
  for (const T of M) {
    if (T.nivel === undefined) { const a = T.meio[0] / 1024, b = T.meio[1] / 1024, q = await altCrua(10, a / 1 | 0, b / 1 | 0); T.nivel = q ? q.H[((b % 1) * 256 + 2 | 0) * q.w + ((a % 1) * 256 + 2 | 0)] : 200; }
    const w = Math.max(5, T.fim / 6.6), prof = Math.min(360, 60 + T.fim * 2.4), i0 = Math.max(0, Math.floor((T.cx[0] - x0) / e)), i1 = Math.min(n - 1, Math.ceil((T.cx[2] - x0) / e) + 4), j0 = Math.max(0, Math.floor((T.cx[1] - y0) / e)), j1 = Math.min(n - 1, Math.ceil((T.cx[3] - y0) / e) + 4);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const X = x0 + (i - 1.5) * e, Y = y0 + (j - 1.5) * e, d = fundo(T, X, Y) + (vn(X / 11, Y / 11, 36) - .5) * 9; if (d <= 0) continue; const k = Math.min(5.98, (d + (vn(X / 15, Y / 15, 35) - .5) * w * .5) / w), a = Math.max(0, Math.floor(k)), desce = Math.max(0, a + liso(0, .42, k - a)) / 6, o = j * n + i; H[o] = Math.max(4, H[o] + (T.nivel - H[o]) * liso(0, .8, d / T.fim) - prof * desce); }
  }
  return { ...t, H };
}

/* ---------- de perto: o chão lavrado, ponto a ponto ---------- */
const hx = s => [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16)], hxs = (...l) => l.map(hx);
const COR = {
  agua: hxs('#9fb3a6', '#a9bcae', '#93aaa2'), arroz: hxs('#b4bd76', '#a6b368', '#c0c281'), ouro: hxs('#d2b765', '#c9aa58'), lama: hxs('#a58a5e'), roca: hxs('#cdb468', '#bfa65c', '#a7a85e', '#8f9c56', '#b48e55', '#a37d4b', '#d6c07a'),
  cha: hxs('#76803f', '#818a48', '#697437'), pasto: hxs('#b4ba74', '#a9b26a', '#bfc080', '#b0b36c'), pomar: hxs('#a6ae69', '#b0b471'), corte: hxs('#c9a873', '#a07e50', '#a8a566'), cinza: hxs('#74604e', '#55463a', '#a3978a', '#8f5a36'),
  mina: hxs('#cdae7a', '#8d6e50', '#77848a', '#6d9a90'), sal: hxs('#e6dcc6', '#d9c1a8', '#b3c0ba', '#d0b39c', '#efe7d4'), dique: hx('#7a5c33'), capim: hx('#aeb173') };
let tU = 0, tV = 0, tW = 0, tH = 0, tB = 0, tMB = 0, tId = 0, tX = 0, tY = 0, tK = 0, tM = 0;
// divide o chão em sítios (manchas grandes, cada uma com o seu rumo) e cada sítio em talhões
// (guarda as nove sementes da vizinhança e o último talhão, porque os pontos vizinhos quase sempre caem nos mesmos)
const SX = new Float64Array(9), SY = new Float64Array(9), SC = new Float64Array(9), SS = new Float64Array(9), SR = new Float64Array(9); let gI = 1e9, gJ = 1e9, gM = 0, gT = null, uR = -1, uJ = 0, uK = 1, uL = 0, uC = 1e9, uG = 0, uCw = 0;
function talhao(t, wx, wy, cw, ch, M, giro) {
  const wa = wx + (vn(wx / 46, wy / 46, 31) - .5) * M * .24, wb = wy + (vn(wx / 46 + 9, wy / 46 + 5, 32) - .5) * M * .24, mi = Math.floor(wa / M), mj = Math.floor(wb / M);
  if (mi !== gI || mj !== gJ || M !== gM || t !== gT || giro !== uG) { gI = mi; gJ = mj; gM = M; gT = t; uG = giro; uR = -1; for (let r = 0; r < 9; r++) { const i = mi - 1 + r % 3, j = mj - 1 + (r / 3 | 0), an = t.giro + (h2(i, j, 53) - .5) * giro; SX[r] = (i + .5 + (h2(i, j, 51) - .5) * .8) * M; SY[r] = (j + .5 + (h2(i, j, 52) - .5) * .8) * M; SC[r] = Math.cos(an); SS[r] = Math.sin(an); SR[r] = h2(i, j, 57); } }
  let d1 = 1e18, d2 = 1e18, r = 0; for (let q = 0; q < 9; q++) { const ex = wa - SX[q], ey = wb - SY[q], d = ex * ex + ey * ey; if (d < d1) { d2 = d1; d1 = d; r = q; } else if (d < d2) d2 = d; }
  const si = mi - 1 + r % 3, sj = mj - 1 + (r / 3 | 0), c = SC[r], s = SS[r], dx = wa - SX[r], dy = wb - SY[r], a = dx * c + dy * s, b = -dx * s + dy * c, j = Math.floor(b / ch);
  if (r !== uR || j !== uJ || cw !== uCw) { uR = r; uJ = j; uCw = cw; uK = cw * (.62 + 1.0 * h2(j, si * 3 + sj, 55)); uL = h2(j, si * 7 + sj * 13, 54); uC = 1e9; }
  const k = uK, i = Math.floor(a / k + uL), ca = (i + .5 - uL) * k;
  tU = a - ca + k / 2; tV = b - j * ch; tW = k; tH = ch; tMB = (Math.sqrt(d2) - Math.sqrt(d1)) * .5; tB = Math.min(tU, k - tU, tV, ch - tV, tMB);
  if (i !== uC) { uC = i; const cb = (j + .5) * ch; tId = h2(i + si * 131, j + sj * 177, 56); tX = SX[r] + ca * c - cb * s; tY = SY[r] + ca * s + cb * c; tK = ((si * 4099 + sj) * 4099 + i + 200) * 4099 + j + 200; tM = SR[r]; }
}
// de muito perto o desenho não ganha detalhe novo: pinta-se menor e amplia-se (é o que mais pesa no ladrilho)
async function lavrar(g, z, x, y, u0, S0, campo) {
  const S = Math.round(S0 * (z < 12 ? .72 : [.6, .46, .32, .23][Math.min(3, z - 12)])), u = S / L;
  const uso = usoDaTerra(z, x, y, 24, 8, campo); if (!uso) return; const q = await relevoFino(z, x, y), t = achar('v', z, x, y); if (!q || !t) return;
  const alt = altDe(q), V = await lerV(t), e = uso.e, pp = e / u, f = 1 << t.d;
  // água, rio e mar ficam de fora
  const N = 512, m = new OffscreenCanvas(N, N), h = m.getContext('2d', { willReadFrequently: true }), k = N * f / EXT, ox = -(x - t.x * f) * N, oy = -(y - t.y * f) * N; h.fillStyle = '#fff'; h.fill(caminho(V.f, k, ox, oy, true), 'evenodd'); h.fillStyle = h.strokeStyle = '#000'; h.lineWidth = 5; h.stroke(caminho(V.c || [], k, ox, oy, false)); h.fillStyle = '#0f0'; if (V.r1 && z > 9) h.fill(fitas(V.r1, k, ox, oy, 1, [.66, 1.2, 2.3][Math.min(2, z - 10)], -2.4, .5, { gx: x * L, gy: y * L, a: 0, t: .5 })); h.fillStyle = '#000'; if (V.k) { const p = caminho(V.k, k, ox, oy, true); h.fill(p, 'evenodd'); h.lineWidth = 3; h.stroke(p); }
  const seco = h.getImageData(0, 0, N, N).data, n = 66, H = new Float32Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) H[j * n + i] = alt((i - .5) / 64, (j - .5) / 64);
  const GX = new Float32Array(n * n), GY = new Float32Array(n * n), hh = (i, j) => i < 0 || j < 0 || i >= n || j >= n ? alt((i - .5) / 64, (j - .5) / 64) : H[j * n + i]; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { GX[j * n + i] = (hh(i + 1, j) - hh(i - 1, j)) / 2; GY[j * n + i] = (hh(i, j + 1) - hh(i, j - 1)) / 2; } const bi2 = (G, o, u, v) => (G[o] * (1 - u) + G[o + 1] * u) * (1 - v) + (G[o + n] * (1 - u) + G[o + n + 1] * u) * v;
  const cid = MUNDO.lugares.filter(l => l.raio > 0).map(l => [l.q[0] * W11, l.q[1] * W11, 5 * l.raio]).filter(c => c[0] > uso.x0 - 99 && c[0] < uso.x0 + L * e + 99 && c[1] > uso.y0 - 99 && c[1] < uso.y0 + L * e + 99), dentroDe = new Map();
  const eco = uso.T.some(T => T.campo) && await ecoAmostra(z, x, y), p1 = v => Math.max(1, Math.min(L - 2, v)), e9 = 1 / 4;
  // em volta das cidades só se lavra onde já é campo e o chão é quase plano
  const campoLivre = T => { const X = (tX - uso.x0) / e, Y = (tY - uso.y0) / e, X9 = tX * e9, Y9 = tY * e9, k = 1 - Math.hypot(tX - T.c[0], tY - T.c[1]) / T.c[2]; if (vn(X9 / 9, Y9 / 8, 61) + k * .6 < .56) return false; const x1 = p1(X) / L, y1 = p1(Y) / L, d = .012; if (Math.hypot(alt(Math.min(1, x1 + d), y1) - alt(Math.max(0, x1 - d), y1), alt(x1, Math.min(1, y1 + d)) - alt(x1, Math.max(0, y1 - d))) / (2 * d * L * e) > 1.5) return false; return mata(eco(Math.max(-400, Math.min(900, X)), Math.max(-400, Math.min(900, Y)))[0], X9, Y9) < -.02; };
  let kU = NaN, vU = 0, tT = null; const cabe = (T, folga) => { if (tK === kU && T === tT) return vU > folga; let D_ = dentroDe.get(T); if (!D_) dentroDe.set(T, D_ = new Map()); let v = D_.get(tK); if (v === undefined) { v = fundo(T, tX, tY); for (const c of cid) if (Math.hypot(tX - c[0], tY - c[1]) < c[2]) v = -9; if (T.campo && v > 0 && !campoLivre(T)) v = -9; D_.set(tK, v); } kU = tK; vU = v; tT = T; return v > folga; };
  const c = new OffscreenCanvas(S, S), k2 = c.getContext('2d'), im = k2.createImageData(S, S), D = im.data, pol = (l, r) => l[Math.floor(r * l.length) % l.length]; let r = 0, gg = 0, b = 0, a = 0;
  const cor = (p, w = 1) => { r += (p[0] - r) * w; gg += (p[1] - gg) * w; b += (p[2] - b) * w; }, luz = v => { r *= v; gg *= v; b *= v; }, traco = (d, w) => { const s = pp * .75; return 1 - liso(w - s, w + s, d); };
  for (let py = 0; py < S; py++) for (let px = 0; px < S; px++) {
    const X = (px + .5) / u, Y = (py + .5) / u, T = uso(X, Y); if (!T || T.tipo === 'bosque') continue; const d = uso.d, sm = seco[((Y | 0) * N + (X | 0)) * 4 + (T.tipo === 'mina' ? 1 : 0)] / 255; if (sm < .03) continue;
    const wx = uso.x0 + X * e, wy = uso.y0 + Y * e, ia = X / 8 + .5, ja = Y / 8 + .5, i0 = ia | 0, j0 = ja | 0, fu = ia - i0, fv = ja - j0, o = j0 * n + i0, gx = bi2(GX, o, fu, fv) / (8 * e), gy = bi2(GY, o, fu, fv) / (8 * e), inc = Math.hypot(gx, gy) / 25;
    let tipo = T.tipo; r = COR.capim[0]; gg = COR.capim[1]; b = COR.capim[2]; a = T.campo ? 0 : Math.min(1, d / 7) * .62; const gr = vn(wx / 5, wy / 5, 37);
    if (tipo === 'misto') { talhao(T, wx, wy, 17, 11, 92, 1.2); tipo = PF.estilo === 'grego' ? (tM < .46 ? 'olival' : tM < .88 || T.campo ? 'roca' : 'pasto') : tM < .5 && inc < .3 ? 'arrozal' : tM < .86 || T.campo ? 'roca' : 'pasto'; if (tipo === 'olival') tipo = 'pomar'; }
    if (tipo === 'arrozal') { talhao(T, wx, wy, 18, 11.5, 92, 1.2); if (cabe(T, 5)) { a = .94; const hb = alt(X / L, Y / L) / 46 + (vn(wx / 30, wy / 30, 33) - .5) * .5, bi = Math.floor(hb), bf = hb - bi, gb = Math.hypot(gx, gy) / 46, v = h2(Math.floor(tId * 9973), bi, 58), fase = tM * .62 + v * .38, tem = fase < .36 ? 0 : fase < .74 ? 1 : 2; const p = pol(tem === 0 ? COR.agua : tem === 1 ? COR.arroz : COR.ouro, v * 7 % 1); r = p[0]; gg = p[1]; b = p[2]; luz(.95 + gr * .1);
      if (pp < .8) { const w = 2.5, s = (tV % w) / w; if (tem) luz(.92 + .16 * (s > .5 ? 1 : 0)); else if (s < .34 && (tU % 2.3) < 1.1) cor(COR.arroz[1], .6); }
      if (tem === 0) luz(1 + .10 * (vn(wx / 9, wy / 3, 38) - .5) * 2); cor(COR.dique, .8 * traco(tB, .58));
      if (gb > .03 && gb < .3 / pp) { const desce = bf / gb, sobe = (1 - bf) / gb; cor([92, 64, 36], .85 * traco(desce, 1.25)); cor([232, 214, 160], .55 * traco(sobe, .7)); } } }
    else if (tipo === 'roca') { talhao(T, wx, wy, 27, 16, 112, 2.6); if (cabe(T, 6)) { a = .93; const p = pol(COR.roca, tId); r = p[0]; gg = p[1]; b = p[2]; luz(.93 + gr * .14); const w = 2.9, s = ((tId * 13 % 1 < .5 ? tV : tU) % w) / w, fz = Math.max(0, Math.min(1, 1.6 - pp)); luz(1 + fz * .2 * (Math.sin(s * 6.283) * .5)); cor([98, 82, 44], .7 * traco(tB, .6)); if (tM > .35) { cor([84, 96, 48], .92 * traco(tMB, 1.7)); if (tMB < 2.6 && gr > .5) cor([112, 124, 64], .5); } } }
    else if (tipo === 'cha') { talhao(T, wx, wy, 58, 38, 150, 1.6); if (cabe(T, -40)) { a = liso(0, 11, d + (vn(wx / 5, wy / 5, 75) - .5) * 9) * .95; const p = pol(COR.cha, tId), w = 4.2, onda = (alt(X / L, Y / L) / 15 + tV * .55 + (vn(wx / 26, wy / 26, 39) - .5) * 5) / w, s = onda - Math.floor(onda), fz = Math.max(0, Math.min(1, 1.9 - pp * .8)); r = p[0]; gg = p[1]; b = p[2]; luz(.95 + gr * .14); luz(1 + fz * (Math.sin(s * 3.1416) * .75 - .36)); if (s < .17) cor([122, 92, 54], .75 * fz); cor([186, 158, 104], .9 * traco(tB, 1.2)); } }
    else if (tipo === 'pomar') { talhao(T, wx, wy, 60, 44, 160, 1); if (cabe(T, 4)) { a = .9; const p = pol(COR.pomar, tId); r = p[0]; gg = p[1]; b = p[2]; luz(.93 + gr * .13); cor([178, 150, 98], .8 * traco(tB, 1.1)); } }
    else if (tipo === 'pasto') { talhao(T, wx, wy, 76, 52, 150, 2); a = liso(-1, 15, d + (vn(wx / 7, wy / 7, 74) - .5) * 12) * .88; if (cabe(T, -20)) { const p = pol(COR.pasto, tId), v = vn(wx / 16, wy / 16, 40); r = p[0]; gg = p[1]; b = p[2]; luz(.9 + v * .13 + gr * .08); if (d > 12) { cor([96, 66, 38], .6 * traco(tB, .34)); if (tB < 1.05 && ((tU < 2 || tW - tU < 2 ? tV : tU) % 9) < 1.4) cor([70, 44, 24], .85); } } }
    else if (tipo === 'corte') { a = Math.min(1, d / 5) * .92; const v = vn(wx / 22, wy / 22, 42) * .65 + vn(wx / 7, wy / 7, 43) * .35; cor(COR.corte[0], 1); cor(COR.corte[1], liso(.42, .62, v)); cor(COR.corte[2], liso(.62, .74, vn(wx / 30, wy / 30, 44)) * .7); luz(.88 + gr * .22); if (pp < 1.6 && vn(wx / 1.6, wy / 3.4, 45) > .78) cor([78, 52, 28], .5); }
    else if (tipo === 'queimada') { a = liso(-1, 13, d + (vn(wx / 6, wy / 6, 73) - .5) * 14) * .92; const v = vn(wx / 26, wy / 26, 46) * .6 + vn(wx / 8, wy / 8, 47) * .4; cor(COR.cinza[3], 1); cor(COR.cinza[0], liso(3, 20, d + (gr - .5) * 12)); cor(COR.cinza[1], liso(.46, .62, v) * .9); cor(COR.cinza[2], liso(.5, .74, vn(wx / 13, wy / 13, 48)) * .8); luz(.86 + gr * .26); }
    else if (tipo === 'mina') { const w = Math.max(5, T.fim / 6.6), dn = d + (vn(wx / 15, wy / 15, 35) - .5) * w * .5, an = Math.min(5, Math.floor(dn / w)), s = dn / w - an; a = Math.min(1, d / 3) * .97; cor(COR.mina[0], 1); cor(COR.mina[1], an / 6); if ((an + (T.s & 1)) % 3 === 1) cor(COR.mina[2], .35); luz(.92 + gr * .16);
      if (an < 5 || s < .4) { const dd = 1.5 / e, d0 = d, dx = (uso(X + dd, Y) ? uso.d : 0) - d0, dy = (uso(X, Y + dd) ? uso.d : 0) - d0, l = Math.hypot(dx, dy) || 1; if (s < .40) { luz(.80 + .30 * (dx * -.6 + dy * -.8) / l); if (vn(wx / 2.2, wy / 2.2, 49) > .62) luz(.9); cor([52, 30, 16], .7 * traco(s * w, .5)); } else cor([236, 214, 164], .5 * traco((1 - s) * w, .8)); } else if (dn > w * 5.7) { cor(COR.mina[3], .85 * liso(w * 5.7, w * 5.95, dn)); } }
    else if (tipo === 'salina') { talhao(T, wx, wy, 17, 13, 190, .5); if (cabe(T, 4)) { a = .96; const p = pol(COR.sal, tId); r = p[0]; gg = p[1]; b = p[2]; luz(.97 + gr * .05); if (tId * 5 % 1 < .5) cor(COR.sal[4], .7 * (1 - liso(0, 4.5, tB))); cor([150, 118, 76], .9 * traco(tB, .7)); } }
    if (a < .02) continue; if (tipo !== 'mina' && T.tipo !== 'salina') luz(Math.max(.62, Math.min(1.22, 1 + (gx * .6 + gy * .8) / 25 * 1.25)));
    const w = (py * S + px) * 4; D[w] = r; D[w + 1] = gg; D[w + 2] = b; D[w + 3] = a * sm * 255;
  }
  k2.putImageData(im, 0, 0); g.save(); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(c, 0, 0, S, S, 0, 0, S0, S0); g.restore();
}

/* ---------- de longe: o mesmo uso, a pena, com sinais do tamanho da tela ---------- */
const AGUADA = { arrozal: '#a9b98c', roca: '#cbb064', cha: '#7f9a58', pomar: '#b3b26a', pasto: '#b7bd78', bosque: '#97a35e', corte: '#b18f5c', queimada: '#6a594c', mina: '#b99a70', salina: '#e6e2d8' };
function lavrarPena(g, z, x, y, u) {
  const uso = usoDaTerra(z, x, y, 24, z < 8 ? 4 : 8); if (!uso) return; const e = uso.e, gx = x * L, gy = y * L, P = t => { const p = new Path2D(); t.q.forEach(([a, b], i) => { const X = ((a - uso.x0) / e + (vn(a / e / 9, b / e / 9, 36) - .5) * 5) * u, Y = ((b - uso.y0) / e + (vn(a / e / 9 + 40, b / e / 9, 36) - .5) * 5) * u; i ? p.lineTo(X, Y) : p.moveTo(X, Y); }); p.closePath(); return p; };
  g.save(); g.lineJoin = g.lineCap = 'round';
  for (const t of uso.T) { if (t.auto) continue; const lar = (t.cx[2] - t.cx[0]) / e; if (lar < 5) continue; const p = P(t), cor = AGUADA[t.tipo]; g.save(); g.clip(p); g.globalAlpha = t.tipo === 'queimada' ? .5 : t.tipo === 'salina' ? .7 : .42; g.fillStyle = cor; g.fill(p); g.globalAlpha = .5; g.lineWidth = 7 * u; g.strokeStyle = cor; g.stroke(p); g.restore(); if (t.tipo !== 'bosque') { g.globalAlpha = .62; g.lineWidth = .85 * u; g.strokeStyle = PENA; if (t.tipo === 'pasto' || t.tipo === 'corte') g.setLineDash([3.2 * u, 2.6 * u]); g.stroke(p); g.setLineDash([]); }
    if (t.tipo === 'mina' && lar > 16) for (const k of [.72, .46, .22]) { const cx = (t.cx[0] + t.cx[2]) / 2, cy = (t.cx[1] + t.cx[3]) / 2, q = t.q.map(([a, b]) => [((cx + (a - cx) * k - uso.x0) / e) * u, ((cy + (b - cy) * k - uso.y0) / e) * u]); g.globalAlpha = .8; g.lineWidth = .9 * u; g.beginPath(); q.forEach((v, i) => i ? g.lineTo(...v) : g.moveTo(...v)); g.closePath(); g.stroke(); g.lineWidth = .6 * u; g.beginPath(); const c0 = [(cx - uso.x0) / e * u, (cy - uso.y0) / e * u]; for (let i = 0; i < q.length; i++) { const [a, b] = q[i], l = Math.hypot(a - c0[0], b - c0[1]) || 1; g.moveTo(a, b); g.lineTo(a - (a - c0[0]) / l * 3 * u, b - (b - c0[1]) / l * 3 * u); } g.stroke(); } }
  const passo = { arrozal: [13, 8], roca: [16, 11], cha: [7, 5], pomar: [10, 9], pasto: [15, 11], corte: [11, 9], queimada: [11, 10], salina: [9, 7] };
  for (const tp of new Set(uso.T.filter(t => !t.auto).map(t => t.tipo))) { const pa = passo[tp]; if (!pa) continue; const [cx, cy] = pa; g.strokeStyle = PENA; g.fillStyle = PENA;
    const reto = tp === 'arrozal' || tp === 'roca' || tp === 'salina' || tp === 'cha' || tp === 'pomar', solto = tp === 'pasto' || tp === 'corte' || tp === 'queimada';
    for (const T0 of uso.T) { if (T0.auto || T0.tipo !== tp) continue; const an = reto ? (T0.giro - 1.57) * .5 : 0, co = Math.cos(an), si = Math.sin(an), ox = ((T0.cx[0] + T0.cx[2]) / 2 - uso.x0) / e, oy = ((T0.cx[1] + T0.cx[3]) / 2 - uso.y0) / e, R = Math.hypot(T0.cx[2] - T0.cx[0], T0.cx[3] - T0.cx[1]) / 2 / e, onda = (p, q) => q + Math.sin(p / 34 + T0.s) * 4, gira = (p, q) => [ox + p * co - onda(p, q) * si, oy + p * si + onda(p, q) * co];
    for (let j = -Math.ceil(R / cy); j <= R / cy; j++) for (let i = -Math.ceil(R / cx); i <= R / cx; i++) {
      const r1 = h2(i, j, 81), r2 = h2(i, j, 82), r3 = h2(i, j, 83), [X, Y] = gira((i + .5 + (solto ? (r1 - .5) * .7 : (j & 1) * (tp === 'cha' || tp === 'pomar' ? .5 : 0))) * cx, (j + .5 + (solto ? (r2 - .5) * .6 : 0)) * cy); if (X < -14 || Y < -14 || X > L + 14 || Y > L + 14) continue; const T = uso(X, Y); if (T !== T0 || uso.d < 3.4 * e) continue; const a = X * u, b = Y * u; g.globalAlpha = .78; g.lineWidth = .75 * u; g.beginPath();
      if (tp === 'arrozal' || tp === 'roca' || tp === 'salina') { const c = (p, q, k) => gira((p + (h2(p, q, 84) - .5) * k) * cx, (q + (h2(p, q, 85) - .5) * k) * cy).map(v => v * u), Q = [c(i, j, .3), c(i + 1, j, .3), c(i + 1, j + 1, .3), c(i, j + 1, .3)], mx = (p, q, f) => [p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f];
        if (r3 < .75) { g.save(); g.globalAlpha = .55; const tom = tp === 'arrozal' ? ['#a9bcae', '#b9c27c', '#d2b765'] : tp === 'salina' ? ['#fffaf0', '#d9c1a8', '#c9d4ce'] : ['#8f9c56', '#d6c07a', '#b48e55']; g.fillStyle = tom[Math.floor(r3 * 4)]; Q.forEach((p, w) => w ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.fill(); g.restore(); g.beginPath(); } Q.forEach((p, w) => w ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.stroke(); g.lineWidth = .5 * u; g.globalAlpha = .6; g.beginPath(); const de = r2 < .5; if (tp === 'roca') for (const f of [.2, .4, .6, .8]) { g.moveTo(...(de ? mx(Q[0], Q[1], f) : mx(Q[0], Q[3], f))); g.lineTo(...(de ? mx(Q[3], Q[2], f) : mx(Q[1], Q[2], f))); } else if (tp === 'arrozal') for (const f of [.36, .68]) { const p = mx(Q[0], Q[3], f), q = mx(Q[1], Q[2], f); g.moveTo(...mx(p, q, .16)); g.lineTo(...mx(p, q, .44)); g.moveTo(...mx(p, q, .58)); g.lineTo(...mx(p, q, .84)); } else if (r3 > .6) { g.moveTo(a - 1.6 * u, b + 1.4 * u); g.lineTo(a, b - 1.8 * u); g.lineTo(a + 1.6 * u, b + 1.4 * u); } g.stroke(); }
      else if (tp === 'cha') { g.arc(a, b, 3 * u, Math.PI * 1.08, Math.PI * 1.92); g.moveTo(a - 3 * u, b + .2 * u); g.lineTo(a + 3 * u, b + .2 * u); g.stroke(); }
      else if (tp === 'pomar') { g.fillStyle = 'rgba(190,192,120,.9)'; g.arc(a, b - 2.4 * u, 2.7 * u, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.moveTo(a, b + .3 * u); g.lineTo(a, b + 2.6 * u); g.moveTo(a + 1.2 * u, b - 1.2 * u); g.lineTo(a + 2 * u, b - 2.6 * u); g.stroke(); }
      else if (tp === 'pasto') { if (r3 < .1 && z >= 7) { g.fillStyle = '#f0dfb4'; g.ellipse(a, b - 2.4 * u, 3.4 * u, 1.9 * u, 0, 0, 7); g.fill(); g.stroke(); g.beginPath(); for (const k of [-2.2, -.9, 1, 2.3]) { g.moveTo(a + k * u, b - 1 * u); g.lineTo(a + k * u, b + 1.6 * u); } g.moveTo(a + 3 * u, b - 3 * u); g.lineTo(a + 5 * u, b - 4 * u); g.lineTo(a + 5.4 * u, b - 2.6 * u); g.stroke(); } else if (r3 < .74) { for (const k of [-1.6, 0, 1.6]) { g.moveTo(a + k * u, b); g.lineTo(a + k * 1.35 * u, b - (k ? 2.2 : 3) * u); } g.stroke(); } }
      else if (tp === 'corte') { if (r3 < .78) { g.fillStyle = '#e2c48e'; g.moveTo(a - 2.4 * u, b + 1.6 * u); g.lineTo(a - 2 * u, b - 1.4 * u); g.moveTo(a + 2.4 * u, b + 1.6 * u); g.lineTo(a + 2 * u, b - 1.4 * u); g.moveTo(a - 2.4 * u, b + 1.6 * u); g.quadraticCurveTo(a, b + 2.5 * u, a + 2.4 * u, b + 1.6 * u); g.stroke(); g.beginPath(); g.ellipse(a, b - 1.4 * u, 2 * u, .95 * u, 0, 0, 7); g.fill(); g.stroke(); } }
      else if (tp === 'queimada') { if (r3 < .8) { g.lineWidth = .95 * u; g.moveTo(a, b + 3 * u); g.lineTo(a + .3 * u, b - 4 * u); g.moveTo(a, b); g.lineTo(a + 2.4 * u, b - 2.6 * u); g.moveTo(a, b - 1 * u); g.lineTo(a - 2.2 * u, b - 3 * u); g.stroke(); } }
    } } }
  g.restore();
}

/* ---------- o que se planta em cima, em figuras: devolve true quando o ponto já está resolvido ---------- */
function plantarUso(T, d, { z, r1, r2, r3, r4, X9, Y9, h, poe, som, F }) {
  if (PF.estilo === 'grego' && T.tipo === 'misto' && z === 10 && r3 > .93) return poe(F.y[0], .95);       // oliveiras soltas pela lavoura
  const t = T.tipo === 'misto' ? 'roca' : T.tipo, so = z >= 10;
  if (t === 'pasto') { const m = vn(X9 / 5, Y9 / 4.4, 71), esp = F.v[Math.floor(vn(X9 / 22, Y9 / 22, 72) * 7) % 3]; if (z === 11 && d > 12 && m > .63 && r3 < .36) poe(esp, .52 + r4 * .1); else if (z === 9 && r3 < .05) poe(som(r1)(F.f), 1.1); else if (so && r3 > .90) poe(som(r1)(F.g), .5 + r4 * .15); }
  else if (t === 'corte') { if (z === 9 && r3 < .02) poe(som(r1)(F.c), 1.05); else if (z === 10 && r3 < .6 || z >= 11 && r3 < .3) poe(F.t[r1 < .12 ? 1 : 0], .44 + r4 * .2); else if (z === 11 && r3 > .965) poe(F.r[0], .85); }
  else if (t === 'queimada') { if (z >= 9 && r3 < (z === 9 ? .42 : .22)) poe(som(r1)(F.q), .85 + r4 * .4); }
  else if (t === 'mina') { if (z === 10 && d > 7 && d < 40 && r3 < .045) poe(F.w[0], 1.5); else if (so && r3 > .93) poe(som(r1)(F.p), .4 + r4 * .4); }
  else if (t === 'roca') { if (z === 10 && r3 < .035) poe(som(r1)(F.h), 1.7); else if (z === 11 && r3 < .008) poe(F.e[0], .8); }
  else if (t === 'arrozal') { if (z === 11 && r3 < .006) poe(F.e[0], .78); else if (z === 10 && r3 < .012) poe(som(r1)(F.h), 1.6); }
  else if (t === 'salina') { if (z === 11 && r3 < .30) poe(F.z[0], .42 + r4 * .3); else if (z === 10 && r3 < .012) poe(som(r1)(F.h), 1.6); }
}
// a terra de lá é mais seca: chão claro no olival, vinha com terra à mostra, trigo maduro 
function terraSeca() { Object.assign(COR, { pomar: hxs('#c2b47e', '#b9ae7c'), cha: hxs('#929250', '#a09a58', '#868a4a'), roca: hxs('#d3b663', '#c9ab58', '#b7a765', '#a3a35c', '#c2a06a', '#b39263', '#dcc27a'), pasto: hxs('#bcb67a', '#b3ad72', '#c5bd86', '#aeb072'), mina: hxs('#ddcdaa', '#a8917a', '#8f9a98', '#86aaa2') }); Object.assign(AGUADA, { pomar: '#b9b27c', cha: '#a3a05a', mina: '#cbb894' }); }
