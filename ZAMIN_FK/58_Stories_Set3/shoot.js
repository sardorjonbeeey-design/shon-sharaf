const {chromium}=require("playwright"),path=require("path");
(async()=>{const b=await chromium.launch({args:["--allow-file-access-from-files"]});const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [f,n] of [["s1","story1_mashq"],["s2","story2_pozitsiya"],["s3","story3_viktorina"]]){await p.goto("file://"+path.join(__dirname,f+".html"));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:path.join(__dirname,"exports",n+".jpg"),type:"jpeg",quality:92})}
await b.close()})()