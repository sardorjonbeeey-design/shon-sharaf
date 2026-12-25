// The playable match: draws sim.js with the stadium and heroes of stage.js, reads the thumbs, plays the sounds.
import {glow,ghost,T,PI,still,R,S,C,Z,tick,SKY,sun,led,led2,fans,HERO,qa,va,cl,sm,mixA,clip,T1,T2,BR,ball,load} from '../models/arena/stage.js';
import {Match,readClips,F} from './sim.js';import {sfx} from './sfx.js';import * as fx from './fx.js';import * as H from './hud.js';
const {U,t,NAME,POW}=H,$=q=>document.querySelector(q),W=(x,y,z)=>new T.Vector3(x,z,-y),hy=Math.hypot;
let clips,m=null,mode='home',level=1,paused=false,dpr=Math.min(devicePixelRatio||1,2);R.setPixelRatio(dpr);
const inp={x:0,y:0,flick:null,tap:false,power:0};
// night: cool light from above, so the heroes and their powers are the brightest things on the screen
sun.color.set(0xdfe9ff);sun.intensity=1.45;R.toneMappingExposure=.98;S.traverse(o=>{if(o.isHemisphereLight){o.color.set(0x9db6ff);o.groundColor.set(0x16285e);o.intensity=.78}});
const EL={ice:0x3fb4ff,fire:0xff6a10,tree:0x58d040,lightning:0xffd21e,shadow:0x8a3cff,stone:0xffa53a};
// ---------------------------------------------------------------- heroes on their skeletons
const ringG=r=>new T.RingGeometry(r,r+.11,40),V={};
function dress(){for(const k in HERO){const h=HERO[k],big=k==='stone';h.red.value=['lightning','shadow','stone'].includes(k)?1:0;h.rg.geometry.dispose();h.rg.geometry=ringG(big?1.0:.66);h.from=h.B.map(()=>new T.Quaternion());h.cur=h.B.map(()=>new T.Quaternion());h.fo=[0,0,0];h.off=[0,0,0];h.key='';h.bt=1;h.bd=.2;h.clock=Math.random()*3;h.gl=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:glow,color:EL[k],blending:T.AdditiveBlending,transparent:true,depthWrite:false,opacity:.55}));h.gl.position.z=.04;h.gl.renderOrder=1;Z.add(h.gl);if(big){const q=h.B[h.ix.head];q.scale.setScalar(1.32);q.position.z+=.20;q.position.y-=.10}V[k]=h}}
function draw(h,name,time,o={}){ // time in seconds of the move; o.amp mixes with standing, o.xy uses the body's own travel
  if(h.key!==name){for(let i=0;i<h.n;i++)h.from[i].copy(h.cur[i]);h.fo=o.jump?[0,0,h.off[2]]:[...h.off];h.key=name;h.bt=0;h.bd=o.blend||.16}
  const p=clip(h,name,time,T1);let q=[0,0,p[2]];if(o.amp!=null&&o.amp<1){const s=clip(h,'Stand',h.clock,T2);for(let i=0;i<h.n;i++)T1[i].copy(T2[i].slerp(T1[i],o.amp));q[2]=s[2]+(p[2]-s[2])*o.amp}
  if(o.xy){const c=Math.cos(o.a),s=Math.sin(o.a),x=p[0]-o.xy[0],y=p[1]-o.xy[1];q[0]=x*c-y*s;q[1]=x*s+y*c}
  h.bt+=o.dt;const k=sm(0,1,h.bt/h.bd);for(let i=0;i<h.n;i++){if(k<1)T1[i].slerp(h.from[i],1-k);h.cur[i].copy(T1[i]);h.B[i].quaternion.copy(T1[i])}for(let i=0;i<3;i++)h.off[i]=h.fo[i]+(q[i]-h.fo[i])*k;
  h.G.position.set(o.x+h.off[0],o.y+h.off[1],h.off[2]+.02);h.G.rotation.z=o.a;h.G.visible=true;h.gl.visible=true;h.gl.position.x=o.x;h.gl.position.y=o.y;h.gl.scale.setScalar((h.k==='stone'?6.4:4.6)*(1+.06*Math.sin(tick.value*5+o.x)))}
