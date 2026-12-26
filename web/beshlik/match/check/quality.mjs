// The judge of the drawing quality, fed with made-up phones: ms(level, second) = how long a picture takes
import {Quality} from '../quality.js';
export function run(max,ms,secs,brk=t=>t%25>21){const q=new Quality(max),L=[];let t=0,ch=0;while(t<secs){const d=ms(q.level,t)/1000;t+=d;if(q.tick(d,brk(t)))ch++;L.push([t,q.level])}const at=s=>L.find(x=>x[0]>=s)?.[1]??L.at(-1)[1];return{q,at,ch,end:q.level,top:Math.max(...L.map(x=>x[1]))}}
export function quality(){const a=run(5,()=>16.7,60),b=run(5,(l,t)=>t>10&&t<18?48:16.7,90),c=run(5,()=>33.3,90),d=run(5,l=>[60,48,40,32,25,22][l],120),e=run(5,l=>l?17:36,240),f=run(5,()=>70,60);
  return{fastStays:a.top,dipLowest:b.at(18),dipRecovers:b.end,lowPowerEnd:c.end,lowPowerKnown:c.q.cap,slowPhoneEnd:d.end,flipsIn4min:e.ch,verySlowEnd:f.end}}
if(process.argv[1].endsWith('quality.mjs'))console.log(JSON.stringify(quality()));
