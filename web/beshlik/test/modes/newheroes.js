// newheroes.js (TEST COPY ONLY, user 2026-12-31 "Built"): the 7 new heroes, ready for later, only on the test link.
// A new hero takes over one of your three field places: he plays in that hero's body, tinted in his own colour (no new 3D models, no paid credits),
// and his power button fires his own power. Charging is the same as the live game (user, 2026-12-31). Rivals keep the normal heroes.
// All seconds and amounts below are first guesses.
import {Match,F} from './sim.js';
const hy=Math.hypot,ang=(x,y)=>Math.atan2(x,-y),cl=(x,a,b)=>x<a?a:x>b?b:x;
export const NEW={
  pharaoh:{n:['Golden Pharaoh','Золотой фараон'],p:['Golden Touch: nobody can take the ball from him for 5 s','Золотое касание: 5 с мяч у него не отнять'],c:0xffd060},
  dragon:{n:['Crystal Dragon-boy','Кристальный дракон'],p:['Crystal Twin: a fake ball fools the rivals for 2.5 s','Кристальный двойник: 2,5 с соперники бегут за ложным мячом'],c:0x9ff0ff},
  luna:{n:['Luna Knight','Лунный рыцарь'],p:['Moon Gravity: the ball floats for 6 s','Лунная гравитация: 6 с мяч летает'],c:0xc8d0ff},
  panda:{n:['Samurai Panda','Самурай-панда'],p:["Spirit Gift: fills a team-mate's power",'Дар духа: заполняет силу партнёра'],c:0xd8d8d8},
  astro:{n:['Cosmic Astronaut','Космонавт'],p:['Time Stop: the clock stops for 6 s, ball back to the middle','Стоп-время: часы стоят 6 с, мяч в центр'],c:0xeef4ff},
  fox:{n:['Lightning Fox','Молниеносный лис'],p:["Power Thief: takes the fullest rival power and gives it to a team-mate",'Вор силы: забирает силу соперника и отдаёт партнёру'],c:0xffa040},
  viking:{n:['Thunder Viking','Громовой викинг'],p:['War Cry: all rivals stop and turn to him for 2 s','Боевой клич: 2 с соперники стоят и смотрят на него'],c:0xa0c8ff}};
const T_={pharaoh:5,dragon:2.5,luna:6,astro:6,viking:2},G0=F.g,LOW=4.5;
// which new hero plays in which place: {base hero key: new key}, kept apart from the normal team so the live game never sees it
export const pick=()=>{try{return(typeof localStorage!=='undefined'&&JSON.parse(localStorage.rb_new||'{}'))||{}}catch(e){return{}}};
const field=(m,p,mine)=>m.p.filter(q=>!q.gk&&(mine?q.team===p.team&&q!==p:q.team!==p.team));
const CAST={
  pharaoh(m,p){p.safe=m.time+T_.pharaoh;return true},
  dragon(m,p){const b=m.b,a=Math.atan2(b.vy||p.vy||0,b.vx||p.vx||1)+(m.rnd()<.5?1:-1)*1.1;m.fake={x:b.x,y:b.y,vx:Math.cos(a)*7,vy:Math.sin(a)*7,t:T_.dragon};for(const q of field(m,p))if(hy(q.x-p.x,q.y-p.y)<10){q.no=Math.max(q.no,T_.dragon);q.slow=Math.max(q.slow,.8);q.fk=T_.dragon}return true},
  luna(m){m.luna=T_.luna;return true},
  panda(m,p){const L=field(m,p,1).filter(q=>q.en<100).sort((a,b)=>a.en-b.en);if(!L.length)return false;L[0].en=100;m.say('gift',{p,to:L[0]});return true},
  astro(m,p){m.frz=T_.astro;const b=m.b;m.loose(p,0,0,0);Object.assign(b,{x:0,y:0,z:F.br,vx:0,vy:0,vz:0});return true},
  fox(m,p){const R=field(m,p).sort((a,b)=>b.en-a.en)[0];if(!R||R.en<15)return false;const n=R.en;R.en=0;const L=field(m,p,1).sort((a,b)=>a.en-b.en)[0];if(L)L.en=Math.min(100,L.en+n);m.say('stole',{p,from:R,n});return true},
  viking(m,p){m.vk={p,t:T_.viking};return true}};
