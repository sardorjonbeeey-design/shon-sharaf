const {chromium}=require("playwright"),path=require("path");
(async()=>{const b=await chromium.launch({args:["--allow-file-access-from-files"]});const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [f,n] of [["a","story1_xusanov"],["b","story2_liga"],["c","story3_bashorat"]]){await p.goto("file://"+path.join(__dirname,f+".html"));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:__dirname+"/"+n+".jpg",type:"jpeg",quality:92});}
await b.close()})()
