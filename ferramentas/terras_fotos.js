const {chromium}=require('/home/claude/.npm-global/lib/node_modules/playwright');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:640,height:480},deviceScaleFactor:1});await p.goto('http://localhost:8123/minhacampanha/index.html');await p.waitForFunction(()=>window.campanha&&campanha.mapa.loaded(),null,{timeout:60000});
await p.addStyleTag({content:'body>*:not(#mapa){display:none!important}#mapa .maplibregl-canvas-container>*:not(canvas),.nm,.marco{display:none!important}'});
const C={arrozal:[137.33,36.2],roca:[139.5,35.93],cha:[138.62,35.25],pomar:[139.12,36.22],pasto:[141.12,39.83],bosque:[139.5,35.93],corte:[139.12,35.72],queimada:[135.98,33.98],mina:[138.33,38.06],salina:[133.86,34.58]};
for(const [k,c] of Object.entries(C)){await p.evaluate(([k,c])=>{const m=campanha.mundo;m.rotas=[];m.dominios=[];m.lugares=[];const r=k==='mina'?.034:.2;m.terras=[{id:'foto-'+k,tipo:k,nome:'',notas:'',pts:Array.from({length:10},(_,i)=>[c[0]+Math.cos(i*.628)*r*1.2,c[1]+Math.sin(i*.628)*r])}];campanha.trocar(m);campanha.irAte(c,k==='mina'?12.1:12.6)},[k,c]);
await p.waitForTimeout(1500);for(let i=0;i<90;i++){const d=await p.evaluate(()=>campanha.dbg());if(!d.falta&&!d.fila&&!d.esp&&i>3)break;await p.waitForTimeout(300)}await p.waitForTimeout(1200);await p.screenshot({path:`/tmp/tf-${k}.png`})}
await b.close()})()
