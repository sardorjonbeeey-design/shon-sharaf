// The playable match: draws sim.js with the stadium and heroes of stage.js, reads the thumbs, plays the sounds.
import {MAKE,glow,ghost,T,PI,still,R,S,C,Z,tick,SKY,sun,led,led2,fans,HERO,qa,va,cl,sm,mixA,clip,T1,T2,BR,ball,load} from '../models/arena/stage.js';
import {Match,readClips,F} from './sim.js';import {sfx} from './sfx.js';import * as fx from './fx.js';import * as H from './hud.js';
const {U,t,NAME,POW,VP}=H,side=()=>VP.wide&&U.view===0,$=q=>document.querySelector(q),W=(x,y,z)=>new T.Vector3(x,z,-y),hy=Math.hypot;
let clips,m=null,mode='home',level=1,paused=false,dpr=Math.min(devicePixelRatio||1,2);R.setPixelRatio(dpr);
const inp={x:0,y:0,sprint:false,shoot:false,pass:false,tackle:false,flick:null,tap:false,power:0};
// night: cool light from above, so the heroes and their powers are the brightest things on the screen
sun.color.set(0xdfe9ff);sun.intensity=1.45;R.toneMappingExposure=.98;S.traverse(o=>{if(o.isHemisphereLight){o.color.set(0x9db6ff);o.groundColor.set(0x16285e);o.intensity=.78}});
const EL={ice:0x3fb4ff,fire:0xff6a10,tree:0x58d040,lightning:0xffd21e,shadow:0x8a3cff,stone:0xffa53a,sand:0xffc04a,iron:0xaebcd6,water:0x22a8ff,wind:0x8ff5e0};
// ---------------------------------------------------------------- heroes on their skeletons
let OT=null;const ringG=r=>new T.RingGeometry(r,r+.11,40),V={};
const body=k=>V[k]||(MAKE[k](),V[k]=wear(HERO[k]));function dress(){for(const k of U.team)body(k)}
function wear(h){const k=h.k,big=k==='stone';h.red.value=['lightning','shadow','iron','stone'].includes(k)?1:0;h.rg.geometry.dispose();h.rg.geometry=ringG(big?.84:.56);h.from=h.B.map(()=>new T.Quaternion());h.cur=h.B.map(()=>new T.Quaternion());h.fo=[0,0,0];h.off=[0,0,0];h.key='';h.bt=1;h.bd=.2;h.clock=Math.random()*3;h.gl=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:glow,color:EL[k],blending:T.AdditiveBlending,transparent:true,depthWrite:false,opacity:.55}));h.gl.position.z=.04;h.gl.renderOrder=1;Z.add(h.gl);return h}
// every player gets his own body: the first one is the hero himself, a second one of the same hero is a twin in the colour of his team
let teams;const fit=m=>{const n={};for(const k in V)V[k].G.visible=V[k].rg.visible=V[k].gl.visible=false;for(const p of m.p){n[p.k]=(n[p.k]||0)+1;p.v_=p.k+(n[p.k]>1?n[p.k]:'');body(p.k);const h=V[p.v_]||(V[p.v_]=wear(HERO[p.k].twin()));h.red.value=p.team}for(const k in V)if(!n[V[k].k]&&!U.team.includes(k))V[k].free()};
// bodies of the next match are built while the VS picture is on the screen, one at a time
let wait=[];const painted=()=>wait.every(k=>V[k]&&V[k].painted());
function ready(T){const L=[...new Set(T.flat())].filter(k=>!V[k]);wait=T.flat();const go=()=>{if(L.length){const h=body(L.shift());h.G.visible=true;h.gl.visible=h.rg.visible=false;R.compile(S,C);h.G.visible=false;setTimeout(go,30)}};setTimeout(go,window.SHOT?0:450)}
// the rivals: Thunder's team first, then a new mix every match; Stone or Tree in goal; never one hero twice in a team
let how='';let foes=['lightning','shadow','iron','stone'],games=0;function rivals(){if(!games++)return;const L=['ice','fire','sand','lightning','shadow','iron','water','wind'].sort(()=>Math.random()-.5).slice(0,3);foes=[...L,Math.random()<.5?'stone':'tree'];how=['','press','block'].filter(x=>x!==how||!x&&games<3)[Math.random()*2|0]}
const sides=()=>teams||[U.team,foes];
function draw(h,name,time,o={}){ // time in seconds of the move; o.amp mixes with standing, o.xy uses the body's own travel
  if(h.key!==name){for(let i=0;i<h.n;i++)h.from[i].copy(h.cur[i]);h.fo=o.jump?[0,0,h.off[2]]:[...h.off];h.key=name;h.bt=0;h.bd=o.blend||.16}
  const p=clip(h,name,time,T1);let q=[0,0,p[2]];if(o.amp!=null&&o.amp<1){const s=clip(h,'Stand',h.clock,T2);for(let i=0;i<h.n;i++)T1[i].copy(T2[i].slerp(T1[i],o.amp));q[2]=s[2]+(p[2]-s[2])*o.amp}
  if(o.xy){const c=Math.cos(o.a),s=Math.sin(o.a),x=p[0]-o.xy[0],y=p[1]-o.xy[1];q[0]=x*c-y*s;q[1]=x*s+y*c}
  h.bt+=o.dt;const k=sm(0,1,h.bt/h.bd);for(let i=0;i<h.n;i++){if(k<1)T1[i].slerp(h.from[i],1-k);h.cur[i].copy(T1[i]);h.B[i].quaternion.copy(T1[i])}for(let i=0;i<3;i++)h.off[i]=h.fo[i]+(q[i]-h.fo[i])*k;
  h.G.position.set(o.x+h.off[0],o.y+h.off[1],h.off[2]+.02);h.G.rotation.set(h.lx||0,h.ly||0,o.a,'ZXY');h.G.visible=true;h.gl.visible=true;h.gl.position.x=o.x;h.gl.position.y=o.y;h.gl.scale.setScalar((h.k==='stone'?5.4:3.9)*(1+.06*Math.sin(tick.value*5+o.x)))}
