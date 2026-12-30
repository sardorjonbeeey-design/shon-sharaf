// tmodes.js: the four TEST modes (user, 2026-12-30: "Build them but as test, will be in the game but visible to me only!").
// Only in the private test copy of the game (build.py). An orange TEST button on the home screen opens them over the menu.
// Penalty shooting, Penalty keeping, Draw the line, Trick shot. Drawn on one canvas; the game below is not touched.
import {U,t,NAME} from './hud.js';import {HUE} from './night.js';import * as G from './logic.js';
const D=document,K10='ice fire sand tree lightning shadow iron stone water wind'.split(' '),nm=k=>NAME[k]?NAME[k][U.L?1:0]:k;
const css=`#tmb{position:fixed;z-index:60;top:calc(env(safe-area-inset-top) + 10px);left:50%;transform:translateX(-50%);border:0;border-radius:99px;padding:8px 16px;background:linear-gradient(#FFB43A,#FF7A12);color:#2a1200;font:italic 900 15px/1 R,sans-serif;box-shadow:0 4px 0 #b44a00,0 6px 18px #0008;letter-spacing:.5px}
#tm{position:fixed;inset:0;z-index:2000;background:#061B66;color:#fff;font:700 15px/1.3 R,sans-serif;touch-action:none;user-select:none;-webkit-user-select:none;overflow:hidden}
#tm canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
#tm .ui{position:absolute;inset:0;pointer-events:none}#tm .ui *{pointer-events:auto}#tm .ui .np,#tm .ui .np *{pointer-events:none}
#tm .bar{position:absolute;left:max(10px,env(safe-area-inset-left));right:max(10px,env(safe-area-inset-right));top:calc(env(safe-area-inset-top) + 8px);display:flex;gap:8px;align-items:center}
#tm .ib{width:44px;height:44px;border-radius:14px;border:0;background:#0d2a8acc;color:#fff;font:900 22px/1 R,sans-serif;flex:none;box-shadow:inset 0 0 0 1.5px #ffffff22}
#tm .sc{flex:1;display:flex;align-items:center;gap:8px;background:#0d2a8acc;border-radius:16px;padding:5px 10px;min-height:34px;box-shadow:inset 0 0 0 1.5px #ffffff22}
#tm .sc img{width:34px;height:34px;object-fit:cover;object-position:50% 8%;border-radius:50%;background:#1C62E0}
#tm .sc .r img{background:#C5162E}#tm .sc .s{font:italic 900 26px/1 R,sans-serif;margin:0 auto;letter-spacing:1px}
#tm .sc .w{display:flex;flex-direction:column;gap:3px;font:800 11px/1 R,sans-serif;color:#8fb3ff}#tm .sc .r{align-items:flex-end;color:#ff9aa6}
#tm .dots{display:flex;gap:3px}#tm .dots i{width:10px;height:10px;border-radius:50%;background:#ffffff30}#tm .dots i.g{background:#2BD96B}#tm .dots i.m{background:#FF3D57}#tm .dots i.n{background:#fff;box-shadow:0 0 0 2px #FFB43A}
#tm .ttl{font:italic 900 22px/1 R,sans-serif;flex:1}#tm .pill{background:#FFB43A;color:#2a1200;font:italic 900 13px/1 R,sans-serif;padding:7px 12px;border-radius:99px;white-space:nowrap}
#tm .ban{position:absolute;left:50%;transform:translateX(-50%);top:calc(env(safe-area-inset-top) + 62px);background:#FFB43A;color:#2a1200;font:italic 900 14px/1 R,sans-serif;padding:8px 14px;border-radius:12px;white-space:nowrap;pointer-events:none}
#tm .ban.k{background:#3BB7FF;color:#041a4a}
#tm .pan{position:absolute;left:max(10px,env(safe-area-inset-left));right:max(10px,env(safe-area-inset-right));bottom:calc(env(safe-area-inset-bottom) + 10px);background:#0a2276ee;border-radius:18px;padding:10px 12px;box-shadow:inset 0 0 0 1.5px #ffffff22}
#tm.wide .pan{left:auto;width:300px}#tm .pan .bt{padding:10px 6px}#tm .one{font-size:13px;margin:0 0 7px;color:#cfe0ff}
#tm .row{display:flex;gap:8px;align-items:center}#tm .row.sp{justify-content:space-between}
#tm .bt{flex:1;border:0;border-radius:14px;padding:11px 8px;background:#1a3aa8;color:#fff;font:italic 900 16px/1.05 R,sans-serif;box-shadow:inset 0 0 0 1.5px #ffffff22}
#tm .bt.on,#tm .bt.go{background:linear-gradient(#FFC04D,#FF8A1E);color:#2a1200;box-shadow:0 3px 0 #b44a00}#tm .bt:disabled{opacity:.4}
#tm .mut{color:#9fb6ff;font-weight:700;font-size:13px}#tm .yel{color:#FFC94D}
#tm .tip{position:absolute;max-width:240px;background:#0a2276ee;border-radius:14px;padding:9px 12px;font-size:14px;pointer-events:none;box-shadow:inset 0 0 0 1.5px #ffffff22}
#tm .tip.tq{left:50%;transform:translateX(-50%);top:calc(env(safe-area-inset-top) + 100px);max-width:min(330px,88vw);padding-right:30px;pointer-events:auto}#tm .tip .x{position:absolute;right:9px;top:7px;color:#9fb6ff;font-size:13px}#tm.wide .tip.tq{left:calc(50% - 160px)}
#tm .toast{position:absolute;left:50%;top:42%;transform:translate(-50%,-50%);background:#030a22dd;padding:10px 16px;border-radius:14px;font:italic 900 18px/1.2 R,sans-serif;text-align:center;pointer-events:none;max-width:86vw}
#tm .big{position:absolute;left:0;right:0;top:30%;text-align:center;font:italic 900 64px/1 R,sans-serif;color:#FFD21E;text-shadow:0 4px 0 #9a5a00,0 8px 30px #000a;pointer-events:none;animation:tmp .35s ease-out}
@keyframes tmp{from{transform:scale(.4);opacity:0}}
#tm .end{position:absolute;inset:0;background:#030a22cc;display:grid;place-content:center;text-align:center;gap:10px;padding:20px}
#tm .end h1{font:italic 900 46px/1 R,sans-serif;margin:0;color:#FFD21E}#tm .end .row{justify-content:center}#tm .end .bt{flex:none;min-width:130px}
#tm .pick{position:absolute;inset:0;overflow:auto;padding:calc(env(safe-area-inset-top) + 64px) 14px 20px;display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;align-content:start}
#tm .card{position:relative;border:0;border-radius:20px;min-height:150px;padding:14px 14px 14px 122px;text-align:left;color:#fff;background:linear-gradient(120deg,#1C62E0,#0B2FA8);box-shadow:inset 0 0 0 1.5px #ffffff26;overflow:hidden}
#tm .card img{position:absolute;left:4px;bottom:-10px;width:112px;height:165px;object-fit:contain;object-position:50% 100%;pointer-events:none}
#tm .card b{display:block;font:italic 900 22px/1.05 R,sans-serif;margin-bottom:6px}#tm .card span{display:block;font-size:13px;color:#d3e0ff}#tm .card em{display:block;margin-top:8px;font:italic 900 13px/1 R,sans-serif;color:#FFC94D}
#tm .tag{position:absolute;right:10px;top:10px;font:italic 900 11px/1 R,sans-serif;background:#FF7A12;color:#2a1200;padding:4px 7px;border-radius:7px}
#tm .lv{position:absolute;inset:0;overflow:auto;padding:calc(env(safe-area-inset-top) + 66px) 14px 20px;display:grid;grid-template-columns:repeat(auto-fill,minmax(92px,1fr));gap:10px;align-content:start}
#tm .lv button{border:0;border-radius:16px;aspect-ratio:1;background:#1a3aa8;color:#fff;font:italic 900 30px/1 R,sans-serif;box-shadow:inset 0 0 0 1.5px #ffffff22;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px}
#tm .lv button i{font:900 15px/1 sans-serif;color:#FFC94D;letter-spacing:1px;font-style:normal}#tm .lv button.dn{background:#164a9c}`;
// ---------- the place ----------
let root,cv,g,ui,W=0,H=0,DPR=1,raf=0,cur=null,last=0,back0=null;const IM={};
const img=n=>{if(IM[n])return IM[n];const i=new Image;i.decoding='async';i.src=(window.IMGS||{})[n]||(window.NIGHT||{})[n]||'';return IM[n]=i},ok=i=>i&&i.complete&&i.naturalWidth>0;
const P=(()=>{try{return Object.assign({pen:{w:0,l:0},keep:{w:0,l:0},line:{},trick:{},seen:{}},JSON.parse(localStorage.rb_test||'{}'))}catch(e){return{pen:{w:0,l:0},keep:{w:0,l:0},line:{},trick:{},seen:{}}}})(),keep=()=>{try{localStorage.rb_test=JSON.stringify(P)}catch(e){}};
const R=G.rnd(Date.now()&0xffffffff);
const el=(h)=>{const d=D.createElement('div');d.innerHTML=h.trim();return d.firstChild},esc=s=>String(s).replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
const team=()=>{const T=(U.team||[]).filter(k=>K10.includes(k));for(const k of['ice','fire','tree'])if(T.length<3&&!T.includes(k))T.push(k);return T.slice(0,3)};
const rivals=()=>{const a=K10.filter(k=>!team().includes(k));for(let i=a.length-1;i>0;i--){const j=Math.floor(R()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a.slice(0,3)};
// ---------- sound: a few made-up sounds, no files ----------
let AC=null;const au=()=>{if(!U.snd)return null;try{AC=AC||new (window.AudioContext||window.webkitAudioContext)();if(AC.state==='suspended')AC.resume()}catch(e){AC=null}return AC};
const noise=(d,f,q,v,at=0,type='bandpass')=>{const a=au();if(!a)return;const n=a.createBuffer(1,Math.ceil(a.sampleRate*d),a.sampleRate),x=n.getChannelData(0);for(let i=0;i<x.length;i++)x[i]=(Math.random()*2-1)*(1-i/x.length);const s=a.createBufferSource(),b=a.createBiquadFilter(),gn=a.createGain();s.buffer=n;b.type=type;b.frequency.value=f;b.Q.value=q;gn.gain.value=v;s.connect(b).connect(gn).connect(a.destination);s.start(a.currentTime+at)};
const tone=(f0,f1,d,v,type='sine',at=0)=>{const a=au();if(!a)return;const o=a.createOscillator(),gn=a.createGain(),T=a.currentTime+at;o.type=type;o.frequency.setValueAtTime(f0,T);o.frequency.exponentialRampToValueAtTime(f1,T+d);gn.gain.setValueAtTime(v,T);gn.gain.exponentialRampToValueAtTime(.001,T+d);o.connect(gn).connect(a.destination);o.start(T);o.stop(T+d+.02)};
const S={kick:()=>{tone(150,45,.16,.7);noise(.05,1800,1,.35)},net:()=>{noise(.5,600,.6,.35);noise(1.6,900,.4,.25,.05)},cheer:()=>{noise(1.8,1200,.3,.3,0,'lowpass')},save:()=>{tone(110,60,.12,.6);noise(.12,500,1,.4)},post:()=>{tone(1400,1300,.5,.25,'triangle');tone(2100,2000,.35,.12,'triangle')},whistle:()=>{tone(2600,2500,.25,.15,'square');tone(2600,2550,.35,.15,'square',.3)},tap:()=>tone(700,500,.05,.12,'triangle'),boo:()=>noise(.9,300,.5,.25,0,'lowpass'),bounce:()=>tone(300,180,.06,.25,'triangle')};
const buzz=n=>{try{if(U.vib!==0&&navigator.vibrate)navigator.vibrate(n)}catch(e){}};
// ---------- drawing helpers ----------
const rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect?g.roundRect(x,y,w,h,r):g.rect(x,y,w,h)};
function ball(x,y,r,a=0){g.save();g.translate(x,y);g.rotate(a);g.beginPath();g.arc(0,0,r,0,7);g.fillStyle='#fff';g.fill();g.lineWidth=Math.max(1,r*.09);g.strokeStyle='#1b2440';g.stroke();g.fillStyle='#1b2440';g.beginPath();for(let i=0;i<5;i++){const q=i*1.2566-1.5708;g.lineTo(Math.cos(q)*r*.36,Math.sin(q)*r*.36)}g.fill();g.beginPath();for(let i=0;i<5;i++){const q=i*1.2566-1.5708;g.moveTo(Math.cos(q)*r*.36,Math.sin(q)*r*.36);g.lineTo(Math.cos(q)*r*.92,Math.sin(q)*r*.92)}g.stroke();g.restore()}
function hero(k,red,cx,feet,h,rot=0,alpha=1,shadow=true){const i=img(k+(red?'_red_stand':'_stand'));if(!ok(i))return;const w=h*i.naturalWidth/i.naturalHeight;g.save();g.globalAlpha=alpha;if(shadow){g.fillStyle='#0006';g.beginPath();g.ellipse(cx,feet,w*.32,h*.05,0,0,7);g.fill()}g.translate(cx,feet-h*.5);g.rotate(rot);g.drawImage(i,-w/2,-h/2,w,h);g.restore()}
function pill(x,y,txt,bg='#0a2276ee',fg='#fff',size=14){g.font=`italic 900 ${size}px R,sans-serif`;const w=g.measureText(txt).width+size*1.4,h=size*1.9;g.fillStyle=bg;rr(x-w/2,y-h/2,w,h,h/2);g.fill();g.fillStyle=fg;g.textAlign='center';g.textBaseline='middle';g.fillText(txt,x,y+1)}
function cover(i,x,y,w,h,ax=.5,ay=.5){if(!ok(i))return false;const s=Math.max(w/i.naturalWidth,h/i.naturalHeight),iw=i.naturalWidth*s,ih=i.naturalHeight*s;g.drawImage(i,x+(w-iw)*ax,y+(h-ih)*ay,iw,ih);return true}
function grass(y0){const gr=g.createLinearGradient(0,y0,0,H);gr.addColorStop(0,'#1f8a3a');gr.addColorStop(1,'#33b04e');g.fillStyle=gr;g.fillRect(0,y0,W,H-y0);g.fillStyle='#ffffff0c';for(let i=0,y=y0;y<H;i++){const h=12+i*i*3.2;if(i%2)g.fillRect(0,y,W,h);y+=h}}
function stadium(y1){g.fillStyle='#071a5c';g.fillRect(0,0,W,y1);g.save();g.globalAlpha=.85;cover(img('pl_night'),0,0,W,y1,.5,.62);g.restore();const gr=g.createLinearGradient(0,0,0,y1);gr.addColorStop(0,'#061B66cc');gr.addColorStop(1,'#061B6622');g.fillStyle=gr;g.fillRect(0,0,W,y1)}
// ---------- the frame: open, close, screens ----------
function size(){const r=root.getBoundingClientRect();W=r.width;H=r.height;DPR=Math.min(2,window.devicePixelRatio||1);cv.width=Math.round(W*DPR);cv.height=Math.round(H*DPR);g.setTransform(DPR,0,0,DPR,0,0);root.classList.toggle('wide',W>H*1.15);cur&&cur.size&&cur.size()}
function loop(ts){raf=requestAnimationFrame(loop);const dt=Math.min(.05,(ts-last)/1000||0);last=ts;if(!cur||!cur.draw)return;g.setTransform(DPR,0,0,DPR,0,0);g.clearRect(0,0,W,H);cur.draw(dt)}
function open(){if(root)return;root=el(`<div id="tm"><canvas></canvas><div class="ui"></div></div>`);cv=root.firstChild;ui=root.lastChild;g=cv.getContext('2d');D.documentElement.append(root);
  const pt=e=>{const r=cv.getBoundingClientRect();return{x:e.clientX-r.left,y:e.clientY-r.top,t:performance.now()}};
  cv.addEventListener('pointerdown',e=>{e.stopPropagation();cv.setPointerCapture(e.pointerId);cur&&cur.down&&cur.down(pt(e))});cv.addEventListener('pointermove',e=>{e.stopPropagation();cur&&cur.move&&cur.move(pt(e))});cv.addEventListener('pointerup',e=>{e.stopPropagation();cur&&cur.up&&cur.up(pt(e))});cv.addEventListener('pointercancel',e=>cur&&cur.up&&cur.up(pt(e),1));['touchstart','touchmove','click'].forEach(n=>root.addEventListener(n,e=>e.stopPropagation()));
  window.addEventListener('resize',size);back0=window.BACK;window.BACK=()=>{goBack();return true};size();last=performance.now();raf=requestAnimationFrame(loop);
  for(const k of K10){img(k+'_stand');img(k+'_red_stand')}img('pl_night');pick()}
function close(){if(!root)return;cancelAnimationFrame(raf);window.removeEventListener('resize',size);root.remove();root=null;cur=null;window.BACK=back0}
function goBack(){if(cur&&cur.back)cur.back();else if(cur&&cur.id!=='pick')pick();else close()}
function screen(o,html){cur=o;ui.innerHTML=html;ui.querySelectorAll('[data-tip]').forEach(e=>e.addEventListener('click',ev=>{ev.stopPropagation();P.seen[e.dataset.tip]=1;keep();e.remove()}));ui.querySelectorAll('[data-k]').forEach(b=>b.addEventListener('click',e=>{e.stopPropagation();S.tap();o.act&&o.act(b.dataset.k,b)}));return o}
const tip=(k,h)=>P.seen[k]?'':`<div class="tip tq" data-tip="${k}">${h}<span class="x">✕</span></div>`,seen=k=>{if(!P.seen[k]){P.seen[k]=1;keep();ui.querySelector(`[data-tip="${k}"]`)?.remove()}};
const panH=()=>{const p=ui&&ui.querySelector('.pan');return p&&!root.classList.contains('wide')?p.offsetHeight+16:0},panW=()=>{const p=ui&&ui.querySelector('.pan');return p&&root.classList.contains('wide')?p.offsetWidth+24:0};
const backB=`<button class="ib" data-k="back" aria-label="${t('Back','Назад')}">‹</button>`;
// ---------- 0. the list ----------
function pick(){const T=team(),st=m=>{const v=Object.values(P[m]||{});return v.length?v.reduce((a,b)=>a+b,0):0},c=(k,h,red,a,b,e)=>`<button class="card" data-k="${k}" style="background:linear-gradient(120deg,${red?'#C5162E,#5a0a1c':HUE[h][1]+','+'#0B2FA8'})"><span class="tag">TEST</span><img alt="" src="${(window.IMGS||{})[h+(red?'_red_stand':'_stand')]||''}"><b>${a}</b><span>${b}</span><em>${e}</em></button>`;
  screen({id:'pick',draw(){g.fillStyle='#061B66';g.fillRect(0,0,W,H)},act(k){k==='back'?close():k==='pen'?pen():k==='keep'?keeper():k==='line'?levels('line'):levels('trick')}},
  `<div class="bar">${backB}<div class="ttl">${t('Test modes','Тестовые режимы')}</div><span class="pill">${t('Only you see this','Видите только вы')}</span></div><div class="pick">
  ${c('pen',T[0],0,t('Penalty shooting','Пенальти: удар'),t('Swipe to shoot. Curve your finger to bend it. Read the keeper.','Свайп для удара. Изогните палец, чтобы закрутить. Читайте вратаря.'),t(`Won ${P.pen.w}, lost ${P.pen.l}`,`Побед ${P.pen.w}, поражений ${P.pen.l}`))}
  ${c('keep',T[0],1,t('Penalty keeping','Пенальти: вратарь'),t('Read the shooter, then dive left, stay or dive right.','Читайте бьющего и прыгайте влево, вправо или стойте.'),t(`Won ${P.keep.w}, lost ${P.keep.l}`,`Побед ${P.keep.w}, поражений ${P.keep.l}`))}
  ${c('line',T[1]||'fire',0,t('Draw the line','Нарисуй линию'),t('Draw the passes and the shot. Your heroes play it out.','Нарисуйте пасы и удар. Герои разыграют.'),`★ ${st('line')} / ${G.LINES.length*3}`)}
  ${c('trick',T[2]||'tree',0,t('Trick shot','Трюковой удар'),t('One kick. Bounce it past the walls into the goal.','Один удар. Отбейте мяч от стен в ворота.'),`★ ${st('trick')} / ${G.TRICKS.length*3}`)}</div>`)}
function levels(m){const L=m==='line'?G.LINES:G.TRICKS,s=P[m];
  screen({id:'lv',draw(){g.fillStyle='#061B66';g.fillRect(0,0,W,H)},act(k){if(k==='back')return pick();m==='line'?line(+k):trick(+k)}},
  `<div class="bar">${backB}<div class="ttl">${m==='line'?t('Draw the line','Нарисуй линию'):t('Trick shot','Трюковой удар')}</div><span class="pill">${t('Test: all levels open','Тест: все уровни открыты')}</span></div><div class="lv">${L.map((_,i)=>`<button data-k="${i}" class="${s[i]?'dn':''}">${i+1}<i>${'★'.repeat(s[i]||0)}${'☆'.repeat(3-(s[i]||0))}</i></button>`).join('')}</div>`)}
// ---------- 1 and 2. penalties ----------
function dots(a,n=5){const k=Math.max(n,a.length),o=[];for(let i=0;i<k;i++)o.push(`<i class="${i<a.length?(a[i]?'g':'m'):i===a.length?'n':''}"></i>`);return`<span class="dots">${o.slice(Math.max(0,k-7)).join('')}</span>`}
const av=(k,red)=>`<img alt="" src="${(window.IMGS||{})[k+(red?'_red_stand':'_stand')]||''}">`;
function scoreBar(me,them,a,b){return`<div class="bar">${backB}<div class="sc np"><img alt="" src="${(window.IMGS||{})[me+'_stand']||''}"><span class="w">${t('YOU','ВЫ')}${dots(a)}</span><span class="s">${a.filter(Boolean).length} : ${b.filter(Boolean).length}</span><span class="w r">${t('RIVAL','СОПЕРНИК')}${dots(b)}</span><span class="r">${av(them,1)}</span></div></div>`}
function endScreen(win,txt,again){const e=el(`<div class="end"><h1>${win?t('YOU WIN','ПОБЕДА'):t('YOU LOSE','ПОРАЖЕНИЕ')}</h1><p class="mut" style="font-size:16px">${txt}</p><div class="row"><button class="bt go" data-x="a">${t('Again','Ещё раз')}</button><button class="bt" data-x="m">${t('Modes','Режимы')}</button></div></div>`);
  e.querySelector('[data-x=a]').onclick=()=>{S.tap();again()};e.querySelector('[data-x=m]').onclick=()=>{S.tap();pick()};ui.append(e);win?(S.cheer(),buzz([30,40,30])):S.boo()}
function flash(txt,ms=1100,cls='big'){const e=el(`<div class="${cls}">${esc(txt)}</div>`);ui.append(e);setTimeout(()=>e.remove(),ms)}
// the view from behind the ball
function pgeo(){const wide=W>H*1.15,pw=panW(),cw=W-pw;let gw,gh,gy,by;if(wide){gh=Math.min(H*.32,cw*.2);gw=gh*2.7;gy=H*.5;by=H*.84}else{gw=Math.min(W*.86,560);gh=gw*.38;gy=Math.max(130,H*.36);by=Math.min(H*.72,H-panH()-60)}return{gw,gh,gy,by,gx0:(cw-gw)/2,bx:cw/2,wide}}
function goalFrame(q,shake){const{gx0,gw,gh,gy}=q;g.save();g.fillStyle='#ffffff10';g.fillRect(gx0,gy-gh,gw,gh);g.strokeStyle='#ffffff55';g.lineWidth=1;g.beginPath();const st=gw/26;for(let x=gx0;x<=gx0+gw+1;x+=st){const w=shake?Math.sin(x*.05+shake*30)*shake*10:0;g.moveTo(x+w,gy-gh);g.lineTo(x-w*.5,gy)}for(let y=gy-gh;y<=gy+1;y+=st){g.moveTo(gx0,y);g.lineTo(gx0+gw,y)}g.stroke();
  g.fillStyle='#fff';const p=Math.max(5,gw*.016);g.fillRect(gx0-p,gy-gh-p,p,gh+p);g.fillRect(gx0+gw,gy-gh-p,p,gh+p);g.fillRect(gx0-p,gy-gh-p,gw+2*p,p);g.restore()}
function pitchLines(q){const{gx0,gw,gy,by,bx}=q;g.save();g.strokeStyle='#ffffffb0';g.lineWidth=2.5;g.beginPath();g.moveTo(0,gy);g.lineTo(W,gy);const y2=gy+(by-gy)*.38,e=gw*.22;g.moveTo(gx0-e*.4,gy);g.lineTo(gx0-e,y2);g.lineTo(gx0+gw+e,y2);g.lineTo(gx0+gw+e*.4,gy);g.stroke();g.fillStyle='#ffffffc0';g.beginPath();g.ellipse(bx,by+q.gw*.03,q.gw*.02,q.gw*.008,0,0,7);g.fill();g.restore()}
const outTxt=o=>({goal:t('GOAL!','ГОЛ!'),save:t('SAVED!','СЕЙВ!'),post:t('POST!','ШТАНГА!'),wide:t('WIDE','МИМО'),over:t('OVER THE BAR','ВЫШЕ ВОРОТ')}[o]);
function pen(){const T=team(),Rv=rivals(),kp=Rv[0],a=[],b=[],o={id:'pen',run:'normal'};let plan=G.keeperPlan(R),ph='aim',tt=0,sw=null,shot=null,s0=null,shake=0;
  const upd=()=>{const n=a.length,sd=n>=5,me=T[n%3];screen(o,`${scoreBar(me,kp,a,b)}<div class="ban">${sd?t('SUDDEN DEATH','ДО ПЕРВОГО ПРОМАХА')+' · ':t(`SHOT ${n+1} OF 5 · `,`УДАР ${n+1} ИЗ 5 · `)}${nm(me).toUpperCase()} ${t('SHOOTS','БЬЁТ')}</div>
   ${tip('pen',t('<b>Swipe up from the ball.</b> Curve to bend it, faster is harder, longer is higher. A fast run-up is easier for the keeper to read.','<b>Свайп вверх от мяча.</b> Изгиб закручивает, быстрее сильнее, длиннее выше. Быстрый разбег вратарь читает легче.'))}
   <div class="pan"><div class="row sp"><b>${t('Run-up','Разбег')}</b><span class="yel" style="font-size:13px">${{slow:t('Slow = more control','Медленно = точнее'),normal:t('Normal','Обычный'),fast:t('Fast = harder shot','Быстро = сильнее удар')}[o.run]}</span></div>
   <div class="row" style="margin-top:7px">${['slow','normal','fast'].map(r=>`<button class="bt ${o.run===r?'on':''}" data-k="${r}">${{slow:t('Slow','Медленно'),normal:t('Normal','Обычный'),fast:t('Fast','Быстро')}[r]}</button>`).join('')}</div>
</div>`)};
  o.act=k=>{if(k==='back')return pick();if(ph==='aim'&&RUNS.includes(k)){o.run=k;upd()}};const RUNS=['slow','normal','fast'];
  o.down=p=>{if(ph!=='aim')return;const q=pgeo();if(Math.hypot(p.x-q.bx,p.y-q.by)<q.gw*.16)sw=[p]};
  o.move=p=>{if(sw)sw.push(p)};
  o.up=(p,cancel)=>{if(!sw||ph!=='aim')return;sw.push(p);const q=pgeo(),s=cancel?null:G.aim(sw,{x:q.bx,y:q.by},q,H);sw=null;if(!s){flash(t('Swipe up from the ball','Свайп вверх от мяча'),1200,'toast');return}
    s0=s;shot=G.shoot(s,o.run,plan,R);ph='fly';tt=0;S.kick();buzz(15);seen('pen')};
  const next=()=>{const w=G.over(a,b);if(w){const win=w==='a';P.pen[win?'w':'l']++;keep();ph='end';endScreen(win,`${a.filter(Boolean).length} : ${b.filter(Boolean).length}`,pen);return true}return false};
  o.draw=dt=>{const q=pgeo();tt+=dt;shake=Math.max(0,shake-dt*1.6);stadium(q.gy-q.gh*.2);grass(q.gy);pitchLines(q);goalFrame(q,shake);
    // the keeper
    const kh=q.gh*1.25;let kx=0,ky=.32,rot=0;
    if(ph==='aim'){const l=Math.sin(tt*2.2)*.5+.5;kx=plan.lean*.06*l;rot=plan.lean*.07*l}else if(shot){const p=Math.min(1,Math.max(0,(Math.min(tt,shot.T+.25)-.13)/.5)),e=1-(1-p)*(1-p);kx=shot.k.x*e;ky=.32+(shot.k.y-.32)*e;rot=shot.k.x*e*1.15}
    const X=x=>q.gx0+(x+1)/2*q.gw,Y=y=>q.gy-y*q.gh;hero(kp,1,X(kx),Y(ky)-.24*q.gh+kh*.5,kh,rot,1,ph==='aim');
    if(ph==='aim')pill(q.bx,q.gy+q.gh*.2,`${nm(kp).toUpperCase()} ${plan.lean<0?t('LEANS LEFT','НАКЛОН ВЛЕВО'):t('LEANS RIGHT','НАКЛОН ВПРАВО')}`,'#0a2276ee','#8EF5A8',13);
    // the ball
    const r0=q.gw*.05,r1=q.gh*.085;
    if(ph==='aim'||!shot){ball(q.bx,q.by,r0);if(sw&&sw.length>1){g.save();g.strokeStyle='#ffffffcc';g.lineWidth=5;g.lineCap='round';g.beginPath();sw.forEach((p,i)=>i?g.lineTo(p.x,p.y):g.moveTo(p.x,p.y));g.stroke();g.restore()}}
    else{const f=Math.min(1,tt/shot.T),tx=X(shot.x),ty=Y(Math.min(shot.y,1.45)),cx=(q.bx+tx)/2-s0.curve*q.gw*.9,cy=(q.by+ty)/2,u=1-f,x=u*u*q.bx+2*u*f*cx+f*f*tx,y=u*u*q.by+2*u*f*cy+f*f*ty,r=r0+(r1-r0)*Math.sqrt(f);
      let bx=x,by=y,br=r;if(tt>shot.T){const e=tt-shot.T;if(shot.out==='save'){bx=tx+e*q.gw*.8*(shot.x<shot.kx?-1:1);by=ty-e*q.gh*1.4+e*e*q.gh*4}else if(shot.out==='post'){bx=tx-e*q.gw*.5*Math.sign(shot.x||1);by=ty+e*q.gh}else if(shot.out==='goal'){by=ty+e*q.gh*.3;br=r1*.9}else{br=r1*(1-Math.min(.6,e))}}
      g.fillStyle='#0005';g.beginPath();g.ellipse(bx,q.by+(q.gy-q.by)*Math.min(1,f),br*.9,br*.3,0,0,7);g.fill();ball(bx,by,br,tt*14);
      if(ph==='fly'&&tt>=shot.T){ph='res';const goal=shot.out==='goal';a.push(goal);flash(outTxt(shot.out));if(goal){shake=1;S.net();S.cheer();buzz(40)}else if(shot.out==='save')S.save();else if(shot.out==='post')S.post();else S.boo();
        setTimeout(()=>{if(!root||cur!==o)return;if(next())return;// the rival shoots
          const sc=R()<.7,rk=Rv[b.length%3];b.push(sc);upd();flash(sc?t(`${nm(rk)} scores`,`${nm(rk)} забивает`):t(`${nm(rk)} misses!`,`${nm(rk)} не забивает!`),1300,'toast');sc?S.net():S.save();
          setTimeout(()=>{if(!root||cur!==o)return;if(next())return;plan=G.keeperPlan(R);shot=null;ph='aim';tt=0;upd()},1400)},1400)}}};
  o.size=()=>{};upd();S.whistle()}
// penalty keeping: the view from the goal
function keeper(){const T=team(),Rv=rivals(),me=T[0],a=[],b=[],o={id:'keep'};let k=null,ph='run',tt=0,d=null,td=null,res=null,sx0=null,told={};
  const shooter=()=>Rv[b.length%3];
  const upd=()=>{const sh=shooter(),tl=G.TELL[sh],h=!told[sh];screen(o,`${scoreBar(me,sh,a,b)}<div class="ban k">${t('YOU ARE THE KEEPER','ВЫ ВРАТАРЬ')} · ${t('READ','ЧИТАЙТЕ')} ${nm(sh).toUpperCase()}</div>
   ${h?`<div class="tip tq" data-tip="k_${sh}" style="pointer-events:auto">${tl==='hips'?t(`${nm(sh)} fakes with the eyes. Trust the hips.`,`${nm(sh)} обманывает глазами. Верьте бёдрам.`):t(`${nm(sh)} fakes with the hips. Trust the eyes.`,`${nm(sh)} обманывает бёдрами. Верьте глазам.`)}</div>`:''}
   <div class="pan"><p class="one"><b>${t('Dive when he kicks.','Прыгайте в момент удара.')}</b> <span class="yel">${t('Too early: he shoots the other way. Swipe up: jump.','Рано: он бьёт в другую сторону. Свайп вверх: прыжок.')}</span></p>
   <div class="row"><button class="bt" data-k="-1">‹ ${t('Dive left','Влево')}</button><button class="bt" data-k="0">– ${t('Stay','Стоять')}</button><button class="bt" data-k="1">${t('Dive right','Вправо')} ›</button></div>
</div>`);told[sh]=1};
  const go=v=>{if(d!==null||!k||ph==='res'||ph==='end')return;d=v;td=tt-k.at;S.tap();buzz(12);if(td<-.08){res=G.save(k,d,td)}};
  o.act=x=>{if(x==='back')return pick();go(+x)};
  o.down=p=>{sx0=p};o.up=p=>{if(!sx0)return;const dx=p.x-sx0.x,dy=p.y-sx0.y;sx0=null;if(Math.hypot(dx,dy)<30)return;go(-dy>Math.abs(dx)?2:dx<0?-1:1)};
  const start=()=>{k=G.kick(shooter(),R);ph='run';tt=0;d=null;td=null;res=null;upd()};
  const next=()=>{const w=G.over(a,b);if(w){const win=w==='a';P.keep[win?'w':'l']++;keep();ph='end';endScreen(win,`${a.filter(Boolean).length} : ${b.filter(Boolean).length}`,keeper);return true}return false};
  o.draw=dt=>{tt+=dt;const wide=W>H*1.15,cw=W-panW(),fx0=cw*.04,fx1=cw*.96,top=H*(wide?.2:.2),gy=wide?H*.98:Math.min(H*.8,H-panH()-8),fw=fx1-fx0,fh=gy-top,hor=top+fh*.42;
    stadium(hor);grass(hor);g.strokeStyle='#ffffff90';g.lineWidth=2;g.beginPath();g.moveTo(0,hor+fh*.05);g.lineTo(W,hor+fh*.05);g.stroke();
    const sh=shooter(),kat=k?k.at:9,pre=Math.min(1,tt/kat),sh_h=fh*(.4+.12*pre),feet=hor+fh*(.28+.08*pre),sx=cw/2-fw*.08*(1-pre);
    const kicked=tt>=kat,side=res?res.side:k?k.side:0,high=res?res.high:k?k.high:false;
    hero(sh,1,sx,feet,sh_h,kicked?.06:Math.sin(tt*9)*.03);
    // the signs, shortly before the kick
    if(k&&!kicked&&tt>kat-.75){const L=[[t('Hips','Бёдра'),k.sign.hips],[t('Eyes','Глаза'),k.sign.eyes]],w=v=>v<0?t('turn left','влево'):v>0?t('turn right','вправо'):t('straight','прямо');L.forEach(([n,v],i)=>pill(Math.min(cw-110,sx+sh_h*.42),feet-sh_h*(.62-i*.13),`${n} ${w(v)}`,i?'#0a2276ee':'#0a2276ee',i?'#cfe0ff':'#FFC94D',14))}
    // the ball: on the spot, then at you
    const spot={x:sx+sh_h*.06,y:feet-sh_h*.02},r0=fh*.035,tx=cw/2+side*fw*.33,ty=high?top+fh*.25:gy-fh*.17,r1=fh*.11;
    if(!kicked)ball(spot.x,spot.y,r0);else{const f=Math.min(1,(tt-kat)/k.T),e=f*f,bx=spot.x+(tx-spot.x)*e,by=spot.y+(ty-spot.y)*e-Math.sin(f*Math.PI)*fh*.08,br=r0+(r1-r0)*e;
      if(ph==='res'&&res&&res.ok){const q=tt-kat-k.T;ball(tx+q*fw*.6*(side||1),ty-q*fh*.6+q*q*fh*2,r1,tt*12)}else if(ph!=='res'||(res&&!res.ok))ball(bx,by,br,tt*12)}
    if(kicked&&ph==='run'){ph='fly';S.kick();if(!res&&d===null&&false)res=null}
    // you: two gloves that move with your dive
    const dv=d===null?0:Math.min(1,(tt-(k.at+td))/.28),gxp=cw/2+(d===2||d===0||d===null?0:d*fw*.33*dv),gyp=d===2?top+fh*(.55-.3*dv):d===null||d===0?gy-fh*.07:gy-fh*(.07+.16*dv),col=HUE[me]?HUE[me][1]:'#1C62E0';
    g.save();g.globalAlpha=.92;g.fillStyle=col;g.strokeStyle='#fff';g.lineWidth=3;for(const s of[-1,1]){g.beginPath();g.ellipse(gxp+s*fh*.065,gyp,fh*.042,fh*.052,s*.3,0,7);g.fill();g.stroke();g.fillStyle='#ffffff55';g.beginPath();g.ellipse(gxp+s*fh*.065,gyp+fh*.012,fh*.022,fh*.016,0,0,7);g.fill();g.fillStyle=col}g.restore();
    // the goal frame around you
    g.fillStyle='#fff';const p=Math.max(8,W*.018);g.fillRect(fx0-p,top-p,p,fh+p);g.fillRect(fx1,top-p,p,fh+p);g.fillRect(fx0-p,top-p,fw+2*p,p);g.strokeStyle='#ffffff22';g.lineWidth=1;g.beginPath();for(let x=fx0;x<fx1;x+=fw/18){g.moveTo(x,top);g.lineTo(x,top+fh*.08)}g.stroke();
    if(ph==='fly'&&tt>=kat+k.T){ph='res';res=res||G.save(k,d===null?0:d,td);if(d===null&&!res.ok)res=G.save(k,0,null);const saved=res.ok;b.push(!saved);flash(saved?t('SAVED!','СЕЙВ!'):res.early?t('TOO EARLY','СЛИШКОМ РАНО'):res.late?t('TOO LATE','ПОЗДНО'):t('GOAL','ГОЛ'));saved?(S.save(),S.cheer(),buzz([20,30,20])):S.net();
      setTimeout(()=>{if(!root||cur!==o)return;if(next())return;const sc=R()<.72;a.push(sc);upd();flash(sc?t(`${nm(T[(a.length-1)%3])} scores for you`,`${nm(T[(a.length-1)%3])} забивает за вас`):t(`${nm(T[(a.length-1)%3])} misses`,`${nm(T[(a.length-1)%3])} не забил`),1300,'toast');sc?S.net():S.save();
        setTimeout(()=>{if(!root||cur!==o)return;if(next())return;start()},1400)},1500)}};
  start();S.whistle()}
// ---------- 3. draw the line ----------
function board(h){const wide=W>H*1.15,top=(wide?60:66),bot=wide?14:panH()+4,rgt=wide?panW()+8:12,lft=12,aw=W-lft-rgt,ah=H-top-bot,s=Math.min(aw/1,ah/h);return{s,ox:lft+(aw-s)/2,oy:top+(ah-s*h)/2+s*.05,wide}}
function line(li){const L=G.LINES[li],o={id:'line'};let segs=[],drawing=null,ph='plan',tt=0,res=null,hintT=0,hints=2;const B=()=>board(1.42),X=(b,x)=>b.ox+x*b.s,Y=(b,y)=>b.oy+y*b.s;
  const holder=()=>segs.length?segs[segs.length-1].to:0,shotDone=()=>segs.length&&segs[segs.length-1].shot,my=team(),rv=rivals();
  const heroOf=i=>my[i%3],dHero=i=>rv[i%3];
  const upd=()=>{const st=P.line[li]||0;screen(o,`<div class="bar">${backB}<div class="ttl">${t('Level','Уровень')} ${li+1}</div><span class="pill">${'★'.repeat(st)}${'☆'.repeat(3-st)}</span></div>
   ${tip('line',t('<b>Draw from the ball with your finger.</b> End on a team-mate for a pass, in the goal for the shot. Then press Play it.','<b>Ведите пальцем от мяча.</b> Конец на партнёре: пас, в воротах: удар. Потом нажмите Играть.'))}<div class="pan"><p class="one"><b>${t(`Score, ${L.n} pass${L.n>1?'es':''} at most.`,`Забейте, не больше ${L.n} ${L.n>1?'пасов':'паса'}.`)}</b> <span class="yel">${{curve:t('3rd star: score with a curve shot','3-я звезда: гол крученым ударом'),one:t('3rd star: only one pass','3-я звезда: только один пас'),all:t('3rd star: every team-mate touches the ball','3-я звезда: мяч у каждого партнёра')}[L.star]}</span></p><div class="row"><button class="bt" data-k="hint" ${hints?'':'disabled'}>${t('Hint','Подсказка')} · ${hints}</button><button class="bt" data-k="undo" ${segs.length&&ph==='plan'?'':'disabled'}>${t('Undo','Отмена')}</button><button class="bt go" data-k="play" ${shotDone()&&ph==='plan'?'':'disabled'}>${shotDone()?t('Play it','Играть'):t('Draw a shot','Нарисуйте удар')}</button></div></div>`)};
  o.act=k=>{if(k==='back')return levels('line');if(k==='hint'&&hints){hints--;hintT=3;upd()}if(k==='undo'&&ph==='plan'){segs.pop();upd()}if(k==='play'&&shotDone()&&ph==='plan'){res=G.play(L,segs);ph='run';tt=0;S.kick();upd()}if(k==='again'){segs=[];ph='plan';res=null;upd()}if(k==='edit'){ph='plan';res=null;upd()}if(k==='next')li+1<G.LINES.length?line(li+1):levels('line')};
  const toU=p=>{const b=B();return[(p.x-b.ox)/b.s,(p.y-b.oy)/b.s]};
  o.down=p=>{if(ph!=='plan'||shotDone())return;const u=toU(p),h=L.a[holder()];if(Math.hypot(u[0]-h[0],u[1]-h[1])<.1)drawing=[[h[0],h[1]]]};
  o.move=p=>{if(!drawing)return;const u=toU(p),l=drawing[drawing.length-1];if(Math.hypot(u[0]-l[0],u[1]-l[1])>.015)drawing.push([G.cl(u[0],0,1),Math.max(-.08,u[1])])};
  o.up=()=>{if(!drawing)return;const s=drawing;drawing=null;if(s.length<3)return;const e=s[s.length-1];let j=L.a.findIndex((a,i)=>i!==holder()&&Math.hypot(a[0]-e[0],a[1]-e[1])<.09);
    seen('line');if(j>=0){s.push([...L.a[j]]);s.to=j;segs.push(s);S.tap()}else if(e[1]<.08){const c=G.cutShot(e[1]<=0?s:s.concat([[e[0]+(e[0]-s[s.length-3][0]),-.05]]));if(c){c.shot=1;segs.push(c);S.tap()}else flash(t('Aim the shot into the goal','Направьте удар в ворота'),1500,'toast')}else flash(t('End the line on a team-mate or in the goal','Закончите линию на партнёре или в воротах'),1500,'toast');upd()};
  o.draw=dt=>{const b=B(),s=b.s;tt+=dt;hintT=Math.max(0,hintT-dt);g.fillStyle='#0b4a2a';g.fillRect(0,0,W,H);
    // the pitch
    const gr=g.createLinearGradient(0,b.oy,0,b.oy+s*1.42);gr.addColorStop(0,'#1f8a3a');gr.addColorStop(1,'#2fa64b');g.fillStyle=gr;g.fillRect(b.ox,b.oy-s*.04,s,s*1.46);g.fillStyle='#ffffff0d';for(let i=0;i<8;i+=2)g.fillRect(b.ox,b.oy+i*s*.18,s,s*.18);
    g.strokeStyle='#ffffffb5';g.lineWidth=2;g.strokeRect(b.ox,b.oy,s,s*1.42);g.strokeRect(X(b,.2),b.oy,s*.6,s*.36);g.strokeRect(X(b,.36),b.oy,s*.28,s*.12);g.beginPath();g.arc(X(b,.5),Y(b,.36),s*.12,.2,Math.PI-.2);g.stroke();
    g.fillStyle='#ffffff30';g.fillRect(X(b,G.MOUTH[0]),b.oy-s*.05,s*(G.MOUTH[1]-G.MOUTH[0]),s*.05);g.fillStyle='#fff';g.fillRect(X(b,G.MOUTH[0])-3,b.oy-s*.05,4,s*.05);g.fillRect(X(b,G.MOUTH[1])-1,b.oy-s*.05,4,s*.05);
    const run=ph!=='plan'&&res,T0=run?Math.min(tt,res.t):0;
    // rivals: where they walk, and where they are
    L.d.forEach((d,i)=>{if(!Array.isArray(d)){g.save();g.strokeStyle='#ff6b7d88';g.setLineDash([6,6]);g.lineWidth=2;g.beginPath();g.moveTo(X(b,d.a[0]),Y(b,d.a[1]));g.lineTo(X(b,d.b[0]),Y(b,d.b[1]));g.stroke();g.restore()}
      const p=G.dpos(d,T0);g.fillStyle='#C5162E66';g.beginPath();g.arc(X(b,p[0]),Y(b,p[1]),G.RAD*s,0,7);g.fill();hero(dHero(i),1,X(b,p[0]),Y(b,p[1])+s*.02,s*.16,0,1,false)});
    // the keeper
    const kx=run?res.K[Math.min(res.K.length-1,Math.floor(T0*120))]:.5;hero(rv[1],1,X(b,kx),Y(b,.02)+s*.01,s*.13,0,1,false);
    // our heroes
    L.a.forEach((a,i)=>{g.fillStyle='#2f8bff55';g.beginPath();g.ellipse(X(b,a[0]),Y(b,a[1])+s*.015,s*.05,s*.018,0,0,7);g.fill();hero(heroOf(i),0,X(b,a[0]),Y(b,a[1])+s*.02,s*.18,0,1,false)});
    // lines
    const path=(q,c,w,dash)=>{g.save();g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.lineJoin='round';g.setLineDash(dash||[]);g.beginPath();q.forEach((p,i)=>i?g.lineTo(X(b,p[0]),Y(b,p[1])):g.moveTo(X(b,p[0]),Y(b,p[1])));g.stroke();g.restore()};
    if(hintT>0)G.HINTS[li].forEach(q=>path(q,`rgba(255,201,77,${Math.min(1,hintT)})`,5,[2,10]));
    segs.forEach(q=>path(q,q.shot?'#FFD21Ecc':'#ffffffcc',4,[10,8]));if(drawing)path(drawing,'#fff',5);
    // the ball
    let bp=L.a[holder()];if(run){const q=res.T.find(z=>T0<=z.t0+z.d+1e-9)||res.T[res.T.length-1];bp=G.at(q.s,(T0-q.t0)/q.d*q.len)}else bp=L.a[0];
    ball(X(b,bp[0])+(run?0:s*.035),Y(b,bp[1])+(run?0:s*.01),s*.024,run?tt*10:0);
    if(run&&tt>=res.t&&ph==='run'){ph='done';const st=G.stars(L,segs,res,0),m={goal:t('GOAL!','ГОЛ!'),saved:t('SAVED','СЕЙВ'),wide:t('WIDE','МИМО'),blocked:t(`Blocked by ${nm(dHero(res.why))}`,`Перехватил ${nm(dHero(res.why))}`),short:t('No shot','Нет удара')}[res.out];
      if(res.out==='goal'){S.net();S.cheer();buzz(40);if(st>(P.line[li]||0)){P.line[li]=st;keep()}}else res.out==='saved'?S.save():S.boo();
      ui.append(el(`<div class="end" style="background:#030a22aa"><h1>${esc(m)}</h1>${res.out==='goal'?`<p style="font-size:34px;margin:0;color:#FFC94D">${'★'.repeat(st)}${'☆'.repeat(3-st)}</p>`:''}<div class="row"><button class="bt" data-x="edit">${t('Change it','Изменить')}</button><button class="bt" data-x="again">${t('Draw again','Заново')}</button>${res.out==='goal'?`<button class="bt go" data-x="next">${t('Next','Дальше')}</button>`:''}</div></div>`));ui.querySelectorAll('[data-x]').forEach(x=>x.onclick=()=>{S.tap();o.act(x.dataset.x)})}
    if(run&&res.out==='blocked'&&tt>=res.t){const w=res.where;g.save();g.strokeStyle='#FF3D57';g.lineWidth=6;g.lineCap='round';const c=s*.03;g.beginPath();g.moveTo(X(b,w[0])-c,Y(b,w[1])-c);g.lineTo(X(b,w[0])+c,Y(b,w[1])+c);g.moveTo(X(b,w[0])+c,Y(b,w[1])-c);g.lineTo(X(b,w[0])-c,Y(b,w[1])+c);g.stroke();g.restore()}};
  upd()}
// ---------- 4. trick shot ----------
function trick(li){const L=G.TRICKS[li],o={id:'trick'};let ph='aim',aimP=null,v=null,r=null,tt=0,pre=null;const B=()=>board(1.5),X=(b,x)=>b.ox+x*b.s,Y=(b,y)=>b.oy+y*b.s,nt=(L.t||[]).length,need=L.k||nt;
  const kinds=[...new Set((L.t||[]).map(q=>q[0]))];
  const upd=()=>{const st=P.trick[li]||0;screen(o,`<div class="bar">${backB}<div class="ttl">${t('Trick shot','Трюковой удар')} · ${li+1}</div><span class="pill">${'★'.repeat(st)}${'☆'.repeat(3-st)}</span></div>
   ${tip('trick',t('<b>Drag back from the ball</b> to aim, let go to kick. You have one kick.','<b>Тяните назад от мяча</b>, отпустите для удара. Удар один.'))}<div class="pan"><p class="one"><b>${t('1 kick into the goal.','1 удар в ворота.')}</b> <span class="yel">★★ ${t('bounce off a wall','отскок от стены')} · ★★★ ${L.st==='bounce'?t('bounce twice','два отскока'):need===nt?t(`touch all ${nt} tiles`,`коснитесь всех ${nt} плиток`):t(`touch ${need} of ${nt} tiles`,`коснитесь ${need} из ${nt} плиток`)}</span></p><div class="row" style="font-size:12px;gap:12px">${kinds.map(k=>`<span><i style="display:inline-block;width:12px;height:12px;border-radius:3px;vertical-align:-2px;background:${{ice:'#bfeaff',sand:'#e8c27a',wind:'#58e0c0'}[k]}"></i> ${{ice:t('Ice: faster','Лёд: быстрее'),sand:t('Sand: stops it','Песок: тормозит'),wind:t('Wind: turns it','Ветер: сносит')}[k]}</span>`).join('')}</div></div>`)};
  o.act=k=>{if(k==='back')return levels('trick');if(k==='again'){ph='aim';r=null;tt=0;upd()}if(k==='next')li+1<G.TRICKS.length?trick(li+1):levels('trick')};
  const toU=p=>{const b=B();return[(p.x-b.ox)/b.s,(p.y-b.oy)/b.s]};
  o.down=p=>{if(ph!=='aim')return;const u=toU(p);if(Math.hypot(u[0]-L.b[0],u[1]-L.b[1])<.16)aimP=u};
  o.move=p=>{if(!aimP)return;aimP=toU(p);const dx=L.b[0]-aimP[0],dy=L.b[1]-aimP[1],d=Math.hypot(dx,dy),pw=Math.min(1,d/.4);v=d>.02?[dx/d*G.MAXV*pw,dy/d*G.MAXV*pw]:null;pre=v?G.roll(L,v,.55).path:null};
  o.up=()=>{if(!aimP)return;aimP=null;if(!v||Math.hypot(v[0],v[1])<G.MAXV*.08){v=null;pre=null;return}seen('trick');r=G.roll(L,v);ph='roll';tt=0;pre=null;S.kick();buzz(15);v=null};
  let hitN=0;
  o.draw=dt=>{const b=B(),s=b.s;tt+=dt;g.fillStyle='#04114A';g.fillRect(0,0,W,H);
    const bg=g.createRadialGradient(X(b,.5),Y(b,.6),s*.1,X(b,.5),Y(b,.6),s*1.1);bg.addColorStop(0,'#16338F');bg.addColorStop(1,'#061B66');g.fillStyle=bg;g.fillRect(b.ox,b.oy,s,s*1.5);
    g.strokeStyle='#ffffff10';g.lineWidth=1;g.beginPath();for(let x=0;x<=1.001;x+=.1){g.moveTo(X(b,x),b.oy);g.lineTo(X(b,x),Y(b,1.5))}for(let y=0;y<=1.501;y+=.1){g.moveTo(b.ox,Y(b,y));g.lineTo(X(b,1),Y(b,y))}g.stroke();
    // tiles
    const time=r&&ph!=='aim'?Math.min(tt,r.time):0,seen=new Set;if(r&&ph!=='aim'){const n=Math.min(r.path.length-1,Math.floor(tt*60));for(let i=0;i<=n;i++){const p=r.path[i];(L.t||[]).forEach((q,j)=>{if(p[0]>q[1]&&p[0]<q[1]+q[3]&&p[1]>q[2]&&p[1]<q[2]+q[4])seen.add(j)})}}
    (L.t||[]).forEach((q,j)=>{const c={ice:'#bfeaff',sand:'#e8c27a',wind:'#58e0c0'}[q[0]];g.fillStyle=c+(seen.has(j)?'cc':'66');rr(X(b,q[1]),Y(b,q[2]),q[3]*s,q[4]*s,8);g.fill();g.strokeStyle=c;g.lineWidth=2;g.stroke();
      if(q[0]==='wind'){g.save();g.strokeStyle='#ffffffaa';g.lineWidth=2;const a=Math.atan2(q[6],q[5]);for(let k=0;k<3;k++){const ph2=((tt*.6+k/3)%1),cx=X(b,q[1]+q[3]*.5)+Math.cos(a)*(ph2-.5)*Math.min(q[3],q[4])*s*.8,cy=Y(b,q[2]+q[4]*.5)+Math.sin(a)*(ph2-.5)*Math.min(q[3],q[4])*s*.8,l=s*.04;g.beginPath();g.moveTo(cx-Math.cos(a)*l,cy-Math.sin(a)*l);g.lineTo(cx+Math.cos(a)*l,cy+Math.sin(a)*l);g.lineTo(cx+Math.cos(a)*l-Math.cos(a-.6)*l*.5,cy+Math.sin(a)*l-Math.sin(a-.6)*l*.5);g.stroke()}g.restore()}
      if(q[0]==='sand'){g.fillStyle='#a77a2e88';for(let k=0;k<14;k++){const u=(k*.618)%1,w=(k*.377)%1;g.fillRect(X(b,q[1]+q[3]*u)-1,Y(b,q[2]+q[4]*w)-1,2.5,2.5)}}});
    // walls
    const wall=(x,y,w,h)=>{g.fillStyle='#8a93a8';rr(X(b,x),Y(b,y),w*s,h*s,4);g.fill();g.strokeStyle='#5d6680';g.lineWidth=2;g.stroke();g.strokeStyle='#ffffff33';g.beginPath();g.moveTo(X(b,x)+3,Y(b,y)+3);g.lineTo(X(b,x+w)-3,Y(b,y)+3);g.stroke()};
    L.w.forEach(q=>wall(...q));(L.m||[]).forEach(m=>wall(m[0]+G.mpos(m,time),m[1],m[2],m[3]));
    // the boards and the goal
    g.strokeStyle='#ffffffcc';g.lineWidth=4;g.beginPath();g.moveTo(X(b,L.g[0]),b.oy);g.lineTo(b.ox,b.oy);g.lineTo(b.ox,Y(b,1.5));g.lineTo(X(b,1),Y(b,1.5));g.lineTo(X(b,1),b.oy);g.lineTo(X(b,L.g[1]),b.oy);g.stroke();
    g.fillStyle='#ffffff22';g.fillRect(X(b,L.g[0]),b.oy-s*.06,(L.g[1]-L.g[0])*s,s*.06);g.strokeStyle='#ffffff66';g.lineWidth=1;g.beginPath();for(let x=L.g[0];x<=L.g[1]+.001;x+=.025){g.moveTo(X(b,x),b.oy-s*.06);g.lineTo(X(b,x),b.oy)}g.stroke();g.fillStyle='#FFD21E';g.fillRect(X(b,L.g[0])-3,b.oy-s*.06,5,s*.06);g.fillRect(X(b,L.g[1])-2,b.oy-s*.06,5,s*.06);
    // aim
    if(pre){g.save();g.fillStyle='#ffffffcc';pre.forEach((p,i)=>{if(i%3===0){g.beginPath();g.arc(X(b,p[0]),Y(b,p[1]),2.6,0,7);g.fill()}});g.restore()}
    if(aimP&&v){g.save();g.strokeStyle='#FFB43A';g.lineWidth=4;g.beginPath();g.moveTo(X(b,L.b[0]),Y(b,L.b[1]));g.lineTo(X(b,aimP[0]),Y(b,aimP[1]));g.stroke();g.restore()}
    // the ball
    let bp=L.b;if(r&&ph!=='aim'){const n=Math.min(r.path.length-1,Math.floor(tt*60));bp=r.path[n]}ball(X(b,bp[0]),Y(b,bp[1]),G.BR*s,ph==='roll'?tt*9:0);
    if(ph==='roll'&&tt*60>=r.path.length-1){ph='done';const st=G.tstars(L,r);if(r.out==='goal'){S.net();S.cheer();buzz(40);if(st>(P.trick[li]||0)){P.trick[li]=st;keep()}}else S.boo();
      ui.append(el(`<div class="end" style="background:#030a22aa"><h1>${r.out==='goal'?t('GOAL!','ГОЛ!'):t('It stopped','Мяч остановился')}</h1>${r.out==='goal'?`<p style="font-size:34px;margin:0;color:#FFC94D">${'★'.repeat(st)}${'☆'.repeat(3-st)}</p>`:''}<p class="mut">${t(`${r.hits} bounce${r.hits===1?'':'s'}, ${r.touched.size} of ${nt} tiles`,`Отскоков: ${r.hits}, плиток: ${r.touched.size} из ${nt}`)}</p><div class="row"><button class="bt" data-x="again">${t('Try again','Ещё раз')}</button>${r.out==='goal'?`<button class="bt go" data-x="next">${t('Next','Дальше')}</button>`:''}</div></div>`));ui.querySelectorAll('[data-x]').forEach(x=>x.onclick=()=>{S.tap();o.act(x.dataset.x)})}};
  upd()}
// ---------- the TEST button on the home screen ----------
const btn=()=>{const home=!!D.querySelector('#page .nteam')&&!root,b=D.getElementById('tmb');if(home&&!b){const e=el(`<button id="tmb">TEST · ${t('4 modes','4 режима')}</button>`);e.onclick=ev=>{ev.stopPropagation();au();open()};D.body.append(e)}else if(!home&&b)b.remove()};
D.head.append(Object.assign(D.createElement('style'),{textContent:css}));new MutationObserver(btn).observe(D.body,{childList:true,subtree:true});setInterval(btn,1000);
window.TMODES={open,close};
