// Peças pequenas usadas por todo o site.
export const $ = s => document.querySelector(s);
export const el = (t, a = {}, ...f) => { const e = document.createElement(t); for (const k in a) { const v = a[k]; if (v == null || v === false) continue; if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'classe') e.className = v; else if (k === 'valor') e.value = v; else if (k === 'marcado') e.checked = v; else e.setAttribute(k, v === true ? '' : v); } e.append(...f.flat().filter(x => x != null && x !== false)); return e; };
export const icone = n => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), u = document.createElementNS('http://www.w3.org/2000/svg', 'use'); u.setAttribute('href', '#i-' + n); s.append(u); return s; };
export const simbolo = t => `assets/marcos/${t}.webp`;
export const semAcento = s => (s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
export const nf = (v, d = 0) => v.toLocaleString('pt-BR', { maximumFractionDigits: d });
export const centro = pts => { let a = 0, x = 0, y = 0; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length], c = p[0] * q[1] - q[0] * p[1]; a += c; x += (p[0] + q[0]) * c; y += (p[1] + q[1]) * c; } return Math.abs(a) < 1e-9 ? pts[0] : [x / (3 * a), y / (3 * a)]; };
export const dentro = ([x, y], pts) => { let r = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [c, d] = pts[j]; if ((b > y) !== (d > y) && x < (c - a) * (y - b) / (d - b) + a) r = !r; } return r; };
// a mesma quebra do CSS: tela estreita ou celular deitado
const _m = matchMedia('(max-width:920px),(max-height:520px)'); export const miudo = () => _m.matches;
export const suavizar = (p, n = 2) => { if (p.length < 3) return p; for (let k = 0; k < n; k++) { const q = []; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; q.push([a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25], [a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75]); } p = q; } return p; };
// menuzinho solto na tela: [ícone, texto, ação]
export function menu(x, y, itens) { $('#menuzinho')?.remove(); const m = el('div', { id: 'menuzinho', classe: 'folha lista', role: 'menu' }, itens.filter(Boolean).map(([i, t, f]) => el('button', { role: 'menuitem', onclick: () => { m.remove(); f(); } }, icone(i), el('span', {}, t)))); document.body.append(m); m.style.left = Math.max(8, Math.min(innerWidth - m.offsetWidth - 8, x)) + 'px'; m.style.top = Math.max(8, Math.min(innerHeight - m.offsetHeight - 8, y)) + 'px'; setTimeout(() => addEventListener('pointerdown', function f(e) { if (!m.contains(e.target)) m.remove(); removeEventListener('pointerdown', f, true); }, true)); return m; }
