const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{
 const FPS=24;const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+process.cwd()+'/film.html');await p.waitForTimeout(1500);
 const arg=process.argv[2];
 if(arg==='frames'){for(const t of process.argv[3].split(',')){await p.evaluate(t=>renderAt(t),+t);await p.screenshot({path:`h_${t}.png`});}await b.close();return;}
 const END=await p.evaluate(()=>window.END);const N=Math.round(END*FPS);
 const ff=spawn('ffmpeg',['-y','-f','image2pipe','-framerate',String(FPS),'-vcodec','mjpeg','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','veryfast','silent.mp4'],{stdio:['pipe','inherit','inherit']});
 for(let i=0;i<N;i++){await p.evaluate(t=>renderAt(t),i/FPS);const buf=await p.screenshot({type:'jpeg',quality:88});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();
})();
