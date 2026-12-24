// node shoot.js -> 1_system.jpg .. 5_build_order.jpg
const{chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
p.on('requestfailed',r=>console.log('FAILED',r.url()));await p.goto('file://'+__dirname+'/plan.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
const e=await p.$$('.pg'),n=['1_system','2_match','3_ways_to_play','4_light_heroes','5_build_order'];
for(let i=0;i<e.length;i++)await e[i].screenshot({path:__dirname+`/${n[i]}.jpg`,type:'jpeg',quality:88});
console.log(await p.evaluate(()=>[...document.querySelectorAll('.box')].filter(x=>x.scrollHeight>x.clientHeight+1).map(x=>x.innerText.slice(0,40))));await b.close()})()
