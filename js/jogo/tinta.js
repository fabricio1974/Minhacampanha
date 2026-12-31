// Desenha os bonecos no mesmo traço do mapa: aguada em degraus, hachura na sombra e contorno a nanquim. Trabalha na mesma tela do kit.js, com a mesma matriz de câmera.
import { NV } from './massa.js';
import { OSSOS } from './ossos.js';
const NO = OSSOS.length, CAB = '#version 300 es\nprecision highp float; precision highp int;\n';
const VS = CAB + `layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec3 c; layout(location=3) in vec2 uv; layout(location=4) in vec3 os; layout(location=5) in vec3 mk;
uniform mat4 M; uniform mat4 B[${NO}]; uniform vec2 tela; uniform float modo, traco; out vec3 vn, vc, vw, vr; out vec2 vu; flat out int vm; flat out float vs;
void main(){ mat4 m=B[int(os.x+.5)]*(1.-os.z)+B[int(os.y+.5)]*os.z; vec4 w=m*vec4(p,1.); vec3 N=normalize(mat3(m)*n); vw=w.xyz; vn=N; vc=c; vu=uv; vm=int(mk.x+.5); vs=mk.z; vr=p;
  if (modo>1.5&&modo<2.5) { float h=max(0.,w.z); w=vec4(w.xy+vec2(.50,.36)*h,.13,1.); vw=w.xyz; }
  gl_Position=M*w; if (modo>2.5) gl_Position.z-=.006*gl_Position.w; if (modo>.5&&modo<1.5) { vec4 q=M*vec4(N,0.); vec2 d=q.xy*tela; float l=length(d); gl_Position.xy+=(l>1e-6?d/l:vec2(0.))*min(1.,l/ (length(tela)*length(M[2].xyz)*.35+1e-6))*traco*mk.y*2./tela*gl_Position.w; gl_Position.z+=.0006*gl_Position.w; } }`;
