// The playable match: draws sim.js with the stadium and heroes of stage.js, reads the thumbs, plays the sounds.
import {ghost,T,PI,still,R,S,C,Z,tick,SKY,sun,led,led2,fans,HERO,qa,va,cl,sm,mixA,clip,T1,T2,BR,ball,load} from '../models/arena/stage.js';
import {Match,readClips,F} from './sim.js';import {sfx} from './sfx.js';import * as fx from './fx.js';import * as H from './hud.js';
const {U,t,NAME,POW}=H,$=q=>document.querySelector(q),W=(x,y,z)=>new T.Vector3(x,z,-y),hy=Math.hypot;
let clips,m=null,mode='home',level=1,paused=false,dpr=Math.min(devicePixelRatio||1,2);R.setPixelRatio(dpr);
const inp={x:0,y:0,shoot:false,pass:false,tackle:false,power:false,run:false};
// ---------------------------------------------------------------- heroes on their skeletons
const ringG=r=>new T.RingGeometry(r,r+.11,40),V={};
function dress(){for(const k in HERO){const h=HERO[k],big=k==='stone';h.red.value=['lightning','shadow','stone'].includes(k)?1:0;h.rg.geometry.dispose();h.rg.geometry=ringG(big?1.0:.66);h.from=h.B.map(()=>new T.Quaternion());h.cur=h.B.map(()=>new T.Quaternion());h.fo=[0,0,0];h.off=[0,0,0];h.key='';h.bt=1;h.bd=.2;h.clock=Math.random()*3;V[k]=h}}
function draw(h,name,time,o={}){ // time in seconds of the move; o.amp mixes with standing, o.xy uses the body's own travel
  if(h.key!==name){for(let i=0;i<h.n;i++)h.from[i].copy(h.cur[i]);h.fo=o.jump?[0,0,h.off[2]]:[...h.off];h.key=name;h.bt=0;h.bd=o.blend||.16}
  const p=clip(h,name,time,T1);let q=[0,0,p[2]];if(o.amp!=null&&o.amp<1){const s=clip(h,'Stand',h.clock,T2);for(let i=0;i<h.n;i++)T1[i].copy(T2[i].slerp(T1[i],o.amp));q[2]=s[2]+(p[2]-s[2])*o.amp}
  if(o.xy){const c=Math.cos(o.a),s=Math.sin(o.a),x=p[0]-o.xy[0],y=p[1]-o.xy[1];q[0]=x*c-y*s;q[1]=x*s+y*c}
  h.bt+=o.dt;const k=sm(0,1,h.bt/h.bd);for(let i=0;i<h.n;i++){if(k<1)T1[i].slerp(h.from[i],1-k);h.cur[i].copy(T1[i]);h.B[i].quaternion.copy(T1[i])}for(let i=0;i<3;i++)h.off[i]=h.fo[i]+(q[i]-h.fo[i])*k;
  h.G.position.set(o.x+h.off[0],o.y+h.off[1],h.off[2]+.02);h.G.rotation.z=o.a;h.G.visible=true}
function hero(p,dt){const h=V[p.k],b=m.b,o={x:p.x,y:p.y,a:p.a,dt};h.clock+=dt;const v=p.v||0,mv=h.mv;let n='Stand',s=h.clock;
  if(p.st==='shot'||p.st==='pass'){n=p.st==='shot'?'Shot':'Pass';s=p.t+p.from;o.xy=mv[n].p[mv[n].hit];o.blend=.10}
  else if(p.st==='dive'){n=p.dive.m;s=(p.dive.f+p.t*p.dive.rate*30)/30;if(p.t*p.dive.rate>1)s=Math.min(s,2.5);o.xy=[0,0];o.blend=.07}
  else if(p.st==='tackle'){n='Tackle';s=p.t+.03;o.blend=.09}
  else if(p.st==='fall'){n='Fall';s=p.t;o.blend=.10}
  else if(p.st==='joy'){n='Celebrate';s=h.clock}else if(p.st==='sad'){n='Sad';o.blend=.45}
  else if(p.st==='cast'){n='Celebrate';s=.16+p.t*.9;o.blend=.10}
  else if(p.gk&&b.own===p){n='Ready';o.blend=.2}
  else{const f=Math.sin(p.a)*p.vx-Math.cos(p.a)*p.vy,l=Math.cos(p.a)*p.vx+Math.sin(p.a)*p.vy;if(p.gk&&v>.35&&Math.abs(l)>Math.abs(f)*.8&&mv.Side){n='Side';h.sd=(h.sd||0)+dt*Math.sign(l)*Math.min(1.6,v/1.5);s=h.sd}else if(v>.45){n='Run';s=p.ph*mv.Run.p.length/30;o.amp=p.amp}else if(p.gk||(m.phase==='play'&&b.own&&b.own.team!==p.team&&!p.gk))n='Ready'}
  if(h.last==='dive'&&p.st!=='dive')o.jump=1;h.last=p.st;draw(h,n,s,o);
  // ring under the hero
  const me=p===m.act&&m.phase!=='end',R0=h.rg;R0.visible=true;R0.position.set(p.x+(p.st==='dive'?h.off[0]:0),p.y+(p.st==='dive'?h.off[1]:0),.05);R0.material.color.set(p.team?0xff3b4e:me?0xffd21e:0x4fb4ff);R0.material.opacity=me?1:.55;R0.scale.setScalar(me?1.12+.04*Math.sin(tick.value*7):1);R0.renderOrder=2}
