// jobs.js (TEST COPY ONLY, user 2026-12-31 "Start it"): every hero's power bar fills mostly by doing his own job, so the ten heroes play differently.
// Time alone fills slower than before (TIME below; build.py lets sim.js ask Match.TR). Numbers come from 60 computer-played matches (per minute: 0.4 shots, 7 passes, 0.6 balls won, 35 m carried per hero); they are first guesses, to be tuned after the user's 5 test matches.
import {Match} from './sim.js';
export const JOB={fire:'shoot',lightning:'run',wind:'run',water:'pass',sand:'pass',shadow:'steal',iron:'tackle',tree:'tackle',stone:'tackle',ice:'all'};
// energy (out of 100) per action
export const GAIN={shoot:{kick:35,goal:45},pass:{pass:9,goal:20},steal:{win:40},tackle:{win:35},run:{goal:25},all:{kick:15,pass:5,win:15,goal:20}};
export const RUN={run:1.6,all:.5};
// share of the old time filling that stays: jobs that happen rarely (shots, balls won) keep more of it, so no bar stays empty
export const TIME={shoot:.6,steal:.6,tackle:.6,pass:.3,run:.3,all:.3};
Match.TR=k=>TIME[JOB[k]]??1; // per metre carried with the ball (speedsters dribble fast)
const give=(m,p,n)=>{if(p&&!p.gk&&n&&m.phase==='play'&&!(m.rl&&m.rl.nopow)){const e=p.en;p.en=Math.min(100,p.en+n);if(p.en>e&&p.team===0)m.ev.push({t:'charge',p,n:p.en-e,full:p.en>=100&&e<100})}};
const say0=Match.prototype.say;
Match.prototype.say=function(t,o={}){say0.call(this,t,o);const p=o.p;if(!p)return;const g=GAIN[JOB[p.k]];if(!g)return;
  if(t==='kick')give(this,p,g.kick);else if(t==='pass')give(this,p,g.pass);else if(t==='steal'||t==='nick')give(this,p,g.win);else if(t==='goal'&&!o.own&&p.team===o.team)give(this,p,g.goal)};
const step0=Match.prototype.step;
Match.prototype.step=function(dt,i){const b=this.b,o=b.own,x=b.x,y=b.y;const r=step0.call(this,dt,i);if(o&&b.own===o&&!b.held&&!o.gk){const k=RUN[JOB[o.k]];if(k)give(this,o,k*Math.hypot(b.x-x,b.y-y))}return r};
// MATCH LOG (test copy only, user 2026-12-31 "Add it"): one summary per finished match, sent to /api/e as kind 'tlog'. No name, nothing personal.
const LOG=typeof window!=='undefined'&&typeof fetch==='function';let lag=null;
if(LOG&&typeof requestAnimationFrame==='function'){let last=0;const f=t=>{if(last&&lag){const d=t-last;lag.n++;if(d>50)lag.s50++;if(d>100)lag.s100++;if(d>250)lag.s250++;lag.max=Math.max(lag.max,d|0)}last=t;requestAnimationFrame(f)};requestAnimationFrame(f)}
const r1=x=>Math.round(x*10)/10;
function start(m){lag={n:0,s50:0,s100:0,s250:0,max:0};m.lg={t0:Date.now(),fps:[],h:{},pw:[],sent:false};for(const p of m.p)m.lg.h[p.team+p.k]={k:p.k,team:p.team,gk:!!p.gk,goals:0,shots:0,passes:0,wins:0,saves:0,pows:0,full:[],z:m.time}}
function note(m,t,o){const L=m.lg;if(!L)return;const p=o.p,h=p&&L.h[p.team+p.k];if(h){if(t==='kick')h.shots++;else if(t==='pass')h.passes++;else if(t==='steal'||t==='nick')h.wins++;else if(t==='save')h.saves++;else if(t==='goal'&&!o.own)h.goals++;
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
    const v={s:this.score,len:Math.round((Date.now()-L.t0)/1000),mode:this.rl&&this.rl.id||'',lvl:this.level||'',t:st.map(x=>({sh:x.shots,pa:x.passes,ta:x.tackles,sv:x.saves,po:Math.round(x.poss||0)})),
      h:Object.values(L.h).map(h=>[h.team,h.k,h.gk?1:0,h.goals,h.shots,h.passes,h.wins,h.saves,h.pows,h.full.join('/')]),pw:L.pw.map(e=>[e.team,e.k,e.c,e.g??0,e.b??0]),
      fps:{med,min:fp[0]||0,q:typeof STAT!=='undefined'&&STAT.q?STAT.q[0]:''},lag:lag};
    let s=JSON.stringify({k:'tlog',v});if(s.length>3900){v.pw=v.pw.slice(0,20);s=JSON.stringify({k:'tlog',v})}
    try{fetch('/api/e',{method:'POST',body:s,keepalive:true,credentials:'same-origin'}).catch(()=>{})}catch(e){}}
  return r};
