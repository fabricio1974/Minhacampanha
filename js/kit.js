// Desenha os modelos de modelos.js: um sombreador só, a tinta e aguada, para casas, torres, castelos e tudo o mais. Cada construção traz os mesmos 14 números da planta.
import { empacotar, passoV } from './modelar.js';
import { MODELOS } from './modelos.js';
import './castelos.js';
import './arvores3d.js';
import './lugares3d.js';
import './masmorra.js';
import { FACES } from './faces.js';
const CAB = `#version 300 es
precision highp float; precision highp int;
`;
// telhados e paredes: as mesmas numerações de predios.js; a partir de 24 (telhado) e 14 (parede), as cores gregas
const hex = l => l.map(h => `vec3(${[1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255).toFixed(3))})`).join();
export const TELHAS = ['#c2a266', '#75818c', '#ad6a4c', '#96704d', '#5f6b79', '#ae5a42', '#56868a', '#c9a052', '#667a8b', '#ba7352', '#eef2f0', '#5a9696', '#8a7ba0', '#bd93a0', '#b5523f', '#5f8394', '#cf9f42', '#a39080', '#dcc59a', '#978459', '#7b9f95', '#cbae80', '#a86548', '#b98a4e',
  '#c07a55', '#a8694b', '#cd9470', '#a39882', '#f1e8d6', '#d8bc8d', '#5a87a0', '#c99d58',
  /* copas, de 32 em diante: pinho, cedro, carvalho, faia, salgueiro, cerejeira, bordo, ouro, ferrugem, feérica, neve, cinza, feérica azul, folha escura, flor branca, folha velha */ '#6b7d54', '#5d7252', '#98a35f', '#a6b069', '#a3a96c', '#d9a3aa', '#cf8a55', '#d6ac5a', '#c97f48', '#8f7a94', '#e9ebe4', '#80786a', '#6b8f83', '#87955a', '#d3d8a8', '#b3a865'];
export const PAREDES = ['#ecdcbb', '#a27c57', '#bdb09a', '#a59f90', '#a5503a', '#f1e8d6', '#cdc0a4', '#d9b987', '#6a5a51', '#c9dbe0', '#eedfbf', '#8a6343', '#e2d6cc', '#a89c8a',
  '#dcc398', '#c4b69b', '#f3ecdd', '#d2b283', '#dcba7e', '#f1e9d8', '#7c5638', '#dcb294', '#8f7a66', '#b09a80', '#9c7b62'];
const VS = CAB + `
layout(location=0) in vec4 f; layout(location=1) in vec4 p; layout(location=2) in vec4 e; layout(location=3) in vec4 n; layout(location=4) in vec4 a; layout(location=5) in vec4 b; layout(location=6) in vec4 c; layout(location=7) in vec2 d;
uniform mat4 M; uniform vec4 E; uniform vec2 F; uniform float G;
out vec3 l; out vec4 bo; out vec3 nm; out float nev; out float ph; flat out ivec4 mt; flat out vec4 ex;   // l: o ponto na casa, em passos; ph: altura dentro da parede
void main(){ float s=c.x>0.?c.x:1.; vec3 v=vec3(f.x*b.x+p.x*s, f.y*b.y+p.y*s, f.z*b.z+f.w*b.w+p.z*s); bool pe=f.z==0.&&f.w==0.&&p.z<=.01&&d.x<=0.;
  l=v; if (pe) v.z-=E.z; v.z+=d.x; v.xy*=G; float cs=cos(a.w), sn=sin(a.w); gl_Position=M*vec4(a.xy+vec2(v.x*cs-v.y*sn, v.x*sn+v.y*cs), a.z*E.x+v.z*E.y, 1.);
  int mv=int(p.w+.5); if (mv==4||mv==5||mv==14||mv==26||mv==37||mv==38) gl_Position.z-=gl_Position.w*2.5e-5; bo=e; nm=n.xyz; mt=ivec4(int(p.w+.5), int(c.y+.5), int(c.z+.5), n.w>.5?1:0); ex=vec4(cs,sn,c.w,b.z); ph=f.z>0.&&f.w==0.?f.z:0.; nev=smoothstep(1.35,F.y,gl_Position.w/E.w)*.62; }`;
