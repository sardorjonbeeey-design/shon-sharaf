"""build.py <scratch>: the PRIVATE test of Penalty duel and Keeper hero (user, 2027-01-01). Copies the game to <scratch>/kicks/beshlik, adds rules.js, view.js, rec.js, kick.css to the COPY and builds <scratch>/kicks/out/. The game in match/ is never touched."""
import sys,os,re,shutil,subprocess,base64,json,io
S=os.path.abspath(sys.argv[1]);D=os.path.dirname(os.path.abspath(__file__));B=os.path.abspath(D+'/../..');W=S+'/kicks';GM=W+'/beshlik';M=GM+'/match/'
def patch(f,L):
    s=open(f).read()
    for a,b in L: assert s.count(a)==1,(os.path.basename(f),s.count(a),a[:90]); s=s.replace(a,b)
    open(f,'w').write(s)
shutil.rmtree(GM,ignore_errors=True);os.makedirs(GM+'/models');shutil.copytree(B+'/match',GM+'/match');shutil.copytree(B+'/models/arena',GM+'/models/arena')
for d in('ui','brand','cards','art'): os.symlink(f'{B}/{d}',f'{GM}/{d}')
for a,b in(('rules.js','kickrules.js'),('view.js','kickview.js'),('rec.js','kickrec.js'),('arc.js','kickarc.js'),('duel.js','kickduel.js'),('duelview.js','kickduelview.js'),('street.js','kickstreet.js'),('dark.js','kickdark.js'),('hands.js','kickhands.js'),('handsview.js','kickhandsview.js'),('super.js','kicksuper.js'),('superview.js','kicksuperview.js')): shutil.copy(D+'/'+a,M+b)
patch(M+'kickhands.js',[("'./rules.js'","'./kickrules.js'")])
patch(M+'venue.js',[('gap:1.98','gap:3.45')])
patch(M+'hud.js',[("['cup','trophy','Cup','Кубок'","['cup','trophy','Modes','Режимы'")])
patch(M+'hud.js',[("${m.cup?'':B(t('Restart'","${m.cup||m.arc?'':B(t('Restart'")])
# 1v1: the street court is one more place, the body moves of the tricks (left and right sidestep are mirrors)
def tr(s): # s=-1: to his left
    arm='L:[1.15,.25,.6],R:[1.15,.25,.6]';k=('kR','kL') if s<0 else ('kL','kR')
    return f"{{d:.44,k:[[0,{{}}],[.12,{{{arm},sp:[.28,{.34*s},{.45*s}],hd:[-.1,0,{-.3*s}],{k[0]}:[.75,.75],{k[1]}:[.25,.7]}}],[.27,{{{arm},sp:[.34,{-.40*s},{-.5*s}],hd:[-.1,0,{.3*s}],{k[0]}:[.2,.7],{k[1]}:[.8,.9]}}],[.44,{{}}]]}}"
