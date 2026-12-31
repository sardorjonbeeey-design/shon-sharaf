// jobs.js (TEST COPY ONLY). Dec 31, user: "Each game should be 1 minute length!" and "power will be charged by pass number. If you pass enough you'll have power."
// Power bars now fill ONLY by completed passes: every pass that reaches a team-mate fills the bars of all three field heroes of that team by 100/PASSES. Same rule for the rivals.
// No filling by time, shots, tackles or goals any more (build.py takes those out of the copy of sim.js). PASSES is a first guess: his logs had about 3 to 5 passes a minute for his team and 10 for the rivals.
import {Match} from './sim.js';
export const PASSES=[5,7]; // [you, rivals]: rivals pass 2-4x more, so they need 7 (user, 2026-12-31 "Yes, 7 for rivals"; 7 is a guess)
Match.TR=()=>0;
const give=(m,team)=>{if(m.phase!=='play'||(m.rl&&m.rl.nopow))return;for(const p of m.p)if(p.team===team&&!p.gk){const e=p.en;p.en=Math.min(100,p.en+100/PASSES[team]);if(p.team===0&&p.en>e)m.ev.push({t:'charge',p,n:p.en-e,full:p.en>=100&&e<100})}};
const say0=Match.prototype.say;
Match.prototype.say=function(t,o={}){say0.call(this,t,o);if(t==='pass'&&o.p)this.pp={p:o.p,team:o.p.team,t:this.time};else if(t==='goal'||t==='kick')this.pp=null};
const step0=Match.prototype.step;
Match.prototype.step=function(dt,i){const r=step0.call(this,dt,i);const P=this.pp,o=this.b.own;if(P){if(o&&o!==P.p){this.pp=null;if(o.team===P.team){this.cp=this.cp||[0,0];this.cp[P.team]++;if(this.lg){const h=this.lg.h[o.team+o.k];if(h)h.got++}give(this,P.team);this.say('done',{p:P.p,to:o})}}else if(this.time-P.t>4)this.pp=null}return r};
// MATCH LOG (test copy only, user 2026-12-31 "Add it"): one summary per finished match, sent to /api/e as kind 'tlog'. No name, nothing personal.
const LOG=typeof window!=='undefined'&&typeof fetch==='function';let lag=null;
if(LOG&&typeof requestAnimationFrame==='function'){let last=0;const f=t=>{if(last&&lag){const d=t-last;lag.n++;if(d>50)lag.s50++;if(d>100)lag.s100++;if(d>250)lag.s250++;lag.max=Math.max(lag.max,d|0)}last=t;requestAnimationFrame(f)};requestAnimationFrame(f)}
const r1=x=>Math.round(x*10)/10;
function start(m){lag={n:0,s50:0,s100:0,s250:0,max:0};m.lg={t0:Date.now(),fps:[],h:{},pw:[],sent:false};for(const p of m.p)m.lg.h[p.team+p.k]={k:p.k,team:p.team,gk:!!p.gk,goals:0,shots:0,passes:0,got:0,done:0,wins:0,saves:0,pows:0,full:[],z:m.time}}
function note(m,t,o){const L=m.lg;if(!L)return;const p=o.p,h=p&&L.h[p.team+p.k];if(h){if(t==='kick')h.shots++;else if(t==='pass')h.passes++;else if(t==='done')h.done++;else if(t==='steal'||t==='nick')h.wins++;else if(t==='save')h.saves++;else if(t==='goal'&&!o.own)h.goals++;
  else if(t==='pow'||t==='ice'||t==='armed'){h.pows++;h.z=m.time;L.pw.push({k:p.k,team:p.team,at:r1(m.time),c:r1(m.clock),g:null,b:null})}}
  if(t==='goal')for(const e of L.pw)if(e.g===null&&m.time-e.at<6)e.g=e.team===o.team?1:-1}
const sayL=Match.prototype.say;
Match.prototype.say=function(t,o={}){sayL.call(this,t,o);if(LOG&&!this.auto)note(this,t,o)};
const stepL=Match.prototype.step;
Match.prototype.step=function(dt,i){const r=stepL.call(this,dt,i);if(!LOG||this.auto||this.train)return r;if(!this.lg&&this.phase==='play')start(this);const L=this.lg;if(!L)return r;
  for(const p of this.p){const h=L.h[p.team+p.k];if(h&&!p.gk&&p.en>=100&&h.z!==null){h.full.push(r1(this.time-h.z));h.z=null}if(h&&p.en<100&&h.z===null)h.z=this.time}
  for(const e of L.pw)if(e.b===null&&this.time-e.at>=3)e.b=this.b.own?(this.b.own.team===e.team?1:-1):0;
  if(typeof STAT!=='undefined'&&STAT.fps&&Math.random()<dt)L.fps.push(Math.round(STAT.fps));
  if(this.phase==='end'&&!L.sent){L.sent=true;const st=this.st,fp=L.fps.slice().sort((a,b)=>a-b),med=fp.length?fp[fp.length>>1]:0;
    const v={v:2,s:this.score,len:Math.round((Date.now()-L.t0)/1000),mode:this.rl&&this.rl.id||'',lvl:[this.lv0,this.level,Math.round((this.q||0)*10)/10],t:st.map((x,j)=>({sh:x.shots,pa:x.passes,cp:(this.cp||[0,0])[j],ta:x.tackles,sv:x.saves,po:Math.round(x.poss||0)})),
      h:Object.values(L.h).map(h=>[h.team,h.k,h.gk?1:0,h.goals,h.shots,h.passes,h.done,h.got,h.wins,h.saves,h.pows,h.full.join('/')]),pw:L.pw.map(e=>[e.team,e.k,e.c,e.g??0,e.b??0]),
      fps:{med,min:fp[0]||0,q:typeof STAT!=='undefined'&&STAT.q?STAT.q[0]:''},lag:lag};
    let s=JSON.stringify({k:'tlog',v});if(s.length>3900){v.pw=v.pw.slice(0,20);s=JSON.stringify({k:'tlog',v})}
    try{fetch('/api/e',{method:'POST',body:s,keepalive:true,credentials:'same-origin'}).catch(()=>{})}catch(e){}}
  return r};
