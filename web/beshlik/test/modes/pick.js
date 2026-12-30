// TEST ONLY (Sardorjon, 2026-12-30: "2 sec pick one options during game on important points?" then "Add it to test").
// At a big moment the match slows down and you have 2 seconds to pick one of three: your hero's power, or one of two normal moves.
// Too slow: a weak normal move. At most 3 a match. Only in the hidden test copy of the game (build.py patches game.js there).
// Moments: one on one with the keeper, the last seconds with the ball near the rival goal, a rival breaking through on your goal.
// The game has no free kicks, so that moment is left out.
import {F} from './sim.js';import {NAME,POW} from './hud.js';import {sfx} from './sfx.js';import {pickCSS,pickHTML} from './pickui.js';import {PI_} from './pickicons.js';
const hy=Math.hypot,TIME=2,SLOW=.08,MAX=3,GAP=9;
let el=null,cur=null;const PK={w:0};window.PK=PK;
function ui(){if(el)return el;const s=document.createElement('style');s.textContent=pickCSS;document.head.appendChild(s);el=document.createElement('div');el.id='pk';el.style.display='none';
 const stop=e=>{e.stopPropagation()};for(const k of['touchstart','touchmove','touchend','mousedown','mouseup','pointerup','pointermove','click'])el.addEventListener(k,stop,{passive:true});
 el.addEventListener('pointerdown',e=>{e.stopPropagation();const c=e.target.closest('.card');if(c&&cur&&cur.pick<0){e.preventDefault();cur.pick=+c.dataset.i}});
 addEventListener('keydown',e=>{if(cur&&cur.pick<0&&'123'.includes(e.key)){cur.pick=+e.key-1;e.stopPropagation()}},true);document.body.appendChild(el);return el}
const field=(m,t)=>m.p.filter(q=>q.team===t&&!q.gk&&!q.off);
function moment(m){const b=m.b,o=b.own;if(!o||o.gk||m.phase!=='play'||m.demo||m.train||m.auto)return null;
 if(o.team===0&&o===m.act){const k=m.keeper(1);
  const free=!field(m,1).some(q=>q.x>o.x-.2&&Math.abs(q.y-o.y)<3.6&&hy(q.x-o.x,q.y-o.y)<7);
  if(o.x>9.2&&Math.abs(o.y)<7&&free&&k&&k.x>13)return{kind:'one',p:o};
  if(!m.golden&&m.clock<5.5&&m.clock>.8&&o.x>3)return{kind:'last',p:o};return null}
 if(o.team===1&&o.x<-8.5&&Math.abs(o.y)<8&&!field(m,0).some(q=>q.x<o.x+.2&&Math.abs(q.y-o.y)<3)){const p=field(m,0).sort((a,c)=>hy(a.x-o.x,a.y-o.y)-hy(c.x-o.x,c.y-o.y))[0];if(p&&hy(p.x-o.x,p.y-o.y)<9)return{kind:'def',p,o}}return null}
function cards(c){const p=c.p,P=POW[p.k]||['Power','','',''],art=window.IMGS&&window.IMGS[p.k+'_stand'];
 const pw={name:P[0],desc:c.kind==='def'?'Use it now on him':P[2],art};
 return c.kind==='def'?[pw,{name:'Slide tackle',desc:'Win the ball, risky',icon:PI_['sneaker-move']},{name:'Block',desc:'Stand in his way',icon:PI_['shield-chevron']}]
  :[pw,{name:'Chip',desc:'Lift it over the keeper',icon:PI_['arrow-bend-right-up']},{name:'Low shot',desc:'Hard, into the far corner',icon:PI_.target}]}
