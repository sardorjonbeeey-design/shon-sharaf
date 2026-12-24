const {chromium}=require("playwright"),path=require("path");
(async()=>{const b=await chromium.launch({args:["--allow-file-access-from-files"]});const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const n of ["story1_pozitsiya","story2_progress","story3_reel","story4_viktorina"]){await p.goto("file://"+path.join(__dirname,n+".html"));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:path.join(__dirname,"exports",n+".jpg"),type:"jpeg",quality:92})}
await b.close()})()