patch(M+'moves.js',[("X('thigh_L',-a[0],0,0);X('thigh_R',-b[0],0,0);","X('thigh_L',-a[0],-(a[2]||0),0);X('thigh_R',-b[0],b[2]||0,0);"),("const M={","const M={\n  trl:"+tr(-1)+",trr:"+tr(1)+",\n  trn:{d:.44,k:[[0,{}],[.12,{L:[.9,.9,.5],R:[.9,-.7,.5],sp:[.05,0,.35],kR:[1.05,.25],kL:[.1,.35]}],[.28,{L:[.5,-.9,1.2],R:[.5,1.0,1.3],sp:[.55,0,-.2],hd:[-.35,0,0],kR:[.1,.8],kL:[.9,1.1]}],[.44,{}]]},trb:{d:.42,k:[[0,{}],[.13,{L:[1.25,.1,.3],R:[1.25,-.2,.3],sp:[-.16,0,.15],hd:[.25,0,0],kR:[1.15,1.0],kL:[.15,.4]}],[.26,{L:[1.1,-.3,.5],R:[1.1,-.3,.5],sp:[.10,0,0],hd:[.15,0,0],kR:[.35,1.1],kL:[.3,.6]}],[.42,{}]]},trw:{d:.56,k:[[0,{}],[.14,{L:[1.0,.4,.5],R:[1.0,-.5,.5],sp:[.1,.15,.55],kR:[.8,.3],kL:[.2,.4]}],[.34,{L:[.6,-.8,1.1],R:[.6,.9,1.2],sp:[.4,0,-.1]}],[.56,{}]]},spl:{d:9,k:[[0,{kL:[.05,.1,.1],kR:[.05,.1,.1]}],[.10,{L:[1.3,.2,.4],R:[1.3,.2,.4],sp:[.25,0,0],hd:[.55,0,0],kL:[.10,.18,.52],kR:[.10,.18,.52]}],[9,{L:[1.3,.2,.4],R:[1.3,.2,.4],sp:[.25,0,0],hd:[.55,0,0],kL:[.10,.18,.52],kR:[.10,.18,.52]}]]},trt:{d:9,k:[[0,{}],[.3,{L:[1.1,-.3,.7],R:[1.1,-.3,.7],sp:[.55,0,0],hd:[-.4,0,0],kL:[.75,1.25],kR:[.75,1.25]}],[9,{}]]},")])
patch(M+'places.js',[("const PI=Math.PI,L=","import * as SB from './kickstreet.js';const PI=Math.PI,L="),("({beach,cyberA})","({beach,cyberA,street})"),
 ("const KEEP=/","const street=()=>{SB.build(G,tick);return{...lit(SB.SKYM(),0xffe6c4,2.0,-7,20,9,0xd6dcff,0x7a6660,1.25,0xffc98a,.95,1.0),fans:fans.map(o=>[o.instanceMatrix.array.slice(),0])}};const KEEP=/"),
 ("ST0.forEach((o,i)=>o.visible=N&&base.vis[i]);","ST0.forEach((o,i)=>o.visible=N&&base.vis[i]);for(const o of Z.children)if(KEEP.test(o.name)){if(k==='street'){if(o.visible)o.userData.sv=1;o.visible=false}else if(o.userData.sv){o.visible=true;o.userData.sv=0}}")])
# survival: goals move the clock, the rivals grow with our goals, no golden goal, short breaks
s_=open(M+'sim.js').read();assert s_.count("if(this.score[0]===this.score[1]){this.golden=true")==1 and s_.count("return this.score[0]===this.score[1]?(this.golden=true")==1
patch(M+'sim.js',[("if(this.score[0]===this.score[1]){this.golden=true","if(!this.rl.surv&&this.score[0]===this.score[1]){this.golden=true"),("return this.score[0]===this.score[1]?(this.golden=true","return !this.rl.surv&&this.score[0]===this.score[1]?(this.golden=true"),
 ("tougher(){","tougher(){if(this.rl.surv){this.q=Math.min(2.2,this.score[0]*.26);this.L=blend(Math.min(2,Math.floor(this.q)),this.q);return}"),
 ("this.phase='goal';this.pt=4.2;","this.phase='goal';this.pt=4.2;if(this.rl.surv){this.pt=t?1.5:1.9;this.lastsec=!t&&this.clock<3;this.add=t?-5:Math.max(10,22-this.score[0]);this.clock=Math.min(45,Math.max(0,this.clock)+this.add);if(this.clock<=0)this.clock=0}")])
