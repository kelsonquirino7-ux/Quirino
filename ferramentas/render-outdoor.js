// Renderiza arte de outdoor em alta resolução.
// Uso: node ferramentas/render-outdoor.js <arquivo.html>
// Lê <meta name="tamanho" content="WxH"> (px CSS) e <meta name="escala" content="N"> (deviceScaleFactor).
// Outdoor 9x3 m: arte 48x16 cm -> 1920x640 css * 2.9526 = 5669x1890 px (300 dpi).
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
  const f=process.argv[2];const html=fs.readFileSync(f,'utf8');
  const [w,h]=html.match(/name="tamanho" content="(\d+)x(\d+)"/).slice(1).map(Number);
  const esc=+(html.match(/name="escala" content="([\d.]+)"/)||[0,1])[1];
  const b=await chromium.launch();const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:esc});
  await p.goto('file://'+path.resolve(f));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
  const out=f.replace(/\.html$/,'.png');await p.screenshot({path:out});console.log(out);await b.close();
})();
