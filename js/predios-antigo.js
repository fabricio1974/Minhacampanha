// Construções em 3D de verdade: cada casa é uma caixa com telhado, presa ao terreno por posição e tamanho em metros. Uma forma só, repetida pela placa de vídeo.
import { P as PERFIL } from './perfil.js';
import { montarKit } from './kit.js';
const G = PERFIL.estilo === 'grego' ? await import('./predios-grego.js') : null;       // outro jeito de construir, para outro lugar do mundo
const VS = `#version 300 es
precision highp float; precision highp int;
layout(location=0) in vec4 q; layout(location=1) in vec4 a; layout(location=2) in vec4 b; layout(location=3) in vec4 c; layout(location=4) in vec2 d;
uniform mat4 M; uniform vec4 E; uniform vec2 F;           // E: exagero do relevo, metros por passo na vertical, afundamento, distância do centro
out vec4 uv; out float nev; out float luz; flat out ivec3 tipo; flat out float ac; out float alto;
void main(){
  int fo = int(d.y+.5), fc = int(q.w+.5); float w=b.x, p=b.y, hp=b.z, ht=b.w, cu=c.x, z0=d.x; bool telha = fc>3;
  float be = (fo==0||fo==5||fo==6) ? (fo==5?.35:.75) : 0., rx = .5*w*min(cu,1.) + (cu>=1.?be:0.), cai = ht>0. ? be*ht/(.5*p)*.55 : 0.;
  if (telha && fo==2) { gl_Position=vec4(2.,2.,2.,1.); return; }
  vec3 v; if (q.z<.5) v=vec3(q.x*w,q.y*p, z0>0.?z0-.2:z0-E.z); else if (q.z<1.5) v=vec3(q.x*w,q.y*p,z0+hp); else if (q.z<2.5) v=vec3(q.x*(w+2.*be),q.y*(p+2.*be),z0+hp-cai); else v=vec3(sign(q.x)*rx,0.,z0+hp+ht);
  float cs=cos(a.w), sn=sin(a.w); vec2 r=vec2(v.x*cs-v.y*sn, v.x*sn+v.y*cs);
  gl_Position = M*vec4(a.xy+r, a.z*E.x+v.z*E.y, 1.);
  vec3 n = fc==0?vec3(0.,-1.,0.):fc==1?vec3(1.,0.,0.):fc==2?vec3(0.,1.,0.):fc==3?vec3(-1.,0.,0.):fc==4?normalize(vec3(0.,-ht,.5*p)):fc==5?normalize(vec3(0.,ht,.5*p)):fc==6?normalize(vec3(ht,0.,max(.01,.5*w-rx))):normalize(vec3(-ht,0.,max(.01,.5*w-rx)));
  n = vec3(n.x*cs-n.y*sn, n.x*sn+n.y*cs, n.z); luz = .60 + .50*max(0.,dot(n, vec3(-.52,-.44,.73)));
  if (!telha) { bool x = fc==0||fc==2; float L = x?w:p; uv=vec4((x?q.x:q.y)*L, v.z-z0, L*.5, hp); }
  else if (fc<6) uv=vec4(v.x, q.z<2.5?0.:1., q.z<2.5?.5*w+be:rx, length(vec2(.5*p+be,ht+cai)));
  else uv=vec4(q.z<2.5?v.y:0., q.z<2.5?0.:1., q.z<2.5?.5*p+be:0., length(vec2(.5*w-rx,ht+cai)));
  tipo = ivec3(telha ? int(c.y+.5) : int(c.z+.5), fo, telha?1:0); ac=c.w; alto=v.z; nev = smoothstep(1.35,F.y,gl_Position.w/E.w)*.62;
}`, FS = `#version 300 es
precision highp float; precision highp int;
in vec4 uv; in float nev; in float luz; flat in ivec3 tipo; flat in float ac; in float alto; uniform vec3 C; uniform float V; out vec4 o;
const vec3 T[8] = vec3[8](vec3(.735,.590,.375),vec3(.455,.482,.508),vec3(.700,.420,.265),vec3(.575,.420,.290),vec3(.325,.360,.415),vec3(.720,.285,.185),vec3(.270,.450,.480),vec3(.785,.625,.260));
const vec3 P[5] = vec3[5](vec3(.930,.872,.745),vec3(.660,.500,.345),vec3(.690,.640,.550),vec3(.640,.620,.555),vec3(.660,.235,.160));
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float r1(float x){ float i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(h(vec2(i,ac)),h(vec2(i+1.,ac)),f); }
float traco(float d, float l, float px){ return 1.-smoothstep(l, l+px, d); }
void main(){
  float px = max(length(vec2(dFdx(uv.x),dFdy(uv.x))), length(vec2(dFdx(uv.y),dFdy(uv.y)))*(tipo.z==1?uv.w:1.)), lon = clamp(1.6-px*.55,0.,1.); vec3 c; float t=0.;
  if (tipo.z==1) {
    c = T[clamp(tipo.x,0,7)]*(.93+.16*ac); if (tipo.y==1) c=vec3(.60,.585,.52)*(.9+.2*h(floor(uv.xy*vec2(.4,9.)))); if (tipo.y==3) c=vec3(.70,.655,.56); if (tipo.y==4) c=vec3(.52,.36,.23);
    float lado = uv.z-abs(uv.x), fim = min(uv.y,1.-uv.y)*uv.w;
    if (tipo.y!=1&&tipo.y!=3&&tipo.y!=4) { float fx=uv.x/1.15, k=abs(fract(fx)-.5)*1.15, z=h(vec2(floor(fx),ac)); t=.42*traco(.575-k,.07,px)*step(z*.55,1.-uv.y*.35)*clamp(1.5-px*2.4,0.,1.); float fy=uv.y*uv.w/2.6; t=max(t,.20*traco(abs(fract(fy)-.5)*2.6,.05,px)*clamp(1.4-px*2.4,0.,1.)); if (tipo.y==5) c=mix(c,vec3(.93,.87,.74),step(.5,fract(uv.x/1.6+ac))); }
    t=max(t,.92*traco(min(max(lado,0.),fim),.13,max(px,.05))*lon);
  } else {
    float H=uv.w, L=uv.z*2., u=uv.x+uv.z; if (tipo.y==2) { float lim=H*(.30+.70*r1(u*.42+ac*9.)); if (uv.y>lim) discard; }
    if (tipo.y==1) { if (uv.y>H-7.*r1(u*.33+ac*7.)*r1(u*.11+3.)) discard; } if (tipo.y==3 && uv.y>H-1.5 && fract(u/2.6)>.58 && px<1.3) discard;
    c = P[clamp(tipo.x,0,4)]*(.95+.09*ac);
    if (tipo.y==1) { c*=.86+.2*h(floor(vec2(u/3.1,uv.y/3.3))+ac); vec2 g=vec2(fract(u/3.1),fract(uv.y/3.3)); float jan=step(.2,g.x)*step(g.x,.82)*step(.28,g.y)*step(g.y,.80); c=mix(c,vec3(.20,.20,.17),jan*clamp(1.5-px*.7,.25,1.)*(.55+.45*h(floor(vec2(u/3.1,uv.y/3.3))))); c=mix(c,vec3(.42,.47,.26),smoothstep(.62,.85,r1(u*.3+uv.y*.13+5.))*.75); }
    else if (tipo.y==4) { t=.55*traco(abs(fract(u/1.2)-.5)*1.2,.10,px); c=vec3(.56,.39,.25); }
    else if (tipo.x==2 || tipo.y==3) { vec2 g=vec2(u/2.4+.5*mod(floor(uv.y/1.3),2.),uv.y/1.3); c*=.90+.16*h(floor(g)); t=.30*traco(min(abs(fract(g.x)-.0)*2.4,abs(fract(g.y))*1.3),.06,px)*clamp(1.4-px*2.,0.,1.); }
    else { float k=fract(u/2.5), n=floor(u/2.5), v=uv.y; if (tipo.x==0||tipo.x==4) t=.62*max(traco(min(k,1.-k)*2.5,.10,px),traco(min(abs(v-1.0),abs(v-(H-.3))),.10,px))*clamp(1.5-px*2.,0.,1.); else t=.30*traco(abs(fract(v/.9)-.5)*.9,.04,px)*clamp(1.4-px*2.4,0.,1.);
      float z=h(vec2(n,ac*17.)), jan=step(.24,k)*step(k,.76)*step(1.35,v)*step(v,min(H-.7,2.75)); if (z>.42) c=mix(c,vec3(.24,.17,.12),jan*.85*clamp(1.6-px,.0,1.)); if (z<.16) c=mix(c,vec3(.33,.21,.13),step(.18,k)*step(k,.82)*step(v,2.6)*clamp(1.6-px,0.,1.)); if (alto<.0) c*=.8; }
    t=max(t,.85*traco(min(min(u,L-u),max(0.,H-uv.y)),.10,max(px,.05))*lon); c*=.86+.14*smoothstep(0.,2.4,uv.y);
  }
  c=mix(c*luz,vec3(.17,.10,.05),t*.9); o=vec4(mix(c,C,clamp(nev,0.,1.)),1.);
}`;
/* a forma: [lado x, lado y, nível (0 chão, 1 alto da parede, 2 beiral, 3 cumeeira), face] */
const forma = () => { const O = [], quad = (a, b, c, d, f) => { for (const v of [a, b, c, a, c, d]) O.push(...v, f); }, A = [-.5, -.5], B = [.5, -.5], C = [.5, .5], D = [-.5, .5]; for (const [p, q, f] of [[A, B, 0], [B, C, 1], [C, D, 2], [D, A, 3]]) quad([...p, 0], [...q, 0], [...q, 1], [...p, 1], f); quad([...A, 2], [...B, 2], [.5, 0, 3], [-.5, 0, 3], 4); quad([...C, 2], [...D, 2], [-.5, 0, 3], [.5, 0, 3], 5); for (const v of [[...B, 2], [...C, 2], [.5, 0, 3]]) O.push(...v, 6); for (const v of [[...D, 2], [...A, 2], [-.5, 0, 3]]) O.push(...v, 7); return new Float32Array(O); };
const NV = 42;
export function montarPredios(gl) {
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; }, prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, G ? G.VS : VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, G ? G.FS : FS)); gl.linkProgram(prog); if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) console.error(gl.getProgramInfoLog(prog));
  const U = Object.fromEntries(['M', 'E', 'F', 'C', 'A'].map(n => [n, gl.getUniformLocation(prog, n)])), molde = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, molde); gl.bufferData(gl.ARRAY_BUFFER, forma(), gl.STATIC_DRAW);
  const malha = (molde, buf, desde = 0) => { const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, molde); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, buf); for (const [i, n, o] of [[1, 4, 0], [2, 4, 16], [3, 4, 32], [4, 2, 48]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 56, o + desde * 56); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null); return vao; };
  let roda = null; if (G) { roda = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, roda); gl.bufferData(gl.ARRAY_BUFFER, G.redonda(), gl.STATIC_DRAW); }
  // as caixas vêm primeiro e as redondas depois, cada uma com o seu molde
  const novoGrego = dados => { const n = dados.length / 14, A = [], B = []; for (let i = 0; i < n; i++) (G.ehRedonda(Math.round(dados[i * 14 + 13])) ? B : A).push(i); const D = new Float32Array(dados.length); [...A, ...B].forEach((i, k) => D.set(dados.subarray(i * 14, i * 14 + 14), k * 14)); const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, D, gl.STATIC_DRAW); return { vao: malha(molde, buf), vao2: B.length ? malha(roda, buf, A.length) : null, buf, n: A.length, n2: B.length }; };
  const kit = montarKit(gl); let alivio = 0, F = [0, 1], clima = [0, 1, 1, 1], nevoa = [.855, .765, .585], escuro = 0;
  return {
    aliviar(n) { alivio = n; },
    ambiente(neve = 0, tom = [1, 1, 1], nv = nevoa, noite = 0) { clima = [neve, ...tom]; nevoa = nv; escuro = noite; },
    novo(todos, _r, formas) { const [dados, k] = formas ? kit.separar(todos, formas) : [todos, null]; if (G) return { ...novoGrego(dados), k }; const vao = gl.createVertexArray(), buf = gl.createBuffer(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, molde); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, dados, gl.STATIC_DRAW); for (const [i, n, o] of [[1, 4, 0], [2, 4, 16], [3, 4, 32], [4, 2, 48]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 56, o); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null); return { vao, buf, n: dados.length / 14 }; },
    soltar(o) { if (o) { kit.soltar(o.k); gl.deleteBuffer(o.buf); gl.deleteVertexArray(o.vao); if (o.vao2) gl.deleteVertexArray(o.vao2); } },
    comecar(perto, longe) { F = [perto, longe]; gl.useProgram(prog); gl.uniform2f(U.F, perto, longe); gl.uniform3f(U.C, ...nevoa); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); },
    desenhar(o, M, exagero, metro, wc, olho, grossa = 1, px = 9) { kit.desenhar(o.k, M, exagero, metro, wc, { F, nevoa, clima, noite: escuro, grossa, px, alivio }); gl.useProgram(prog); if (U.A) gl.uniform3f(U.A, clima[1], clima[2], clima[3]); gl.uniform3f(U.C, ...nevoa); gl.uniformMatrix4fv(U.M, false, M); gl.uniform4f(U.E, exagero, metro, 9, wc); gl.bindVertexArray(o.vao); gl.drawArraysInstanced(gl.TRIANGLES, 0, NV, o.n); if (o.vao2) { gl.bindVertexArray(o.vao2); gl.drawArraysInstanced(gl.TRIANGLES, 0, G.NR, o.n2); } gl.bindVertexArray(null); },
  };
}
