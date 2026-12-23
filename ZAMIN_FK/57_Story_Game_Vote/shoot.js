const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
for(let i=1;i<=4;i++){await p.goto('about:blank');await p.goto('file://'+__dirname+'/story.html#'+i);await p.evaluate(()=>document.fonts.ready);await p.waitForLoadState('networkidle');await p.screenshot({path:__dirname+`/exports/vote_${i}.jpg`,type:'jpeg',quality:92})}
await b.close()})();