patch(M+'game.js',[
 ("const lvl=()=>inCup?","const lvl=()=>AR.R.k?AR.power().l:inCup?"),("frm=()=>inCup?","frm=()=>AR.R.k?AR.power().f:inCup?"),("rule=()=>inDay||","rule=()=>AR.R.k?AR.rule():inDay||"),
 ("if(!nm){inCup=false;","if(!nm){AR.R.k=null;inCup=false;"),("function dayMatch(){","function dayMatch(){AR.R.k=null;"),
 ("H.hud(true,m);if(teach)H.task(0);","if(AR.R.k&&!teach){m.arc=AR.R.k;if(m.arc==='king')AR.kingOn();if(m.arc==='sup'){hang(m);SV.clean()}}H.hud(true,m);if(m.arc)arcHud();if(teach)H.task(0);"),
 ("function result(){","function result(){if(m.arc)return arcEnd();"),
 ("&&!m.train&&!m.demo;sfx.play('net'","&&!m.train&&!m.demo&&!m.rl.surv;sfx.play('net'"),
 ("const special=()=>{","const special=()=>{if(m.rl.surv)return false;"),
 ("if(m.phase==='goal'&&m.pt<2.1&&!m.goalNo)","if(m.arc)arcStep(rdt);if(m.phase==='goal'&&m.pt<2.1&&!m.goalNo&&!m.rl.surv)"),

 ("import {TINT,NUM,vars} from './heropage.js';","import {TINT,NUM,vars} from './heropage.js';import * as KQ from './kickview.js';import {report} from './kickrec.js';import * as AR from './kickarc.js';import * as DV from './kickduelview.js';import * as DUEL from './kickduel.js';import * as SV from './kicksuperview.js';import {hang} from './kicksuper.js';import * as DK from './kickdark.js';import * as HV from './kickhandsview.js';"),
 ("if(mode==='match'){if(!paused)play(dt)}","if(mode==='kick'){if(!paused)HV.on()?HV.frame(dt):DV.on()?DV.frame(dt):KQ.game()?KQ.frame(dt):DV.still(dt)}else if(mode==='match'){if(!paused)play(dt)}"),
 ("Math.min(mode==='match'?.25:.05,real)","Math.min(mode==='match'||mode==='kick'?.25:.05,real)"),
 ("live_=()=>mode==='match'||mode==='wait'","live_=()=>mode==='match'||mode==='kick'||mode==='wait'"),
 ("q.tick(real,!live_()||!m||m.phase!=='play'||!!rep)","q.tick(real,!live_()||!m||m.phase!=='play'||!!rep||mode==='kick'&&!KQ.game()&&!DV.on()&&!HV.on())"),
 ("else if(k==='lang'){","else if((k==='ready'||k==='home')&&mode==='team'&&arcBack){arcBack=0;mode='modes';AR.kingPage()}else if(k==='home'&&AR.R.k&&(mode==='match'||mode==='versus')){arcLeave();kickAct('cup')}else if(k==='cup'||k.startsWith('k_')){kickAct(k,v)}else if(k==='lang'){"),
 ("'cupgo','hero'","'cupgo','k_pen','k_keep','k_free','k_tgt','k_sup','k_surv','k_kgo','k_code','k_1go','hero'"),
 ("window.BACK=()=>{","window.BACK=()=>{if(mode==='kick'){kickAct(paused?'k_go':'k_pause');return true}if(mode==='modes'){act('home');return true}"),
 ("if(w!==VP.wide){if(mode==='team')H.team();","if(mode==='modes')KQ.again();if(w!==VP.wide){if(mode==='team')H.team();"),
])
# SUPER GOAL (user, 2027-01-01): grass burns or freezes, light and crowd follow, the big scene takes the camera
patch(M+'venue.js',[("import * as T from 'three';","import * as T from 'three';import * as SG from './kicksuperview.js';import * as DK from './kickdark.js';"),("nb*pulse*.045;}","nb*pulse*.045;${DK.GRASS}}"),("diffuseColor.rgb+=lc*(.52","${SG.GRASS}diffuseColor.rgb+=lc*(.52"),("uniform vec2 mood;'),f=m.on","uniform vec2 mood;uniform vec4 sup;uniform float supk;uniform vec2 life;'),f=m.on"),("pc:U.pc,mood:U.mood});f(q)","pc:U.pc,mood:U.mood,...SG.G_,...DK.G_});f(q)"),
 ("if(v.y>.01)o.color.lerp(cG,.65*v.y)","if(v.y>.01)o.color.lerp(cG,.65*v.y);const sa=SG.amount();if(sa>.01){o.color.lerp(cS.set(SG.colour()),.62*sa);o.intensity*=1-.18*sa}"),("cN=new T.Color(.80,.88,1);","cN=new T.Color(.80,.88,1),cS=new T.Color();"),
 ("U.show.value=show;","{const a=SG.amount();if(a>.3&&!on){show=Math.max(show,.8*a);joy=Math.max(joy,.55*a)}}U.show.value=show;")])