const FS = CAB + `in vec3 vn, vc, vw, vr; in vec2 vu; flat in int vm; flat in float vs; uniform float modo, alfa, golpe, luzq, brilha; uniform vec3 olho, tinge; uniform sampler2D rosto; out vec4 o;
const vec3 T=vec3(.17,.11,.07);
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float vno(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float risco(float d,float w,float px){ return 1.-smoothstep(w,w+px,d); }
void main(){ float px=max(length(dFdx(vr)),length(dFdy(vr)))+1e-5; if (alfa<.999&&h(floor(gl_FragCoord.xy))>alfa) discard;
  if (modo>2.5) { if (fract((gl_FragCoord.x+gl_FragCoord.y)/(luzq*5.))>.5) discard; o=vec4(tinge,1.); return; }
  if (modo>1.5) { float r=abs(fract((vw.x*.75+vw.y*.66)/.20+.22*vno(vw.xy*.8))-.5); if (px<.05?r<.24+.10*vno(vw.xy*1.7):mod(floor(gl_FragCoord.x)+floor(gl_FragCoord.y),2.)<.5) discard; o=vec4(.42,.33,.21,1.); return; }
  if (modo>.5) { o=vec4(mix(T,vec3(1.,.9,.6),brilha*.6),1.); return; }
  vec3 n=normalize(vn); if (dot(n,olho)<0.) n=-n; vec3 c=vc; float t=0., esp=0., fino=clamp(1.6-px*26.,0.,1.); bool duro=false;
  if (vm==10) { vec2 q=vec2(vr.x/.80+.5,(4.94-vr.z)/1.); if (vr.y>.10&&q.x>0.&&q.x<1.) { vec4 f=texture(rosto,q); float k=smoothstep(.08,.16,vr.y); c=mix(c,f.rgb/max(f.a,.001),f.a*k); } }
  else if (vm==1) { float d=vno(vec2(vu.x*9.+vs*7.,vu.y*1.3+vs*3.)); c*=.90+.18*d; float w=h(floor(vu*vec2(60.,60.))); c*=1.-.05*w*fino; }
  else if (vm==2) { float d=vno(vu*7.+vs*9.); c*=.86+.26*d; c=mix(c,c*1.35,smoothstep(.72,.95,d)*.5); }
  else if (vm==3) { float s=pow(max(0.,dot(n,normalize(olho+vec3(-.45,-.35,.6)))),14.); c*=.70+.35*max(0.,n.z*.5+.5); esp=smoothstep(.35,.55,s)*.75; duro=true; }
  else if (vm==4) { float k=vno(vec2(vu.x*70.+vs*31.,vu.y*2.2)); c*=.72+.50*k; float s=dot(n,normalize(vec3(-.30,.15,.9))); c+=vec3(.36,.31,.28)*smoothstep(.72,.98,s+.18*(k-.5))*.45; t=.55*smoothstep(.40,.18,k)*fino; }
  else if (vm==5) { float k=vno(vec2(atan(vr.y,vr.x)*3.,vr.z*2.2)); c*=.82+.34*k; }
  else if (vm==6) { float k=vno(vec2(vu.x*34.+vs*11.,vu.y*13.)); c*=.80+.28*k; t=.50*smoothstep(.34,.20,k)*fino; }
  else if (vm==7) { float u=vu.y, b=0.; if (u>1.5) { u-=2.; b=step(.35,u)*smoothstep(.12,.02,abs(fract(u*5.5+.25*abs(vu.x)+vs)-.5)-.16); c=mix(c,vec3(.42,.33,.27),b*.75); } float r=abs(vu.x); t=max(.55*risco(r,.035,.05),.26*step(.55,fract((u*1.+r*.12)*26.))*fino); c*=.90+.14*(1.-r); }
  else if (vm==8) { float k=vno(vr.xz*9.+vs*7.); c*=.84+.22*k; t=.35*risco(abs(vno(vr.xz*5.+vs*3.)-.5),.012,px*2.)*fino; }
  else if (vm==9) { o=vec4(c*(1.+.25*brilha),1.); return; }
  else if (vm==11) { vec2 q=vec2(vu.x*9.,vu.y*9.); float f=mod(floor(vu.y*3.2+.5),2.); vec2 g=fract(q)-.5; float lo=abs(g.x)+abs(g.y); float p=f>.5?step(lo,.36)*step(.16,lo)+step(lo,.09):step(abs(g.y-.18*(abs(fract(q.x*2.)-.5)*4.-1.)),.10); c=mix(c*(.92+.12*vno(vu*20.)),vec3(.90,.86,.76),p*.82*clamp(1.7-px*16.,.25,1.)); }
  // luz de noroeste em dois degraus, com a beira da sombra tremida como aguada
  float l=dot(n,normalize(vec3(-.52,-.30,.80)))+.16*max(0.,n.y)+(vm==10?.22:0.), b=(vno(vw.xy*7.+vw.z*5.)-.5)*.16; float s1=smoothstep(.10,.20,l+b), s2=smoothstep(-.42,-.28,l+b); vec3 som=mix(vec3(.50,.45,.50),vec3(.74,.69,.68),s2); if (vm==0||vm==10) som=mix(vec3(.66,.52,.47),vec3(.86,.75,.69),s2); c*=mix(som,vec3(1.05,1.02,.97),s1); c+=vec3(1.,.95,.82)*esp*(duro?s1*.6+.4:1.);
  if (vm!=9&&vm!=10&&vm!=0) { float d=abs(fract((vw.x*.8-vw.y*.35+vw.z*.9)*15.+.5*vno(vw.xz*3.))-.5); t=max(t,(1.-s1)*.26*risco(d,.11,px*15.)*clamp(1.5-px*34.,0.,1.)); }
  float bo=1.-abs(dot(n,olho)); c=mix(c,T,smoothstep(.80,.97,bo)*.30); c=mix(c,T,clamp(t,0.,1.)*.85); c*=luzq; c=mix(c,vec3(.95,.90,.80),golpe*.75); c*=tinge; c+=vec3(1.,.82,.45)*brilha*(.10+.55*pow(bo,2.)); o=vec4(c,1.); }`;