const power0=Match.prototype.power;
Match.prototype.power=function(p,i){if(!p.nk)return power0.call(this,p,i);if(p.en<100||this.phase!=='play')return this.say('nopower');if(CAST[p.nk](this,p,i)){p.en=0;this.say('npow',{p,nk:p.nk})}else this.say('nopower',{why:1})};
const step0=Match.prototype.step;
Match.prototype.step=function(dt,i){
  if(!this.nkSet){this.nkSet=1;F.g=G0;const P=globalThis.NEWPICK||pick();if(!this.auto&&!this.train)for(const p of this.p)if(p.team===0&&!p.gk&&NEW[P[p.k]])p.nk=P[p.k]}
  const b=this.b,c0=this.clock,n0=this.ev.length,ph=this.p.find(q=>q.nk==='pharaoh'&&q.safe>this.time);let o=b.own;if(ph&&(o===ph||(!o&&b.last===ph&&!b.shot&&!b.to)))o=ph;F.g=this.luna>0?LOW:G0;
  const r=step0.call(this,dt,i);
  if(this.phase==='play'){
    // Golden Touch: the ball comes back to him if a rival took it, unless he passed or shot it himself
    if(o&&o.nk==='pharaoh'&&o.safe>this.time&&b.own!==o&&!(b.own&&b.own.team===o.team)&&!this.ev.slice(n0).some(e=>(e.t==='kick'||e.t==='pass')&&e.p===o)){b.own=o;b.held=false;b.shot=null;b.to=null;b.last=o;b.vx=b.vy=b.vz=0;b.x=o.x+Math.sin(o.a)*.35;b.y=o.y-Math.cos(o.a)*.35;b.z=F.br;for(const q of field(this,o))if(hy(q.x-o.x,q.y-o.y)<2)q.no=Math.max(q.no,.5)}
    if(this.frz>0){this.clock=c0;this.frz-=dt}
    if(this.vk){const v=this.vk;v.t-=dt;for(const q of field(this,v.p)){q.a=ang(v.p.x-q.x,v.p.y-q.y);q.no=Math.max(q.no,.2);q.vx*=.8;q.vy*=.8}if(v.t<=0)this.vk=null}
    if(this.fake){const f=this.fake;f.t-=dt;f.x=cl(f.x+f.vx*dt,-F.gx,F.gx);f.y=cl(f.y+f.vy*dt,-F.hw,F.hw);f.vx*=.985;f.vy*=.985;for(const q of this.p)if(q.fk>0){q.fk-=dt;const d=hy(f.x-q.x,f.y-q.y)||1;q.vx=(f.x-q.x)/d*4;q.vy=(f.y-q.y)/d*4;q.x+=q.vx*dt;q.y+=q.vy*dt;q.a=ang(q.vx,q.vy)}if(f.t<=0)this.fake=null}
  }else{this.vk=this.fake=null;this.frz=0}
  if(this.luna>0&&this.phase==='play'&&!b.own&&b.z<=F.br+.02&&b.vz<=0&&hy(b.vx,b.vy)>2.5)b.vz=2.6;
  if(this.luna>0)this.luna-=dt;if(this.phase!=='play')this.luna=0;F.g=this.luna>0?LOW:G0;return r};