patch(M+'game.js',[("function events(){const b=m.b;for(const e of m.ev){","function events(){const b=m.b;for(const e of m.ev){if((m.sup||m.arc)&&supEv(e))continue;"),
 ("m.bt+=dt;dt*=slowT(m.bt);if(m.bt>=1.0&&!m.bw)","m.bt+=dt;dt*=m.sg?SV.slow(m.bt):slowT(m.bt);if(m.bt>=1.0&&!m.bw)"),
 ("if(big){const p=m.scorer,","if(m.sup||m.sg||SV.amount()>0)SV.env(rdt);if(m.sup)SV.ui(m);if(m.arc==='king')SV.crown(V,m.king_||(m.king_=KQ.S.king.w>0?m.p[0]:m.p[4]));if(m.sg&&m.phase==='goal'&&SV.busy())SV.scene(rdt);else if(big){const p=m.scorer,"),
 ("const g=4.2-m.pt-.55,D=LEN[p.k]","const g=(m.sg?m.bt-1.25:4.2-m.pt-.55),D=LEN[p.k]"),
 ("const place=k=>{","const place=k=>{if(AR.R.k==='sup')k='night';if(AR.R.k==='surv')k='cyber';")])
open(M+'game.js','a').write(r"""
// ---------------------------------------------------------------- private test: Penalty duel, Keeper hero
SV.setup({shout:(w,c)=>vn.shout(w,c),look,W,C,V,fx,sfx,buzz,tall,cut(){cam.on=0},shake(k){cam.sh=Math.max(cam.sh,k)}});
function supEv(e){const p=e.p;if(e.t==='sup'){const us=!e.team;m.sg=0;SV.begin(p.k,p.x,p.y);document.body.classList.add('sgt');document.body.classList.toggle('sgr',!us);slo(.28,us?.75:.4);cam.sh=1;buzz([30,40,60]);sfx.play('armed',1);sfx.play(p.k==='ice'?'ice':'comet',1);vn.shout('SUPER',SV.colour());vn.glowAt(p.x,p.y,SV.colour(),5,2,1.4);fx.boom(p.k,p.x,p.y,.5);H.msg('word',us?t('SUPER TIME!','СУПЕРВРЕМЯ!'):t('THEIR SUPER TIME!','ИХ СУПЕРВРЕМЯ!'),us?t('10 seconds: a goal counts 2','10 секунд: гол за 2'):t('10 seconds: stop them!','10 секунд: не дайте забить!'),1700);return true}
 if(e.t==='supend'){SV.stop();if(m.phase==='play'){H.msg('word',e.team?t('YOU HELD!','ВЫСТОЯЛИ!'):t('TOO LATE','ВРЕМЯ ВЫШЛО'),'',900);sfx.play('iceend',.8)}return true}
 if(e.t==='supgoal'){if(e.team===0){m.sg=1;m.bt=0;m.bw=1;m.goalNo=1;m.pt=9;sfx.hushSay&&0;H.msg('','','',0);vn.shout(t('SUPER GOAL','СУПЕРГОЛ'),SV.colour());SV.goal(m,true,p.k)}else{SV.stop();H.msg('lost',t('THEIR SUPER GOAL','ИХ СУПЕРГОЛ'),t('It counts 2','Считается за 2')+', '+m.score[0]+' : '+m.score[1],2050)}return true}
 if(e.t==='whistle')m.sg=0;if(e.t==='goal'&&!e.team&&!e.own){if(m.arc==='surv'){DK.goal();sfx.play('comet',.7);if(m.lastsec){const M_=KQ.S.mom=KQ.S.mom||{};M_.sec=(M_.sec||0)+1;KQ.save();slo(.3,.9);cam.sh=1;buzz([40,30,80]);sfx.play('rise',1);m.lsq=2}}else if(m.arc==='king'&&m.score[0]>=m.rl.to)m.ev.push({t:'bigm',p:m.scorer,o:{title:KQ.S.king.w?t('STILL THE KING','ВСЁ ЕЩЁ КОРОЛЬ'):t('NEW KING','НОВЫЙ КОРОЛЬ'),badge:t('CROWN','КОРОНА'),id:'crown',hit(){m.king_=m.scorer}}})}
 if(e.t==='bigm'){m.sg=1;m.bt=0;m.bw=1;m.goalNo=1;m.pt=9;H.msg('','','',0);vn.shout(e.o.title,p.k==='ice'?0x46b8ff:0xff5a14);SV.moment({m,k:p.k,p,...e.o});return true}
 return false}
function supTeam(){const o=U.team.filter(k=>!['fire','ice','stone','tree'].includes(k));return['fire','ice',o[0]||'water',U.team[3]==='tree'?'tree':'stone']}
let arcBack=0;
// survival and king: real matches with other rules
function arcGo(k){if(!ended&&mode==='kick')KQ.quit();paused=false;AR.R.k=k;inCup=false;inDay=null;if(k==='king'){AR.kingCheck();const q=AR.nextKing();foes=[...q.f];how=q.h;start(NAMES[q.n])}else{foes=AR.squad();how='';if(k==='sup'){const T_=supTeam();foes=AR.squad();teams=[T_,foes]}start(NAMES[Math.random()*NAMES.length|0])}}
function arcHud(){if(m.arc==='sup')return SV.bars();const e=document.createElement('div');e.id='arc';e.innerHTML=`<b>${m.arc==='surv'?t('WAVE','ВОЛНА')+' '+((m.wv|0)+1):t('RIVAL','СОПЕРНИК')+' '+(KQ.S.king.w+1)}</b><i></i>`;$('#hud').append(e)}
function arcStep(dt){if(m.arc==='surv'){DK.step(dt,m,Z,0);if(m.lsq&&!--m.lsq){H.msg('','','',0);H.msg('word',t('LAST SECOND!','ПОСЛЕДНЯЯ СЕКУНДА!'),t('The lights are back','Свет вернулся'),1500)}if(m.phase==='end'&&!m.lo){m.lo=1;cam.sh=.8;buzz(90);sfx.play('sink',1);H.msg('','','',0);H.msg('word',t('LIGHTS OUT','СВЕТ ПОГАС'),'',1600)}const s=Math.ceil(m.clock);if(m.phase==='play'&&s<=10&&s>0&&s!==m.tk){m.tk=s;sfx.play('tock',1);if(s<=5)buzz(18)}}if(m.phase==='play')m.alive=(m.alive||0)+dt;if(m.add){const i=$('#arc i');if(i){i.textContent=(m.add>0?'+':'')+Math.round(m.add)+t(' s',' с');i.className=m.add>0?'y':'n';void i.offsetWidth;i.classList.add('on')}m.add=0;if(m.arc==='surv'&&m.goalTeam===0&&m.score[0]%3===0){m.nf=AR.squad();m.nf.forEach((k,i)=>setTimeout(()=>body(k),80+i*120))}}if(m.nf&&m.phase==='play')wave()}
function wave(){const o=m,f=o.nf;foes=f;how=['','press','block'][((o.wv|0)+1)%3];const q=Math.min(2.2,o.score[0]*.26),l=Math.min(2,Math.floor(q));m=new Match(clips,{level:l,style:how,teams:sides(),up:[GR.kit(U.team,H.sOf),GR.rivals(foes,l,GR.mean(U.team.slice(0,3).map(H.sOf)))],form:0,rule:o.rl});Object.assign(m,{score:o.score,clock:o.clock,alive:o.alive,arc:o.arc,wv:(o.wv|0)+1,st:o.st,scorers:o.scorers,rv:o.rv,fl:o.fl,used:o.used,lv:o.lv});for(let i=0;i<4;i++)Object.assign(m.p[i],{en:o.p[i].en,goals:o.p[i].goals,stam:1});m.tougher();m.reset(1);m.phase='play';fit(m);ghosts();pf.clear();fx.clear();lb=null;reset();H.hud(true,m);arcHud();shot.k='';for(const k in V){V[k].key='';V[k].bt=9}H.msg('band',t('WAVE','ВОЛНА')+' '+(m.wv+1),t('New rivals, a little stronger','Новые соперники, чуть сильнее'),1500);sfx.play('ready')}
function arcOff(){DK.off();teams=null;SV.clean();SV.crown();H.msg('');ghost.value=0;H.hud(false);sfx.slow(1);document.body.classList.remove('cele');fx.clear();cam.on=0;shot.k='';arrow.visible=aim.visible=land.visible=false}
function arcEnd(){const k=m.arc,o=m;arcOff();mode='modes';const r=k==='sup'?SV.end(o):k==='surv'?AR.survEnd(o):AR.kingEnd(o),w=k==='surv'?r:o.win===0;sfx.crowd(w?.6:.1);sfx.play(w?'win':k==='surv'?'end':'lose');if(w)sfx.say('win',4);setTimeout(()=>{if(mode==='modes'){sfx.crowd(0);sfx.music(true)}},window.SHOT?0:3500);tell('arc',k+' '+o.score.join(':'));m=null}
function arcLeave(){if(mode==='match'&&m&&m.arc&&m.phase!=='end'){if(m.arc==='sup')SV.end(m,1);else if(m.arc==='surv')AR.survEnd(m,1);else AR.kingEnd(m,1)}teams=null;SV.clean();SV.crown();DK.off();AR.R.k=null}
function kickAct(k,v){if(k==='k_1v1'){HV.quit();if(mode==='kick'&&!ended)DV.quit();return DV.intro()}if(k==='k_1h')return DV.pick(v);if(k==='k_1l')return DV.level(v);if(k==='k_1go'||k==='k_again'&&DV.on()){if(DV.on())DV.quit();else if(!ended&&mode==='kick')KQ.quit();AR.R.k=null;ended=0;paused=false;sfx.hush(false);ST.close();sfx.music(false);sfx.crowd(.35);tell('kick_start','1v1');return DV.start()}
 if(k==='k_sup')return arcGo('sup');if(k==='k_book')return SV.book();if(k==='k_surv')return arcGo('surv');if(k==='k_kgo')return arcGo('king');
 if(k==='k_king'||k==='k_beat'){if(mode!=='modes')kickAct('cup');return k==='k_king'?AR.kingPage():AR.enterPage()}if(k==='k_team'){arcBack=1;return act('team')}
 if(k==='k_send'){const q=HV.mine()&&lastK==='keep'?HV.mine():KQ.mine();return q&&AR.sendPage(q.k,q.seed,q.n)}
 if(k==='k_copy'){const e=$('#k_code');e.focus();e.select();e.setSelectionRange(0,99);const ok=()=>{b0.textContent=t('COPIED','СКОПИРОВАНО')};try{navigator.clipboard.writeText(e.value).then(ok,()=>document.execCommand('copy')&&ok())}catch(x){document.execCommand('copy')&&ok()}return}
 if(k==='k_code'){const q=AR.read($('#k_code').value);if(!q){$('#k_er').textContent=t('This code is not right. Check it again.','Код неверный. Проверьте ещё раз.');sfx.play('no');return}$('#k_code').blur();return kickGo(q.k,false,q)}
 if(k==='cup'||k==='k_out'){AR.R.k=null;KQ.quit();HV.quit();DV.quit();DV.leave();place(mine_());ST.close();paused=false;ghost.value=0;m=null;H.hud(false);H.msg('');fx.clear();sfx.slow(1);sfx.crowd(0);sfx.music(true);arrow.visible=aim.visible=land.visible=false;mode='modes';goals(1);cam.on=0;shot.k='';KQ.menu()}
 else if(k==='k_lv'){KQ.S.lv=+v;KQ.menu()}else if(k==='k_pause'){if(mode==='kick'&&!paused){paused=true;KQ.pause();if(DV.on())DV.release();HV.pause();sfx.hush(true)}}else if(k==='k_go'){paused=false;KQ.cleanPage();sfx.hush(false)}
 else if(k==='k_again'||/^k_(pen|keep|free|tgt)$/.test(k))kickGo(k==='k_again'?lastK||KQ.kind():k.slice(2),mode==='kick',k==='k_again'?lastK==='keep'?HV.mine()&&HV.mine().ch:KQ.mine()?KQ.mine().ch:null:null)}
let lastK=null;function kickGo(q,ag,ch){if(!ended)KQ.quit();HV.quit();lastK=q;DV.leave();AR.R.k=null;ended=0;paused=false;sfx.hush(false);ST.close();sfx.music(false);sfx.crowd(.5);tell('kick_start',q);if(q==='keep'){KQ.drop();return HV.start(ch)}KQ.start(q,ag,ch)}
const GY=new Map(),goals=k=>{/* posts move out, the bar and the net become longer; nothing gets thicker or higher */for(const o of Z.children)if(/^(goal|cloth)/.test(o.name)){const p=o.geometry.attributes.position;if(!GY.has(o)){const a=new Float32Array(p.count);for(let i=0;i<p.count;i++)a[i]=p.getY(i);GY.set(o,a)}const a=GY.get(o),net=o.name.startsWith('cloth'),d=1.8*(k-1);for(let i=0;i<p.count;i++)p.setY(i,net||Math.abs(a[i])<1.5?a[i]*k:a[i]+Math.sign(a[i])*d);p.needsUpdate=true;o.geometry.computeBoundingSphere();o.frustumCulled=false}};
let cutB=false;const CUT=new T.Plane(new T.Vector3(1,0,0),17.2);let ended=0;const near0=C.near;
KQ.setup({T,Z,V,W,C,ball,fx,sfx,EL,ghost,look,hero,buzz,tell,report,get clips(){return clips},get m(){return m},paused:()=>paused,on:()=>mode==='kick',
 open(A,B,go){const L=[...A,...B],t0=performance.now(),q={};[...new Set(L)].forEach(body);const w=()=>{const ok=L.every(k=>V[k]&&V[k].painted());if(!ok&&performance.now()-t0<5000)return setTimeout(w,40);fade(()=>{ST.close();place(A.pl||mine_());sh.forget();m=new Match(clips,{level:1,teams:[A,B]});mode='kick';goals(1.8);fit(m);ghosts();pf.clear();fx.clear();lb=null;hole.visible=aim.visible=land.visible=arrow.visible=false;for(const a of ask)a.visible=false;H.hud(false);H.msg('');for(const k in V){V[k].key='';V[k].bt=9}cam.on=0;shot.k='kick';go()})};w()},
 cut(){cam.on=0},near(v){v=v<.2?near0:v;/* the boards beside our own goal would be black blocks in front of the keeper */const cut=v>5;if(cut!==cutB){cutB=cut;R.localClippingEnabled=true;for(const o of Z.children)if(/^(LED_|camblack|lensglass|pole|flagred)/.test(o.name)){o.material.clippingPlanes=cut?[CUT]:null;o.material.needsUpdate=true}}if(C.near!==v){C.near=v;C.updateProjectionMatrix()}},shake(k){cam.sh=Math.max(cam.sh,k)},hideHero(p){const h=V[p.v_];h.G.visible=h.rg.visible=h.gl.visible=false},ringOf:p=>V[p.v_].rg,shadows:L=>sh.shadows(L),
 jolt(p,k){sh.jolt(V[p.v_],Math.sin(p.a),-Math.cos(p.a),k,1.5)},goal(b,us,w){vn.goal({...b,x:b.x,y:b.y/1.8,z:b.z},us,w);cam.sh=.9},say:(n,p)=>sfx.say(n,p),
 roll(b){if(lb){const dx=b.x-lb[0],dy=b.y-lb[1],L=hy(dx,dy);if(L>1e-4&&L<1.5){va.set(-dy/L,dx/L,0);qa.setFromAxisAngle(va,L/BR);ball.quaternion.premultiply(qa)}}lb=[b.x,b.y]},
 // a caught ball stays between his hands
 hand(p,b){const h=V[p.v_],q=[0,0,0];let n=0;for(const s of['hand_L','hand_R']){const i=h.ix[s];if(i==null)continue;h.B[i].getWorldPosition(vc);Z.worldToLocal(vc);q[0]+=vc.x;q[1]+=vc.y;q[2]+=vc.z;n++}if(n){b.x+=(q[0]/n-b.x)*.35;b.y+=(q[1]/n-b.y)*.35;b.z+=(Math.max(.18,q[2]/n)-b.z)*.35}},
 ended(){ended=1;sfx.crowd(.1);sfx.music(true)}});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&mode==='kick'&&!ended)kickAct('k_pause')});
if(window.SHOT)window.KT={SV,HV,act:kickAct,KQ,AR,DV,DUEL,get mode(){return mode},hand(p){const h=V[p.v_];let n=1e9,q=[0,0,0];for(const s of['hand_L','hand_R']){h.B[h.ix[s]].getWorldPosition(vc);Z.worldToLocal(vc);const d=hy(vc.x-m.b.x,vc.y-m.b.y,vc.z-m.b.z);if(d<n){n=d;q=[vc.x,vc.y,vc.z]}}return q},get paused(){return paused}};if(U.seen!==1){U.seen=1;H.save()}if(!window.NOKICK)setTimeout(()=>mode==='home'&&kickAct('cup'),0);
""")
b=open(M+'build.py').read();i=b.index("storefront sliders-horizontal'");b=b.replace("storefront sliders-horizontal'","storefront sliders-horizontal heart arrow-fat-left arrow-fat-right shuffle'",1)
b=b.replace("+open(D+'night.css').read()","+open(D+'night.css').read()+open(D+'kick.css').read()",1);open(M+'build.py','w').write(b)
U=lambda p:'data:image/webp;base64,'+base64.b64encode(open(p,'rb').read()).decode()
open(M+'kick.css','w').write((open(D+'/kick.css').read()+open(D+'/duel.css').read()+open(D+'/super.css').read()+open(D+'/hands.css').read()).replace('NIGHTBG',U(B+'/ui/night/pl_night.webp')))
h0=open(S+'/ar/match.bin.gz','rb').read();subprocess.run([sys.executable,M+'build.py',S,W+'/test.html'],check=True);assert open(S+'/ar/match.bin.gz','rb').read()==h0
h=open(W+'/test.html').read().replace('<script>window.LAZY','<script>window.KPIC='+json.dumps({k:U(f'{D}/{k}.webp' if os.path.exists(f'{D}/{k}.webp') else f'{D}/sup.webp') for k in('m_sup_fire','m_sup_ice','m_ko_fire','m_ko_ice','m_last','m_save','m_wall','m_sec','m_crown','sup','1v1','pen','keep','free','tgt','surv','king','beat')})+'</script><script>window.LAZY',1);open(W+'/test.html','w').write(h)
O=W+'/out';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);tags=''
for k in('KPIC','IMGS','NIGHT','PAINT','SND','DATA'):
    i=h.index(f'window.{k}=');e=[h.find(x,i) for x in(';window.','</script>')];j=min(x for x in e if x>0);open(f'{O}/{k.lower()}.js','w').write(h[i:j]+';');h=h[:i]+'0'+h[j:];tags+=f'<script src="{k.lower()}.js"></script>'
open(f'{O}/street.js','w').write('window.STREET="'+base64.b64encode(open(S+'/str1/street_p.bin.gz','rb').read()).decode()+'";')
i=h.index('<script>window.LAZY');h=h[:i]+tags+h[i:]
h=h.replace('<title>Rival Ball</title>','<title>Rival Ball new modes test</title>',1);h=re.sub(r'(<meta name="claude:search" content=")[^"]*','\\1A private test of new modes of the football game Rival Ball for the phone: 1v1 duel, Penalty duel, Keeper hero, Free kicks, Target shots, Survival, King of the street and Beat my score. It saves how each game went in a private database.',h,count=1)
open(O+'/index.html','w').write(h);print({f:os.path.getsize(O+'/'+f) for f in sorted(os.listdir(O))})
