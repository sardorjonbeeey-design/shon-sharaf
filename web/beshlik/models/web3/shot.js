// v3.js <id> <out.png> "pose,az,t[,y,d,ty];..." w h : pictures of the new page
const{chromium}=require('playwright');const S='/tmp/claude-0/s/568634199091/scratchpad/';const[id,out,list,w=500,h=750]=process.argv.slice(2);
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:+w,height:+h}});const E=[];p.on('pageerror',e=>E.push(e.message));p.on('console',m=>{if(m.type()==='error'||/warn|THREE/i.test(m.text()))E.push(m.text().slice(0,900))});await p.addInitScript(()=>{window.SHOT=1});await p.goto('file://'+S+'b3/'+id+'_hero.html');
try{await p.waitForFunction('window.READY',{timeout:60000})}catch(e){console.log('NOT READY',E.slice(0,4));process.exit(1)}
await p.evaluate(()=>{for(const q of document.querySelectorAll('.r'))q.style.display='none'});const L=list.split(';'),T=[];for(let i=0;i<L.length;i++){const[ps,az,t,y,d,ty]=L[i].split(',');await p.evaluate(a=>{const[ps,az,t,y,d,ty]=a;if(ps[0]==='*')cine(ps.slice(1),t);else view(ps,az,t,...(isNaN(d)?[]:[y,d,ty]))},[ps,+az,+t,+y,+d,+ty]);await p.screenshot({path:S+`turn/v3_${id}_${i}.png`})}
if(E.length)console.log(id,'ERR',[...new Set(E)].slice(0,4));await b.close();require('child_process').execFileSync('python3',['-c',`
from PIL import Image
n=${L.length};c=min(n,${process.env.COLS||8});W,H=${w},${h};o=Image.new('RGB',(W*c,H*((n+c-1)//c)))
for i in range(n):o.paste(Image.open('${S}turn/v3_${id}_%d.png'%i).convert('RGB'),(W*(i%c),H*(i//c)))
o.save('${out}')`])})();
