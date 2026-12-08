// Gera PDF de página única a partir de um HTML com <meta name="tamanho">. Uso: node ferramentas/pdf.js arquivo.html saida.pdf
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2400,height:1300}});
await p.goto('file://'+path.resolve(process.argv[2]));await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:process.argv[3],width:'2400px',height:'1300px',printBackground:true,pageRanges:'1'});await b.close();})();