// ENXUTO: a mesma pintura sem o traço miúdo, para o que está longe ou para aparelho fraco
// NOVO: as matérias refeitas para o mapa principal; sem ele, a pintura de antes, que é a do mapa do Ícaro
const FS = (leve, novo) => CAB + (leve ? '#define ENXUTO\n' : '') + (novo ? '#define NOVO\n' : '') + `
in vec3 l; in vec4 bo; in vec3 nm; in float nev; in float ph; flat in ivec4 mt; flat in vec4 ex; uniform vec3 C; uniform vec4 A; uniform float N; out vec4 o;
const vec3 T[${TELHAS.length}] = vec3[${TELHAS.length}](${hex(TELHAS)}); const vec3 P[${PAREDES.length}] = vec3[${PAREDES.length}](${hex(PAREDES)});
const vec3 TINTA = vec3(.20,.13,.075);
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
#ifdef ENXUTO
#define vn(p) .5
#else
float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y); }
#endif
float risco(float d, float w, float px){ return 1.-smoothstep(w, w+px, d); }
void main(){
  vec3 dx=dFdx(l), dy=dFdy(l); float px=max(length(dx),length(dy)), ac=ex.z; vec3 n = mt.w==1 ? normalize(nm) : -normalize(cross(dx,dy)+vec3(0.,0.,1e-9)); if (mt.w==1 && dot(n,-cross(dx,dy))<0.) n=-n;
  float hz=length(n.xy); vec2 tg=hz>.05?vec2(-n.y,n.x)/hz:vec2(1.,0.);
#ifdef NOVO
  if (hz>.05) { vec3 fc=cross(dFdx(l),dFdy(l)); float k=length(fc.xy); if (k>1e-9&&k>.05*length(fc)) { fc/=k; tg=vec2(-fc.y,fc.x)*(dot(fc.xy,n.xy)<0.?-1.:1.); } }   // o rumo da fiada segue a face, não a curva: torre redonda no meio do modelo também ganha tijolo
#endif
  float u=dot(l.xy,tg), v=hz>.05?l.z/max(hz,.15):l.y, t=0., ace=0.; int m=mt.x;
  // distância até a beira da face, em passos
  float bd=1e9, bl=1e9; for (int i=0;i<4;i++) { float g=length(vec2(dFdx(bo[i]),dFdy(bo[i]))); if (g>1e-7) { float k=bo[i]/g*px; bd=min(bd,k); if (i==1||i==3) bl=min(bl,k); } }
  
#ifdef ENXUTO
  const float fino=0., medio=.35;
#else
  float fino=clamp(1.7-px*2.1,0.,1.), medio=clamp(1.7-px*.9,0.,1.);
#endif
  vec3 c; float q=h(vec2(floor(u*1.7),ac*7.));
  if (m==1||m==27) { // telha: fiadas quebradas, mais cerradas na sombra e no beiral
    c=T[clamp(mt.y,0,${TELHAS.length - 1})]*(.93+.14*ac); if (m==27) c=vec3(.365,.565,.535)*(.95+.1*ac); float r=v/1.25, fi=floor(r), w=1.05, k=u/w+.5*mod(fi,2.)+ac, id=h(vec2(floor(k),fi)+ac); c*=.90+.20*id; c=mix(c,c*vec3(.86,.92,.80),smoothstep(.55,.85,vn(l.xy*.35+ac*9.))*.5);
    t=.50*risco(abs(fract(r)-.5)*-1.25+.625,.05,px)*step(.30,id)*fino; t=max(t,.42*risco(.5*w-abs(fract(k)-.5)*w,.04,px)*step(.45,h(vec2(floor(k),fi)*1.7+ac))*fino); }
  else if (m==22) { c=T[clamp(mt.y,0,${TELHAS.length - 1})]*(.93+.14*ac); c*=.94+.12*vn(vec2(u*1.3,v*.35)+ac*9.); t=.22*risco(abs(fract(v/2.4+.12*sin(u))-.5)*2.4-1.1,.0,px)*fino; }
  else if (m==12) { c=mix(vec3(.80,.66,.42),T[clamp(mt.y,0,${TELHAS.length - 1})],.35)*(.92+.14*ac); float k=u/.42, i=floor(k), y=v/2.6+h(vec2(i,ac))*3.; c*=.90+.20*h(vec2(i,floor(y))); t=.46*risco(abs(fract(k)-.5)*.42,.02,px)*step(.55,h(vec2(i,floor(y))+3.))*fino; t=max(t,.30*risco(abs(fract(v/2.6)-.5)*2.6-1.18,.02,px)*medio); }
  else if (m==11) c=T[clamp(mt.y,0,${TELHAS.length - 1})]*.80;
  else if (m==0||m==3||m==7||m==25) { int k=mt.z; c = m==3 ? mix(vec3(.700,.655,.565),P[clamp(k,0,${PAREDES.length - 1})],.35) : m==25 ? vec3(.925,.880,.780) : m==7 ? mix(vec3(.915,.850,.715),P[clamp(k,0,${PAREDES.length - 1})],.25) : P[clamp(k,0,${PAREDES.length - 1})]; c*=.95+.09*ac; bool pd=m==3||m==0&&(k==2||k==3||k==6||k==8||k==13||k==14||k==15||k>=22), md=m==0&&(k==1||k==11||k==20);
    float g=k==13&&m==0?2.3:1.; if (pd) { float fi=floor(l.z/(1.05*g)); vec2 s=vec2(u/(1.9*g)+.5*mod(fi,2.)+.3*h(vec2(fi,ac)),l.z/(1.05*g)); float id=h(floor(s)+ac); c*=.88+.20*id; t=.42*risco(min(min(fract(s.x),1.-fract(s.x))*1.9,min(fract(s.y),1.-fract(s.y))*1.05)*g,.035*g,px)*step(.38,id)*clamp(1.7-px*2./g,0.,1.); }
    else if (md) { float r=l.z/.85; c*=.90+.18*h(vec2(floor(r),ac)); t=.46*risco(.425-abs(fract(r)-.5)*.85,.04,px)*fino; }
    else if (m==7) { float w=2.3, r=abs(fract(u/w+.5)-.5)*w; t=.0; float vig=max(risco(r,.16,px),0.); float di=abs(fract((u+l.z*(fract(u/w/2.)>.5?.9:-.9))/w)-.5)*w; vig=max(vig,risco(di,.12,px)*step(.5,h(vec2(floor(u/w+.5),ac*5.)))); c=mix(c,vec3(.42,.28,.17),vig*.85*medio); }
    else { c*=.94+.10*vn(vec2(u*.6,l.z*.6)+ac*9.); t=.30*risco(abs(vn(vec2(u*.55,l.z*1.1)+ac*31.)-.5)*3.,.03,px)*step(.62,vn(vec2(u*.3,l.z*.3)+ac*5.))*fino; }
    // vãos pequenos nas paredes compridas, longe dos cantos
    if (m!=3&&k!=13&&ph>0.&&hz>.9) { float w=3.1, i=floor(u/w), an=floor(l.z/3.9), z=mod(l.z,3.9), k2=abs(fract(u/w)-.5)*w; float ja=step(k2,.50)*step(1.25,z)*step(z,2.75)*step(1.6,bl)*step(l.z,ex.w-.7)*step(.40,h(vec2(i+13.*(floor(n.x*1.2+.5)+3.*floor(n.y*1.2+.5)),an+ac*17.))); c=mix(c,vec3(.27,.19,.135),ja*.9*clamp(1.9-px,0.,1.)); ace=ja*step(.45,h(vec2(i*3.1,ac*7.+an))); t*=1.-ja; }
    c*=mix(1.,.80,smoothstep(.70,1.,ph)); c=mix(c,c*vec3(.84,.80,.68),(1.-smoothstep(0.,2.6,l.z))*.75); }
#ifdef NOVO
  else if (m==29) { float k=vn(vec2(u*.35,l.z*.22)+ac*9.), r=vn(vec2(u*.22,l.z*.5)+ac*21.); c=mix(vec3(.500,.475,.420),vec3(.700,.665,.575),k)*(.92+.14*ac); t=.34*risco(abs(r-.5)*2.6,.03,px)*step(.55,vn(l.xz*.4+3.))*medio; c=mix(c,vec3(.480,.530,.330),smoothstep(.50,.95,vn(vec2(u*.4,l.z*.18)+ac*5.)*.75+.45*(1.-smoothstep(0.,ex.w*.35,l.z)))*(l.z<-.01?0.:.6)); }
#else
  else if (m==29) { float k=vn(vec2(u*.35,l.z*.22)+ac*9.), r=vn(vec2(u*.22,l.z*.5)+ac*21.); c=mix(vec3(.500,.475,.420),vec3(.700,.665,.575),k)*(.92+.14*ac); t=.55*risco(abs(r-.5)*2.6,.035,px)*step(.35,vn(l.xz*.4+3.))*medio; c=mix(c,vec3(.480,.530,.330),smoothstep(.50,.95,vn(vec2(u*.4,l.z*.18)+ac*5.)*.75+.45*(1.-smoothstep(0.,ex.w*.35,l.z)))*.6); }
#endif
  else if (m==2||m==21) { c=vec3(.440,.300,.190)*(.88+.24*ac); if (m==21) { c=vec3(.545,.385,.250); float r=l.z/1.0; c*=.86+.24*h(vec2(floor(r),ac)); t=.5*risco(.5-abs(fract(r)-.5),.06,px)*fino; } }
  else if (m==4) { c=vec3(.235,.165,.115); ace=step(.35,h(vec2(floor(l.x*.7)+floor(l.z*.4)*7.,ac*19.+floor(l.y*.7)))); }
  else if (m==5) { c=vec3(.455,.290,.175)*(.9+.2*ac); t=.5*risco(abs(fract(u/.55)-.5)*.55,.03,px)*fino; }
#ifdef NOVO
  else if (m==6) { c=vec3(.845,.665,.300)*(.92+.2*max(0.,n.z)); if (hz>.05&&n.z>.2) { vec2 g=l.xy*1.5; g.x+=.5*mod(floor(g.y),2.); vec2 f=fract(g)-.5; float s=h(floor(g)+ac); c*=.86+.24*s; t=.42*risco(abs(length(f)-.40),.05,px*1.5)*step(.35,s)*fino; } }
#else
  else if (m==6) { c=vec3(.845,.665,.300)*(.92+.2*max(0.,n.z)); }
#endif
  else if (m==8||m==23) { int k=mt.y; vec3 a=T[clamp(k,0,${TELHAS.length - 1})]; c=m==8?a:mix(a,vec3(.93,.87,.74),.75); c*=.92+.14*vn(vec2(u*.4,v*.8)+ac*3.); t=.22*risco(abs(vn(vec2(u*.9,v*.16)+ac*13.)-.5)*2.,.05,px)*fino; }
  else if (m==9) { c=mix(P[clamp(mt.z,0,${PAREDES.length - 1})],vec3(.80,.72,.57),.35)*(.93+.10*ac)*1.04; c*=.93+.12*vn(l.xy*.5+ac*7.); t=.11*risco(abs(vn(l.xy*.8+ac*11.)-.5)*2.,.03,px)*fino; c*=.86+.14*smoothstep(.1,1.3,bd); }
  else if (m==10||m==28) { float k=vn(l.xy*1.3+l.z*1.1+ac*9.); c=m==28?mix(vec3(.640,.480,.560),vec3(.850,.700,.735),k):mix(vec3(.425,.470,.300),vec3(.610,.630,.405),k); vec2 g=vec2(u*1.1,v*1.2); vec2 r=fract(g)-.5; float s=h(floor(g)+ac); t=.45*step(.55,s)*risco(abs(length(r+vec2(0.,.25))-.42),.05,px)*step(-.05,r.y)*fino; }
  else if (m==13) { float g=clamp(l.z/max(6.,ex.w),0.,1.); c=mix(vec3(.455,.625,.715),vec3(.840,.925,.945),smoothstep(.0,1.,g*.75+.40*vn(vec2(u*.35,v*.18)+ac*5.))); c=mix(c,vec3(.965,.985,.975),(1.-smoothstep(.0,.7,bd))*.8); t=.24*risco(abs(vn(vec2(u*.5,v*.12)+ac*17.)-.5)*2.4,.03,px)*medio; ace=.35; }
  else if (m==18) { c=vec3(.935,.955,.955); c*=.95+.06*vn(l.xy*.5); c=mix(c,vec3(.72,.83,.89),(1.-smoothstep(.0,1.2,bd))*.25); }
  else if (m==14) { c=mix(vec3(.50,.70,.66),vec3(.72,.92,.84),.5+.5*sin(ac*20.)); ace=1.; }
  else if (m==15) { c=vec3(.930,.890,.800)*(.96+.06*ac); t=.32*risco(abs(fract(u/.5)-.5)*.5,.02,px)*fino; }
#ifdef NOVO
  else if (m==16) c=vec3(.360,.520,.600)*(.95+.1*ac); else if (m==17) c=vec3(.690,.300,.215)*(.95+.1*ac); else if (m==24) c=vec3(.560,.665,.650); else if (m==26) { c=mix(vec3(.93,.55,.22),vec3(.99,.84,.45),clamp(l.z*.2,0.,1.)); if (l.z>5.&&n.z>.08) { float b=vn(vec2(u*1.6,l.z*.7)+ac*7.); c=mix(c,vec3(.89,.46,.17),smoothstep(.38,.80,b)*.55); } ace=1.; }
#else
  else if (m==16) c=vec3(.360,.520,.600)*(.95+.1*ac); else if (m==17) c=vec3(.690,.300,.215)*(.95+.1*ac); else if (m==24) c=vec3(.560,.665,.650); else if (m==26) { c=mix(vec3(.93,.55,.22),vec3(.99,.84,.45),clamp(l.z*.2,0.,1.)); ace=1.; }
#endif
#ifdef NOVO
  else if (m==19) { c=T[clamp(mt.y,0,${TELHAS.length - 1})]*(.93+.12*ac); vec2 g=l.xy/3.2+vec2(ac*5.,ac*3.); g.x+=.5*mod(floor(g.y),2.); vec2 f=fract(g)-.5; float s=h(floor(g)+ac); c*=.86+.26*vn(l.xy*.55+ac*9.); c=mix(c,vec3(.930,.885,.760),(1.-smoothstep(.0,.06+px*.1,length(f*vec2(1.,.9))-.14-.13*s))*step(.52,s)*step(.42,n.z)); c*=.84+.22*smoothstep(-.1,.8,n.z); t=.34*risco(abs(vn(vec2(atan(n.y,n.x)*5.,l.z*.2))-.5)*2.,.04,px)*step(n.z,.62)*medio; }
#else
  else if (m==19) { c=T[clamp(mt.y,0,${TELHAS.length - 1})]*(.93+.12*ac); vec2 g=vec2(atan(l.y,l.x)*2.2+ac*5.,v/3.1); vec2 f=fract(g)-.5; float s=h(floor(g)+ac); c=mix(c,vec3(.930,.885,.760),(1.-smoothstep(.0,.06+px*.1,length(f*vec2(1.,.9))-.14-.13*s))*step(.52,s)*step(.2,n.z)); c*=.90+.16*smoothstep(-.1,.8,n.z); }
#endif
  else if (m==39) { c=vec3(.365,.565,.535)*(.95+.1*ac); vec2 g=l.xy/4.4+vec2(ac*7.,ac*3.); g.x+=.5*mod(floor(g.y),2.); vec2 f=fract(g)-.5; float s=h(floor(g)+ac); c=mix(c,vec3(.640,.770,.690),(1.-smoothstep(.0,.05+px*.1,length(f*vec2(1.,.85))-.16-.14*s))*step(.50,s)*step(.42,n.z)*.85); c*=(.72+.26*smoothstep(-.1,.8,n.z))*(.90+.26*vn(l.xy*.55+ac*9.)); t=.34*risco(abs(vn(vec2(atan(n.y,n.x)*5.,l.z*.2))-.5)*2.,.04,px)*step(n.z,.62)*medio; }
  else if (m==20) { c=vec3(.900,.815,.660)*.86; t=.42*risco(abs(fract(atan(l.y,l.x)*7.)-.5)*.6,.03,px)*fino; }
  else if (m==30) c=vec3(.250,.170,.105);
  else if (m==38) { vec2 w=vec2(l.x*ex.x-l.y*ex.y,l.x*ex.y+l.y*ex.x); if (px<.40) { float r=abs(fract((w.x*.75+w.y*.66)/.82+.22*vn(w*.3))-.5); if (r<.30+.10*vn(l.xy*.7)) discard; } else if (mod(floor(gl_FragCoord.x)+floor(gl_FragCoord.y),2.)<.5) discard; c=vec3(.455,.345,.215); }
  else if (m==36||m==37) { // chão de masmorra: lajotas, com a malha de quadrados do jogo (4 passos); 37 é o clarão de uma tocha
    vec2 g=l.xy/2.+vec2(.5*mod(floor(l.y/2.),2.),0.); float id=h(floor(g)+floor(ac*31.)); c=mix(P[clamp(mt.z,0,${PAREDES.length - 1})],vec3(.60,.55,.47),.55)*(.80+.22*id); c*=.90+.16*vn(l.xy*.35+ac*7.); vec2 f=min(fract(g),1.-fract(g))*2., q=min(fract(l.xy/4.),1.-fract(l.xy/4.))*4.; t=max(.30*risco(min(f.x,f.y),.04,px)*step(.30,id)*fino,.55*risco(min(q.x,q.y),.05,px)*medio); if (mt.z==1) { float e=vn(l.xy*.28+ac*5.), s=vn(l.xy*1.1); c=mix(vec3(.560,.465,.345),vec3(.690,.590,.445),e)*(.90+.18*s); t=max(.45*risco(abs(vn(l.xy*.55+9.)-.5)*3.,.05,px)*step(.55,e)*fino,.34*risco(min(q.x,q.y),.05,px)*medio); }
    if (m==37) { vec2 b=vec2(bo.w,bo.x)-.5; float d=length(b)*2.+.05*sin(atan(b.y,b.x)*7.+ac*9.); if (d>1.) discard; c=mix(c,vec3(.98,.76,.42),(1.-d)*(1.-d)*.75+.10*step(d,.62)); ace=(1.-d)*.55; } }
  else if (m==31||m>32) { // copa: aguada macia, clara do lado da luz e escura embaixo, com risquinhos curvos de folha só na passagem da sombra
    vec2 g=l.xy*vec2(.62,.58)+l.z*vec2(.41,-.47)+ac*19.; float k=vn(g*1.1)*.5+vn(g*2.9)*.5, z=dot(vec3(n.x*ex.x-n.y*ex.y,n.x*ex.y+n.y*ex.x,n.z),vec3(-.50,-.42,.76))+(k-.5)*.55; c=(m==33?vec3(.640,.675,.425):m==34?vec3(.445,.515,.355):m==35?vec3(.880,.690,.700):T[clamp(mt.y,0,${TELHAS.length - 1})]*vec3(1.045,.985,.97))*(.93+.14*ac); vec3 fu=mix(vec3(dot(c,vec3(.4,.5,.1))),c,.86)*vec3(.68,.68,.62); c=mix(fu,c,smoothstep(-.62,.34,z)); c=mix(c,vec3(.955,.925,.730),smoothstep(.55,1.15,z)*.34);
    vec2 q=g*1.9; q.x+=.5*mod(floor(q.y),2.); vec2 f=fract(q)-.5; float id=h(floor(q)+3.), arco=abs(length(f*vec2(1.,1.25)+vec2(0.,.12))-.30)/1.9; t=.50*risco(arco,.022,px*.8)*step(.0,f.y+.06)*step(.62,id)*smoothstep(.62,.25,abs(z+.02))*medio; }
  else if (m==32) { c=vec3(.470,.345,.235)*(.88+.24*ac); t=.42*risco(abs(vn(vec2(u*1.9,v*.45)+ac*13.)-.5)*1.6,.04,px)*fino; }
  else c=vec3(.7);
  if (m==0&&mt.z==8) c=mix(c,vec3(.665,.580,.490),(1.-smoothstep(.12,.50,bd))*.55*medio);
  // luz de noroeste: lado claro quente, lado da sombra em sépia frio, com hachura a pena
  vec3 g=vec3(n.x*ex.x-n.y*ex.y, n.x*ex.y+n.y*ex.x, n.z); float luz=.70+.40*max(0.,dot(g,vec3(-.52,-.44,.73)))+.20*max(0.,dot(g,vec3(-.70,.62,.35)))-.10*max(0.,g.x), som=clamp((.835-luz)*7.,0.,1.);
  if (m==13||m==18||m==25) som*=.45;
  if (m!=4&&m!=14&&m!=26&&m!=30&&m!=31&&m<33) { if (som*fino>.02) { float w=1.0, d=abs(fract((u*.75+v)/w+.25*vn(vec2(u,v)*.5))-.5)*w; t=max(t,.24*som*risco(d,.05,px)*fino*step(.25,vn(vec2(u*.5,v*.5)+ac*3.))); } c*=mix(vec3(1.03,1.,.95),vec3(.96,.92,.93),som); }
  float w=clamp(.10+.05*sin(u*1.7+v+ac*9.),.05,.2)*(m==4||m==2?.5:1.), lon=clamp(1.75-px*.55,.18,1.); if (m!=30&&m!=31&&(m<33||m==36||m==39)) t=max(t,(m==13||m==18?.55:.90)*(1.-.42*smoothstep(.9,2.4,px))*risco(max(0.,bd),w,max(px*1.05,.05))*lon);
  c=mix(c*(m==14||m==26||m==31||m==30||(m>32&&m<36)||m==38?1.05:luz),TINTA,t*.88); if (A.x>0.&&m!=4&&m!=30&&m!=38) c=mix(c,vec3(.965,.962,.940),A.x*smoothstep(.35,.75,n.z)*(.80+.20*vn(l.xy))); { vec3 noite=mix(c,vec3(dot(c,vec3(.32,.55,.13))),.35)*vec3(.40,.43,.50)+vec3(.028,.047,.11); c=mix(c*A.yzw,noite,min(1.,N*1.1)); }
  if (N>0.) { if (m==0||m==3||m==7||m==25||m==9||m==21) c+=vec3(.62,.36,.12)*N*(1.-smoothstep(0.,8.,l.z))*(.35+.65*step(.4,fract(ac*7.3)))*.75*step(.1,hz); if (px>1.1&&(m==0||m==7||m==21)) ace=max(ace,clamp((px-1.1)/1.6,0.,1.)*step(.30,fract(ac*13.7))*.72); c=mix(c,vec3(1.,.80,.42),clamp(ace,0.,1.)*N); }
  o=vec4(mix(c,C,clamp(nev,0.,1.)),1.); }`;
