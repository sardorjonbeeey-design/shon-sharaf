// The powers of the hero the person controls (user, 2026-12-26). Ice and Fire live in sim.js, the other eight here. No pictures: test.mjs plays with the same code.
// Every running effect is one entry in m.pw: {k,p,team,t = seconds left, T = total, ...}. A refused power costs no energy.
import {F} from './sim.js';
const hy=Math.hypot,cl=(x,a=0,b=1)=>x<a?a:x>b?b:x,ang=(x,y)=>Math.atan2(x,-y);
export const LAST={lightning:1.8,shadow:.95,water:.85,wind:7,sand:3.4,iron:1.0,tree:5,stone:5};
const dir=(p,i)=>{const L=i?hy(i.x,i.y):0;return L>.3?[i.x/L,i.y/L]:[Math.sin(p.a),-Math.cos(p.a)]};
const field=(m,p)=>m.opp(p).filter(q=>!q.gk),near=(L,x,y)=>L.map(q=>({q,d:hy(q.x-x,q.y-y)})).sort((a,b)=>a.d-b.d)[0];
// a rival is pushed: he staggers and loses the ball
function shove(m,q,x,y,v,slow=.9){const dx=q.x-x,dy=q.y-y,d=hy(dx,dy)||1;q.vx=dx/d*v;q.vy=dy/d*v;q.push=.28;q.slow=Math.max(q.slow,slow);q.no=Math.max(q.no,slow*.8);if(m.b.own===q&&!m.b.held)m.loose(q,q.vx*.4,q.vy*.4)}
const add=(m,p,o={})=>{const e={k:p.k,p,team:p.team,t:LAST[p.k],T:LAST[p.k],...o};m.pw.push(e);return e};
const CAST={
  // three places: he jumps, two copies run on and take rivals with them
  lightning(m,p,i){const b=m.b,[ux,uy]=dir(p,i),x0=p.x,y0=p.y;let X=null;for(const s of[3.6,2.8,4.4,2.1]){const x=cl(x0+ux*s,2.6-F.gx,F.gx-2.6),y=cl(y0+uy*s,-F.hw,F.hw);if(hy(x-x0,y-y0)>1.8&&!m.p.some(q=>q!==p&&hy(q.x-x,q.y-y)<1.2)){X=[x,y];break}}if(!X)return false;
    const own=b.own===p,v=p.vmax*1.25;p.x=X[0];p.y=X[1];p.a=ang(ux,uy);p.vx=ux*v;p.vy=uy*v;if(own){b.x+=p.x-x0;b.y+=p.y-y0;p.got=m.time}
    add(m,p,{d:[1,-1].map(s=>{const a=Math.atan2(uy,ux)+s*.95;return{x:x0,y:y0,vx:Math.cos(a)*v,vy:Math.sin(a)*v,a:ang(Math.cos(a),Math.sin(a)),ph:0}})});m.say('blink',{p,x0,y0});return true},
  // swap: into his own shadow and out behind a rival. With the ball he takes it along, without it he steals it
  shadow(m,p){const b=m.b,o=b.own,own=o===p;if(b.held||(o&&!own&&o.team===p.team))return false;let g;if(own){const A=field(m,p).filter(q=>(q.x-p.x)*p.d>.5&&hy(q.x-p.x,q.y-p.y)<6);g=(near(A,p.x,p.y)||{}).q||{x:cl(p.x+p.d*3.4,3-F.gx,F.gx-3),y:p.y,d:-p.d}}else{g=o||{x:b.x,y:b.y,d:p.d};if(hy(g.x-p.x,g.y-p.y)>7.5)return false}
    p.tgt=g;p.take=own;m.set(p,'sink');m.say('sink',{p});return true},
  // tidal ride: a wave carries him, steered by the stick. The keeper stops it
  water(m,p,i){const[x,y]=dir(p,i);p.wx=x;p.wy=y;p.a=ang(x,y);m.set(p,'wave');add(m,p,{hit:new Set()});return true},
  // paper ball: the next shot is steered with the stick
  wind(m,p){m.pw=m.pw.filter(e=>e.k!=='wind'||e.team!==p.team);add(m,p,{fly:0});p.think=0;return true},
  // quicksand: a funnel under the rival with the ball, or in front of him
  sand(m,p,i){const b=m.b,o=b.own;let x,y;if(o&&o.team!==p.team&&!o.gk&&hy(o.x-p.x,o.y-p.y)<7.5){x=o.x+o.vx*.3;y=o.y+o.vy*.3}else{const[ux,uy]=dir(p,i),q=near(field(m,p),p.x+ux*3.4,p.y+uy*3.4);if(q&&q.d<4){x=q.q.x;y=q.q.y}else{x=p.x+ux*3.4;y=p.y+uy*3.4}}
    if(m.b.own!==p)m.set(p,'cast');add(m,p,{x:cl(x,4-F.gx,F.gx-4),y:cl(y,1.4-F.hw,F.hw-1.4),r:2.4});return true},
  // polarity: pulls the ball to him, then blasts rivals away
  iron(m,p){const b=m.b;if(b.own!==p)m.set(p,'cast');add(m,p);return true},
  // a net of roots, a wall of rocks: towards the ball, or towards the nearest rival when he has it
  tree(m,p){return wall(m,p,3.3,1.5)},stone(m,p){return wall(m,p,3.3,1.28)}};
