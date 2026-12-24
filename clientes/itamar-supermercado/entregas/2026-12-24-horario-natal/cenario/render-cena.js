// Gera fundo.jpg (ou fundo-story.jpg). Uso: node render-cena.js <pasta do pacote npm "three"> [story]
const http=require('http'),fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const s=http.createServer((q,a)=>{const u=q.url.split('?')[0],f=u.startsWith('/three/')?path.join(process.argv[2],u.slice(7)):path.join(__dirname,u);
 fs.readFile(f,(e,d)=>{a.writeHead(e?404:200,{'content-type':f.endsWith('.html')?'text/html':'text/javascript'});a.end(d)})}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1080,height:1440}});
 p.on('console',m=>['error'].includes(m.type())&&console.log(m.text()));p.on('pageerror',e=>console.log(e.message));
 await p.goto(`http://localhost:${s.address().port}/cena.html?${process.argv[3]||''}`);await p.waitForFunction('window.pronto',null,{timeout:500000});
 const d=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/jpeg',.93));fs.writeFileSync(path.join(__dirname,process.argv[3]?'fundo-story.jpg':'fundo.jpg'),Buffer.from(d.split(',')[1],'base64'));await b.close();s.close()});