function show(c){const n=NAME[c.p.k]?NAME[c.p.k][0]:'Your hero',r=c.o&&NAME[c.o.k]?NAME[c.o.k][0]:'A rival';
 c.html={el:c.p.k,bolt:PI_.lightning,cards:cards(c),
  title:c.kind==='one'?'1 on 1 with the keeper':c.kind==='last'?'Last seconds!':r+' breaks through',
  sub:c.kind==='def'?'He runs at your goal. Stop him.':c.kind==='last'?'One more chance. Pick a move.':'Time slows down. Pick a move.',
  miss:c.kind==='def'?'Too slow: '+r+' runs past '+n:'Too slow: '+n+' takes a weak shot at the keeper'};
 const e=ui();e.classList.remove('out');e.style.display='';e.innerHTML=pickHTML({...c.html,t:TIME});c.ring=e.querySelector('.tmr .ring');c.num=e.querySelector('.tmr b')}
function hide(){if(!el)return;el.classList.add('out');setTimeout(()=>{if(!cur||cur.done){el.style.display='none';el.innerHTML=''}},260)}
const far=(m,p)=>{const k=m.keeper(1);return(k&&k.y>p.y?-1:1)*(F.gw-.36)};
const toward=(p,x,y,cap)=>{const dx=x-p.x,dy=y-p.y,L=hy(dx,dy);if(L<1e-3)return;const s=Math.min(cap,L)/L;p.x+=dx*s;p.y+=dy*s};
function act(m,c,i){const p=c.p,b=m.b;sfx.play(i<0?'no':'ui');
 if(c.kind!=='def'){if(b.own!==p)return;
  if(i===0){p.en=100;m.power(p,{x:1,y:0});c.after={t:.22,f:()=>{if(b.own===p&&p.st!=='shot')m.shoot(p,far(m,p),.72,false)}}}
  else if(i===1)m.shoot(p,far(m,p)*.55,1.0,false);
  else if(i===2)m.shoot(p,far(m,p),.55,false);
  else{const k=m.keeper(1);m.shoot(p,k?k.y*.5:0,.18,false)}}
 else{const o=c.o;if(b.own!==o)return;const v={x:o.x-p.x,y:o.y-p.y};
  if(i===0){p.en=100;m.power(p,v)}
  else if(i===1){const L=hy(v.x,v.y);if(L>1.6)toward(p,o.x,o.y,Math.min(L-1.3,2.4));m.tackle(p,{x:o.x-p.x,y:o.y-p.y})}
  else if(i===2){const gx=-F.gx-o.x,gy=-o.y,L=hy(gx,gy)||1;toward(p,o.x+gx/L*1.2,o.y+gy/L*1.2,2.6);o.slip=Math.max(o.slip||0,.4);o.vx*=.3;o.vy*=.3}}}
// called every frame from play(): returns the dt the match should use
PK.tick=(m,inp,dt,rdt)=>{const S=m._pk||(m._pk={n:0,next:(m.rl&&m.rl.len||F.len)-6});
 if(cur&&cur.m!==m){cur=null;PK.w=0;hide()}
 if(cur&&!cur.done){cur.t-=rdt;const t=Math.max(0,cur.t),pk=cur.pick;
  if(cur.ring){const f=t/TIME;cur.ring.style.background=`conic-gradient(${t<.7?'#ff3d3d':'#ffd21e'} ${f*360}deg,rgba(255,255,255,.14) 0)`;cur.num.textContent=t.toFixed(1)}
  const gone=cur.kind==='def'?m.b.own!==cur.o:m.b.own!==cur.p;
  if(pk>=0||t<=0||gone||m.phase!=='play'){cur.done=1;if(!gone&&m.phase==='play')act(m,cur,pk>=0?pk:-1);hide()}
  PK.w=Math.min(1,PK.w+rdt*5);return cur.done?dt:dt*SLOW}
 if(cur&&cur.done){if(cur.after){cur.after.t-=dt;if(cur.after.t<=0){cur.after.f();cur.after=null}}PK.w=Math.max(0,PK.w-rdt*2.5);if(PK.w===0&&!cur.after)cur=null;return dt}
 if(S.n>=MAX||m.clock>S.next)return dt;const c=moment(m);if(!c)return dt;
 S.n++;S.next=m.clock-GAP;cur={...c,m,t:TIME,pick:-1,done:0};if(c.kind==='def')m.act=c.p;sfx.play('ready');show(cur);PK.w=Math.max(PK.w,.01);return dt*SLOW};
export {PK};
