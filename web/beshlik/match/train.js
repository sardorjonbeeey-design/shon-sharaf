// The first match teaches by playing (2026-12-26): five short tasks on the real pitch with the real buttons. Nobody else is on the pitch until the task needs him.
// begin(m) prepares a match, step(m,inp,dt) runs after every m.step and returns 'ok' (task done), 'next' (new task) or 'end'.
import {F} from './sim.js';
const hy=Math.hypot,PI=Math.PI;
export const N=5;
export function begin(m){m.train={i:-1,t:0,wait:.4,ok:false,flag:null};const T=m.train,brain=m.brain.bind(m),keep=m.keep.bind(m);m.phase='play';m.pt=0;m.calm=0;
  m.brain=(p,dt)=>{const b=m.b;if(p.off)return{x:0,y:0};if(b.to===p&&!b.own)return brain(p,dt);if(p.team&&b.own===p)return{x:-.30,y:0,k:.7};return{x:0,y:0,face:m.aimAt(p,b.x,b.y)}};
  m.keep=(k,dt)=>k.team&&!(m.b.own===k)?{x:0,y:0,face:-PI/2}:keep(k,dt);const win=m.win1.bind(m);m.win1=(p,o)=>p.team?0:1;T.free=()=>{m.brain=brain;m.keep=keep;m.win1=win};set(m,0)}
const put=(p,x,y)=>{p.x=x;p.y=y;p.vx=p.vy=0;p.a=p.team?-PI/2:PI/2;p.off=false;p.st='free';p.t=0;p.cd=0;p.no=0;p.slow=0;p.stam=1;p.charge=0};
function set(m,i){const T=m.train,b=m.b,[h,a]=m.p,r=m.p[4],r2=m.p[5],K=m.p[7];T.i=i;T.t=0;T.ok=false;T.flag=null;T.miss=0;m.phase='play';m.pw=[];m.ice=0;m.armed=0;m.score=[0,0];m.golden=false;
  for(const p of m.p){p.off=true;p.en=0;p.call=false}put(m.p[3],2-F.gx,0);put(K,F.gx-1.6,-.95);const own=(p,x)=>{Object.assign(b,{x:p.x+x,y:p.y,z:F.br,vx:0,vy:0,vz:0,own:p,last:p,prev:null,to:null,shot:null,comet:0,goal:0,held:false,out:0,spot:null});m.lt=p.team};
  put(h,[-4,F.gx-10,-1,-3,F.gx-14][i],[-2,-1,-2,0,-1][i]);m.act=h;if(i===0)T.flag={x:3,y:1.5};if(i===2){put(a,5.5,2.5);a.call=true}if(i===3){put(r,4.5,0);own(r,-.5)}else own(h,.5);if(i===4){put(r,F.gx-10.4,-1.6);put(r2,F.gx-8.6,1.2);h.en=100}}
export function step(m,inp,dt){const T=m.train,b=m.b,[h,a]=m.p;m.clock=F.len;let i=0;for(const p of m.p)if(p.off){p.x=-34-3*i++;p.y=0;p.vx=p.vy=0;p.no=9;p.stam=1}
  if(m.act.off)m.act=h;if(T.ok){T.wait-=dt;if(T.wait>0||m.phase!=='play')return;if(T.i===N-1){T.free();return'end'}set(m,T.i+1);return'next'}
  T.t+=dt;if(T.i<4)h.en=0;const done=[()=>hy(h.x-T.flag.x,h.y-T.flag.y)<1.1,()=>m.phase==='goal'&&m.goalTeam===0,()=>b.own===a,()=>b.own===h,()=>h.en<100&&T.t>.1][T.i]();
  if(done){T.ok=true;T.wait=T.i===4?2.6:T.i===1?.2:1.1;return'ok'}
  // it went wrong: the same task once more
  const bad=T.i===3?m.p[4].x<6-F.gx:b.own!==h&&!(T.i===1&&(b.shot||m.phase!=='play'))&&!(T.i===2&&b.to===a);T.miss=bad?T.miss+dt:0;if(m.phase==='play'&&(T.miss>(T.i===3?.1:.9)||(b.own&&b.own.gk&&b.own.team))){set(m,T.i);return'again'}}