function hero(p,dt){const h=V[p.k];if(p.st==='sink'){h.G.visible=h.rg.visible=h.gl.visible=false;h.key='';const g=p.tgt,k=Math.min(1,p.t/.95);hole.visible=true;hole.position.set(p.x+(g.x-p.x)*sm(0,.55,k),p.y+(g.y-p.y)*sm(0,.55,k),.055);hole.scale.setScalar(.8+.5*k+.08*Math.sin(tick.value*22));hole.rotation.z=tick.value*3;if(Math.random()<dt*26)fx.smoke(hole.position.x,hole.position.y);h.last='';return}
  const b=m.b,o={x:p.x,y:p.y,a:p.a,dt};h.clock+=dt;const v=p.v||0,mv=h.mv;let n='Stand',s=h.clock;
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
  const me=p===m.act&&m.phase!=='end',R0=h.rg;R0.visible=true;R0.position.set(p.x+(p.st==='dive'?h.off[0]:0),p.y+(p.st==='dive'?h.off[1]:0),.05);R0.material.color.set(p.team?0xff3b4e:me?0xffd21e:0x4fb4ff);R0.material.opacity=me?1:.55;R0.scale.setScalar(me?1.12+.04*Math.sin(tick.value*7):1);R0.renderOrder=2;
  if((p.v||0)>3&&p.st==='free'&&Math.random()<dt*(p.k==='fire'||p.k==='shadow'?14:8))fx.step1(p.k,p.x-Math.sin(p.a)*.4,p.y+Math.cos(p.a)*.4)}
const hole=new T.Group();{const a=new T.Mesh(new T.CircleGeometry(1,32),new T.MeshBasicMaterial({color:0x0a0220,transparent:true,opacity:.86,depthWrite:false})),c=new T.Mesh(new T.RingGeometry(.92,1.12,5,1),new T.MeshBasicMaterial({color:0xa04bff,blending:T.AdditiveBlending,transparent:true,depthWrite:false,side:T.DoubleSide})),e=c.clone();e.rotation.z=.6;a.renderOrder=2;c.renderOrder=e.renderOrder=3;hole.add(a,c,e);hole.visible=false}
const arrow=new T.Mesh(new T.ConeGeometry(.17,.30,4).rotateX(-PI/2),new T.MeshBasicMaterial({color:0xffd21e})),aim=new T.Mesh(new T.RingGeometry(.20,.29,28).rotateY(-PI/2),new T.MeshBasicMaterial({color:0xffd21e,transparent:true,opacity:.95,side:T.DoubleSide,depthTest:false}));aim.renderOrder=8;
// ---------------------------------------------------------------- camera: behind our heroes, always looking at the rival goal
const cam={p:new T.Vector3(),t:new T.Vector3(),on:0,sh:0,back:0};const tall=()=>C.aspect<.8;
function look(p,g,f,dt,k=5){const e=cam.on?1-Math.exp(-dt*k):1;cam.on=1;cam.p.lerp(p,e);cam.t.lerp(g,e);C.position.copy(cam.p);cam.sh=Math.max(0,cam.sh-dt*2.6);if(cam.sh&&!still){const s=cam.sh*cam.sh*.22;C.position.x+=(Math.random()-.5)*s;C.position.y+=(Math.random()-.5)*s}C.lookAt(cam.t);if(Math.abs(C.fov-f)>.05){C.fov+=(f-C.fov)*e;C.updateProjectionMatrix()}}
function follow(dt){const b=m.b,a=m.act,def=(b.own&&b.own.team===1)||(!b.own&&b.last&&b.last.team===1&&!(b.to&&b.to.team===0));cam.back+=((def?1:0)-cam.back)*(1-Math.exp(-dt*2.2));const w=cam.back,T_=tall(),near=cl((-b.x-4)/9)*w,sh=!!b.shot&&b.shot.p.team===0,kb=sh?.45:.60,fx=b.x*kb+a.x*(1-kb)+(sh?0:b.vx*.10),fy=b.y*.62+a.y*.38,D=(T_?9.6:9.4)+1.6*w+1.0*near,Hh=(T_?8.4:5.8)+1.2*w+2.2*near;ghost.value+=((cam.p.x<-14.2&&cam.on?1:0)-ghost.value)*(1-Math.exp(-dt*6));
  const cx=Math.max(-19.0,Math.min(5.0,fx-D)),cy=fy*(T_?.80:.55);look(W(cx,cy,Hh),W(fx+(T_?2.2:2.4)-1.7*w-2.4*near,fy*(T_?.90:.75),.4),T_?60:44,dt,4.6)}
