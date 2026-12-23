// node shoot.js <outdir> [front|all]
const {chromium}=require('playwright'),path=require('path');const d=process.argv[2];
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:600,height:800},deviceScaleFactor:2});
const e=[];p.on('pageerror',x=>e.push(x.message));p.on('console',m=>m.type()==='error'&&e.push(m.text().slice(0,400)));await p.addInitScript('window.SHOT=1');/*nohud*/await p.goto('file://'+path.resolve((process.argv[4]||'tosh')+'.html'));await p.waitForFunction('window.READY',{timeout:40000});
await p.addStyleTag({content:'body>*:not(canvas){visibility:hidden!important}'});for(const [n,a,y,h] of [['front',null,0],['left',-1.0,1.2],['side',.5,1.2],['back',2.6,2.2],['block',-.2,1,.42]].slice(0,process.argv[3]==='front'?1:5)){await p.evaluate(([a,y,h])=>view(a,y,0,h),[a,y,h||9]);await p.screenshot({path:`${d}/${process.argv[4]||'t'}_${n}.png`,timeout:90000})}
console.log('errors',e);await b.close()})();
