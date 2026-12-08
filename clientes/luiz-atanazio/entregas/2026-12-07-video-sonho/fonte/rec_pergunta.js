const {chromium}=require('playwright');const {spawn}=require('child_process');(async()=>{
const [html,out,dur]=process.argv.slice(2);const N=Math.round(dur*30);
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+html);await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>document.getAnimations().forEach(a=>a.pause()));
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-i','-','-c:v','libx264','-crf','14','-pix_fmt','yuv420p',out]);
for(let f=0;f<N;f++){await p.evaluate(ms=>document.getAnimations().forEach(a=>a.currentTime=ms),f*1000/30);
 ff.stdin.write(await p.screenshot({type:'png'}));}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('ok')})();
