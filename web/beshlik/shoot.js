const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const d=process.argv[2]||'.',b=await chromium.launch(),p=await b.newPage({viewport:{width:393,height:852},deviceScaleFactor:3});
for(let i=1;i<=5;i++){await p.goto('about:blank');await p.goto('file://'+__dirname+'/mock.html#'+i);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:d+`/iphone_${i}.png`})}
const q=await b.newPage({viewport:{width:2035,height:872}});
await q.setContent('<body style="margin:0;background:#111;display:flex;gap:14px;padding:10px">'+[1,2,3,4,5].map(i=>`<img width="393" src="data:image/png;base64,${fs.readFileSync(d+`/iphone_${i}.png`).toString('base64')}">`).join(''));
await q.screenshot({path:d+'/iphone_all.png'});await b.close()})();
