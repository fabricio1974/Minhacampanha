// Construções em 3D de verdade, presas ao terreno por posição e tamanho em metros. Duas formas só, repetidas pela placa de vídeo:
// a caixa com telhado (casas, muralhas, monólitos) e o torno (torres redondas, cúpulas, tendas, cogumelos, cristais).
const CAB = `#version 300 es
precision highp float; precision highp int;
`, CORES = `
const vec3 T[24] = vec3[24](vec3(.735,.590,.375),vec3(.455,.482,.508),vec3(.700,.420,.265),vec3(.575,.420,.290),vec3(.325,.360,.415),vec3(.720,.285,.185),vec3(.270,.450,.480),vec3(.785,.625,.260),
 vec3(.400,.460,.560),vec3(.800,.495,.330),vec3(.915,.955,.970),vec3(.350,.600,.615),vec3(.545,.455,.715),vec3(.800,.560,.740),vec3(.800,.320,.215),vec3(.420,.585,.645),vec3(.870,.690,.285),vec3(.400,.360,.330),vec3(.885,.775,.570),vec3(.500,.450,.320),vec3(.470,.620,.580),vec3(.835,.690,.480),vec3(.700,.395,.265),vec3(.830,.585,.320));
const vec3 P[14] = vec3[14](vec3(.930,.872,.745),vec3(.660,.500,.345),vec3(.690,.640,.550),vec3(.640,.620,.555),vec3(.660,.235,.160),vec3(.965,.945,.885),vec3(.765,.735,.665),vec3(.905,.785,.580),vec3(.520,.470,.430),vec3(.875,.940,.960),vec3(.965,.920,.800),vec3(.625,.450,.300),vec3(.950,.900,.885),vec3(.665,.625,.545));
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float traco(float d, float l, float px){ return 1.-smoothstep(l, l+px, d); }
`;
const VS = CAB + `
layout(location=0) in vec4 q; layout(location=1) in vec4 a; layout(location=2) in vec4 b; layout(location=3) in vec4 c; layout(location=4) in vec2 d;
uniform float G;                                                      // G: o quanto a obra engrossa para não sumir de longe
uniform mat4 M; uniform vec4 E; uniform vec2 F;           // E: exagero do relevo, metros por passo na vertical, afundamento, distância do centro
out vec4 uv; out float nev; out float luz; flat out ivec3 tipo; flat out float ac; out float alto;
void main(){
  int fo = int(d.y+.5), fc = int(q.w+.5); float w=b.x, p=b.y, hp=b.z, ht=b.w, cu=c.x, z0=fo==7||fo==11?0.:d.x; bool telha = fc>3;
  float be = (fo==0||fo==5||fo==6) ? (fo==5?.35:.75) : 0., rx = .5*w*min(cu,1.) + (cu>=1.?be:0.), cai = ht>0. ? be*ht/(.5*p)*.55 : 0.;
  if (telha && fo==2) { gl_Position=vec4(2.,2.,2.,1.); return; }
  vec3 v; float fino = fo==1 ? .70+.16*c.w : fo==9 ? .90 : 1., baixo = 0.;
  if (q.z<.5) { v=vec3(q.x*w,q.y*p, z0>0.?z0-.2:z0-E.z); if (fo==7||fo==11) { v.z=0.; baixo=d.x; } } else if (q.z<1.5) v=vec3(q.x*w*fino,q.y*p*fino,z0+hp); else if (q.z<2.5) v=vec3(q.x*(w+2.*be)*fino,q.y*(p+2.*be)*fino,z0+hp-cai); else v=vec3(sign(q.x)*rx*fino,0.,z0+hp+ht);
  if (fo==7 && q.z>.5) v.z=hp+ht*0.; if (fo==1) { v.x += (c.w-.5)*.16*max(0.,v.z); v.y += (fract(c.w*7.)-.5)*.12*max(0.,v.z); }
  v.y*=G; if (fo!=11) v.x*=G; float cs=cos(a.w), sn=sin(a.w); vec2 r=vec2(v.x*cs-v.y*sn, v.x*sn+v.y*cs);
  gl_Position = M*vec4(a.xy+r, (a.z-baixo)*E.x+v.z*E.y, 1.);
  vec3 n = fc==0?vec3(0.,-1.,0.):fc==1?vec3(1.,0.,0.):fc==2?vec3(0.,1.,0.):fc==3?vec3(-1.,0.,0.):fc==4?normalize(vec3(0.,-ht,.5*p)):fc==5?normalize(vec3(0.,ht,.5*p)):fc==6?normalize(vec3(ht,0.,max(.01,.5*w-rx))):normalize(vec3(-ht,0.,max(.01,.5*w-rx)));
  n = vec3(n.x*cs-n.y*sn, n.x*sn+n.y*cs, n.z); luz = .60 + .50*max(0.,dot(n, vec3(-.52,-.44,.73)));
  float alt = fo==7||fo==11 ? hp + d.x*E.x/E.y : hp;
  if (!telha) { bool x = fc==0||fc==2; float L = x?w:p; uv=vec4((x?q.x:q.y)*L, fo==7||fo==11 ? (q.z<.5?0.:alt) : v.z-z0, L*.5, alt); }
  else if (fc<6) uv=vec4(v.x, q.z<2.5?0.:1., q.z<2.5?.5*w*fino+be:rx*fino, length(vec2(.5*p+be,ht+cai)));
  else uv=vec4(q.z<2.5?v.y:0., q.z<2.5?0.:1., q.z<2.5?.5*p+be:0., length(vec2(.5*w-rx,ht+cai)));
  tipo = ivec3(telha ? int(c.y+.5) : int(c.z+.5), fo, telha?1:0); ac=c.w; alto=v.z; nev = smoothstep(1.35,F.y,gl_Position.w/E.w)*.62;
}`, FS = CAB + `
in vec4 uv; in float nev; in float luz; flat in ivec3 tipo; flat in float ac; in float alto; uniform vec3 C; uniform vec4 A; uniform float N; out vec4 o;` + CORES + `
float r1(float x){ float i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(h(vec2(i,ac)),h(vec2(i+1.,ac)),f); }
void main(){
  float px = max(length(vec2(dFdx(uv.x),dFdy(uv.x))), length(vec2(dFdx(uv.y),dFdy(uv.y)))*(tipo.z==1?uv.w:1.)), lon = clamp(1.6-px*.55,0.,1.); vec3 c; float t=0., ace=0.; int fo=tipo.y;
  bool chato = fo==1||fo==3||fo==4||fo==7||fo==8||fo==9||fo==11;
  if (tipo.z==1) {
    c = T[clamp(tipo.x,0,23)]*(.93+.16*ac); if (fo==1) c=vec3(.50,.485,.44)*(.86+.2*h(floor(uv.xy*vec2(.4,9.)))); if (fo==3||fo==7||fo==11) c=vec3(.70,.655,.56); if (fo==3||fo==11) c=mix(c,T[clamp(tipo.x,0,23)],.55); if (fo==4) c=vec3(.52,.36,.23);
    float lado = uv.z-abs(uv.x), fim = min(uv.y,1.-uv.y)*uv.w;
    if (!chato) { float fx=uv.x/1.15, k=abs(fract(fx)-.5)*1.15, z=h(vec2(floor(fx),ac)); t=.42*traco(.575-k,.07,px)*step(z*.55,1.-uv.y*.35)*clamp(1.5-px*2.4,0.,1.); float fy=uv.y*uv.w/2.6; t=max(t,.20*traco(abs(fract(fy)-.5)*2.6,.05,px)*clamp(1.4-px*2.4,0.,1.)); if (fo==5) c=mix(c,vec3(.93,.87,.74),step(.5,fract(uv.x/1.6+ac))); }
    if (fo==8) { float b=min(lado,uv.y*uv.w); c*=mix(.80,1.06,step(b,.75)); t=max(t,.5*traco(abs(b-.75),.06,px)); fim=uv.y*uv.w; }
    if (chato) fim = uv.y*uv.w;
    if (A.x>0.) c=mix(c,vec3(.97,.965,.945),A.x*smoothstep(.0,.35,luz-.62)*(.75+.25*h(floor(uv.xy*vec2(.7,5.)))));
    t=max(t,.92*traco(min(max(lado,0.),fim),.13,max(px,.05))*lon);
  } else {
    float H=uv.w, L=uv.z*2., u=uv.x+uv.z; if (fo==2) { float lim=H*(.30+.70*r1(u*.42+ac*9.)); if (uv.y>lim) discard; }
    if (fo==1) { if (uv.y>H-3.5*r1(u*.33+ac*7.)*r1(u*.11+3.)) discard; } if ((fo==3||fo==11) && uv.y>H-1.5 && fract(u/2.6)>.58 && px<1.3) discard;
    c = P[clamp(tipo.x,0,13)]*(.95+.09*ac); bool pedra = tipo.x==2||tipo.x==6||tipo.x==8||tipo.x==13||fo==3||fo==7||fo==11;
    if (fo==1) { // monólito: pedra escura e gasta, com faixas de sinais que ninguém sabe ler
      c=vec3(.47,.455,.415)*(.86+.24*ac); c*=.88+.20*h(floor(vec2(u/7.+uv.y*.03,uv.y/5.))+ac); float ve=abs(u-L*.5-1.6*sin(uv.y*.21+ac*30.)-L*.22*(ac-.5)); t=.45*traco(ve,.14,px)*step(.35,ac);
      vec2 g=vec2((u-L*.5)/2.2+.5,uv.y/3.); vec2 f=fract(g)-.5; float s=h(floor(g)+ac*31.), m=step(abs(g.x-.5),.5)*step(H*.22,uv.y)*step(uv.y,H*.74); float l=length(f), r=s<.3?abs(l-.27)*3.4:s<.55?min(abs(l-.36)*3.4+step(0.,f.y)*9.,max(0.,l-.06)*4.):s<.8?min(abs(l-.33)*3.4,max(0.,l-.07)*4.):9.;
      t=max(t,.62*m*(1.-smoothstep(.10,.10+px*.7,r*.5))*clamp(1.5-px*.8,0.,1.)); c=mix(c,vec3(.42,.47,.26),smoothstep(.55,.85,r1(u*.3+uv.y*.13+5.)+.25*(1.-smoothstep(0.,H*.35,uv.y)))*.7); }
    else if (fo==4) { t=.55*traco(abs(fract(u/1.2)-.5)*1.2,.10,px); c=vec3(.56,.39,.25); }
    else if (pedra) { float e=fo==7||fo==11||tipo.x==13?2.1:1.; vec2 g=vec2(u/(2.4*e)+.5*mod(floor(uv.y/(1.3*e)),2.),uv.y/(1.3*e)); c*=.90+.16*h(floor(g)); t=.30*traco(min(abs(fract(g.x)-.0)*2.4*e,abs(fract(g.y))*1.3*e),.06,px)*clamp(1.4-px*2./e,0.,1.);
      if (fo==0&&H>2.2) { float k=fract(u/3.2), n=floor(u/3.2); if (N>0.) ace=step(.38,k)*step(k,.60)*step(1.5,uv.y)*step(uv.y,min(H-.6,2.8))*step(.45,h(vec2(n,ac*17.)))*clamp(2.2-px,0.,1.); c=mix(c,vec3(.24,.17,.12),step(.36,k)*step(k,.62)*step(1.4,uv.y)*step(uv.y,min(H-.6,2.9))*step(.35,h(vec2(n,ac*17.)))*.85*clamp(1.6-px,0.,1.)); } if (fo==9) { t=max(t,.8*traco(abs(uv.y-(H-.9)),.12,px)*clamp(1.5-px,0.,1.)); c=mix(c,vec3(.83,.65,.27),step(H-.9,uv.y)*.85); float k=fract(u/4.); c=mix(c,vec3(.20,.15,.11),step(.40,k)*step(k,.60)*step(1.2,uv.y)*step(uv.y,2.8)*.8*clamp(1.6-px,0.,1.)); } if (fo==7) c*=.92+.10*smoothstep(H-1.6,H-1.4,uv.y); }
    else if (tipo.x==9) { vec2 g=vec2(u/2.8+.5*mod(floor(uv.y/1.7),2.),uv.y/1.7); c*=.95+.08*h(floor(g)); t=.22*traco(min(abs(fract(g.x))*2.8,abs(fract(g.y))*1.7),.05,px)*clamp(1.4-px*2.,0.,1.); }
    else if (tipo.x==5) { float k=abs(fract(u/2.1)-.5)*2.1; t=.42*traco(abs(k-.55),.07,px)*step(.8,uv.y)*step(uv.y,H-.8)*clamp(1.4-px*1.8,0.,1.); c=mix(c,vec3(.55,.48,.42),step(k,.42)*step(.8,uv.y)*step(uv.y,H-.8)*.5*clamp(1.6-px,0.,1.)); t=max(t,.4*traco(min(abs(uv.y-.8),abs(uv.y-H+.8)),.07,px)*clamp(1.5-px,0.,1.)); }
    else if (tipo.x==11) { t=.40*traco(abs(fract(uv.y/.95)-.5)*.95,.06,px)*clamp(1.4-px*2.,0.,1.); float k=fract(u/3.4); c=mix(c,vec3(.22,.15,.10),step(.38,k)*step(k,.62)*step(uv.y,2.2)*step(.55,h(vec2(floor(u/3.4),ac*17.)))*.9*clamp(1.6-px,0.,1.)); }
    else { float k=fract(u/2.5), n=floor(u/2.5), v=uv.y; if (tipo.x==0||tipo.x==4) t=.62*max(traco(min(k,1.-k)*2.5,.10,px),traco(min(abs(v-1.0),abs(v-(H-.3))),.10,px))*clamp(1.5-px*2.,0.,1.); else if (tipo.x<4) t=.30*traco(abs(fract(v/.9)-.5)*.9,.04,px)*clamp(1.4-px*2.4,0.,1.);
      float z=h(vec2(n,ac*17.)), jan=step(.28,k)*step(k,.72)*step(1.35,v)*step(v,min(H-.7,2.75)); if (z>.42) c=mix(c,vec3(.24,.17,.12),jan*.85*clamp(1.6-px,.0,1.)); if (z>.42 && N>0.) ace=jan*step(.40,h(vec2(n*3.1+2.,ac*7.)))*clamp(2.2-px,0.,1.); if (z<.16) c=mix(c,vec3(.33,.21,.13),step(.18,k)*step(k,.82)*step(v,2.6)*clamp(1.6-px,0.,1.)); if (alto<.0) c*=.8; }
    t=max(t,.85*traco(min(min(u,L-u),max(0.,H-uv.y)),.10,max(px,.05))*lon); c*=.86+.14*smoothstep(0.,2.4,uv.y);
  }
  c=mix(c*luz,vec3(.17,.10,.05),t*.9); c*=A.yzw; if (N>0. && tipo.z==0 && fo!=1 && fo!=3 && fo!=7 && fo!=11) ace=max(ace, clamp((px-.9)/1.6,0.,1.)*step(.42,fract(ac*13.7))*.62*smoothstep(uv.w*.05,uv.w*.4,uv.y)); c=mix(c,vec3(1.,.80,.42),ace*N); o=vec4(mix(c,C,clamp(nev,0.,1.)),1.);
}`;
/* torno: q = (cosseno, seno, anel 0 a 5, volta 0 a 12). Cada perfil diz raio e altura dos seis anéis */
const VT = CAB + `
layout(location=0) in vec4 q; layout(location=1) in vec4 a; layout(location=2) in vec4 b; layout(location=3) in vec4 c; layout(location=4) in vec2 d;
uniform mat4 M; uniform vec4 E; uniform vec2 F; uniform vec3 O; uniform float G;
out vec4 uv; out float nev; out float luz; out float aro; flat out ivec3 tipo; flat out float ac;
vec2 anel(int p, int i, float hc, float ht){
  if (p==1) return i==0?vec2(1.,0.):i==1?vec2(1.,hc):i==2?vec2(1.05,hc):i==3?vec2(.86,hc+.56*ht):i==4?vec2(.48,hc+.90*ht):vec2(0.,hc+ht);
  if (p==3) return i==0?vec2(1.,0.):i==1?vec2(.72,ht*.22):i==2?vec2(.46,ht*.46):i==3?vec2(.24,ht*.70):i==4?vec2(.10,ht*.90):vec2(0.,ht);
  if (p==4) return i==0?vec2(.46,0.):i==1?vec2(.33,hc):i==2?vec2(1.,hc-.10*ht):i==3?vec2(.95,hc+.36*ht):i==4?vec2(.62,hc+.80*ht):vec2(0.,hc+ht);
  if (p==5) return i==0?vec2(1.,0.):i==1?vec2(.74,hc):i==2?vec2(1.34,hc-.04*ht):i==3?vec2(.58,hc+.34*ht):i==4?vec2(.22,hc+.70*ht):vec2(0.,hc+ht);
  if (p==6) return i==0?vec2(.72,0.):i==1?vec2(.88,ht*.35):i==2?vec2(1.,ht*.68):i==3?vec2(.66,ht*.80):i==4?vec2(.32,ht*.91):vec2(0.,ht);
  if (p==7) return i==0?vec2(1.,0.):i==1?vec2(.96,hc):i==2?vec2(1.14,hc+ht*.3):i==3?vec2(1.14,hc+ht):i==4?vec2(.94,hc+ht):vec2(0.,hc+ht*.82);
  return i==0?vec2(1.,0.):i==1?vec2(.95,hc):i==2?vec2(1.26,hc-.05*ht):i==3?vec2(.80,hc+.36*ht):i==4?vec2(.38,hc+.70*ht):vec2(0.,hc+ht); }
void main(){
  int p = int(c.x+.5), i = int(q.z+.5); float hc=b.y, ht=b.z, z0=b.w; vec2 cs=q.xy; float vo=q.w; if (p==6) { float k=floor(vo/2.+.01)*2.; vo=k; float an=k*.5235988+c.w*3.; cs=vec2(cos(an),sin(an)); }
  vec2 r = anel(p,i,hc,ht), r0 = anel(p,max(i-1,0),hc,ht), r2 = anel(p,min(i+1,5),hc,ht); int banda = int(d.y+.5); // banda não usada: a face vem de q
  float cosa=cos(a.w), sina=sin(a.w); vec2 xy=cs*r.x*b.x*G; xy.y*=d.x; xy=vec2(xy.x*cosa-xy.y*sina, xy.x*sina+xy.y*cosa); float z = r.y+z0; if (i==0) z = z0>0. ? z0-.2 : z0-E.z;
  gl_Position = M*vec4(a.xy+xy, a.z*E.x+z*E.y, 1.);
  vec2 tg = i>=2 ? (i==2 ? r2-r : i==5 ? r-r0 : r2-r0) : r2*0.+vec2(0.,1.); vec2 nn = normalize(vec2(tg.y, -tg.x*b.x)+1e-5); vec2 dir=vec2(cs.x*cosa-cs.y*sina, cs.x*sina+cs.y*cosa); vec3 n=normalize(vec3(dir*abs(nn.x), max(nn.y,0.)));
  luz = .60+.50*max(0.,dot(n,vec3(-.52,-.44,.73))); aro = abs(dot(n,O)); tipo=ivec3(p, int(c.y+.5), int(c.z+.5)); ac=c.w; uv=vec4(q.w*.5235988*b.x, z-z0, hc, float(i)); nev=smoothstep(1.35,F.y,gl_Position.w/E.w)*.62;
}`, FT = CAB + `
in vec4 uv; in float nev; in float luz; in float aro; flat in ivec3 tipo; flat in float ac; uniform vec3 C; uniform vec4 A; out vec4 o;` + CORES + `
void main(){ float px=max(length(vec2(dFdx(uv.x),dFdy(uv.x))),length(vec2(dFdx(uv.y),dFdy(uv.y)))), t=0.; vec3 c; bool topo = uv.w>1.5 || tipo.x==3 || tipo.x==6; float u=uv.x, v=uv.y;
  if (topo) { c=T[clamp(tipo.y,0,23)]*(.94+.14*ac);
    if (tipo.x==0||tipo.x==5) t=.30*traco(abs(fract(v/1.5)-.5)*1.5,.05,px)*clamp(1.4-px*2.,0.,1.);
    if (tipo.x==3) { t=.34*traco(abs(fract(u/2.6)-.5)*2.6*(1.-v*.02),.07,px)*clamp(1.5-px*1.4,0.,1.); c=mix(c,vec3(.55,.24,.16),step(abs(v-1.9),.32)*.8); c=mix(c,vec3(.20,.13,.09),step(abs(u-2.2),.9-v*.22)*step(v,3.6)*.9); }
    if (tipo.x==4) { vec2 g=vec2(u/3.1,v/2.0)+ac; vec2 f=fract(g)-.5; float s=h(floor(g)); c=mix(c,vec3(.98,.94,.84),step(length(f*vec2(1.,.8)),.17+.10*s)*step(.45,s)); }
    if (tipo.x==6) { c=mix(c,vec3(1.),.35*step(.62,luz)+.12*h(vec2(floor(u/1.4),ac))); t=.30*traco(abs(fract(u/3.6)-.5)*3.6,.06,px)*clamp(1.5-px,0.,1.); }
    if (tipo.x==1&&tipo.y==10) { float g=fract(v/1.5); t=.24*traco(min(g,1.-g)*1.5,.05,px)*clamp(1.4-px*2.,0.,1.); }
    if (A.x>0.&&tipo.x!=6) c=mix(c,vec3(.97,.965,.945),A.x*smoothstep(.0,.30,luz-.66)); }
  else { c=P[clamp(tipo.z,0,13)]*(.95+.09*ac); if (tipo.z==2||tipo.z==6||tipo.z==8||tipo.z==13||tipo.z==9) { vec2 g=vec2(u/2.1+.5*mod(floor(v/1.25),2.),v/1.25); c*=.91+.14*h(floor(g)); t=.26*traco(min(abs(fract(g.x))*2.1,abs(fract(g.y))*1.25),.05,px)*clamp(1.4-px*2.,0.,1.); } else if (tipo.z==11) t=.35*traco(abs(fract(v/.95)-.5)*.95,.06,px)*clamp(1.4-px*2.,0.,1.);
    float k=fract(u/3.1), n=floor(u/3.1), al=mod(v,4.2); if (h(vec2(n,floor(v/4.2)+ac*9.))>.45) c=mix(c,vec3(.24,.17,.13),step(.38,k)*step(k,.64)*step(1.5,al)*step(al,3.0)*step(v,uv.z-.5)*.85*clamp(1.6-px,0.,1.)); if (abs(u-1.6)<.85&&v<2.3) c=mix(c,vec3(.28,.18,.12),.9*clamp(1.6-px,0.,1.)); c*=.86+.14*smoothstep(0.,2.4,v); }
  float bo=abs(uv.w-1.5); t=max(t,.75*(1.-smoothstep(.10,.34,aro))*clamp(1.7-px*.5,.25,1.)); c=mix(c*luz,vec3(.17,.10,.05),t*.88); c*=A.yzw; o=vec4(mix(c,C,clamp(nev,0.,1.)),1.); }`;