const arrow=new T.Mesh(new T.ConeGeometry(.17,.30,4).rotateX(-PI/2),new T.MeshBasicMaterial({color:0xffd21e})),aim=new T.Mesh(new T.RingGeometry(.20,.29,28).rotateY(-PI/2),new T.MeshBasicMaterial({color:0xffd21e,transparent:true,opacity:.95,side:T.DoubleSide,depthTest:false}));aim.renderOrder=8;
// ---------------------------------------------------------------- camera: behind our heroes, always looking at the rival goal
const cam={p:new T.Vector3(),t:new T.Vector3(),on:0,sh:0,back:0};const tall=()=>C.aspect<.8;
function look(p,g,f,dt,k=5){const e=cam.on?1-Math.exp(-dt*k):1;cam.on=1;cam.p.lerp(p,e);cam.t.lerp(g,e);C.position.copy(cam.p);cam.sh=Math.max(0,cam.sh-dt*2.6);if(cam.sh&&!still){const s=cam.sh*cam.sh*.22;C.position.x+=(Math.random()-.5)*s;C.position.y+=(Math.random()-.5)*s}C.lookAt(cam.t);if(Math.abs(C.fov-f)>.05){C.fov+=(f-C.fov)*e;C.updateProjectionMatrix()}}
function follow(dt){const b=m.b,a=m.act,def=(b.own&&b.own.team===1)||(!b.own&&b.last&&b.last.team===1&&!(b.to&&b.to.team===0));cam.back+=((def?1:0)-cam.back)*(1-Math.exp(-dt*2.2));const w=cam.back,T_=tall(),near=cl((-b.x-4)/9)*w,sh=!!b.shot&&b.shot.p.team===0,kb=sh?.45:.60,fx=b.x*kb+a.x*(1-kb)+(sh?0:b.vx*.10),fy=b.y*.62+a.y*.38,D=(T_?8.6:9.4)+2.0*w+1.0*near,Hh=(T_?6.6:5.6)+1.5*w+2.6*near;ghost.value+=((cam.p.x<-14.2&&cam.on?1:0)-ghost.value)*(1-Math.exp(-dt*6));
  const cx=Math.max(-19.0,Math.min(5.0,fx-D)),cy=fy*(T_?.80:.55);look(W(cx,cy,Hh),W(fx+(T_?2.5:2.4)-1.9*w-2.4*near,fy*(T_?.90:.75),.4),T_?62:44,dt,4.2)}