function wall(m,p,w,h){const b=m.b,q=b.own===p||(b.own&&b.own.team===p.team)?(near(field(m,p),p.x,p.y)||{q:{x:p.x+p.d,y:p.y}}).q:b,dx=q.x-p.x,dy=q.y-p.y,L=hy(dx,dy)||1,s=Math.min(1.5,Math.max(.75,L-1.1));if(b.own!==p)m.set(p,'cast');add(m,p,{x:p.x+dx/L*s,y:p.y+dy/L*s,nx:dx/L,ny:dy/L,w,h,s0:null});return true}
export function cast(m,p,i){return p.st==='free'&&CAST[p.k]?CAST[p.k](m,p,i):false}
// the rivals: when is it a good moment. Funnel, magnet, net and wall start after a warning, so the person can pass or run away
export function ai(m,p){const b=m.b,o=b.own,mine=o===p,foe=o&&o.team!==p.team&&!o.gk&&o.st==='free'&&m.time-(o.got||0)>.5,d=foe?hy(o.x-p.x,o.y-p.y):99,G=F.gx*p.d,E=field(m,p).filter(q=>q.st!=='fall'),n=near(E,p.x,p.y)||{d:9},go={x:G-p.x,y:-p.y*.8},dg=hy(go.x,go.y),ahead=E.some(q=>(q.x-p.x)*p.d>0&&hy(q.x-p.x,q.y-p.y)<3.4);
  const ok={ice:foe&&d<7,fire:mine&&dg<11,lightning:mine&&n.d<2.3&&p.x*p.d<F.gx-7,shadow:foe&&d<7,water:mine&&ahead&&dg>5,wind:mine&&dg<9&&dg>4,sand:foe&&d<6.5,iron:foe&&d<4.2,tree:foe&&d<5&&d>1.6,stone:foe&&d<5&&d>1.6}[p.k];if(!ok)return false;
  if(p.k==='ice'||p.k==='fire'){m.power(p);return true}const L=hy(go.x,go.y)||1;if(!cast(m,p,{x:go.x/L,y:go.y/L}))return false;p.en=0;const e=m.pw.find(e=>e.p===p);if(e&&/sand|iron|tree|stone/.test(p.k))e.wait=[.9,.65,.5][m.level];m.say('pow',{p});return true}
