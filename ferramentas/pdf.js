// Gera PDF de página única a partir de um HTML com <meta name="tamanho" content="LxA">.
// Uso: node ferramentas/pdf.js arquivo.html saida.pdf
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const f=process.argv[2];const m=fs.readFileSync(f,'utf8').match(/name="tamanho" content="(\d+)x(\d+)"/);
const [w,h]=m?[+m[1],+m[2]]:[1080,1350];
const b=await chromium.launch();const p=await b.newPage({viewport:{width:w,height:h}});
await p.goto('file://'+path.resolve(f));await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:process.argv[3],width:w+'px',height:h+'px',printBackground:true,pageRanges:'1'});await b.close();})();