// weight: he leans into a turn, forward when he starts, back when he stops; a lost ball makes him stumble. Only heroes with the new moves (Stop, Stumble)
const LEAN={fire:1.2,lightning:1.25,shadow:1.4,sand:1.1,iron:.5,tree:.6,stone:.5};
function feel(p,h,dt,v){if(!h.mv.Stop||!dt)return;const LN=LEAN[p.k]||1;const s=Math.sin(p.a),c=Math.cos(p.a),e=1-Math.exp(-dt*14);h.ax=(h.ax||0)+((p.vx-(h.vx??p.vx))/dt-(h.ax||0))*e;h.ay=(h.ay||0)+((p.vy-(h.vy??p.vy))/dt-(h.ay||0))*e;h.vx=p.vx;h.vy=p.vy;
  const f=h.ax*s-h.ay*c,l=h.ax*c+h.ay*s,run=p.st==='free'&&h.stu<=0,e2=1-Math.exp(-dt*11);h.lx=(h.lx||0)+((run?cl(f*.012,-.20,.24)*LN:0)-(h.lx||0))*e2;h.ly=(h.ly||0)+((run?cl(l*.017,-.30,.30)*Math.min(1.35,LN*1.2)*Math.min(1,v/3):0)-(h.ly||0))*e2;
  if(p.gk)return;h.brk=Math.max(0,(h.brk||0)-dt);h.stu=Math.max(0,(h.stu||0)-dt);h.top=Math.max((h.top||0)-dt*9,v);
  if(run&&h.top>4&&v<2.4&&f<-6&&h.brk<=0){h.brk=.6;h.top=0;fx.turf(p.x+s*.4,p.y-c*.4,s*5,-c*5)}if(h.brk>0&&(v>3.2||p.st!=='free'))h.brk=0;
  if(p.slow>.45&&p.st==='free'&&!h.sl)h.stu=.75;h.sl=p.slow>0;if(p.st!=='free'&&p.st!=='cast')h.stu=0}
function hero(p,dt){const h=V[p.v_];if(p.st==='sink'){h.G.visible=h.rg.visible=h.gl.visible=false;h.key='';const g=p.tgt,k=Math.min(1,p.t/.95);hole.visible=true;hole.position.set(p.x+(g.x-p.x)*sm(0,.55,k),p.y+(g.y-p.y)*sm(0,.55,k),.055);hole.scale.setScalar(.8+.5*k+.08*Math.sin(tick.value*22));hole.rotation.z=tick.value*3;if(Math.random()<dt*26)fx.smoke(hole.position.x,hole.position.y);h.last='';return}
  const b=m.b,o={x:p.x,y:p.y,a:p.a,dt};h.clock+=dt;const v=p.v||0,mv=h.mv;feel(p,h,dt,v);let n='Stand',s=h.clock;
  if(p.st==='shot'||p.st==='pass'){n=p.st==='shot'?'Shot':'Pass';s=p.t+p.from;o.xy=mv[n].p[mv[n].hit];o.blend=.10;if(n==='Shot'&&mv.Stop&&p.t<p.at){const u=p.t/p.at;s=mv[n].hit/30-.46*(1-u)*(1+.25*u);o.blend=.08}}
  else if(p.st==='dive'){n=p.dive.m;s=(p.dive.f+p.t*p.dive.rate*30)/30;if(p.t*p.dive.rate>1)s=Math.min(s,2.5);o.xy=[0,0];o.blend=.07}
  else if(p.st==='tackle'){n='Tackle';s=p.t+.03;o.blend=.09}
  else if(p.st==='fall'){n='Fall';s=p.t;o.blend=.10}
  else if(p.st==='joy'){n='Celebrate';s=h.clock}else if(p.st==='sad'){n='Sad';o.blend=.45}
  else if(p.st==='cast'){n='Celebrate';s=.16+p.t*.9;o.blend=.10}
  else if(p.gk&&b.own===p){n='Ready';o.blend=.2}
  else{const f=Math.sin(p.a)*p.vx-Math.cos(p.a)*p.vy,l=Math.cos(p.a)*p.vx+Math.sin(p.a)*p.vy;if(p.gk&&v>.35&&Math.abs(l)>Math.abs(f)*.8&&mv.Side){n='Side';h.sd=(h.sd||0)+dt*Math.sign(l)*Math.min(1.6,v/1.5);s=h.sd}else if(h.stu>0){n='Stumble';s=.75-h.stu;o.blend=.07}else if(h.brk>0){n='Stop';s=.6-h.brk;o.blend=.09}else if(v>.45){n='Run';s=p.ph*mv.Run.p.length/30;o.amp=p.amp}else if(p.gk||(m.phase==='play'&&b.own&&b.own.team!==p.team&&!p.gk))n='Ready'}
  if(h.last==='dive'&&p.st!=='dive')o.jump=1;h.last=p.st;draw(h,n,s,o);
  // ring under the hero
  const me=p===m.act&&m.phase!=='end',R0=h.rg;R0.visible=true;R0.position.set(p.x+(p.st==='dive'?h.off[0]:0),p.y+(p.st==='dive'?h.off[1]:0),.05);const ask=!p.team&&!me&&p.call&&m.b.own===m.act;R0.material.color.set(p.team?0xff3b4e:me?0xffd21e:ask?0xeafff0:0x4fb4ff);R0.material.opacity=me||ask?1:.55;R0.scale.setScalar(me?1.12+.04*Math.sin(tick.value*7):ask?1.3+.16*Math.sin(tick.value*11):1);R0.renderOrder=2;
  if((p.v||0)>3&&p.st==='free'&&Math.random()<dt*(p.k==='fire'||p.k==='shadow'?14:8))fx.step1(p.k,p.x-Math.sin(p.a)*.4,p.y+Math.cos(p.a)*.4)}
