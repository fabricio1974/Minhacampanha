// Nomes do mapa: cada um é desenhado uma única vez como imagem; a cada quadro só muda de posição.
import { dpr, merc, altJa } from './oficina.js';
import { naTela, vista } from './cena.js';
const Q = Math.min(3, dpr * 1.4), regua = document.createElement('canvas').getContext('2d'), CAP = 1.22, fonte = (t, f) => `${f || '400'} ${t}px ${f ? 'AlegreyaSC' : 'Uncial'}, serif`;
export const medir = (t, tam, f) => { regua.font = fonte(tam, f); return regua.measureText(t).width; };
const maiuscula = /[A-ZÀ-Ý]/;
function compor(texto, tam, esp, f) { let x = 0; const L = []; [...texto].forEach((c, i, a) => { const cap = maiuscula.test(c) && (i === 0 || a[i - 1] === ' '), t = cap ? tam * CAP : tam, w = medir(c, t, f); if (c !== ' ') L.push([c, x + w / 2, t, cap]); x += w + tam * esp; }); return { L, larg: x - tam * esp }; }
export function largura(texto, tam, esp, f) { return Math.max(...texto.split('\n').map(l => compor(l, tam, esp, f).larg)) + 8; }
export function gravar(texto, { tam, esp = .02, curva = 0, cor = '#6b3315', capital = '#8a3a14', papel = '#efdcab', nevoa = .55, halo = .72, raio = 5, fio = 6, letra }) {
  const linhas = texto.split('\n').map(l => compor(l, tam, esp, letra)), W = Math.max(...linhas.map(l => l.larg)) + 44, H = tam * (1.3 + 1.15 * (linhas.length - 1)) + Math.abs(curva) + 40, c = document.createElement('canvas'); c.width = Math.ceil(W * Q); c.height = Math.ceil(H * Q); c.style.width = W + 'px'; c.style.height = H + 'px';
  const pinta = (g, f) => linhas.forEach(({ L, larg }, i) => L.forEach(([ch, x, t, cap]) => { const u = (x - larg / 2) / (larg / 2 || 1), y = tam * .32 + (i - (linhas.length - 1) / 2) * tam * 1.15 + curva * (u * u - .5); g.save(); g.translate(W / 2 + x - larg / 2, H / 2 + y); if (curva) g.rotate(Math.atan(4 * curva * u / larg)); g.font = fonte(t, letra); g.textAlign = 'center'; f(g, ch, cap); g.restore(); }));
  const g = c.getContext('2d'), m = document.createElement('canvas'), q = m.getContext('2d'); m.width = c.width; m.height = c.height;
  for (const [e, a, b] of [[15, nevoa, raio], [fio, halo, 1.6]]) { q.setTransform(1, 0, 0, 1, 0, 0); q.clearRect(0, 0, m.width, m.height); q.setTransform(Q, 0, 0, Q, 0, 0); q.lineJoin = 'round'; q.strokeStyle = papel; q.lineWidth = e; pinta(q, (g, ch) => g.strokeText(ch, 0, 0)); g.globalAlpha = a; if ('filter' in g) { g.filter = `blur(${b * Q}px)`; g.drawImage(m, 0, 0); g.filter = 'none'; } else { g.globalAlpha = a / 5; for (let i = 0; i < 9; i++) g.drawImage(m, Math.cos(i * .7) * b * Q * .8, Math.sin(i * .7) * b * Q * .8); } }
  g.globalAlpha = 1; g.setTransform(Q, 0, 0, Q, 0, 0); pinta(g, (g, ch, cap) => { g.fillStyle = cap ? capital : cor; g.fillText(ch, 0, 0); }); return c;
}

/* tudo o que fica preso ao mapa passa por aqui, uma vez por quadro */
let camada, mapa; const presos = new Set();
export function montarLetras(m) { mapa = m; camada = document.createElement('div'); camada.id = 'letras'; m.getCanvasContainer().append(camada); }
export class Preso {
  constructor(el, p, { off = [0, 0], fica = false } = {}) { this.el = el; this.off = off; this.rot = 0; this.esc = 1; this.t = null; this.vivo = true; this.fica = fica; this.em(p); camada.append(el); presos.add(this); el.style.position = 'absolute'; el.style.left = el.style.top = 0; el.style.willChange = 'transform'; this.por(); }
  em(p) { this.p = p; this.m = merc(p); return this; }
  tirar() { this.el.remove(); presos.delete(this); }
  /* muda de lugar em volta do ponto: devagar se já estava à vista, de uma vez se estava escondido */
  alvo(off, rot, esc, ja) { this.t = { off, rot, esc }; if (ja) { this.off = off; this.rot = rot; this.esc = esc; } }
  por() { if (!this.vivo && !this.fica || !vista.pronta) return; const t = this.t; if (t) { const k = .22, dx = t.off[0] - this.off[0], dy = t.off[1] - this.off[1], dr = t.rot - this.rot, de = t.esc - this.esc; if (Math.abs(dx) + Math.abs(dy) + Math.abs(dr) + Math.abs(de) * 40 < .5) { this.off = t.off; this.rot = t.rot; this.esc = t.esc; this.t = null; } else { this.off = [this.off[0] + dx * k, this.off[1] + dy * k]; this.rot += dr * k; this.esc += de * k; mapa.triggerRepaint(); } }
    const q = naTela(this.m[0], this.m[1], vista.ex ? altJa(this.m[0], this.m[1]) : 0); this.q = q; const s = this.el.style; if (!q) { s.visibility = 'hidden'; return; } s.visibility = ''; s.transform = `translate3d(${(q[0] + this.off[0]).toFixed(1)}px,${(q[1] + this.off[1]).toFixed(1)}px,0) translate(-50%,-50%)${this.rot ? ` rotate(${this.rot.toFixed(1)}deg)` : ''}${this.esc !== 1 ? ` scale(${this.esc.toFixed(3)})` : ''}`; }
  arrastar(aoMover, aoSoltar) { const e = this.el; const pare = ev => ev.stopPropagation(); e.addEventListener('mousedown', pare); e.addEventListener('touchstart', pare, { passive: true });
    e.addEventListener('pointerdown', ev => { if (ev.button) return; ev.preventDefault(); e.setPointerCapture(ev.pointerId); const r = mapa.getContainer().getBoundingClientRect(); let mexeu = false; const mv = v => { if (!mexeu && Math.hypot(v.clientX - ev.clientX, v.clientY - ev.clientY) < 3) return; mexeu = true; const q = mapa.unproject([v.clientX - r.left - this.off[0], v.clientY - r.top - this.off[1]]); this.em([q.lng, q.lat]); this.por(); aoMover?.(this.p); }, up = () => { e.removeEventListener('pointermove', mv); e.removeEventListener('pointerup', up); e.removeEventListener('pointercancel', up); if (mexeu) { this.arrastou = performance.now(); aoSoltar?.(this.p); } }; if (this.solto === false) return; e.addEventListener('pointermove', mv); e.addEventListener('pointerup', up); e.addEventListener('pointercancel', up); }); return this; }
}
export const porTudo = () => { for (const p of presos) p.por(); };
