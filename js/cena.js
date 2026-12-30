// Cena 3D: árvores, casas, castelos e fumaça sempre de pé e virados para a câmera, desenhados direto na placa de vídeo.
import { base, cam, tarefa, altJa, altAte, merc } from './oficina.js';
import { exagero, nascer } from './camera.js';
import { arte, P as PERFIL } from './perfil.js';
import { estiloDe } from './plantas.js';
const GREGO = PERFIL.estilo === 'grego', casasDe = d => GREGO ? { egito: 'x', ilha: 'i' }[d.planta?.estilo || estiloDe(d)] || 'h' : 'h';       // cada canto tem as suas casas
const { montarPredios } = await import(GREGO ? './predios-antigo.js' : './predios.js');
const liso = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const CEL = 14, BETA = .74, N0 = 8, N1 = 12, CIRC = 40075016.68557849;
export const porte = z => { const a = 22 * 1.22 ** (Math.min(z, 11) - 9), b = 9.7 * 2 ** (z - 12); return (a ** 4 + b ** 4) ** .25; };   // tamanho em px de uma árvore no centro da tela: de longe é símbolo, de perto passa a crescer com o chão
export const encolhe = z => 1 - liso(10.3, 11.7, z);         // o símbolo da cidade vai cedendo lugar às casas de verdade
export const vista = { pronta: false };                    // última câmera desenhada, para prender os nomes ao mapa

const VS = `#version 300 es
precision highp float;
layout(location=0) in vec2 q; layout(location=1) in vec3 p; layout(location=2) in vec4 s;
uniform mat4 M; uniform vec4 Z; uniform vec4 L; uniform vec2 V; uniform vec2 F; uniform vec3 G; uniform vec2 Q; uniform sampler2D R;   // Q: linha da neve em metros e a estação; R: que figura entra no lugar de qual
out vec2 uv; out float nev; out float ton; out float som;
void main(){
  vec4 c = M*vec4(p,1.); float r = c.w/L.z, k = pow(max(r,.05),-G.z), t = L.y*s.y*k, f = L.x > 0. ? smoothstep(.35,.47, L.x/(r*L.y*k)) : 1.;
  f *= L.w*(1.-smoothstep(F.x,F.y,r)); if (c.w <= 0. || f < .03) { gl_Position = vec4(2.,2.,2.,1.); return; }
  float a = 0.; vec2 des = vec2(0.); if (s.w >= 10.) { float i = floor(s.w)-10.; des = vec2(.018*i, 0.)*i*t; a = i; }   // fumaça deriva com o vento
  t *= f; vec4 e = c + Z*(t*.55*r); vec2 d = vec2(q.x*t, (q.y-.065)*t + s.z*L.y*k*f*3.) + des;
  gl_Position = vec4(c.xy + d*V*c.w, clamp(e.z/e.w,-1.,1.)*c.w, c.w);
  float n = s.x; if (Q.y >= 0.) { vec4 m = texelFetch(R, ivec2(int(n+.5), int(Q.y+.5)), 0)*255.; n = floor((p.z + (fract(s.w*13.)-.5)*160. > Q.x ? m.g : m.r) + .5); } float col = mod(n,G.x), lin = floor(n/G.x); float vira = s.w < 1. && fract(s.w*7.) > .5 ? -1. : 1.; uv = (vec2(col + q.x*vira + .5, lin + 1. - q.y))/G.xy; nev = smoothstep(1.35,F.y,r)*.62 ; ton = .93 + .13*fract(s.w); som = s.w >= 10. ? (.92 - a*.135) : 1.;
}`, FS = `#version 300 es
precision mediump float;
in vec2 uv; in float nev; in float ton; in float som; uniform sampler2D T; uniform vec3 C; uniform vec3 P; uniform vec3 N; out vec4 o;
void main(){ vec4 t = texture(T, uv, -.65); if (t.a < P.x || t.a >= P.y) discard; vec3 c = P.z > 0. ? mix(t.rgb, vec3(.968,.945,.880), .62) : t.rgb*ton; c *= N; o = vec4(mix(c, C, clamp(nev,0.,1.)), P.x > .4 ? 1. : t.a*som); }`;

