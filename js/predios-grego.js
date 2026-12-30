// O jeito grego de construir, para os perfis de estilo 'grego': pedra seca, torre com ameias, casa caiada, terraço, cúpula e torre redonda. Quem usa é predios.js.
// formas: 0 casa de telha, 2 parede em ruína, 3 muralha com ameias, 4 cerca, 5 barraca, 6 casa sobre o portão, 7 torre de guerra, 8 casa de terraço, 9 trave lisa (cruz, mastro), 12 igreja; redondas: 10 torre com ameias, 11 cúpula, 13 coluna, 14 poço ou tambor, 15 cone
// telhas: 0 barro, 1 barro velho, 2 barro claro, 3 laje de pedra, 4 cal, 5 areia, 6 azul, 7 ocre. paredes: 0 pedra dourada, 1 pedra cinza, 2 cal, 3 areia, 4 reboco ocre, 5 mármore, 6 madeira, 7 reboco rosado
export const VS = `#version 300 es
precision highp float; precision highp int;
layout(location=0) in vec4 q; layout(location=1) in vec4 a; layout(location=2) in vec4 b; layout(location=3) in vec4 c; layout(location=4) in vec2 d;
uniform mat4 M; uniform vec4 E; uniform vec2 F;
out vec4 uv; out float nev; out float luz; flat out ivec4 tipo; flat out float ac; out float alto;
const vec3 SOL = vec3(-.52,-.44,.73);
void main(){
  int fo = int(d.y+.5), fc = int(q.w+.5); float w=b.x, p=b.y, hp=b.z, ht=b.w, cu=c.x, z0=d.x, cs=cos(a.w), sn=sin(a.w); bool telha = fc>3 && fc!=20; vec3 v, n;
  float par = fo==7||fo==3||fo==10 ? 1.15 : fo==8 ? .55 : 0.;                                   // o parapeito passa do terraço
  if (fc>=20) {
    float R=.5*w*(fo==11?1.:fo==10?1.-.07*step(.5,q.z):1.), an=q.x, r=R, z; if (q.z<.5) z = z0>0.?z0-.2:z0-E.z; else if (q.z<1.5) z = z0+hp+(fc==20?par:0.); else { float s=(q.z-2.)/5.; if (fo==15) { r=R*1.12*(1.-s); z=z0+hp+ht*s; } else { r=R*(ht>0.?1.07:1.)*cos(s*1.5708); z=z0+hp+ht*sin(s*1.5708); } }
    v = vec3(cos(an)*r, sin(an)*r, z); float s=(q.z-2.)/5.; n = fc==20 ? vec3(cos(an),sin(an),0.) : ht>0. ? normalize(vec3(cos(an)*cos(s*1.5708)*ht, sin(an)*cos(s*1.5708)*ht, sin(s*1.5708)*R+(fo==15?R*.6:0.))) : vec3(0.,0.,1.);
    uv = fc==20 ? vec4(an*R, v.z-z0, 3.1416*R, hp+par) : vec4(an*R, s, R, length(vec2(R,ht)));
  } else {
    float be = fo==0||fo==5||fo==6||fo==12 ? .38 : 0., rx = .5*w*min(cu,1.) + (cu>=1.?be:0.), cai = ht>0. ? be*ht/(.5*p) : 0., af = fo==7 ? .045 : 0.;
    if (telha && (fo==2||fo==9&&false)) { gl_Position=vec4(2.,2.,2.,1.); return; }
    if (q.z<.5) v=vec3(q.x*w,q.y*p, z0>0.?z0-.2:z0-E.z); else if (q.z<1.5) v=vec3(q.x*w*(1.-2.*af),q.y*p*(1.-2.*af),z0+hp+par); else if (q.z<2.5) v=vec3(q.x*(w*(1.-2.*af)+2.*be),q.y*(p*(1.-2.*af)+2.*be),z0+hp-cai); else v=vec3(sign(q.x)*rx,0.,z0+hp+ht);
    n = fc==0?vec3(0.,-1.,0.):fc==1?vec3(1.,0.,0.):fc==2?vec3(0.,1.,0.):fc==3?vec3(-1.,0.,0.):ht<=0.?vec3(0.,0.,1.):fc==4?normalize(vec3(0.,-ht,.5*p)):fc==5?normalize(vec3(0.,ht,.5*p)):fc==6?normalize(vec3(ht,0.,max(.01,.5*w-rx))):normalize(vec3(-ht,0.,max(.01,.5*w-rx)));
    if (!telha) { bool x = fc==0||fc==2; float L = x?w:p; uv=vec4((x?q.x:q.y)*L, v.z-z0, L*.5, hp+par); }
    else if (ht<=0.) uv=vec4(v.x, v.y, .5*w, .5*p);
    else if (fc<6) uv=vec4(v.x, q.z<2.5?0.:1., q.z<2.5?.5*w+be:rx, length(vec2(.5*p+be,ht+cai)));
    else uv=vec4(q.z<2.5?v.y:0., q.z<2.5?0.:1., q.z<2.5?.5*p+be:0., length(vec2(.5*w-rx,ht+cai)));
  }
  gl_Position = M*vec4(a.xy+vec2(v.x*cs-v.y*sn, v.x*sn+v.y*cs), a.z*E.x+v.z*E.y, 1.);
  n = vec3(n.x*cs-n.y*sn, n.x*sn+n.y*cs, n.z); luz = .66 + .42*max(0.,dot(n, SOL));
  tipo = ivec4(telha ? int(c.y+.5) : int(c.z+.5), fo, telha ? (fc>=20?3:ht<=0.?2:1) : 0, fc); ac=c.w; alto=v.z; nev = smoothstep(1.35,F.y,gl_Position.w/E.w)*.62;
}`;
export const FS = `#version 300 es
precision highp float; precision highp int;
in vec4 uv; in float nev; in float luz; flat in ivec4 tipo; flat in float ac; in float alto; uniform vec3 C, A; out vec4 o;
const vec3 T[8] = vec3[8](vec3(.785,.480,.315),vec3(.690,.415,.285),vec3(.835,.600,.420),vec3(.640,.590,.500),vec3(.955,.925,.850),vec3(.850,.735,.545),vec3(.330,.500,.600),vec3(.800,.610,.330));
const vec3 P[8] = vec3[8](vec3(.900,.795,.605),vec3(.785,.725,.610),vec3(1.02,.985,.905),vec3(.845,.715,.510),vec3(.880,.735,.480),vec3(1.01,.965,.865),vec3(.470,.320,.200),vec3(.870,.690,.570));
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float r1(float x){ float i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(h(vec2(i,ac)),h(vec2(i+1.,ac)),f); }
float traco(float d, float l, float px){ return 1.-smoothstep(l, l+px, d); }
void main(){
  int fo=tipo.y, m=tipo.z; float px = max(length(vec2(dFdx(uv.x),dFdy(uv.x))), length(vec2(dFdx(uv.y),dFdy(uv.y)))*(m==1||m==3?uv.w:1.)), lon = clamp(1.6-px*.55,0.,1.), fino=clamp(1.5-px*2.2,0.,1.); vec3 c; float t=0.;
  if (m==1) {                                                                                        // telhado de telha de barro
    c = T[clamp(tipo.x,0,7)]*(.93+.15*ac); if (fo==4) c=P[6]; float lado = uv.z-abs(uv.x), fim = min(uv.y,1.-uv.y)*uv.w;
    if (fo==5) c=mix(c,vec3(.95,.90,.78),step(.5,fract(uv.x/1.5+ac)));
    else if (fo!=4) { float fx=uv.x/.78, k=abs(fract(fx)-.5)*.78, fy=uv.y*uv.w/1.25+h(vec2(floor(fx),ac))*.3; c*=.93+.15*h(vec2(floor(fx),floor(fy))); t=.46*traco(.39-k,.05,px)*clamp(1.5-px*2.2,0.,1.); t=max(t,.26*traco(fract(fy)*1.25,.05,px)*clamp(1.4-px*2.6,0.,1.)); c*=1.+.14*(k/.39-.5)*-fino; }
    t=max(t,.90*traco(min(max(lado,0.),fim),.12,max(px,.05))*lon);
  } else if (m==2) {                                                                                 // terraço
    c = T[clamp(tipo.x,0,7)]*(.95+.09*ac); if (fo==7||fo==3) c=P[clamp(tipo.x,0,7)]*.93; if (fo==4) c=P[6]; if (fo==9) c=P[clamp(tipo.x,0,7)]*(.95+.09*ac); if (fo==12) c=T[3];
    c*=.95+.09*h(floor(uv.xy/1.7)); t=.22*traco(min(fract(uv.x/1.7),fract(uv.y/1.7))*1.7,.05,px)*fino*(fo==8&&tipo.x==4?.3:1.); float b=min(uv.z-abs(uv.x),uv.w-abs(uv.y)); if (fo==8||fo==7) { c*=.80+.20*smoothstep(.1,.9,b); } t=max(t,.8*traco(max(0.,b),.10,max(px,.05))*lon);
  } else if (m==3) {                                                                                 // cúpula, ou o topo da torre redonda
    c = T[clamp(tipo.x,0,7)]*(.95+.09*ac); float N=max(8.,floor(uv.z*4.)), g=uv.x/uv.z*N/6.2832, k=abs(fract(g)-.5); if (fo==10||fo==13||fo==14) { c=P[clamp(tipo.x,0,7)]*.9; }
    else if (tipo.x!=4) { t=.40*traco((.5-k)*6.2832/N*uv.z*max(.05,1.-uv.y),.05,px)*step(uv.y,.9)*fino; t=max(t,.22*traco(fract(uv.y*uv.w/1.1)*1.1,.05,px)*fino); }
    t=max(t,.85*traco(uv.y*uv.w,.12,max(px,.05))*lon);
  } else {
    float H=uv.w, L=uv.z*2., u=uv.x+uv.z, v=uv.y; bool red=tipo.w==20, pedra=tipo.x<2;
    if (fo==2) { float lim=H*(.28+.72*r1(u*.42+ac*9.)); if (v>lim) discard; }
    float am = fo==7 ? 1.7 : fo==3 ? 2.6 : red ? L/max(6.,floor(L/2.4)) : 0.; if ((fo==7||fo==3||fo==10) && v>H-1.15) { float n = fo==7 ? max(3.,floor(L/am))+.5 : L/am; float f=fract(u/L*n+(fo==7?.0:.1)); if (f>.56) { if (px<1.4) discard; } }
    c = P[clamp(tipo.x,0,7)]*(.95+.09*ac);
    if (fo==4) { t=.55*traco(abs(fract(u/1.2)-.5)*1.2,.10,px); c=P[6]; }
    else if (fo==9) { }
    else if (fo==13) { c=P[5]; t=.35*traco(abs(fract(u/(L/12.))-.5)*L/12.,.06,px)*fino; if (v>H-.9) c*=1.04; t=max(t,.6*traco(abs(v-H+.9),.06,px)); }
    else {
      if (pedra||tipo.x==5) {                                                                        // pedra seca: fiadas tortas, uma pedra de cada cor, cunhais grandes
        float al=tipo.x==5?.95:.52, y=v+.10*sin(u*1.7+ac*20.), j=floor(y/al), lg=tipo.x==5?1.9:.75+.55*h(vec2(j,ac*7.)), i=floor(u/lg+h(vec2(j,3.))), g=h(vec2(i,j+ac*31.)); vec2 f=vec2(fract(u/lg+h(vec2(j,3.)))*lg, fract(y/al)*al);
        c*=mix(1.,.84+.30*g,clamp(1.6-px*1.6,.12,1.)); c=mix(c,c*vec3(.93,.96,1.05),step(.72,h(vec2(j,i)))*.8); t=.42*traco(min(min(f.x,lg-f.x),min(f.y,al-f.y)),.035,px)*clamp(1.35-px*2.6,0.,1.);
        if (!red) { float q=min(u,L-u), z=floor(v/.75), lq=mod(z,2.)<.5?.95:.55; if (q<lq) { c=P[tipo.x]*(1.07+.05*h(vec2(z,ac))); t=.40*traco(min(abs(q-lq),fract(v/.75)*.75),.04,px)*clamp(1.35-px*2.4,0.,1.); } }
      } else { float s=r1(u*.5+v*.23); c*=.97+.05*s; if (tipo.x!=2) c*=.96+.06*h(floor(vec2(u/2.2,v/1.7))+ac); if (tipo.x==2) c=mix(c,vec3(.80,.76,.70),.22*smoothstep(1.1,.0,v)); }
      if (fo==12) { float q=fract(v/2.1)*2.1; if (q<.22) c=mix(c,vec3(.74,.38,.25),.75*step(.25,fract(u/.5))); }                       // fiadas de tijolo das igrejas
      float ps = fo==7||fo==10 ? 3.3 : fo==12 ? 5.6 : 3.0, cw = fo==7 ? max(2.2,L/max(1.,floor(L/2.7))) : fo==12 ? L/max(1.,floor(L/2.6)) : fo==10||fo==11 ? L/max(6.,floor(L/(fo==11?1.5:4.5))) : L/max(1.,floor(L/2.5)), n=floor(u/cw), k=(fract(u/cw)-.5)*cw, s=floor(v/ps), y=v-s*ps, z=h(vec2(n+s*7.,ac*17.+float(tipo.w)));
      float topo = fo==7||fo==3||fo==10 ? H-1.15 : fo==8 ? H-.55 : H; bool sem = fo==3||fo==2||fo==14; vec3 fur=vec3(.20,.13,.09), mad = tipo.x==2 ? vec3(.24,.42,.56) : tipo.x==3 ? vec3(.36,.24,.15) : ac<.33 ? vec3(.30,.40,.40) : ac<.66 ? vec3(.42,.25,.15) : vec3(.36,.38,.26); float lj=clamp(1.7-px,0.,1.);
      float jw = fo==7||fo==10 ? .27 : fo==12 ? .42 : fo==11 ? .30 : .42, j0 = fo==12 ? 1.5 : fo==11 ? .5 : fo==7 ? 1.75 : 1.15, j1 = fo==12 ? min(4.2,topo-.9) : fo==11 ? topo-.5 : fo==7 ? 2.55 : 2.35; bool tem = !sem && (fo==11 || (fo==7 ? z>.42 && (s>0.||false) : fo==10 ? z>.6 : fo==12 ? true : z>.30)) && s*ps+j1<topo-.15;
      if (tem) { float dy = fo==12||fo==11||tipo.x==3 ? sqrt(max(0.,jw*jw-k*k)) - jw : 0., d = max(abs(k)-jw, max(j0-y, y-(j1+dy))); c=mix(c,fur,lj*step(d,0.)); if (fo!=7&&fo!=11&&fo!=12&&fo!=10&&z>.62) { float b=max(abs(abs(k)-jw*1.55)-jw*.42,max(j0-y,y-j1)); c=mix(c,mad,lj*step(b,0.)); t=max(t,.5*traco(abs(b),.03,px)*fino); } t=max(t,.62*traco(abs(d),.05,px)*clamp(1.5-px*1.8,0.,1.)); if (fo==7||fo==0) c=mix(c,P[tipo.x]*1.14,lj*step(abs(y-j1-.16),.14)*step(abs(k),jw+.3)); }
      float dn=floor(L/cw*.5+ac*.9-.45); if (!sem&&fo!=11&&s<1.&&alto<3.2&&(tipo.w==0||tipo.w==2&&ac>.5||tipo.w==20)&&(n==dn)&&(!red||n==1.)) { float dw = fo==12 ? .85 : .55, dh = fo==12 ? 3. : 2.15, dy = fo==12||tipo.x==3||fo==7 ? sqrt(max(0.,dw*dw-k*k))-dw : 0., d=max(abs(k)-dw,y-(dh+dy)); if (d<.35&&y<dh+.6) { c=mix(c,P[clamp(tipo.x,0,7)]*(pedra?1.12:1.02),lj*step(d,.30)); c=mix(c,mad,lj*step(d,0.)); t=max(t*step(0.,d),.7*traco(abs(d),.05,px)*clamp(1.5-px*1.8,0.,1.)); t=max(t,.4*traco(abs(k),.03,px)*step(d,-.02)*fino); } }
      if (fo==7) { float q=fract(v/6.6)*6.6; if (v>3.) t=max(t,.45*traco(abs(q-3.3),.05,px)*fino); }
      if (fo==8||fo==7||fo==10) t=max(t,.42*traco(abs(v-topo),.05,px)*clamp(1.5-px*1.6,0.,1.));
    }
    if (!red) t=max(t,.85*traco(min(min(u,L-u),max(0.,H-v)),.09,max(px,.05))*lon); else t=max(t,.7*traco(max(0.,H-v),.09,max(px,.05))*lon); c*=.84+.16*smoothstep(0.,2.2,v);
  }
  c*=mix(vec3(1.02,.97,.88),vec3(1.),smoothstep(.66,.95,luz)); c=mix(min(c*luz,vec3(1.)),vec3(.17,.10,.05),t*.9); o=vec4(mix(c*A,C,clamp(nev,0.,1.)),1.);
}`;
// a segunda forma, redonda: [ângulo, 0, nível (0 chão, 1 alto da parede, 2 a 7 anéis da cúpula), face (20 parede, 21 cobertura)]
export const LADOS = 16;
export const redonda = () => { const O = [], T = Math.PI * 2 / LADOS, q = (i, a, b, f) => { const p = [[i * T, a], [(i + 1) * T, a], [(i + 1) * T, b], [i * T, b]]; for (const k of [0, 1, 2, 0, 2, 3]) O.push(p[k][0], 0, p[k][1], f); }; for (let i = 0; i < LADOS; i++) { q(i, 0, 1, 20); for (let n = 2; n < 7; n++) q(i, n, n + 1, 21); } return new Float32Array(O); };
export const NR = LADOS * 36;
export const ehRedonda = f => f === 10 || f === 11 || f === 13 || f === 14 || f === 15;
