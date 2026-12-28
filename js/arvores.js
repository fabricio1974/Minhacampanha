// Onde cai cada cartão: a árvore de comando (quem obedece a quem) e a genealógica (casais, filhos, netos). Só contas, sem tela.
export const M0 = { W: 214, H: 78, GX: 26, GY: 62, GP: 46 };
const PASSO = 8, cantos = (x0, y0, x1, y1, ym, r = 9) => { if (Math.abs(x1 - x0) < 1) return `M${x0} ${y0}V${y1}`; const s = Math.sign(x1 - x0), q = Math.min(r, Math.abs(x1 - x0) / 2, Math.abs(ym - y0), Math.abs(y1 - ym)); return `M${x0} ${y0}V${ym - q}Q${x0} ${ym} ${x0 + s * q} ${ym}H${x1 - s * q}Q${x1} ${ym} ${x1} ${ym + q}V${y1}`; };
const chefeDe = (o, x) => (o.membros || []).find(m => m.id === x.sup);
export const obedece = (o, x, alvo) => { for (let m = x, k = 0; m && k < 200; m = chefeDe(o, m), k++) if (m.id === alvo) return true; return false; };       // alvo está acima de x (ou é ele)
export const descende = (o, x, alvo) => { const P = new Map((o.membros || []).map(m => [m.id, m])), V = new Set(), F = [x]; while (F.length) { const m = F.pop(); if (!m || V.has(m.id)) continue; if (m.id === alvo) return true; V.add(m.id); for (const p of m.pais || []) F.push(P.get(p)); } return false; };