// máscara de água por ladrilho de z10, pedida quando falta
const AG = new Map(); function agua(X, Y) { const x = Math.floor(X * 1024), y = Math.floor(Y * 1024), k = `${x}_${y}`, m = AG.get(k); if (m === undefined) { AG.set(k, null); tarefa({ modo: 'agua', z: 10, x, y }).then(r => { AG.set(k, r.v); vista.mapa?.triggerRepaint(); }).catch(() => AG.delete(k)); if (AG.size > 90) AG.delete(AG.keys().next().value); } return m ? m[((Y * 1024 - y) * 256 | 0) * 256 + ((X * 1024 - x) * 256 | 0)] : 0; }
export function criarCena(mundo) {
  let predios = null, alivio = 0; const cidades = new Map(); let LONGE = 3.3, corte = .35, mata = .4, ralo = .42, gl, mapa, prog, U, canto, atlas, FIG, G = [8, 8], pedindo = 0, din, dinVAO, nDin = 0, ultimo = 0; const T = new Map(); let geracao = 0, trocas = null, C = { estacao: -1, neve: 1e9, tom: [1, 1, 1], nevoa: [.855, .765, .585], noite: 0 };
  const mat = new Float32Array(16);
  function compor(M, X, Y, ex, ey, ez) { for (let i = 0; i < 4; i++) { mat[i] = M[i] * ex; mat[4 + i] = M[4 + i] * ey; mat[8 + i] = M[8 + i] * ez; mat[12 + i] = M[i] * X + M[4 + i] * Y + M[12 + i]; } return mat; }
  function vao(buf) { const v = gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, canto); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 28, 0); gl.vertexAttribDivisor(1, 1); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 4, gl.FLOAT, false, 28, 12); gl.vertexAttribDivisor(2, 1); gl.bindVertexArray(null); return v; }
  function pedir(k, z, x, y) { const t = { estado: 'pedindo', uso: performance.now(), g: geracao, velho: T.get(k) }; if (t.velho) t.velho.velho = null; T.set(k, t); pedindo++;
    tarefa({ modo: 'plantas', z, x, y }).then(({ v, f, baixas = 0 }) => { pedindo--; if (T.get(k) !== t || !gl) return; const antes = t.velho; t.velho = null; t.n = v.length / 7; t.baixas = baixas; if (t.n) { t.buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, t.buf); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW); t.vao = vao(t.buf); if (f?.length) { t.nf = f.length / 7; t.buff = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, t.buff); gl.bufferData(gl.ARRAY_BUFFER, f, gl.STATIC_DRAW); t.vaof = vao(t.buff); } } t.estado = 'pronto'; t.nasce = antes?.n ? 0 : performance.now(); soltar(antes); mapa.triggerRepaint(); }).catch(() => { pedindo--; if (T.get(k) === t) T.delete(k); }); return t; }
  const soltar = t => { if (t?.buf) { gl.deleteBuffer(t.buf); gl.deleteVertexArray(t.vao); if (t.buff) { gl.deleteBuffer(t.buff); gl.deleteVertexArray(t.vaof); } } };
  /* figuras de cada lugar: [leste, sul, figura, tamanho] em alturas de árvore */
  const sorte = s => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return () => { h = Math.imul(h ^ (h >>> 15), 2246822507); h = Math.imul(h ^ (h >>> 13), 3266489909); h ^= h >>> 16; return (h >>> 0) / 4294967296; }; };
  function plano(l) { const lar = casasDe(l.d), r = sorte(l.d.id), O = [], f = k => FIG[k][0], poe = (x, y, g, t) => O.push([x, y, g, t]), casas = (n, a, b, t = 2.5) => { const P = []; for (let q = 0; q < n * 14 && P.length < n; q++) { const an = r() * 6.283, d = Math.sqrt(a * a + (b * b - a * a) * r()), x = Math.cos(an) * d, y = Math.sin(an) * d; if (P.some(p => Math.hypot(p[0] - x, p[1] - y) < .74)) continue; P.push([x, y]); poe(x, y, FIG[lar][Math.floor(r() * FIG[lar].length)], t * (.88 + r() * .24)); } }, mato = (n, a, b, k = 'm', t = 1.1) => { for (let i = 0; i < n; i++) { const an = r() * 6.283, d = a + (b - a) * r(); poe(Math.cos(an) * d, Math.sin(an) * d, FIG[k][Math.floor(r() * FIG[k].length)], t); } };
    switch (l.d.tipo) {
      case 'capital': poe(0, 0, f('K'), 6.0); casas(30, 1.8, 4.5); poe(-3.6, -3.4, f('P'), 3.9); poe(4.4, -3.2, f('T'), 3.4); poe(1.7, 5.8, f('I'), 2.5); poe(-6.1, 1.9, f('W'), 3.0); poe(6.1, 1.9, f('W'), 3.0); break;
      case 'cidade': poe(0, 0, f('C'), 4.7); casas(17, 1.45, 3.2); poe(3.5, -2.2, f('P'), 3.1); poe(-4.2, 1.4, f('W'), 2.7); break;
      case 'vila': casas(10, .15, 2.0, 2.7); mato(3, 2.0, 2.6); break;
      case 'porto': casas(9, .2, 1.9, 2.6); poe(1.9, 1.5, f('N'), 3.3); poe(-1.5, -1.3, f('W'), 2.9); break;
      case 'fortaleza': poe(0, 0, f('F'), 5.0); poe(-3.0, .5, f('W'), 3.1); poe(3.0, .5, f('W'), 3.1); break;
      case 'mansao': poe(0, 0, FIG.h[2], 4.3); casas(4, 1.3, 2.1); mato(4, 1.7, 2.5); break;
      case 'templo': poe(0, 0, f('T'), 4.3); poe(1.9, -.7, f('P'), 3.6); mato(5, 1.9, 2.8); break;
      case 'santuario': poe(0, .5, f('I'), 3.3); if (!GREGO) poe(0, -.9, f('T'), 2.5); mato(5, 1.4, 2.3, 'c', 1.3); break;
      case 'torre': poe(0, 0, f('W'), 4.1); break; case 'ponte': poe(0, 0, f('B'), 3.5); break;
      case 'acampamento': poe(0, 0, f('A'), 3.2); poe(1.6, .5, f('A'), 2.5); poe(-1.4, .7, f('A'), 2.4); break;
      case 'arvore': poe(0, 0, f('S'), 5.4); poe(-.1, 1.0, f('I'), 1.7); break;
      case 'ruina': poe(0, 0, FIG.R[0], 4.7); poe(2.0, -.5, FIG.R[1], 3.9); poe(-1.8, -.4, FIG.R[1], 3.6); mato(7, 1.2, 2.7, 'a', .95); break;
      case 'masmorra': poe(0, 0, f('M'), 3.7); mato(3, 1.6, 2.1, 'p', .95); break; case 'covil': poe(0, 0, f('O'), 4.0); mato(4, 1.6, 2.3, 'p', 1.0); break;
      case 'cratera': for (let i = 0; i < 11; i++) poe(Math.cos(i * .571) * 2.0, Math.sin(i * .571) * 2.0, FIG.p[i % 3], 1.35 + r() * .5); break;
      case 'batalha': poe(0, 0, f('E'), 3.2); poe(1.3, .5, f('E'), 2.2); poe(-1.2, .6, f('E'), 2.0); break; case 'cemiterio': poe(0, 0, f('G'), 3.0); poe(1.5, .5, f('G'), 2.3); poe(-1.4, .4, f('G'), 2.3); mato(3, 1.8, 2.4, 'c', 1.2); break;
      case 'marco': poe(0, 0, f('L'), 3.2); break;
      case 'farol': poe(0, 0, f('D'), 5.0); mato(3, 1.3, 2.2, 'a', .8); break; case 'gruta': poe(0, 0, f('V'), 4.4); mato(4, 1.7, 2.5, 'p', 1.0); break; case 'navio': poe(0, 0, f('U'), 4.8); break; }
    return O; }
  /* o símbolo fica no ponto do lugar; o que o cerca tem lugar fixo no terreno e só aparece de perto */
  const ESTILO = (l, m) => { const e = l.cid.baixo ? null : l.cid.estilo, t = l.d.tipo; if (l.cid.baixo) return [FIG.M[0], 3.4]; if (GREGO || !e || e === 'oriental' || t === 'ruina') return [FIG[m[0]][0], m[1]]; const g = t === 'capital' || t === 'cidade' || t === 'fortaleza'; return [FIG['cid_' + e][g ? 0 : 1], t === 'capital' ? 6 : g ? 4.8 : 3.3]; };
  const MARCO = { capital: ['K', 6], cidade: ['C', 4.7], porto: ['W', 3.1], vila: ['h', 2.9], fortaleza: ['F', 5], ruina: ['R', 4.7], ...(GREGO ? { porto: ['C', 3.6], vila: ['C', 3.6] } : {}) }, FIXO = porte(10.9) / (512 * 2 ** 10.9);
  function povoar(z, S, cresce) { const O = [], w = 512 * 2 ** z, [cx, cy] = vista.o, perto = liso(9.7, 10.7, z), cede = encolhe(z); if (cam.lugares) for (const l of mundo.lugares.values()) { if (l.texto || mundo.visivel && !mundo.visivel(l)) continue; const [X, Y] = l.m || (l.m = merc(l.d.p)); if (Math.hypot(X - cx, Y - cy) * w > 5200) continue; const tam = l.d.tam || 1;
    if (l.cid) { const m = MARCO[l.d.tipo] || ['h', 2.9]; const some = l.cid.baixo && !mundo.subsolo ? Math.max(.62, cede) : cede; if (some > .04) { const [f, t] = ESTILO(l, m); O.push(X - cx, Y - cy, Math.max(0, altJa(X, Y)), GREGO && m[0] === 'C' && casasDe(l.d) !== 'h' ? FIG[casasDe(l.d)][0] : f, t * tam * some, 0, .4); } continue; }
    if (!l.plano || l.plano.t !== l.d.tipo) { l.plano = plano(l); l.plano.t = l.d.tipo; } const e = tam * FIXO; if (l.d.tipo === 'porto') { let m = null; for (let r = 1.2; r < 9 && !m; r += .35) for (let k = 0; k < 24 && !m; k++) { const an = k * .2618, x = Math.cos(an) * r, y = Math.sin(an) * r; if ([[0, 0], [.7, 0], [-.7, 0], [0, .7], [0, -.7]].every(([a, b]) => agua(X + (x + a) * e, Y + (y + b) * e) === 1)) m = [x, y]; } const nav = l.plano.find(q => q[2] === FIG.N[0]); if (nav) { if (m) { nav[0] = m[0]; nav[1] = m[1]; nav[3] = 3.3; } else nav[3] = 0; } }
    l.plano.forEach(([x, y, g, t], i) => { const some = i ? perto : 1; if (!t || some < .05) return; const a = X + x * e, b = Y + y * e, h = altJa(a, b); if (i && g !== FIG.N[0] && agua(a, b)) return; O.push(a - cx, b - cy, Math.max(0, h), g, t * tam * some, 0, .4); }); } nDin = O.length / 7; if (nDin) { gl.bindBuffer(gl.ARRAY_BUFFER, din); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(O), gl.DYNAMIC_DRAW); } }
  /* a planta de cada cidade à vista vem pronta do trabalhador e fica na placa de vídeo */
  let pedidas = 0; function cidadesNaVista(z, w) { const L = [], G = []; if (z < 10.1) return L; const [cx, cy] = vista.o, C = [];
    if (cam.lugares) for (const l of mundo.lugares.values()) { if (!l.cid || !!l.cid.baixo !== !!mundo.subsolo) continue; const [X, Y] = l.m || (l.m = merc(l.d.p)), d = Math.hypot(X - cx, Y - cy) * w; if (d < 6500) C.push([d, l.d.id, l.cid.chave + '|' + l.selo, { modo: 'planta', lugar: l.d.id }, L]); }
    if (!mundo.subsolo) for (const o of mundo.obras) { const [a, b, c, e] = o.cx, d = Math.hypot(Math.max(a - cx, 0, cx - c), Math.max(b - cy, 0, cy - e)) * w; if (d < 3500) C.push([d * .8 - (o.g === 'rotas') * 200, o.id, o.chave + '|' + o.selo, { modo: 'obra', lugar: o.id }, G]); }
    C.sort((a, b) => a[0] - b[0]); for (const [d, id, ch, pedido, onde] of C) { let c = cidades.get(id); if (!c || c.chave !== ch && !c.pedindo) { if (pedidas < 2) { const novo = c || {}; novo.pedindo = true; novo.vai = ch; cidades.set(id, novo); pedidas++; tarefa(pedido).then(({ r }) => { pedidas--; const n = cidades.get(id); if (n !== novo || !gl) return; predios.soltar(n.p); soltar(n.a); n.chave = novo.vai; n.pedindo = false; if (r) { Object.assign(n, { longa: pedido.modo === 'obra' && ch[0] === 'r', q: r.q, e: r.e, F: r.F, alcance: r.alcance, distritos: r.distritos, gente: r.gente, contorno: r.contorno, p: predios.novo(r.v, r.r, r.formas), nasce: performance.now() }); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, r.a, gl.STATIC_DRAW); n.a = { buf: b, vao: vao(b), n: r.a.length / 7 }; } else n.p = n.a = null; if (onde === L) mundo.aoErguer?.(id, n); mapa.triggerRepaint(); }).catch(() => { pedidas--; novo.pedindo = false; novo.chave = novo.vai; }); } } if (c?.p) onde.push(c); } return [...L.slice(0, 6), ...G.slice(0, 6)]; }

  return {
    id: 'cena', type: 'custom', renderingMode: '3d',
    async onAdd(m, g) { mapa = vista.mapa = m; gl = g;
      const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; }; prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog); if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) console.error(gl.getProgramInfoLog(prog)); U = Object.fromEntries(['M', 'Z', 'L', 'V', 'F', 'G', 'T', 'C', 'P', 'Q', 'R', 'N'].map(n => [n, gl.getUniformLocation(prog, n)]));
      predios = montarPredios(gl); predios.aliviar?.(alivio); canto = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, canto); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-.5, 0, .5, 0, -.5, 1, .5, 1]), gl.STATIC_DRAW); din = gl.createBuffer(); dinVAO = vao(din); 
      const [bm, j] = await Promise.all([fetch(base + arte('arvores.webp')).then(r => r.blob()).then(b => createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })), fetch(base + arte('arvores.json')).then(r => r.json())]);
      const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, bm); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      mapa.painter.context.setDirty(); FIG = j.q; G = [j.n, j.linhas]; atlas = t; if (FIG.nevf) trocas = tabelaDeTrocas(gl, FIG, j.n * j.linhas); mapa.triggerRepaint(); },
    render(_, args) {
      const M = args.defaultProjectionData.mainMatrix, t = mapa.transform, z = t.zoom, c = t.center, k = 1 / (CIRC * Math.cos(c.lat * Math.PI / 180)), ex = mapa.terrain ? exagero(z) : 0, o = merc([c.lng, c.lat]), ez = t.elevation * k;
      const wc = M[3] * o[0] + M[7] * o[1] + M[11] * ez + M[15]; Object.assign(vista, { M, W: t.width, H: t.height, k, ex, wc, o, z, pronta: true });
      const nasce = nascer(z); if (!atlas || nasce <= .02) return; const agora = performance.now(), S = porte(z), w = 512 * 2 ** z; let anima = false;
      gl.useProgram(prog); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, atlas); gl.uniform1i(U.T, 0); gl.uniform2f(U.V, 2 / t.width, 2 / t.height); gl.uniform2f(U.F, LONGE * .8, LONGE); gl.uniform3f(U.G, G[0], G[1], BETA); gl.uniform3f(U.C, ...C.nevoa); gl.uniform3f(U.N, ...C.tom); gl.uniform2f(U.Q, C.neve, trocas ? C.estacao : -1); if (trocas) { gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, trocas); gl.activeTexture(gl.TEXTURE0); } gl.uniform1i(U.R, 1); gl.uniform4f(U.Z, M[8] / w, M[9] / w, M[10] / w, M[11] / w);
      gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); gl.disable(gl.CULL_FACE); gl.disable(gl.STENCIL_TEST); gl.colorMask(true, true, true, true); const passe = n => { if (n === 0) { gl.disable(gl.BLEND); gl.depthMask(true); gl.uniform3f(U.P, .5, 2, 0); } else { gl.enable(gl.BLEND); gl.blendEquation(gl.FUNC_ADD); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.uniform3f(U.P, .02, n === 1 ? .5 : 2, n === 2 ? 1 : 0); } }, fila = [], fumo = [];
      /* lugares */
      povoar(z, S, Math.max(.2, nasce)); if (nDin) fila.push([[o[0], o[1], 1], 0, nasce, dinVAO, nDin]);
      /* plantas, por níveis: quanto mais perto, mais níveis se somam */
      const falta = []; let total = 0; const alt = Math.max(1800, mundo.teto || 0) * ex * k;
      const visita = (n, x, y) => { const f = 1 / 2 ** n; let fx0 = 1, fx1 = 1, fy0 = 1, fy1 = 1, wm = Infinity, wM = -Infinity; for (let q = 0; q < 8; q++) { const X = (x + (q & 1)) * f, Y = (y + (q >> 1 & 1)) * f, h = q > 3 ? alt : 0, a = M[0] * X + M[4] * Y + M[8] * h + M[12], b = M[1] * X + M[5] * Y + M[9] * h + M[13], v = M[3] * X + M[7] * Y + M[11] * h + M[15]; if (a > -v * 1.08) fx0 = 0; if (a < v * 1.08) fx1 = 0; if (b > -v * 1.12) fy0 = 0; if (b < v * 1.12) fy1 = 0; wm = Math.min(wm, v); wM = Math.max(wM, v); }
        if (fx0 || fx1 || fy0 || fy1 || wM <= 0) return; const r = Math.max(.35, wm / wc); if (r > LONGE) return;
        if (n >= N0) { const key = `${n}/${x}_${y}`; let e = T.get(key); if (!e || e.g !== geracao && e.estado === 'pronto') falta.push([r + n * .15, key, n, x, y]); if (e) { e.uso = agora; const d = e.estado === 'pronto' ? e : e.velho; if (d?.n) { const nv = d.nasce ? Math.min(1, (agora - d.nasce) / 420) : 1; if (nv < 1) anima = true; const lj = GREGO ? 0 : liso(1.35, 2.7, r) * ralo, m = d.baixas + Math.round((d.n - d.baixas) * mata * (1 - lj)); if (m) fila.push([[x * f, y * f, f], n === N0 ? 0 : CEL * 2 ** (z - n), nasce * nv * (2 - nv), d.vao, m, 0, 1 + lj * .5, !GREGO && r > 1.7]); total += m; if (d.nf) fumo.push([[x * f, y * f, f], 0, nasce * nv, d.vaof, d.nf]); } } }
        if (n < N1 && CEL * 2 ** (z - n - 1) / (r * S * r ** -BETA) > corte) for (let i = 0; i < 4; i++) visita(n + 1, 2 * x + (i & 1), 2 * y + (i >> 1)); };
      if (cam.florestas || cam.campos || cam.vulcoes) { const cx = Math.floor(o[0] * 256), cy = Math.floor(o[1] * 256); for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) visita(8, cx + i, cy + j); }
      const cids = cidadesNaVista(z, w), sobe = liso(10.35, 11.5, z); if (cids.length) { predios.comecar(LONGE * .8, LONGE); const nl = Math.hypot(M[3], M[7], M[11]) || 1, olho = [M[3] / nl, M[7] / nl, M[11] / nl]; for (const c of cids) { predios.ambiente?.(altJa(c.q[0], c.q[1]) > C.neve && !mundo.subsolo ? .9 : 0, C.tom, C.nevoa, C.noite); if (!c.visto) { if (altAte(c.q[0], c.q[1]) >= Math.min(11, Math.floor(z)) || agora - (c.espera ||= agora) > 7000) c.visto = agora; else { clearTimeout(c.t); c.t = setTimeout(() => mapa.triggerRepaint(), 1200); continue; } } const nv = Math.min(1, (agora - c.visto) / 600); if (nv < 1) anima = true; const s = c.longa ? liso(10.1, 10.5, z) * Math.max(1, 2 ** (12 - z)) : sobe; if (s > .03) predios.desenhar(c.p, compor(M, c.q[0], c.q[1], c.e, c.e, k), ex, c.F * s * nv * (2 - nv), wc, olho, c.longa ? Math.max(1, 2 ** (12 - z)) : 1, c.F * k * w * Math.sqrt(t.width ? gl.drawingBufferWidth / t.width : 1) / Math.max(.4, (M[3] * c.q[0] + M[7] * c.q[1] + M[15]) / wc)); } gl.useProgram(prog); for (const c of cids) if (c.visto && c.a?.n && z > 11) fila.push([[c.q[0], c.q[1], 1], 0, nasce * liso(11, 11.8, z), c.a.vao, c.a.n, 11.5 * c.F * k * w]); }
      const desenhar = (l, borda) => { for (const [[X, Y, f], esp, nv, va, n, real, cresce, longe] of l) { if (borda && longe) continue; /* a borda macia só se nota de perto */ gl.uniform3f(U.G, G[0], G[1], real ? 1 : BETA); gl.uniformMatrix4fv(U.M, false, compor(M, X, Y, f, f, ex * k)); gl.uniform4f(U.L, esp, real || S * (cresce || 1), wc, nv); gl.bindVertexArray(va); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); } };
      passe(0); desenhar(fila); passe(1); desenhar(fila, true); if (fumo.length) { passe(2); desenhar(fumo); } gl.depthMask(true);
      gl.bindVertexArray(null); vista.total = total; vista.falta = falta.length + pedindo;
      falta.sort((a, b) => a[0] - b[0]); for (const [, key, n, x, y] of falta) { if (pedindo >= 6) break; pedir(key, n, x, y); }
      if (T.size > 260 && agora - ultimo > 3000) { ultimo = agora; [...T].filter(([, e]) => e.estado === 'pronto').sort((a, b) => a[1].uso - b[1].uso).slice(0, T.size - 200).forEach(([key, e]) => { soltar(e); T.delete(key); }); }
      if (anima) mapa.triggerRepaint();
    },
    // a estação (0 primavera, 1 verão, 2 outono, 3 inverno, -1 sem estações), a linha da neve e a luz da hora
    ambiente(x) { Object.assign(C, x); mapa?.triggerRepaint(); },
    aliviar(n) { alivio = n; predios?.aliviar?.(n); LONGE = n > 1 ? 2.3 : 3.3; corte = n > 1 ? .52 : .35; ralo = n > 1 ? .6 : n < 0 ? 0 : .42; mapa?.triggerRepaint(); },
    rarear(v) { mata = Math.max(0, Math.min(1, v)); mapa?.triggerRepaint(); },
    replantar() { geracao++; mapa?.triggerRepaint(); },
    cidade: id => cidades.get(id),
  };
}
// qual figura cada árvore veste em cada estação; o segundo canal vale acima da linha da neve
function tabelaDeTrocas(gl, F, n) {
  const D = new Uint8Array(n * 4 * 4), poe = (e, a, b, c) => { const o = (e * n + a) * 4; if (b != null) D[o] = b; if (c != null) D[o + 1] = c; }; for (let e = 0; e < 4; e++) for (let i = 0; i < n; i++) poe(e, i, i, i);
  const f = F.f, seca = F.morta, neve = (e) => { [...f, ...F.o].forEach((i, k) => poe(e, i, null, F.nevf[k % 2])); [...F.c, ...F.m].forEach((i, k) => poe(e, i, null, F.nevc[k % 2])); };
  const [flor, cereja, ouro] = [F.bro[0], F.y[1], F.ama[0]]; poe(0, F.o[0], cereja); poe(0, F.o[1], flor); for (const k of [2, 6]) poe(0, f[k], flor); poe(0, f[1], cereja); poe(1, F.o[0], f[2]); poe(1, F.o[1], f[6]);
  [F.o[0], ouro, ouro, F.o[1], F.o[0], f[2], ouro, f[3]].forEach((v, k) => poe(2, f[k], v)); [seca[0], f[2], seca[1], f[1], seca[0], f[6], seca[1], f[5]].forEach((v, k) => poe(3, f[k], v)); poe(2, F.y[1], F.y[0]); poe(3, F.y[1], seca[0], F.nevf[1]); poe(3, F.y[0], seca[1], F.nevf[0]); poe(3, F.o[0], seca[1]); poe(3, F.o[1], seca[0]); neve(3); neve(0); neve(2);
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, n, 4, 0, gl.RGBA, gl.UNSIGNED_BYTE, D); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); return t;
}
// posição na tela de um ponto do mapa: [x, y, distância relativa (1 = centro)]
export function naTela(X, Y, h) { const { M, W, H, k, ex, wc } = vista, z = h * ex * k, w = M[3] * X + M[7] * Y + M[11] * z + M[15]; if (w <= 0) return null; return [(M[0] * X + M[4] * Y + M[8] * z + M[12]) / w * W / 2 + W / 2, H / 2 - (M[1] * X + M[5] * Y + M[9] * z + M[13]) / w * H / 2, w / wc]; }