const shot={k:'',t:0};
function scene(name,dt){if(shot.k!==name){shot.k=name;shot.t=0;cam.on=0}shot.t+=dt;return shot.t}
// line-up on the pitch for the first page and the result
function line(list,st,dt,wide){for(const k in V){V[k].G.visible=V[k].rg.visible=V[k].gl.visible=false}hole.visible=false;list.forEach(([k,x,y,a],i)=>{const h=V[k];h.clock+=dt;draw(h,st,h.clock+i*.27,{x,y,a,dt,blend:.3});h.rg.visible=false});ball.visible=st==='Stand';ball.position.set(1.75,-.75,BR);arrow.visible=aim.visible=false;fx.comet(false)}
const LINE=[['ice',3.0,0,-PI/2],['fire',4.5,1.55,-PI/2-.18],['tree',4.9,-1.75,-PI/2+.18]],LOST=[['lightning',3.0,0,-PI/2],['shadow',4.5,1.6,-PI/2-.18],['stone',5.1,-2.0,-PI/2+.18]];
// ---------------------------------------------------------------- what happened -> sound, sparks, words
let sl=1,slT=0;const slo=(k,t)=>{if(slT<=0||k<sl){sl=k;slT=t}};
function events(){const b=m.b;for(const e of m.ev){const p=e.p;switch(e.t){
  case'tick':H.msg('count',e.n,'',900);sfx.play('tick');break;
  case'whistle':sfx.play(e.short?'short':'whistle');if(!e.short)H.msg('word',t('PLAY!','ИГРА!'),'',800);break;
  case'kick':sfx.play('kick',e.v);fx.puff(e.x,e.y);fx.flash(e.x,e.y,.3);if(p.team===0){slo(e.comet?.22:.34,e.comet?.75:.30);fx.burst(p.k,e.x,e.y)}if(e.comet){sfx.play('comet');cam.sh=1.1;fx.flash(e.x,e.y,.4,0xff8a1c)}break;
  case'pass':sfx.play('pass');fx.puff(e.x,e.y);break;case'take':sfx.play('touch');break;case'bounce':if(e.v>2)sfx.play('bounce',e.v);break;
  case'post':sfx.play('post',e.v);sfx.play('ooh');cam.sh=.8;fx.flash(b.x,b.y,b.z);break;case'board':sfx.play('board',e.v);break;
  case'slide':sfx.play('slide');fx.turf(p.x,p.y,Math.sin(p.a)*8,-Math.cos(p.a)*8);break;
  case'steal':sfx.play('steal');fx.flash(b.x,b.y,.3,p.team?0xff3b4e:0x58c6ff);if(p===m.act)buzz(18);break;case'body':sfx.play('body');sfx.play('ooh',.1);break;
  case'blink':sfx.play('steal');fx.burst('lightning',e.x0,e.y0,26);fx.burst('lightning',p.x,p.y,26);cam.sh=.7;H.msg('word',NAME.lightning[U.L]+'!','',700);break;case'sink':sfx.play('slip');fx.burst('shadow',p.x,p.y,18);H.msg('word',t('PASS IT!','ОТДАЙ ПАС!'),'',900);buzz(30);break;case'rise':fx.burst('shadow',p.x,p.y,26);sfx.play(e.hit?'steal':'slide');hole.visible=false;break;case'armed':H.msg('band',POW.fire[U.L],t('Your next shot burns','Следующий удар горит'),1500);sfx.play('ice');fx.burst('fire',p.x,p.y,30);buzz(40);break;
  case'save':slo(.38,.32);if(e.catch&&!e.v)sfx.play('catch');sfx.play('save');fx.flash(b.x,b.y,b.z);if(p.team===1||m.phase==='play')H.msg('word',t('SAVE!','СЕЙВ!'),'',850);break;
  case'ice':slo(.35,.45);sfx.play('ice');fx.castIce(p.x,p.y);cam.sh=1.2;buzz(40);H.msg('band',POW.ice[U.L],POW.ice[2+U.L],1700);break;
  case'comet':buzz(40);break;case'slip':sfx.play('slip');fx.frost(p.x,p.y,.2,8);break;case'burn':sfx.play('save');fx.flash(b.x,b.y,b.z,0xff7a1c);break;
  case'nopower':sfx.play('no');break;
  case'out':sfx.play('short');H.msg('word',t('OUT','АУТ'),'',900);break;case'tock':sfx.play('tock');break;case'golden':sfx.play('whistle');H.msg('band',t('Golden goal','Золотой гол'),t('The next goal wins','Следующий гол решает всё'),2400);break;
  case'goal':{const us=e.team===0,s=Math.sign(b.x);sfx.play(us?'goal':'groan');cam.sh=1;buzz(us?[40,60,80]:30);fx.flash(b.x,b.y,b.z,0xffd21e);if(us)setTimeout(()=>mode==='match'&&fx.confetti(p.x-1,p.y,2.4),1150);H.msg(us?'goal':'lost',us?t('GOAL!','ГОЛ!'):t('THEY SCORED','ГОЛ В НАШИ'),(e.own?t('Own goal','Автогол'):NAME[p.k][U.L])+', '+m.score[0]+' : '+m.score[1],3300);break}
  case'end':sfx.play('end');H.msg('word',t('FULL TIME','КОНЕЦ'),'',1700);break}}m.ev.length=0}