const hole=new T.Group();{const a=new T.Mesh(new T.CircleGeometry(1,32),new T.MeshBasicMaterial({color:0x0a0220,transparent:true,opacity:.86,depthWrite:false})),c=new T.Mesh(new T.RingGeometry(.92,1.12,5,1),new T.MeshBasicMaterial({color:0xa04bff,blending:T.AdditiveBlending,transparent:true,depthWrite:false,side:T.DoubleSide})),e=c.clone();e.rotation.z=.6;a.renderOrder=2;c.renderOrder=e.renderOrder=3;hole.add(a,c,e);hole.visible=false}
// where a pass into space or a high ball comes down
const land=new T.Mesh(new T.RingGeometry(.42,.56,36),new T.MeshBasicMaterial({color:0x8fe3ff,transparent:true,opacity:.9,depthWrite:false}));land.renderOrder=3;land.visible=false;
const arrow=new T.Mesh(new T.ConeGeometry(.17,.30,4).rotateX(-PI/2),new T.MeshBasicMaterial({color:0xffd21e})),aim=new T.Mesh(new T.RingGeometry(.20,.29,28).rotateY(-PI/2),new T.MeshBasicMaterial({color:0xffd21e,transparent:true,opacity:.95,side:T.DoubleSide,depthTest:false}));aim.renderOrder=8;
// a free team-mate asks for the ball: green arrow over his head
const ask=[0,1].map(()=>{const a=arrow.clone();a.material=arrow.material.clone();a.material.color.set(0x35ff6e);a.visible=false;return a});
// ---------------------------------------------------------------- camera: behind our heroes, always looking at the rival goal
const cam={p:new T.Vector3(),t:new T.Vector3(),on:0,sh:0,back:0};const tall=()=>C.aspect<.8;
function look(p,g,f,dt,k=5){const e=cam.on?1-Math.exp(-dt*k):1;cam.on=1;cam.p.lerp(p,e);cam.t.lerp(g,e);C.position.copy(cam.p);cam.sh=Math.max(0,cam.sh-dt*2.6);if(cam.sh&&!still){const s=cam.sh*cam.sh*.22;C.position.x+=(Math.random()-.5)*s;C.position.y+=(Math.random()-.5)*s}C.lookAt(cam.t);if(Math.abs(C.fov-f)>.05){C.fov+=(f-C.fov)*e;C.updateProjectionMatrix()}}
function follow(dt){const b=m.b,a=m.act,def=(b.own&&b.own.team===1)||(!b.own&&b.last&&b.last.team===1&&!(b.to&&b.to.team===0));cam.back+=((def?1:0)-cam.back)*(1-Math.exp(-dt*2.2));const w=cam.back,T_=tall(),near=cl((-b.x-4)/9)*w,sh=!!b.shot&&b.shot.p.team===0,kb=sh?.45:.60,fx=b.x*kb+a.x*(1-kb)+(sh?0:b.vx*.10),fy=b.y*.62+a.y*.38,D=(T_?9.9:9.4)+1.6*w+1.0*near,Hh=(T_?9.0:5.8)+1.2*w+2.2*near;if(side()){ghost.value=0;const X=cl(b.x*(sh?.35:.68)+a.x*(sh?.65:.32)+(sh?2.5:b.vx*.12),-8.8,8.8),yy=b.y*.6+a.y*.4;return look(W(X*.96,-15.6+yy*.24,10.8+yy*.10),W(X,yy*.45+.05,.5),32.5,dt,4.4)}ghost.value+=((cam.p.x<-14.2&&cam.on?1:0)-ghost.value)*(1-Math.exp(-dt*6));
  const cx=Math.max(-19.0,Math.min(5.0,fx-D)),cy=fy*(T_?.80:.55);look(W(cx,cy,Hh),W(fx+(T_?.55:2.4)-1.0*w-2.4*near,fy*(T_?.90:.75),.4),T_?60:44,dt,4.6)}
