// Peças pequenas usadas por todo o site.
import { arte } from './perfil.js';
export const $ = s => document.querySelector(s);
export const el = (t, a = {}, ...f) => { const e = document.createElement(t); for (const k in a) { const v = a[k]; if (v == null || v === false) continue; if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'classe') e.className = v; else if (k === 'valor') e.value = v; else if (k === 'marcado') e.checked = v; else e.setAttribute(k, v === true ? '' : v); } e.append(...f.flat(5).filter(x => x != null && x !== false)); return e; };
export const icone = n => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), u = document.createElementNS('http://www.w3.org/2000/svg', 'use'); u.setAttribute('href', '#i-' + n); s.append(u); return s; };
export const simbolo = t => arte(`marcos/${t}.webp`);
export const semAcento = s => (s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
export const nf = (v, d = 0) => v.toLocaleString('pt-BR', { maximumFractionDigits: d });
export const centro = pts => { let a = 0, x = 0, y = 0; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length], c = p[0] * q[1] - q[0] * p[1]; a += c; x += (p[0] + q[0]) * c; y += (p[1] + q[1]) * c; } return Math.abs(a) < 1e-9 ? pts[0] : [x / (3 * a), y / (3 * a)]; };
export const dentro = ([x, y], pts) => { let r = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [c, d] = pts[j]; if ((b > y) !== (d > y) && x < (c - a) * (y - b) / (d - b) + a) r = !r; } return r; };
// a mesma quebra do CSS: tela estreita ou celular deitado
const _m = matchMedia('(max-width:920px),(max-height:520px)'); export const miudo = () => _m.matches;
// curva fechada que passa pelos pontos clicados (Catmull-Rom); a mesma conta está no pintor
export const suavizar = (p, n = 6) => { const m = p.length, q = []; if (m < 3) return p; for (let i = 0; i < m; i++) { const a = p[(i - 1 + m) % m], b = p[i], c = p[(i + 1) % m], d = p[(i + 2) % m]; for (let k = 0; k < n; k++) { const t = k / n, u = t * t, v = u * t; q.push([0, 1].map(e => .5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * u + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * v))); } } return q; };
// menuzinho solto na tela: [ícone, texto, ação]
export function menu(x, y, itens) { $('#menuzinho')?.remove(); const m = el('div', { id: 'menuzinho', classe: 'folha lista', role: 'menu' }, itens.filter(Boolean).map(([i, t, f]) => el('button', { role: 'menuitem', onclick: () => { m.remove(); f(); } }, icone(i), el('span', {}, t)))); document.body.append(m); m.style.left = Math.max(8, Math.min(innerWidth - m.offsetWidth - 8, x)) + 'px'; m.style.top = Math.max(8, Math.min(innerHeight - m.offsetHeight - 8, y)) + 'px'; setTimeout(() => addEventListener('pointerdown', function f(e) { if (!m.contains(e.target)) m.remove(); removeEventListener('pointerdown', f, true); }, true)); return m; }

// quantas colunas deixam n figuras em pé do maior tamanho possível num espaço de w por h
export const colunas = (n, w, h, g = 16) => { let m = 1, mh = 0; for (let c = 1; c <= n; c++) { const r = Math.ceil(n / c), a = Math.min((h - g * (r - 1)) / r, ((w - g * (c - 1)) / c) / .7); if (a > mh + 1) { mh = a; m = c; } } return m; };

// troca o conteúdo de um elemento, deixando de fora o que for nulo
export const encher = (cx, ...f) => { cx.replaceChildren(...f.flat(3).filter(x => x != null && x !== false)); return cx; };
// no celular não há clique, há toque
export const DEDO = matchMedia('(pointer: coarse)').matches, tq = s => DEDO ? s.replace(/Clique duplo/g, 'Toque duplo').replace(/Clique/g, 'Toque').replace(/clique/g, 'toque') : s;
