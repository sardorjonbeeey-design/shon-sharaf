const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.cwd()+'/cover.html');await p.waitForTimeout(1000);
await p.screenshot({path:'ZAMIN_FK_VIP_cover.png'});await b.close()})();