const shot={k:'',t:0};
function scene(name,dt){if(shot.k!==name){shot.k=name;shot.t=0;cam.on=0}shot.t+=dt;return shot.t}
// line-up on the pitch for the first page and the result
function line(list,st,dt,wide){for(const k in V){V[k].G.visible=V[k].rg.visible=V[k].gl.visible=false}hole.visible=false;list.forEach(([k,x,y,a],i)=>{const h=body(k);h.red.value=0;h.clock+=dt;h.lx=h.ly=0;const jump=h.joy>0&&st==='Stand';h.joy=(h.joy||0)-dt;draw(h,jump?'Celebrate':st,jump?.16+(1.5-h.joy)*.9:h.clock+i*.27,{x,y,a,dt,blend:.2});h.G.visible=h.gl.visible=h.painted();h.rg.visible=false});ball.visible=st==='Stand';ball.position.set(1.95,-.63,BR);arrow.visible=aim.visible=land.visible=ask[0].visible=ask[1].visible=false;fx.comet(false)}
const SPOT=[[3.0,.30,-PI/2],[4.1,1.47,-PI/2-.18],[4.1,-.88,-PI/2+.12],[5.2,2.65,-PI/2-.25]],lineOf=()=>U.team.map((k,i)=>[k,...SPOT[i]]);
// ---------------------------------------------------------------- what happened -> sound, sparks, words
let sl=1,slT=0;const slo=(k,t)=>{if(slT<=0||k<sl){sl=k;slT=t}};
function events(){const b=m.b;for(const e of m.ev){const p=e.p;switch(e.t){
  case'tick':H.msg('count',e.n,'',900);sfx.play('tick');break;
  case'whistle':sfx.play(e.short?'short':'whistle');shotAt=-9;if(!e.short)H.msg('word',t('PLAY!','ИГРА!'),'',800);break;
  case'kick':shotAt=m.time;if(!e.comet)sfx.play('kick',cl(.55+e.v/46,.6,1.1),sx(e.x,e.y));fx.puff(e.x,e.y);fx.flash(e.x,e.y,.3);if(p.team===0){slo(e.comet?.22:.34,e.comet?.75:.30);fx.burst(p.k,e.x,e.y)}if(e.comet){sfx.play('comet',1,sx(e.x,e.y));cam.sh=1.1;fx.flash(e.x,e.y,.4,0xff8a1c)}break;
  case'pass':if(!e.p.team&&!e.p.gk){if(OT&&OT.to===e.p&&b.to===OT.p&&m.time-OT.t<2.8)H.msg('word',t('ONE-TWO!','СТЕНКА!'),'',700);OT={p:e.p,to:b.to,t:m.time}}sfx.play(e.kind==='high'?'kick':'pass',e.kind==='high'?.6:1,sx(e.x,e.y));fx.puff(e.x,e.y);break;case'take':sfx.play('touch',1,sx(b.x,b.y));break;case'bounce':if(e.v>2)sfx.play('bounce',cl(e.v/7,.2,1.1),sx(b.x,b.y));break;
  case'rush':sfx.play('slide',.5,sx(e.p.x,e.p.y));break;case'miss':if(e.cut&&e.v===m.act){H.msg('word',t('DODGED!','УШЁЛ!'),'',700);buzz(15);fx.turf(e.v.x,e.v.y,0,0);slo(.55,.22)}break;
  case'post':sfx.play('post',cl(e.v/16,.45,1),sx(b.x,b.y));sfx.after(.10,'ooh',1);cam.sh=.8;fx.flash(b.x,b.y,b.z);break;case'board':sfx.play('board',cl(e.v/15,.15,1),sx(b.x,b.y));break;
  case'slide':sfx.play('slide',1,sx(p.x,p.y));fx.turf(p.x,p.y,Math.sin(p.a)*8,-Math.cos(p.a)*8);break;
  case'steal':sfx.play('steal',1,sx(b.x,b.y));if(p.team===0&&b.x<-7)sfx.after(.25,'clap',.8);fx.flash(b.x,b.y,.3,p.team?0xff3b4e:0x58c6ff);if(p===m.act)buzz(18);break;case'body':sfx.play('body',1,sx(b.x,b.y));break;
  case'blink':sfx.play('blink',1,sx(p.x,p.y));fx.burst('lightning',e.x0,e.y0,26);fx.burst('lightning',p.x,p.y,26);cam.sh=.7;H.msg('word',NAME.lightning[U.L]+'!','',700);break;case'sink':sfx.play('sink',1,sx(p.x,p.y));fx.burst('shadow',p.x,p.y,18);H.msg('word',t('PASS IT!','ОТДАЙ ПАС!'),'',900);buzz(30);break;case'rise':fx.burst('shadow',p.x,p.y,26);sfx.play('rise',e.hit?1:.8,sx(p.x,p.y));hole.visible=false;break;case'armed':sfx.play('armed',1,sx(p.x,p.y));H.msg('band',POW.fire[U.L],t('Your next shot burns','Следующий удар горит'),1500);fx.burst('fire',p.x,p.y,30);buzz(40);break;
  case'save':slo(.38,.32);sfx.play(e.catch?'catch':'save',1,sx(b.x,b.y));if(p.team===0)sfx.after(.3,'clap',1);else sfx.after(.16,'ooh',.85);fx.flash(b.x,b.y,b.z);if(p.team===1||m.phase==='play')H.msg('word',t('SAVE!','СЕЙВ!'),'',850);break;
  case'ice':slo(.35,.45);sfx.play('ice');fx.castIce(p.x,p.y);cam.sh=1.2;buzz(40);H.msg('band',POW.ice[U.L],POW.ice[2+U.L],1700);break;
  case'comet':buzz(40);break;case'slip':sfx.play('slip',.9,sx(p.x,p.y));fx.frost(p.x,p.y,.2,8);break;case'burn':sfx.play('burn',1,sx(b.x,b.y));fx.flash(b.x,b.y,b.z,0xff7a1c);break;
  case'nopower':sfx.play('no');break;case'switch':sfx.play('switch');break;case'iceEnd':sfx.play('iceend',.9);break;
  case'out':sfx.play('short');if(m.time-shotAt<2.2){sfx.play('ooh',1);shotAt=-9}H.msg('word',t('OUT','АУТ'),'',900);break;case'tock':sfx.play('tock');break;case'golden':sfx.play('whistle');H.msg('band',t('Golden goal','Золотой гол'),t('The next goal wins','Следующий гол решает всё'),2400);break;
  case'goal':{const us=e.team===0,s=Math.sign(b.x);sfx.play('net',1,sx(b.x,b.y));sfx.after(.12,us?'goal':'groan',1);shotAt=-9;cam.sh=1;buzz(us?[40,60,80]:30);fx.flash(b.x,b.y,b.z,0xffd21e);if(us)setTimeout(()=>mode==='match'&&fx.confetti(p.x-1,p.y,2.4),1150);H.msg(us?'goal':'lost',us?t('GOAL!','ГОЛ!'):t('THEY SCORED','ГОЛ В НАШИ'),(e.own?t('Own goal','Автогол'):NAME[p.k][U.L])+', '+m.score[0]+' : '+m.score[1],3300);break}
  case'end':sfx.play('end');sfx.after(1.5,'clap',1);H.msg('word',t('FULL TIME','КОНЕЦ'),'',1700);break}}m.ev.length=0}