const shot={k:'',t:0};
function scene(name,dt){if(shot.k!==name){shot.k=name;shot.t=0;cam.on=0}shot.t+=dt;return shot.t}
// line-up on the pitch for the first page and the result
function line(list,st,dt,wide){for(const k in V){V[k].G.visible=V[k].rg.visible=false}list.forEach(([k,x,y,a],i)=>{const h=V[k];h.clock+=dt;draw(h,st,h.clock+i*.27,{x,y,a,dt,blend:.3});h.rg.visible=false});ball.visible=st==='Stand';ball.position.set(1.75,-.75,BR);arrow.visible=aim.visible=false;fx.comet(false)}
const LINE=[['ice',3.0,0,-PI/2],['fire',4.5,1.55,-PI/2-.18],['tree',4.9,-1.75,-PI/2+.18]],LOST=[['lightning',3.0,0,-PI/2],['shadow',4.5,1.6,-PI/2-.18],['stone',5.1,-2.0,-PI/2+.18]];
// ---------------------------------------------------------------- what happened -> sound, sparks, words
let lastPass=0;
function events(){const b=m.b;for(const e of m.ev){const p=e.p;switch(e.t){
  case'tick':H.msg('count',e.n,'',900);sfx.play('tick');break;
  case'whistle':sfx.play(e.short?'short':'whistle');if(!e.short)H.msg('word',t('PLAY!','ИГРА!'),'',800);break;
  case'kick':sfx.play('kick',e.v);fx.puff(e.x,e.y);fx.flash(e.x,e.y,.3);if(e.comet){sfx.play('comet');cam.sh=1.1;fx.flash(e.x,e.y,.4,0xff8a1c)}break;
  case'pass':sfx.play('pass');fx.puff(e.x,e.y);break;case'take':sfx.play('touch');break;case'bounce':if(e.v>2)sfx.play('bounce',e.v);break;
  case'post':sfx.play('post',e.v);sfx.play('ooh');cam.sh=.8;fx.flash(b.x,b.y,b.z);break;case'board':sfx.play('board',e.v);break;
  case'slide':sfx.play('slide');fx.turf(p.x,p.y,Math.sin(p.a)*8,-Math.cos(p.a)*8);break;
  case'steal':sfx.play('steal');fx.flash(b.x,b.y,.3,p.team?0xff3b4e:0x58c6ff);if(p===m.act)buzz(18);break;case'body':sfx.play('body');sfx.play('ooh',.1);break;
  case'save':if(e.catch&&!e.v)sfx.play('catch');sfx.play('save');fx.flash(b.x,b.y,b.z);if(p.team===1||m.phase==='play')H.msg('word',t('SAVE!','СЕЙВ!'),'',850);break;
  case'ice':sfx.play('ice');fx.castIce(p.x,p.y);cam.sh=1.2;buzz(40);H.msg('band',POW.ice[U.L],POW.ice[2+U.L],1700);break;
  case'comet':H.msg('band',POW.fire[U.L],POW.fire[2+U.L],1500);buzz(40);break;case'slip':sfx.play('slip');fx.frost(p.x,p.y,.2,8);break;case'burn':sfx.play('save');fx.flash(b.x,b.y,b.z,0xff7a1c);break;
  case'nopower':case'needball':sfx.play('no');if(e.t==='needball')H.msg('word',t('GET THE BALL','НУЖЕН МЯЧ'),'',900);break;
  case'out':sfx.play('short');H.msg('word',t('OUT','АУТ'),'',900);break;case'tock':sfx.play('tock');break;case'golden':sfx.play('whistle');H.msg('band',t('Golden goal','Золотой гол'),t('The next goal wins','Следующий гол решает всё'),2400);break;
  case'goal':{const us=e.team===0,s=Math.sign(b.x);sfx.play(us?'goal':'groan');cam.sh=1;buzz(us?[40,60,80]:30);fx.flash(b.x,b.y,b.z,0xffd21e);if(us)setTimeout(()=>mode==='match'&&fx.confetti(p.x-1,p.y,2.4),1150);H.msg(us?'goal':'lost',us?t('GOAL!','ГОЛ!'):t('THEY SCORED','ГОЛ В НАШИ'),(e.own?t('Own goal','Автогол'):NAME[p.k][U.L])+', '+m.score[0]+' : '+m.score[1],3300);break}
  case'end':sfx.play('end');H.msg('word',t('FULL TIME','КОНЕЦ'),'',1700);break}}m.ev.length=0}
