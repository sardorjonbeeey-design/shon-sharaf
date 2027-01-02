// mix.js: ELEMENTS MIX, pure rules (user, 2027-01-02: "Go ahead, build Fire + Wind"). Hangs on a running Match like super.js and changes nothing in sim.js.
// One button, one rule. With the ball: the ball takes the element of the hero. Passed to the other element it becomes a FIRE TORNADO. Without the ball: the element hits the rival who has it.
import {F} from './sim.js';
const hy=Math.hypot,cl=(x,a=0,b=1)=>x<a?a:x>b?b:x;
export const MC={len:6.5,mixed:7,reach:10,ring:1.05,ai:[.35,.6,.85],fill:1.5,tor:.86,solo:.68,hold:[2.1,1.7,1.35],lag:[1.25,1.0,.8],rfill:[1.5,2.0,2.5]};
const PAIR={fire:'wind',wind:'fire'};
export function hang(m,o={}){const s=m.mx={ch:null,ring:null,n:{charge:0,mix:0,shot:0,goal:0,ring:0,gust:0,lost:0,forced:0,solo:0,sgoal:0,rcharge:0,rmix:0,rshot:0,rgoal:0,cut:0},last:null,goal:0},b=m.b;
 const own=(c,p)=>c&&c.team===p.team;
 const mate=p=>m.p.find(q=>q.team===p.team&&!q.gk&&q!==p&&s.ch&&q.k===PAIR[s.ch.k]);s.mate=()=>s.ch&&!s.ch.shot&&s.ch.k!=='tornado'&&b.own&&b.own.team===s.ch.team?mate(b.own):null;
 for(const p of m.p)if(PAIR[p.k]){if(p.team)p.re=o.cold?0:45;else if(!o.cold)p.en=100}
 // the rivals: they charge, wait a moment so the person can cut the pass or tackle, then pass
 const foe=p=>p.team&&PAIR[p.k]&&!p.gk;
 const power=m.power.bind(m);m.power=(p,i,ok)=>{if(!PAIR[p.k])return power(p,i);if(p.team&&!ok)return;if(p.en<100||m.phase!=='play')return m.say('nopower');const q=b.own;
  if(q===p){if(own(s.ch,p)&&s.ch.by!==p&&s.ch.k===PAIR[p.k])return m.say('nopower',{why:1});p.en=0;s.ch={k:p.k,team:p.team,by:p,t:MC.len,T:MC.len,shot:0};p.team?s.n.rcharge++:s.n.charge++;const w=mate(p);if(p.team)s.ch.go=m.time+MC.lag[m.level]*(.85+.3*m.rnd());if(w){w.go=m.time+2.4;w.sp=null;w.burst=.9}return m.say('charge',{p,to:w})}
  if(q&&q.team!==p.team&&!q.gk&&!b.held&&hy(q.x-p.x,q.y-p.y)<MC.reach){p.en=0;if(p.st==='free')m.set(p,'cast');
   if(p.k==='fire'){{const H=p.team?MC.hold[m.level]:MC.ring;s.ring={q,p,t:H,T:H,ask:.30+.25*m.rnd()}}s.n.ring+=!p.team;return m.say('ring',{p,v:q})}
   const dx=p.x-q.x,dy=p.y-q.y,d=hy(dx,dy)||1,v=cl(3.2+d*.75,4,9);m.loose(q,dx/d*v,dy/d*v,1.2);q.no=1;q.slow=.9;q.push=.25;q.vx=-dx/d*2;q.vy=-dy/d*2;s.n.gust+=!p.team;return m.say('gust',{p,v:q})}
  m.say('nopower',{why:1})};
 // the pass to the partner must be easy: he is the first choice unless the stick clearly points at somebody else
 const pick=m.pick.bind(m);m.pick=(p,i,kind)=>{const w=s.ch&&own(s.ch,p)&&!s.ch.shot&&s.ch.k!=='tornado'?mate(p):null;if(w){const L=hy(i.x,i.y),dx=w.x-p.x,dy=w.y-p.y;if(L<.4||(dx*i.x+dy*i.y)/(L*(hy(dx,dy)||1))>-.25)return w}return pick(p,i,kind)};
 const shoot=m.shoot.bind(m);m.shoot=(p,ty,ch,comet,bend)=>{const c=s.ch;if(c&&own(c,p)&&!c.shot&&b.own===p){c.shot=1;c.sp=p;if(c.k==='wind'){m.pw=m.pw.filter(e=>e.k!=='wind'||e.team!==p.team);m.pw.push({k:'wind',p,team:p.team,t:7,T:7,fly:0});return shoot(p,ty,ch,comet,bend)}if(c.k==='tornado'){p.team?s.n.rshot++:s.n.shot++;m.say('torshot',{p})}else s.n.solo+=!p.team;return shoot(p,ty,ch,1,bend)}return shoot(p,ty,ch,comet,bend)};
 // the tornado is the hardest shot in the game but never sure. Fire alone burns too, but is easier to hold: the pass must be worth it
 const chance=m.chance.bind(m);m.chance=(k,S,y,z)=>{const c=chance(k,S,y,z),q=s.ch;return q&&q.shot&&q.team!==k.team&&S.comet?q.k==='tornado'?Math.min(MC.tor,c):c*MC.solo:c};
 const say=m.say.bind(m);m.say=(t,e={})=>{say(t,e);if(t==='goal'){const c=s.ch;if(c&&c.k==='tornado'&&c.shot&&c.team===e.team){s.goal=1;e.team?s.n.rgoal++:s.n.goal++;say('torgoal',{p:m.scorer,team:e.team})}else{s.goal=0;if(c&&c.k==='fire'&&c.shot&&c.team===e.team)s.n.sgoal+=!e.team}s.ch=null;s.ring=null}};
 const step=m.step.bind(m);m.step=(dt,i)=>{
  if(m.phase==='play')for(const p of m.p)if(foe(p)){p.en=Math.min(p.en,60);p.re=Math.min(100,p.re+dt*MC.rfill[m.level]*(m.score[0]-m.score[1]>=2?1.35:1))}
  if(m.phase==='play'&&!m.rl.nopow)for(const p of m.p)if(PAIR[p.k]&&!p.team&&p.en<100)p.en=Math.min(100,p.en+dt*(MC.fill-1)*(o.fill??1)*1.5);
  step(dt,i);const q=b.own,c=s.ch,r=s.ring;if(m.phase!=='play'){if(m.phase!=='goal')s.ch=s.ring=null;return}
  if(r){r.t-=dt;if(q!==r.q){if(r.T-r.t>.05)s.n.forced+=!r.p.team;s.ring=null;say('ringend',{p:r.p,v:r.q})}
   else if((r.q.team||m.auto)&&!r.did&&r.T-r.t>r.ask){r.did=1;if(r.q.st==='free'&&m.rnd()<MC.ai[m.level])m.pass(r.q,m.best(r.q,'feet').q,'feet')}
   else if(r.t<=0){const a=m.rnd()*6.28;s.ring=null;if(r.q.st!=='pass'||r.q.done){m.loose(r.q,Math.cos(a)*2.2,Math.sin(a)*2.2,1);r.q.no=1;r.q.slow=.9;s.n.forced+=!r.p.team;say('ringout',{p:r.p,v:r.q})}}}
  if(!s.ch&&!s.ring)for(const p of m.p)if(foe(p)&&p.re>=100&&p.st==='free'){const w=q===p&&m.p.find(x=>x.team&&!x.gk&&x!==p&&x.k===PAIR[p.k]),d=w?hy(w.x-p.x,w.y-p.y):0,near=Math.min(...m.p.filter(x=>!x.team&&!x.gk).map(x=>hy(x.x-p.x,x.y-p.y)));
   if(w&&m.time-(p.got||0)>.35&&d>2.5&&d<15&&near>1.5||q&&!q.team&&!q.gk&&!b.held&&m.time-(q.got||0)>1&&hy(q.x-p.x,q.y-p.y)<7&&q.x>-2&&m.rnd()<dt*.5){p.re=0;p.en=100;m.power(p,{x:0,y:0},1);break}}
  if(s.ch&&s.ch.team&&!s.ch.shot&&q&&q.team&&!q.gk&&q.st==='free'&&!b.held){const k=s.ch,w=s.mate();if(w&&m.time>k.go){k.go=m.time+.5;m.pass(q,w,'feet')}else if(k.k==='tornado'){const d=hy(-F.gx-q.x,q.y);if(m.time-k.at>1.1&&(d<12.5||k.t<1)&&d<20)m.shoot(q,(m.rnd()<.5?-1:1)*(.7+.6*m.rnd()),.6,0,0)}}
  if(!c||c!==s.ch)return;
  if(c.shot){if(!b.shot&&!q&&c.sp.st!=='shot'){s.ch=null;say('mixend',{team:c.team})}else if(q&&q.team===c.team&&q.st!=='shot'){c.shot=0;if(q.gk)s.ch=null}}
  if(q&&q.team!==c.team&&!q.team&&!q.gk&&!c.shot){s.n.cut++;const k=c.k==='tornado'?'tornado':c.k===PAIR[q.k]?'tornado':c.k;s.ch={k,team:0,by:k==='tornado'?null:q,t:MC.len,T:MC.len,shot:0,at:m.time};if(k==='tornado')s.n.mix++;say('mixcut',{p:q,k});return}
  if(q&&q.team!==c.team){s.ch=null;s.n.lost+=!c.team;say('mixlost',{p:q,team:c.team,tor:c.k==='tornado'&&!c.shot});return}
  if(q&&!q.gk&&!c.shot){if(c.k!=='tornado'&&q.k===PAIR[c.k]&&q!==c.by){c.k='tornado';c.t=c.T=MC.mixed;c.at=m.time;q.team?s.n.rmix++:s.n.mix++;say('mix',{p:q,by:c.by})}
   c.t-=dt;if(c.t<=0&&q.st!=='shot'){s.ch=null;say('mixend',{team:c.team})}}};
 return s}
