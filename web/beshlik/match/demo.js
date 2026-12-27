// demo.js: "Watch" on a hero's page (user, 2026-12-26: "their power, is it showing on watch section?"). Not a video: a short scene on the real pitch with the real rules, effects and sounds, so it is always sharp and always up to date.
// begin(m,k) puts the players in place, step() plays the script and returns true at the end, view() says where the camera looks
import {F} from './sim.js';
const hy=Math.hypot,PI=Math.PI,cl=(x,a=0,b=1)=>x<a?a:x>b?b:x;
// h: the hero, r: rivals, own: who has the ball, at: second of the power, go: what the hero's thumb does after it, end: length
const SC={
  ice:{h:[3.2,-1.6],r:[[10.2,.3],[11.6,-2.4]],own:'r',run:.95,at:.75,go:'ball',end:3.7},
  fire:{h:[2.8,-1.6],r:[[10.6,1.9]],own:'h',at:.8,shot:1.35,ty:1.5,end:4.4,miss:1},
  lightning:{h:[0.8,-.7],r:[[6,-.5],[8.6,1.9]],own:'h',run:.75,at:1.0,go:'goal',shot:1.85,ty:-1.45,end:5.2,miss:1},
  water:{h:[0.4,-.4],r:[[5.3,-.1],[7.6,-.7],[6.6,2.2]],own:'h',run:.45,at:.8,go:'goal',shot:1.75,ty:1.45,end:4.8,miss:1},
  wind:{h:[4.4,-3.0],r:[[9,-1.5]],own:'h',at:.7,shot:1.0,ty:.4,end:4.4,miss:1,curve:1},
  sand:{h:[2.8,-1.7],r:[[9,.2],[9.4,2.3]],own:'r',run:.7,at:.8,go:'ball',end:3.8},
  shadow:{h:[2.6,-1.9],r:[[8.2,.2]],own:'r',run:.5,at:.8,go:'goal',end:3.5},
  iron:{h:[3.6,-.4],r:[[8,.5],[8.4,-1.8],[6.6,2.2]],own:'r',run:.55,at:.85,go:'stay',end:3.3},
  tree:{h:[3.4,-.5],r:[[10.4,.0],[11.4,-2.3]],own:'r',run:.95,at:.40,go:'ball',end:3.3},
  stone:{h:[4,-.2],r:[[9.8,.2],[10.6,2.2]],own:'r',run:.3,at:.6,rshot:1.25,go:'ball',end:3.4}};
export function begin(m,k){const s=SC[k],b=m.b,h=m.p[0],T=m.train={demo:1,i:-1,t:0,s,cast:0,shot:0,h,e:0};m.demo=T;m.phase='play';m.pt=0;m.calm=0;
  m.poke=()=>{};m.win1=()=>0;const keep=m.keep.bind(m);m.keep=(q,dt)=>q.off||!b.shot?{x:0,y:0,face:-PI/2}:keep(q,dt);
  m.brain=p=>{if(p.off||p.team===0)return{x:0,y:0};const g=b.own===p?{x:-1,y:-p.y*.10,k:s.run}:s.own==='r'?{x:-1,y:-p.y*.06,k:(s.run||.5)*.95}:{x:h.x-p.x,y:h.y-p.y,k:s.run||.35},q=hy(g.x,g.y)||1;return q<1.1&&b.own!==p&&s.own!=='r'?{x:0,y:0,face:m.aimAt(p,h.x,h.y)}:{x:g.x/q,y:g.y/q,k:g.k}};
  for(const p of m.p){p.off=true;p.en=0;p.call=false;p.no=0}const put=(p,x,y)=>{p.x=x;p.y=y;p.vx=p.team?-2:2;p.vy=0;p.a=p.team?-PI/2:PI/2;p.off=false;p.st='free';p.t=0;p.cd=0;p.no=0;p.slow=0;p.stam=1;p.charge=0};
  put(h,...s.h);s.r.forEach((q,i)=>put(m.p[4+i],...q));if(s.miss)put(m.p[7],F.gx-1.4,0);const o=s.own==='h'?h:m.p[4];Object.assign(b,{x:o.x+.5*o.d,y:o.y,z:F.br,vx:0,vy:0,vz:0,own:o,last:o,prev:null,to:null,shot:null,held:false,goal:0,out:0,spot:null});m.lt=o.team;m.act=h}
export function step(m,inp,dt){const T=m.demo,s=T.s,b=m.b,h=T.h;T.t+=dt;m.clock=60;m.act=h;let i=0;for(const p of m.p)if(p.off){p.x=-34-3*i++;p.y=0;p.vx=p.vy=0;p.no=9}
  let x=0,y=0;const to=(X,Y)=>{const q=hy(X-h.x,Y-h.y);if(q>.5){x=(X-h.x)/q;y=(Y-h.y)/q}};
  if(!T.cast){if(s.own==='h'){x=.8}else if(s.go!=='stay')x=.35}else if(!T.shot){if(s.go==='ball'){const q=b.own;if(!q)to(b.x,b.y);else if(q!==h)to(q.x-1.5,q.y);else x=.8}else if(s.go==='goal'){x=1;y=-h.y*.05}}
  if(s.curve&&b.shot){const u=cl((b.x-F.gx+11)/9),Y=u<.5?-4.6:1.5;y=cl((Y-b.y)*(u<.5?.35:1.1),-1,1)}
  inp.x=x;inp.y=y;
  if(!T.cast&&T.t>=s.at&&h.st==='free'){h.en=100;m.power(h,s.own==='h'?{x:1,y:0}:null);if(h.en<100){T.cast=T.t;m.say('cam')}}
  if(T.cast&&s.shot&&!T.shot&&T.t>=s.shot&&b.own===h&&h.st==='free'){T.shot=T.t;m.shoot(h,s.ty,.55,0)}
  if(s.rshot&&!T.shot&&T.t>=s.rshot&&b.own===m.p[4]){T.shot=T.t;m.shoot(m.p[4],0,.35,0)}
  if(s.miss&&b.shot){b.shot.save=false;m.p[7].no=.2}if(m.phase==='goal'&&!T.goal)T.goal=T.t;
  return T.t>=(T.goal?T.goal+2.0:s.end)||T.t>7}
// camera: beside and a little behind him, close; it follows a shot to the goal. tall: the phone is held upright
export function view(m,tall){const T=m.demo,b=m.b,h=T.h,s=T.s,far=T.shot&&s.own==='h',f=far?cl((T.t-T.shot-.25)/.5):0,r=m.p[4],cx=s.own==='r'&&!r.off?h.x*.55+cl(r.x,h.x-3,h.x+6)*.45:h.x+1.6,X=cx+(Math.min(b.x,F.gx-.8)-cx)*f*.8,Y=(h.y+b.y)/2*(1-f)+b.y*.5*f,d=tall?6.4:4.3;
  return tall?[[X-d,Y-1.6,3.4],[X+.9,Y,.55],50]:[[X-2.9-f*1.6,Y-d+f*.5,1.95+f*.5],[X+.5,Y,.80],41]}