// ---------- browser only: the picker on the home screen, the tint, the banner, the fake ball ----------
if(typeof document!=='undefined'){(async()=>{
  const {U,t}=await import('./hud.js'),S=await import('../models/arena/stage.js'),{ART}=await import('./nhart.js'),D=document,R=document.documentElement,L=()=>U.L?1:0,save=P=>{try{localStorage.rb_new=JSON.stringify(P)}catch(e){}globalThis.NEWPICK=P};
  globalThis.NEWPICK=pick();
  const css=`#nhb{position:fixed;z-index:60;top:calc(env(safe-area-inset-top) + 52px);left:50%;transform:translateX(-50%);border:0;border-radius:99px;padding:7px 14px;background:linear-gradient(#9ff0ff,#3fb4ff);color:#061B66;font:italic 900 14px/1 R,sans-serif;box-shadow:0 4px 0 #1f6fb0,0 6px 18px #0008}
#nh{position:fixed;inset:0;z-index:2000;background:#061B66f2;color:#fff;font:700 14px/1.3 R,sans-serif;overflow:auto;padding:calc(env(safe-area-inset-top) + 14px) 14px 24px}
#nh h2{font:italic 900 22px R,sans-serif;margin:0 0 4px}#nh p{margin:0 0 12px;color:#bcd0ff;font-weight:600}#nh .row{background:#1552F0;border-radius:16px;padding:10px 12px;margin:0 0 10px}
#nh select{width:100%;margin-top:6px;font:700 15px R,sans-serif;padding:8px;border-radius:10px;border:0}#nh .x{width:100%;min-height:48px;border:0;border-bottom:5px solid #E08A00;border-radius:16px;background:#FFD21E;color:#061B66;font:italic 900 18px R,sans-serif}
#nh small{display:block;color:#dbe6ff;font-weight:600;margin-top:4px}#nh .row img{width:54px;height:54px;border-radius:12px;float:right;margin-left:8px}#nh .all{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:0 0 12px}#nh .all div{background:#0d2a9a;border-radius:14px;padding:6px;text-align:center;font-size:11px;font-weight:600;color:#dbe6ff}#nh .all img{width:100%;border-radius:10px;display:block;margin-bottom:4px}#nhw img{width:64px;height:64px;border-radius:14px;display:block;margin:0 auto 4px}#nhw{position:fixed;z-index:70;left:50%;top:22%;transform:translateX(-50%);padding:8px 16px;border-radius:14px;color:#061B66;font:italic 900 18px R,sans-serif;text-align:center;pointer-events:none;box-shadow:0 6px 20px #0009}
.pw .nkl{position:absolute;left:50%;bottom:-14px;transform:translateX(-50%);white-space:nowrap;font:italic 900 10px R,sans-serif;color:#fff;background:#061B66d0;padding:1px 6px;border-radius:8px;pointer-events:none}`;
  D.head.append(Object.assign(D.createElement('style'),{textContent:css}));
  const el=h=>{const d=D.createElement('div');d.innerHTML=h;return d.firstElementChild};
  const open=()=>{const P=pick(),team=(U.team||[]).slice(0,3),opt=s=>`<option value="">${t('— normal —','— обычный —')}</option>`+Object.entries(NEW).map(([k,v])=>`<option value="${k}"${s===k?' selected':''}>${v.n[L()]}</option>`).join('');
    const w=el(`<div id="nh"><h2>${t('NEW HEROES · test','НОВЫЕ ГЕРОИ · тест')}</h2><p>${t('Only on your test link. A new hero plays in the body of the hero he replaces, in his own colour.','Только по тестовой ссылке. Новый герой играет в теле того, кого заменяет, в своём цвете.')}</p>${team.map((k,i)=>`<div class="row"><img src="${P[k]&&ART[P[k]+'_f']||''}" alt="" style="${P[k]&&NEW[P[k]]?'':'display:none'}">${t('Place','Место')} ${i+1}: ${k}<select data-k="${k}">${opt(P[k])}</select><small>${P[k]&&NEW[P[k]]?NEW[P[k]].p[L()]:''}</small></div>`).join('')}<button class="x">${t('Done','Готово')}</button><p style="margin-top:14px">${t('The seven new heroes','Семь новых героев')}</p><div class="all">${Object.entries(NEW).map(([k,v])=>`<div><img src="${ART[k+'_c']}" alt="">${v.p[L()]}</div>`).join('')}</div></div>`);
    w.querySelectorAll('select').forEach(s=>s.onchange=()=>{const P2=pick();if(s.value)P2[s.dataset.k]=s.value;else delete P2[s.dataset.k];save(P2);s.nextElementSibling.textContent=s.value?NEW[s.value].p[L()]:'';const im=s.parentNode.querySelector('img');im.src=s.value?ART[s.value+'_f']:'';im.style.display=s.value?'':'none';tint()});
    w.querySelector('.x').onclick=()=>w.remove();R.append(w)};
  const btn=()=>{const home=!!D.querySelector('#page .nteam')&&!D.getElementById('tm')&&!D.getElementById('nh'),b=D.getElementById('nhb');if(home&&!b){const e=el(`<button id="nhb">${t('NEW HEROES · 7','НОВЫЕ ГЕРОИ · 7')}</button>`);e.onclick=ev=>{ev.stopPropagation();open()};R.append(e)}else if(!home&&b)b.remove()};
  // the tint: only the first body of a hero (yours), never the rival's copy
  const tint=()=>{const P=pick();for(const k in S.HERO){const h=S.HERO[k];if(!h||!h.gl||!h.gl.material)continue;const g=h.gl.material,u=h.gl.userData;if(u.c0==null){u.c0=g.color.getHex();u.o0=g.opacity;u.s0=h.gl.scale.x}const on=NEW[P[k]]&&(U.team||[]).slice(0,3).includes(k);const c=on?NEW[P[k]].c:u.c0;if(g.color.getHex()!==c){g.color.setHex(c);g.opacity=on?.95:u.o0;h.gl.scale.setScalar(on?u.s0*1.6:u.s0)}}};
  // the name of the new hero under his power button
  const label=()=>{const P=pick();for(const k in P){const b=D.getElementById('p_'+k);if(b&&NEW[P[k]]&&!b.querySelector('.nkl')){b.append(el(`<span class="nkl">${NEW[P[k]].n[L()]}</span>`));const im=b.querySelector('img');if(im)im.src=ART[P[k]+'_f']}}};
  new MutationObserver(()=>{btn();label()}).observe(D.body,{childList:true,subtree:true});setInterval(()=>{btn();tint();label()},1000);
  // banner and fake ball, from the match's own events
  let fake=null;const W=(x,y,z)=>new S.T.Vector3(x,z,-y);
  const say1=Match.prototype.say;Match.prototype.say=function(e,o={}){say1.call(this,e,o);if(e==='npow'&&o.p&&o.p.team===0){const v=NEW[o.nk],w=el(`<div id="nhw" style="background:#${v.c.toString(16).padStart(6,'0')}"><img src="${ART[o.nk+'_f']}" alt="">${v.n[L()]}<br><small style="font-size:12px">${v.p[L()].split(':')[0]}</small></div>`);D.getElementById('nhw')?.remove();R.append(w);setTimeout(()=>w.remove(),1300);try{navigator.vibrate&&navigator.vibrate(30)}catch(_){}}
    if(e==='npow'&&o.nk==='dragon'&&S.ball){const m=this;if(!fake){fake=S.ball.clone();fake.material=S.ball.material.clone();fake.material.transparent=true;fake.material.opacity=.85;fake.material.emissive.setHex(0x9ff0ff);S.ball.parent.add(fake)}fake.visible=true;const run=()=>{if(!m.fake||m.phase!=='play'){fake.visible=false;return}fake.position.copy(W(m.fake.x,m.fake.y,F.br));requestAnimationFrame(run)};run()}};
})()}