// devolve { P: Map(id → {x, y, o, tipo, solto}), L: [{d, tipo}], sobra: y onde começa a fila dos soltos, ou null }
export function comando(o, T = M0) {
  const { W, H, GX, GY } = T, N = [...(o.membros || []).map(m => ({ id: m.id, o: m, tipo: 'membro' })), ...(o.figurantes || []).map(f => ({ id: f.id, o: f, tipo: 'bando' }))], M = new Map(N.map(n => [n.id, n])), F = new Map(), P = new Map(), L = [], raizes = [], soltos = [];
  for (const n of N) { const c = M.get(n.o.sup); if (c && c.tipo === 'membro' && c !== n && !(n.tipo === 'membro' && obedece(o, c.o, n.id))) { n.chefe = c; (F.get(c.id) || F.set(c.id, []).get(c.id)).push(n); } }
  const algum = N.some(n => n.chefe); for (const n of N) if (!n.chefe) (algum && !F.has(n.id) || n.tipo === 'bando' ? soltos : raizes).push(n); if (!raizes.length && soltos.length && !algum) raizes.push(...soltos.splice(0));
  const medir = n => { const f = F.get(n.id) || []; n.f = f; n.pilha = f.length > 3 && f.every(x => !F.has(x.id)); if (!f.length) return n.w = W; if (n.pilha) { n.col = Math.ceil(f.length / 4); return n.w = Math.max(W, n.col * (W + 22) + (n.col - 1) * 14); } n.lf = f.reduce((s, x) => s + medir(x), 0) + GX * (f.length - 1); return n.w = Math.max(W, n.lf); };
  const por = (n, x, y) => { const f = n.f; let c = x + n.w / 2; if (f.length && !n.pilha) { let a = x + (n.w - n.lf) / 2; const C = []; for (const k of f) { C.push(por(k, a, y + H + GY)); a += k.w + GX; } c = (C[0] + C.at(-1)) / 2; for (const k of C) L.push({ d: cantos(c, y + H, k, y + H + GY, y + H + GY / 2), tipo: 'comanda' }); }
    if (n.pilha) { const w = n.col * (W + 22) + (n.col - 1) * 14, lin = Math.ceil(f.length / n.col), y0 = y + H + GY * .75; f.forEach((k, i) => { const a = i / lin | 0, b = i % lin, X = c - w / 2 + a * (W + 36), Y = y0 + b * (H + 16); P.set(k.id, { x: X + 22, y: Y, o: k.o, tipo: k.tipo }); L.push({ d: cantos(c, y + H, X + 4, Y + H / 2 - 9, y + H + GY * .36) + `Q${X + 4} ${Y + H / 2} ${X + 13} ${Y + H / 2}H${X + 22}`, tipo: 'comanda' }); }); }
    P.set(n.id, { x: c - W / 2, y, o: n.o, tipo: n.tipo }); return c; };
  let x = 0; for (const r of raizes) { medir(r); por(r, x, 0); x += r.w + GX * 2.4; }
  return fechar(P, L, soltos, T);
}
export function familia(o, T = M0) {
  const { W, H, GX, GY, GP } = T, N = o.membros || [], M = new Map(N.map(m => [m.id, m])), P = new Map(), L = [], pais = new Map(), par = new Map(N.map(m => [m.id, new Set()])), ger = new Map(N.map(m => [m.id, 0]));
  for (const m of N) { pais.set(m.id, (m.pais || []).filter(p => M.has(p) && p !== m.id && !descende(o, M.get(p), m.id)).slice(0, 2)); for (const p of m.par || []) if (M.has(p) && p !== m.id) { par.get(m.id).add(p); par.get(p).add(m.id); } }
  for (const m of N) { const [a, b] = pais.get(m.id); if (a && b) { par.get(a).add(b); par.get(b).add(a); } }
  const uniao = new Map(); for (const m of N) { const p = pais.get(m.id); if (!p.length) continue; const k = [...p].sort().join('+'); (uniao.get(k) || uniao.set(k, { p, f: [] }).get(k)).f.push(m.id); }
  for (let i = 0; i < N.length + 2; i++) { let mudou = false; for (const m of N) { let g = ger.get(m.id); for (const p of pais.get(m.id)) g = Math.max(g, ger.get(p) + 1); for (const p of par.get(m.id)) g = Math.max(g, ger.get(p)); if (g !== ger.get(m.id)) { ger.set(m.id, g); mudou = true; } } if (!mudou) break; }
  // quem casou os filhos com esta casa fica na linha logo acima deles, e não no topo
  for (const m of N) { const casal = [m.id, ...par.get(m.id)]; if (casal.some(p => pais.get(p).length)) continue; const f = N.filter(x => pais.get(x.id).some(p => casal.includes(p))).map(x => ger.get(x.id)); if (f.length) { const g = Math.min(...f) - 1; for (const p of casal) ger.set(p, Math.max(ger.get(p), g)); } }
  const ligado = new Set(N.filter(m => pais.get(m.id).length || par.get(m.id).size || [...uniao.values()].some(u => u.p.includes(m.id))).map(m => m.id)), soltos = N.filter(m => !ligado.has(m.id)).map(m => ({ id: m.id, o: m, tipo: 'membro' })), visto = new Set();
  // cada unidade é uma pessoa com os seus pares na mesma linha, e embaixo os filhos de cada união
  const montar = id => { visto.add(id); const Q = [...par.get(id)].filter(p => !visto.has(p)); Q.forEach(q => visto.add(q)); const fila = Q.length > 1 ? [Q[0], id, ...Q.slice(1)] : [id, ...Q], grupos = []; for (const p of fila) for (const u of uniao.values()) if (!u.feito && u.p.includes(p) && u.p.every(z => fila.includes(z))) { u.feito = true; grupos.push(u); } const f = grupos.flatMap(u => u.f).filter(c => !visto.has(c)).map(c => visto.has(c) ? null : montar(c)).filter(Boolean), lw = fila.length * W + (fila.length - 1) * GP, lf = f.reduce((s, x) => s + x.w, 0) + GX * Math.max(0, f.length - 1); return { id, fila, f, lw, lf, w: Math.max(lw, lf) }; };
  const por = (n, x) => { let c = x + n.w / 2; if (n.f.length) { let a = x + (n.w - n.lf) / 2; const C = []; for (const k of n.f) { C.push(por(k, a)); a += k.w + GX; } c = Math.max(x + n.lw / 2, Math.min(x + n.w - n.lw / 2, (C[0] + C.at(-1)) / 2)); } n.fila.forEach((id, i) => P.set(id, { x: c - n.lw / 2 + i * (W + GP), y: ger.get(id) * (H + GY), o: M.get(id), tipo: 'membro' })); return P.get(n.id).x + W / 2; };
  let x = 0; const semPais = N.filter(m => ligado.has(m.id) && !pais.get(m.id).length), entra = id => { if (visto.has(id)) return; const n = montar(id); por(n, x); x += n.w + GX * 2.2; const sogros = []; for (const [k] of P) for (const p of pais.get(k)) if (!visto.has(p)) sogros.push(p); sogros.forEach(entra); };
  // primeiro quem funda a casa: não tem pais aqui, nem se casou com alguém que tem
  for (const m of semPais) if (![...par.get(m.id)].some(p => pais.get(p).length)) entra(m.id); for (const m of N) if (ligado.has(m.id)) entra(m.id);
  const feito = new Set(), meio = (a, b) => { const A = P.get(a), B = P.get(b), e = A.x < B.x ? A : B, d = e === A ? B : A; if (A.y === B.y) return [(e.x + W + d.x) / 2, A.y + H / 2]; return [(A.x + B.x + W) / 2, (A.y + B.y + H) / 2]; };
  const casar = (a, b) => { const k = [a, b].sort().join('+'); if (feito.has(k)) return; feito.add(k); const A = P.get(a), B = P.get(b), e = A.x < B.x ? A : B, d = e === A ? B : A, m = meio(a, b); L.push({ d: `M${e.x + W} ${e.y + H / 2}L${d.x} ${d.y + H / 2}`, tipo: 'par', m }); };
  for (const m of N) if (P.has(m.id)) for (const p of par.get(m.id)) if (P.has(p)) casar(m.id, p);
  let i = 0; for (const u of uniao.values()) { const [a, b] = u.p, s = b ? meio(a, b) : [P.get(a).x + W / 2, P.get(a).y + H], base = Math.max(...u.p.map(p => P.get(p).y + H)); i++; for (const f of u.f) { const q = P.get(f); L.push({ d: cantos(s[0], s[1], q.x + W / 2, q.y, Math.min(q.y - 14, base + GY / 2 + (i % 3 - 1) * PASSO)), tipo: 'parente' }); } }
  if (!P.size && soltos.length) { let a = 0; for (const s of soltos.splice(0)) { P.set(s.id, { x: a, y: 0, o: s.o, tipo: 'membro' }); a += W + GX; } }
  return fechar(P, L, soltos, T);
}
function fechar(P, L, soltos, { W, H, GX }) {
  let sobra = null; if (soltos.length) { const x0 = P.size ? Math.min(...[...P.values()].map(p => p.x)) : 0, x1 = P.size ? Math.max(...[...P.values()].map(p => p.x + W)) : 0, y = (P.size ? Math.max(...[...P.values()].map(p => p.y + H)) : 0) + 96, por = Math.max(4, Math.floor((x1 - x0 + GX) / (W + GX))); sobra = { x: x0, y: y - 34 }; soltos.forEach((s, i) => P.set(s.id, { x: x0 + i % por * (W + GX), y: y + (i / por | 0) * (H + 18), o: s.o, tipo: s.tipo, solto: true })); }
  return { P, L, sobra };
}