export const DE_KIT = 40;                                 // forma 40 em diante: modelo do kit
// quantos pontos da tela um passo precisa ter para levar o modelo inteiro e para levar o traço miúdo, em cada nível de alívio do site (-1 mais detalhado, 0 automático, 2 mais leve)
const CORTES = { '-1': [1.6, 1.1], 0: [2.4, 1.5], 1: [3.2, 2.2], 2: [5, 3.4] };
// põe primeiro os triângulos com avesso conhecido, todos virados para o mesmo lado, e no fim os que valem dos dois lados: devolve [pontos, quantos são do primeiro tipo]
const AL = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
function ordenar(L, faces) { const n = L.length / 3; if (L.some(v => v[15])) { const A = [], B = []; for (let i = 0; i < n; i++) { const [a, b, c] = L.slice(i * 3, i * 3 + 3); a[15] === 1 ? A.push(a, b, c) : a[15] === 2 ? A.push(a, c, b) : B.push(a, b, c); } return [A.concat(B), A.length]; } if (!faces || faces.length !== Math.ceil(n / 3)) return [L, 0]; const A = [], B = []; for (let i = 0; i < n; i++) { const f = AL.indexOf(faces[i / 3 | 0]) >> i % 3 * 2 & 3, a = L[i * 3], b = L[i * 3 + 1], c = L[i * 3 + 2]; if (f === 1) A.push(a, b, c); else if (f === 2) A.push(a, c, b); else if (f) B.push(a, b, c); } return [A.concat(B), A.length]; }
export function montarKit(gl, novo = false) {
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; }, programa = leve => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS(leve, novo))); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) console.error(gl.getProgramInfoLog(p)); return { p, U: Object.fromEntries(['M', 'E', 'F', 'C', 'A', 'N', 'G'].map(n => [n, gl.getUniformLocation(p, n)])) }; };
  const PINTURA = [programa(false), programa(true)], moldes = new Map();
  // cada ponto entra uma vez só, e os triângulos o apontam: a placa de vídeo faz menos conta
  // cada modelo só é montado quando a primeira cidade que o usa aparece
  const molde = i => { let m = moldes.get(i); if (!m) { const o = MODELOS[i](); m = {}; for (const k of ['perto', 'longe']) { const [L, um] = ordenar(o[k], FACES[i]?.[k === 'perto' ? 0 : 1]), V = new Map(), U = [], I = new Uint16Array(L.length); L.forEach((v, i) => { const c = v.join(); let j = V.get(c); if (j === undefined) { V.set(c, j = U.length); U.push(v); } I[i] = j; }); const b = gl.createBuffer(), ib = gl.createBuffer(); gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, empacotar(U), gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW); m[k] = { b, ib, n: L.length, um }; } moldes.set(i, m); } return m; };
  const vao = (m, buf, desde) => { const v = gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, m.ib); gl.bindBuffer(gl.ARRAY_BUFFER, m.b); for (const [i, n, t, nz, o] of [[0, 4, gl.FLOAT, false, 0], [1, 4, gl.FLOAT, false, 16], [2, 4, gl.UNSIGNED_BYTE, true, 32], [3, 4, gl.BYTE, true, 36]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, nz, passoV, o); gl.vertexAttribDivisor(i, 0); } gl.bindBuffer(gl.ARRAY_BUFFER, buf); for (const [i, n, o] of [[4, 4, 0], [5, 4, 16], [6, 4, 32], [7, 2, 48]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 56, o + desde * 56); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null); return v; };
  return {
    // separa o que é do kit do que continua com as formas antigas: devolve [resto, kit]
    separar(dados, nomes) { const n = dados.length / 14, G = new Map(), R = []; for (let i = 0; i < n; i++) { const f = Math.round(dados[i * 14 + 13]) - DE_KIT; if (f < 0 || !MODELOS[nomes[f]]) R.push(i); else (G.get(f) || G.set(f, []).get(f)).push(i); } const junta = L => { const D = new Float32Array(L.length * 14); L.forEach((i, k) => D.set(dados.subarray(i * 14, i * 14 + 14), k * 14)); return D; }; if (!G.size) return [dados, null];
      // casa repetida vai em lotes por pedaço da cidade: o que está fora da tela não é desenhado, e o que está longe leva o modelo enxuto
      let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (let i = 0; i < n; i++) { const x = dados[i * 14], y = dados[i * 14 + 1]; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
      const buf = gl.createBuffer(), L = []; let k = 0; const ordem = [...G].flatMap(([f, l]) => { const m = molde(nomes[f]), q = l.length > 360 ? 6 : l.length > 120 ? 4 : l.length > 24 ? 3 : l.length > 5 ? 2 : 1, B = new Map(); for (const i of l) { const c = Math.min(q - 1, Math.floor((dados[i * 14] - x0) / (x1 - x0 + 1) * q)) * 8 + Math.min(q - 1, Math.floor((dados[i * 14 + 1] - y0) / (y1 - y0 + 1) * q)); (B.get(c) || B.set(c, []).get(c)).push(i); }
        return [...B.values()].flatMap(l => { const c = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]; for (const i of l) { const r = Math.max(dados[i * 14 + 4], dados[i * 14 + 5]) * .75 + 3, d = dados[i * 14 + 2]; [dados[i * 14], dados[i * 14 + 1]].forEach((v, j) => { c[j * 2] = Math.min(c[j * 2], v - r); c[j * 2 + 1] = Math.max(c[j * 2 + 1], v + r); }); c[4] = Math.min(c[4], d); c[5] = Math.max(c[5], d); } L.push({ n: l.length, k, m, c }); k += l.length; return l; }); }); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, junta(ordem), gl.STATIC_DRAW); for (const e of L) { e.perto = vao(e.m.perto, buf, e.k); e.longe = vao(e.m.longe, buf, e.k); } return [junta(R), { buf, L }]; },
    soltar(o) { if (!o) return; gl.deleteBuffer(o.buf); for (const e of o.L) { gl.deleteVertexArray(e.perto); gl.deleteVertexArray(e.longe); } },
    // px: quantos pontos da tela vale um passo; de longe vão os modelos enxutos
    desenhar(o, M, exagero, metro, wc, { F, nevoa, clima, noite = 0, grossa = 1, px = 9, fundo = 9, alivio = 0 }) { if (!o) return 0; const [meio, fim] = CORTES[alivio] || CORTES[0]; let t = 0; const V = []; for (const e of o.L) { const c = e.c, alto = 90 * metro * grossa; let a = 0, b = 0, d = 0, f = 0, g = 0, w0 = 1e30; for (let i = 0; i < 8; i++) { const x = c[i & 1] * (grossa > 1 ? 1.2 : 1), y = c[2 + (i >> 1 & 1)] * (grossa > 1 ? 1.2 : 1), z = i & 4 ? c[5] * exagero + alto : c[4] * exagero - fundo * 4 * metro, w = M[3] * x + M[7] * y + M[11] * z + M[15], X = M[0] * x + M[4] * y + M[8] * z + M[12], Y = M[1] * x + M[5] * y + M[9] * z + M[13]; if (X < -w) a++; if (X > w) b++; if (Y < -w) d++; if (Y > w) f++; if (w <= 0) g++; w0 = Math.min(w0, w); } if (a === 8 || b === 8 || d === 8 || f === 8 || g === 8) continue;
      const q = w0 <= 0 ? 99 : px * M[15] / w0; V.push([w0, e, q > meio ? 'perto' : 'longe', q > fim ? 0 : 1]); }
      V.sort((a, b) => a[3] - b[3] || a[0] - b[0]);
      // primeiro as faces com avesso, sem desenhar as que estão de costas; depois o resto
      const vira = M[0] * (M[5] * M[11] - M[9] * M[7]) - M[4] * (M[1] * M[11] - M[9] * M[3]) + M[8] * (M[1] * M[7] - M[5] * M[3]) < 0; gl.frontFace(vira ? gl.CCW : gl.CW); gl.cullFace(gl.BACK);
      let usa = -1; for (const volta of [0, 1]) { volta ? gl.disable(gl.CULL_FACE) : gl.enable(gl.CULL_FACE); for (const [, e, k, leve] of V) { const m = e.m[k], de = volta ? m.um : 0, q = volta ? m.n - m.um : m.um; if (!q) continue; if (usa !== leve) { usa = leve; const { p, U } = PINTURA[leve]; gl.useProgram(p); gl.uniform2f(U.F, F[0], F[1]); gl.uniform3f(U.C, ...nevoa); gl.uniform4f(U.A, ...clima); gl.uniform1f(U.N, noite); gl.uniform1f(U.G, grossa); gl.uniformMatrix4fv(U.M, false, M); gl.uniform4f(U.E, exagero, metro, fundo, wc); } gl.bindVertexArray(e[k]); gl.drawElementsInstanced(gl.TRIANGLES, q, gl.UNSIGNED_SHORT, de * 2, e.n); t += q / 3 * e.n; } } gl.frontFace(gl.CCW); gl.bindVertexArray(null); o.t = t; return t; },
  };
}