// where on the screen a sound comes from: left and right
const sx=(x,y=0)=>side()?x:-y*1.7;
// running steps, falls, a power that has just filled up
function feet(){const b=m.b;for(const p of m.p){const h=V[p.v_],v=p.v||0,st=p.st,q=Math.floor((p.ph||0)*2);if(st==='fall'&&h.ss!==st)sfx.play('fall',.9,sx(p.x,p.y));if(st==='dive'&&h.ss!==st)sfx.play('body',.45,sx(p.x,p.y));h.ss=st;if(q!==h.sq){h.sq=q;if(v>1.6&&(st==='free'||st==='joy')){const near=p===m.act?1:cl(1.05-hy(p.x-b.x,p.y-b.y)/9,0,.6),big=p.k==='stone';if(near>.08)sfx.play(big?'stepstone':'step',near*cl(v/6.5,.35,1.1),sx(p.x,p.y))}}
  if(p.team===0&&!p.gk&&(p.k==='ice'||p.k==='fire')){const f=p.en>=100;if(f&&h.sf===false&&m.phase!=='end')sfx.play('ready');h.sf=f}}}
let shotAt=-9;
const buzz=v=>{try{navigator.vibrate&&navigator.vibrate(v)}catch(e){}};
// ---------------------------------------------------------------- one frame of the match
let lb=null,dribble=0;
function play(dt){passHold(dt);if(slT>0){slT-=dt;dt*=sl;if(slT<=0)sl=1}const n=Math.max(1,Math.ceil(dt*60-.01));for(let i=0;i<n;i++)m.step(dt/n,inp);events();feet();sfx.slow(slT>0?sl:1);const b=m.b;
  if(m.phase==='goal'){const s=m.scorer;for(const p of m.p)if(p.st==='joy')p.a=mixA(p.a,-PI/2,1-Math.exp(-dt*5))}
  for(const p of m.p)hero(p,dt);
  ball.visible=true;ball.position.set(b.x,b.y,b.z);ball.scale.setScalar(1);if(lb&&!b.held){const dx=b.x-lb[0],dy=b.y-lb[1],L=hy(dx,dy);if(L>1e-4&&L<1.5){va.set(-dy/L,dx/L,0);qa.setFromAxisAngle(va,L/BR);ball.quaternion.premultiply(qa)}}lb=[b.x,b.y];
  const v=hy(b.vx,b.vy);if(b.comet)for(let i=0;i<3;i++)fx.flame(b.x-b.vx*dt*i/3,b.y-b.vy*dt*i/3,b.z,1.2);else if(b.shot&&v>9)for(let i=0;i<3;i++)fx.trail(b.x-b.vx*dt*i/3,b.y-b.vy*dt*i/3,b.z);if(m.armed>0&&b.own&&b.own.team===0)fx.flame(b.x,b.y,b.z,.7);const hot=m.p.some(f=>f.st==='shot'&&f.kick.comet&&!f.done);if(hot)fx.flame(b.x,b.y,b.z,1);fx.comet(!!b.comet||hot||(m.armed>0&&b.own&&b.own.team===0));if(m.ice>0&&Math.random()<dt*20)fx.frost(b.x,b.y,.1,1);
  {const A=m.phase==='play'&&b.own===m.act?m.p.filter(q=>!q.team&&!q.gk&&q!==m.act&&q.call):[];ask.forEach((a,i)=>{const q=A[i];a.visible=!!q;if(q){a.position.set(q.x,q.y,2.6+.16*Math.sin(tick.value*9));a.scale.setScalar(2)}})}
  {const k=b.spot;land.visible=!!k&&!b.own&&m.phase==='play'&&(k.t-=dt)>0;if(land.visible){land.position.set(k.x,k.y,.06);land.scale.setScalar(1+.18*Math.sin(tick.value*12));land.material.color.set(b.last&&b.last.team?0xff6a78:0x8fe3ff)}}
  const a=m.act,on=m.phase!=='end'&&m.phase!=='goal';arrow.visible=on;arrow.position.set(a.x,a.y,2.24+.06*Math.sin(tick.value*5));arrow.rotation.z=tick.value*2.4;
  {const q=m.p.find(f=>f.team===0&&f.st==='shot'&&f.kick),a=m.act,L=hy(inp.x,inp.y),g=m.keeper(1),k=q&&(!q.done||b.shot)?q.kick:on&&b.own===a&&a.charge>.03?{ty:L>.3?cl(inp.y*2.6,-1,1)*(F.gw-.42):(g.y>0?-1:1)*(F.gw-.55),ch:Math.max(0,a.charge-.1),comet:m.armed>0}:null;aim.visible=!!k;if(k){aim.rotation.z=side()?-PI/3.2:0;aim.position.set(F.gx-.05,k.ty,k.comet?.8:.30+1.48*Math.min(k.ch,1));aim.scale.setScalar(1+.25*Math.sin(tick.value*16));aim.material.color.set(k.comet?0xff7a1c:0xffd21e)}}
  sfx.crowd(Math.round(10*(cl((Math.abs(b.x)-4)/8)*.8+(m.golden||m.clock<10?.35:0)+(m.phase==='goal'&&m.goalTeam===0?1:0)))/10);
  if(m.phase==='goal'&&m.pt<3.25){const s=scene('goal'+m.score.join(),dt),p=m.goalTeam===0?m.scorer:m.p[0];if(m.goalTeam)p.a=mixA(p.a,-PI/2,1-Math.exp(-dt*4));const d=(tall()?4.2:3.55)-.3*s,q=p.y>0?-1:1;look(W(p.x-d,p.y+q*(.85-.42*s),1.44),W(p.x,p.y,tall()?.9:1.02),tall()?52:40,dt,6)}
  else if(m.phase==='count'){const s=scene('count',dt);cam.on=s>dt?1:0;if(!cam.on){cam.p.copy(side()?W(-9,-17,5):W(-13,-5.5,9.5));cam.t.copy(W(2,0,1));cam.on=1}follow(dt*.55)}
  else{if(shot.k.startsWith('goal'))cam.on=0;shot.k='play';follow(dt)}
  H.show(m);far();
  if(m.phase==='end'&&m.pt<=0)result()}
