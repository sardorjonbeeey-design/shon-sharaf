// panel.js: only in the private defence test (build.py beside it). Shows which of the four configurations is played, lets the tester change it, and counts what happened in each match.
// The rules read globalThis.AB = {a,b}. A choice made in the menu or in the pause counts from the next match, never in the middle of one.
import {Match} from './sim.js';
const AB=globalThis.AB=globalThis.AB||{a:0,b:0},KEY='rbdef1',N=['Original','A only','B only','A + B'],W=['Today\'s game, nothing changed','A: no duel bonus while you press nothing','B: PRESS follows the ball 0.25 s late','Both changes'],LV=['Easy','Normal','Hard'];
let st={w:0,log:[]};try{const s=JSON.parse(localStorage.getItem(KEY));if(s&&Array.isArray(s.log))st=s}catch(e){}
const keep=()=>{try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}},now=()=>AB.a+2*AB.b,use=()=>{AB.a=st.w&1;AB.b=st.w>>1};use();
let cur=null,r=null;const step=Match.prototype.step;
Match.prototype.step=function(dt,i){
  if(this!==cur){cur=this;use();r=this.auto||this.train?null:{c:now(),l:this.level,d:0,p:0,n:0,s:0,t:0,a:0,h:0};paint()}
  const n=this.ev.length,o=this.b.own,ours=o&&o.team===0,live=this.phase==='play',hand=!ours&&live&&(i.tap||i.pass),who=this.act;
  if(r&&live&&o&&o.team===1&&!o.gk){r.d+=dt;if(i.sprint)r.p+=dt}
  const out=step.call(this,dt,i);if(!r)return out;
  for(const e of this.ev.slice(n)){if(e.t==='nick'&&e.p===who&&e.duel)r.n++;else if(e.t==='steal'&&e.p.team===0)r.s++;else if(e.t==='slide'&&e.p===who)r.t++;else if(e.t==='switch'&&e.auto)r.a++}
  if(hand&&this.act!==who)r.h++;
  if(this.phase==='end'){const x=r;r=null;st.log.unshift({c:x.c,l:x.l,g:this.score.join(':'),p:Math.round(100*x.p/(x.d||1)),n:x.n,s:x.s,t:x.t,a:x.a,h:x.h});st.log.length=Math.min(st.log.length,40);keep();paint()}
  return out};
const el=(t,c)=>{const e=document.createElement(t);e.className=c;return e},css=el('style','');
css.textContent=`#abx{position:fixed;z-index:40;left:50%;top:calc(6px + var(--st,0px));transform:translateX(-50%);height:44px;padding:0 16px;border:0;border-radius:22px;background:#F99C38;color:#1A1003;font:800 14px R,sans-serif;white-space:nowrap}
#abx.in{left:calc(12px + var(--sl,0px));top:calc(12px + var(--st,0px));transform:none;pointer-events:none;height:26px;padding:0 10px;font-size:12px;line-height:26px;opacity:.9}
#abp{position:fixed;inset:0;z-index:41;background:#0E1536;color:#fff;overflow:auto;-webkit-overflow-scrolling:touch;touch-action:pan-y;padding:calc(14px + var(--st,0px)) 16px 24px;font:600 14px/1.35 R,sans-serif}#abp[hidden]{display:none}#abp h2{font:900 italic 22px R,sans-serif;margin:0 0 4px}#abp p{margin:0 0 10px;color:#C6D6FF}
#abp .o{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:0 0 12px}#abp button{min-height:52px;border:0;border-radius:12px;background:#232D5E;color:#fff;font:700 14px/1.25 R,sans-serif;text-align:left;padding:8px 12px}#abp button small{display:block;font-weight:600;font-size:12px;opacity:.85}#abp button.on{background:#F99C38;color:#1A1003}
#abp .x{float:right;min-height:44px;text-align:center;background:#fff;color:#1A2248}#abp table{width:100%;border-collapse:collapse;font-size:12.5px}#abp td,#abp th{text-align:left;padding:5px 6px;border-bottom:1px solid #ffffff22}#abp .t{overflow-x:auto}`;
const chip=el('button',''),pan=el('div','');chip.id='abx';pan.id='abp';pan.hidden=true;
const inMatch=()=>!!window.G&&G.mode==='match'&&!document.querySelector('#page button');
function paint(){const c=inMatch();chip.className=c?'in':'';const t='TEST: '+N[c?now():st.w];if(chip.textContent!==t)chip.textContent=t;if(!pan.hidden)list()}
function list(){pan.innerHTML=`<button class="x" data-x>Close</button><h2>Defence test</h2><p>Your choice counts from the next match.</p><div class="o">${N.map((n,i)=>`<button data-c="${i}" class="${i===st.w?'on':''}">${n}<small>${W[i]}</small></button>`).join('')}</div>${st.log.length?`<div class="t"><table><tr>${['Version','Level','Score','PRESS held','Won by body','Tackles won','Switches: game','Switches: you'].map(x=>`<th>${x}</th>`).join('')}</tr>${st.log.map(m=>`<tr>${[N[m.c],LV[m.l],m.g,m.p+'%',m.n,m.s+' of '+m.t,m.a,m.h].map(x=>`<td>${x}</td>`).join('')}</tr>`).join('')}</table></div>`:'<p>Finished matches will be listed here.</p>'}`}
for(const e of['pointerdown','touchstart','mousedown'])for(const x of[chip,pan])x.addEventListener(e,q=>q.stopPropagation());
chip.addEventListener('click',()=>{pan.hidden=false;list()});
pan.addEventListener('click',q=>{const b=q.target.closest('button');if(!b)return;if('x'in b.dataset)pan.hidden=true;else{st.w=+b.dataset.c;keep();list()}paint()});
document.head.append(css);document.body.append(chip,pan);paint();setInterval(paint,250);