const buzz=v=>{try{navigator.vibrate&&navigator.vibrate(v)}catch(e){}};
// ---------------------------------------------------------------- one frame of the match
let lb=null,dribble=0;
function play(dt){const n=Math.max(1,Math.ceil(dt*60-.01));for(let i=0;i<n;i++)m.step(dt/n,inp);events();const b=m.b;
  if(m.phase==='goal'){const s=m.scorer;for(const p of m.p)if(p.st==='joy')p.a=mixA(p.a,-PI/2,1-Math.exp(-dt*5))}
  for(const p of m.p)hero(p,dt);
  ball.visible=true;ball.position.set(b.x,b.y,b.z);ball.scale.setScalar(1);if(lb&&!b.held){const dx=b.x-lb[0],dy=b.y-lb[1],L=hy(dx,dy);if(L>1e-4&&L<1.5){va.set(-dy/L,dx/L,0);qa.setFromAxisAngle(va,L/BR);ball.quaternion.premultiply(qa)}}lb=[b.x,b.y];
  const v=hy(b.vx,b.vy);if(b.comet)for(let i=0;i<3;i++)fx.flame(b.x-b.vx*dt*i/3,b.y-b.vy*dt*i/3,b.z,1.2);else if(b.shot&&v>9)for(let i=0;i<3;i++)fx.trail(b.x-b.vx*dt*i/3,b.y-b.vy*dt*i/3,b.z);const f=m.p[1];if(f.st==='shot'&&f.kick.comet&&!f.done)fx.flame(b.x,b.y,b.z,1);fx.comet(!!b.comet||(f.st==='shot'&&f.kick.comet&&!f.done));
  if(m.act.run&&m.act.v>4&&Math.random()<dt*9)fx.turf(m.act.x,m.act.y,-m.act.vx*.2,-m.act.vy*.2);
  const a=m.act,on=m.phase!=='end'&&m.phase!=='goal';arrow.visible=on;arrow.position.set(a.x,a.y,2.62+.06*Math.sin(tick.value*5));arrow.rotation.z=tick.value*2.4;
  aim.visible=false;if(on&&b.own===a&&a.charge>.06){const L=hy(inp.x,inp.y),k=m.keeper(1),ty=L>.3?cl(inp.y*2.6,-1,1)*(F.gw-.42):(k.y>0?-1:1)*(F.gw-.55),c=a.charge-.1;aim.visible=true;aim.position.set(F.gx-.05,ty,.34+1.75*Math.min(Math.max(c,0),1)+Math.max(0,c-1)*4.2);aim.material.color.set(c>1?0xff3b4e:0xffd21e)}
  sfx.crowd(cl((Math.abs(b.x)-5)/8)+(m.phase==='goal'?1:0));
  if(m.phase==='goal'&&m.pt<3.25){const s=scene('goal'+m.score.join(),dt),p=m.goalTeam===0?m.scorer:m.p[0];if(m.goalTeam)p.a=mixA(p.a,-PI/2,1-Math.exp(-dt*4));const d=(tall()?5.0:4.2)-.35*s,q=p.y>0?-1:1;look(W(p.x-d,p.y+q*(1.0-.5*s),1.7),W(p.x,p.y,tall()?1.05:1.2),tall()?52:40,dt,6)}
  else if(m.phase==='count'){const s=scene('count',dt);cam.on=s>dt?1:0;if(!cam.on){cam.p.copy(W(-13,-5.5,9.5));cam.t.copy(W(2,0,1));cam.on=1}follow(dt*.55)}
  else{if(shot.k.startsWith('goal'))cam.on=0;shot.k='play';follow(dt)}
  H.show(m);far();
  if(m.phase==='end'&&m.pt<=0)result()}
