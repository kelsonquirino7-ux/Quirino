// Gera os quadros PNG transparentes da legenda: node render-legenda.js <pasta-saida> [t1,t2,...]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const out=process.argv[2],FPS=30,so=process.argv[3];fs.mkdirSync(out,{recursive:true});
const P=JSON.parse(fs.readFileSync(path.join(__dirname,'tempos.json')));
const DUR=P.total;const Q=so?so.split(',').map(t=>Math.round(t*FPS)):[...Array(Math.round(DUR*FPS)).keys()];
(async()=>{await Promise.all([0,1,2,3].map(async k=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+path.join(__dirname,'legenda.html'));await p.evaluate(P=>monta(P),P);await p.waitForFunction(()=>lg.complete&&canto.complete&&canto.naturalWidth);await p.evaluate(()=>Promise.all([...document.fonts].map(f=>f.load())));
 for(let i=k;i<Q.length;i+=4){await p.evaluate(t=>seek(t),Q[i]/FPS);await p.screenshot({path:`${out}/${String(Q[i]).padStart(4,'0')}.png`,omitBackground:true})}
 await b.close()}))})();
