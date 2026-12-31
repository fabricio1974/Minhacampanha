// Contas de matriz 4x4 (coluna a coluna) e de vetor, só o que os bonecos e a câmera da cripta usam.
export const un = () => { const m = new Float32Array(16); m[0] = m[5] = m[10] = m[15] = 1; return m; };
export function mul(a, b, o = new Float32Array(16)) { for (let c = 0; c < 4; c++) { const x = b[c * 4], y = b[c * 4 + 1], z = b[c * 4 + 2], w = b[c * 4 + 3]; for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * x + a[4 + r] * y + a[8 + r] * z + a[12 + r] * w; } return o; }
export const mover = (x, y, z) => { const m = un(); m[12] = x; m[13] = y; m[14] = z; return m; };
export const escalar = (x, y = x, z = x) => { const m = un(); m[0] = x; m[5] = y; m[10] = z; return m; };
export const gx = a => { const m = un(), c = Math.cos(a), s = Math.sin(a); m[5] = c; m[6] = s; m[9] = -s; m[10] = c; return m; };
export const gy = a => { const m = un(), c = Math.cos(a), s = Math.sin(a); m[0] = c; m[2] = -s; m[8] = s; m[10] = c; return m; };
export const gz = a => { const m = un(), c = Math.cos(a), s = Math.sin(a); m[0] = c; m[1] = s; m[4] = -s; m[5] = c; return m; };
export const girar = ([x = 0, y = 0, z = 0]) => mul(gz(z), mul(gy(y), gx(x)));
export const ponto = (m, [x, y, z]) => [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]];
export const rumo = (m, [x, y, z]) => [m[0] * x + m[4] * y + m[8] * z, m[1] * x + m[5] * y + m[9] * z, m[2] * x + m[6] * y + m[10] * z];
export const soma = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], tira = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], vezes = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
export const cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], pontoi = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], tam = a => Math.hypot(a[0], a[1], a[2]);
export const norma = a => { const l = tam(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const entre = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
// base com o eixo z em d e o eixo y o mais perto possível de f, na posição p
export function eixos(p, d, f) { const z = norma(d); let x = cruz(f, z); if (tam(x) < 1e-4) x = cruz([.3, 1, .1], z); x = norma(x); const y = cruz(z, x), m = new Float32Array(16); m.set([...x, 0, ...y, 0, ...z, 0, ...p, 1]); return m; }
// inversa de uma matriz só com giro e lugar
export function inversa(m) { const o = un(); for (let c = 0; c < 3; c++) for (let r = 0; r < 3; r++) o[c * 4 + r] = m[r * 4 + c]; const t = rumo(o, [m[12], m[13], m[14]]); o[12] = -t[0]; o[13] = -t[1]; o[14] = -t[2]; return o; }