// how the ball stands to a wall: distance in front of it, and along it
const side=(e,x,y)=>[(x-e.x)*e.nx+(y-e.y)*e.ny,(y-e.y)*e.nx-(x-e.x)*e.ny];
export function step(m,dt,inp){const b=m.b;for(const p of m.p)if(p.push>0)p.push-=dt;
  for(const e of m.pw){if(e.wait>0){e.wait-=dt;continue}e.t-=dt;const p=e.p,weak=e.team?.72:1,A=m.p.filter(q=>q.team!==e.team&&!q.gk);
    if(e.k==='lightning')for(const d of e.d){d.x=cl(d.x+d.vx*dt,-F.gx,F.gx);d.y=cl(d.y+d.vy*dt,-.5-F.hw,F.hw+.5);d.ph+=dt*1.7}
    else if(e.k==='water'){if(p.st!=='wave'){e.t=0;continue}
      for(const q of A)if(!e.hit.has(q)&&hy(q.x-p.x,q.y-p.y)<1.28+q.rad*.4){e.hit.add(q);const had=b.own===q;shove(m,q,p.x-p.wx,p.y-p.wy,4.5,1);if(had){m.st[p.team].tackles++;p.won++;take(m,p)}m.say('splash',{p,x:q.x,y:q.y})}
      if(!b.own&&!b.goal&&b.z<1.4&&hy(b.x-p.x,b.y-p.y)<1.2)take(m,p);
      if(e.t<=0||p.x*p.d>F.gx-2.6){e.t=0;m.set(p,'free')}}
    else if(e.k==='wind'){const S=b.shot;if(S&&S.p.team===e.team&&!b.own){if(!e.fly){e.fly=1;e.t=3;b.paper=1;m.say('paper',{p:S.p})}const g=S.p.d,k=m.keeper(1-e.team),i=!e.team&&inp&&!inp.auto?inp:{x:0,y:e.team&&Math.abs(b.x)>F.gx-8?(Math.sign((k.y>0?-1:1)*1.35-b.y)*.45):0};b.vy+=i.y*30*dt;b.vy=cl(b.vy,-9,9);b.ay=0;b.vz=cl(b.vz+(.95-b.z)*7*dt,-2.2,2.2);if(b.vx*g<11)b.vx=g*11}else if(e.fly)e.t=0}
    else if(e.k==='sand'){const u=e.T-e.t,k=cl(u/.35)*cl(e.t/.3);
      for(const q of A){const dx=e.x-q.x,dy=e.y-q.y,d=hy(dx,dy);if(d>e.r)continue;const v=Math.min(d/dt,1.9*k*weak);q.x+=dx/(d||1)*v*dt;q.y+=dy/(d||1)*v*dt;q.slow=Math.max(q.slow,.12);q.sunk=.15;q.in=(q.in||0)+dt;if(b.own===q&&!b.held&&q.in>(e.team?.95:.45)){m.loose(q,dx*.6,dy*.6);q.no=1;m.st[e.team].tackles++;p.won++;m.say('swallow',{p,x:e.x,y:e.y})}}
      if(!b.own&&!b.shot&&!b.to&&b.z<.6){const dx=e.x-b.x,dy=e.y-b.y,d=hy(dx,dy);if(d<e.r){const s=Math.exp(-dt*3);b.vx=b.vx*s+dx*3*dt*k*3;b.vy=b.vy*s+dy*3*dt*k*3}}
      if(e.t<=0)for(const q of A)q.in=0}
    else if(e.k==='iron'){if(!e.on){e.on=1;e.pull=!b.held&&b.own!==p&&!(b.own&&b.own.team===p.team)&&hy(b.x-p.x,b.y-p.y)<(e.team?4.5:5.5);if(e.pull&&b.own){const v=b.own;m.loose(v,0,0);v.no=1.1;v.slow=.5;m.st[p.team].tackles++;p.won++}}
      if(e.pull&&!b.own){const dx=p.x-b.x,dy=p.y-b.y,d=hy(dx,dy)||1,v=cl(d*4,6,15);b.vx=dx/d*v;b.vy=dy/d*v;b.vz=cl((.35-b.z)*5,-4,4);b.shot=null;b.to=p;b.age=9;for(const q of A)q.no=Math.max(q.no,.1);if(d<.95){take(m,p);e.pull=false}}else e.pull=e.pull&&!b.own;
      if(e.t<=0){m.say('blast',{p});for(const q of A)if(hy(q.x-p.x,q.y-p.y)<3.4*weak)shove(m,q,p.x,p.y,8.5*weak,1.1*weak)}}
    else if(e.k==='tree'||e.k==='stone'){const up=e.T-e.t>.22;if(up&&!b.goal){const o=b.own,[s,a]=side(e,b.x,b.y),was=e.s0;e.s0=s;
        if(was!==null&&!b.held&&was*s<=0&&Math.abs(a)<e.w/2&&b.z<e.h&&!(o?o.team===e.team:(b.last&&b.last.team===e.team))){
          if(e.k==='stone'){if(o)m.loose(o,0,0),o.no=.8;const f=was>=0?1:-1,v=Math.max(5,hy(b.vx,b.vy)*.45);b.x=e.x+e.nx*f*.3-e.ny*a;b.y=e.y+e.ny*f*.3+e.nx*a;b.vx=e.nx*f*v;b.vy=e.ny*f*v;b.vz=1.5;b.shot=null;b.comet=0;b.to=null;b.soft=0;b.last=p;e.s0=f*.3;m.say('wallhit',{p,x:b.x,y:b.y})}
          else if(o||b.z>.5||hy(b.vx,b.vy)<17){if(o)o.no=.9,o.slow=.5;const T=m.p.filter(q=>q.team===e.team&&!q.gk),q=T.sort((x,y)=>hy(x.x-b.x,x.y-b.y)-hy(y.x-b.x,y.y-b.y)-(x===m.act?2:0)+(y===m.act?2:0))[0],dx=q.x-b.x,dy=q.y-b.y,d=hy(dx,dy)||1;m.loose(p,dx/d*(5+d*.6),dy/d*(5+d*.6),1.2);b.to=q;b.last=p;p.won++;m.st[p.team].tackles++;for(const f of T)f.en=Math.min(100,f.en+(f===p?0:15));e.t=Math.min(e.t,.6);m.say('netcatch',{p,x:b.x,y:b.y})}}}
      if(up)for(const q of A){const[s,a]=side(e,q.x,q.y);if(Math.abs(a)<e.w/2&&Math.abs(s)<q.rad+.2){const f=s>=0?1:-1,k=q.rad+.2-Math.abs(s);q.x+=e.nx*f*k;q.y+=e.ny*f*k;q.sp=null}}}}
  if(m.pw.some(e=>e.t<=0)){for(const e of m.pw)if(e.t<=0)m.say('powEnd',{p:e.p,k:e.k});m.pw=m.pw.filter(e=>e.t>0)}}
function take(m,p){const b=m.b;b.prev=b.last&&b.last.team===p.team&&b.last!==p?b.last:null;b.own=p;b.held=false;b.last=p;b.to=null;b.shot=null;b.spot=null;b.comet=0;b.soft=0;p.got=m.time;m.say('take',{p})}
// the two nearest rivals run after Thunder's copies, the third one is not fooled
export function decoy(m,p){const e=m.pw.find(e=>e.k==='lightning'&&e.team!==p.team&&e.t<e.T-.2);if(!e)return null;const L=m.p.filter(q=>q.team===p.team&&!q.gk).sort((a,b)=>hy(a.x-e.p.x,a.y-e.p.y)-hy(b.x-e.p.x,b.y-e.p.y)).slice(0,2),i=L.indexOf(p);return i<0?null:e.d[i]}
