// node test.mjs <match.bin.gz> [matches] [level] [beginner|average|user] : the computer plays both teams; prints goals, saves and anything broken
import fs from 'fs';import zlib from 'zlib';import {Match,readClips,F} from '../../../match/sim.js';import {kit,rivals,MAX} from '../../../match/grow.js';
// STEPS=0..10: our heroes have this many steps in every skill, the rivals those of the level (or RIV=0..10)
const GROW=(n,r)=>{const T=process.env.TEAMS?JSON.parse(process.env.TEAMS):[['ice','fire','sand','tree'],['lightning','shadow','iron','stone']],f=n=>()=>MAX.map(m=>Math.min(m,n));return[kit(T[0],f(n)),r!=null?kit(T[1],f(+r)):rivals(T[1],lv,Math.min(n,10))]};
const raw=zlib.gunzipSync(fs.readFileSync(process.argv[2])),n=raw.readUInt32LE(0),H=JSON.parse(raw.subarray(4,4+n)),B=4+n,A={u1:Uint8Array,i2:Int16Array,f4:Float32Array},get=([o,k,t])=>{const a=A[t],s=k*a.BYTES_PER_ELEMENT;return new a(raw.buffer.slice(raw.byteOffset+B+o,raw.byteOffset+B+o+s))},un=(b,n,c)=>{const N=n*c,r=new Int16Array(N);for(let k=0;k<c;k++){let v=0;for(let i=0;i<n;i++){const j=k*n+i,z=b[j]+256*b[N+j];v+=z&1?-(z+1)/2:z/2;r[i*c+k]=v}}return r};for(const h of H.heroes)for(const m of Object.values(h.mv))m.q=un(get(m.q),m.p.length,h.names.length*4);const C=readClips(H.heroes,get);
if(process.argv[5]==='clips'){for(const k in C)console.log(k,'shot',C[k].Shot.ball.map(v=>+v.toFixed(2)),'pass',C[k].Pass.ball.map(v=>+v.toFixed(2)),'run',C[k].Run,'end',C[k].ends.Dive_L);for(const k of['stone','tree'])for(const f of[5,12,17,22])console.log(k,f,C[k].sph.Dive_L[f].hands.map(h=>h.map(v=>+(+v).toFixed(2))))}
// a simple person: runs at the goal, holds Shoot for a moment, slides in when close, passes when pressed, looks again 5 times a second
const mem=new WeakMap();function person(m,i,rnd){const s=mem.get(m)||{t:0,h:0};mem.set(m,s);const p=m.act,b=m.b,mine=b.own===p;if(s.h>0){s.h-=1/60;i.shoot=s.h>0;return}i.shoot=false;s.t-=1/60;if(s.t>0)return;s.t=.2;const near=Math.min(...m.opp(p).filter(q=>!q.gk).map(q=>Math.hypot(q.x-p.x,q.y-p.y)));let x,y;if(mine){x=F.gx-1-p.x;y=(p.x>F.gx-10?0:p.y*.6)-p.y;if(p.en>=100&&(p.k!=='fire'||p.x>2))i.power=true;if(p.x>F.gx-7.5&&Math.abs(p.y)<6){s.h=.25+.35*rnd();y=(rnd()<.5?-1:1)*8}else if(near<1.8&&rnd()<.25){const r=rnd();i.pass=r<.5?'feet':r<.85?'space':'high'}i.sprint=p.stam>.35&&near>2.2}else{x=b.x-p.x;y=b.y-p.y;i.sprint=Math.hypot(x,y)>3&&p.stam>.3;if(b.own&&b.own.team===1&&Math.hypot(x,y)<1.7&&rnd()<.4)i.tackle=true}const L=Math.hypot(x,y)||1;i.x=x/L;i.y=y/L}
// a beginner: sees the world LAG seconds late, decides every EVERY seconds, steers inaccurately, mistimes tackles, seldom sprints or uses powers
const AV=process.argv[5]==='average',LAG=AV?.3:.45,EVERY=AV?.35:.5,ERR=AV?.35:.5;
function novice(m,i,rnd){const s=mem.get(m)||{t:0,h:0,q:[]};mem.set(m,s);const p=m.act,b=m.b;
 s.q.push({me:p,mine:b.own===p,them:b.own&&b.own.team===1,bx:b.x,by:b.y,near:Math.min(...m.opp(p).filter(q=>!q.gk).map(q=>Math.hypot(q.x-p.x,q.y-p.y)))});if(s.q.length>LAG*60)s.q.shift();const w=s.q[0];
 if(s.h>0){s.h-=1/60;i.shoot=s.h>0;return}i.shoot=false;s.t-=1/60;if(s.t>0)return;s.t=EVERY*(.7+.6*rnd());let x,y;i.sprint=false;
 if(w.mine){x=F.gx-1-p.x;y=-p.y*.5;if(p.x>F.gx-8.5&&rnd()<.6){s.h=.15+.6*rnd();y=(rnd()-.5)*10}else if(w.near<1.6&&rnd()<.35)i.pass='feet';i.sprint=rnd()<.25}
 else{x=w.bx-p.x;y=w.by-p.y;i.sprint=rnd()<.25;if(w.them&&Math.hypot(x,y)<2.3&&rnd()<.5)i.tackle=true}
 if(p.en>=100&&rnd()<.2)i.power=true;
 const a=Math.atan2(y,x)+(rnd()+rnd()-1)*ERR;i.x=Math.cos(a);i.y=Math.sin(a)}