/* a caixa: [lado x, lado y, nível (0 chão, 1 alto da parede, 2 beiral, 3 cumeeira), face] */
const caixa = () => { const O = [], quad = (a, b, c, d, f) => { for (const v of [a, b, c, a, c, d]) O.push(...v, f); }, A = [-.5, -.5], B = [.5, -.5], C = [.5, .5], D = [-.5, .5]; for (const [p, q, f] of [[A, B, 0], [B, C, 1], [C, D, 2], [D, A, 3]]) quad([...p, 0], [...q, 0], [...q, 1], [...p, 1], f); quad([...A, 2], [...B, 2], [.5, 0, 3], [-.5, 0, 3], 4); quad([...C, 2], [...D, 2], [-.5, 0, 3], [.5, 0, 3], 5); for (const v of [[...B, 2], [...C, 2], [.5, 0, 3]]) O.push(...v, 6); for (const v of [[...D, 2], [...A, 2], [-.5, 0, 3]]) O.push(...v, 7); return new Float32Array(O); };
const torno = () => { const O = [], N = 12, p = (i, a) => [Math.cos(a / N * 6.2831853), Math.sin(a / N * 6.2831853), i, a]; for (let i = 0; i < 5; i++) for (let a = 0; a < N; a++) for (const v of [p(i, a), p(i, a + 1), p(i + 1, a + 1), p(i, a), p(i + 1, a + 1), p(i + 1, a)]) O.push(...v); return new Float32Array(O); };
export function montarPredios(gl) {
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; }, ligar = (v, f) => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, v)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, f)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) console.error(gl.getProgramInfoLog(p)); return p; };
  const molde = dados => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, dados, gl.STATIC_DRAW); return { b, n: dados.length / 4 }; }, tipos = [[VS, FS, caixa()], [VT, FT, torno()]].map(([v, f, d]) => { const p = ligar(v, f); return { p, m: molde(d), U: Object.fromEntries(['M', 'E', 'F', 'C', 'A', 'O', 'N', 'G'].map(n => [n, gl.getUniformLocation(p, n)])) }; }); let F = [0, 1], clima = [0, 1, 1, 1], nevoa = [.855, .765, .585], escuro = 0;
  const parte = (t, dados) => { if (!dados?.length) return null; const vao = gl.createVertexArray(), buf = gl.createBuffer(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, tipos[t].m.b); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, dados, gl.STATIC_DRAW); for (const [i, n, o] of [[1, 4, 0], [2, 4, 16], [3, 4, 32], [4, 2, 48]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 56, o); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null); return { vao, buf, n: dados.length / 14, t }; };
  return {
    novo(v, r) { const L = [parte(0, v), parte(1, r)].filter(Boolean); return { L, n: L.reduce((s, p) => s + p.n, 0) }; },
    soltar(o) { for (const p of o?.L || []) { gl.deleteBuffer(p.buf); gl.deleteVertexArray(p.vao); } },
    // neve: quanta neve há nos telhados; tom: a cor da luz da hora e da estação
    ambiente(neve, tom, nev, noite = 0) { clima = [neve, ...tom]; nevoa = nev; escuro = noite; },
    comecar(perto, longe) { F = [perto, longe]; gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); },
    desenhar(o, M, exagero, metro, wc, olho, grossa = 1) { for (const p of o.L) { const { p: prog, U, m } = tipos[p.t]; gl.useProgram(prog); gl.uniform2f(U.F, F[0], F[1]); gl.uniform3f(U.C, ...nevoa); gl.uniform4f(U.A, ...clima); gl.uniform1f(U.G, grossa); if (U.N) gl.uniform1f(U.N, escuro); if (U.O) gl.uniform3f(U.O, ...olho); gl.uniformMatrix4fv(U.M, false, M); gl.uniform4f(U.E, exagero, metro, 9, wc); gl.bindVertexArray(p.vao); gl.drawArraysInstanced(gl.TRIANGLES, 0, m.n, p.n); } gl.bindVertexArray(null); },
  };
}