export function montarTinta(gl) {
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; }, P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS)) console.error(gl.getProgramInfoLog(P)); const U = n => gl.getUniformLocation(P, n), u = Object.fromEntries(['M', 'B', 'tela', 'modo', 'traco', 'alfa', 'golpe', 'luzq', 'brilha', 'olho', 'tinge', 'rosto'].map(n => [n, U(n === 'B' ? 'B[0]' : n)]));
  const vazio = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, vazio); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
  return {
    // partes: massas que dividem o mesmo esqueleto; cada uma pode ser ligada e desligada na hora de desenhar
    molde(massa) { const { V, I } = massa.pronto(), vao = gl.createVertexArray(), b = gl.createBuffer(), ib = gl.createBuffer(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, V, gl.STATIC_DRAW); [[3, 0], [3, 3], [3, 6], [2, 9], [3, 11], [3, 14]].forEach(([n, o], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, NV * 4, o * 4); }); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW); gl.bindVertexArray(null); return { vao, n: I.length, b, ib }; },
    textura(tela, dados) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); dados ? gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, tela.width, tela.height, 0, gl.RGBA, gl.UNSIGNED_BYTE, dados) : gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, tela); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; },
    // L: [{ partes: [molde], ossos: Float32Array, rosto, alfa, golpe, brilha, luz, tinge, sombra }]; olho: para onde fica quem olha
    desenhar(L, C, { olho, traco = 1.5, tela = [gl.drawingBufferWidth, gl.drawingBufferHeight] }) { if (!L.length) return; gl.useProgram(P); gl.uniformMatrix4fv(u.M, false, C); gl.uniform2f(u.tela, tela[0], tela[1]); gl.uniform3f(u.olho, ...olho); gl.uniform1f(u.traco, traco); gl.uniform1i(u.rosto, 0); gl.activeTexture(gl.TEXTURE0); gl.enable(gl.DEPTH_TEST);
      const vira = C[0] * (C[5] * C[10] - C[9] * C[6]) - C[4] * (C[1] * C[10] - C[9] * C[2]) + C[8] * (C[1] * C[6] - C[5] * C[2]) < 0; gl.depthFunc(gl.GREATER); gl.depthMask(false); gl.disable(gl.CULL_FACE); gl.uniform1f(u.modo, 3); gl.uniform1f(u.alfa, 1); gl.uniform1f(u.luzq, Math.max(1, traco * .75)); // vulto riscado de quem está atrás de uma parede
      for (const b of L) if (b.vulto) { gl.uniformMatrix4fv(u.B, false, b.ossos); gl.uniform3f(u.tinge, ...b.vulto); for (const p of b.partes) { gl.bindVertexArray(p.vao); gl.drawElements(gl.TRIANGLES, p.n, gl.UNSIGNED_INT, 0); } } gl.depthFunc(gl.LEQUAL); gl.depthMask(true);
      for (const b of L) { gl.uniformMatrix4fv(u.B, false, b.ossos); gl.uniform1f(u.alfa, b.alfa ?? 1); gl.uniform1f(u.golpe, b.golpe || 0); gl.uniform1f(u.brilha, b.brilha || 0); gl.uniform1f(u.luzq, b.luz ?? 1); gl.uniform3f(u.tinge, ...(b.tinge || [1, 1, 1])); gl.bindTexture(gl.TEXTURE_2D, b.rosto || vazio);
        for (const p of b.partes) { gl.bindVertexArray(p.vao); if (b.sombra !== false) { gl.uniform1f(u.modo, 2); gl.disable(gl.CULL_FACE); gl.drawElements(gl.TRIANGLES, p.n, gl.UNSIGNED_INT, 0); } gl.uniform1f(u.modo, 1); gl.enable(gl.CULL_FACE); gl.frontFace(vira ? gl.CCW : gl.CW); gl.cullFace(gl.BACK); gl.drawElements(gl.TRIANGLES, p.n, gl.UNSIGNED_INT, 0); gl.uniform1f(u.modo, 0); gl.disable(gl.CULL_FACE); gl.drawElements(gl.TRIANGLES, p.n, gl.UNSIGNED_INT, 0); } } gl.frontFace(gl.CCW); gl.bindVertexArray(null); } };
}