function far(){const q=m.p[1-m.p.indexOf(m.act)];if(!q||m.phase==='end'||m.phase==='goal')return H.far(null);va.copy(W(q.x,q.y,1.2)).project(C);const w=innerWidth,h=innerHeight,x=(va.x*.5+.5)*w,y=(.5-va.y*.5)*h;if(va.z<1&&x>6&&x<w-6&&y>60&&y<h-30)return H.far(null);const bh=va.z>1;H.far([cl(bh?w-x:x,8,w-48),cl(bh?h*.55:y,170,h*.60)],q.k)}
// ---------------------------------------------------------------- pages
function fade(f){$('#fade').classList.add('on');setTimeout(()=>{f();$('#fade').classList.remove('on')},window.SHOT?0:170)}
function home(){mode='home';ghost.value=0;paused=false;m=null;H.hud(false);H.msg('');H.home();shot.k='';cam.on=0;fx.clear();sfx.crowd(.1)}
function start(){sfx.start();mode='versus';H.hud(false);H.msg('');H.versus();sfx.play('goal');sfx.crowd(.6);shot.k='';fx.clear();vsT=2.3}
let vsT=0;
function kickoff(){mode='match';paused=false;H.page('');m=new Match(clips,{level:U.level});lb=null;reset();H.hud(true);shot.k='';cam.on=0;cam.back=0;for(const k in V){V[k].key='';V[k].bt=9}}
function result(){mode='result';H.msg('');ghost.value=0;H.hud(false);H.result(m);shot.k='';cam.on=0;fx.clear();if(m.win===0)for(let i=0;i<3;i++)setTimeout(()=>mode==='result'&&fx.confetti(3,(i-1)*1.6,3),i*420)}
function pause(){if(mode!=='match'||paused||!m||m.phase==='end')return;paused=true;reset();H.pause(m,sfx.on);sfx.hush(true)}
function act(a){sfx.start();if(a!=='sound')sfx.play('ui');const[k,v]=a.split(':');if(k==='lang'){U.L=+v;H.save();document.documentElement.lang=U.L?'ru':'en';H.home()}else if(k==='level'){U.level=+v;H.save();H.home()}else if(k==='play'){if(!U.seen){H.how()}else start()}else if(k==='go'){U.seen=1;H.save();start()}else if(k==='again')start();else if(k==='home')fade(home);else if(k==='pause')pause();else if(k==='resume'){paused=false;H.page('');sfx.hush(false)}else if(k==='sound'){sfx.set(!sfx.on);H.pause(m,sfx.on)}}
document.addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(b)act(b.dataset.a)});
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
// ---------------------------------------------------------------- thumbs and keys
let st=null;const key={},keys={ArrowUp:'u',KeyW:'u',ArrowDown:'d',KeyS:'d',ArrowLeft:'l',KeyA:'l',ArrowRight:'r',KeyD:'r'};
function reset(){st=null;for(const k in key)delete key[k];Object.assign(inp,{x:0,y:0,shoot:false,pass:false,tackle:false,power:false,run:false});if(!$('#hud').hidden&&$('#stk'))H.knob(null,null,0,0)}
const live=()=>mode==='match'&&!paused,mine=()=>{const b=m.b;return b.own?b.own.team===0:b.to?b.to.team===0:false};
function main(d){if(!d){inp.shoot=false;return}if(mine())inp.shoot=true;else inp.tackle=true}
const BT={bs:main,ba:d=>{if(d)inp.pass=true},br:d=>{inp.run=d},bw:d=>{if(d)inp.power=true}},held=new Map();
addEventListener('pointerdown',e=>{if(!live())return;const b=e.target.closest('.rb,#bw');if(b){e.preventDefault();sfx.start();held.set(e.pointerId,b.id);b.classList.add('dn');try{b.releasePointerCapture(e.pointerId)}catch(_){}BT[b.id](true);return}if(e.target.closest('button'))return;if(!st&&e.clientX<innerWidth*.58&&e.clientY>innerHeight*.28){st={id:e.pointerId,x:e.clientX,y:e.clientY};H.knob(st.x,st.y,0,0,1)}},{passive:false});
addEventListener('pointermove',e=>{if(!st||e.pointerId!==st.id)return;let dx=e.clientX-st.x,dy=e.clientY-st.y,L=hy(dx,dy),M=44;if(L>M*1.7){st.x+=dx*(1-M*1.7/L);st.y+=dy*(1-M*1.7/L);dx=e.clientX-st.x;dy=e.clientY-st.y;L=hy(dx,dy)}const k=L>M?M/L:1,q=L<7?0:Math.min(1,L/M);inp.x=q?-dy/L*q:0;inp.y=q?-dx/L*q:0;H.knob(st.x,st.y,dx*k,dy*k,1)});
const up=e=>{if(st&&e.pointerId===st.id){st=null;inp.x=inp.y=0;if(!$('#hud').hidden)H.knob(null,null,0,0)}const b=held.get(e.pointerId);if(b){held.delete(e.pointerId);const q=document.getElementById(b);q&&q.classList.remove('dn');BT[b](false)}};addEventListener('pointerup',up);addEventListener('pointercancel',up);addEventListener('contextmenu',e=>e.preventDefault());addEventListener('touchmove',e=>{if(live())e.preventDefault()},{passive:false});
function kb(e,d){if(e.code==='Escape'&&d&&mode==='match'){paused?act('resume'):pause();return}if(!live())return;if(e.repeat){e.preventDefault();return}const k=keys[e.code];if(k){key[k]=d;const x=(key.u?1:0)-(key.d?1:0),y=(key.l?1:0)-(key.r?1:0),L=hy(x,y)||1;inp.x=x/L;inp.y=y/L}else if(e.code==='KeyJ')main(d);else if(e.code==='KeyK'){if(d)inp.pass=true}else if(e.code==='KeyL'||e.code.startsWith('Shift'))inp.run=d;else if(e.code==='Space'){if(d)inp.power=true}else return;e.preventDefault()}
addEventListener('keydown',e=>kb(e,true));addEventListener('keyup',e=>kb(e,false));addEventListener('blur',()=>live()&&reset());
// ---------------------------------------------------------------- loop
function size(){R.setSize(innerWidth,innerHeight);C.aspect=innerWidth/innerHeight;C.updateProjectionMatrix();fx.scale.value=innerHeight*dpr/2/Math.tan(C.fov*PI/360)}addEventListener('resize',size);
let last=0,slow=0,fr=0,sum=0;window.STAT={};
function frame(ms){const dt=Math.min(.05,Math.max(.001,(ms-last)/1000));last=ms;if(!paused)tick.value+=dt;if(!still){led.offset.x=-tick.value*.006;led2.offset.x=tick.value*.008}
  if(mode==='match'){if(!paused)play(dt)}
  else if(mode==='result'){const s=scene('res',dt),w=m.win,L=w===1?LINE:LINE;line(L,w===0?'Celebrate':w===1?'Sad':'Stand',dt);if(w!==0)ball.visible=false;look(W(-3.6+.0*s,Math.sin(s*.25)*.5,1.9),W(3.6,-.05,tall()?.35:.6),tall()?58:40,dt,3)}
  else{const s=scene('home',dt);line(LINE,'Stand',dt);look(W(-3.7,Math.sin(s*.22)*.7,1.75),W(3.6,-.05,tall()?.55:.7),tall()?58:40,dt,3);if(mode==='versus'){vsT-=dt;if(vsT<=0)fade(kickoff),mode='wait'}}
  if(!paused)fx.step(dt,m&&mode==='match'?m.ice:0);SKY.position.copy(C.position);fx.scale.value=innerHeight*dpr/2/Math.tan(C.fov*PI/360);if(!window.NODRAW)R.render(S,C);
  sum+=dt;if(++fr===45){const f=sum/45;STAT.fps=1/f;fr=sum=0;if(!window.SHOT&&!document.hidden&&f>1/33&&slow<5){slow++;if(slow<3){dpr=Math.max(.9,dpr*.78);R.setPixelRatio(dpr);size()}else if(slow===3)fans.forEach(o=>o.count=Math.ceil(o.userData.n*.6));else{sun.shadow.mapSize.set(1024,1024);sun.shadow.map&&sun.shadow.map.dispose();sun.shadow.map=null;fans.forEach(o=>o.count=Math.ceil(o.userData.n*.4))}}}
  if(!window.SHOT)requestAnimationFrame(frame)}
