const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2});
for(let i=1;i<=4;i++){await p.goto('about:blank');await p.goto('file://'+__dirname+'/mock.html#'+i);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:(process.argv[2]||'.')+`/kuch_${i}.png`})}
await p.setViewportSize({width:1630,height:864});const fs=require('fs'),d=process.argv[2]||'.';
await p.setContent('<body style="margin:0;background:#111;display:flex;gap:14px;padding:10px">'+[1,2,3,4].map(i=>`<img width="390" src="data:image/png;base64,${fs.readFileSync(d+`/kuch_${i}.png`).toString('base64')}">`).join(''));
await p.screenshot({path:d+'/kuch_all.png'});await b.close()})();
