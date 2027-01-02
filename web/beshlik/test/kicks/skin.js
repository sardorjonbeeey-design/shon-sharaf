// skin.js: every mode has its own world on the glass too: letters, score, start and end page (user, 2027-01-02: "give differ vibe for each mode from UI/UX side")
// (user, 2027-01-03: "Should be differ but game style!") One strong game base for all: fat outlined letters, thick buttons with a lip, solid panels. Only colour, material and effects change:
// sup gold show | 1v1 graffiti | pen spotlight and a pulse | keep eyelids, stone, cracked glass | free sea wave and wood | surv neon and power
import {t} from './hud.js';
const B=document.body,$=q=>document.querySelector(q);let md='',old='',T=null,tm=0;
export const get=()=>md;
export function set(k){if(k===md)return;md=k;if(k)B.dataset.md=k;else delete B.dataset.md;if(k!=='keep')heal();if(k!=='pen')pulseOff();if(!k){old='';gone()}}
const gone=()=>{clearTimeout(tm);if(T){T.remove();T=null}};
const box=(html,ms)=>{gone();T=document.createElement('div');T.id='tt';T.className='s';T.innerHTML=html;B.append(T);if(ms)tm=setTimeout(go,ms)};
export const go=()=>{if(!T)return;const q=T;T=null;q.classList.add('x');setTimeout(()=>q.remove(),520)};
// the start of a mode. The second time in a row it is short or left out, nobody wants to wait
export function title(k){const again=old===k;old=k;const q=window.SHOT?1:1;
 if(k==='keep')return box(`<i class="ld a"></i><i class="ld b"></i>${again?'':`<div><small>${t('You are','Вы')}</small><b>${t('STONE','КАМЕНЬ')}</b></div>`}`,again?60:1250*q);
 if(k==='surv')return box(`<div><b>${t('Survival','Выживание')}</b><u><i></i></u><small>${t('Score to keep the power on!','Забивайте, чтобы не погас свет!')}</small></div>`,9000);
 if(again)return;
 if(k==='sup')return box(`<div><b>${t('Super match','Супер-матч')}</b><small>${t('Fill the bar. Burn the stadium.','Заполните шкалу. Подожгите стадион.')}</small></div>`,9000);
 if(k==='pen')return box(`<div><b>${t('Penalty duel','Серия пенальти')}</b><svg viewBox="0 0 400 60"><path pathLength="1" d="M0 30H120l8-7 8 7h10l7 9 12-37 12 52 8-24h14l10-9 11 9H400"/></svg><small>${t('Keep calm. Score.','Спокойно. Забивайте.')}</small></div>`,1700);
 if(k==='free')return box(`<svg class="wv" viewBox="0 0 1000 120" preserveAspectRatio="none"><path d="M0 60Q60 0 125 60T250 60T375 60T500 60T625 60T750 60T875 60T1000 60V120H0z"/></svg><div><b>${t('Free kicks','Штрафные')}</b><small>${t('Beach Cup','Пляжный кубок')}</small></div>`,1300);
 if(k==='1v1')return box(`<div><b>${t('Street','Уличная')}</b><b class="z">${t('duel','дуэль')}</b><small>${t('One on one. No mercy.','Один на один. Без пощады.')}</small></div>`,1350)}
