const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const [html,out,dur,only]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+path.resolve(html));await p.evaluate(()=>document.fonts.ready);
 const N=Math.round(+dur*30); const list=only?only.split(',').map(Number):[...Array(N).keys()];
 for(const f of list){const t=only?f:f/30; await p.evaluate(t=>window.render(t),t);
  await p.screenshot({path:`${out}/${only?('t'+t):String(f).padStart(5,'0')}.png`,omitBackground:true});}
 await b.close();})();