(async()=>{try{const D=await load();clips=readClips(D.HH,D.get);dress();Z.add(ball,arrow,aim);fx.addFx();H.init();document.documentElement.lang=U.L?'ru':'en';size();home();for(const k in V){V[k].G.visible=true}R.compile(S,C);frame(16);$('#load').remove();
  window.G={act,get m(){return m},get mode(){return mode},inp,V,go(n,d=1/60,quiet=0){for(let i=0;i<n;i++){window.NODRAW=quiet||i<n-1;frame(last+d*1000)}},cam,STAT,lineup(a=PI/2+.35){const K=Object.keys(V);K.forEach((k,i)=>{const h=V[k];h.G.visible=true;h.rg.visible=false;h.key='';h.bt=9;draw(h,'Stand',0,{x:0,y:4-1.6*i,a,dt:9})});ball.visible=false;C.position.copy(W(-9,0,5.2));C.fov=30;C.updateProjectionMatrix();C.lookAt(W(0,0,1.5));R.render(S,C)}};window.READY=1;if(!window.SHOT)requestAnimationFrame(x=>{last=x;frame(x)})}catch(e){console.error(e);const q=$('#load');if(q)q.innerHTML='<p>This phone could not open the 3D match.<br>Телефон не смог открыть 3D-матч.</p><p style="font-size:13px">'+e.message+'</p>'}})();
