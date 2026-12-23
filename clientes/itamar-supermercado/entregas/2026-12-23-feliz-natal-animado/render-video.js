// node render-video.js [pasta-temp] [story]  ·  teste: node render-video.js --quadro 5 saida.png
const {chromium}=require('playwright'),{execFileSync}=require('child_process'),fs=require('fs'),path=require('path'),os=require('os');
const FPS=30,TOTAL=375,N=4,ST=process.argv.includes('story'),H=ST?1920:1350,U='file://'+path.join(__dirname,ST?'feliz-natal-story.html':'feliz-natal.html');
(async()=>{const b=await chromium.launch();const nova=async()=>{const p=await b.newPage({viewport:{width:1080,height:H}});p.on('pageerror',e=>console.log('ERRO',e.message));await p.goto(U);await p.evaluate(()=>window.pronto);return p};
if(process.argv[2]==='--quadro'){const p=await nova();for(let i=3;i+1<process.argv.length;i+=2){await p.evaluate(t=>setT(t),+process.argv[i]);await p.screenshot({path:process.argv[i+1]})}return b.close()}
const tmp=process.argv.slice(2).find(a=>a!=='story')||fs.mkdtempSync(path.join(os.tmpdir(),'natal-'));fs.mkdirSync(tmp,{recursive:true});
await Promise.all([...Array(N)].map(async(_,w)=>{const p=await nova();for(let n=w;n<TOTAL;n+=N){await p.evaluate(t=>setT(t),n/FPS);await p.screenshot({path:path.join(tmp,String(n).padStart(4,'0')+'.jpg'),type:'jpeg',quality:95})}}));await b.close();
execFileSync('ffmpeg',['-loglevel','error','-y','-framerate',''+FPS,'-i',path.join(tmp,'%04d.jpg'),'-i',path.join(__dirname,'trilha.wav'),'-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',path.join(__dirname,ST?'feliz-natal-itamar-story.mp4':'feliz-natal-itamar.mp4')]);console.log('pronto')})();