const buzz=v=>{try{navigator.vibrate&&navigator.vibrate(v)}catch(e){}};
// ---------------------------------------------------------------- one frame of the match
let lb=null,dribble=0;
function play(dt){if(slT>0){slT-=dt;dt*=sl;if(slT<=0)sl=1}if(!run&&coast>0){coast-=dt;if(coast<=0)inp.x=inp.y=0}const n=Math.max(1,Math.ceil(dt*60-.01));for(let i=0;i<n;i++)m.step(dt/n,inp);events();const b=m.b;
  if(m.phase==='goal'){const s=m.scorer;for(const p of m.p)if(p.st==='joy')p.a=mixA(p.a,-PI/2,1-Math.exp(-dt*5))}
  for(const p of m.p)hero(p,dt);
  ball.visible=true;ball.position.set(b.x,b.y,b.z);ball.scale.setScalar(1);if(lb&&!b.held){const dx=b.x-lb[0],dy=b.y-lb[1],L=hy(dx,dy);if(L>1e-4&&L<1.5){va.set(-dy/L,dx/L,0);qa.setFromAxisAngle(va,L/BR);ball.quaternion.premultiply(qa)}}lb=[b.x,b.y];
  const v=hy(b.vx,b.vy);if(b.comet)for(let i=0;i<3;i++)fx.flame(b.x-b.vx*dt*i/3,b.y-b.vy*dt*i/3,b.z,1.2);else if(b.shot&&v>9)for(let i=0;i<3;i++)fx.trail(b.x-b.vx*dt*i/3,b.y-b.vy*dt*i/3,b.z);if(m.armed>0&&b.own&&b.own.team===0)fx.flame(b.x,b.y,b.z,.7);const hot=m.p.some(f=>f.st==='shot'&&f.kick.comet&&!f.done);if(hot)fx.flame(b.x,b.y,b.z,1);fx.comet(!!b.comet||hot||(m.armed>0&&b.own&&b.own.team===0));if(m.ice>0&&Math.random()<dt*20)fx.frost(b.x,b.y,.1,1);
  const a=m.act,on=m.phase!=='end'&&m.phase!=='goal';arrow.visible=on;arrow.position.set(a.x,a.y,2.62+.06*Math.sin(tick.value*5));arrow.rotation.z=tick.value*2.4;
  {const q=m.p.find(f=>f.team===0&&f.st==='shot'&&f.kick),k=q&&(!q.done||b.shot)?q.kick:null;aim.visible=!!k;if(k){aim.position.set(F.gx-.05,k.ty,k.comet?.9:.34+1.75*Math.min(k.ch,1));aim.scale.setScalar(1+.25*Math.sin(tick.value*16));aim.material.color.set(k.comet?0xff7a1c:0xffd21e)}}
  sfx.crowd(cl((Math.abs(b.x)-5)/8)+(m.phase==='goal'?1:0));
  if(m.phase==='goal'&&m.pt<3.25){const s=scene('goal'+m.score.join(),dt),p=m.goalTeam===0?m.scorer:m.p[0];if(m.goalTeam)p.a=mixA(p.a,-PI/2,1-Math.exp(-dt*4));const d=(tall()?5.0:4.2)-.35*s,q=p.y>0?-1:1;look(W(p.x-d,p.y+q*(1.0-.5*s),1.7),W(p.x,p.y,tall()?1.05:1.2),tall()?52:40,dt,6)}
  else if(m.phase==='count'){const s=scene('count',dt);cam.on=s>dt?1:0;if(!cam.on){cam.p.copy(W(-13,-5.5,9.5));cam.t.copy(W(2,0,1));cam.on=1}follow(dt*.55)}
  else{if(shot.k.startsWith('goal'))cam.on=0;shot.k='play';follow(dt)}
  H.show(m,!!run);far();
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
let run=null,coast=0;const fing=new Map(),key={},keys={ArrowUp:'u',KeyW:'u',ArrowDown:'d',KeyS:'d',ArrowLeft:'l',KeyA:'l',ArrowRight:'r',KeyD:'r'};
function reset(){for(const k in key)delete key[k];run=null;fing.clear();coast=0;sl=1;slT=0;Object.assign(inp,{x:0,y:0,flick:null,tap:false,power:0})}
const live=()=>mode==='match'&&!paused;
// one thumb: drag = run, quick swipe = shot, pass or tackle, tap = other hero. A second finger may swipe while the first one runs.
const sw=document.createElement('canvas'),sx=sw.getContext('2d');sw.id='sw';document.body.append(sw);let trail=[];
addEventListener('pointerdown',e=>{if(!live())return;const c=e.target.closest('.pc');if(c){e.preventDefault();sfx.start();inp.power=c.dataset.k==='ice'?1:2;H.done('power');return}if(e.target.closest('button'))return;sfx.start();const f={id:e.pointerId,t:e.timeStamp,x0:e.clientX,y0:e.clientY,x:e.clientX,y:e.clientY,p:[[e.clientX,e.clientY,e.timeStamp]],d:0};fing.set(e.pointerId,f);if(!run)run=f},{passive:false});
addEventListener('pointermove',e=>{const f=fing.get(e.pointerId);if(!f)return;const l=f.p[f.p.length-1],X=e.clientX,Y=e.clientY;f.d+=hy(X-l[0],Y-l[1]);f.p.push([X,Y,e.timeStamp]);if(f.p.length>60)f.p.shift();if(f!==run)return;let dx=X-f.x,dy=Y-f.y,L=hy(dx,dy);const M=40;if(L>M*1.35){f.x+=dx*(1-M*1.35/L);f.y+=dy*(1-M*1.35/L);dx=X-f.x;dy=Y-f.y;L=hy(dx,dy)}if(L>9){const q=Math.min(1,.45+L/M*.6);inp.x=-dy/L*q;inp.y=-dx/L*q;coast=9;if(e.timeStamp-f.t>500)H.done('run')}});
const up=e=>{const f=fing.get(e.pointerId);if(!f)return;fing.delete(e.pointerId);if(f===run){run=null;coast=.22}if(e.type==='pointercancel'||!live())return;f.p.push([e.clientX,e.clientY,e.timeStamp]);const T1_=e.timeStamp,dur=T1_-f.t;let a=f.p;if(dur>280)a=a.filter(q=>T1_-q[2]<=130);if(a.length<2)return;const s=a[0],z=a[a.length-1],dx=z[0]-s[0],dy=z[1]-s[1],L=hy(dx,dy),ms=Math.max(16,z[2]-s[2]);
  if(dur<240&&f.d<12){inp.tap=true;return}if(!(dur<=280?L>28&&L/ms>.2:L>52))return;
  let big=0;for(const q of a){const v=((q[0]-s[0])*dy-(q[1]-s[1])*dx)/L;if(Math.abs(v)>Math.abs(big))big=v}
  // big > 0: the finger bowed to its right, so the ball starts right and comes back to the left
  inp.flick={x:-dy,y:-dx,pow:cl((L/ms-.45)/1.9),bend:Math.abs(big)/L<.05?0:cl(-big/L*5,-1,1)*Math.sign(-dy||1)};if(f!==run&&dur<=280&&!run)coast=0;inp.x*=.3;inp.y*=.3;const own=m.b.own&&m.b.own.team===0;H.done(own?(dy<0&&m.act.x>-3?'shot':'pass'):'tackle');trail=a.map(q=>[q[0],q[1]]);trail.t=1;trail.c=own?'#FFD21E':'#FF5A6A'};
addEventListener('pointerup',up);addEventListener('pointercancel',up);addEventListener('contextmenu',e=>e.preventDefault());addEventListener('touchmove',e=>{if(live())e.preventDefault()},{passive:false});
let dirty=false;function swipe(dt){if(!trail.length&&!dirty)return;sx.setTransform(1,0,0,1,0,0);sx.clearRect(0,0,sw.width,sw.height);dirty=false;if(!trail.length)return;trail.t-=dt*2.6;if(trail.t<=0){trail=[];return}dirty=true;const k=sw.width/innerWidth;sx.setTransform(k,0,0,k,0,0);sx.lineCap=sx.lineJoin='round';for(const[w,c,o]of[[16,trail.c,.35],[7,trail.c,.9],[3,'#fff',1]]){sx.globalAlpha=o*trail.t;sx.strokeStyle=c;sx.lineWidth=w;sx.beginPath();trail.forEach((q,i)=>i?sx.lineTo(q[0],q[1]):sx.moveTo(q[0],q[1]));sx.stroke()}sx.globalAlpha=1}
function kb(e,d){if(e.code==='Escape'&&d&&mode==='match'){paused?act('resume'):pause();return}if(!live())return;if(e.repeat){e.preventDefault();return}const k=keys[e.code];if(k){key[k]=d;const x=(key.u?1:0)-(key.d?1:0),y=(key.l?1:0)-(key.r?1:0),L=hy(x,y)||1;inp.x=x/L;inp.y=y/L}else if(e.code==='KeyJ'){if(d){const a=m.act,k=m.keeper(1),Y=Math.abs(inp.y)>.3?Math.sign(inp.y)*2:(k.y>0?-1:1)*1.9;inp.flick=m.b.own===a||m.b.to===a?{x:F.gx-a.x,y:Y-a.y,pow:.6,bend:0}:{x:m.b.x-a.x,y:m.b.y-a.y,pow:.5}}}else if(e.code==='KeyK'){if(d){const a=m.act,q=m.p.find(q=>q.team===0&&!q.gk&&q!==a);if(m.b.own===a||m.b.to===a)inp.flick={x:q.x-a.x,y:q.y-a.y,pow:.5,bend:0};else inp.tap=true}}else if(e.code==='Digit1'||e.code==='Space'){if(d)inp.power=1}else if(e.code==='Digit2'){if(d)inp.power=2}else return;e.preventDefault()}
addEventListener('keydown',e=>kb(e,true));addEventListener('keyup',e=>kb(e,false));addEventListener('blur',()=>live()&&reset());
// ---------------------------------------------------------------- loop
function size(){sw.width=innerWidth*Math.min(2,devicePixelRatio||1);sw.height=innerHeight*Math.min(2,devicePixelRatio||1);R.setSize(innerWidth,innerHeight);C.aspect=innerWidth/innerHeight;C.updateProjectionMatrix();fx.scale.value=innerHeight*dpr/2/Math.tan(C.fov*PI/360)}addEventListener('resize',size);
let last=0,slow=0,fr=0,sum=0;window.STAT={};
function frame(ms){const dt=Math.min(.05,Math.max(.001,(ms-last)/1000));last=ms;if(!paused)tick.value+=dt;if(!still){led.offset.x=-tick.value*.006;led2.offset.x=tick.value*.008}
  if(mode==='match'){if(!paused)play(dt)}
  else if(mode==='result'){const s=scene('res',dt),w=m.win,L=w===1?LINE:LINE;line(L,w===0?'Celebrate':w===1?'Sad':'Stand',dt);if(w!==0)ball.visible=false;look(W(-3.6+.0*s,Math.sin(s*.25)*.5,1.9),W(3.6,-.05,tall()?.35:.6),tall()?58:40,dt,3)}
  else{const s=scene('home',dt);line(LINE,'Stand',dt);look(W(-3.7,Math.sin(s*.22)*.7,1.75),W(3.6,-.05,tall()?.55:.7),tall()?58:40,dt,3);if(mode==='versus'){vsT-=dt;if(vsT<=0)fade(kickoff),mode='wait'}}
  if(!paused)swipe(dt);if(!paused)fx.step(dt,m&&mode==='match'?m.ice:0,slT>0&&mode==='match'?sl:1);SKY.position.copy(C.position);fx.scale.value=innerHeight*dpr/2/Math.tan(C.fov*PI/360);if(!window.NODRAW)R.render(S,C);
  sum+=dt;if(++fr===45){const f=sum/45;STAT.fps=1/f;fr=sum=0;if(!window.SHOT&&!document.hidden&&f>1/33&&slow<5){slow++;if(slow<3){dpr=Math.max(.9,dpr*.78);R.setPixelRatio(dpr);size()}else if(slow===3)fans.forEach(o=>o.count=Math.ceil(o.userData.n*.6));else{sun.shadow.mapSize.set(1024,1024);sun.shadow.map&&sun.shadow.map.dispose();sun.shadow.map=null;fans.forEach(o=>o.count=Math.ceil(o.userData.n*.4))}}}
  if(!window.SHOT)requestAnimationFrame(frame)}
(async()=>{try{const D=await load();clips=readClips(D.HH,D.get);dress();Z.add(ball,arrow,aim,hole);fx.addFx();H.init();document.documentElement.lang=U.L?'ru':'en';size();home();for(const k in V){V[k].G.visible=true}R.compile(S,C);frame(16);$('#load').remove();
  window.G={act,get m(){return m},get mode(){return mode},inp,V,go(n,d=1/60,quiet=0){for(let i=0;i<n;i++){window.NODRAW=quiet||i<n-1;frame(last+d*1000)}},cam,STAT,lineup(a=PI/2+.35){const K=Object.keys(V);K.forEach((k,i)=>{const h=V[k];h.G.visible=true;h.rg.visible=false;h.key='';h.bt=9;draw(h,'Stand',0,{x:0,y:4-1.6*i,a,dt:9})});ball.visible=false;C.position.copy(W(-9,0,5.2));C.fov=30;C.updateProjectionMatrix();C.lookAt(W(0,0,1.5));R.render(S,C)}};window.READY=1;if(!window.SHOT)requestAnimationFrame(x=>{last=x;frame(x)})}catch(e){console.error(e);const q=$('#load');if(q)q.innerHTML='<p>This phone could not open the 3D match.<br>Телефон не смог открыть 3D-матч.</p><p style="font-size:13px">'+e.message+'</p>'}})();
