// node quadros.js <pasta-saida> <parte> <total> [t1,t2..]  — gera os PNG transparentes do lettering a 30 fps
const{chromium}=require('playwright'),path=require('path');
(async()=>{const[o,k,n,ts]=process.argv.slice(2);const b=await chromium.launch({args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.join(__dirname,'lettering.html'));await p.evaluate(()=>window.pronto.then(()=>1));
const F=ts?ts.split(',').map(t=>Math.round(t*30)):[...Array(439).keys()].filter(i=>i%n==k);
for(const i of F){await p.evaluate(t=>quadro(t),i/30+.001);await p.screenshot({path:`${o}/${String(i).padStart(4,'0')}.png`,omitBackground:true})}
await b.close()})();