function far(){m.p.filter(q=>q.team===0&&!q.gk&&q!==m.act).forEach((q,i)=>far1(q,i))}
function far1(q,i){if(m.phase==='end'||m.phase==='goal')return H.far(i,null);va.copy(W(q.x,q.y,1.2)).project(C);const w=VP.w,h=VP.h,x=(va.x*.5+.5)*w,y=(.5-va.y*.5)*h;if(va.z<1&&x>6&&x<w-6&&y>60&&y<h-30)return H.far(i,null);const bh=va.z>1;H.far(i,[cl(bh?w-x:x,8,w-48),side()?cl(y,70,h*.5):cl(bh?h*.55:y,170,h*.60)],q.k)}
// ---------------------------------------------------------------- pages
function fade(f){$('#fade').classList.add('on');setTimeout(()=>{f();$('#fade').classList.remove('on')},window.SHOT?0:170)}
function home(){mode='home';ghost.value=0;paused=false;m=null;H.hud(false);H.msg('');H.home();shot.k='';cam.on=0;fx.clear();sfx.slow(1);sfx.crowd(0);sfx.music(true)}
function start(){sfx.start();mode='versus';H.hud(false);H.msg('');rivals();H.versus(...sides(),how);sfx.slow(1);sfx.music(false);sfx.play('horn');ready(sides());sfx.crowd(.6);shot.k='';fx.clear();vsT=how?3.4:2.3}
let vsT=0;
function kickoff(){mode='match';paused=false;H.page('');m=new Match(clips,{level:U.level,style:how,teams:sides()});fit(m);lb=null;reset();H.hud(true,m);shot.k='';cam.on=0;cam.back=0;for(const k in V){V[k].key='';V[k].bt=9}}
function result(){mode='result';H.msg('');ghost.value=0;H.hud(false);H.result(m);sfx.slow(1);sfx.crowd(m.win===0?.8:.1);sfx.play(m.win===0?'win':'lose');if(m.win===0)sfx.play('goal',.8);setTimeout(()=>{if(mode==='result'){sfx.crowd(.05);sfx.music(true)}},window.SHOT?0:4200);shot.k='';cam.on=0;fx.clear();if(m.win===0)for(let i=0;i<3;i++)setTimeout(()=>mode==='result'&&fx.confetti(3,(i-1)*1.6,3),i*420)}
function pause(){if(mode!=='match'||paused||!m||m.phase==='end')return;paused=true;reset();H.pause(m,sfx.on);sfx.hush(true)}
function act(a){sfx.start();if(a!=='sound')sfx.play('ui');const[k,v]=a.split(':');if(k==='lang'){U.L=+v;H.save();document.documentElement.lang=U.L?'ru':'en';H.home()}else if(k==='level'){U.level=+v;H.save();H.home()}else if(k==='view'){U.view=+v;H.save();size();cam.on=0;H.home()}else if(k==='play'){mode='team';H.PICK.slot=0;H.PICK.k=null;H.team()}else if(k==='slot'){H.PICK.slot=+v;H.PICK.k=null;H.team()}else if(k==='pick'){const T=U.team,i=T.indexOf(v),s=H.PICK.slot;if(i>=0)H.PICK.slot=i;else{T[s]=v;H.save();body(v).joy=1.5;H.PICK.slot=s}H.PICK.k=null;H.team()}else if(k==='ready'){if(!U.seen)H.how();else start()}else if(k==='go'){U.seen=1;H.save();start()}else if(k==='again')start();else if(k==='home')fade(home);else if(k==='pause')pause();else if(k==='resume'){paused=false;H.page('');sfx.hush(false)}else if(k==='sound'){sfx.set(!sfx.on);U.snd=sfx.on?1:0;H.save();m?H.pause(m,sfx.on):H.home()}}
document.addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(b)act(b.dataset.a)});
document.addEventListener('visibilitychange',()=>{if(document.hidden){pause();sfx.hush(true)}else if(!paused)sfx.hush(false)});
// ---------------------------------------------------------------- thumbs and keys
// without the ball: the big button is PRESS (hold), the small one SWITCH
const ours=()=>{const b=m&&m.b;return!!b&&(b.own?b.own.team:b.to?b.to.team:b.last?b.last.team:0)===0};
// PASS: tap = to feet, hold = into space, slide up = high ball
let ph=null;const passHold=dt=>{const h=$('#hi');if(ph){ph.t+=dt;if(ph.t>.24){inp.pass='space';ph=null}}if(h)h.hidden=!ph||ph.t<.05};
let st=null;const held=new Map(),key={},keys={ArrowUp:'u',KeyW:'u',ArrowDown:'d',KeyS:'d',ArrowLeft:'l',KeyA:'l',ArrowRight:'r',KeyD:'r'};
function reset(){for(const k in key)delete key[k];st=null;held.clear();sl=1;slT=0;ph=null;Object.assign(inp,{x:0,y:0,sprint:false,shoot:false,pass:false,tackle:false,flick:null,tap:false,power:0});if(!$('#hud').hidden&&$('#stk'))H.knob(null,null,0,0)}
const live=()=>mode==='match'&&!paused;
// left thumb: a stick that appears under the finger. Right thumb: shoot or tackle, pass or change hero, and the two powers
const mine=()=>{const b=m.b;return b.own?b.own.team===0:b.to?b.to.team===0:!!(b.last&&b.last.team===0)};
const BT={bs:d=>{if(!d)inp.shoot=false;else if(mine())inp.shoot=true;else inp.tackle=true},ba:(d,Y,x)=>{if(d){if(mine())ph={t:0,y:Y};else if(ours())inp.pass=true;else inp.sprint=true}else{if(ph&&!x)inp.pass='feet';ph=null;inp.sprint=false}},br:d=>{if(d&&!ours())inp.pass=true;else inp.sprint=!!d},p_ice:d=>{if(d)inp.power='ice'},p_fire:d=>{if(d)inp.power='fire'}};
addEventListener('pointerdown',e=>{if(!live())return;const b=e.target.closest('.rb,.pw');if(b){e.preventDefault();sfx.start();held.set(e.pointerId,b.id);b.classList.add('dn');try{b.releasePointerCapture(e.pointerId)}catch(_){}BT[b.id](true,H.at(e)[1]);buzz(8);return}if(e.target.closest('button'))return;const[X,Y]=H.at(e);if(!st&&X<VP.w*(VP.wide?.46:.56)&&Y>VP.h*(VP.wide?.14:.25)){st={id:e.pointerId,x:X,y:Y};H.knob(st.x,st.y,0,0,1)}},{passive:false});
addEventListener('pointermove',e=>{if(ph&&held.get(e.pointerId)==='ba'&&ph.y-H.at(e)[1]>22){inp.pass='high';ph=null;buzz(12)}if(!st||e.pointerId!==st.id)return;const[X,Y]=H.at(e);let dx=X-st.x,dy=Y-st.y,L=hy(dx,dy);const M=38;if(L>M*1.5){st.x+=dx*(1-M*1.5/L);st.y+=dy*(1-M*1.5/L);dx=X-st.x;dy=Y-st.y;L=hy(dx,dy)}const k=L>M?M/L:1,q=L<6?0:Math.min(1,.35+.65*L/M);const ux=q?dx/L*q:0,uy=q?-dy/L*q:0;inp.x=side()?ux:uy;inp.y=side()?uy:-ux;H.knob(st.x,st.y,dx*k,dy*k,1)});
const up=e=>{if(st&&e.pointerId===st.id){st=null;inp.x=inp.y=0;if(!$('#hud').hidden)H.knob(null,null,0,0)}const b=held.get(e.pointerId);if(b){held.delete(e.pointerId);const q=document.getElementById(b);q&&q.classList.remove('dn');BT[b](false,0,e.type==='pointercancel')}};
addEventListener('pointerup',up);addEventListener('pointercancel',up);addEventListener('contextmenu',e=>e.preventDefault());addEventListener('touchmove',e=>{if(live())e.preventDefault()},{passive:false});
function kb(e,d){if(e.code==='Escape'&&d&&mode==='match'){paused?act('resume'):pause();return}if(!live())return;if(e.repeat){e.preventDefault();return}const k=keys[e.code];if(k){key[k]=d;const v=(key.u?1:0)-(key.d?1:0),z=(key.r?1:0)-(key.l?1:0),x=side()?z:v,y=side()?v:-z,L=hy(x,y)||1;inp.x=x/L;inp.y=y/L}else if(e.code==='KeyJ')BT.bs(d);else if(e.code==='KeyK')BT.ba(d,0);else if(e.code==='KeyL'){if(d)inp.pass=mine()?'high':true}else if(e.code==='ShiftLeft'||e.code==='ShiftRight')inp.sprint=d;else if(e.code==='Digit1'||e.code==='Space'){if(d)inp.power='ice'}else if(e.code==='Digit2'){if(d)inp.power='fire'}else return;e.preventDefault()}
addEventListener('keydown',e=>kb(e,true));addEventListener('keyup',e=>kb(e,false));addEventListener('blur',()=>live()&&reset());
// ---------------------------------------------------------------- loop
function size(){H.view();R.setSize(VP.w,VP.h);C.aspect=VP.w/VP.h;C.updateProjectionMatrix();fx.scale.value=VP.h*dpr/2/Math.tan(C.fov*PI/360);if(st)reset();if($('#v'))H.fit()}addEventListener('resize',()=>{const w=VP.wide;size();if(w!==VP.wide&&mode==='home')H.home();if(w!==VP.wide&&mode==='team')H.team()});
let last=0,slow=0,fr=0,sum=0;window.STAT={};
function frame(ms){const dt=Math.min(.05,Math.max(.001,(ms-last)/1000));last=ms;if(!paused)tick.value+=dt;if(!still){led.offset.x=-tick.value*.006;led2.offset.x=tick.value*.008}
  if(mode==='match'){if(!paused)play(dt)}
  else if(mode==='result'){const s=scene('res',dt),w=m.win;line(lineOf(),w===0?'Celebrate':w===1?'Sad':'Stand',dt);if(w!==0)ball.visible=false;look(W(-2.55,Math.sin(s*.25)*.42,1.6),W(3.5,tall()?-.05:-1.30,tall()?.30:.97),tall()?58:40,dt,3)}
  else{const s=scene('home',dt);line(lineOf(),'Stand',dt);if(mode==='team'){const h=V[U.team[H.PICK.slot]];h.rg.visible=true;h.rg.material.color.set(0xffd21e);h.rg.material.opacity=1;h.rg.position.set(SPOT[H.PICK.slot][0],SPOT[H.PICK.slot][1],.05);h.rg.scale.setScalar(1.15)}look(W(-2.63,Math.sin(s*.22)*.59,1.47),W(3.5,tall()?(mode==='team'?.95:-.05):mode==='team'?-1.02:-1.30,tall()?(mode==='team'?-.9:.46):mode==='team'?.62:.97),tall()?(mode==='team'?72:58):mode==='team'?47:40,dt,3);if(mode==='versus'){vsT-=dt;if(vsT<=0&&(window.SHOT||painted()||vsT<-6))fade(kickoff),mode='wait'}}
  if(!paused)fx.step(dt,m&&mode==='match'?m.ice:0,slT>0&&mode==='match'?sl:1);SKY.position.copy(C.position);fx.scale.value=VP.h*dpr/2/Math.tan(C.fov*PI/360);window.CAMHOOK&&window.CAMHOOK(C,W,m);if(!window.NODRAW)R.render(S,C);
  sum+=dt;if(++fr===45){const f=sum/45;STAT.fps=1/f;fr=sum=0;if(!window.SHOT&&!document.hidden&&f>1/33&&slow<5){slow++;if(slow<3){dpr=Math.max(.9,dpr*.78);R.setPixelRatio(dpr);size()}else if(slow===3)fans.forEach(o=>o.count=Math.ceil(o.userData.n*.6));else{sun.shadow.mapSize.set(1024,1024);sun.shadow.map&&sun.shadow.map.dispose();sun.shadow.map=null;fans.forEach(o=>o.count=Math.ceil(o.userData.n*.4))}}}
  if(!window.SHOT)requestAnimationFrame(frame)}