const {hang}=await import('./.mix_tmp.mjs');
// mix.mjs <match.bin.gz> <matches> <level> <user|average|beginner> : Fire + Wind. SMART=1 passes to the partner, TRICK=1 only ever does charge, pass, shoot. OFF=1 the same team with the powers of today
const N=+process.argv[3],lv=+process.argv[4];let seed=+(process.env.SEED||7);const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647},T=[['fire','wind','water','stone'],[process.env.ONE?'lightning':'fire',process.env.ONE?'shadow':'wind','iron','tree']];
const o={win:0,draw:0,g:0,a:0,t:0},c={},cnt={};let withMix=0;
for(let i=0;i<N;i++){const m=new Match(C,{rnd,level:lv,teams:T}),s=process.env.OFF?null:hang(m),inp={x:0,y:0},w=process.argv[5]==='user'?person:novice;let t=0,wait=0;
 while(!(m.phase==='end'&&m.pt<=0)&&t<420){const p=m.act;w(m,inp,rnd);if(s&&process.env.SMART){const k=s.ch,q=s.mate();if(p.en>=100&&(p.k==='fire'||p.k==='wind')&&m.b.own===p&&rnd()<.03)inp.power=true;if(q&&k.by===p&&m.b.own===p){wait+=1/60;if(wait>(process.argv[5]==='user'?.5:.9)){inp.pass='feet';wait=0}}else wait=0;
  if(k&&k.k==='tornado'&&m.b.own===p&&!inp.shoot&&(p.x>17-11||k.t<1.2)){inp.shoot=true;s.h_=.5}if(s.h_>0){s.h_-=1/60;inp.shoot=s.h_>0;inp.y=rnd()<.5?inp.y:-inp.y}
  if(m.b.own&&m.b.own.team===1&&p.en>=100&&rnd()<.01)inp.power=true}
  m.step(1/60,inp);t+=1/60;for(const e of m.ev)c[e.t]=(c[e.t]||0)+1;m.ev.length=0}
 o.t+=t;o.win+=m.win===0;o.draw+=m.win<0;o.g+=m.score[0];o.a+=m.score[1];if(s){withMix+=s.n.goal>0;for(const k in s.n)cnt[k]=(cnt[k]||0)+s.n[k]}}
const q=x=>(x/N).toFixed(2);console.log(`L${lv} ${process.argv[5]}${process.env.SMART?' smart':''}${process.env.OFF?' OFF':''} win ${Math.round(100*o.win/N)}% draw ${Math.round(100*o.draw/N)}% goals ${q(o.g)}:${q(o.a)} len ${q(o.t)} | `+Object.keys(cnt).map(k=>k+' '+q(cnt[k])).join(', ')+(cnt.shot?` | tornado goals/shots ${Math.round(100*cnt.goal/cnt.shot)}%, matches with one ${Math.round(100*withMix/N)}%`:''));process.exit();
