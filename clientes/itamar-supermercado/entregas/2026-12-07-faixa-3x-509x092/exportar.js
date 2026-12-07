// Exporta a faixa no tamanho da <meta name="tamanho" content="LxA"> (1 px = 1 mm).
// node exportar.js nome [escala]  → nome.png (L*escala x A*escala), nome.pdf (feito do PNG) e nome-preview.jpg
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{
  const nome=process.argv[2];const esc=+(process.argv[3]||3);const f=path.join(__dirname,nome+'.html');
  const [W,H]=fs.readFileSync(f,'utf8').match(/name="tamanho" content="(\d+)x(\d+)"/).slice(1).map(Number);
  const b=await chromium.launch();
  const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:esc});
  await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);
  const png=path.join(__dirname,nome+'.png');await p.screenshot({path:png});
  const r=await b.newPage({viewport:{width:W,height:H}});
  await r.setContent(`<style>*{margin:0}html,body{width:${W}px;height:${H}px}</style><img src="data:image/png;base64,${fs.readFileSync(png).toString('base64')}" style="width:${W}px;height:${H}px;display:block">`);
  await r.pdf({path:path.join(__dirname,nome+'.pdf'),width:W+'px',height:H+'px',printBackground:true,pageRanges:'1'});
  const q=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:0.4});
  await q.goto('file://'+f);await q.evaluate(()=>document.fonts.ready);
  await q.screenshot({path:path.join(__dirname,nome+'-preview.jpg'),type:'jpeg',quality:85});
  await b.close();console.log('ok',W*esc,'x',H*esc);
})();