(async()=>{try{const D=await load();clips=readClips(D.HH,D.get);dress();Z.add(ball,arrow,aim,hole,land,...ask);fx.addFx();H.view();H.init();sfx.set(!!U.snd);document.documentElement.lang=U.L?'ru':'en';size();home();for(const k in V){V[k].G.visible=true}R.compile(S,C);for(let i=0;i<200&&!U.team.every(k=>V[k].painted());i++)await new Promise(r=>setTimeout(r,20));frame(16);$('#load').remove();
  window.G={set how(v){how=v},act,sfx,set teams(v){teams=v},get m(){return m},get mode(){return mode},inp,V,go(n,d=1/60,quiet=0){for(let i=0;i<n;i++){window.NODRAW=quiet||i<n-1;frame(last+d*1000)}},cam,STAT,lineup(a=PI/2+.35){Object.keys(MAKE).forEach(body);const K=Object.keys(V);K.forEach((k,i)=>{const h=V[k];h.G.visible=true;h.rg.visible=false;h.key='';h.bt=9;draw(h,'Stand',0,{x:0,y:4-1.6*i,a,dt:9})});ball.visible=false;C.position.copy(W(-9,0,5.2));C.fov=30;C.updateProjectionMatrix();C.lookAt(W(0,0,1.5));R.render(S,C)}};window.READY=1;if(!window.SHOT)requestAnimationFrame(x=>{last=x;frame(x)})}catch(e){console.error(e);const q=$('#load');if(q)q.innerHTML='<p>This phone could not open the 3D match.<br>Телефон не смог открыть 3D-матч.</p><p style="font-size:13px">'+e.message+'</p>'}})();
