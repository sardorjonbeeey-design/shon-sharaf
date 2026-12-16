const {chromium}=require("playwright"),path=require("path");
(async()=>{const b=await chromium.launch({args:["--allow-file-access-from-files"]});const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto("file://"+path.join(__dirname,"story.html"));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
await p.screenshot({path:path.join(__dirname,"story_gold_active.jpg"),type:"jpeg",quality:93});await b.close()})()