// ------------------------------------------------------------ cracked glass: every ball that gets past you leaves a crack where it went. Three cracks and you see nothing
let CR=null;export function crack(x,y,n){if(!CR){CR=document.createElementNS('http://www.w3.org/2000/svg','svg');CR.id='crk';CR.setAttribute('class','s');const h=$('#hh');(h||B).prepend(CR)}const W=B.classList.contains('rot')?innerHeight:innerWidth,H=B.classList.contains('rot')?innerWidth:innerHeight;CR.setAttribute('viewBox',`0 0 ${W} ${H}`);x=Math.min(W*.88,Math.max(W*.12,x));y=Math.min(H*.85,Math.max(H*.15,y));
 const R=Math.random,S_=Math.min(W,H)*(n>1?.62:.44),rays=11,P=[],A=[];for(let i=0;i<rays;i++){const a=i/rays*6.283+(R()-.5)*.35,L=S_*(.55+.65*R()),pts=[[x,y]];let b=a;for(let j=1;j<=5;j++){b+=(R()-.5)*.34;const q=pts[j-1];pts.push([q[0]+Math.cos(b)*L/5,q[1]+Math.sin(b)*L/5])}P.push(pts);if(R()<.6){const q=pts[2],c=a+(R()<.5?-1:1)*.7;A.push(`M${q.map(v=>v.toFixed(1))}L${(q[0]+Math.cos(c)*L*.3).toFixed(1)},${(q[1]+Math.sin(c)*L*.3).toFixed(1)}`)}}
 const d=P.map(p=>'M'+p.map(q=>q.map(v=>v.toFixed(1)).join()).join('L')).join(''),ring=j=>P.map((p,i)=>{const q=P[(i+1)%rays];return R()<.78?`M${p[j].map(v=>v.toFixed(1))}L${q[j].map(v=>v.toFixed(1))}`:''}).join('');
 CR.insertAdjacentHTML('beforeend',`<g><circle cx="${x}" cy="${y}" r="${S_*.05}" class="h"/><path class="w" d="${d+ring(1)+ring(2)+A.join('')}"/><path class="l" d="${d+ring(1)+ring(2)+A.join('')}"/></g>`)}
export function heal(){if(CR){CR.remove();CR=null}}
// ------------------------------------------------------------ the pulse of the Penalty duel: it gets faster when it matters
let CV=null,x2=null,hist=[],beat=9,bpm=66,last=-1;const qrs=u=>u<0||u>.42?0:u<.06?.16*Math.sin(u/.06*3.14):u<.10?-.18:u<.14?1:u<.18?-.42:u<.24?0:.26*Math.sin((u-.24)/.18*3.14);
export function pulse(per){beat=0;const b=Math.round(60/per);if(b!==bpm){bpm=b;const e=$('#ecg b');if(e)e.textContent=b}}
export function pulseOn(h){const e=document.createElement('div');e.id='ecg';e.innerHTML=`<canvas width="360" height="88"></canvas><b>${bpm}</b>`;h.append(e);CV=e.firstChild;x2=CV.getContext('2d');hist=new Array(120).fill(0)}
function pulseOff(){CV=null}
export function tick(dt){if(!CV||!CV.isConnected)return;beat+=dt;last+=dt;if(last<1/45)return;last=0;hist.push(qrs(beat));hist.shift();const c=x2;c.clearRect(0,0,360,88);c.lineWidth=4;c.lineJoin='round';const g=c.createLinearGradient(0,0,360,0);g.addColorStop(0,'#ffffff00');g.addColorStop(.7,'#ffffffb0');g.addColorStop(1,'#fff');c.strokeStyle=g;c.beginPath();hist.forEach((v,i)=>c.lineTo(i*2.95,56-v*46));c.stroke();c.fillStyle='#ff2a48';c.beginPath();c.arc(352,56-hist[119]*46,5.5,0,7);c.fill()}
// ------------------------------------------------------------ a photo for the postcard: small copy of the picture that is on the glass right now
let pho=null,phv=-1;export const photo=(R,v)=>{if(v<=phv)return;try{const s=R.domElement,c=document.createElement('canvas');c.width=480;c.height=270;const k=Math.max(480/s.width,270/s.height),rot=s.height>s.width;if(rot)return;c.getContext('2d').drawImage(s,(480-s.width*k)/2,(270-s.height*k)/2,s.width*k,s.height*k);pho=c.toDataURL('image/jpeg',.82);phv=v}catch(e){}},noPhoto=()=>{pho=null;phv=-1};
// dress the end page: what CSS alone cannot do
export function dress(){const e=$('#page .k_end');if(!e||!md)return;if(md==='free'&&!e.querySelector('.ph')){e.insertAdjacentHTML('afterbegin',`<figure class="ph"><img src="${pho||KPIC.free}" alt=""><figcaption>${pho?t('BEST GOAL','ЛУЧШИЙ ГОЛ'):t('TRY AGAIN','ЕЩЁ РАЗ')}</figcaption></figure>`)}}
new MutationObserver(dress).observe(document.documentElement,{childList:true,subtree:true});
