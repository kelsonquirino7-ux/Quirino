// Gera os quadros PNG transparentes da camada animada. Uso: node render-camada.js <pasta-saida> [tempos,separados,por,virgula]
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const FPS=+process.env.FPS||24,DUR=20,N=4,saida=process.argv[2],raiz=path.resolve(__dirname,'../../../..');
const tipos={'.html':'text/html','.css':'text/css','.png':'image/png','.jpg':'image/jpeg'};
(async()=>{fs.mkdirSync(saida,{recursive:true});
 const srv=http.createServer((q,r)=>{const f=path.join(raiz,decodeURIComponent(q.url));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':tipos[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');await new Promise(r=>srv.once('listening',r));
 const url=`http://127.0.0.1:${srv.address().port}/${path.relative(raiz,__dirname)}/animacao.html`;
 const lista=process.argv[3]?process.argv[3].split(',').map(t=>[Math.round(t*FPS),+t]):[...Array(FPS*DUR)].map((_,i)=>[i,i/FPS]);
 const b=await chromium.launch();
 await Promise.all([...Array(N)].map(async()=>{const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:2});
  await p.goto(url);await p.evaluate(()=>document.fonts.ready);await p.waitForLoadState('networkidle');
  while(lista.length){const [i,t]=lista.shift();const f=path.join(saida,String(i).padStart(4,'0')+'.png');if(fs.existsSync(f)&&!process.argv[3])continue;
   await p.evaluate(t=>quadro(t),t);await p.screenshot({path:f,omitBackground:true})}}));
 await b.close();srv.close()})();
